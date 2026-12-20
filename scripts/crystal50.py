"""The 50 glyph icons in the crystal look.
Silver and line parts become clear glass; an orange inlay that lies inside a glass part becomes a core
inside that glass; any other orange part becomes a glass shell with an orange core inset inside it.
Layers are merged across parts (one matte per role), raised glass in front of base glass."""
import sys, math, json
import numpy as np
sys.path.insert(0, '/home/claude/lot25')
from glass import *
from glass import fixed_pt, Scene, gsto, blur, kp, G0, G1
import icons50 as I
from shapely.ops import unary_union

GLASS_D, CORE_D = 2.8, 0.9
LOOK = dict(
    gloss=0.3, gloss_blur=16, sweep=0.75,
    edge_light=('#ffffff', [(0, 1), (0.35, 0.25), (0.65, 0.0), (1, 0.6)], 12, 3),
    edge_shade=('#5f6f88', [(0, 0.04), (0.45, 0.14), (1, 0.5)], 16, 9),
    rim=([(0, '#ffffff'), (0.5, '#ffffff'), (1, '#8796ad')], [(0, 1), (0.45, 0.55), (1, 0.75)], 2.6),
    face=([(0, '#ffffff'), (1, '#e6eef7')], [(0, 0.05), (1, 0.1)]),
    band=([(0, '#ffffff'), (0.5, '#e7edf4'), (1, '#b7c3d3')], 55),
    far=('#7c8aa0', 25, 2.0))

def geom(P):
    """filled area of a part (subs combined even-odd)"""
    g = None
    for s_ in P.subs:
        p = I.fine_poly(s_)
        g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)

def clone(P, **kw):
    Q = Part.__new__(Part); Q.__dict__.update(P.__dict__); Q.__dict__.update(kw); return Q

def fade_small(P):
    """a piece scaled below ~45% fades out, so no specks or ghost edges are left"""
    base = P.motion
    def m(u):
        d = dict(base(u)); k = min(abs(d.get('sx', 1.0)), abs(d.get('sy', 1.0)))
        d['op'] = d.get('op', 1.0) * smooth(0.2, 0.45, k); return d
    P.motion = m
    return P

def to_crystal(parts):
    """split spec parts into glass parts and cores (each core knows its glass)"""
    glass = [P for P in parts if P.mat in ('silver', 'line')]
    orange = [P for P in parts if P.mat == 'orange']
    gl, cores = [], []
    for P in glass:
        G = clone(P, depth=GLASS_D, z=0.0 if P.z <= 0 else P.z, glow=None, sweep=False)
        gl.append(G)
        if P.glow is not None:      # loading rays: the glow becomes a core that lights up
            core = inset_core(P, G, glowing=P.glow)
            if core: cores.append(core)
    geoms = {G.name: geom(G) for G in gl}
    for P in orange:
        g = geom(P)
        host = next((G for G in gl if G.name in geoms and geoms[G.name].buffer(0.08).contains(g)), None)
        if host is not None and P.z > 0:
            cores.append(clone(P, name=P.name, z=host.z - (host.depth - CORE_D) / 2, depth=CORE_D, host=host.name, glow=None, sweep=False))
        else:
            d = max(1.4, P.depth + 0.4) if P.z > 0 else GLASS_D
            G = clone(P, name=P.name + ' glass', mat='silver', depth=d, glow=None, sweep=False)
            gl.append(G)
            core = inset_core(P, G)
            if core: cores.append(core)
    for P in gl + cores: fade_small(P)
    return gl, cores

def inset_core(P, G, glowing=None):
    g = geom(P)
    th = 2 * g.area / max(g.length, 1e-6)
    inset = min(max(0.3 * th, 0.42), 2.4)
    c = g.buffer(-inset, join_style=1)
    if c.is_empty or c.area < 0.15: return None
    subs = I.geom_subs(c)
    cd = min(CORE_D, 0.45 * G.depth)
    base_motion = P.motion
    motion = base_motion
    if glowing is not None:
        motion = lambda u, m=base_motion, gfun=glowing: dict(m(u), op=clamp01(gfun(u)))
    Q = Part(P.name + ' core', subs, 'orange', z=G.z - (G.depth - cd) / 2, pivot=tuple(P.pivot), motion=motion, depth=cd, sweep=False)
    Q.host = G.name
    return Q

def core_face(sc, C):
    """orange core face whose gradient stays fixed to the light while the core spins"""
    fs = MATS['orange'][0]
    items = sc.paths(C) + [stk('#ffffff', 55, 1.2), eo(fl('#15161b', vtrack([fr['shade'] for fr in sc.frames], 0.6))),
                           eo(gf(fs, fixed_pt(sc, C, G0, cap='vis'), fixed_pt(sc, C, G1, cap='vis')))]
    return sc.pg(C, items, cap='vis')

def layers_for(sc, gl, cores, look=LOOK):
    L = []
    def caps(G, items): return sc.pg(G, sc.paths(G) + items, cap='vis')
    def matte(nm, groups): return sc.layer(nm + ' matte', groups, td=1)
    fp = lambda G, pt: fixed_pt(sc, G, pt, cap='vis')
    levels = sorted({G.z for G in gl}, reverse=True)
    for zl in levels:
        gs = [G for G in gl if G.z == zl]
        names = {G.name for G in gs}
        cs = [C for C in cores if getattr(C, 'host', None) in names]
        tag = f'z{zl:g}'
        capm = lambda nm: matte(f'{tag} {nm}', [caps(G, [sc.solid_fill()]) for G in gs])
        # soft gloss: one spot per wide part, inside its top-left, moving with the part but not turning with it
        pk = look['gloss']
        op = vtrack([100 * pk * smooth(0.35, 0.65, abs(fr['n'][2])) for fr in sc.frames], 0.5)
        spots = []
        for G in gs:
            g = geom(G)
            er = g.buffer(-1.5)
            if er.is_empty or er.area < 1.0: continue
            pts = np.array(er.exterior.coords if er.geom_type == 'Polygon' else max(er.geoms, key=lambda q: q.area).exterior.coords)
            tl = pts[np.argmin(pts[:, 0] + pts[:, 1])]
            c = np.array(g.centroid.coords[0])
            spot = tl + 0.42 * (c - tl)
            track = []
            for fr in sc.frames:
                q = fr['p:' + G.name]; m = q['m']
                track.append((spot - 12) * S + np.array([-3 * fr['n'][0], 3 * fr['n'][1]]) * S + np.array([m['tx'], m['ty']]) * S + q['raise_'])
            spots.append((G, grp('spec', [ell(sv([5.5 * S, 3.4 * S]), sv([0, 0])), fl('#ffffff', op)], p=vtrack(track, 0.4), r=sv(-38))))
        if spots:
            L.append(matte(f'{tag} gloss', [caps(G, [sc.solid_fill()]) for G, _ in spots]))
            L.append(sc.layer(f'{tag} gloss', [d for _, d in spots], ef=[blur(look['gloss_blur'])], tt=1))
        L.append(capm('sweep'))
        L.append(sc.layer(f'{tag} sweep', [grp('sweep', [{"ty": "rc", "d": 1, "s": sv([30 * S, 30 * S]), "p": sv([0, 0]), "r": sv(0)}, sc.sweep(look['sweep'], width=0.06)])], ef=[blur(2)], tt=1))
        col, ops, w, bl = look['edge_light']
        L.append(capm('edge light'))
        L.append(sc.layer(f'{tag} edge light', [caps(G, [gsto([(0, col), (1, col)], fp(G, G0), fp(G, G1), w, ops=ops)]) for G in gs], ef=[blur(bl)], tt=1))
        col, ops, w, bl = look['edge_shade']
        L.append(capm('edge shade'))
        L.append(sc.layer(f'{tag} edge shade', [caps(G, [gsto([(0, col), (1, col)], fp(G, G0), fp(G, G1), w, ops=ops)]) for G in gs], ef=[blur(bl)], tt=1))
        cst, ops, w = look['rim']
        L.append(sc.layer(f'{tag} rim', [caps(G, [gsto(cst, fp(G, G0), fp(G, G1), w, ops=ops)]) for G in gs]))
        st, ops = look['face']
        L.append(sc.layer(f'{tag} face', [caps(G, [eo(gf(st, fp(G, G0), fp(G, G1), ops=ops))]) for G in gs]))
        st, o = look['band']
        # lottie-web draws only the last repeater group of a layer: one layer per depth stack, gathered in a precomp
        L.append(capm('band'))
        L.append(sc.precomp(f'{tag} band', [sc.layer(G.name + ' band', [sc.stack(G, [eo(gf(st, fixed_pt(sc, G, [0, G0[1]]), fixed_pt(sc, G, [0, G1[1]])))])]) for G in gs], o=o, tt=2))
        if cs:
            L.append(sc.layer(f'{tag} cores', [core_face(sc, C) for C in cs]))
            L += [sc.layer(C.name + ' side', [sc.stack(C, [eo(gf(MATS['orange'][1], fixed_pt(sc, C, [0, G0[1]]), fixed_pt(sc, C, [0, G1[1]])))])]) for C in cs]
            gm = sc.precomp(f'{tag} glow matte', [sc.layer(G.name + ' silhouette', [sc.stack(G, [sc.solid_fill()])]) for G in gs]); gm['td'] = 1
            L.append(gm)
            L.append(sc.layer(f'{tag} core glow', [sc.pg(C, sc.paths(C) + [eo(fl('#ff8a2a'))], cap='vis') for C in cs], o=60, ef=[blur(30)], tt=1))
        col, o, w = look['far']
        L.append(capm('far'))
        L.append(sc.layer(f'{tag} far edge', [sc.pg(G, sc.paths(G) + [stk(col, o, w)], cap='hid') for G in gs], tt=2))
    if cores:
        L.append(sc.shadow(cores, o=30, color='#ff7a1a', bl=28, dy=18, dx=3))
    L.append(sc.shadow(gl, o=9, ring=18, bl=26, dy=24))
    return L

# the three approved in the trial keep their hand-made layout
def special(name):
    if name == 'check-circle':
        body, holes, _, _ = I.knock('check-circle')
        popm = lambda u: dict(sx=I.pop(u, 0.08, 0.85, 0.0, 0.2), sy=I.pop(u, 0.08, 0.85, 0.0, 0.2))
        G = Part('disc', [body], 'silver', depth=3.0, sweep=False)
        C = Part('core', holes, 'orange', z=-1.05, depth=0.9, motion=popm, sweep=False); C.host = 'disc'
        return [G], [C], dict(tilt=I.flip_tilt())
    if name == 'settings-01':
        subs, isl = I.islands('settings-01')
        spin = lambda u: dict(rot=360 * e_io(seg(u, 0.05, 0.92)))
        pulse = lambda u: dict(rot=spin(u)['rot'], sx=1 + 0.12 * I.env(u, 0.2, 0.7), sy=1 + 0.12 * I.env(u, 0.2, 0.7))
        G = Part('gear', [subs[0], subs[1]], 'silver', depth=3.0, motion=spin, pivot=(12, 12), sweep=False)
        C = Part('core', [I.circle_sub(12, 12, 5.6), I.circle_sub(12, 12, 3.45)], 'orange', z=-1.05, depth=0.9, motion=pulse, pivot=(12, 12), sweep=False); C.host = 'gear'
        return [G], [C], {}
    if name == 'heart':
        h = I.isl_subs('heart', 0)
        def beat(u, k=1.0):
            s = 1 + k * (0.16 * I.env(u, 0.1, 0.32) + 0.1 * I.env(u, 0.36, 0.56)); return dict(sx=s, sy=s)
        G = Part('heart', h, 'silver', depth=3.0, motion=lambda u: beat(u, 0.5), pivot=(12, 13), sweep=False)
        C = Part('core', h, 'orange', z=-1.05, depth=0.9, motion=lambda u: {k_: 0.5 * v for k_, v in beat(u, 1.6).items()}, pivot=(12, 12.2), sweep=False); C.host = 'heart'
        return [G], [C], {}
    return None

def build_crystal(name, out):
    sp = special(name)
    if sp:
        gl, cores, opts = sp
        for P in gl + cores: fade_small(P)
    else:
        parts, opts = I.SPECS[name]()
        gl, cores = to_crystal(parts)
    sc = Scene(gl + cores, tilt=opts.get('tilt', tilt_std), bob=opts.get('bob'))
    return sc.write(name, layers_for(sc, gl, cores), out)

if __name__ == '__main__':
    import os
    od = '/home/claude/lottie/crystal50/out'; os.makedirs(od, exist_ok=True)
    names = sys.argv[1:] or list(I.SPECS)
    for n in names:
        print(n, build_crystal(n, f'{od}/{n}.json'))
