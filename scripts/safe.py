"""Safe icon (icons.js buildSafe, full-size door swing) as 2.5D Lottie."""
import sys; sys.path.insert(0, '/home/claude/lot25')
from lib import *

OP = 300
W, H, D, WALL, FOOT, DOOR = 1.9, 1.7, 1.26, 0.12, 0.16, 0.16
CY = FOOT + H / 2
OPEN = 1.92
VIEW = dict(cy=(FOOT + H) / 2, R1=12.6, tx=-0.8)
KEYL = np.array([-2.6, 10, 3.8])
IA, IB = (W - 2 * WALL) / 2, (H - 2 * WALL) / 2      # opening half sizes
ZF, ZB = D / 2, 0.02 - (D - 0.12) / 2                 # opening plane, back of the lining
FLOOR_Y = FOOT + WALL
TOP_Y = FLOOR_Y + 0.058 + 3 * 0.125 + 0.36
I3 = np.eye(3)

def ell2(cam, c3, a1, a2):
    c2 = project(cam, c3); M = np.column_stack([project(cam, c3 + a1) - c2, project(cam, c3 + a2) - c2])
    U_, S_, Vt = np.linalg.svd(M); return c2, S_[0], S_[1], math.degrees(math.atan2(U_[1, 0], U_[0, 0]))
def euler_xyz(x, y, z): return rot('x', x) @ rot('y', y) @ rot('z', z)
def ring(cam, xf, ro, ri, z):
    return proj_path(cam, xf, corners_to_vio(circ(ro)), z), rev_vio(proj_path(cam, xf, corners_to_vio(circ(ri)), z))

SHELL = rrect(W, H, 0.2)
frames = []
for t in range(OP + 1):
    u = (t % OP) / OP
    cam = camera(u, **VIEW)
    spin = e_io(seg(u, 0.2, 0.36)) - e_io(seg(u, 0.74, 0.9))
    op_ = bell(u, 0.31, 0.47, 0.64, 0.79, e_back, e_io)
    lit = bell(u, 0.31, 0.42, 0.66, 0.78)
    flt = seg(u, 0.3, 0.8)
    fr = dict(t=t, lit=lit, open=op_)
    world = lambda p: np.asarray(p, float)
    shell_xf = xform(I3, [0, CY, 0])
    fr['shell'] = prism(cam, shell_xf, SHELL, D, 0.05)
    # front frame of the shell: outer cap minus the opening
    outer = proj_path(cam, shell_xf, corners_to_vio(rrect(W, H, 0.2, inset=0.05)), ZF)
    hole = proj_path(cam, shell_xf, corners_to_vio(rrect(2 * IA, 2 * IB, 0.11)), ZF)
    fr['frame_o'], fr['frame_i'], fr['opening'] = outer, rev_vio(hole), hole
    for k, x in enumerate((-0.56, 0.56)):
        fr[f'foot{k}'] = prism(cam, xform(I3, [x, (FOOT + 0.06) / 2, 0]), rrect(0.36, FOOT + 0.06, 0.05), 0.7, 0.03)
    # lining walls (inside faces that look at the camera)
    P = lambda x, y, z: project(cam, [x, CY + y, z])
    walls = {'back': ([(-IA, -IB, ZB), (IA, -IB, ZB), (IA, IB, ZB), (-IA, IB, ZB)], np.array([0, 0, 1.0])),
             'left': ([(-IA, -IB, ZF), (-IA, IB, ZF), (-IA, IB, ZB), (-IA, -IB, ZB)], np.array([1.0, 0, 0])),
             'right': ([(IA, -IB, ZF), (IA, -IB, ZB), (IA, IB, ZB), (IA, IB, ZF)], np.array([-1.0, 0, 0])),
             'floor': ([(-IA, -IB, ZF), (-IA, -IB, ZB), (IA, -IB, ZB), (IA, -IB, ZF)], np.array([0, 1.0, 0])),
             'ceil': ([(-IA, IB, ZF), (IA, IB, ZF), (IA, IB, ZB), (-IA, IB, ZB)], np.array([0, -1.0, 0]))}
    for nm, (q, n) in walls.items():
        c = np.mean([[a, CY + b, z] for a, b, z in q], 0)
        fr['w_' + nm] = [P(*p) for p in q]
        fr['won_' + nm] = 100 if (cam[0] - c) @ n > 0 else 0
    fr['inl'] = project(cam, [0, CY + 0.2, 0.25]); fr['inr'] = 1.35 * px_per_unit(cam, [0, CY + 0.2, 0.25])
    # coins: stack of three lying flat, one floating above
    coins = []
    for i, (x, z) in enumerate([(0.1, 0.02), (0.14, -0.03), (0.08, 0.03)]):
        coins.append(xform(rot('x', -math.pi / 2) @ rot('z', i * 0.7), [x, FLOOR_Y + 0.058 + i * 0.125, z + 0.05]))
    coins.append(xform(euler_xyz(-0.5, 0.45 + math.sin(flt * TAU) * 0.35 * lit, 0.2), [0.13, TOP_Y + math.sin(flt * TAU) * 0.035, 0.1]))
    for i, cx in enumerate(coins):
        Pc = prism(cam, cx, circ(0.31), 0.11, 0.045, cap=circ(0.31, inset=0.04))
        fr[f'coin{i}'] = Pc
        zf = 0.058 if Pc['front'] else -0.058
        fr[f'cr{i}'] = ring(cam, cx, 0.215, 0.175, zf)
        fr[f'cd{i}'] = proj_path(cam, cx, corners_to_vio(circ(0.095)), zf)
        fr[f'cg{i}'] = (project(cam, cx((-0.22, 0.22, zf))), project(cam, cx((0.22, -0.22, zf))))
    # door hinged on its left edge, opening towards the camera
    hinge = xform(rot('y', -op_ * OPEN), [-W / 2, CY, D / 2 + DOOR / 2 + 0.012])
    door_xf = chain(hinge, xform(I3, [W / 2, 0, 0]))
    fr['door'] = prism(cam, door_xf, rrect(W, H, 0.2), DOOR, 0.055, cap=rrect(W, H, 0.2, inset=0.05))
    fr['plate'] = prism(cam, door_xf, rrect(W - 2 * WALL - 0.06, H - 2 * WALL - 0.06, 0.09), 0.05, 0.02, z0=-DOOR / 2 - 0.02,
                        cap=rrect(W - 2 * WALL - 0.06, H - 2 * WALL - 0.06, 0.09, inset=0.02))
    dfront = fr['door']['front']
    fr['dfront'] = 100 if dfront else 0; fr['dback'] = 100 - fr['dfront']
    fr['dg0'] = project(cam, door_xf((-W / 2 if dfront else W / 2, H / 2, DOOR / 2 if dfront else -DOOR / 2)))
    fr['dg1'] = project(cam, door_xf((W / 2 if dfront else -W / 2, -H / 2, DOOR / 2 if dfront else -DOOR / 2)))
    fr['dwarm'] = project(cam, door_xf((-W / 2 + 0.3, 0.2, -DOOR / 2))); fr['dwr'] = 1.6 * px_per_unit(cam, door_xf((0, 0, 0)))
    # dial: stand, spokes, ring, hub
    dial = chain(hinge, xform(I3, [W / 2 - 0.38, 0, DOOR / 2]))
    wheel = chain(dial, xform(rot('z', -spin * TAU * 1.25), [0, 0, 0.11]))
    fr['stand'] = prism(cam, dial, circ(0.2), 0.06, 0.01, z0=0.03)
    still = chain(dial, xform(I3, [0, 0, 0.11]))      # ring and hub are round: their turn does not show
    fr['ringp'] = prism(cam, still, circ(0.33), 0.11, 0.04, cap=circ(0.33, inset=0.035))
    fr['ringh'] = rev_vio(proj_path(cam, still, corners_to_vio(circ(0.2 + 0.03)), 0.055))
    fr['hub'] = prism(cam, still, circ(0.085), 0.15, 0.04, cap=circ(0.085, inset=0.03))
    for i in range(3):
        sx = chain(wheel, xform(rot('z', i / 3 * math.pi + 0.3), [0, 0, 0]))
        fr[f'spoke{i}'] = proj_path(cam, sx, corners_to_vio(rrect(0.064, 0.424, 0.032)), 0.03)
    fr['dl0'] = project(cam, dial((-0.33, 0.33, 0.17))); fr['dl1'] = project(cam, dial((0.33, -0.33, 0.17)))
    # handle bar
    hnd = chain(hinge, xform(rot('z', -spin * 1.2), [W / 2 + 0.48, 0, DOOR / 2]))
    fr['hstand'] = prism(cam, chain(hinge, xform(I3, [W / 2 + 0.48, 0, DOOR / 2])), circ(0.06), 0.08, 0.01, z0=0.04)
    fr['bar'] = prism(cam, hnd, rrect(0.136, 0.636, 0.068), 0.136, 0.05, z0=0.115, cap=rrect(0.136, 0.636, 0.068, inset=0.03))
    fr['hb0'] = project(cam, hnd((0, 0.32, 0.18))); fr['hb1'] = project(cam, hnd((0, -0.32, 0.18)))
    # gradients for the shell
    fr['sg0'] = project(cam, [-W / 2, CY + H / 2, ZF]); fr['sg1'] = project(cam, [W / 2, CY - H / 2, ZF])
    fr['sb0'] = project(cam, [0, CY + H / 2, 0]); fr['sb1'] = project(cam, [0, FOOT, 0])
    fr['glowc'] = project(cam, [-0.1, CY, D / 2 + 0.2]); fr['glowr'] = 1.7 * px_per_unit(cam, [-0.1, CY, D / 2 + 0.2])
    fr['fglow'] = ell2(cam, np.array([-0.3, 0, 1.3]), np.array([2.0, 0, 0]), np.array([0, 0, 1.5]))
    fr['contact'] = ell2(cam, np.array([0, 0, 0]), np.array([W / 2 + 0.3, 0, 0]), np.array([0, 0, D / 2 + 0.3]))
    hit = lambda Q: np.array([Q[0] - Q[1] * KEYL[0] / KEYL[1], 0, Q[2] - Q[1] * KEYL[2] / KEYL[1]])
    a, b = hit([0, FOOT + H, 0]), hit([0, 0, 0])
    vax = (a - b) / 2
    fr['keysh'] = ell2(cam, (a + b) / 2, np.array([W / 2 + 0.3, 0, 0]), vax + vax / np.linalg.norm(vax) * 0.5 + np.array([0, 0, -0.3]))
    fr['inside'] = 100 if op_ > 0.003 else 0
    fr['hingeq'] = [project(cam, [-W / 2 + 0.03, CY - H / 2 + 0.2, ZF - 0.03]), project(cam, [-W / 2 + 0.03, CY + H / 2 - 0.2, ZF - 0.03]),
                    project(cam, door_xf((-W / 2 + 0.02, H / 2 - 0.2, 0))), project(cam, door_xf((-W / 2 + 0.02, -H / 2 + 0.2, 0)))]
    frames.append(fr)

DETAIL = ['bar', 'hstand', 'stand', 'ringp', 'ringh', 'hub', 'spoke0', 'spoke1', 'spoke2', 'hb0', 'hb1', 'dl0', 'dl1']
freeze(frames, DETAIL, lambda fr: fr['dfront'] > 0)
freeze(frames, ['plate', 'dwarm'], lambda fr: fr['dback'] > 0)
INNER = [k for k in frames[0] if k.startswith(('coin', 'cr', 'cd', 'cg', 'w_', 'inl', 'inr'))]
freeze(frames, INNER, lambda fr: fr['inside'] > 0)
PR = ['shell', 'foot0', 'foot1', 'coin0', 'coin1', 'coin2', 'coin3', 'door', 'plate', 'stand', 'ringp', 'hub', 'hstand', 'bar']
SW = {k: fix_winding(frames, k) for k in PR}
T = Tracks(frames)
L_ = lambda fr: fr['lit']
METAL_FACE = [(0, '#eef0f3'), (1, '#b9bcc3')]
METAL_BODY = [(0, '#c9ccd2'), (1, '#8e9199')]
COIN_FACE = [(0, '#ffcf70'), (0.5, '#ffa93a'), (1, '#ff8a26')]
COIN_BODY = [(0, '#ee6a1c'), (1, '#d9520e')]
layers = []
front_on = T.val(lambda fr: fr['dfront'], 0, hold=True); back_on = T.val(lambda fr: fr['dback'], 0, hold=True)
# ---- door front details: handle, dial ----
hd = [face_group(T, 'bar', METAL_FACE, lambda fr: fr['hb0'], lambda fr: fr['hb1'], SW['bar'], stroke=False, nm='bar face', tol=2.0),
      body_group(T, 'bar', METAL_BODY, lambda fr: fr['hb0'], lambda fr: fr['hb1'], SW['bar'], nm='bar side', tol_h=2.0)]
layers.append(layer(0, "handle", hd, OP, o=front_on))
dl0, dl1 = (lambda fr: fr['dl0']), (lambda fr: fr['dl1'])
dial = [face_group(T, 'hub', METAL_FACE, dl0, dl1, SW['hub'], stroke=False, nm='hub face', tol=1.6),
        body_group(T, 'hub', METAL_BODY, dl0, dl1, SW['hub'], nm='hub side', tol_h=1.6),
        grp('ring face', [shp(T.path(lambda fr: fr['ringp']['face'], 1.6, breaks=SW['ringp'])), shp(T.path(lambda fr: fr['ringh'], 1.6, breaks=SW['ringp'])),
                          fl('#15161b', T.val(lambda fr: shade_of(fr['ringp']), 0.8)), gf(METAL_FACE, T.val(dl0, 3.0), T.val(dl1, 3.0))]),
        grp('spokes', [shp(T.path(lambda fr, i=i: fr[f'spoke{i}'], 2.5)) for i in range(3)] + [gf([(0, '#fbfbfc'), (1, '#c9ccd2')], T.val(dl0, 3.0), T.val(dl1, 3.0))]),
        face_group(T, 'stand', [(0, '#9a9ea6'), (1, '#6f737b')], dl0, dl1, SW['stand'], stroke=False, nm='stand face', tol=1.6),
        body_group(T, 'stand', METAL_BODY, dl0, dl1, SW['stand'], nm='stand side', tol_h=1.6),
        body_group(T, 'ringp', METAL_BODY, dl0, dl1, SW['ringp'], nm='ring side', tol_h=1.6)]
layers.append(layer(0, "dial", dial, OP, o=front_on))
# ---- door: inner plate on the back, then the door slab ----
dwarm = gf([(0, '#ff9a3c'), (1, '#ff9a3c')], T.val(lambda fr: fr['dwarm'], 1.0), T.val(lambda fr: list(np.array(fr['dwarm']) + [fr['dwr'], 0]), 1.0), t=2,
           ops=[(0, 0.32), (0.6, 0.1), (1, 0)], o=T.val(lambda fr: 100 * fr['lit'], 1.0))
layers.append(layer(0, "door plate", [face_group(T, 'plate', SILVER_FACE, lambda fr: fr['dg0'], lambda fr: fr['dg1'], SW['plate'], stroke=False, extra=[dwarm], nm='plate face'),
                                      body_group(T, 'plate', SILVER_BODY, lambda fr: fr['dg0'], lambda fr: fr['dg1'], SW['plate'], nm='plate side')], OP, o=back_on))
layers.append(layer(0, "door face", [face_group(T, 'door', SILVER_FACE, lambda fr: fr['dg0'], lambda fr: fr['dg1'], SW['door'])], OP))
layers.append(layer(0, "door body", [body_group(T, 'door', SILVER_BODY, lambda fr: fr['sb0'], lambda fr: fr['sb1'], SW['door'])], OP))
# ---- glow in front of the opening ----
layers.append(layer(0, "glow", [radial(T, lambda fr: fr['glowc'], lambda fr: fr['glowr'], '#ff8a30', [(0, 0.24), (1, 0)])], OP, o=T.val(lambda fr: 100 * fr['lit'], 1.0)))
# ---- shell front frame ----
layers.append(layer(0, "frame", [grp("frame", [shp(T.path(lambda fr: fr['frame_o'])), shp(T.path(lambda fr: fr['frame_i'])), stk('#ffffff', 60),
                                               fl('#15161b', T.val(lambda fr: shade_of(fr['shell']), 0.8)),
                                               gf(SILVER_FACE, T.val(lambda fr: fr['sg0'], 3.0), T.val(lambda fr: fr['sg1'], 3.0))])], OP))
# ---- interior, clipped to the opening ----
inner = []
cs = {0: '#e6e1da', 1: '#efe9e1'}
for i in (3, 2, 1, 0):
    ci = f'coin{i}'; cg0 = (lambda fr, i=i: fr[f'cg{i}'][0]); cg1 = (lambda fr, i=i: fr[f'cg{i}'][1])
    if i >= 2: inner.append(grp(f'coin{i} marks', [shp(T.path(lambda fr, i=i: fr[f'cr{i}'][0], breaks=SW[ci])), shp(T.path(lambda fr, i=i: fr[f'cr{i}'][1], breaks=SW[ci])),
                                         shp(T.path(lambda fr, i=i: fr[f'cd{i}'], breaks=SW[ci])), fl('#ffe14a', 92)]))
    inner.append(face_group(T, ci, COIN_FACE, cg0, cg1, SW[ci], stroke=False, nm=f'coin{i} face', tol=1.3))
    inner.append(body_group(T, ci, COIN_BODY, cg0, cg1, SW[ci], nm=f'coin{i} side', tol_h=1.3))
warm_in = gf([(0, '#ffc060'), (1, '#ffc060')], T.val(lambda fr: fr['inl'], 1.0), T.val(lambda fr: list(np.array(fr['inl']) + [fr['inr'], 0]), 1.0), t=2,
             ops=[(0, 0.32), (0.55, 0.1), (1, 0)], o=T.val(lambda fr: 100 * fr['lit'], 1.0))
inner.append(grp('inner light', [shp(T.path(lambda fr: fr['opening'])), warm_in]))
wall_col = {'back': '#ecebe9', 'left': '#f2efea', 'right': '#e6e5e3', 'floor': '#f6f5f3', 'ceil': '#dedcd9'}
wall_lit = {'back': '#fff6ec', 'left': '#ffd27e', 'right': '#fffaf4', 'floor': '#fffbf6', 'ceil': '#fff2e2'}
for nm in ('left', 'right', 'floor', 'ceil', 'back'):
    inner.append(grp('wall ' + nm, [shp(T.poly(lambda fr, nm=nm: fr['w_' + nm])), fl(wall_lit[nm], T.val(lambda fr: 100 * fr['lit'], 1.0)), fl(wall_col[nm])],
                     o=T.val(lambda fr, nm=nm: fr['won_' + nm], 0, hold=True)))
L = layer(0, "interior", inner, OP, o=T.val(lambda fr: fr['inside'], 0, hold=True))
L["hasMask"] = True
L["masksProperties"] = [{"inv": False, "mode": "a", "pt": T.path(lambda fr: fr['opening']), "o": sv(100), "x": sv(0), "nm": "opening"}]
layers.append(L)
# ---- shell body and feet; a dark crease fills the hinge gap behind them ----
HINGE_L = (layer(0, "hinge", [grp("crease", [shp(T.poly(lambda fr: fr['hingeq'], 1.0)), fl('#a3a6ad')])], OP, o=T.val(lambda fr: fr['inside'], 0, hold=True)))
layers.append(layer(0, "shell body", [body_group(T, 'shell', [(0, '#dcdee2'), (1, '#a3a6ad')], lambda fr: fr['sb0'], lambda fr: fr['sb1'], SW['shell'])], OP))
feet = []
for k in (0, 1):
    feet += [body_group(T, f'foot{k}', [(0, '#d5d8dd'), (1, '#9a9da4')], lambda fr: fr['sb0'], lambda fr: fr['sb1'], SW[f'foot{k}'], nm=f'foot{k}', tol_h=1.6)]
layers.append(layer(0, "feet", feet, OP))
layers.append(HINGE_L)
fg = shadow_grp(T, lambda fr: fr['fglow'], [(0, 0.16), (1, 0)], "fglow"); fg["it"][1]["g"] = grad([(0, '#ff7a18'), (1, '#ff7a18')], [(0, 0.16), (1, 0)])
layers.append(layer(0, "floor glow", [fg], OP, o=T.val(lambda fr: 100 * fr['lit'], 1.0)))
layers.append(layer(0, "contact shadow", [shadow_grp(T, lambda fr: fr['contact'], [(0, 0.22), (0.5, 0.09), (1, 0)])], OP))
layers.append(layer(0, "key shadow", [shadow_grp(T, lambda fr: fr['keysh'], [(0, 0.16), (0.55, 0.07), (1, 0)])], OP))
n = write(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lottie/i4/safe.json', "Safe 2.5D", layers, OP)
print('bytes', n)
