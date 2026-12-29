import numpy as np, math
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import path as P
SR = 48000; D = 8.; N = int(SR * D); r = np.random.default_rng(3); t = np.arange(N) / SR; I = lambda K: np.interp(t, *zip(*K)); f_ = lambda x, k, c: sosfilt(butter(2, c, k, fs=SR, output='sos'), x)
def swept(x, K):          # noise with a moving cutoff: blend of fixed bands
    C = np.geomspace(90, 9000, 14); g = np.log(I(K)); o = 0
    for i, c in enumerate(C): o = o + f_(x, 'bp', [c * .72, c * 1.38]) * np.exp(-((np.log(c) - g) / .55) ** 2)
    return o
st = lambda a, b: np.stack([a, b], 1); n1, n2 = r.normal(size=N), r.normal(size=N)
wind = st(swept(n1, [(0, 120), (2.4, 260), (3.6, 900), (5.3, 1500), (5.85, 3200), (6.2, 900), (8, 600)]), swept(n2, [(0, 120), (2.4, 270), (3.6, 950), (5.3, 1600), (5.85, 3000), (6.2, 850), (8, 640)])); wind /= wind.std(); wind *= (I([(0, .010), (1.8, .03), (3.2, .10), (5.2, .20), (5.85, .34), (6.25, .13), (8, .15)]) * (1 + .25 * np.sin(2 * np.pi * .9 * t) * np.sin(2 * np.pi * .37 * t + 1)))[:, None]
sub = np.sin(2 * np.pi * np.cumsum(I([(0, 38), (3.2, 46), (5.8, 58), (6.2, 34), (8, 31)])) / SR) * I([(0, .10), (2.8, .20), (5.8, .30), (6.1, .34), (8, .30)]); mus = 0
for f, a in ((55, .10), (82.4, .07), (110, .05), (164.8, .035), (220, .025), (246.9, .016), (329.6, .012)):
    for d in (-.6, .6): mus = mus + np.sin(2 * np.pi * (f + d * .35) * t + f) * a * .5 * (1 + .3 * np.sin(2 * np.pi * .13 * t + f))
mus = mus * I([(0, .5), (1.5, .9), (4.8, 1.25), (5.9, 1.4), (6.2, .55), (8, .75)]); m = wind + (sub + mus)[:, None]
def add(x, t0, g=1., p=0.): i = int(t0 * SR); k = min(len(x), N - i); m[i:i + k] += (x[:k, None] * np.array([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)]) * 1.4 * g)
def boom(d, k): q = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (34 * q + 40 * (1 - np.exp(-q * 14)) / 14)) * np.exp(-q * k)
add(boom(1.6, 2.6), 0., .55); add(boom(1.4, 3), 5.86, .7)
for t0, g, p in ((6.62, .8, -.2), (7.22, 1., -.15), (7.80, .7, 0)):                    # thunder: crack, then rolling
    q = np.arange(int(1.5 * SR)) / SR; x = r.normal(size=len(q)); add(f_(x, 'hp', 1500) * np.exp(-q * 34) * .30, t0 + .02, g, p); add(f_(x, 'lp', 260) * np.exp(-q * 2.6) * (1 + .8 * np.sin(2 * np.pi * 5.3 * q + r.random() * 6) * np.sin(2 * np.pi * 2.1 * q)) * 2.0, t0 + .05, g, p)
import jvo; V = np.zeros(N)
for t0, i in jvo.L:
    sr, x = wavfile.read(f'v{i}.wav'); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x / 32768.); k = min(len(x), N - int(t0 * SR)); V[int(t0 * SR):int(t0 * SR) + k] += x[:k]
V = f_(V, 'hp', 85); V = V + .30 * f_(V, 'lp', 220) + .12 * f_(V, 'hp', 4500); V = np.tanh(V * 1.7) * .62; e = np.convolve(np.abs(V), np.ones(4800) / 4800, 'same'); duck = 1 - .55 * np.clip(e / .09, 0, 1); ir = r.normal(size=int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6); ir /= np.sqrt((ir ** 2).sum()); rv = fftconvolve(f_(V, 'hp', 300), ir)[:N] * .10
o = m * duck[:, None] * .62 + (V + rv)[:, None]; w = int(.05 * SR); o[-w:] *= np.linspace(1, 0, w)[:, None]; o[:200] *= np.linspace(0, 1, 200)[:, None]; wavfile.write('raw.wav', SR, (np.tanh(o * .9) * .95 * 32767).astype(np.int16))
