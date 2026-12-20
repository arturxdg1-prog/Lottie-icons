"""User icon (icons.js buildUser) as 2.5D Lottie."""
import sys; sys.path.insert(0, '/home/claude/lot25')
from lib import *

OP = 300
HEAD_Y, HR, ORB_R, ORBIT = 1.53, 0.47, 0.17, 0.8
VIEW = dict(cy=1.0, R1=10.6)
KEYL = np.array([-2.6, 10, 3.8])
BODY_V = [(-0.9, 0, 0.2), (0.9, 0, 0.2), (0.9, 0.92, 0.7), (-0.9, 0.92, 0.7)]
BODY, BODY_CAP = round_poly(BODY_V), round_poly(BODY_V, inset=0.07)

def ell2(cam, c3, a1, a2):
    c2 = project(cam, c3); M = np.column_stack([project(cam, c3 + a1) - c2, project(cam, c3 + a2) - c2])
    U_, S_, Vt = np.linalg.svd(M); return c2, S_[0], S_[1], math.degrees(math.atan2(U_[1, 0], U_[0, 0]))

frames = []
for t in range(OP + 1):
    u = (t % OP) / OP
    cam = camera(u, **VIEW)
    hop = seg(u, 0.25, 0.43); hy = 0.3 * 4 * hop * (1 - hop)
    land = seg(u, 0.43, 0.62); sq = math.sin(land * math.pi * 3) * (1 - land) * 0.075
    ry = -0.22 * bell(u, 0.2, 0.42, 0.6, 0.82)
    G = xform(rot('y', ry), [0, 0, 0])
    body_xf = chain(G, xform(np.eye(3), [0, 0, 0], [1 + sq * 0.12, 1 - sq * 0.3, 1]))
    hc = G((0, HEAD_Y + hy - sq * 0.25, 0))
    e = bell(u, 0.23, 0.33, 0.69, 0.79, e_back, e_io)
    th = math.pi + TAU * 2 * e_io(seg(u, 0.23, 0.79))
    oc = G((math.sin(th) * ORBIT, HEAD_Y + hy * 0.4 + 0.26 * (1 + math.cos(th)), math.cos(th) * ORBIT))
    fr = dict(t=t, e=e)
    fr['body'] = prism(cam, body_xf, BODY, 0.56, 0.12, cap=BODY_CAP)
    k = px_per_unit(cam, hc)
    fr['hc'] = project(cam, hc); fr['hs'] = [2 * HR * k * (1 + sq * 0.5), 2 * HR * k * (1 - sq)]
    fr['hh'] = fr['hc'] + np.array([-0.32, -0.38]) * HR * k          # highlight
    fr['hr'] = 1.45 * HR * k
    ko = px_per_unit(cam, oc)
    fr['oc'] = project(cam, oc); fr['os'] = [2 * ORB_R * ko * max(e, 1e-3)] * 2
    fr['oh'] = fr['oc'] + np.array([-0.3, -0.35]) * ORB_R * ko * max(e, 1e-3)
    fr['or'] = 1.3 * ORB_R * ko * max(e, 1e-3)
    fr['og'] = 0.52 * ko                                             # glow sprite radius
    fr['orb_front'] = 100 if depth(cam, oc) < depth(cam, hc) else 0
    fr['orb_back'] = 100 - fr['orb_front']
    # warm light from the orb on the head and the body (falls off with distance)
    dh = np.linalg.norm(oc - hc); fall = e * clamp01(1 - (dh - 0.4) / 1.6) ** 1.5
    fr['hwarm'] = 100 * fall * (1.0 if depth(cam, oc) < depth(cam, hc) else 0.3)
    dirs = fr['oc'] - fr['hc']; dl = np.linalg.norm(dirs) + 1e-6
    fr['hwc'] = fr['hc'] + dirs / dl * min(dl, HR * k * 0.85)
    bc = G((0, 0.6, 0.28)); db = np.linalg.norm(oc - bc)
    fr['bwarm'] = 100 * e * clamp01(1 - (db - 0.5) / 1.8) ** 1.5
    fr['bwc'] = project(cam, G((oc[0] * 0.6, 0.85, 0.28))); fr['bwr'] = 1.1 * px_per_unit(cam, bc)
    fr['bg0'] = project(cam, body_xf((-0.9, 0.92, 0.28))); fr['bg1'] = project(cam, body_xf((0.9, 0, 0.28)))
    fr['bb0'] = project(cam, body_xf((0, 0.92, 0))); fr['bb1'] = project(cam, body_xf((0, 0, 0)))
    fr['contact'] = ell2(cam, G((0, 0, 0)), G((1.15, 0, 0)), G((0, 0, 0.55)))
    hit = lambda P: np.array([P[0] - P[1] * KEYL[0] / KEYL[1], 0, P[2] - P[1] * KEYL[2] / KEYL[1]])
    top = hit(hc + [0, HR, 0]); bot = hit(G((0, 0, 0)))
    vax = (top - bot) / 2
    fr['keysh'] = ell2(cam, (top + bot) / 2, G((1.05, 0, 0)), vax + vax / np.linalg.norm(vax) * 0.3)
    fr['fglow'] = ell2(cam, np.array([oc[0] * 0.5, 0, oc[2] * 0.5]), np.array([1.6, 0, 0]), np.array([0, 0, 1.6]))
    fr['hy'] = hy
    frames.append(fr)

SW = {'body': fix_winding(frames, 'body')}
T = Tracks(frames)

def head_group():
    warm = gf([(0, '#ff8a2e'), (1, '#ff8a2e')], T.val(lambda fr: fr['hwc'], 0.8), T.val(lambda fr: list(np.array(fr['hwc']) + [fr['hr'] * 0.95, 0]), 0.8), t=2,
              ops=[(0, 0.55), (0.5, 0.18), (1, 0)], o=T.val(lambda fr: fr['hwarm'], 1.0))
    base = gf([(0, '#ffffff'), (0.3, '#f1f2f5'), (0.72, '#c9cbd1'), (1, '#a7aab1')], T.val(lambda fr: fr['hh'], 0.8),
              T.val(lambda fr: list(np.array(fr['hh']) + [fr['hr'], 0]), 0.8), t=2)
    return grp("head", [ell(T.val(lambda fr: fr['hs'], 0.6), T.val(lambda fr: fr['hc'], 0.5)),
                        stk('#ffffff', 55, 1), warm, base])
def orb_group():
    glow = radial(T, lambda fr: fr['oc'], lambda fr: fr['og'], '#ff9a40', [(0, 0.34), (0.4, 0.12), (1, 0)])
    glow["it"][-1]["o"] = T.val(lambda fr: 100 * fr['e'], 1.0)
    ball = grp("ball", [ell(T.val(lambda fr: fr['os'], 0.5), T.val(lambda fr: fr['oc'], 0.5)),
                        gf([(0, '#ffc07a'), (0.35, '#ff7a1e'), (1, '#e0480a')], T.val(lambda fr: fr['oh'], 0.6),
                           T.val(lambda fr: list(np.array(fr['oh']) + [fr['or'], 0]), 0.6), t=2)])
    return [ball, glow]
layers = []
layers.append(layer(0, "orb front", orb_group(), OP, o=T.val(lambda fr: fr['orb_front'], 0, hold=True)))
layers.append(layer(0, "head", [head_group()], OP))
bw = gf([(0, '#ff8a2e'), (1, '#ff8a2e')], T.val(lambda fr: fr['bwc'], 1.0), T.val(lambda fr: list(np.array(fr['bwc']) + [fr['bwr'], 0]), 1.0), t=2,
        ops=[(0, 0.4), (0.55, 0.12), (1, 0)], o=T.val(lambda fr: fr['bwarm'], 1.0))
layers.append(layer(0, "body face", [face_group(T, 'body', SILVER_FACE, lambda fr: fr['bg0'], lambda fr: fr['bg1'], SW['body'], extra=[bw], stroke=False)], OP))
layers.append(layer(0, "body side", [body_group(T, 'body', [(0, '#e2e4e8'), (1, '#b0b2b8')], lambda fr: fr['bb0'], lambda fr: fr['bb1'], SW['body'])], OP))
layers.append(layer(0, "orb back", orb_group(), OP, o=T.val(lambda fr: fr['orb_back'], 0, hold=True)))
fg = shadow_grp(T, lambda fr: fr['fglow'], [(0, 0.07), (1, 0)], "fglow"); fg["it"][1]["g"] = grad([(0, '#ff7a18'), (1, '#ff7a18')], [(0, 0.07), (1, 0)])
layers.append(layer(0, "floor glow", [fg], OP, o=T.val(lambda fr: 100 * fr['e'], 1.0)))
layers.append(layer(0, "contact shadow", [shadow_grp(T, lambda fr: fr['contact'], [(0, 0.2), (0.5, 0.08), (1, 0)])], OP))
layers.append(layer(0, "key shadow", [shadow_grp(T, lambda fr: fr['keysh'], [(0, 0.16), (0.55, 0.07), (1, 0)])], OP))
n = write(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lottie/i4/user.json', "User 2.5D", layers, OP)
print('bytes', n)
