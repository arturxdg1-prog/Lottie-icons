"""Glyph icons (24-unit SVG, filled, evenodd) -> islands of bezier subpaths, for the 2.5D Lottie set."""
import re, math, json
import numpy as np
from svgpathtools import parse_path, Line, CubicBezier, QuadraticBezier, Arc
from shapely.geometry import Polygon

SVG_DIR = '/home/claude/icons50/svg'

def load_paths(name):
    s = open(f'{SVG_DIR}/{name}.svg').read()
    return [m for m in re.findall(r'<path[^>]*\sd="([^"]+)"', s)]

def to_cubics(seg):
    if isinstance(seg, CubicBezier): return [seg]
    if isinstance(seg, Line): a, b = seg.start, seg.end; return [CubicBezier(a, a + (b - a) / 3, a + 2 * (b - a) / 3, b)]
    if isinstance(seg, QuadraticBezier): return [CubicBezier(seg.start, seg.start + 2 / 3 * (seg.control - seg.start), seg.end + 2 / 3 * (seg.control - seg.end), seg.end)]
    if isinstance(seg, Arc):
        out = []
        n = max(1, int(abs(seg.delta) / 90 + 0.999))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p0, p3 = seg.point(t0), seg.point(t1)
            d0, d1 = seg.derivative(t0) * (t1 - t0), seg.derivative(t1) * (t1 - t0)
            out.append(CubicBezier(p0, p0 + d0 / 3, p3 - d1 / 3, p3))
        return out
    raise ValueError(type(seg))

class Sub:
    """one closed subpath: lottie vertices (v, i, o) in icon units (y down) and a flattened polygon"""
    def __init__(self, cubics):
        v, ii, oo = [], [], []
        for c in cubics:
            p0, p1, p2, p3 = c.start, c.control1, c.control2, c.end
            if v and abs(complex(*v[-1]) - p0) < 1e-6:
                oo[-1] = (p1 - p0)
            else:
                v.append((p0.real, p0.imag)); ii.append(0j); oo.append(p1 - p0)
            v.append((p3.real, p3.imag)); ii.append(p2 - p3); oo.append(0j)
        if len(v) > 1 and math.dist(v[0], v[-1]) < 1e-6:
            ii[0] = ii[-1]; v.pop(); ii.pop(); oo.pop()
        self.v = np.array(v); self.i = np.array([[c.real, c.imag] for c in ii]); self.o = np.array([[c.real, c.imag] for c in oo])
        pts = []
        for c in cubics:
            for t in np.linspace(0, 1, 9)[:-1]: p = c.point(t); pts.append((p.real, p.imag))
        self.poly = Polygon(pts).buffer(0) if len(pts) > 2 else Polygon()
        self.area = abs(self.poly.area)
        x, y = np.array(pts).T; self.signed = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
        self.bbox = (x.min(), y.min(), x.max(), y.max())
        self.c = (float(self.poly.centroid.x), float(self.poly.centroid.y)) if self.area > 0 else (x.mean(), y.mean())
    def lottie(self, M=np.eye(2), t=(0, 0)):
        M = np.asarray(M); t = np.asarray(t)
        v = self.v @ M.T + t; i = self.i @ M.T; o = self.o @ M.T
        return {"c": True, "v": [[round(a, 2), round(b, 2)] for a, b in v], "i": [[round(a, 2), round(b, 2)] for a, b in i], "o": [[round(a, 2), round(b, 2)] for a, b in o]}

def subpaths(name):
    subs = []
    for d in load_paths(name):
        p = parse_path(d)
        for sp in p.continuous_subpaths():
            cub = [c for seg in sp for c in to_cubics(seg)]
            if cub: subs.append(Sub(cub))
    return [s for s in subs if s.area > 1e-4]

def islands(name):
    """evenodd: a subpath inside an odd number of others is a hole of its tightest container"""
    subs = subpaths(name)
    depth, parent = [], []
    for k, s in enumerate(subs):
        cont = [j for j, o in enumerate(subs) if j != k and o.area > s.area and o.poly.contains(s.poly.representative_point())]
        depth.append(len(cont))
        parent.append(min(cont, key=lambda j: subs[j].area) if cont else None)
    isl = []
    for k, s in enumerate(subs):
        if depth[k] % 2 == 0:
            holes = [j for j in range(len(subs)) if parent[j] == k and depth[j] % 2 == 1]
            isl.append(dict(outer=k, holes=holes))
    for I in isl:
        o = subs[I['outer']]; I['bbox'] = o.bbox; I['c'] = o.c; I['area'] = o.area
    return subs, isl
