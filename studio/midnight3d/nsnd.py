import numpy as np, math
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import ncomp as C
SR = 48000; NF = C.N; L = int(NF / 30 * SR); rng = np.random.default_rng(4); bus = {k: np.zeros((L + SR * 3, 2)) for k in ('fx', 'mus', 'rev')}
F = lambda T: next(f for f in np.arange(60, 151, .1) if C.T_(f) >= T) if T > 0 else 60
tt = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
def add(x, f, g=1., pan=0., b='fx', rv=.18):
    i = int(max(0, f / 30) * SR); s = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * g * 1.3; n = min(len(s), len(bus[b]) - i); bus[b][i:i + n] += s[:n]; bus['rev'][i:i + n] += s[:n] * rv
ns = lambda d: rng.normal(size=int(d * SR))
def boom(f0, d, k=6): t = tt(d); return np.sin(2 * np.pi * (f0 * t + f0 * 1.6 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * k)
def tick(f): t = tt(.07); return filt(ns(.07), 1800, 9000) * np.exp(-t * 130) * .5 + np.sin(2 * np.pi * f * t) * np.exp(-t * 95)
def bell(f, d=2.2):
    t = tt(d); return sum(a * np.sin(2 * np.pi * f * m * t + p) * np.exp(-t * k) for m, a, k, p in ((1, 1, 1.6, 0), (2.0, .55, 2.6, 1), (2.76, .35, 4, 2), (5.4, .18, 7, 0), (.5, .4, 1.2, 0)))
def ding(f, d=.5): t = tt(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.41 * t) * np.exp(-t * 14)) * np.exp(-t * 11)
def sweep(a, b, d, w=.5): t = tt(d); fr = a * (b / a) ** (t / d); x = np.sin(2 * np.pi * np.cumsum(fr) / SR); return x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** w
def whoosh(d, lo, hi, rise=True): t = tt(d); x = filt(ns(d), lo, hi); e = (t / d) ** 2 if rise else np.exp(-t * 5 / d); return x * e
# countdown: heavy clock, a tick every 10 frames (3 per second), then every 5 for the last half second; bell exactly at midnight
for k, f in enumerate([0, 10, 20, 30, 40, 45, 50, 55]):
    q = f / 60; add(tick(1500 if k % 2 else 2100), f, .30 + .35 * q, .15 * (-1) ** k); add(boom(62 + 10 * q, .28, 14), f, .26 + .40 * q, rv=.05)
for f in range(9, 58, 7): t = tt(.16); add(filt(np.sign(np.sin(2 * np.pi * (70 + f * 1.1) * t + 3 * np.sin(2 * np.pi * 11 * t))), 300, 1700) * np.exp(-t * 16), f + rng.uniform(-1, 1), .045 + .035 * f / 60, -.5)      # rope creak
t = tt(2.0); e = (t / 2) ** 2.4; add(sum(np.sin(2 * np.pi * fr * (1 + .5 * (t / 2) ** 2 * .12) * t) for fr in (110, 164.8, 220, 329.6)) * e, 0, .085, b='mus'); add(whoosh(2.0, 400, 7000), 0, .16, b='mus')
for fr, g in ((523.25, .34), (659.25, .26), (783.99, .24), (1046.5, .20)): add(bell(fr, 1.0) * np.clip(1 - tt(1.0) / .55, 0, 1), 60, g * .75, rv=.4)
# impact in slow motion
add(boom(38, 1.9, 2.6), 60.6, 1.05, rv=.1); add(boom(78, .5, 9), 60.6, .75); t = tt(1.3); add(filt(ns(1.3), 40, 1400) * np.exp(-t * 4.2), 60.6, .75, rv=.35)
t = tt(1.1); add(filt(ns(1.1), 90, 520, 3) * (np.exp(-((t - .35) / .30) ** 2)), 62, .9, rv=.2)                                       # wood / metal groan
t = tt(1.0); add(filt(np.sin(2 * np.pi * np.cumsum(190 - 70 * t + 12 * np.sin(2 * np.pi * 23 * t)) / SR) ** 3, 120, 2400) * np.exp(-t * 2.6), 61, .30, .3)
for k in range(95): u = rng.beta(1.25, 2.6); add(ding(rng.uniform(1900, 8200), rng.uniform(.10, .42)), 61 + u * 40, rng.uniform(.02, .10) * (1.2 - u), rng.uniform(-.9, .9), rv=.35)   # bulbs bursting
for k in range(16): add(filt(ns(.05), 1500) * np.exp(-tt(.05) * 90), 61 + rng.uniform(0, 28), rng.uniform(.12, .32), rng.uniform(-.8, .8))
a, b = F(.10), F(.46); add(sweep(320, 1500, (b - a) / 30 * .9, .4), a, .16, -.6); add(whoosh((b - a) / 30, 500, 6000), a, .28, -.6)      # Cosmo shoots up
a = F(.30); add(whoosh(.55, 200, 4000, False), a, .35, .1)
f1, f2 = F(.62), F(1.14); add(sweep(1900, 420, (f2 - f1) / 30, .35), f1, .15, -.5)                                                      # he falls back
add(boom(46, .9, 5), F(1.08), .85); add(filt(ns(.5), 60, 900) * np.exp(-tt(.5) * 9), F(1.08), .45, .2)                                    # Moon hits the roof
add(boom(120, .22, 18), F(1.14), .55, -.5); t = tt(.35); add(np.sin(2 * np.pi * np.cumsum(230 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 7)) / SR) * np.exp(-t * 8), F(1.14), .22, -.5)
f3 = F(1.66); add(sweep(1300, 260, .34, .3), F(1.30), .10, .5)
for fr, g, k in ((212, .5, 7), (547, .34, 9), (893, .24, 12), (1510, .15, 15), (2380, .08, 20)): add(np.sin(2 * np.pi * fr * tt(.9)) * np.exp(-tt(.9) * k), f3, g, .5, rv=.4)                      # the old 6 clanks down
add(boom(70, .4, 11), f3, .6, .4); add(tick(900), F(1.92), .3, .5)
f4 = F(1.86); d = (C.ENDF - f4) / 30; t = tt(d); fl = np.where(t < .42, (np.floor(t * 24) % 3 != 1), 1.); hum = filt(np.sign(np.sin(2 * np.pi * 120 * t)) + .4 * np.sign(np.sin(2 * np.pi * 60 * t)), 90, 2600) * fl; add(hum, f4, .070, rv=.05)
for fr, o in ((233.1, 0), (174.6, 7)): t = tt(.42 if o else .22); add(filt(np.sign(np.sin(2 * np.pi * fr * t)) + np.sign(np.sin(2 * np.pi * fr * 1.007 * t)), 100, 1900) * np.clip(t / .008, 0, 1) * np.exp(-t * (3 if o else 2)), f4 + 1 + o, .125, rv=.2)                # "wrong year"
d = C.RW / 30; t = tt(d); x = np.sin(2 * np.pi * np.cumsum(260 * 8 ** (t / d) * (1 + .15 * np.sin(2 * np.pi * 19 * t))) / SR) * (t / d) ** .7; add(filt(x + .5 * ns(d) * (t / d), 200, 7000), C.ENDF + 1, .17, rv=.1)
n = int(1.6 * SR); ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 4.2)[:, None]; ir = np.stack([filt(ir[:, k], 180, 6500) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); W = np.stack([fftconvolve(bus['rev'][:, k], ir[:, k])[:L] for k in (0, 1)], 1)
m = bus['fx'][:L] + bus['mus'][:L] + W * .9; m = np.tanh(m * 1.15); n = int(.012 * SR); m[-n:] *= np.linspace(1, 0, n)[:, None]; m[:60] *= np.linspace(0, 1, 60)[:, None]
wavfile.write('raw.wav', SR, (m / np.abs(m).max() * .9 * 32767).astype(np.int16)); print(L / SR)
