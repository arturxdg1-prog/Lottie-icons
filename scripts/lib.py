"""2.5D Lottie toolkit: project a three.js icon scene with its own perspective camera into 2D paths,
fit eased keyframes and write bodymovin JSON. Shared by the card, check, document, user and safe icons."""
import json, math
import numpy as np

FR, SZ = 60, 512
TAU = math.tau

# ---------- easing (same as kit.js) ----------
def clamp01(x): return min(1.0, max(0.0, x))
def seg(u, a, b): return clamp01((u - a) / (b - a))
def e_io(x): return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def e_io5(x): return 16 * x ** 5 if x < 0.5 else 1 - (-2 * x + 2) ** 5 / 2
def e_out(x): return 1 - (1 - x) ** 3
def e_back(x): c1 = 1.4; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def bell(u, a, b, c, d, ei=e_io, eo=e_io): return ei(seg(u, a, b)) * (1 - eo(seg(u, c, d)))
def smooth(a, b, x): t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t)

# ---------- camera (main.js pose, square tile, FOVK 0.8) ----------
FOV = math.radians(22 * (4 / 3) * 0.8)
CROP = (0, 0, 1440)        # region of the 1440 px video tile mapped onto the SZ canvas
def camera(u, cy, R1, tx=0.0):
    c = bell(u, 0.04, 0.3, 0.72, 0.97)
    az = c * 0.5 + c * math.sin(u * TAU) * -0.05
    el = c * 0.48
    R = 10 + (R1 - 10) * c
    ty = cy - c * 0.12; txx = c * tx
    pos = np.array([txx + R * math.sin(az) * math.cos(el), ty + R * math.sin(el), R * math.cos(az) * math.cos(el)])
    tgt = np.array([txx, ty, 0.0])
    f = tgt - pos; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    up = np.cross(r, f)
    return pos, r, up, f, c
def project(cam, p):
    pos, r, up, f, _ = cam
    d = np.asarray(p, float) - pos
    x, y, z = d @ r, d @ up, d @ f
    t = math.tan(FOV / 2)
    X = (x / z / t + 1) / 2 * 1440; Y = (1 - y / z / t) / 2 * 1440
    return np.array([(X - CROP[0]) * SZ / CROP[2], (Y - CROP[1]) * SZ / CROP[2]])
def depth(cam, p): pos, r, up, f, _ = cam; return float((np.asarray(p, float) - pos) @ f)
def px_per_unit(cam, p):
    """screen pixels per world unit at point p (for spheres, glows)"""
    return float(np.linalg.norm(project(cam, np.asarray(p, float) + cam[1] * 0.01) - project(cam, p)) / 0.01)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    if ax == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if ax == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def axis_angle(ax, a):
    ax = np.asarray(ax, float); ax /= np.linalg.norm(ax)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def xform(R, t, s=(1, 1, 1)):
    """local -> world: p' = t + R @ (s * p)"""
    R = np.asarray(R, float); t = np.asarray(t, float); s = np.asarray(s, float)
    return lambda p: t + R @ (s * np.asarray(p, float))
def chain(*fs):
    """chain(parent, child): world = parent(child(p))"""
    def g(p):
        for f in fs[::-1]: p = f(p)
        return p
    return g

# ---------- rounded polygons (kit.js roundPoly) as bezier outlines ----------
def round_poly(verts, inset=0.0):
    """verts: [(x, y, r)] counter-clockwise. Returns corners: list of (p_in, p_out, h_in, h_out) in local 2D,
    where the arc runs p_in -> p_out with bezier handles (relative) h_in at p_in (outgoing) and h_out at p_out (incoming).
    inset shrinks the outline by that distance (bevel face)."""
    n = len(verts); out = []
    for k in range(n):
        px, py, _ = verts[k - 1]; vx, vy, r = verts[k]; nx, ny, _ = verts[(k + 1) % n]
        d1 = np.array([vx - px, vy - py]); d1 /= np.linalg.norm(d1)
        d2 = np.array([nx - vx, ny - vy]); d2 /= np.linalg.norm(d2)
        phi = math.atan2(d1[0] * d2[1] - d1[1] * d2[0], d1 @ d2)
        n1 = np.array([-d1[1], d1[0]]); n2 = np.array([-d2[1], d2[0]])   # inward normals (ccw)
        if r > inset + 1e-6:
            t = r * math.tan(phi / 2)
            t1 = np.array([vx, vy]) - d1 * t; c = t1 + n1 * r
            rr = r - inset
            a = c - n1 * rr; b = c - n2 * rr
            k_ = 4 / 3 * math.tan(phi / 4) * rr
            out.append((a, b, d1 * k_, -d2 * k_))
        else:   # sharp corner of the inset outline
            m = n1 + n2; m /= np.linalg.norm(m)
            s_ = math.sin((math.pi - phi) / 2)
            q = np.array([vx, vy]) + m * (inset / max(s_, 1e-6))
            out.append((q, q.copy(), np.zeros(2), np.zeros(2)))
    return out
def rrect(w, h, r, cx=0.0, cy=0.0, inset=0.0):
    return round_poly([(cx - w / 2, cy - h / 2, r), (cx + w / 2, cy - h / 2, r), (cx + w / 2, cy + h / 2, r), (cx - w / 2, cy + h / 2, r)], inset)
def circ(r, cx=0.0, cy=0.0, inset=0.0):
    rr = r - inset; k = 4 / 3 * math.tan(math.pi / 8) * rr; out = []
    for a in range(4):
        a0 = a * math.pi / 2; a1 = a0 + math.pi / 2
        p0 = np.array([cx + rr * math.cos(a0), cy + rr * math.sin(a0)]); p1 = np.array([cx + rr * math.cos(a1), cy + rr * math.sin(a1)])
        out.append((p0, p1, np.array([-math.sin(a0), math.cos(a0)]) * k, -np.array([-math.sin(a1), math.cos(a1)]) * k))
    return out
def corners_to_vio(corners):
    """corner arcs -> lottie vertex list in local 2D; coincident neighbours are merged"""
    pts = []
    for (a, b, ha, hb) in corners:
        pts.append([np.array(a, float), np.zeros(2), np.array(ha, float)])
        pts.append([np.array(b, float), np.array(hb, float), np.zeros(2)])
    out = []
    for p in pts:
        if out and np.linalg.norm(out[-1][0] - p[0]) < 1e-9:
            out[-1][2] = out[-1][2] + p[2]; out[-1][1] = out[-1][1] + p[1]
        else: out.append(p)
    if len(out) > 1 and np.linalg.norm(out[-1][0] - out[0][0]) < 1e-9:
        out[0][1] = out[0][1] + out[-1][1]; out[0][2] = out[0][2] + out[-1][2]; out.pop()
    return [p[0] for p in out], [p[1] for p in out], [p[2] for p in out]
def dense_corners(corners, n=24):
    pts = []
    for (a, b, ha, hb) in corners:
        p0, p1, p2, p3 = a, a + ha, b + hb, b
        for k in range(n + 1):
            t = k / n
            pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)
    return pts
def poly_vio(pts):
    return [np.array(p, float) for p in pts], [np.zeros(2)] * len(pts), [np.zeros(2)] * len(pts)

# ---------- projection of planar paths ----------
def proj_path(cam, xf, vio, z):
    v, i, o = vio; V, I, O = [], [], []
    for p, ii, oo in zip(v, i, o):
        P = project(cam, xf((p[0], p[1], z))); V.append(P)
        I.append(project(cam, xf((p[0] + ii[0], p[1] + ii[1], z))) - P if np.any(ii) else np.zeros(2))
        O.append(project(cam, xf((p[0] + oo[0], p[1] + oo[1], z))) - P if np.any(oo) else np.zeros(2))
    return V, I, O
def proj_pts(cam, xf, pts, z): return [project(cam, xf((p[0], p[1], z))) for p in pts]

def support_bridge(vis, hid):
    """quad joining two offset copies of a convex outline on their silhouette sides (from dense samples)"""
    vis = np.asarray(vis); hid = np.asarray(hid)
    cv, ch = vis.mean(0), hid.mean(0)
    d = ch - cv; L = np.linalg.norm(d)
    if L < 1e-6: d = np.array([1.0, 0]); L = 1
    d = d / L; nrm = np.array([-d[1], d[0]])
    def pick(P, sgn): sc = sgn * (P @ nrm) + 1e-4 * (P @ d); return P[int(np.argmax(sc))]
    return [pick(vis, 1), pick(hid, 1), pick(hid, -1), pick(vis, -1)]

LK = np.array([-0.45, 0.35, 1.0]); LK /= np.linalg.norm(LK)
def shade_of(P): return 34 * (1 - P['nv']) ** 1.3 + 10 * (1 - max(0.0, float(P['n'] @ LK)))
def _hull(P):
    idx = sorted(range(len(P)), key=lambda k: (P[k][0], P[k][1]))
    cr = lambda o, a, b: (P[a][0] - P[o][0]) * (P[b][1] - P[o][1]) - (P[a][1] - P[o][1]) * (P[b][0] - P[o][0])
    lo, up = [], []
    for k in idx:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], k) <= 0: lo.pop()
        lo.append(k)
    for k in reversed(idx):
        while len(up) >= 2 and cr(up[-2], up[-1], k) <= 0: up.pop()
        up.append(k)
    return lo[:-1] + up[:-1]
def hull_bridge(vis, hid):
    """quad between the two outlines along their common outer tangents (exact under perspective);
    falls back to the parallel-offset bridge when one outline holds the other"""
    vis = np.asarray(vis); hid = np.asarray(hid); n = len(vis)
    P = np.vstack([vis, hid]); h = _hull(P)
    tr_ = [(h[k], h[(k + 1) % len(h)]) for k in range(len(h)) if (h[k] < n) != (h[(k + 1) % len(h)] < n)]
    if len(tr_) != 2: return support_bridge(vis, hid)
    (a1, b1), (a2, b2) = tr_
    if a1 < n: p1, q1, q2, p2 = P[a1], P[b1], P[a2], P[b2]       # vis -> hid, then hid -> vis
    else: p1, q1, q2, p2 = P[a2], P[b2], P[a1], P[b1]
    return [p1, q1, q2, p2]
def prism(cam, xf, corners, D, bevel=0.0, z0=0.0, cap=None):
    """Extruded convex rounded outline (kit.js slab), local z from z0-D/2 to z0+D/2.
    Returns dict: face (visible cap, inset by the bevel), body = hidden outline + bridge, front flag, facing value."""
    vio_full = corners_to_vio(corners)
    nrm_l = xf((0, 0, z0 + 1)) - xf((0, 0, z0)); nrm_l /= np.linalg.norm(nrm_l)
    cen = xf((0, 0, z0))
    vdir = cam[0] - cen; vdir /= np.linalg.norm(vdir)
    front = bool(nrm_l @ vdir > 0)
    zc = D / 2 - bevel * 0.5           # where the full outline sits (middle of the bevel)
    zv, zh = (z0 + zc, z0 - zc) if front else (z0 - zc, z0 + zc)
    zf = z0 + D / 2 if front else z0 - D / 2
    dense = dense_corners(corners)
    dv, dh = proj_pts(cam, xf, dense, zv), proj_pts(cam, xf, dense, zh)
    face_c = [(a, b, ha, hb) for (a, b, ha, hb) in corners] if bevel <= 0 else None
    capc = cap if cap is not None else corners
    return dict(front=front, nv=abs(float(nrm_l @ vdir)), n=nrm_l if front else -nrm_l,
                face=proj_path(cam, xf, corners_to_vio(capc), zf),
                vis=proj_path(cam, xf, vio_full, zv), hidden=proj_path(cam, xf, vio_full, zh),
                br=hull_bridge(dv, dh), zf=zf)

def sarea(P):
    P = np.asarray(P); x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def rev_vio(p): v, i, o = p; return (v[::-1], o[::-1], i[::-1])

def fix_winding(frames, key, hid='hidden', br='br'):
    """make the hidden outline and the side quad of a prism turn the same way (they share one nonzero fill)"""
    fr0 = [f[key] for f in frames]
    sw = [0] + [k for k in range(1, len(fr0)) if fr0[k]['front'] != fr0[k - 1]['front']] + [len(fr0)]
    for a, b in zip(sw[:-1], sw[1:]):
        votes = []
        for P in fr0[a:b]:
            ah = sarea(P[hid][0]); ab = sarea(P[br])
            if abs(ah) > 20 and abs(ab) > 20: votes.append(np.sign(ah) != np.sign(ab))
        if votes and sum(votes) > len(votes) / 2:
            for P in fr0[a:b]: P[hid] = rev_vio(P[hid]); P['vis'] = rev_vio(P['vis'])
    for P in fr0:
        ah = sarea(P[hid][0]); ab = sarea(P[br])
        if abs(ah) > 20 and abs(ab) > 1e-6 and np.sign(ah) != np.sign(ab): P[br] = P[br][::-1]
    return [k for k in range(1, len(fr0)) if fr0[k]['front'] != fr0[k - 1]['front']]

# ---------- keyframe fitting: greedy eased segments, tolerance follows speed ----------
def r1(x): y = round(float(x), 1); return int(y) if y == int(y) else y
JUMP = 18.0
def fit_track(vals, tol, breaks=()):
    n = len(vals); brk = set(breaks)
    for k in range(1, n):
        if float(np.max(np.abs(vals[k] - vals[k - 1]))) > JUMP: brk.add(k)
    spd = np.array([0.0] + [float(np.max(np.abs(vals[k] - vals[k - 1]))) for k in range(1, n)])
    spd = np.maximum(spd, np.concatenate([spd[1:], [0.0]]))
    tl = np.clip(2.5 * spd, 0.2 * tol, tol)
    out = []; a = 0
    def try_seg(a, b):
        A, B = vals[a], vals[b]; dv = B - A; L2 = float(dv @ dv)
        us = np.array([(i - a) / (b - a) for i in range(a + 1, b)])
        if len(us) == 0: return (1 / 3, 2 / 3), 0.0
        if L2 < 1e-12:
            return (1 / 3, 2 / 3), max(float(np.max(np.abs(vals[i] - A))) / tl[i] * tol for i in range(a + 1, b))
        s_ = np.array([float((vals[i] - A) @ dv) / L2 for i in range(a + 1, b)])
        b1 = 3 * (1 - us) ** 2 * us; b2 = 3 * (1 - us) * us ** 2; rhs = s_ - us ** 3
        y, *_ = np.linalg.lstsq(np.column_stack([b1, b2]), rhs, rcond=None)
        y1, y2 = float(np.clip(y[0], -1.5, 2.5)), float(np.clip(y[1], -1.5, 2.5))
        err = 0.0
        for k, i in enumerate(range(a + 1, b)):
            uu = us[k]; e = 3 * (1 - uu) ** 2 * uu * y1 + 3 * (1 - uu) * uu ** 2 * y2 + uu ** 3
            err = max(err, float(np.max(np.abs(A + e * dv - vals[i]))) / tl[i] * tol)
        return (y1, y2), err
    while a < n - 1:
        if a + 1 in brk:
            out.append((a, vals[a], 'hold')); a += 1; continue
        b = a + 1; best = (b, (1 / 3, 2 / 3))
        while b < n:
            ease, err = try_seg(a, b)
            if err > tol: break
            best = (b, ease)
            if b + 1 in brk: break
            b += 1
        out.append((a, vals[a], best[1])); a = best[0]
    out.append((n - 1, vals[n - 1], None))
    return out
def to_kfs(fitted, enc):
    ks = []
    for t, v, ease in fitted:
        k = {"t": t, "s": enc(v)}
        if ease is not None:
            if ease == 'hold': k["h"] = 1
            else: k["o"] = {"x": 0.33, "y": round(ease[0], 2)}; k["i"] = {"x": 0.67, "y": round(ease[1], 2)}
        ks.append(k)
    return ks

class Tracks:
    """keyframe tracks fitted over a list of per-frame dicts"""
    TOL = 1.0
    def __init__(self, frames): self.frames = frames
    def path(self, get, tol=None, breaks=()):
        tol = tol or self.TOL
        vals = []
        nv = len(get(self.frames[0])[0])
        for fr in self.frames:
            v, i, o = get(fr); vals.append(np.concatenate([np.ravel(v), np.ravel(i), np.ravel(o)]))
        fitted = fit_track(vals, tol, breaks)
        def enc(x):
            v = x[:2 * nv].reshape(-1, 2); i = x[2 * nv:4 * nv].reshape(-1, 2); o = x[4 * nv:].reshape(-1, 2)
            return [{"c": True, "v": [[r1(a), r1(b)] for a, b in v], "i": [[round(a), round(b)] for a, b in i], "o": [[round(a), round(b)] for a, b in o]}]
        ks = to_kfs(fitted, enc)
        if len(ks) == 2 and np.allclose(fitted[0][1], fitted[1][1]): return {"a": 0, "k": ks[0]["s"][0]}
        return {"a": 1, "k": ks}
    def poly(self, get, tol=None, breaks=()):
        return self.path(lambda fr: poly_vio(get(fr)), tol, breaks)
    def val(self, get, tol, hold=False, breaks=()):
        vals = [np.atleast_1d(np.array(get(fr), dtype=float)) for fr in self.frames]
        if hold:
            ks, last = [], None
            for fr, v in zip(self.frames, vals):
                if last is None or not np.allclose(v, last): ks.append({"t": fr['t'], "s": [r1(x) for x in v], "h": 1}); last = v
            return {"a": 1, "k": ks} if len(ks) > 1 else {"a": 0, "k": [r1(x) for x in vals[0]]}
        fitted = fit_track(vals, tol, breaks)
        if all(np.allclose(f[1], vals[0], atol=1e-3) for f in fitted): return {"a": 0, "k": [r1(x) for x in vals[0]]}
        return {"a": 1, "k": to_kfs(fitted, lambda x: [r1(a) for a in x])}

# ---------- lottie building blocks ----------
def sv(v): return {"a": 0, "k": v}
def hexc(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def grad(stops, ops=None):
    flat = []
    for p, c in stops: flat += [p] + [round(x, 4) for x in hexc(c)]
    for p, o in (ops or []): flat += [p, o]
    return {"p": len(stops), "k": sv(flat)}
def gf(stops, s, e, t=1, ops=None, o=100):
    g = {"ty": "gf", "o": sv(o) if not isinstance(o, dict) else o, "r": 1, "g": grad(stops, ops), "s": s, "e": e, "t": t}
    if t == 2: g["h"] = sv(0); g["a"] = sv(0)
    return g
def fl(c, o=100): return {"ty": "fl", "c": sv(hexc(c) + [1]), "o": o if isinstance(o, dict) else sv(o), "r": 1}
def stk(c, o=100, w=1): return {"ty": "st", "c": sv(hexc(c) + [1]), "o": o if isinstance(o, dict) else sv(o), "w": w if isinstance(w, dict) else sv(w), "lc": 2, "lj": 2, "ml": 4}
def shp(ks): return {"ty": "sh", "ks": ks}
def ell(size, pos): return {"ty": "el", "d": 1, "s": size, "p": pos}
def tr(**k):
    d = {"ty": "tr", "p": sv([0, 0]), "a": sv([0, 0]), "s": sv([100, 100]), "r": sv(0), "o": sv(100), "sk": sv(0), "sa": sv(0)}
    d.update(k); return d
def grp(nm, items, **k): return {"ty": "gr", "nm": nm, "it": items + [tr(**k)], "np": len(items)}
def layer(ind, nm, shapes, op, o=None):
    ks = {"o": o or sv(100), "r": sv(0), "p": sv([0, 0, 0]), "a": sv([0, 0, 0]), "s": sv([100, 100, 100])}
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": nm, "sr": 1, "ks": ks, "ao": 0, "shapes": shapes, "ip": 0, "op": op, "st": 0, "bm": 0}
def radial(T, getc, getr, color, ops, tol=0.8, o=None):
    """a soft round glow or shade: circle with a radial gradient fading to 0"""
    return grp("glow", [ell(T.val(lambda fr: [2 * getr(fr), 2 * getr(fr)], tol), T.val(getc, tol * 0.75)),
                        gf([(0, color), (1, color)], T.val(getc, tol * 0.75), T.val(lambda fr: list(np.array(getc(fr)) + [getr(fr), 0]), tol * 0.75), t=2, ops=ops)],
               o=o or sv(100))
def write(path, name, layers, op):
    for k, L in enumerate(layers): L["ind"] = k + 1
    anim = {"v": "5.12.2", "fr": FR, "ip": 0, "op": op, "w": SZ, "h": SZ, "nm": name, "ddd": 0, "assets": [], "layers": layers, "markers": []}
    s = json.dumps(anim, separators=(',', ':'))
    open(path, 'w').write(s)
    return len(s)
def floor_ellipse(cam, c3, hx, hz):
    """screen ellipse of a floor disc: centre, half axes, angle (deg)"""
    c2 = project(cam, c3); ax = project(cam, np.asarray(c3) + [hx, 0, 0]) - c2; az_ = project(cam, np.asarray(c3) + [0, 0, hz]) - c2
    U_, S_, Vt = np.linalg.svd(np.column_stack([ax, az_]))
    return c2, S_[0], S_[1], math.degrees(math.atan2(U_[1, 0], U_[0, 0]))
def shadow_grp(T, get, ops, nm="shadow"):
    """get(fr) -> (centre, half-axis a, half-axis b, angle deg); a unit circle scaled into that ellipse"""
    return grp(nm, [ell(sv([200, 200]), sv([0, 0])), gf([(0, '#000000'), (1, '#000000')], sv([0, 0]), sv([100, 0]), t=2, ops=ops)],
               p=T.val(lambda fr: get(fr)[0], 0.6), r=T.val(lambda fr: get(fr)[3], 0.4),
               s=T.val(lambda fr: [get(fr)[1], max(get(fr)[2], 10)], 0.8))

# ---------- layer helpers ----------
SILVER_FACE = [(0, '#fdfdfe'), (0.6, '#eff0f3'), (1, '#dcdde2')]
SILVER_BODY = [(0, '#e6e7eb'), (1, '#aeb0b6')]
ORANGE_FACE = [(0, '#ff6a1c'), (0.55, '#ff7c2a'), (1, '#ff9638')]
ORANGE_BODY = [(0, '#f05a14'), (1, '#c93e08')]
def freeze(frames, keys, visible):
    """while a part is hidden, hold its last visible geometry so its tracks need no keys"""
    last = None
    for fr in frames:
        if visible(fr): last = {k: fr[k] for k in keys}
        elif last is not None: fr.update(last)
    first = next((fr for fr in frames if visible(fr)), None)
    if first is not None:
        for fr in frames:
            if visible(fr): break
            fr.update({k: first[k] for k in keys})
def face_group(T, key, stops, g0, g1, breaks, extra=(), stroke=True, gtol=3.0, nm="face", tol=None):
    items = [shp(T.path(lambda fr: fr[key]['face'], tol, breaks=breaks))]
    if stroke: items.append(stk('#ffffff', T.val(lambda fr: 75 * min(1.0, fr[key]['nv'] / 0.3), 2.0)))
    items.append(fl('#15161b', T.val(lambda fr: shade_of(fr[key]), 0.8)))
    items += list(extra)
    items.append(gf(stops, T.val(g0, gtol), T.val(g1, gtol)))
    return grp(nm, items)
def gst(stops, s, e, w):
    return {"ty": "gs", "o": sv(100), "w": sv(w), "g": grad(stops), "s": s, "e": e, "t": 1, "lc": 2, "lj": 2, "ml": 4}
def body_group(T, key, stops, g0, g1, breaks, gtol=3.0, nm="body", tol_h=0.8, edge=3):
    """silhouette of a prism: front outline + back outline + side quad under one nonzero fill;
    a thin stroke of the same gradient closes the sub-pixel dents where the pieces meet"""
    s0, e0 = T.val(g0, gtol), T.val(g1, gtol)
    items = [shp(T.path(lambda fr: fr[key]['vis'], tol_h, breaks=breaks)), shp(T.path(lambda fr: fr[key]['hidden'], tol_h, breaks=breaks)),
             shp(T.poly(lambda fr: fr[key]['br'], tol_h, breaks=breaks))]
    if edge: items.append(gst(stops, s0, e0, edge))
    items.append(gf(stops, s0, e0))
    return grp(nm, items)
