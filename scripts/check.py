"""Check badge icon (icons.js buildCheck) as 2.5D Lottie."""
import sys; sys.path.insert(0, '/home/claude/lot25')
from lib import *

OP = 300
R, D, BEV = 1.0, 0.36, 0.1
Wd, A, B, C = 0.25, (-0.47, 0.03), (-0.14, -0.3), (0.5, 0.36)
VIEW = dict(cy=R, R1=10.8)
KEYL = np.array([-2.6, 10, 3.8])

def bar_geom(p, q):
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), math.atan2(q[1] - p[1], q[0] - p[0]), L
BARS = [bar_geom(A, B), bar_geom(B, C)]
DISC = circ(R); DISC_CAP = circ(R, inset=BEV)

def ell2(cam, c3, a1, a2):
    c2 = project(cam, c3); M = np.column_stack([project(cam, c3 + a1) - c2, project(cam, c3 + a2) - c2])
    U_, S_, Vt = np.linalg.svd(M); return c2, S_[0], S_[1], math.degrees(math.atan2(U_[1, 0], U_[0, 0]))

frames = []
for t in range(OP + 1):
    u = (t % OP) / OP
    cam = camera(u, **VIEW)
    lift = 0.3 * bell(u, 0.2, 0.36, 0.66, 0.82)
    th = TAU * e_io5(seg(u, 0.3, 0.56))
    Rf = rot('y', th) @ rot('z', -0.06 * bell(u, 0.22, 0.38, 0.62, 0.8))
    flip = xform(Rf, [0, lift + R, 0])
    s = max(1 - bell(u, 0.24, 0.32, 0.52, 0.64, e_io, e_back), 1e-4)
    pulse = bell(u, 0.52, 0.6, 0.64, 0.82)
    mark = chain(flip, xform(np.eye(3), [0, -0.02, D / 2 + 0.05], [s, s, s]))
    fr = dict(t=t, pulse=pulse, s=s)
    fr['disc'] = prism(cam, flip, DISC, D, BEV, cap=DISC_CAP)
    for k, (m, ang, L) in enumerate(BARS):
        bx = chain(mark, xform(rot('z', ang), [m[0], m[1], 0]))
        fr[f'bar{k}'] = prism(cam, bx, rrect(L + Wd, Wd, Wd / 2 - 0.002), 0.17, 0.055, cap=rrect(L + Wd, Wd, Wd / 2 - 0.002, inset=0.04))
    zf = fr['disc']['zf']; sgn = 1 if fr['disc']['front'] else -1
    fr['g0'] = project(cam, flip((-0.75 * sgn, 0.75, zf))); fr['g1'] = project(cam, flip((0.75 * sgn, -0.75, zf)))
    cen = flip((0, 0, 0))
    fr['b0'] = project(cam, cen + [0, R, 0]); fr['b1'] = project(cam, cen - [0, R, 0])
    fr['m0'] = project(cam, mark((-0.5, 0.4, 0))); fr['m1'] = project(cam, mark((0.5, -0.35, 0)))
    fr['mc'] = project(cam, flip((0.0, 0.0, zf)))
    fr['mark_on'] = 100 if (fr['disc']['front'] and s > 0.01) else 0
    fr['glowc'] = project(cam, [0, R + lift, 0.5]); fr['glowr'] = 1.5 * px_per_unit(cam, [0, R + lift, 0.5])
    fr['facer'] = 0.9 * px_per_unit(cam, cen)
    # floor: contact patch and the key-light shadow of the badge
    ax = np.array([math.cos(th), 0, -math.sin(th)]); az = np.array([math.sin(th), 0, math.cos(th)])
    fr['contact'] = ell2(cam, np.array([cen[0], 0, cen[2]]), ax * (R + 0.35), az * (D / 2 + 0.3))
    hit = lambda P: np.array([P[0] - P[1] * KEYL[0] / KEYL[1], 0, P[2] - P[1] * KEYL[2] / KEYL[1]])
    vax = hit(cen + [0, R, 0]) - hit(cen)
    fr['keysh'] = ell2(cam, hit(cen), ax * (R + 0.3) + az * 0.0, vax + az * 0.25 * 0 + vax / np.linalg.norm(vax) * 0.3)
    c_, a_, b_, ang_ = fr['keysh']; bl = 0.45 * px_per_unit(cam, [c_[0] * 0, 0, 0])   # soft light: blur widens a thin shadow
    fr['keysh'] = (c_, math.hypot(a_, bl * 0.5), math.hypot(b_, bl), ang_)
    fr['back'] = 0 if fr['disc']['front'] else 24
    fr['lift'] = lift
    fr['fglow'] = ell2(cam, np.array([0, 0, 0.4]), np.array([1.5, 0, 0]), np.array([0, 0, 1.1]))
    frames.append(fr)

SW = {k: fix_winding(frames, k) for k in ('disc', 'bar0', 'bar1')}
T = Tracks(frames)
P = lambda fr: fr['pulse']
layers = []
# mark: faces over bodies, shown only while the front of the badge faces the camera
mark_on = T.val(lambda fr: fr['mark_on'], 0, hold=True)
bar_faces = [face_group(T, f'bar{k}', ORANGE_FACE, lambda fr: fr['m0'], lambda fr: fr['m1'], SW[f'bar{k}'], stroke=False,
                        extra=[fl('#ffb050', T.val(lambda fr: 16 * fr['pulse'], 1.0))], nm=f'bar{k} face') for k in (0, 1)]
layers.append(layer(0, "mark faces", bar_faces, OP, o=mark_on))
layers.append(layer(0, "mark sides", [body_group(T, f'bar{k}', ORANGE_BODY, lambda fr: fr['m0'], lambda fr: fr['m1'], SW[f'bar{k}'], nm=f'bar{k} side') for k in (0, 1)], OP, o=mark_on))
# badge
warm = gf([(0, '#ff9a3c'), (1, '#ff9a3c')], T.val(lambda fr: fr['mc'], 1.0), T.val(lambda fr: list(np.array(fr['mc']) + [fr['facer'], 0]), 1.0), t=2,
          ops=[(0, 0.34), (0.6, 0.12), (1, 0)], o=T.val(lambda fr: 100 * fr['pulse'], 1.0))
layers.append(layer(0, "badge face", [face_group(T, 'disc', SILVER_FACE, lambda fr: fr['g0'], lambda fr: fr['g1'], SW['disc'], extra=[fl('#15161b', T.val(lambda fr: 20 * (1 - max(0.0, float(fr['disc']['n'] @ LK))), 0.8)), fl('#2e3036', T.val(lambda fr: fr['back'], 0, hold=True)), warm])], OP))
layers.append(layer(0, "badge body", [body_group(T, 'disc', SILVER_BODY, lambda fr: fr['b0'], lambda fr: fr['b1'], SW['disc'])], OP))
# orange glow around the badge and on the floor during the pulse
layers.append(layer(0, "glow", [radial(T, lambda fr: fr['glowc'], lambda fr: fr['glowr'], '#ff7a18', [(0, 0.26), (1, 0)])], OP,
                    o=T.val(lambda fr: 100 * fr['pulse'], 1.0)))
layers.append(layer(0, "floor glow", [shadow_grp(T, lambda fr: fr['fglow'], [(0, 0.16), (1, 0)], "fglow") | {}], OP,
                    o=T.val(lambda fr: 100 * fr['pulse'], 1.0)))
layers[-1]["shapes"][0]["it"][1]["g"] = grad([(0, '#ff7a18'), (1, '#ff7a18')], [(0, 0.12), (1, 0)])
layers.append(layer(0, "contact shadow", [shadow_grp(T, lambda fr: fr['contact'], [(0, 0.2), (0.5, 0.08), (1, 0)])], OP,
                    o=T.val(lambda fr: 100 - 50 * fr['lift'] / 0.3, 1.0)))
layers.append(layer(0, "key shadow", [shadow_grp(T, lambda fr: fr['keysh'], [(0, 0.18), (0.55, 0.08), (1, 0)])], OP,
                    o=T.val(lambda fr: 100 - 35 * fr['lift'] / 0.3, 1.0)))
n = write(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lottie/i4/check.json', "Check 2.5D", layers, OP)
print('bytes', n)
