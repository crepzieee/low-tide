"""Voices for the dinosaurs. Closed-mouth booms and rattles worked up from what birds and crocodiles do, not from any film. usage: gen_snd4.py <sounds.json>"""
import sys, json, base64, subprocess, numpy as np
SR = 44100; R = np.random.default_rng(8); J = sys.argv[1]; pack = json.load(open(J)); T = lambda d: np.arange(int(d * SR)) / SR; TAU = 2 * np.pi
def bp(x, lo, hi, k=4): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt(1 + (lo / f) ** k) / np.sqrt(1 + (f / hi) ** k), len(x))
def env(t, d, a, r): return np.clip(t / a, 0, 1) ** .8 * np.clip((d - t) / r, 0, 1) ** 1.4
def wob(t, n, hz): x = R.standard_normal(int(t[-1] * hz) + 4); return np.interp(t * hz, np.arange(len(x)), x) * n
def voice(t, f, rough, forms, breath):
    """A flapping membrane (pulses that vary one from the next) through a long throat."""
    ph = np.cumsum(f * (1 + wob(t, .03, 40))) / SR; c = np.floor(ph).astype(int); amp = 1 + rough * R.standard_normal(c.max() + 2)[c]; p = ph - np.floor(ph); src = np.exp(-p * 9) * amp + .35 * np.exp(-((p * 2) % 1) * 12) * amp; src = src - src.mean() + breath * R.standard_normal(len(t)) * (.4 + .6 * np.exp(-p * 5)); out = 0
    for lo, hi, g in forms: out = out + g * bp(src, lo, hi, 5)
    return np.tanh(out / np.abs(out).max() * 2.6)
def tail(x, d=.9, a=.35):
    n = int(d * SR); ir = R.standard_normal(n) * np.exp(-np.arange(n) / SR * 5.5); ir = bp(ir, 120, 2600); m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); x = np.concatenate([x, np.zeros(n)]); return x + y / np.abs(y).max() * a * np.abs(x).max()
def put(name, x, k='72k'):
    x = bp(x, 28, 9000); x = x / np.abs(x).max() * .92; f = int(.02 * SR); x[-f:] *= np.linspace(1, 0, f); p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', k, '-f', 'mp3', '-'], input=(x * 32767).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True); pack[name] = base64.b64encode(p.stdout).decode(); print(name, round(len(x) / SR, 2), 's', len(pack[name]))
t = T(2.7); f = 46 + 34 * np.exp(-((t - .55) / .5) ** 2) - 9 * t; x = voice(t, np.maximum(f, 24), .34, [(45, 160, 1.), (260, 620, .8), (900, 1700, .34)], .22) * env(t, 2.7, .10, 1.2) + .5 * np.sin(TAU * np.cumsum(np.maximum(f, 24) * .5) / SR) * env(t, 2.7, .2, 1.0); put('d_rex', tail(x, 1.3, .5))
t = T(1.5); f = np.maximum(150 - 50 * t + 26 * np.sin(TAU * 2.1 * t), 60); x = voice(t, f, .22, [(120, 420, 1.), (600, 1200, .7)], .16) * env(t, 1.5, .05, .7); put('d_horn', tail(x, .8, .35))
t = T(.62); f = 620 + 900 * np.exp(-((t - .16) / .12) ** 2) - 260 * t + 60 * np.sign(np.sin(TAU * 34 * t)); x = voice(t, f, .30, [(500, 1700, 1.), (2300, 4200, .8)], .5) * env(t, .62, .02, .3); put('d_rap', tail(x, .4, .25))
t = T(.55); x = np.zeros_like(t); k = 0.
while k < .45: i = int(k * SR); n = int(.03 * SR); m = np.arange(min(n, len(t) - i)) / SR; x[i:i + n] += np.sin(TAU * (330 + 90 * k) * m) * np.exp(-m * 150) + .4 * R.standard_normal(len(m)) * np.exp(-m * 260); k += .042 + .02 * k
put('d_click', tail(bp(x, 220, 3600), .3, .2))
t = T(2.2); f = 78 + 26 * np.sin(TAU * .42 * t); x = voice(t, f, .10, [(70, 260, 1.), (330, 560, .5)], .06) * env(t, 2.2, .3, 1.1); put('d_long', tail(x, 1.6, .7))
t = T(2.1); f = np.maximum(66 + 30 * np.exp(-((t - .35) / .3) ** 2) - 8 * t, 34) ; x = voice(t, f, .45, [(60, 210, .9), (420, 900, 1.), (1500, 2600, .35)], .5) * env(t, 2.1, .06, 1.0) * (1 + .4 * np.sin(TAU * 19 * t)); put('d_spin', tail(x, 1.1, .45))
t = T(.8); f = 900 - 420 * t + 220 * np.sin(TAU * 6 * t); x = voice(t, f, .2, [(700, 2300, 1.), (2800, 4800, .5)], .35) * env(t, .8, .04, .5); put('d_pter', tail(x, 1.1, .5))
t = T(.7); x = np.sin(TAU * np.cumsum(30 + 58 * np.exp(-t * 16)) / SR) * np.exp(-t * 6.5) + .5 * bp(R.standard_normal(len(t)), 60, 420) * np.exp(-t * 11); put('d_step', x, '64k')
json.dump(pack, open(J, 'w'), separators=(',', ':'))
