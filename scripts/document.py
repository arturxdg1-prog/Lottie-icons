"""Document icon (icons.js buildDocument) as 2.5D Lottie."""
import sys; sys.path.insert(0, '/home/claude/lot25')
from lib import *

OP = 300
W, H, C, D = 1.6, 2.0, 0.54, 0.2
h = 0.235
VIEW = dict(cy=1.0, R1=11)
KEYL = np.array([-2.6, 10, 3.8])

PAGE = round_poly([(-W / 2, 0, 0.2), (W / 2, 0, 0.2), (W / 2, H - C, 0.13), (W / 2 - C, H, 0.13), (-W / 2, H, 0.2)])
PAGE_CAP = round_poly([(-W / 2, 0, 0.2), (W / 2, 0, 0.2), (W / 2, H - C, 0.13), (W / 2 - C, H, 0.13), (-W / 2, H, 0.2)], inset=0.06)
FLAP_V = [(-h, -h, 0.1), (h, -h, 0.055), (-h, h, 0.055)]
FLAP, FLAP_CAP = round_poly(FLAP_V), round_poly(FLAP_V, inset=0.025)
sw, sh = W - 0.1, H - 0.14
SHEET_V = [(-sw / 2, 0, 0.17), (sw / 2, 0, 0.17), (sw / 2, sh - C, 0.1), (sw / 2 - C, sh, 0.1), (-sw / 2, sh, 0.17)]
SHEET, SHEET_CAP = round_poly(SHEET_V), round_poly(SHEET_V, inset=0.03)
LINES = [(1.02, 0.88), (0.64, 0.52)]
HINGE_AX = np.array([1.0, -1.0, 0]) / math.sqrt(2)

def ell2(cam, c3, a1, a2):
    c2 = project(cam, c3); M = np.column_stack([project(cam, c3 + a1) - c2, project(cam, c3 + a2) - c2])
    U_, S_, Vt = np.linalg.svd(M); return c2, S_[0], S_[1], math.degrees(math.atan2(U_[1, 0], U_[0, 0]))

frames = []
for t in range(OP + 1):
    u = (t % OP) / OP
    cam = camera(u, **VIEW)
    ly = 0.16 * bell(u, 0.22, 0.36, 0.66, 0.8)
    lr = 0.035 * bell(u, 0.24, 0.4, 0.62, 0.78)
    lift = xform(rot('z', lr), [0, ly, 0])
    s = bell(u, 0.27, 0.45, 0.6, 0.76, e_back, e_io)
    sheet_xf = chain(lift, xform(rot('z', -0.13 * s), [0.2 * s, 0.05 + 0.5 * s, -D / 2 - 0.07]))
    hinge_xf = chain(lift, xform(axis_angle(HINGE_AX, -1.15 * bell(u, 0.28, 0.42, 0.58, 0.72, e_back, e_io)),
                                 [W / 2 - C / 2 - 0.035, H - C / 2 - 0.035, D / 2 + 0.002]))
    fr = dict(t=t, s=s)
    fr['page'] = prism(cam, lift, PAGE, D, 0.065, cap=PAGE_CAP)
    fr['sheet'] = prism(cam, sheet_xf, SHEET, 0.08, 0.03, cap=SHEET_CAP)
    fr['flap'] = prism(cam, hinge_xf, FLAP, 0.07, 0.03, z0=0.035, cap=FLAP_CAP)
    for k, (L, y) in enumerate(LINES):
        sx = 1 - (bell(u, 0.23, 0.29, 0.38, 0.52, e_io, e_out) if k == 0 else bell(u, 0.25, 0.31, 0.46, 0.6, e_io, e_out))
        kk = smooth(0.0, 0.22, sx)
        lx = chain(lift, xform(np.eye(3), [-W / 2 + 0.29, y, D / 2 + 0.012], [max(sx, 1e-3), max(kk, 1e-3), max(kk, 1e-3)]))
        fr[f'line{k}'] = prism(cam, lx, rrect(L, 0.14, 0.068, cx=L / 2), 0.1, 0.035, cap=rrect(L, 0.14, 0.068, cx=L / 2, inset=0.025))
        fr[f'on{k}'] = 100 if sx > 0.004 else 0
        fr[f'l0{k}'] = project(cam, lx((0, 0.07, 0.05))); fr[f'l1{k}'] = project(cam, lx((L, -0.07, 0.05)))
    fr['pg0'] = project(cam, lift((-W / 2, H, D / 2))); fr['pg1'] = project(cam, lift((W / 2, 0, D / 2)))
    fr['pb0'] = project(cam, lift((0, H, 0))); fr['pb1'] = project(cam, lift((0, 0, 0)))
    fr['sg0'] = project(cam, sheet_xf((-sw / 2, sh, 0))); fr['sg1'] = project(cam, sheet_xf((sw / 2, 0, 0)))
    fr['fg0'] = project(cam, hinge_xf((-h, h, 0.035))); fr['fg1'] = project(cam, hinge_xf((h, -h, 0.035)))
    # orange point light at (0.5, 1.9, 0.5): warm spot on the page and the flap
    fr['lc'] = project(cam, lift((0.45, 1.75, D / 2))); fr['lr'] = 1.25 * px_per_unit(cam, lift((0.45, 1.75, D / 2)))
    fr['glowc'] = project(cam, [0.3, 1.9, -0.2]); fr['glowr'] = 0.65 * px_per_unit(cam, [0.3, 1.9, -0.2])
    fr['contact'] = ell2(cam, np.array([0, 0, 0]), np.array([W / 2 + 0.35, 0, 0]), np.array([0, 0, D / 2 + 0.3]))
    hit = lambda P: np.array([P[0] - P[1] * KEYL[0] / KEYL[1], 0, P[2] - P[1] * KEYL[2] / KEYL[1]])
    vax = hit(lift((0, H, 0))) - hit(lift((0, 0, 0)))
    c0 = (hit(lift((0, H, 0))) + hit(lift((0, 0, 0)))) / 2
    fr['keysh'] = ell2(cam, c0, np.array([W / 2 + 0.25, 0, 0]), vax / 2 + vax / np.linalg.norm(vax) * 0.25)
    fr['fglow'] = ell2(cam, np.array([0, 0, -0.3]), np.array([1.6, 0, 0]), np.array([0, 0, 1.3]))
    fr['ly'] = ly
    fr['sheet_on'] = 100 if s > 0.002 else 0
    frames.append(fr)

SW = {k: fix_winding(frames, k) for k in ('page', 'sheet', 'flap', 'line0', 'line1')}
T = Tracks(frames)
S = lambda fr: fr['s']
warm = lambda key: gf([(0, '#ff9a3c'), (1, '#ff9a3c')], T.val(lambda fr: fr['lc'], 1.0), T.val(lambda fr: list(np.array(fr['lc']) + [fr['lr'], 0]), 1.0), t=2,
                      ops=[(0, 0.38), (0.55, 0.14), (1, 0)], o=T.val(lambda fr: 100 * fr['s'], 1.0))
layers = []
# folded corner (on top of everything)
layers.append(layer(0, "flap face", [face_group(T, 'flap', [(0, '#dcdee2'), (1, '#a9acb3')], lambda fr: fr['fg0'], lambda fr: fr['fg1'], SW['flap'], extra=[warm('flap')])], OP))
layers.append(layer(0, "flap side", [body_group(T, 'flap', [(0, '#c4c7cd'), (1, '#8f939a')], lambda fr: fr['fg0'], lambda fr: fr['fg1'], SW['flap'])], OP))
# text lines
for k in (0, 1):
    on = T.val(lambda fr, k=k: fr[f'on{k}'], 0, hold=True)
    layers.append(layer(0, f"line{k} face", [face_group(T, f'line{k}', ORANGE_FACE, lambda fr, k=k: fr[f'l0{k}'], lambda fr, k=k: fr[f'l1{k}'], SW[f'line{k}'], stroke=False)], OP, o=on))
    layers.append(layer(0, f"line{k} side", [body_group(T, f'line{k}', ORANGE_BODY, lambda fr, k=k: fr[f'l0{k}'], lambda fr, k=k: fr[f'l1{k}'], SW[f'line{k}'])], OP, o=on))
# page
layers.append(layer(0, "page face", [face_group(T, 'page', SILVER_FACE, lambda fr: fr['pg0'], lambda fr: fr['pg1'], SW['page'], extra=[warm('page')])], OP))
layers.append(layer(0, "page body", [body_group(T, 'page', SILVER_BODY, lambda fr: fr['pb0'], lambda fr: fr['pb1'], SW['page'])], OP))
# glowing orange sheet behind the page
sheet_on = T.val(lambda fr: fr['sheet_on'], 0, hold=True)
layers.append(layer(0, "sheet face", [face_group(T, 'sheet', ORANGE_FACE, lambda fr: fr['sg0'], lambda fr: fr['sg1'], SW['sheet'], stroke=False)], OP, o=sheet_on))
layers.append(layer(0, "sheet side", [body_group(T, 'sheet', ORANGE_BODY, lambda fr: fr['sg0'], lambda fr: fr['sg1'], SW['sheet'])], OP, o=sheet_on))
layers.append(layer(0, "glow", [radial(T, lambda fr: fr['glowc'], lambda fr: fr['glowr'], '#ff7a18', [(0, 0.3), (1, 0)])], OP, o=T.val(lambda fr: 100 * fr['s'], 1.0)))
fg = shadow_grp(T, lambda fr: fr['fglow'], [(0, 0.14), (1, 0)], "fglow"); fg["it"][1]["g"] = grad([(0, '#ff7a18'), (1, '#ff7a18')], [(0, 0.14), (1, 0)])
layers.append(layer(0, "floor glow", [fg], OP, o=T.val(lambda fr: 100 * fr['s'], 1.0)))
layers.append(layer(0, "contact shadow", [shadow_grp(T, lambda fr: fr['contact'], [(0, 0.2), (0.5, 0.08), (1, 0)])], OP,
                    o=T.val(lambda fr: 100 - 50 * fr['ly'] / 0.16, 1.0)))
layers.append(layer(0, "key shadow", [shadow_grp(T, lambda fr: fr['keysh'], [(0, 0.16), (0.55, 0.07), (1, 0)])], OP,
                    o=T.val(lambda fr: 100 - 35 * fr['ly'] / 0.16, 1.0)))
n = write(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lottie/i4/document.json', "Document 2.5D", layers, OP)
print('bytes', n)
