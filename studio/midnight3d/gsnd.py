import numpy as np, math
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import gcomp as C
SR = 48000; NF = C.N; L = int(NF / 30 * SR); rng = np.random.default_rng(4); bus = {k: np.zeros((L + SR * 3, 2)) for k in ('fx', 'mus', 'rev')}
F = lambda T: next(f for f in np.arange(60, C.ENDF + 1, .1) if C.T_(f) >= T) if T > 0 else 60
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
    q = f / 60; add(tick(1500 if k % 2 else 2100), f, .10 + .12 * q, .15 * (-1) ** k); add(boom(62 + 10 * q, .28, 14), f, .26 + .40 * q, rv=.05)
# music box: the opening of "Auld Lang Syne" (public domain), landing on the chord exactly at midnight; sleigh bells on the beat
def box(f, d=1.1): t = tt(d); return (np.sin(2 * np.pi * f * t) + .38 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5) + .22 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 16)) * np.exp(-t * 4.2) * np.clip(t / .003, 0, 1)
def sleigh(d=.22): t = tt(d); return filt(sum(np.sin(2 * np.pi * f * t + p) for f, p in ((4310, 0), (5270, 1), (6120, 2), (7350, 3), (8640, 4))) * .22 + .5 * ns(d), 3500, 12000) * np.exp(-t * 17)
bt_ = 7.5; G4, C5, D5, E5 = 784., 1046.5, 1174.7, 1318.5
for b, f in ((0, G4), (1, C5), (2.5, C5), (3, C5), (4, E5), (5, D5), (6.5, C5), (7, D5)): add(box(f), b * bt_, .30, .12 * (-1) ** int(b), b='mus', rv=.35); add(box(f / 2, 1.3), b * bt_, .11, b='mus', rv=.3)
for b, r3 in ((0, 196.), (1, 130.8), (3, 164.8), (5, 146.8), (7, 196.)): t = tt(.5); add((np.sin(2 * np.pi * r3 * t) + .3 * np.sin(4 * np.pi * r3 * t)) * np.exp(-t * 6), b * bt_, .16, b='mus')
for k in range(16): add(sleigh(), k * bt_ / 2, .17 if k % 2 == 0 else .09, .3, rv=.3)
t = tt(2.0); e = (t / 2) ** 2.4; add(whoosh(2.0, 400, 7000), 0, .13, b='mus')
for fr, g in ((E5, .34), (C5, .30), (G4, .28), (2093., .20), (523.25, .30), (261.6, .30)): add(bell(fr, 1.8) * np.exp(-tt(1.8) * 1.2), 60, g * .62, rv=.45)
for k in range(5): add(sleigh(.3), 60 + k * 2.2, .22 * .8 ** k, -.2, rv=.4)
for k, (p, dl) in enumerate(((-.6, 0), (.6, 1.4), (0, 3.2))): t = tt(.9); add(filt(ns(.9), 900, 9000) * np.exp(-t * 6) * (1 + (rng.random(len(t)) > .9985) * 9), 60 + dl, .16, p, rv=.6)            # fireworks
for k, f in enumerate((D5, E5, C5, D5, E5, G4 * 2)): add(box(f, .6), C.ENDF + 2 + k * 3.3, .20, .1 * (-1) ** k, b='mus', rv=.3)
for k in range(6): add(sleigh(), C.ENDF - 14 + k * 6, .10, .3, rv=.3)
# Cosmo: a tiny happy "mew" at midnight, a slow-motion "mrrrow" while he is pushed down, a flat "mrp" at the end
def mew(d, f0, f1, f2, g=1.):
    t = tt(d); u = t / d; f = np.interp(u, [0, .35, 1], [f0, f1, f2]) * (1 + .012 * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(n * ph) / n ** 1.1 for n in range(1, 9)); a = np.interp(u, [0, .4, 1], [900, 2300, 1000]); y = filt(x, 500, 3800); return y * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * g
add(mew(.30, 780, 1050, 820), 60.5, .13, .5, rv=.3); add(mew((C.LAND - 84) / 30, 640, 760, 330), 84, .15, .5, rv=.35); add(mew(.20, 520, 470, 380), C.LAND + 9, .17, .4, rv=.25)
# slow-motion crush of glass: first crack, then a long shimmering cascade that thickens as each digit goes, then the Moon lands
def crack(d, k): return filt(ns(d), 2200, 14000) * np.exp(-tt(d) * k)
def shard(): f = rng.uniform(2300, 9800); d = rng.uniform(.10, .55); t = tt(d); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.52 * t + 1) * np.exp(-t * 20) + .35 * np.sin(2 * np.pi * f * 2.31 * t) * np.exp(-t * 34)) * np.exp(-t * rng.uniform(9, 26))
add(boom(42, 1.7, 2.8), 60.7, .95, rv=.1); add(crack(.7, 13), 60.6, 1.15, 0, rv=.55); add(crack(.35, 26), 60.7, .9, 0, rv=.5); add(crack(.06, 90), 61.6, .7, -.3); add(crack(.05, 90), 62.8, .55, .35)
d = (C.LAND - 61) / 30; t = tt(d); u = t / d; env = np.interp(u, [0, .05, .25, .55, .85, 1], [.2, .55, .35, .75, 1., .6]); add(filt(ns(d), 1400, 11000) * env * (1 + .5 * np.sign(np.sin(2 * np.pi * 27 * t + 4 * np.sin(2 * np.pi * 3 * t)))) * .5, 61, .28, rv=.35)
t = tt(d); add(filt(ns(d), 45, 260, 3) * np.interp(t / d, [0, .1, .8, 1], [.3, .7, 1., .5]), 61, 1.0, rv=.15)
for k in range(260): u = rng.random() ** .85; add(shard(), 61 + u * (C.LAND - 58), rng.uniform(.012, .075) * (.55 + .6 * u), rng.uniform(-.95, .95), rv=.4)
for q in (.16, .30, .45): f = F(q * .9 + .01); add(crack(.22, 30), f, .62, rng.uniform(-.6, .6), rv=.4); add(boom(95, .25, 16), f, .45)
L_ = C.LAND - .4; add(boom(33, 1.5, 3.2), L_, 1.15, rv=.12); add(boom(70, .5, 9), L_, .9); add(filt(ns(.6), 50, 1100) * np.exp(-tt(.6) * 8), L_, .75, rv=.3); add(crack(.4, 14), L_ + .4, .5, rv=.5)
for k in range(60): add(shard(), L_ + rng.gamma(1.6, 5.2), rng.uniform(.01, .05), rng.uniform(-.95, .95), rv=.5)
d = C.RW / 30; t = tt(d); x = np.sin(2 * np.pi * np.cumsum(260 * 8 ** (t / d) * (1 + .15 * np.sin(2 * np.pi * 19 * t))) / SR) * (t / d) ** .7; add(filt(x + .5 * ns(d) * (t / d), 200, 7000), C.ENDF + 1, .24, rv=.1)
n = int(1.6 * SR); ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 4.2)[:, None]; ir = np.stack([filt(ir[:, k], 180, 6500) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); W = np.stack([fftconvolve(bus['rev'][:, k], ir[:, k])[:L] for k in (0, 1)], 1)
m = bus['fx'][:L] + bus['mus'][:L] + W * .9; m = np.tanh(m * 1.15); n = int(.012 * SR); m[-n:] *= np.linspace(1, 0, n)[:, None]; m[:60] *= np.linspace(0, 1, 60)[:, None]
wavfile.write('raw.wav', SR, (m / np.abs(m).max() * .9 * 32767).astype(np.int16)); print(L / SR)
