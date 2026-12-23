"""A reel for the tavern, played on a squeezebox and a frame drum. Our own tune. Loops. usage: gen_snd3.py <sounds.json>"""
import sys, json, base64, subprocess, numpy as np
SR = 44100; R = np.random.default_rng(3); J = sys.argv[1]; pack = json.load(open(J)); T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt(1 + (lo / f) ** 4) / np.sqrt(1 + (f / hi) ** 4), len(x))
Q = 60 / 104 / 2; N = {n: 62 + k for n, k in zip('D E F G A B c d e f g a b'.split(), (0, 2, 4, 5, 7, 9, 10, 12, 14, 16, 17, 19, 21))}   # D mixolydian, eighth notes
A = 'D . F A d A F A|c . A G E . G .|D . F A d A f e|d c A G F D D .'; B = 'f . d f a f d f|e . c e g e c e|f . d f a g f e|d c A G F D D .'
bars = (A + '|' + A + '|' + B + '|' + B).replace('|', ' ').split(); L = int(len(bars) * Q * SR); out = np.zeros(L + SR)
def reed(m, d, a):
    t = T(d + .05); f = 440 * 2 ** ((m - 69) / 12); e = np.minimum(1, t / .022) * np.minimum(1, np.maximum(0, d + .04 - t) / .05) * (1 - .25 * t / d); x = 0
    for det in (.9975, 1.0035):
        ph = 2 * np.pi * f * det * t; x = x + sum(np.sin(ph * k + k) * (1 / k ** 1.15) * (.55 if k % 2 == 0 else 1) for k in range(1, 13) if f * k < 9000)
    return x * e * a
def drum(lo, a): t = T(.22); return (np.sin(2 * np.pi * (lo * t + 9 * (1 - np.exp(-t * 26)) / 6)) * np.exp(-t * 19) + .25 * bp(R.standard_normal(len(t)), 500, 2600) * np.exp(-t * 60)) * a
def put(x, s): i = int(s * SR); out[i:i + len(x)] += x[:len(out) - i]
CH = [(50, 57, 62), (48, 55, 60), (50, 57, 62), (43, 55, 59)] * 2 + [(50, 57, 62), (48, 55, 60), (50, 57, 62), (43, 55, 59)] * 2
for i, n in enumerate(bars):
    s = (i + (.10 if i % 2 else 0)) * Q
    if n != '.': d = Q * (1.9 if i + 1 < len(bars) and bars[i + 1] == '.' else .86); put(reed(N[n], d, .20 * (1.18 if i % 4 == 0 else .9)), s); (i % 16 == 4) and put(reed(N[n] + 2, .05, .12), s - .045)
    c = CH[i // 8]
    if i % 4 == 0: put(reed(c[0], Q * .9, .13), s)
    if i % 4 == 2: [put(reed(m, Q * .55, .055), s) for m in c[1:]]
    put(drum(82 if i % 4 == 0 else 128, .42 if i % 4 == 0 else .17 if i % 2 == 0 else .08), s)
out[:SR] += out[L:]; out = out[:L]; out = bp(out, 70, 6500)
room = np.zeros_like(out)
for d, a in ((.013, .35), (.029, .28), (.047, .22), (.071, .15), (.103, .10)): room += np.roll(out, int(d * SR)) * a
x = out + room; x = x / np.abs(x).max() * .7; p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '80k', '-f', 'mp3', '-'], input=(x * 32767).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True); pack['jig'] = base64.b64encode(p.stdout).decode(); print('jig', round(L / SR, 1), 's', len(pack['jig']))
json.dump(pack, open(J, 'w'), separators=(',', ':'))
