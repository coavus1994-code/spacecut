import numpy as np, math
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import path as P, jvo
SR = 48000; D = P.NF / P.FPS; N = int(SR * D); r = np.random.default_rng(3); t = np.arange(N) / SR; I = lambda K, q=None: np.interp(t if q is None else q, *zip(*K)); f_ = lambda x, k, c, o=2: sosfilt(butter(o, c, k, fs=SR, output='sos'), x)
def swept(x, K):
    C = np.geomspace(70, 9000, 15); g = np.log(I(K)); o = np.zeros(N)
    for c in C: o += f_(x, 'bp', [c * .72, c * 1.38]) * np.exp(-((np.log(c) - g) / .55) ** 2)
    return o / o.std()
M = np.zeros((N, 2)); R = np.zeros((N, 2))
def add(x, t0, g=1., p=0., rv=0.):
    i = int(t0 * SR); 
    if i < 0 or i >= N: return
    k = min(len(x), N - i); y = x[:k, None] * np.array([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)]) * 1.4 * g; M[i:i + k] += y; R[i:i + k] += y * rv
tt = lambda d: np.arange(int(d * SR)) / SR
# air: thin at first, howling through the clouds, muffled and heavy below
K = [(0, 110), (4.5, 180), (7.5, 700), (12, 1100), (14.4, 1700), (15.1, 3300), (15.7, 800), (20.5, 520), (22, 230), (27.3, 170), (28.6, 260), (33.5, 200), (35, 420), (41, 600), (42.2, 200), (46, 700), (47.6, 4200), (48, 120), (50, 110)]; G = [(0, .008), (4, .022), (7.2, .09), (9.5, .12), (13.5, .17), (15.05, .34), (15.7, .13), (20.5, .13), (22, .11), (27, .15), (28.5, .19), (33.5, .15), (36, .09), (41, .11), (42.3, .10), (45.5, .17), (47.5, .42), (47.78, .02), (50, .008)]
for ch in (0, 1): M[:, ch] += swept(r.normal(size=N), K) * I(G) * (1 + .25 * np.sin(2 * np.pi * (.31 + .05 * ch) * t) * np.sin(2 * np.pi * .83 * t + ch))
# ground tone that sinks as we do
sub = np.sin(2 * np.pi * np.cumsum(I([(0, 41), (7.5, 46), (15, 55), (15.6, 36), (27.3, 32), (28, 40), (41, 36), (42.5, 30), (47.6, 48), (48, 41)])) / SR) * I([(0, .08), (6, .16), (14.8, .26), (15.4, .30), (21, .22), (27, .28), (34, .24), (41, .28), (46, .34), (47.6, .40), (47.9, .06)]); M += sub[:, None]
# harmony: open fifths -> minor -> glassy metal -> one long rising chord into the burn-out
def pad(F, a, b, g, fi=.9, fo=.9, br=1.):
    q = tt(b - a); e = np.clip(q / fi, 0, 1) * np.clip((b - a - q) / fo, 0, 1); L_, R_ = 0, 0
    for f, w in F:
        for d in (-.45, .15, .5): L_ = L_ + np.sin(2 * np.pi * (f + d) * q + f) * w; R_ = R_ + np.sin(2 * np.pi * (f - d * 1.1) * q + f * 2) * w
        L_ = L_ + br * .22 * w * np.sin(2 * np.pi * 2 * f * q); R_ = R_ + br * .22 * w * np.sin(2 * np.pi * 2.003 * f * q)
    i = int(a * SR); k = min(len(q), N - i); X = np.stack([L_ * e, R_ * e], 1)[:k] * g; M[i:i + k] += X; R[i:i + k] += X * .5
pad([(55, 1), (82.4, .8), (110, .6), (164.8, .5), (246.9, .3)], 0, 8.6, .030); pad([(65.4, .9), (98, .8), (130.8, .7), (196, .5), (246.9, .35), (293.7, .28)], 7.8, 15.4, .032, 1.2, .5); pad([(49, 1), (73.4, .8), (116.5, .55), (146.8, .4)], 15.3, 22.2, .030); pad([(46.2, 1), (69.3, .8), (92.5, .5), (138.6, .35), (146.8, .16)], 21.4, 28.2, .034, 1.2, .3); pad([(43.7, 1), (65.4, .8), (87.3, .6), (130.8, .4), (155.6, .3)], 28., 35.2, .032); pad([(55, .8), (110, .6), (164.8, .5), (220, .4), (329.6, .3), (415.3, .22), (493.9, .16)], 34.4, 42.4, .028, 1., .8, 2.4); pad([(41.2, 1), (61.7, .8), (82.4, .7), (123.5, .5), (164.8, .4), (185, .22), (246.9, .2)], 41.6, 47.75, .040, 1.2, .05, 1.6)
# riser to white, then nothing
q = tt(3.); ri = sum(np.sin(2 * np.pi * np.cumsum(f * 2 ** ((q / 3) ** 2 * 1.5)) / SR) for f in (110, 165, 220, 331)) * (q / 3) ** 2.5 * .06; add(ri, 44.72, 1., 0, .4)
def boom(d, k, f=34): q = tt(d); return np.sin(2 * np.pi * (f * q + 40 * (1 - np.exp(-q * 14)) / 14)) * np.exp(-q * k)
for a, g in ((0, .6), (3.0, .35), (7.6, .5), (15.05, .85), (27.36, 1.2), (34.5, .6), (41.7, .7), (47.72, .45)): add(boom(1.8, 2.4), a, g)
for t0, _, ah, _, a, _ in P.ST:                       # thunder follows each strike
    q = tt(1.9); x = r.normal(size=len(q)); p = r.uniform(-.5, .5); add(f_(x, 'hp', 1600) * np.exp(-q * 30) * .22, t0 + .03, a, p, .3); add(f_(x, 'lp', 230) * np.exp(-q * 2.1) * (1 + .8 * np.sin(2 * np.pi * 4.7 * q + r.random() * 6) * np.sin(2 * np.pi * 1.9 * q)) * 1.5, t0 + .08, a, p, .15)
# the probe: hull groans, faster and closer together, then it goes
for a in list(np.cumsum(np.linspace(.75, .16, 11)) + 22.4):
    d = r.uniform(.35, .8); q = tt(d); f0 = r.uniform(90, 260); y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.sin(2 * np.pi * r.uniform(2, 5) * q)) * np.exp(-q * .5)) / SR); y = np.sign(y) * np.abs(y) ** .4 * np.sin(np.pi * q / d) ** 1.5; k = (a - 22.4) / 5; add(f_(y, 'bp', [140, 1900]), a, .05 + .12 * k, r.uniform(-.4, .4), .5); q = tt(.25); add(sum(np.sin(2 * np.pi * f * q) for f in r.uniform(700, 3600, 4)) * np.exp(-q * 26) * .10 * (.4 + k), a + .1, 1, r.uniform(-.5, .5), .5)
for k in range(9): q = tt(.09); add(np.sin(2 * np.pi * 1180 * q) * np.clip(q / .004, 0, 1) * np.exp(-q * 30) * .10, 22.3 + k * .55, 1., .35, .25)       # its radio beep, cut off
q = tt(1.4); x = r.normal(size=len(q)); add(f_(x, 'lp', 3500) * np.exp(-q * 9) * .55, 27.35, 1., 0, .6); add(np.clip(q / .001, 0, 1) * f_(x, 'hp', 2500) * np.exp(-q * 40) * .4, 27.35, 1., 0, .6)
for _ in range(26): f = r.uniform(900, 5200); d = r.uniform(.12, .5); q = tt(d); add((np.sin(2 * np.pi * f * q) + .5 * np.sin(2 * np.pi * f * 1.51 * q)) * np.exp(-q * 16), 27.4 + r.gamma(1.4, .22), r.uniform(.012, .04), r.uniform(-.9, .9), .6)
# helium drops
for _ in range(150):
    a = 31.0 + 4.6 * r.beta(2.6, 1.6); f = r.uniform(380, 1500); d = r.uniform(.06, .16); q = tt(d); add(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * q / d)) / SR) * np.sin(np.pi * q / d) ** 1.3, a, r.uniform(.008, .032), r.uniform(-.95, .95), .7)
# metal: singing bowls and arcs
for _ in range(34): f = r.choice([220, 329.6, 440, 493.9, 659.3, 830.6]) * r.choice([1, 2]); d = r.uniform(1.2, 2.6); q = tt(d); add(sum(w * np.sin(2 * np.pi * f * m * q) * np.exp(-q * k) for m, w, k in ((1, 1, 1.8), (2.76, .5, 3.4), (5.4, .25, 6))) * np.clip(q / .02, 0, 1), 34.6 + 6.6 * r.random(), r.uniform(.008, .022), r.uniform(-.9, .9), .8)
for _ in range(30): a = 35 + 6.3 * r.random(); d = r.uniform(.05, .22); q = tt(d); add(f_(r.normal(size=len(q)) * (r.random(len(q)) > .72), 'bp', [1500, 8000]) * np.exp(-q * 9) * .5, a, r.uniform(.05, .16), r.uniform(-.9, .9), .4)
ir = r.normal(size=(int(2.6 * SR), 2)) * np.exp(-np.arange(int(2.6 * SR)) / SR * 2.4)[:, None]; ir = np.stack([f_(ir[:, k], 'bp', [180, 5200]) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); W = np.stack([fftconvolve(R[:, k], ir[:, k])[:N] for k in (0, 1)], 1); g = I([(0, 1), (47.72, 1), (47.8, .15), (50, .15)]); M = (M + W * .55) * g[:, None]
V = np.zeros(N)
for t0, i in jvo.L:
    sr, x = wavfile.read(f'v{i}.wav'); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x / 32768.); k = min(len(x), N - int(t0 * SR)); V[int(t0 * SR):int(t0 * SR) + k] += x[:k]
V = f_(V, 'hp', 80); V = V + .35 * f_(V, 'lp', 210) + .22 * f_(V, 'hp', 4200); V = np.tanh(V * 2.1) * .74; e = np.convolve(np.abs(V), np.ones(7200) / 7200, 'same'); duck = 1 - .62 * np.clip(e / .085, 0, 1); iv = r.normal(size=int(1.1 * SR)) * np.exp(-np.arange(int(1.1 * SR)) / SR * 5); iv /= np.sqrt((iv ** 2).sum()); rv = fftconvolve(f_(V, 'hp', 350), iv)[:N] * I([(0, .05), (21, .07), (23, .16), (34, .20), (42, .24), (48, .08)])
B = M * duck[:, None] * .45; rm = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for a, b in ((0, 3), (3, 7), (8, 13), (13, 15), (15, 21), (22, 27), (27, 28), (29, 34), (35, 41), (42, 47), (47.8, 48.5)): s = slice(int(a * SR), int(b * SR)); print(a, b, 'bed', round(rm(B[s]), 1), 'voice', round(rm(V[s]), 1))
o = B + (V + rv)[:, None]; w = int(.03 * SR); o[-w:] *= np.linspace(1, 0, w)[:, None]; o[:300] *= np.linspace(0, 1, 300)[:, None]; wavfile.write('raw.wav', SR, (np.tanh(o * .8) * 32767).astype(np.int16))
