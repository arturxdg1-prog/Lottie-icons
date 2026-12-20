"""Specs for the 50 animated 2.5D glyph icons (Figma 'General' frame, 24 px solid set)."""
import sys, math
sys.path.insert(0, '/home/claude/lot25')
from g25 import *

# ---------- motion helpers (u = 0..1 over one 1.2 s play) ----------
def env(u, a, b):
    """0 at a, 1 in the middle, 0 at b, smooth"""
    x = seg(u, a, b); return math.sin(math.pi * x) ** 2 if 0 < x < 1 else 0.0
def pop(u, a=0.2, b=0.8, low=0.0, over=0.16):
    """scale 1 -> low -> overshoot -> 1"""
    m = a + (b - a) * 0.35
    if u <= a or u >= b: return 1.0
    if u < m: return 1 - (1 - low) * e_io(seg(u, a, m))
    x = seg(u, m, b)
    return low + (1 - low) * e_back(x) if x < 1 else 1.0
def wiggle(u, a, b, amp, n=2.5):
    x = seg(u, a, b)
    return amp * math.sin(TAU * n * x) * (1 - x) ** 1.6 * smooth(0, 0.12, x) if 0 < x < 1 else 0.0
def hop(u, a, b, h):
    x = seg(u, a, b)
    return -h * 4 * x * (1 - x) if 0 < x < 1 else 0.0
def outback(u, a, b, dist, hold=0.25):
    """go out by dist with ease-out, hold, come back with a small overshoot"""
    x = seg(u, a, b)
    if x <= 0 or x >= 1: return 0.0
    if x < 0.4: return dist * e_out(seg(x, 0, 0.4))
    if x < 0.4 + hold * 0.6: return dist
    return dist * (1 - e_back(seg(x, 0.4 + hold * 0.6, 1)))
def squash(u, a, b, k=0.12):
    """(sx, sy) for a landing squash"""
    x = seg(u, a, b)
    if x <= 0 or x >= 1: return 1.0, 1.0
    s = math.sin(math.pi * 2 * x) * (1 - x) * k
    return 1 + s, 1 - s

def knock(name, k=0):
    """solid body of island k (holes filled) and its holes as an inlay"""
    subs, isl = islands(name)
    I = isl[k]
    return subs[I['outer']], [subs[j] for j in I['holes']], subs, isl
def isl_subs(name, k):
    subs, isl = islands(name); I = isl[k]
    return [subs[I['outer']]] + [subs[j] for j in I['holes']]

def flip_tilt(a=0.1, b=0.72, el=0.28):
    def f(u):
        return TAU * e_io5(seg(u, a, b)), el * ease_pose(u), 0.0
    return f


# ---------- clipping a glyph into a silver part and an orange accent ----------
from shapely.geometry import Polygon as SPoly, Point as SPoint, box as sbox
from shapely.ops import unary_union
from svgpathtools import Line
def fine_poly(sub, n=24):
    pts = []
    N = len(sub.v)
    for q in range(N):
        a = sub.v[q]; b = sub.v[(q + 1) % N]; c1 = a + sub.o[q]; c2 = b + sub.i[(q + 1) % N]
        for t in np.linspace(0, 1, n, endpoint=False):
            pts.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * b))
    return SPoly(pts).buffer(0)
def island_geom(name, k):
    subs, isl = islands(name); I = isl[k]
    g = fine_poly(subs[I['outer']])
    for j in I['holes']: g = g.difference(fine_poly(subs[j]))
    return g
def geom_subs(g):
    """shapely (multi)polygon -> Subs made of short straight segments"""
    out = []
    g = g.simplify(0.015, preserve_topology=True)
    polys = [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
    polys = [p for p in polys if p.area > 1e-3]
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            segs = [Line(complex(*c[i]), complex(*c[i + 1])) for i in range(len(c) - 1) if math.dist(c[i], c[i + 1]) > 1e-6]
            from glyph import to_cubics
            out.append(Sub([cc for sg in segs for cc in to_cubics(sg)]))
    return out
def split(name, k, region, overlap=0.08):
    g = island_geom(name, k)
    accent = g.intersection(region)
    rest = g.difference(region.buffer(-overlap))
    return geom_subs(rest), geom_subs(accent)

SPECS = {}
def spec(fn): SPECS[fn.__name__.replace('_', '-')] = fn; return fn

@spec
def check_circle():
    body, holes, _, _ = knock('check-circle')
    return [Part('disc', [body]),
            Part('check', holes, 'orange', z=0.55, depth=0.8, motion=lambda u: dict(sx=pop(u, 0.08, 0.85, 0.0, 0.2), sy=pop(u, 0.08, 0.85, 0.0, 0.2)))], dict(tilt=flip_tilt())

@spec
def download_01():
    arrow = isl_subs('download-01', 0); tray = isl_subs('download-01', 1)
    def am(u):
        y = outback(u, 0.08, 0.8, 2.6, 0.2)
        return dict(ty=y)
    def tm(u):
        sx, sy = squash(u, 0.3, 0.75, 0.10)
        return dict(sx=sx, sy=sy)
    return [Part('arrow', arrow, 'orange', motion=am, pivot=(12, 8)), Part('tray', tray, motion=tm, pivot=(12, 20))], {}

@spec
def settings_01():
    body, holes, _, _ = knock('settings-01')
    gear = lambda u: dict(rot=360 * e_io(seg(u, 0.05, 0.92)))
    return [Part('gear', [body], motion=gear),
            Part('hub', holes, 'orange', z=0.5, depth=0.8, motion=lambda u: dict(sx=1 + 0.18 * env(u, 0.2, 0.7), sy=1 + 0.18 * env(u, 0.2, 0.7)))], {}

@spec
def heart():
    h = isl_subs('heart', 0)
    def beat(u):
        s = 1 + 0.16 * env(u, 0.1, 0.32) + 0.1 * env(u, 0.36, 0.56)
        return dict(sx=s, sy=s)
    return [Part('heart', h, 'orange', motion=beat, pivot=(12, 13))], {}

@spec
def eye():
    pupil = isl_subs('eye', 0); white = isl_subs('eye', 1)
    def blink(u):
        b = 1 - 0.92 * (env(u, 0.55, 0.75))
        return dict(sy=b)
    def look(u):
        b = 1 - 0.92 * (env(u, 0.55, 0.75))
        return dict(tx=1.6 * (env(u, 0.08, 0.4) - env(u, 0.3, 0.55)), sy=b)
    return [Part('eye', white, motion=blink), Part('pupil', pupil, 'orange', z=0.45, depth=0.9, motion=look)], {}

@spec
def archive():
    lid = isl_subs('archive', 0); box_body, slot, _, _ = knock('archive', 1)
    lid_m = lambda u: dict(ty=hop(u, 0.1, 0.62, 2.4), rot=-10 * env(u, 0.1, 0.62))
    return [Part('lid', lid, pivot=(4, 4), motion=lid_m), Part('box', [box_body], pivot=(12, 20), motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.55, 0.95, 0.07)))),
            Part('slot', slot, 'orange', z=0.5, depth=0.8, pivot=(12, 12.5), motion=lambda u: dict(sx=pop(u, 0.15, 0.85, 0.2), sy=1))], {}

@spec
def copy_01():
    front = isl_subs('copy-01', 0); back = isl_subs('copy-01', 1)
    return [Part('front', front, motion=lambda u: dict(tx=outback(u, 0.08, 0.85, 1.4), ty=outback(u, 0.08, 0.85, 1.4))),
            Part('back', back, 'orange', motion=lambda u: dict(tx=outback(u, 0.08, 0.85, -1.2), ty=outback(u, 0.08, 0.85, -1.2)))], {}

@spec
def menu_01():
    mids = [isl_subs('menu-01', k) for k in (1, 0, 2)]
    out = []
    for i, s in enumerate(mids):
        out.append(Part(f'l{i}', s, 'orange' if i == 1 else 'silver',
                        motion=lambda u, i=i: dict(tx=outback(u, 0.06 + 0.08 * i, 0.7 + 0.08 * i, 2.2 if i != 1 else -2.2))))
    return out, {}


def inlay(name, mat='orange', z=0.5, depth=0.8, motion=None, k=0, keep_holes=(), pivot=None, nm='inlay'):
    body, holes, _, _ = knock(name, k)
    use = [h for i, h in enumerate(holes) if i not in keep_holes]
    keep = [h for i, h in enumerate(holes) if i in keep_holes]
    return [body] + keep, Part(nm, use, mat, z=z, depth=depth, motion=motion, pivot=pivot)
def sc(f):
    """scale motion from a scalar function"""
    return lambda u: dict(sx=f(u), sy=f(u))
def disc_tilt(u): return tilt_std(u, 0.42, 0.3)

@spec
def activity():
    line = isl_subs('activity', 0)
    pts = [(2.6, 12), (6, 12), (9, 3.3), (15, 20.7), (18, 12), (21.4, 12)]
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L)
    def at(x):
        d = x * tot
        for i, l in enumerate(L):
            if d <= l: a, b = pts[i], pts[i + 1]; t = d / l; return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            d -= l
        return pts[-1]
    def dot(u):
        if u < 0.66:
            p = at(e_io(seg(u, 0.06, 0.6))); s = 1 - smooth(0.58, 0.66, u)
        else:
            p = pts[0]; s = pop(u, 0.64, 1.0, 0.0, 0.25) if u > 0.66 else 0.0
            s = 0.0 if u < 0.7 else e_back(seg(u, 0.7, 0.95)) if u < 0.95 else 1.0
        return dict(tx=p[0] - pts[0][0], ty=p[1] - pts[0][1], sx=max(s, 1e-3), sy=max(s, 1e-3), op=1.0 if s > 0.02 else 0.0)
    return [Part('line', line, motion=lambda u: dict(sy=1 + 0.1 * env(u, 0.15, 0.8))),
            Part('dot', [circle_sub(pts[0][0], pts[0][1], 1.65)], 'orange', z=0.9, depth=1.0, motion=dot)], {}

@spec
def activity_heart():
    body, P = inlay('activity-heart', motion=sc(lambda u: pop(u, 0.12, 0.75, 0.15)))
    beat = lambda u: 1 + 0.12 * env(u, 0.08, 0.3) + 0.08 * env(u, 0.34, 0.52)
    return [Part('heart', body, motion=sc(beat), pivot=(12, 13)), P], {}

@spec
def anchor():
    subs, isl = islands('anchor'); hole = subs[isl[0]['holes'][0]]
    cx, cy = (hole.bbox[0] + hole.bbox[2]) / 2, (hole.bbox[1] + hole.bbox[3]) / 2; r = (hole.bbox[2] - hole.bbox[0]) / 2
    rest, ring = split('anchor', 0, SPoint(cx, cy).buffer(r + 2.4, 64))
    sw = lambda u: dict(rot=wiggle(u, 0.04, 0.98, 20, 2.2))
    return [Part('ring', ring, 'orange', pivot=(12, 4.5), motion=sw), Part('anchor', rest, pivot=(12, 4.5), motion=sw)], dict(tilt=lambda u: tilt_std(u, 0.35, 0.25))

@spec
def at_sign():
    spin = lambda u: dict(rot=360 * e_io(seg(u, 0.06, 0.8)) + wiggle(u, 0.8, 1.0, 6, 1.2))
    return [Part('at', isl_subs('at-sign', 0), 'orange', pivot=(12, 12), motion=spin)], dict(tilt=lambda u: tilt_std(u, 0.4, 0.3))

@spec
def bookmark_check():
    body, P = inlay('bookmark-check', motion=sc(lambda u: pop(u, 0.15, 0.8, 0.0, 0.22)))
    return [Part('bookmark', body, motion=lambda u: dict(ty=hop(u, 0.05, 0.45, 1.2), **dict(zip(('sx', 'sy'), squash(u, 0.42, 0.8, 0.07))))), P], {}

@spec
def bookmark_add():
    body, P = inlay('bookmark-add', motion=lambda u: dict(rot=180 * e_io(seg(u, 0.1, 0.75)), sx=pop(u, 0.1, 0.8, 0.5), sy=pop(u, 0.1, 0.8, 0.5)))
    return [Part('bookmark', body, motion=lambda u: dict(ty=hop(u, 0.05, 0.45, 1.0))), P], {}

@spec
def check():
    return [Part('check', isl_subs('check', 0), 'orange', pivot=(9.5, 17.5),
                 motion=lambda u: dict(sx=pop(u, 0.06, 0.78, 0.35, 0.2), sy=pop(u, 0.06, 0.78, 0.35, 0.2), rot=-12 * env(u, 0.06, 0.5)))], {}

@spec
def check_verified_01():
    body, P = inlay('check-verified-01', motion=sc(lambda u: pop(u, 0.12, 0.82, 0.0, 0.2)))
    return [Part('badge', body, motion=lambda u: dict(rot=360 * e_io(seg(u, 0.05, 0.9)))), P], dict(tilt=disc_tilt)

@spec
def cloud_blank_01():
    def m(u):
        sx, sy = squash(u, 0.5, 0.95, 0.09)
        return dict(ty=hop(u, 0.06, 0.52, 1.6), sx=sx, sy=sy)
    return [Part('cloud', isl_subs('cloud-blank-01', 0), 'orange', motion=m, pivot=(12, 19))], {}

@spec
def dots_horizontal():
    order = [2, 0, 1]
    return [Part(f'd{i}', isl_subs('dots-horizontal', k), 'orange' if k == 0 else 'silver',
                 motion=lambda u, i=i: dict(ty=hop(u, 0.05 + 0.13 * i, 0.45 + 0.13 * i, 2.4))) for i, k in enumerate(order)], dict(tilt=lambda u: tilt_std(u, 0.3, 0.2))

@spec
def download_cloud_02():
    body, P = inlay('download-cloud-02', motion=lambda u: dict(ty=outback(u, 0.08, 0.8, 1.3, 0.15)))
    return [Part('cloud', body, motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.4, 0.85, 0.06))), pivot=(12, 20)), P], {}

@spec
def edit_01():
    def m(u):
        x = seg(u, 0.08, 0.82)
        return dict(tx=1.4 * math.sin(TAU * 2 * x) * env(u, 0.08, 0.82), ty=-0.8 * env(u, 0.08, 0.82), rot=8 * math.sin(TAU * 2 * x + 1) * env(u, 0.08, 0.82))
    rest, tip = split('edit-01', 0, SPoly([(-5, 6), (13, 24), (-5, 30)]))
    return [Part('tip', tip, 'orange', motion=m, pivot=(4, 20)), Part('pencil', rest, motion=m, pivot=(4, 20))], {}

@spec
def edit_05():
    def m(u):
        x = seg(u, 0.08, 0.82)
        return dict(tx=-1.2 * math.sin(TAU * 1.5 * x) * env(u, 0.08, 0.82), ty=0.9 * env(u, 0.08, 0.82), rot=10 * math.sin(TAU * 1.5 * x) * env(u, 0.08, 0.82))
    return [Part('pencil', isl_subs('edit-05', 1), 'orange', z=0.4, depth=1.6, motion=m, pivot=(8, 16)), Part('frame', isl_subs('edit-05', 0))], {}

@spec
def filter_funnel_01():
    def drop(u):
        x = seg(u, 0.3, 0.85)
        return dict(ty=5.0 * e_io(x) - 1.5, op=env(u, 0.3, 0.9) ** 0.5 if 0 < x < 1 else 0.0, sx=0.7 + 0.3 * smooth(0.3, 0.45, u), sy=0.7 + 0.5 * smooth(0.3, 0.45, u))
    def f(u):
        sx, sy = squash(u, 0.1, 0.6, 0.1)
        return dict(sx=sx, sy=sy)
    rest, rim = split('filter-funnel-01', 0, sbox(-1, -1, 25, 6.2))
    return [Part('drop', [circle_sub(12, 22.2, 1.25)], 'orange', z=0.3, depth=1.0, motion=drop),
            Part('rim', rim, 'orange', motion=f, pivot=(12, 3)), Part('funnel', rest, motion=f, pivot=(12, 3))], {}

@spec
def hearts():
    return [Part('front', isl_subs('hearts', 0), motion=sc(lambda u: 1 + 0.1 * env(u, 0.3, 0.55) + 0.06 * env(u, 0.58, 0.75))),
            Part('back', isl_subs('hearts', 1), 'orange', motion=lambda u: dict(ty=hop(u, 0.05, 0.5, 1.8), rot=-14 * env(u, 0.05, 0.6)))], {}

@spec
def help_circle():
    body, P = inlay('help-circle', motion=lambda u: dict(rot=wiggle(u, 0.06, 0.95, 22, 2.0), ty=hop(u, 0.06, 0.4, 1.0)))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def home_01():
    def m(u):
        sx, sy = squash(u, 0.48, 0.92, 0.08)
        return dict(ty=hop(u, 0.06, 0.5, 1.4), sx=sx, sy=sy)
    door = path_sub('M10.6,14.6 H13.4 A1,1 0 0 1 14.4,15.6 V21 H9.6 V15.6 A1,1 0 0 1 10.6,14.6 Z')
    dm = lambda u: dict(m(u), **{'sy': m(u)['sy'] * (1 - 0.25 * env(u, 0.1, 0.45))})
    return [Part('door', [door], 'orange', z=0.35, depth=0.8, motion=m, pivot=(12, 21)), Part('house', isl_subs('home-01', 0), motion=m, pivot=(12, 21))], {}

@spec
def home_smile():
    body, P = inlay('home-smile', motion=lambda u: dict(sx=1 + 0.3 * env(u, 0.15, 0.7), sy=1 + 0.18 * env(u, 0.15, 0.7)))
    return [Part('house', body, motion=lambda u: dict(ty=hop(u, 0.05, 0.42, 1.0)), pivot=(12, 21)), P], {}

@spec
def info_circle():
    body, holes, _, _ = knock('info-circle')
    hs = sorted(holes, key=lambda h: h.c[1])
    dot = Part('dot', [hs[0]], 'orange', z=0.6, depth=0.8, motion=lambda u: dict(ty=hop(u, 0.06, 0.5, 3.2), op=1.0))
    stem = Part('stem', hs[1:], 'orange', z=0.5, depth=0.8, pivot=(12, 17.5), motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.44, 0.85, 0.16))))
    return [Part('disc', [body]), dot, stem], dict(tilt=disc_tilt)

@spec
def life_buoy_01():
    rot = lambda u: dict(rot=360 * e_io(seg(u, 0.06, 0.92)))
    return [Part(f's{k}', isl_subs('life-buoy-01', k), 'orange' if k in (0, 2) else 'silver', pivot=(12, 12), motion=rot) for k in range(4)], {}

@spec
def link_01():
    return [Part('bar', isl_subs('link-01', 0), 'orange', z=0.25, depth=1.6, motion=sc(lambda u: 1 - 0.25 * env(u, 0.1, 0.75))),
            Part('a', isl_subs('link-01', 1), motion=lambda u: dict(tx=outback(u, 0.06, 0.8, -1.5), ty=outback(u, 0.06, 0.8, 1.5))),
            Part('b', isl_subs('link-01', 2), motion=lambda u: dict(tx=outback(u, 0.06, 0.8, 1.5), ty=outback(u, 0.06, 0.8, -1.5)))], {}

@spec
def link_broken_01():
    parts = [Part('a', isl_subs('link-broken-01', 6), motion=lambda u: dict(tx=outback(u, 0.05, 0.85, 1.2), ty=outback(u, 0.05, 0.85, -1.2))),
             Part('b', isl_subs('link-broken-01', 7), motion=lambda u: dict(tx=outback(u, 0.05, 0.85, -1.2), ty=outback(u, 0.05, 0.85, 1.2)))]
    for i, k in enumerate((0, 4, 2, 3, 5, 1)):
        def sm(u, i=i):
            s_ = pop(u, 0.1 + 0.03 * i, 0.75 + 0.03 * i, 0.0, 0.3)
            return dict(sx=max(s_, 1e-3), sy=max(s_, 1e-3), op=clamp01((s_ - 0.15) / 0.35))
        parts.append(Part(f'r{k}', isl_subs('link-broken-01', k), 'orange', z=0.2, depth=1.4, motion=sm))
    return parts, {}

@spec
def loading_02():
    order = [0, 5, 3, 4, 1, 6, 2, 7]
    parts = []
    for i, k in enumerate(order):
        g = lambda u, i=i: smooth(0.25, 0.6, env(u, 0.05 + 0.07 * i, 0.4 + 0.07 * i))   # quick switch: no long beige middle
        parts.append(Part(f'r{k}', isl_subs('loading-02', k), pivot=(12, 12), glow=g, glow_color='#ff8a2a',
                          mat='orange' if k == 0 else 'silver', motion=lambda u, i=i: dict(rot=360 * e_io(seg(u, 0.05, 0.92)))))
    return parts, dict(tilt=lambda u: tilt_std(u, 0.3, 0.25))

@spec
def log_in_01():
    return [Part('arrow', isl_subs('log-in-01', 1), 'orange', motion=lambda u: dict(tx=outback(u, 0.06, 0.8, 2.2, 0.2))),
            Part('door', isl_subs('log-in-01', 0), motion=lambda u: dict(tx=0.5 * env(u, 0.3, 0.6)))], {}

@spec
def log_out_01():
    return [Part('arrow', isl_subs('log-out-01', 1), 'orange', motion=lambda u: dict(tx=outback(u, 0.06, 0.8, 2.4, 0.2))),
            Part('door', isl_subs('log-out-01', 0), motion=lambda u: dict(tx=-0.5 * env(u, 0.1, 0.45)))], {}

@spec
def minus_circle():
    body, P = inlay('minus-circle', motion=lambda u: dict(sx=pop(u, 0.1, 0.8, 0.25, 0.25), sy=1 + 0.3 * env(u, 0.2, 0.5)))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def pin_01():
    def m(u):
        up = outback(u, 0.04, 0.8, -2.6, 0.1)
        sx, sy = squash(u, 0.72, 1.0, 0.1)
        return dict(ty=up, rot=14 * env(u, 0.04, 0.7), sx=sx, sy=sy)
    needle, head = split('pin-01', 0, sbox(-1, -1, 25, 13.6))
    return [Part('head', head, 'orange', motion=m, pivot=(12, 22)), Part('needle', needle, motion=m, pivot=(12, 22))], {}

@spec
def plus_circle():
    body, P = inlay('plus-circle', motion=lambda u: dict(rot=90 * e_io(seg(u, 0.1, 0.7)), sx=pop(u, 0.1, 0.8, 0.5), sy=pop(u, 0.1, 0.8, 0.5)))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def save_01():
    body, holes, _, _ = knock('save-01')
    hs = sorted(holes, key=lambda h: h.c[1])            # top label, bottom window
    return [Part('disk', [body, hs[0]], motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.45, 0.85, 0.06))), pivot=(12, 21)),
            Part('label', hs[1:], 'orange', z=0.45, depth=0.8, motion=lambda u: dict(ty=outback(u, 0.08, 0.75, 0.8, 0.1), sx=1 - 0.12 * env(u, 0.08, 0.5)))], {}

@spec
def search_lg():
    def m(u):
        x = seg(u, 0.06, 0.86); k = env(u, 0.06, 0.86) ** 0.5
        return dict(tx=1.6 * math.sin(TAU * x) * k, ty=-1.2 * (1 - math.cos(TAU * x)) * 0.5 * k, rot=-8 * math.sin(TAU * x) * k)
    subs_, isl_ = islands('search-lg'); h_ = subs_[isl_[0]['holes'][0]]
    c_ = ((h_.bbox[0] + h_.bbox[2]) / 2, (h_.bbox[1] + h_.bbox[3]) / 2); r_ = (h_.bbox[2] - h_.bbox[0]) / 2
    ring, handle = split('search-lg', 0, SPoly([(8, 26), (26, 8), (40, 40)]).difference(SPoint(*c_).buffer(r_ + 2.05, 96)), overlap=0.0)
    return [Part('handle', handle, 'orange', motion=m, pivot=(11, 11)), Part('lens', ring, motion=m, pivot=(11, 11))], {}

@spec
def share_07():
    m = lambda u: dict(rot=wiggle(u, 0.05, 0.95, 16, 2.0), sx=1 + 0.06 * env(u, 0.1, 0.5), sy=1 + 0.06 * env(u, 0.1, 0.5))
    rest, node = split('share-07', 0, SPoint(18, 5).buffer(3.9, 64))
    return [Part('node', node, 'orange', motion=m, pivot=(12, 12)), Part('share', rest, motion=m, pivot=(12, 12))], {}

@spec
def speedometer_03():
    body, P = inlay('speedometer-03', motion=lambda u: dict(rot=-25 * env(u, 0.08, 0.4) + 18 * env(u, 0.35, 0.8)), pivot=(12, 12))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def target_05():
    return [Part('center', isl_subs('target-05', 2), 'orange', z=0.5, depth=1.2, motion=sc(lambda u: pop(u, 0.08, 0.7, 0.0, 0.3))),
            Part('mid', isl_subs('target-05', 1), motion=sc(lambda u: 1 + 0.12 * env(u, 0.2, 0.6))),
            Part('outer', isl_subs('target-05', 0), motion=sc(lambda u: 1 + 0.08 * env(u, 0.32, 0.75)))], dict(tilt=disc_tilt)

@spec
def tool_01():
    m = lambda u: dict(rot=-35 * env(u, 0.06, 0.55) + wiggle(u, 0.5, 0.98, 8, 1.5))
    handle, head = split('tool-01', 0, SPoly([(-20, -25), (45, 40), (45, -25)]))
    return [Part('head', head, 'orange', pivot=(15.5, 8.5), motion=m), Part('wrench', handle, pivot=(15.5, 8.5), motion=m)], {}

@spec
def trash_01():
    body, P = inlay('trash-01', motion=lambda u: dict(sy=pop(u, 0.15, 0.8, 0.3, 0.2)))
    return [Part('bin', body, pivot=(12, 23), motion=lambda u: dict(rot=wiggle(u, 0.05, 0.9, 9, 2.5))), P], {}

@spec
def upload_cloud_01():
    body, P = inlay('upload-cloud-01', motion=lambda u: dict(ty=outback(u, 0.08, 0.8, -1.4, 0.15)))
    return [Part('cloud', body, motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.4, 0.85, 0.06))), pivot=(12, 20)), P], {}

@spec
def x_circle():
    body, P = inlay('x-circle', motion=lambda u: dict(rot=90 * e_io(seg(u, 0.1, 0.7)), sx=pop(u, 0.1, 0.8, 0.4), sy=pop(u, 0.1, 0.8, 0.4)))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def zap():
    def m(u):
        f = 1 + 0.12 * env(u, 0.1, 0.25) + 0.08 * env(u, 0.3, 0.42) + 0.05 * env(u, 0.46, 0.56)
        return dict(sx=f, sy=f, rot=wiggle(u, 0.08, 0.8, 7, 3), ty=hop(u, 0.05, 0.35, 0.8))
    return [Part('bolt', isl_subs('zap', 0), 'orange', motion=m)], {}

@spec
def translate_01():
    return [Part('A', isl_subs('translate-01', 1), 'orange', z=0.3, depth=1.6, motion=lambda u: dict(tx=outback(u, 0.06, 0.8, -1.0), ty=outback(u, 0.06, 0.8, -1.2), sx=1 + 0.08 * env(u, 0.1, 0.6), sy=1 + 0.08 * env(u, 0.1, 0.6))),
            Part('wen', isl_subs('translate-01', 0), motion=lambda u: dict(tx=outback(u, 0.06, 0.8, 0.8), ty=outback(u, 0.06, 0.8, 0.8)))], {}

@spec
def heart_circle():
    beat = lambda u: 1 + 0.25 * env(u, 0.1, 0.32) + 0.15 * env(u, 0.36, 0.56)
    body, P = inlay('heart-circle', motion=sc(beat))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

@spec
def share_01():
    return [Part('arrow', isl_subs('share-01', 0), 'orange', motion=lambda u: dict(ty=outback(u, 0.06, 0.8, -2.2, 0.2))),
            Part('tray', isl_subs('share-01', 1), motion=lambda u: dict(zip(('sx', 'sy'), squash(u, 0.1, 0.5, 0.08))), pivot=(12, 21))], {}

@spec
def zap_circle():
    f = lambda u: 1 + 0.18 * env(u, 0.1, 0.25) + 0.12 * env(u, 0.3, 0.42) + 0.06 * env(u, 0.46, 0.56)
    body, P = inlay('zap-circle', motion=lambda u: dict(sx=f(u), sy=f(u), rot=wiggle(u, 0.08, 0.8, 8, 3)))
    return [Part('disc', body), P], dict(tilt=disc_tilt)

def build_icon(name, out):
    parts, opts = SPECS[name]()
    return build(name, parts, out=out, **opts)

if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/lottie/g25/out', exist_ok=True)
    names = sys.argv[1:] or list(SPECS)
    for n in names:
        b = build_icon(n, f'/home/claude/lottie/g25/out/{n}.json')
        print(n, b)
