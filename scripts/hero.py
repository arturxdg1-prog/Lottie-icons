"""Static 3/4 'hero' poses of the 50 icons (silver and crystal): every part frozen at its rest state,
the whole icon held at one common tilt, so a grid of them reads evenly."""
import sys, os
sys.path.insert(0, '/home/claude/lot25')
import icons50 as I
import g25
import crystal50 as C
from glass import Scene

POSE = (0.42, 0.3, 0.0)
def const_tilt(u): return POSE
def freeze(P):
    m0 = P.motion
    P.motion = lambda u, m=m0: dict(m(0.0))
    if P.glow is not None:
        g0 = P.glow; P.glow = lambda u, g=g0: g(0.0)
    return P

def silver(name, out):
    parts, opts = I.SPECS[name]()
    for P in parts: freeze(P)
    return g25.build(name, parts, tilt=const_tilt, out=out)

def crystal(name, out):
    sp = C.special(name)
    if sp:
        gl, cores, opts = sp
        for P in gl + cores: C.fade_small(P)
    else:
        parts, opts = I.SPECS[name]()
        gl, cores = C.to_crystal(parts)
    for P in gl + cores: freeze(P)
    sc = Scene(gl + cores, tilt=const_tilt)
    return sc.write(name, C.layers_for(sc, gl, cores), out)

if __name__ == '__main__':
    for d in ('silver', 'crystal'): os.makedirs(f'/home/claude/lottie/hero/{d}', exist_ok=True)
    for n in I.SPECS:
        silver(n, f'/home/claude/lottie/hero/silver/{n}.json')
        crystal(n, f'/home/claude/lottie/hero/crystal/{n}.json')
    print('ok')
