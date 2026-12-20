"""2.5D animated glyph icons as Lottie.
Each part of a glyph is a flat face plus a side made of stacked copies (repeater) along the depth
direction of the current tilt. Paths stay static; only transforms, the depth offset and a few
opacities are keyed, so files stay small. One play is 72 frames at 60 fps (1.2 s), frontal at rest."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/home/claude/lot25')
from lib import fit_track, to_kfs, r1, sv, gf, fl, stk, shp, grp, tr, grad, e_io, e_io5, e_out, e_back, seg, bell, smooth, clamp01, TAU
from glyph import islands, Sub

FR, NF, SZ = 60, 72, 512
S = 15.0                 # px per icon unit (24 units -> 360 px)
DEPTH = 2.1              # thickness in icon units
LK = np.array([-0.45, 0.35, 1.0]); LK /= np.linalg.norm(LK)
SILVER_FACE = [(0, '#fbfbfc'), (0.5, '#e2e4e8'), (1, '#b5b8bf')]
SILVER_SIDE = [(0, '#c4c7cd'), (1, '#7d8088')]
ORANGE_FACE = [(0, '#ffb15a'), (0.5, '#ff8a2a'), (1, '#ff6512')]
ORANGE_SIDE = [(0, '#f26c1e'), (1, '#c9470a')]
LINE_FACE = [(0, '#eceef1'), (0.5, '#cfd2d7'), (1, '#a4a8b0')]
LINE_SIDE = [(0, '#b2b5bc'), (1, '#6e7179')]
MATS = {'silver': (SILVER_FACE, SILVER_SIDE), 'orange': (ORANGE_FACE, ORANGE_SIDE), 'line': (LINE_FACE, LINE_SIDE)}
def thickness(subs):
    from shapely.ops import unary_union
    g = unary_union([s_.poly for s_ in subs[:1]]).difference(unary_union([s_.poly for s_ in subs[1:]])) if len(subs) > 1 else subs[0].poly
    return 2 * g.area / max(g.length, 1e-6)

def ease_pose(u, a=0.05, b=0.4, c=0.62, d=1.0):
    """0 -> 1 -> 0 with an eased rise and a settle that overshoots a little"""
    up = e_out(seg(u, a, b)) if u < c else 1.0
    if u >= c:
        x = seg(u, c, d)
        up = 1 - e_back(x) if x < 1 else 0.0
    return up
def tilt_std(u, az=0.5, el=0.36):
    k = ease_pose(u)
    return az * k, el * k, 0.0
def R3(yaw, pitch, roll=0.0):
    cy, sy_ = math.cos(-yaw), math.sin(-yaw); cp, sp = math.cos(pitch), math.sin(pitch); cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Rz @ Rx @ Ry
def screen_lin(R):
    """2x2 map from glyph plane (x right, y down) to screen (x right, y down)"""
    ex = R @ np.array([1.0, 0, 0]); ey = R @ np.array([0, -1.0, 0])
    return np.array([[ex[0], ey[0]], [-ex[1], -ey[1]]])
def depth_vec(R, units):
    z = R @ np.array([0, 0, -units * S]); return np.array([z[0], -z[1]])
def decompose(A):
    """A = R(r) . [[1, -tan sk], [0, 1]] . diag(sx, sy)  (lottie-web order, skew axis 0)"""
    r = math.atan2(A[1, 0], A[0, 0])
    c, s = math.cos(-r), math.sin(-r)
    U = np.array([[c, -s], [s, c]]) @ A
    sx, sy = U[0, 0], U[1, 1]
    sk = math.atan2(-U[0, 1], sy) if abs(sy) > 1e-9 else 0.0
    return math.degrees(r), sx, sy, math.degrees(math.atan(-U[0, 1] / sy)) if abs(sy) > 1e-9 else 0.0
def lottie_M(r, sx, sy, sk):
    r = math.radians(r); c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s], [s, c]]) @ np.array([[1, -math.tan(math.radians(sk))], [0, 1]]) @ np.diag([sx, sy])

def eo(item): item["r"] = 2; return item
def vtrack(vals, tol):
    vals = [np.atleast_1d(np.array(v, float)) for v in vals]
    if all(np.allclose(v, vals[0], atol=1e-4) for v in vals): return {"a": 0, "k": [r1(x) for x in vals[0]]}
    return {"a": 1, "k": to_kfs(fit_track(vals, tol), lambda x: [r1(a) for a in x])}
def vtrack3(vals, tol):
    """like vtrack but with 3 decimals (scales near 1)"""
    vals = [np.atleast_1d(np.array(v, float)) for v in vals]
    enc = lambda x: [round(float(a), 3) for a in x]
    if all(np.allclose(v, vals[0], atol=1e-5) for v in vals): return {"a": 0, "k": enc(vals[0])}
    return {"a": 1, "k": to_kfs(fit_track(vals, tol), enc)}
def htrack(vals):
    ks, last = [], None
    for t, v in enumerate(vals):
        v = [r1(x) for x in np.atleast_1d(v)]
        if last is None or v != last: ks.append({"t": t, "s": v, "h": 1}); last = v
    return {"a": 1, "k": ks} if len(ks) > 1 else {"a": 0, "k": ks[0]["s"]}

# ---------- geometry ----------
def sub_path(sub, solid_holes=()):
    return shp({"a": 0, "k": sub.lottie(np.eye(2) * S, (-12 * S, -12 * S))})
def circle_sub(cx, cy, r):
    from svgpathtools import parse_path
    d = f"M{cx + r},{cy} A{r},{r} 0 1,1 {cx - r},{cy} A{r},{r} 0 1,1 {cx + r},{cy} Z"
    from glyph import to_cubics
    return Sub([c for seg_ in parse_path(d) for c in to_cubics(seg_)])
def path_sub(d):
    from svgpathtools import parse_path
    from glyph import to_cubics
    return Sub([c for seg_ in parse_path(d) for c in to_cubics(seg_)])

class Part:
    def __init__(self, name, subs, mat='silver', z=0.0, pivot=None, motion=None, depth=DEPTH, sweep=None, glow=None, glow_color='#ffd08a'):
        if pivot is None:
            xs = [b for s_ in subs for b in (s_.bbox[0], s_.bbox[2])]; ys = [b for s_ in subs for b in (s_.bbox[1], s_.bbox[3])]
            pivot = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        self.glow_color = glow_color
        if mat == 'silver' and thickness(subs) < 2.6: mat = 'line'
        self.name, self.subs, self.mat, self.z, self.pivot = name, subs, mat, z, np.array(pivot, float)
        self.motion = motion or (lambda u: {})
        self.depth = depth
        self.sweep = (mat in ('silver', 'line')) if sweep is None else sweep
        self.glow = glow

def parts_from(name):
    """subs and islands of a glyph: returns (subs, islands) for building parts"""
    return islands(name)

# ---------- build ----------
def build(name, parts, tilt=tilt_std, bob=None, out=None, shadow=True):
    us = [t / NF for t in range(NF + 1)]
    frames = []
    for u in us:
        yaw, pitch, roll = tilt(u)
        R = R3(yaw, pitch, roll)
        A = screen_lin(R)
        n = R @ np.array([0, 0, 1.0])
        fr = dict(A=A, R=R, shade=26 * (1 - max(0.0, float(abs(n[2]) * (n @ LK) / max(abs(n[2]), 1e-6)))) * 1.0, by=(bob(u) if bob else 0.0), back=bool(n[2] < 0))
        for P in parts:
            m = dict(tx=0.0, ty=0.0, rot=0.0, sx=1.0, sy=1.0, op=1.0); m.update(P.motion(u))
            ang = math.radians(m['rot']); c, s = math.cos(ang), math.sin(ang)
            Ml = np.array([[c, -s], [s, c]]) @ np.diag([max(abs(m['sx']), 1e-3) * np.sign(m['sx'] or 1), max(abs(m['sy']), 1e-3) * np.sign(m['sy'] or 1)])
            d = depth_vec(R, P.depth)
            raise_ = -depth_vec(R, P.z) * 1.0      # raised parts sit in front of the base plane
            AM = A @ Ml
            nc = int(min(32, max(1, math.ceil(np.linalg.norm(d) / 0.85) + 1)))
            step = (np.linalg.solve(AM, d) / (nc - 1)) if nc > 1 else np.zeros(2)
            if P.z > 0 and n[2] < 0.05: m['op'] = 0.0
            fr['p:' + P.name] = dict(m=m, d=d, nc=nc, step=step, raise_=np.linalg.solve(A, raise_))
        frames.append(fr)
    # tilt group transform
    dec = [decompose(fr['A']) for fr in frames]
    rot = [d_[0] for d_ in dec]
    for k in range(1, len(rot)):            # keep the angle continuous
        while rot[k] - rot[k - 1] > 180: rot[k] -= 360
        while rot[k] - rot[k - 1] < -180: rot[k] += 360
    T_tilt = tr(p=vtrack([[SZ / 2, SZ / 2 + fr['by'] * S] for fr in frames], 0.3), r=vtrack(rot, 0.05),
                s=vtrack3([[100 * d_[1], 100 * d_[2]] for d_ in dec], 0.04), sk=vtrack3([d_[3] for d_ in dec], 0.04))
    def part_tr(P):
        piv = (P.pivot - 12) * S
        return dict(a=sv([r1(piv[0]), r1(piv[1])]),
                    p=vtrack([piv + np.array([fr['p:' + P.name]['m']['tx'], fr['p:' + P.name]['m']['ty']]) * S + fr['p:' + P.name]['raise_'] for fr in frames], 0.3),
                    r=vtrack([fr['p:' + P.name]['m']['rot'] for fr in frames], 0.1),
                    s=vtrack3([[100 * fr['p:' + P.name]['m']['sx'], 100 * fr['p:' + P.name]['m']['sy']] for fr in frames], 0.1),
                    o=vtrack([100 * fr['p:' + P.name]['m']['op'] for fr in frames], 0.5))
    G0, G1 = [-12 * S, -12 * S], [12 * S, 12 * S]
    def face_items(P):
        fs, ss = MATS[P.mat]
        items = [sub_path(s) for s in P.subs]
        items.append(stk('#ffffff', 55, 1.2))
        items.append(eo(fl('#15161b', vtrack([fr['shade'] for fr in frames], 0.6))))
        if P.sweep:
            def band(u):
                x = seg(u, 0.12, 0.86); return -1.0 + 2.0 * e_io(x)
            pos = [band(u) for u in us]
            items.append(eo(gf([(0, '#fff3e6'), (1, '#fff3e6')], vtrack([[x * 420 - 350, x * 420 - 350] for x in pos], 0.5),
                            vtrack([[x * 420 + 350, x * 420 + 350] for x in pos], 0.5), ops=[(0, 0), (0.3, 0), (0.5, 0.34), (0.7, 0), (1, 0)])))
        if P.glow is not None:
            items.append(eo(fl(P.glow_color, vtrack([100 * P.glow(u) for u in us], 0.5))))
        # static gradient ends are not painted on lottie-web's very first frame: key them (imperceptibly) so they are
        items.append(eo(gf(fs, {"a": 1, "k": [{"t": 0, "s": G0, "o": {"x": 0.33, "y": 0}, "i": {"x": 0.67, "y": 1}}, {"t": NF, "s": [G0[0] + 0.01, G0[1]]}]},
                           {"a": 1, "k": [{"t": 0, "s": G1, "o": {"x": 0.33, "y": 0}, "i": {"x": 0.67, "y": 1}}, {"t": NF, "s": [G1[0] + 0.01, G1[1]]}]})))
        # seen from the back, the visible cap is the far end of the stack
        far = [fr['p:' + P.name]['step'] * (fr['p:' + P.name]['nc'] - 1) if fr['back'] else np.zeros(2) for fr in frames]
        if any(fr['back'] for fr in frames):
            return [grp('cap', items, p=htrack([[r1(a), r1(b)] for a, b in far]))]
        return items
    def side_items(P):
        fs, ss = MATS[P.mat]
        rep = {"ty": "rp", "nm": "depth", "c": htrack([fr['p:' + P.name]['nc'] for fr in frames]), "o": sv(0), "m": 2,
               "tr": {"ty": "tr", "p": vtrack([fr['p:' + P.name]['step'] for fr in frames], 0.02), "a": sv([0, 0]), "s": sv([100, 100]), "r": sv(0), "so": sv(100), "eo": sv(100)}}
        return [sub_path(s) for s in P.subs] + [eo(gf(ss, sv([0, G0[1]]), sv([0, G1[1]]))), rep]
    raised = sorted([P for P in parts if P.z > 0], key=lambda P: -P.z)
    base = [P for P in parts if P.z <= 0]
    # lottie-web skips painting shapes that share a layer with a repeater on the first frame,
    # so faces and sides live in separate layers
    def mklayer(nm, items):
        return {"ddd": 0, "ind": 0, "ty": 4, "nm": nm, "sr": 1, "ks": {"o": sv(100), "r": sv(0), "p": sv([0, 0, 0]), "a": sv([0, 0, 0]), "s": sv([100, 100, 100])},
                "ao": 0, "shapes": [grp('tilt', items, **T_tilt)], "ip": 0, "op": NF + 1, "st": 0, "bm": 0}
    layers = []
    for P in raised:
        layers.append(mklayer(P.name + ' face', [grp(P.name, face_items(P), **part_tr(P))]))
        layers.append(mklayer(P.name + ' side', [grp(P.name, side_items(P), **part_tr(P))]))
    layers.append(mklayer('faces', [grp(P.name, face_items(P), **part_tr(P)) for P in base]))
    # one layer per depth stack: lottie-web draws only the last repeater group of a layer
    for P in base: layers.append(mklayer(P.name + ' side', [grp(P.name, side_items(P), **part_tr(P))]))
    if shadow:
        sh_items = [grp(P.name, [sub_path(s) for s in P.subs] + [eo(fl('#000000'))], **part_tr(P)) for P in base]
        T_sh = dict(T_tilt); T_sh = tr(p=vtrack([[SZ / 2 + 4, SZ / 2 + 22 + fr['by'] * S * 0.3] for fr in frames], 0.3), r=T_tilt['r'], s=T_tilt['s'], sk=T_tilt['sk'])
        blur = {"ty": 29, "nm": "Gaussian Blur", "np": 3, "mn": "ADBE Gaussian Blur 2", "ix": 1, "en": 1,
                "ef": [{"ty": 0, "nm": "Blurriness", "mn": "ADBE Gaussian Blur 2-0001", "ix": 1, "v": sv(34)},
                       {"ty": 7, "nm": "Blur Dimensions", "mn": "ADBE Gaussian Blur 2-0002", "ix": 2, "v": sv(1)},
                       {"ty": 7, "nm": "Repeat Edge Pixels", "mn": "ADBE Gaussian Blur 2-0003", "ix": 3, "v": sv(0)}]}
        layers.append({"ddd": 0, "ind": 0, "ty": 4, "nm": "shadow", "sr": 1, "ks": {"o": sv(11), "r": sv(0), "p": sv([0, 0, 0]), "a": sv([0, 0, 0]), "s": sv([100, 100, 100])},
                       "ao": 0, "shapes": [grp('shadow', sh_items, **T_sh)], "ip": 0, "op": NF + 1, "st": 0, "bm": 0, "ef": [blur]})
    for k, L in enumerate(layers): L["ind"] = k + 1
    anim = {"v": "5.12.2", "fr": FR, "ip": 0, "op": NF + 1, "w": SZ, "h": SZ, "nm": name, "ddd": 0, "assets": [], "layers": layers, "markers": []}
    s = json.dumps(anim, separators=(',', ':'))
    if out: open(out, 'w').write(s)
    return len(s)

# self-check of the decomposition against lottie-web's measured matrix (s=200,50 r=30 sk=20 sa=0)
_A = lottie_M(30, 2, 0.5, 20)
_d = decompose(_A); assert np.allclose(lottie_M(*_d), _A), (_d, _A)
