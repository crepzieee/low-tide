"""All audio is synthesised here. No samples."""
import sys, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
O = sys.argv[1]; SR = 44100; R = np.random.default_rng(9)
def T(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2):
    s = butter(o, [lo, hi], 'band', fs=SR, output='sos') if lo and hi else butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'); return sosfilt(s, x)
def noise(d): return R.standard_normal(int(d * SR))
def slow(d, f, lo=0, hi=1):
    n = int(d * SR); k = max(3, int(d * f)); p = R.uniform(lo, hi, k); p = np.append(p, p[0]); x = np.linspace(0, k, n, endpoint=False); i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); return p[i] * (1 - t) + p[i + 1] * t
def loop(x, f=1.5):
    n = int(f * SR); w = np.linspace(0, 1, n) ; w = w if x.ndim == 1 else w[:, None]; y = x[n:].copy(); y[-n:] = y[-n:] * np.sqrt(1 - w) + x[:n] * np.sqrt(w); return y
def verb(x, d=1.8, mix=.3, dark=3500):
    t = T(d); o = []
    for _ in range(2): ir = bp(R.standard_normal(len(t)), None, dark) * np.exp(-t * 5.5 / d); ir /= np.sqrt((ir ** 2).sum()); o.append(fftconvolve(x if x.ndim == 1 else x.mean(1), ir))
    w = np.stack(o, 1); dry = np.zeros_like(w); dry[:len(x)] = x[:, None] if x.ndim == 1 else x; return dry * (1 - mix) + w * mix
def env(d, a, k): t = T(d); return np.minimum(t / a, 1) * np.exp(-t * k)
def save(n, x, pk=.8, ogg=False, loopwrap=False):
    x = np.asarray(x); x = x / (np.abs(x).max() + 1e-9) * pk; p = f'{O}/{n}.wav'
    import wave; w = wave.open(p, 'wb'); w.setnchannels(1 if x.ndim == 1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
    if ogg: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-c:a', 'libvorbis', '-q:a', '5', f'{O}/{n}.ogg'], check=True); os.remove(p)
st = lambda a, b: np.stack([a, b], 1)
# --- beds ---
d = 34; sea = [sum(bp(noise(d), 90, 700) * slow(d, .16, .15, 1) * .8 + bp(noise(d), 900, 5200) * slow(d, .2, 0, .5) ** 2 for _ in range(1)) for _ in range(2)]; save('sea', loop(st(*sea)), .6, True)
wind = [bp(noise(d), 120, 520) * slow(d, .35, .1, 1) + .35 * bp(noise(d), 700, 1500, 1) * slow(d, .5, 0, 1) ** 2 for _ in range(2)]; save('wind', loop(st(*wind)), .5, True)
d = 22; low = lambda: bp(noise(d), 22, 95) * 3.2 * slow(d, 1.4, .6, 1); mid = lambda: bp(noise(d), 140, 900) * slow(d, 2, .5, 1) + bp(noise(d), 1200, 7000) * .45 * slow(d, 3, .3, 1); r = low(); save('roar', loop(st(r + mid(), r + mid())), .85, True)
d = 30; cv = np.zeros(int(d * SR))
for _ in range(34): t = T(.35); f = R.uniform(900, 2300); q = np.sin(2 * np.pi * (f * t + 500 * t * t)) * np.exp(-t * R.uniform(18, 40)) * R.uniform(.2, 1); i = int(R.uniform(0, d - 1) * SR); cv[i:i + len(q)] += q
save('cave', loop((verb(cv, 3.4, .72) + st(*[np.pad(bp(noise(d), 60, 190) * .35, (0, int(3.4 * SR) - 1)) for _ in range(2)]))[:int(d * SR)]), .5, True)
d = 28; cr = np.zeros(int(d * SR))
for _ in range(13):
    L = R.uniform(.5, 1.7); t = T(L); rate = np.interp(t, [0, L * .5, L], R.uniform(14, 60, 3)); ph = np.cumsum(rate) / SR; im = np.diff(np.floor(ph), prepend=0) * R.uniform(.5, 1, len(t)); q = sum(lfilter([1], [1, -2 * .9965 * np.cos(2 * np.pi * f / SR), .9965 ** 2], im) for f in R.uniform(180, 900, 4)); q *= np.sin(np.pi * t / L); i = int(R.uniform(0, d - 2) * SR); cr[i:i + len(q)] += q / np.abs(q).max() * R.uniform(.3, 1)
save('creak', loop((verb(cr, 1.3, .45, 2200))[:int(d * SR)]), .5, True)
# --- steps ---
for i in range(4):
    e = env(.32, .012, 17); t = T(.32); save(f'step_sand{i}', bp(noise(.32), 250, 2400, 1) * e * (.6 + .4 * np.sin(2 * np.pi * R.uniform(24, 34) * t)) + bp(noise(.32), 50, 160) * env(.32, .004, 32) * 1.5, .55)
    sl = bp(noise(.42), 500, 6000, 1) * (env(.42, .02, 13) + .5 * np.roll(env(.42, .02, 22), int(.12 * SR))); save(f'step_wet{i}', sl + bp(noise(.42), 90, 420) * env(.42, .004, 24) * 1.6, .55)
    f = R.uniform(92, 128); t = T(.3); save(f'step_wood{i}', sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (20 + 11 * k)) / k for k in (1, 2.3, 3.9, 6.1)) + bp(noise(.3), 800, 4000, 1) * env(.3, .001, 70) * .5, .6)
    save(f'step_rock{i}', bp(noise(.22), 900, 6500, 1) * env(.22, .001, 45) + bp(noise(.22), 90, 340) * env(.22, .002, 42) * 1.3, .5)
# --- one shots ---
def ding(f, d, k, parts=((1, 1), (2.76, .5), (5.4, .3), (8.9, .15))): t = T(d); return sum(a * np.sin(2 * np.pi * f * p * t + R.uniform(0, 6)) * np.exp(-t * k * (1 + p * .25)) for p, a in parts)
for i in range(3):
    x = np.zeros(int(.8 * SR))
    for j in range(6): q = ding(R.uniform(2300, 4300), .3, 16); s = int(j * R.uniform(.025, .05) * SR); x[s:s + len(q)] += q * R.uniform(.4, 1)
    save(f'coin{i}', verb(x, .8, .15)[:int(1.1 * SR)], .55)
x = np.zeros(int(2.6 * SR))
for j in range(46): q = ding(R.uniform(1700, 4600), .35, 13); s = int(abs(R.normal(.35, .34)) * SR); x[s:s + len(q)] += q[:len(x) - s] * R.uniform(.2, 1)
save('deposit', verb(x, 1.2, .2)[:int(3 * SR)], .6)
t = T(1.1); g = np.interp(t, [0, 1.1], [30, 75]); im = np.diff(np.floor(np.cumsum(g) / SR), prepend=0) * R.uniform(.4, 1, len(t)); hinge = sum(lfilter([1], [1, -2 * .996 * np.cos(2 * np.pi * f / SR), .996 ** 2], im) for f in (430, 780, 1240)) * np.sin(np.pi * t / 1.1) ** .5; hinge /= np.abs(hinge).max(); th = np.zeros_like(t); q = bp(noise(.3), 60, 400) * env(.3, .002, 20); th[-len(q):] = q / np.abs(q).max(); save('chest', verb(hinge * .5 + th, 1, .2), .6)
def conch(d, f0):
    t = T(d); f = f0 * (1 - .10 * np.exp(-t * 5) + .004 * np.sin(2 * np.pi * 4.6 * t) * np.minimum(t, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; a = np.minimum(t / .22, 1) * np.minimum((d - t) / .7, 1); return (np.tanh(sum(np.sin(ph * k) * w for k, w in ((1, 1), (2, .75), (3, .5), (4, .28), (5, .16), (6, .08))) * 1.3) + bp(noise(d), 300, 1400, 1) * .13) * a
save('horn', verb(np.concatenate([conch(2.4, 146.8), np.zeros(SR // 3), conch(3.6, 146.8 * 1.0)]), 4.2, .5, 2600), .85, True)
bell = verb(sum(ding(f, 6, k, ((1, 1),)) * a for f, k, a in ((131, .5, .8), (262, .7, 1), (311, .9, .7), (393, 1.2, .5), (524, 1.6, .6), (786, 2.6, .3), (1090, 4, .2))), 3, .3); save('bell', bell, .7, True)
hb = lambda s: np.sin(2 * np.pi * np.cumsum(np.linspace(68, 38, int(.22 * SR))) / SR) * env(.22, .008, 17) * s; x = np.zeros(SR); x[:len(hb(1))] += hb(1); i = int(.27 * SR); x[i:i + len(hb(1))] += hb(.7); save('heart', x, .8)
t = T(5); save('drown', st(*[bp(noise(5), 30, 500) * np.exp(-t * .5) * 2.4 + bp(noise(5), 500, 5000) * np.exp(-t * 3.4) + sum(np.where((t > s) & (t < s + .12), np.sin(2 * np.pi * (f * (t - s) + 1700 * (t - s) ** 2)) * np.sin(np.pi * np.clip((t - s) / .12, 0, 1)) * .35, 0) for s, f in zip(R.uniform(.6, 4.6, 44), R.uniform(180, 620, 44))) for _ in range(2)]), .9, True)
for i in range(3):
    x = np.zeros(int(1.9 * SR))
    for j in range(2 + i): L = .34; t = T(L); f = np.interp(t, [0, .06, .2, L], [900, 1500 + 120 * i, 1280, 820]); ph = 2 * np.pi * np.cumsum(f) / SR; q = np.tanh(np.sin(ph) + .6 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.sin(np.pi * t / L) ** .6; s = int(j * .4 * SR); x[s:s + len(q)] += q * (1 - .15 * j)
    save(f'gull{i}', bp(verb(x, 1.6, .45), 500, None) if False else verb(bp(x, 700, 5200), 1.6, .5), .4)
# --- music ---
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d, br=.5):
    n = int(SR / f); b = R.uniform(-1, 1, n); b = lfilter([br, 1 - br], [1], b); x = np.zeros(int(d * SR)); x[:n] = b; a = np.zeros(n + 2); a[0] = 1; a[n] = -.4985 * 1.0; a[n + 1] = -.4985; return lfilter([1], a, x) * np.minimum(1, (d - T(d)) / .1)
def reed(f, d, a=.5, rel=.9):
    t = T(d); v = 1 + .0035 * np.sin(2 * np.pi * 5 * t); o = 0
    for det in (.9975, 1, 1.003): ph = 2 * np.pi * np.cumsum(f * det * v) / SR; o = o + sum(np.sin(ph * k + k) / k ** 1.25 for k in range(1, 9) if f * k < 9000)
    return o * np.minimum(t / a, 1) * np.minimum((d - t) / rel, 1)
def place(buf, x, t, g, pan=0): i = int(t * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x), 0] += x * g * (1 - pan) ; buf[i:i + len(x), 1] += x * g * (1 + pan)
beat = .62; bar = beat * 3; bars = 32; D = bar * bars; m = np.zeros((int((D + 5) * SR), 2))
ch = [(38, 50, 53, 57), (36, 48, 52, 55), (34, 46, 50, 53), (33, 45, 49, 52), (38, 50, 53, 57), (41, 48, 53, 57), (43, 46, 50, 55), (33, 45, 49, 52)]
mel = [(0, 74, 2), (2, 72, 1), (3, 69, 3), (6, 70, 2), (8, 69, 1), (9, 67, 2), (11, 64, 1), (12, 65, 2), (14, 67, 1), (15, 69, 3), (18, 67, 1.5), (19.5, 65, 1.5), (21, 64, 3)]
for b in range(bars):
    c = ch[b % 8]; t0 = b * bar; full = 8 <= b < 28
    for n in c[1:]: place(m, bp(reed(N(n), bar * 1.25, .9, .9), None, 1500), t0, .030 if full else .022, R.uniform(-.4, .4))
    place(m, bp(reed(N(c[0]), bar * 1.2, .5, .8), None, 420), t0, .06)
    for k, n in enumerate((c[1], c[2] + 12, c[3], c[2] + 12, c[1] + 12, c[3])): 
        if b >= 4 or k % 2 == 0: place(m, pluck(N(n + 12), 1.7), t0 + k * beat / 2 + R.uniform(0, .012), .16 * R.uniform(.7, 1), (-.35, .35)[k % 2])
for rep in (8, 16, 24):
    for s, n, L in mel:
        if rep == 24 and s >= 12: continue
        place(m, bp(reed(N(n - (0 if rep == 16 else 12)), L * beat * 1.15, .07, .2), 200, 3200), (rep * 3 + s) * beat, .055, .12)
w = verb(m, 2.8, .32); n = int(D * SR); o = w[:n].copy(); tail = w[n:n + 7 * SR]; o[:len(tail)] += tail; save('calm', o, .62, True)
bpm = 152; q = 60 / bpm; bars = 16; D = bars * 4 * q; m = np.zeros((int((D + 4) * SR), 2))
def taiko(f, d=.7): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 38))) / SR) * np.exp(-t * 7.5) + bp(noise(d), 200, 2600, 1) * np.exp(-t * 60) * .5
root = [38, 38, 34, 36, 38, 38, 41, 33]
for b in range(bars):
    t0 = b * 4 * q; r_ = root[b % 8]
    for s, g, f in ((0, 1, 58), (1.5, .6, 74), (2, .8, 58), (3, .7, 74), (3.5, .75, 74)): place(m, taiko(f), t0 + s * q, .55 * g, R.uniform(-.2, .2))
    if b % 4 == 3: [place(m, taiko(92 - 5 * k), t0 + (2 + k * .25) * q, .4, (-.5, .5)[k % 2]) for k in range(8)]
    for k in range(8): x = reed(N(r_ + (12 if k in (3, 6) else 0) + 12), q * .46, .012, .07); place(m, bp(x, 90, 1700), t0 + k * q / 2, .16 * (1.25 if k % 4 == 0 else .85), -.2)
    if b >= 4: [place(m, bp(reed(N(n), 4 * q * 1.05, .3, .3), 200, 2600), t0, .045, p) for n, p in ((r_ + 24, -.5), (r_ + 27 if r_ in (38, 33) else r_ + 28, .5), (r_ + 31, .1))]
    if b >= 8: x = conch(4 * q, N(r_ + 24 + (7 if b % 2 else 0))); place(m, x, t0, .10)
w = verb(m, 1.6, .2); n = int(D * SR); o = w[:n].copy(); tail = w[n:n + 5 * SR]; o[:len(tail)] += tail; save('chase', np.tanh(o / np.abs(o).max() * 1.6), .8, True)
