"""What the open sea says: hull knocks, a scraping keel, a cello made of dread, a lullaby hummed slightly wrong, breath behind your ear. All synthesised here. usage: gen_snd5.py <sounds.json>"""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_snd4.py')).read(); exec(_s[:_s.index("t = T(2.7)")])
N = lambda n: R.standard_normal(n); cum = lambda f: TAU * np.cumsum(f) / SR
def at(buf, x, s): i = int(s * SR); buf[i:i + len(x)] += x[:len(buf) - i]; return buf
# the kraken: two throats a quarter tone apart, falling, with something wet in them
t = T(4.6); f = 38 + 30 * np.exp(-((t - 1.1) / .9) ** 2) - 3 * t; x = voice(t, np.maximum(f, 20), .22, [(38, 130, 1.), (210, 480, .55), (700, 1200, .16)], .14) + .8 * voice(t, np.maximum(f * 1.47, 24), .3, [(60, 190, 1.), (300, 700, .5)], .2); x = x * env(t, 4.6, .5, 2.2) + .7 * np.sin(cum(np.maximum(f * .5, 16))) * env(t, 4.6, .8, 2); put('k_call', tail(x, 2.2, .8))
t = T(.75); x = bp(N(len(t)), 90, 900) * np.exp(-t * 13) + .8 * bp(N(len(t)), 900, 5200) * np.exp(-t * 26) + np.sin(cum(38 + 70 * np.exp(-t * 20))) * np.exp(-t * 8); x += .35 * bp(N(len(t)), 300, 2400) * np.exp(-((t - .28) / .09) ** 2) * (.5 + .5 * np.sin(TAU * 31 * t)); put('k_slap', tail(x, .5, .25))
def knock(g, k=1.):
    t = T(.9); return g * (np.sin(cum(62 * k + 26 * np.exp(-t * 30))) * np.exp(-t * 9) + .5 * np.sin(TAU * 147 * k * t) * np.exp(-t * 15) + .28 * np.sin(TAU * 311 * k * t) * np.exp(-t * 26) + .5 * bp(N(len(t)), 200, 1800) * np.exp(-t * 60))
b = np.zeros(int(3.7 * SR)); at(b, knock(.8), .05); at(b, knock(.9, .99), .95); at(b, knock(1.1, .96), 1.85); put('m_knock', tail(b, 1.8, .7))
t = T(4.2); f = 210 + 90 * np.sin(TAU * .23 * t) + 40 * wob(t, 1, 5); ph = cum(np.maximum(f, 60)); gr = np.abs(wob(t, 1, 28)) ** 1.6; x = bp(np.sign(np.sin(ph)) * gr + .8 * N(len(t)) * gr, 110, 900) + .7 * bp(N(len(t)) * (gr > .8), 700, 2600) + .9 * bp(N(len(t)), 30, 95); put('m_scrape', tail(x * env(t, 4.2, .9, 1.6), 1.4, .5))
t = T(3.4); x = np.zeros(len(t)); q = .15
while q < 2.7:
    n = T(.10 + .12 * R.random()); g = .35 + .65 * R.random(); at(x, g * (bp(N(len(n)), 240, 2300) * np.exp(-n * 55) + .6 * np.sin(cum(160 + 260 * R.random() + 0 * n)) * np.exp(-n * 34)), q); q += .035 + .16 * R.random() ** 2
f = 74 + 34 * t + 14 * np.sin(TAU * 1.7 * t); x = x * 1.3 + .55 * voice(t, f, .5, [(120, 420, 1.), (700, 1500, .5)], .1) * env(t, 3.4, .8, 1.0); put('m_squeeze', tail(x, .8, .35))
t = T(8.); x = sum(g * np.sin(cum(fr * (1 + .004 * np.sin(TAU * r * t + p)))) for fr, g, r, p in ((36.7, 1, .11, 0), (38.9, .9, .07, 1), (55, .5, .13, 2), (58.3, .45, .09, 3), (110.6, .10, .2, 1), (116.5, .10, .17, 0))); x += .35 * bp(N(len(t)), 40, 160); put('m_drone', tail(x * env(t, 8, 2.2, 3.5), 1.6, .4))
t = T(1.15); th = lambda s, g: g * np.sin(cum(34 + 30 * np.exp(-np.clip(t - s, 0, 9) * 22))) * np.where(t >= s, np.exp(-(t - s) * 11), 0); x = th(.03, 1.) + th(.33, .75); x += .10 * bp(N(len(t)), 60, 220) * np.abs(x); put('m_heart', x, '64k')
t = T(.5); x = bp(N(len(t)), 900, 5000) * np.exp(-t * 90) + .5 * np.sin(TAU * 1900 * t) * np.exp(-t * 60); put('m_click', tail(x, 1.2, .5))
# the hum: an old cradle tune shape, minor, each note leaning a little flat, from across water
notes = [(0, 1.), (3, .5), (5, 1.1), (3, .5), (0, .9), (-2, .6), (0, 1.6)]; b = np.zeros(int(8.2 * SR)); q = .1
for k, (n, L) in enumerate(notes):
    t = T(L * 1.02 + .25); f = 293.7 * 2 ** ((n - .22 * (k % 3 == 2) - .12) / 12) * (1 + .012 * np.sin(TAU * 4.7 * t) * np.clip(t * 2, 0, 1)) * (1 - .035 * np.exp(-t * 9)); ph = cum(f); src = np.sin(ph) + .34 * np.sin(2 * ph) + .13 * np.sin(3 * ph) + .05 * np.sin(5 * ph) + .06 * bp(N(len(t)), 300, 2400); at(b, src * env(t, t[-1], .12, .35), q); q += L * .98
put('l_hum', tail(bp(b, 180, 1500), 2.4, 1.1))
t = T(3.); f = 58 + 60 * np.exp(-((t - .5) / .4) ** 2) - 8 * t; x = voice(t, np.maximum(f, 26), .55, [(50, 190, 1.), (420, 980, 1.), (1500, 3000, .45)], .7) * env(t, 3., .05, 1.6); x += .5 * voice(t, np.maximum(f * 3.3, 90), .3, [(700, 2100, 1.)], .3) * env(t, 3., .3, 1.4) * (1 + .6 * np.sin(TAU * 23 * t)); put('l_roar', tail(x, 1.8, .6))
t = T(2.6); inn = np.exp(-((t - .75) / .42) ** 2); out = np.exp(-((t - 1.85) / .38) ** 2); x = bp(N(len(t)), 700, 3600, 6) * inn + .9 * bp(N(len(t)), 250, 1500, 6) * out; x *= 1 + .55 * np.clip(wob(t, 1, 30), -1, 2) * out; x += .12 * voice(t, 70 + 8 * np.sin(TAU * 3 * t), .8, [(200, 700, 1.)], .3) * out; put('p_breath', x)
t = T(2.4); x = sum(np.sin(cum(fr * (1 + .02 * np.exp(-t * 4) + .006 * np.sin(TAU * r * t)))) for fr, r in ((587, 6.1), (622, 5.3), (659, 7.2), (880, 6.6), (932, 5.8))); x = np.tanh(x * .8) * (np.exp(-t * 1.6) * np.clip(t / .012, 0, 1)) + 1.6 * np.sin(cum(33 + 40 * np.exp(-t * 9))) * np.exp(-t * 2.4); put('p_sting', tail(x, 1.4, .5))
t = T(3.1); f = 420 + 560 * np.exp(-((t - .7) / .55) ** 2) + 60 * wob(t, 1, 11) - 50 * t; x = voice(t, np.maximum(f, 120), .3, [(760, 1500, 1.), (2300, 3300, .8), (3400, 4600, .3)], .6) + .7 * voice(t, np.maximum(f * .497, 60), .5, [(500, 1200, 1.), (1800, 2600, .4)], .4); put('p_scream', tail(x * env(t, 3.1, .07, 1.8) * (1 + .35 * np.sin(TAU * 27 * t)), 2., .7))
# a bed that loops: whole numbers of turns in twelve seconds
t = T(12.); L_ = 12.; q = lambda f: round(f * L_) / L_; x = sum(g * np.sin(TAU * q(f) * t + p) * (1 + .5 * np.sin(TAU * k / L_ * t + p)) for f, g, k, p in ((41.2, 1, 1, 0), (43.7, .8, 2, 1), (61.7, .4, 3, 2), (65.4, .4, 1, 4), (123.5, .07, 2, 1), (131, .07, 3, 3), (185, .03, 5, 2))); n = N(len(t)); F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR); w = np.fft.irfft(F * np.exp(-((fr - 230) / 70) ** 2), len(n)); x = x + .22 * w / w.std() * (1 + .7 * np.sin(TAU * 2 / L_ * t)); x = x / np.abs(x).max(); fd = int(.03 * SR); x = np.concatenate([x[-fd:], x, x[:fd]])
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '64k', '-f', 'mp3', '-'], input=(x * 28000).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True); pack['dread'] = base64.b64encode(p.stdout).decode()
json.dump(pack, open(J, 'w'), separators=(',', ':'))
