"""The Sea King's sounds: the launch, the blow, and water going past your ears. All synthesised here. usage: gen_snd6.py <sounds.json>"""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_snd5.py')).read(); exec(_s[_s.index('import os'):_s.index('# the kraken')])
# most of these are heard through the under-water filter, so the weight sits below 400 Hz
t = T(1.5); x = 1.2 * np.sin(cum(34 + 95 * np.exp(-t * 7))) * np.exp(-t * 3.4) + bp(N(len(t)), 60, 420) * np.exp(-((t - .16) / .20) ** 2) * 1.5 + .7 * bp(N(len(t)), 300, 2600) * np.exp(-((t - .22) / .16) ** 2) + .35 * bp(N(len(t)), 90, 700) * np.exp(-t * 2.2); put('sk_go', tail(np.tanh(x * 1.2), .8, .35))
t = T(1.1); x = 1.5 * np.sin(cum(30 + 120 * np.exp(-t * 22))) * np.exp(-t * 5) + 1.1 * bp(N(len(t)), 80, 520) * np.exp(-t * 11) + .6 * bp(N(len(t)), 700, 4200) * np.exp(-t * 34); put('sk_hit', tail(np.tanh(x * 1.5), .9, .4))
L_ = 6.; t = T(L_); n = N(len(t)); F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR); w = np.fft.irfft(F * (np.exp(-((fr - 170) / 130) ** 2) + .35 * np.exp(-((fr - 620) / 420) ** 2)), len(n)); x = w / w.std() * (1 + .28 * np.sin(TAU * 4 / L_ * t) + .18 * np.sin(TAU * 11 / L_ * t + 1)); x = x / np.abs(x).max() * .8
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '64k', '-f', 'mp3', '-'], input=(x * 28000).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True); pack['sk_rush'] = base64.b64encode(p.stdout).decode()
json.dump(pack, open(J, 'w'), separators=(',', ':'))
