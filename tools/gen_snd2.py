"""Fighting and underwater sounds, added to the sound pack. usage: gen_snd2.py <sounds.json>"""
import sys, json, base64, subprocess, numpy as np; from scipy.signal import butter, sosfilt
SR = 44100; R = np.random.default_rng(3); J = sys.argv[1]; pack = json.load(open(J)); T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def save(n, x, pk=.8):
    x = x / np.abs(x).max() * pk; x[-400:] *= np.linspace(1, 0, 400); p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '80k', '-f', 'mp3', '-'], input=(x * 32767).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True); pack[n] = base64.b64encode(p.stdout).decode(); print(n, len(p.stdout))
def sweep(d, f0, f1, q=.35):   # noise through a moving band
    n = R.standard_normal(int(d * SR)); o = np.zeros_like(n); a = b = 0.; f = np.geomspace(f0, f1, len(n)); g = 2 * np.sin(np.pi * np.minimum(f, 9000) / SR)
    for i in range(len(n)): a += g[i] * b; h = n[i] - a - q * b; b += g[i] * h; o[i] = b
    return o
t = T(.30); save('swing', sweep(.30, 500, 2600) * np.sin(np.pi * np.clip(t / .30, 0, 1)) ** 1.6, .5)
t = T(.42); save('hit', bp(R.standard_normal(len(t)), 900, 5200) * np.exp(-t * 42) + .8 * np.sin(2 * np.pi * 145 * t * (1 - .5 * t)) * np.exp(-t * 26) + sum(.35 * np.sin(2 * np.pi * f * t) * np.exp(-t * k) * (t > s) for f, k, s in ((1230, 30, .0), (1810, 38, .02), (890, 24, .045))), .85)
t = T(.9); save('clang', sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1480, 1, 7), (2310, .7, 9), (3370, .5, 12), (4720, .35, 16), (6100, .2, 20))) + bp(R.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 60), .5)
t = T(1.5); f = 62 + 16 * np.sin(2 * np.pi * .8 * t + 1) + 5 * bp(R.standard_normal(len(t)), 2, 14) * 40; ph = np.cumsum(f) / SR; g = np.sign(np.sin(2 * np.pi * ph)) * .5 + (ph % 1 - .5) + .5 * R.standard_normal(len(t)); save('groan', (bp(g, 260, 620) + .6 * bp(g, 950, 1500) + .25 * bp(g, 2200, 3000)) * np.sin(np.pi * t / 1.5) ** 1.3, .7)
t = T(.35); save('hurt', np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 6) + 40) / SR) * np.exp(-t * 11) + bp(R.standard_normal(len(t)), 150, 900) * np.exp(-t * 30), .9)
t = T(.7); save('bubble', sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * np.clip(t - s, 0, 1))) / SR) * np.exp(-np.clip(t - s, 0, 9) * 26) * (t > s) * a for s, f, a in ((.0, 420, .8), (.07, 610, .6), (.15, 380, .9), (.24, 720, .5), (.33, 500, .7), (.42, 830, .4), (.5, 560, .5))), .5)
json.dump(pack, open(J, 'w'), separators=(',', ':'))
