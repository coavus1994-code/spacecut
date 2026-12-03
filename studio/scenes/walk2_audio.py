import sys, math
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import walk  # reuse the exact timeline
import walk2

SR = 44100
n = int(walk.DUR * SR)
t = np.arange(n) / SR
out = np.zeros(n)
rng = np.random.default_rng(5)


def env_exp(t0, decay):
    e = np.zeros(n)
    m = t >= t0
    e[m] = np.exp(-(t[m] - t0) / decay)
    return e


def add(sig, gain=1.0):
    global out
    out += sig * gain


# pad: soft minor 9 chord, slow swell; same level at start & end so loop is smooth
pad = np.zeros(n)
for f, a in [(110, 1), (164.81, 0.7), (220, 0.6), (261.63, 0.45), (329.63, 0.35), (493.88, 0.18)]:
    pad += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t + f))
pad = sosfilt(butter(2, 1200, "low", fs=SR, output="sos"), pad)
add(pad / np.max(np.abs(pad)), 0.10)

# hook thump at 0 (+ lighter word slams)
def thump(t0, g, f0=60):
    m = t >= t0
    tt = t[m] - t0
    s = np.zeros(n)
    s[m] = np.sin(2 * np.pi * (f0 * tt + 30 * (1 - np.exp(-tt * 25)) / 25 * 4)) * np.exp(-tt / 0.28)
    click = np.zeros(n)
    click[m] = rng.normal(0, 1, m.sum()) * np.exp(-tt / 0.012)
    add(s, g)
    add(sosfilt(butter(2, 3000, "low", fs=SR, output="sos"), click), g * 0.25)

thump(0.0, 0.75)
for k in range(1, 8):
    thump(0.0 + (k - 1) * 0.07 + 0.08, 0.12, 90)

# footsteps: soft taps at each foot plant, faded during time-lapse
ph = np.array([walk.gait(x) for x in np.arange(0, walk.DUR, 1 / 600)])
hc = ph * 2
plants = np.nonzero(np.diff(np.floor(hc)) != 0)[0]
noise = rng.normal(0, 1, n)
tap_f = sosfilt(butter(2, [150, 900], "band", fs=SR, output="sos"), noise)
for p in plants:
    t0 = p / 600
    v, _ = walk.ramp_bump(t0)
    rew = walk.REWIND_A - 0.05 <= t0 <= walk.REWIND_B + 0.2
    g = 0.22 * (1 - v) * (0 if rew else 1)
    if g < 0.02:
        continue
    i0 = int(t0 * SR)
    L = int(0.06 * SR)
    seg = tap_f[i0:i0 + L] * np.exp(-np.arange(min(L, n - i0)) / SR / 0.018)
    out[i0:i0 + len(seg)] += seg * g

# whoosh during each time-lapse ramp, brighter for bigger jumps
for i, (a, b, _, _) in enumerate(walk.RAMPS):
    m = (t >= a) & (t <= b)
    u = (t[m] - a) / (b - a)
    e = np.sin(np.pi * u) ** 2
    lo = 300 + 150 * i
    sig = sosfilt(butter(2, [lo, lo * 6], "band", fs=SR, output="sos"), rng.normal(0, 1, m.sum()))
    rise = np.sin(2 * np.pi * np.cumsum(120 + 500 * u * (1 + i * 0.3)) / SR)
    out[m] += (sig * 0.16 + rise * 0.025) * e

# chime at each arrival, rising per stop
notes = [659.25, 783.99, 880.0, 1046.5]
for k, (name, _, T) in enumerate(walk.STOPS[1:5]):
    f = notes[k]
    e = env_exp(T, 0.9)
    add((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t) + 0.15 * np.sin(2 * np.pi * f * 3.0 * t)) * e, 0.11)

# edge: deep boom + shimmer
T = walk.STOPS[5][2]
thump(T, 0.9, 42)
m = t >= T
tt = t[m] - T
sh = sosfilt(butter(2, [2000, 7000], "band", fs=SR, output="sos"), rng.normal(0, 1, m.sum()))
out[m] += sh * np.exp(-tt / 0.8) * 0.06
# "pulling away": downward sweep 12.45 -> 13.9
a, b = 12.45, walk.REWIND_A
m = (t >= a) & (t < b)
u = (t[m] - a) / (b - a)
fq = 220 * (1 - 0.6 * u)
out[m] += np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.sin(np.pi * u) * 0.10

# rewind: tape chirp
a, b = walk.REWIND_A, walk.REWIND_B + 0.1
m = (t >= a) & (t < b)
u = (t[m] - a) / (b - a)
fq = 600 + 1800 * np.sin(np.pi * u)
saw = 2 * ((np.cumsum(fq) / SR) % 1) - 1
saw = sosfilt(butter(2, 2500, "low", fs=SR, output="sos"), saw * (0.7 + 0.3 * np.sin(2 * np.pi * 30 * t[m])))
out[m] += saw * np.sin(np.pi * u) * 0.09
# home chime
e = env_exp(walk.REWIND_B, 1.0)
add((np.sin(2 * np.pi * 523.25 * t) + 0.5 * np.sin(2 * np.pi * 659.25 * t)) * e, 0.10)


# v2: sub-bass hit on every unit change (HOURS->DAYS->YEARS->MILLION...)
last = -1
for tu in walk2.unit_change_times():
    if tu - last < 0.12 or tu > walk.REWIND_A:
        continue
    last = tu
    thump(tu, 0.42, 48)
# relay handoff: soft "pop" + rising blip
thump(walk2.HAND_A + 0.18, 0.2, 140)
e = env_exp(walk2.HAND_A + 0.18, 0.25)
add(np.sin(2 * np.pi * (700 + 500 * np.clip(t - walk2.HAND_A - 0.18, 0, 1)) * t) * e, 0.06)

# short fades to avoid clicks at loop point
fade = int(0.02 * SR)
out[-fade:] *= np.linspace(1, 0.3, fade)
out = out / np.max(np.abs(out)) * 0.89
wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16))
print("ok")
