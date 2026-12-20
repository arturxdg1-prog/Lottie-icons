"""Light ambient bed + soft UI ticks for the icon video (48 kHz stereo WAV)."""
import numpy as np, wave, sys
SR = 48000; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 17.3; out = sys.argv[1]
import json
EV = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
n = int(SR * DUR); t = np.arange(n) / SR
L = np.zeros(n); Rr = np.zeros(n)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
# chords (midi notes), each ~4.3 s, soft overlap
chords = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 57, 60, 65], [55, 59, 62, 67]]
seg = DUR / len(chords)
for k, ch in enumerate(chords):
    t0 = k * seg - 0.6; t1 = (k + 1) * seg + 0.9
    env = np.clip((t - t0) / 1.4, 0, 1) * np.clip((t1 - t) / 1.6, 0, 1)
    env = np.sin(env * np.pi / 2) ** 2
    for j, m in enumerate(ch):
        f = midi(m)
        for det, pan in ((-0.0025, 0.25), (0.0025, 0.75)):
            ph = np.random.default_rng(k * 10 + j).uniform(0, 2 * np.pi)
            v = (np.sin(2 * np.pi * f * (1 + det) * t + ph) + 0.18 * np.sin(2 * np.pi * 2 * f * (1 + det) * t + ph)) * env
            v *= 0.022 * (1 + 0.25 * np.sin(2 * np.pi * 0.11 * t + j))
            L += v * (1 - pan); Rr += v * pan
# a low root for warmth
root = np.sin(2 * np.pi * midi(41) * t) * 0.025 * np.clip(t / 2, 0, 1)
L += root; Rr += root
# soft ticks
def tick(at, gain=0.12, f=2300, dec=0.018, pan=0.5):
    i0 = int(at * SR); m = int(0.12 * SR)
    if i0 >= n: return
    tt = np.arange(min(m, n - i0)) / SR
    v = np.sin(2 * np.pi * f * tt) * np.exp(-tt / dec) + 0.5 * np.sin(2 * np.pi * f * 0.5 * tt) * np.exp(-tt / (dec * 1.6))
    v *= gain
    L[i0:i0 + len(v)] += v * (1.2 - pan); Rr[i0:i0 + len(v)] += v * (0.2 + pan)
def swell(at, length=1.4, gain=0.05):
    i0 = int(at * SR); m = int(length * SR)
    tt = np.arange(min(m, n - i0)) / SR
    noise = np.random.default_rng(7).standard_normal(len(tt))
    # crude band-limited shimmer: smoothed noise times a rising sine bank
    k = np.ones(40) / 40; noise = np.convolve(noise, k, mode='same')
    env = np.sin(np.clip(tt / length, 0, 1) * np.pi) ** 2
    v = (noise * 0.6 + np.sin(2 * np.pi * (900 + 1200 * tt / length) * tt) * 0.3) * env * gain
    L[i0:i0 + len(v)] += v; Rr[i0:i0 + len(v)] += v
if EV is None:
    ev = [0.35, 2.85, 2.98, 3.11, 3.24, 3.37, 3.55, 5.05, 5.95, 6.45, 6.95, 7.45, 7.95, 9.15, 9.4, 9.65, 9.9, 11.95, 12.25, 12.55, 12.85, 14.3, 14.75]
    for k, a in enumerate(ev): tick(a, gain=0.10, f=2100 + 140 * (k % 4), pan=0.35 + 0.3 * ((k * 7) % 5) / 4)
    for a in [5.3 + 0.085 * i for i in range(6)]: tick(a, gain=0.035, f=3200, dec=0.008)
    swell(14.1, 1.6, 0.05)
else:
    for k, a in enumerate(EV['events']): tick(a, gain=0.075, f=2100 + 140 * (k % 4), pan=0.35 + 0.3 * ((k * 7) % 5) / 4)
    swell(EV['wave'] - 0.25, 1.6, 0.05)
# simple room: a few decaying delays
def room(x):
    y = x.copy()
    for d, g in ((0.031, 0.32), (0.047, 0.27), (0.071, 0.22), (0.113, 0.16), (0.173, 0.1)):
        s = int(d * SR); y[s:] += x[:-s] * g
    return y
L, Rr = room(L), room(Rr)
fade = np.clip(t / 0.4, 0, 1) * np.clip((DUR - t) / 1.2, 0, 1)
L *= fade; Rr *= fade
peak = max(np.abs(L).max(), np.abs(Rr).max()); g = 0.5 / peak
st = (np.stack([L, Rr], 1) * g * 32767).astype(np.int16)
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('ok', out, round(20 * np.log10(0.5), 1), 'dBFS peak')
