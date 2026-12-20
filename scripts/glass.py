"""Glass looks for the 2.5D Lottie glyph icons: frosted, crystal and amber.
Same motion engine as g25 (tilt + per-part transforms + repeater depth stacks); a glass part is drawn
as a translucent visible cap, a side band (the depth stack cut by an inverted matte of the cap),
rim and sweep highlights, and optionally the far cap seen through it. Frosted glass blurs what is
behind it through an alpha matte of the glass silhouette."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/home/claude/lot25')
from g25 import *
from lib import grad, ell, clamp01
import icons50 as I

G0, G1 = [-12 * S, -12 * S], [12 * S, 12 * S]
MATS['milk'] = ([(0, '#ffffff'), (0.55, '#f5f6f8'), (1, '#dfe2e8')], [(0, '#eceef2'), (1, '#b3b8c2')])

def kp(p):
    """a gradient end keyed by an invisible amount: lottie-web skips static ends on the first frame"""
    return {"a": 1, "k": [{"t": 0, "s": list(p), "o": {"x": 0.33, "y": 0}, "i": {"x": 0.67, "y": 1}}, {"t": NF, "s": [p[0] + 0.01, p[1]]}]}
def gsto(stops, s, e, w, ops=None):
    return {"ty": "gs", "o": sv(100), "w": sv(w), "g": grad(stops, ops), "s": s, "e": e, "t": 1, "lc": 2, "lj": 2, "ml": 4}
def blur(v):
    return {"ty": 29, "nm": "Gaussian Blur", "np": 3, "mn": "ADBE Gaussian Blur 2", "ix": 1, "en": 1,
            "ef": [{"ty": 0, "nm": "Blurriness", "mn": "ADBE Gaussian Blur 2-0001", "ix": 1, "v": sv(v)},
                   {"ty": 7, "nm": "Blur Dimensions", "mn": "ADBE Gaussian Blur 2-0002", "ix": 2, "v": sv(1)},
                   {"ty": 7, "nm": "Repeat Edge Pixels", "mn": "ADBE Gaussian Blur 2-0003", "ix": 3, "v": sv(0)}]}

class Scene:
    def __init__(self, parts, tilt=tilt_std, bob=None):
        self.parts = parts
        self.us = us = [t / NF for t in range(NF + 1)]
        frames = []
        for u in us:
            yaw, pitch, roll = tilt(u)
            R = R3(yaw, pitch, roll); A = screen_lin(R); n = R @ np.array([0, 0, 1.0])
            fr = dict(A=A, R=R, n=n, shade=26 * (1 - max(0.0, float(abs(n[2]) * (n @ LK) / max(abs(n[2]), 1e-6)))),
                      by=(bob(u) if bob else 0.0), back=bool(n[2] < 0))
            for P in parts:
                m = dict(tx=0.0, ty=0.0, rot=0.0, sx=1.0, sy=1.0, op=1.0); m.update(P.motion(u))
                ang = math.radians(m['rot']); c, s = math.cos(ang), math.sin(ang)
                Ml = np.array([[c, -s], [s, c]]) @ np.diag([max(abs(m['sx']), 1e-3), max(abs(m['sy']), 1e-3)])
                d = depth_vec(R, P.depth)
                AM = A @ Ml
                nc = int(min(32, max(1, math.ceil(np.linalg.norm(d) / 0.85) + 1)))
                step = (np.linalg.solve(AM, d) / (nc - 1)) if nc > 1 else np.zeros(2)
                if P.z > 0 and n[2] < 0.05: m['op'] = 0.0
                if getattr(P, 'ghost', 0): m['op'] = P.ghost * clamp01((-n[2] - 0.03) / 0.12)
                fr['p:' + P.name] = dict(m=m, nc=nc, step=step, far=np.linalg.solve(AM, d), raise_=np.linalg.solve(A, -depth_vec(R, P.z)))
            frames.append(fr)
        self.frames = frames
        self.any_back = any(fr['back'] for fr in frames)
        dec = [decompose(fr['A']) for fr in frames]
        rot = [d_[0] for d_ in dec]
        for k in range(1, len(rot)):
            while rot[k] - rot[k - 1] > 180: rot[k] -= 360
            while rot[k] - rot[k - 1] < -180: rot[k] += 360
        self.T = tr(p=vtrack([[SZ / 2, SZ / 2 + fr['by'] * S] for fr in frames], 0.3), r=vtrack(rot, 0.05),
                    s=vtrack3([[100 * d_[1], 100 * d_[2]] for d_ in dec], 0.04), sk=vtrack3([d_[3] for d_ in dec], 0.04))
        self.assets = []

    # ----- groups -----
    def ptr(self, P):
        piv = (P.pivot - 12) * S
        q = lambda fr: fr['p:' + P.name]
        return dict(a=sv([r1(piv[0]), r1(piv[1])]),
                    p=vtrack([piv + np.array([q(fr)['m']['tx'], q(fr)['m']['ty']]) * S + q(fr)['raise_'] for fr in self.frames], 0.3),
                    r=vtrack([q(fr)['m']['rot'] for fr in self.frames], 0.1),
                    s=vtrack3([[100 * q(fr)['m']['sx'], 100 * q(fr)['m']['sy']] for fr in self.frames], 0.1),
                    o=vtrack([100 * q(fr)['m']['op'] for fr in self.frames], 0.5))
    def cap_off(self, P, which):
        vals = []
        for fr in self.frames:
            far = fr['p:' + P.name]['far']
            near_is_far = fr['back'] if which == 'vis' else not fr['back']
            vals.append(far if near_is_far else np.zeros(2))
        if which == 'vis' and not self.any_back: return None
        return htrack([[r1(a), r1(b)] for a, b in vals]) if self.any_back else vtrack(vals, 0.25)
    def pg(self, P, items, cap=None):
        if cap:
            off = self.cap_off(P, cap)
            if off is not None: items = [grp('cap', items, p=off)]
        return grp(P.name, items, **self.ptr(P))
    def paths(self, P): return [sub_path(s) for s in P.subs]
    def stack(self, P, fills):
        q = lambda fr: fr['p:' + P.name]
        rep = {"ty": "rp", "nm": "depth", "c": htrack([q(fr)['nc'] for fr in self.frames]), "o": sv(0), "m": 2,
               "tr": {"ty": "tr", "p": vtrack([q(fr)['step'] for fr in self.frames], 0.02), "a": sv([0, 0]), "s": sv([100, 100]), "r": sv(0), "so": sv(100), "eo": sv(100)}}
        return self.pg(P, self.paths(P) + fills + [rep])

    # ----- layers -----
    def layer(self, nm, groups, o=100, ef=None, td=0, tt=0, T=None):
        L = {"ddd": 0, "ind": 0, "ty": 4, "nm": nm, "sr": 1,
             "ks": {"o": o if isinstance(o, dict) else sv(o), "r": sv(0), "p": sv([0, 0, 0]), "a": sv([0, 0, 0]), "s": sv([100, 100, 100])},
             "ao": 0, "shapes": [grp('tilt', groups, **(T or self.T))], "ip": 0, "op": NF + 1, "st": 0, "bm": 0}
        if ef: L["ef"] = ef
        if td: L["td"] = 1
        if tt: L["tt"] = tt
        return L
    def precomp(self, nm, layers, o=100, ef=None, tt=0):
        cid = f"comp_{len(self.assets)}"
        for k, L in enumerate(layers): L["ind"] = k + 1
        self.assets.append({"id": cid, "nm": nm, "layers": layers})
        L = {"ddd": 0, "ind": 0, "ty": 0, "nm": nm, "refId": cid, "sr": 1,
             "ks": {"o": o if isinstance(o, dict) else sv(o), "r": sv(0), "p": sv([0, 0, 0]), "a": sv([0, 0, 0]), "s": sv([100, 100, 100])},
             "ao": 0, "w": SZ, "h": SZ, "ip": 0, "op": NF + 1, "st": 0, "bm": 0}
        if ef: L["ef"] = ef
        if tt: L["tt"] = tt
        return L
    def solid_fill(self): return eo(fl('#000000'))

    # ----- solid (opaque) parts, as in g25 -----
    def solid_face(self, P):
        fs, ss = MATS[P.mat]
        items = self.paths(P) + [stk('#ffffff', 55, 1.2), eo(fl('#15161b', vtrack([fr['shade'] for fr in self.frames], 0.6)))]
        if P.glow is not None: items.append(eo(fl(P.glow_color, vtrack([100 * P.glow(u) for u in self.us], 0.5))))
        items.append(eo(gf(fs, kp(G0), kp(G1))))
        return self.pg(P, items, cap='vis')
    def solid_side(self, P):
        fs, ss = MATS[P.mat]
        return self.stack(P, [eo(gf(ss, kp([0, G0[1]]), kp([0, G1[1]])))])
    def solid_layers(self, P):
        return [self.layer(P.name + ' face', [self.solid_face(P)]), self.layer(P.name + ' side', [self.solid_side(P)])]

    # ----- glass pieces -----
    def sweep(self, peak=0.6, color='#ffffff', a=0.12, b=0.86, width=0.08):
        pos = [-1.0 + 2.0 * e_io(seg(u, a, b)) for u in self.us]
        return eo(gf([(0, color), (1, color)], vtrack([[x * 420 - 350, x * 420 - 350] for x in pos], 0.5),
                     vtrack([[x * 420 + 350, x * 420 + 350] for x in pos], 0.5),
                     ops=[(0, 0), (0.5 - width, 0), (0.5, peak), (0.5 + width, 0), (1, 0)]))
    def rim(self, w=3.2, ops=((0, 0.95), (0.42, 0.45), (1, 0.12)), color='#ffffff'):
        return gsto([(0, color), (1, color)], kp(G0), kp(G1), w, ops=list(ops))
    def sheen(self, P, c=(-5.5, -6.0), r=11.0, peak=0.5):
        """soft round light on the face, drifting against the tilt"""
        cs = []
        for fr in self.frames:
            n = fr['n']; cs.append([(c[0] - 9 * n[0]) * S, (c[1] + 9 * n[1]) * S])
        ends = [[a + r * S, b] for a, b in cs]
        return eo(gf([(0, '#ffffff'), (1, '#ffffff')], vtrack(cs, 0.5), vtrack(ends, 0.5), t=2, ops=[(0, peak), (1, 0)]))
    def band_pair(self, P, fills, o):
        """the visible side walls: depth stack minus the visible cap (inverted alpha matte)"""
        return [self.layer(P.name + ' cap matte', [self.pg(P, self.paths(P) + [self.solid_fill()], cap='vis')], td=1),
                self.layer(P.name + ' band', [self.stack(P, fills)], o=o, tt=2)]
    def silhouette_matte(self, P, nm='silhouette matte'):
        return self.layer(P.name + ' ' + nm, [self.stack(P, [self.solid_fill()])], td=1)
    def far_outline(self, P, color, o, w=2.4):
        return self.layer(P.name + ' far edge', [self.pg(P, self.paths(P) + [stk(color, o, w)], cap='hid')])
    def shadow(self, parts, o=10, color='#000000', bl=34, dy=22, dx=4, ring=None):
        paint = stk(color, 100, ring) if ring else eo(fl(color))
        items = [grp(P.name, self.paths(P) + [paint], **self.ptr(P)) for P in parts]
        T_sh = tr(p=vtrack([[SZ / 2 + dx, SZ / 2 + dy + fr['by'] * S * 0.3] for fr in self.frames], 0.3), r=self.T['r'], s=self.T['s'], sk=self.T['sk'])
        return self.layer('shadow', items, o=o, ef=[blur(bl)], T=T_sh)

    def write(self, name, layers, out):
        for k, L in enumerate(layers): L["ind"] = k + 1
        anim = {"v": "5.12.2", "fr": FR, "ip": 0, "op": NF + 1, "w": SZ, "h": SZ, "nm": name, "ddd": 0,
                "assets": self.assets, "layers": layers, "markers": []}
        s = json.dumps(anim, separators=(',', ':'))
        open(out, 'w').write(s)
        return len(s)

# ---------- the three looks ----------
def fixed_pt(sc, P, pt, cap=None):
    """a point given in tilt-plane coordinates (px), expressed in P's local frame for every frame,
    so gradients keep facing the light while the part spins or scales"""
    vals = []
    offs = None
    if cap:
        offs = []
        for fr in sc.frames:
            far = fr['p:' + P.name]['far']
            near_is_far = fr['back'] if cap == 'vis' else not fr['back']
            offs.append(far if near_is_far else np.zeros(2))
    piv = (P.pivot - 12) * S
    for k, fr in enumerate(sc.frames):
        q = fr['p:' + P.name]; m = q['m']
        pos = piv + np.array([m['tx'], m['ty']]) * S + q['raise_']
        a = math.radians(m['rot']); c, s = math.cos(a), math.sin(a)
        loc = piv + np.diag([1 / max(abs(m['sx']), 1e-3), 1 / max(abs(m['sy']), 1e-3)]) @ np.array([[c, s], [-s, c]]) @ (np.array(pt, float) - pos)
        if offs is not None and not (cap == 'vis' and not sc.any_back): loc = loc - offs[k]
        vals.append(loc)
    return vtrack(vals, 0.4)

def glass_layers(sc, G, look):
    """layers of one glass part, top to bottom"""
    L = []
    vis = lambda items: sc.pg(G, sc.paths(G) + items, cap='vis')
    fp = lambda pt: fixed_pt(sc, G, pt, cap='vis')
    def matte(nm): return sc.layer(G.name + ' ' + nm + ' matte', [vis([sc.solid_fill()])], td=1)
    # gloss: a small sharp highlight and the sweep, clipped to the face, fixed to the light
    if look.get('gloss'):
        pk = look['gloss']
        cs = [[(-4.4 - 5 * fr['n'][0]) * S, (-4.9 + 5 * fr['n'][1]) * S] for fr in sc.frames]
        dot = grp('spec', [ell(sv([4.0 * S, 2.2 * S]), sv([0, 0])), fl('#ffffff', vtrack([100 * pk * smooth(0.35, 0.65, abs(fr['n'][2])) for fr in sc.frames], 0.5))], p=vtrack(cs, 0.4), r=sv(-38))
        L.append(matte('gloss'))
        L.append(sc.layer(G.name + ' gloss', [dot, grp('sweep', [{"ty": "rc", "d": 1, "s": sv([30 * S, 30 * S]), "p": sv([0, 0]), "r": sv(0)}, sc.sweep(look.get('sweep', 0.5), width=0.07)])], ef=[blur(2)], tt=1))
    # bright crescent at the top-left edge and refracted light at the bottom-right, inside the edge
    if look.get('edge_light'):
        col, ops, w, bl = look['edge_light']
        L.append(matte('edge light'))
        L.append(sc.layer(G.name + ' edge light', [vis([gsto([(0, col), (1, col)], fp(G0), fp(G1), w, ops=ops)])], ef=[blur(bl)], tt=1))
    # thick glass looks deeper at its edges
    if look.get('edge_shade'):
        col, o, w, bl = look['edge_shade']
        L.append(matte('edge shade'))
        paint = gsto([(0, col), (1, col)], fp(G0), fp(G1), w, ops=o) if isinstance(o, list) else stk(col, o, w)
        L.append(sc.layer(G.name + ' edge shade', [vis([paint])], ef=[blur(bl)], tt=1))
    col, ops, w = look['rim']
    cstops = col if isinstance(col, list) else [(0, col), (1, col)]
    L.append(sc.layer(G.name + ' rim', [vis([gsto(cstops, fp(G0), fp(G1), w, ops=ops)])]))
    stops, ops = look['face']
    L.append(sc.layer(G.name + ' face', [vis([eo(gf(stops, fp(G0), fp(G1), ops=ops))])]))
    stops, o = look['band']
    L += sc.band_pair(G, [eo(gf(stops, fixed_pt(sc, G, [0, G0[1]]), fixed_pt(sc, G, [0, G1[1]])))], o=o)
    if look.get('far'):
        col, o, w = look['far']
        if look.get('far_outside'):
            # the far edge only where it shows beyond the front face
            L.append(sc.layer(G.name + ' far matte', [vis([sc.solid_fill()])], td=1))
            fo = sc.far_outline(G, col, o, w); fo['tt'] = 2; L.append(fo)
        else:
            L.append(sc.far_outline(G, col, o, w))
    return L

FROSTED = dict(
    gloss=0.7, sweep=0.35,
    edge_light=('#ffffff', [(0, 0.95), (0.4, 0.15), (0.7, 0.0), (1, 0.5)], 12, 3),
    edge_shade=('#8f9bb0', 26, 18, 12),
    rim=('#ffffff', [(0, 1), (0.5, 0.55), (1, 0.35)], 2.4),
    face=([(0, '#ffffff'), (1, '#eef1f6')], [(0, 0.55), (1, 0.38)]),
    band=([(0, '#f7f8fb'), (1, '#c3cad6')], 80))
CRYSTAL = dict(
    gloss=0.95, sweep=0.8,
    edge_light=('#ffffff', [(0, 1), (0.35, 0.25), (0.65, 0.0), (1, 0.6)], 12, 3),
    edge_shade=('#5f6f88', [(0, 0.04), (0.45, 0.14), (1, 0.5)], 16, 9),
    rim=([(0, '#ffffff'), (0.5, '#ffffff'), (1, '#8796ad')], [(0, 1), (0.45, 0.55), (1, 0.75)], 2.6),
    face=([(0, '#ffffff'), (1, '#e6eef7')], [(0, 0.05), (1, 0.1)]),
    band=([(0, '#ffffff'), (0.5, '#e7edf4'), (1, '#b7c3d3')], 55),
    far=('#7c8aa0', 25, 2.0), far_outside=True)
AMBER = dict(
    gloss=0.9, sweep=0.55,
    edge_light=('#fff1c9', [(0, 1), (0.35, 0.15), (0.65, 0.0), (1, 0.85)], 12, 3),
    edge_shade=('#b83a00', 55, 20, 12),
    rim=('#ffffff', [(0, 0.95), (0.45, 0.3), (1, 0.25)], 2.4),
    face=([(0, '#ffcf8a'), (0.5, '#ff9a3c'), (1, '#ff6d14')], [(0, 0.62), (1, 0.8)]),
    band=([(0, '#ff8a2a'), (1, '#a83600')], 90),
    far=('#c24600', 70, 2.4))

def frosted(name, glass, blob, on_glass=(), tilt=I.disc_tilt, out=None):
    """glass: frosted translucent part; blob: solid orange part behind it; on_glass: solid raised parts"""
    sc = Scene([glass, blob, *on_glass], tilt=tilt)
    L = []
    for P in on_glass: L += sc.solid_layers(P)
    L += glass_layers(sc, glass, FROSTED)
    # what is behind: blurred where the glass covers it, sharp elsewhere
    L.append(sc.silhouette_matte(glass, 'blur matte'))
    L.append(sc.precomp('blob blurred', sc.solid_layers(blob), ef=[blur(28)], tt=1))
    L.append(sc.silhouette_matte(glass, 'clear matte'))
    L.append(sc.precomp('blob clear', sc.solid_layers(blob), tt=2))
    L.append(sc.shadow([glass, blob], o=10))
    return sc.write(name, L, out)

def crystal(name, glass, core, tilt=tilt_std, out=None):
    sc = Scene([glass, core], tilt=tilt)
    L = glass_layers(sc, glass, CRYSTAL)
    i = next(k for k, l in enumerate(L) if l['nm'].endswith('far matte') or l['nm'].endswith('far edge'))
    inner = sc.solid_layers(core)
    inner.append(sc.silhouette_matte(glass, 'glow matte'))
    inner.append(sc.layer('core glow', [sc.pg(core, sc.paths(core) + [eo(fl('#ff8a2a'))], cap='vis')], o=60, ef=[blur(30)], tt=1))
    L[i:i] = inner
    L.append(sc.shadow([core], o=32, color='#ff7a1a', bl=28, dy=18, dx=3))
    # clear glass throws light through its middle: the shadow gathers at the rim
    L.append(sc.shadow([glass], o=9, ring=18, bl=26, dy=24))
    return sc.write(name, L, out)

def amber(name, glass, raised=(), tilt=tilt_std, out=None, behind=()):
    sc = Scene([glass, *raised, *behind], tilt=tilt)
    L = []
    for P in raised: L += sc.solid_layers(P)
    L += glass_layers(sc, glass, AMBER)
    i = next(k for k, l in enumerate(L) if l['nm'].endswith('far edge'))
    for P in behind: L[i:i] = sc.solid_layers(P)
    L.append(sc.shadow([glass], o=36, color='#ff7a1a', bl=30, dy=18, dx=3))
    L.append(sc.shadow([glass], o=7))
    return sc.write(name, L, out)

# ---------- the three icons ----------
GD = 2.6   # glass thickness
def ring(cx, cy, r0, r1_):
    return [I.circle_sub(cx, cy, r1_), I.circle_sub(cx, cy, r0)]

def check_circle(style, out):
    body, holes, _, _ = I.knock('check-circle')
    popm = lambda u: dict(sx=I.pop(u, 0.08, 0.85, 0.0, 0.2), sy=I.pop(u, 0.08, 0.85, 0.0, 0.2))
    if style == 'frosted':
        return frosted('check-circle', Part('disc', [body], 'silver', depth=GD, sweep=False),
                       Part('blob', [I.circle_sub(14.6, 9.4, 6.3)], 'orange', z=-(GD + 1.0), depth=1.2, sweep=False),
                       [Part('check', holes, 'milk', z=0.5, depth=0.8, motion=popm, sweep=False)], out=out)
    if style == 'crystal':
        return crystal('check-circle', Part('disc', [body], 'silver', depth=3.0, sweep=False),
                       Part('core', holes, 'orange', z=-1.05, depth=0.9, motion=popm, sweep=False), tilt=I.flip_tilt(), out=out)
    ghost = Part('check ghost', holes, 'milk', z=0.55, depth=0.8, motion=popm, sweep=False); ghost.ghost = 0.45
    return amber('check-circle', Part('disc', [body], 'silver', depth=GD, sweep=False),
                 [Part('check', holes, 'milk', z=0.55, depth=0.8, motion=popm, sweep=False)], tilt=I.flip_tilt(), out=out, behind=[ghost])

def settings(style, out):
    subs, isl = I.islands('settings-01')
    gear_holed = [subs[0], subs[1]]
    spin = lambda u: dict(rot=360 * e_io(seg(u, 0.05, 0.92)))
    if style == 'frosted':
        return frosted('settings-01', Part('gear', gear_holed, 'silver', depth=GD, motion=spin, pivot=(12, 12), sweep=False),
                       Part('blob', [I.circle_sub(12.0, 12.0, 5.0)], 'orange', z=-(GD + 0.4), depth=1.2, sweep=False), out=out)
    if style == 'crystal':
        pulse = lambda u: dict(rot=spin(u)['rot'], sx=1 + 0.12 * I.env(u, 0.2, 0.7), sy=1 + 0.12 * I.env(u, 0.2, 0.7))
        return crystal('settings-01', Part('gear', gear_holed, 'silver', depth=3.0, motion=spin, pivot=(12, 12), sweep=False),
                       Part('core', ring(12, 12, 3.45, 5.6), 'orange', z=-1.05, depth=0.9, motion=pulse, pivot=(12, 12), sweep=False), out=out)
    return amber('settings-01', Part('gear', gear_holed, 'silver', depth=GD, motion=spin, pivot=(12, 12), sweep=False), out=out)

def heart(style, out):
    h = I.isl_subs('heart', 0)
    def beat(u, k=1.0):
        s = 1 + k * (0.16 * I.env(u, 0.1, 0.32) + 0.1 * I.env(u, 0.36, 0.56))
        return dict(sx=s, sy=s)
    if style == 'frosted':
        return frosted('heart', Part('heart', h, 'silver', depth=GD, motion=beat, pivot=(12, 13), sweep=False),
                       Part('blob', [I.circle_sub(15.4, 8.7, 4.9)], 'orange', z=-(GD + 1.0), depth=1.2, motion=lambda u: beat(u, 0.5), sweep=False), out=out)
    if style == 'crystal':
        return crystal('heart', Part('heart', h, 'silver', depth=3.0, motion=lambda u: beat(u, 0.5), pivot=(12, 13), sweep=False),
                       Part('core', h, 'orange', z=-1.05, depth=0.9, motion=lambda u: {k_: 0.5 * v for k_, v in beat(u, 1.6).items()}, pivot=(12, 12.2), sweep=False), out=out)
    return amber('heart', Part('heart', h, 'silver', depth=GD, motion=beat, pivot=(12, 13), sweep=False), out=out)

ICONS = {'check-circle': check_circle, 'settings-01': settings, 'heart': heart}
STYLES = ['frosted', 'crystal', 'amber']

if __name__ == '__main__':
    import os
    od = '/home/claude/lottie/glass/out'; os.makedirs(od, exist_ok=True)
    for n, f in ICONS.items():
        for st in STYLES:
            b = f(st, f'{od}/{n}--{st}.json')
            print(n, st, b)
