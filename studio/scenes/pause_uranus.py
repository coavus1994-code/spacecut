"""Pause secret #1 — "What does Uranus smell like?" One object, one motion: a glowing outline shrinks onto Uranus; on the ONE frame where
it fits, the answer is on screen (rotten eggs). Three tries at rising speed (1.6 s, 1.27 s, 0.93 s), then it loops.
Fact: hydrogen sulfide, the gas of rotten eggs, detected at Uranus's cloud tops (Irwin et al. 2018, Nature Astronomy; Gemini North).
Everything is a function of the frame number."""
import math, sys
import numpy as np
import skia
from flatkit import *
from pause_half import LW, LH, S, TAU, _xx, _yy, DITH, BG, C, hexa, disc
from pause_split import cat_big, line, tri

ROUNDS = [(54, 48), (44, 38), (34, 28)]                  # (length, match frame)
N = sum(a for a, _ in ROUNDS)
DUR = (N + 0.5) / FPS
UX, UY, UR = 92, 152, 47
TILT = math.radians(14)                                   # the rings stand almost upright: Uranus rolls on its side
RA, RB = 1.66, 0.36
CX, CY = 36, 219
MISS = 6

_X, _Y = _xx - UX, _yy - UY
_D = np.hypot(_X, _Y) / UR
_u = _X * math.sin(TILT) - _Y * math.cos(TILT)            # along the ring's long axis
_v = _X * math.cos(TILT) + _Y * math.sin(TILT)
_E = np.hypot(_u / RA, _v / RB) / UR
_Q = np.minimum(_D, _E)                                   # silhouette function: planet + rings, 1.0 = exact fit


def where(f):
    f %= N
    for n, (L, m) in enumerate(ROUNDS):
        if f < L:
            return n, f, m, L
        f -= L


def fit_of(f):
    n, i, m, L = where(f)
    return 1 + 1.55 * ((m - i) / m) ** 1.15 if i <= m else 1 - 0.09 * (i - m)


def edge(k, th):
    m = _Q < k
    out = np.zeros_like(m)
    big = m.copy()
    for _ in range(th):
        p = np.pad(big, 1); big = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | big
    return big & ~m


def uranus(img, f, ok):
    nz = np.sqrt(np.clip(1 - _D ** 2, 0, 1))
    back = (_E < 1.0) & (_E > 0.90) & (_v < 0)
    front = (_E < 1.0) & (_E > 0.90) & (_v >= 0)
    rc = hexa("#CFF4FF") if not ok else hexa("#FFF3A0")
    img[back] = rc * 0.62
    m = _D <= 1
    b = np.clip(0.16 + 0.95 * (_X / UR * -0.45 + _Y / UR * -0.5 + nz * 0.72), 0, 0.999)
    lat = _u / UR + 0.05 * np.sin(_v / UR * 5 + f * TAU / N * 2)
    b2 = b + 0.07 * np.sin(lat * 9) + 0.04 * np.sin(lat * 21)
    pal = [hexa(h) for h in (("#1B5E86", "#2F93B0", "#5CC6D2", "#97E8E6", "#D6FFF7") if not ok else ("#4A7A1C", "#76A828", "#A9D63A", "#D7F26A", "#FBFFC0"))]
    q = np.clip((b2 * 5 + DITH * 0.9).astype(int), 0, 4)
    for k in range(5):
        img[m & (q == k)] = pal[k]
    p = np.pad(m, 1)
    img[(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m] = C['k']
    img[front] = rc
    if ok:                                                # it cracks open like an egg
        zig = 5.5 * (2 * np.abs(((_X + 200) / 13) % 1 - 0.5)) - 3
        cr = m & (np.abs(_Y + 4 - zig * 1.6) < 6.5)
        img[m & (np.abs(_Y + 4 - zig * 1.6) < 8.5)] = C['k']
        img[cr] = hexa("#C6F03C"); img[cr & (DITH > 0.1)] = hexa("#8FCB1F")
        for x, L in ((-26, 20), (-8, 33), (9, 24), (27, 15)):
            line(img, UX + x, UY - 2, UX + x, UY + L, 7.5, C['k']); disc(img, UX + x, UY + L, 5.4, 6, C['k'])
        for x, L in ((-26, 20), (-8, 33), (9, 24), (27, 15)):
            line(img, UX + x, UY - 4, UX + x, UY + L, 5.2, hexa("#C6F03C")); disc(img, UX + x, UY + L, 4.0, 4.6, hexa("#C6F03C")); disc(img, UX + x - 1.2, UY + L - 1, 1.2, 1.6, hexa("#FBFFC0"))


def ground(img, ok):
    """a small moon Cosmo is standing behind"""
    gx, gy, rx, ry = 78, 372, 175, 118
    d = np.sqrt(((_xx - gx) / rx) ** 2 + ((_yy - gy) / ry) ** 2)
    m = d <= 1
    pal = [hexa(h) for h in (("#2A2350", "#3D3470", "#544A92", "#6F65B4", "#8F86D0") if not ok else ("#1F3208", "#2F4A0C", "#456A12", "#5F8E1C", "#84B82A"))]
    b = np.clip((d - 0.80) * 5.2 - (_xx - 60) / 420, 0, 0.999)
    q = np.clip((b * 5 + DITH * 0.9).astype(int), 0, 4)
    for k in range(5):
        img[m & (q == k)] = pal[k]
    for x, y, a, h in ((104, 268, 11, 3.4), (150, 281, 8, 2.8), (52, 283, 13, 4), (120, 300, 16, 5), (20, 302, 9, 3)):
        disc(img, x, y, a, h, pal[1]); disc(img, x, y + 1.2, a - 1.5, h - 1, pal[0])
    img[(d > 1) & (d <= 1.012)] = C['k']


def scene(f):
    n, i, m, L = where(f)
    ok = i == m
    k = fit_of(f)
    img = BG.copy()
    if ok:
        an, rr = np.arctan2(_Y, _X), np.hypot(_X, _Y)
        w = np.floor((an / TAU + 0.5) * 28).astype(int) % 2 == 0
        img[w] = hexa("#5B7F12"); img[~w] = hexa("#2F4A0C")
        lim = 118 + DITH * 26
        img[w & (rr < lim)] = hexa("#D7F03C"); img[~w & (rr < lim - 14)] = hexa("#8FCB1F")
    uranus(img, f, ok)
    if ok:
        for t, h in ((4, "#140F2E"), (3, "#FFFFFF")):
            img[edge(1.02, t)] = hexa(h)
        for s_, x0 in ((-1, 26), (1, 156), (-1, 140), (1, 44)):   # stink waves
            for t, h in ((5.4, "#140F2E"), (3, "#E9FF7A")):
                pts = [(x0 + 5 * math.sin(q * 0.9) * s_, 116 - q * 5) for q in range(9)]
                for a, b in zip(pts, pts[1:]):
                    line(img, a[0], a[1], b[0], b[1], t, hexa(h))
    elif i < m:
        near = cl(1 - (k - 1) / 1.2)
        th = 2 + int(near > 0.55)
        glow = edge(k, th + 2) & (DITH > 0.12)
        img[glow] = hexa("#1F8F8A") if near < 0.8 else hexa("#C88A1E")
        img[edge(k, th)] = hexa("#7EF0C8") if near < 0.8 else hexa("#FFE066")
    elif i - m < MISS:                                    # it shrinks past: too late
        e = edge(k, 2)
        img[e] = hexa("#FF4E6A")
    j = i - m
    sick = ok
    bob = int(round(1.2 * math.sin(f * TAU / 11)))
    if ok:
        cat_big(img, CX, CY, 50, f, False, force="sick", bibbed=False)
    elif 0 < j < MISS:
        cat_big(img, CX + (1 if f % 2 else -1), CY, 50, f, False, force="worry", look=1.2, bibbed=False)
    else:
        cat_big(img, CX, CY + bob, 50, f, False, force="sniff", look=1.4, bibbed=False)
    ground(img, ok)
    return np.clip(img, 0, 255).astype(np.uint8)


def ui(c, f):
    n, i, m, L = where(f)
    ok = i == m
    a, b = "WHAT DOES URANUS", "SMELL LIKE?"
    fa = font(TF_BLACK, fit_size(a, TF_BLACK, 112, 950)); fb = font(TF_BLACK, 118)
    shadow_text(c, a, W / 2, 216, fa, WHITE, 1); shadow_text(c, b, W / 2, 330, fb, "#7EF0C8" if not ok else "#FFF3A0", 1)
    if not ok:
        miss = 0 < i - m < MISS
        s = "TOO LATE!" if miss else "PAUSE WHEN IT FITS"
        shadow_text(c, s, W / 2, 402, font(TF_BLACK, 50), "#FF6A84" if miss else GOLD, 1, track=1)
        s = "SHARE WITH A STINKY FRIEND"
        fs = font(TF_BLACK, 40)
        w = fs.measureText(s) / 2 + 26
        rrect(c, 680 - w, 1390, 680 + w, 1462, 34, P("#0A0820", 0.8))
        draw_text(c, s, 680, 1440, fs, P(WHITE))
        shadow_text(c, "@thespacecut", 680, 1510, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    else:
        c.save(); c.translate(728, 1290); c.rotate(-4)
        rrect(c, -318, -170, 318, 170, 34, P("#140F2E", 0.97)); rrect(c, -318, -170, 318, 170, 34, P("#D7F03C", stroke=10))
        for l_, y_, sz, h_ in (("ROTTEN", -52, 130, "#E9FF7A"), ("EGGS!", 58, 130, "#E9FF7A"), ("SAME STINKY GAS IN ITS CLOUDS", 104, 40, WHITE), ("YOU CAUGHT IT · SHARE THE SMELL", 146, 34, GOLD)):
            draw_text(c, l_, 0, y_, font(TF_BLACK, fit_size(l_, TF_BLACK, sz, 580)), P(h_))
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    big = np.repeat(np.repeat(scene(f), S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    n, i, m, L = where(f)
    amp = 8 * (1 - (i - m) / MISS) if 0 < i - m < MISS else 0
    c.save(); c.translate(W / 2 + amp * (1 if f % 2 else -1), H / 2)
    if amp:
        c.scale(1.02, 1.02)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0, skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    ui(c, f)


def audio(path):
    from scipy.io import wavfile
    A = Audio(DUR)
    A.pad(freqs=(73.42, 110, 146.83, 220), gain=0.05)
    s = 0
    for n, (L, m) in enumerate(ROUNDS):
        t0, tm = s / FPS, (s + m) / FPS
        q, k = 0.0, 0
        while q < 0.97:                                   # ticks speed up as the outline closes in
            A.tick(t0 + q * (tm - t0), g=0.16 + 0.12 * q, f=1500 + 900 * q); A.thump(t0 + q * (tm - t0), 0.22 + 0.2 * q, 95 + 60 * q, dec=0.05)
            q += 0.17 * (1 - q) + 0.022
        A.sweep(t0, tm, 160, 520, g=0.05)
        A.chime(tm, 1318.5, g=0.2, dec=0.2)
        d = 0.21 if n < 2 else 0.19                       # ... and a tiny fart
        mk = (A.t >= tm) & (A.t < tm + d); u = (A.t[mk] - tm) / d
        fr = (150 + 28 * n) * (1 - 0.38 * u) * (1 + 0.22 * np.sin(2 * np.pi * (34 + 5 * n) * A.t[mk]))
        ph = np.cumsum(fr) / 44100
        A.out[mk] += A.lp(2 * (ph % 1) - 1, 1500) * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** 0.35 * 0.85
        s += L
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o)); o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
