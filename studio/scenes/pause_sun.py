"""Pause secret #2 — "What color is the Sun, really?" One object, one motion: a dark solar-filter lens slides across the Sun;
on the ONE frame where it lines up, the true colour shows (white). Three tries at rising speed, then it loops.
Fact: sunlight holds all visible colours, so above the atmosphere the Sun looks white (NASA Eclipse 2017 "What color is the sun?").
Everything is a function of the frame number."""
import math, os, sys
import numpy as np
import skia
from flatkit import *
from pause_half import LW, LH, S, TAU, _xx, _yy, DITH, BG, C, hexa, disc
from pause_split import cat_big, line, tri

IG = sys.argv[0].endswith('_ig.py') or os.environ.get('SUN_IG') == '1'                    # Instagram cut: longer misses, share banner stays on from 2.7 s
ROUNDS = [(80, 40), (74, 30), (70, 22)] if IG else [(66, 40), (56, 30), (51, 22)]   # (length, match frame)
N = sum(a for a, _ in ROUNDS)
DUR = (N + 0.5) / FPS
UX, UY, UR = 67, 130, 36
LR = UR + 3
X0 = -10
CX, CY = 36, 223

_X, _Y = _xx - UX, _yy - UY
_D = np.hypot(_X, _Y) / UR
_Q = _D
_AN = np.arctan2(_Y, _X)


def where(f):
    f %= N
    if f >= N - 3:                                        # loop: the last 3 frames are frame 0
        f = 0
    for n, (L, m) in enumerate(ROUNDS):
        if f < L:
            return n, f, m, L
        f -= L


def lens_x(f):
    n, i, m, L = where(f)
    return UX + (i - m) * (UX - X0) / m


def edge(k, th):
    m = _Q < k
    out = np.zeros_like(m)
    big = m.copy()
    for _ in range(th):
        p = np.pad(big, 1); big = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | big
    return big & ~m


def sun(img, f, ok, lx, j):
    m = _D <= 1
    ray = (np.cos(_AN * 12 + f * 0.11) > 0.35 - DITH * 0.3) & (_D > 1.04) & (_D < 1.22 + 0.04 * math.sin(f * 0.4))
    if j > 0:                                             # too late: the glare keeps growing
        g = cl(j / 18)
        ray = ray | ((np.cos(_AN * 12 + f * 0.11) > 0.1) & (_D > 1.04) & (_D < 1.22 + 1.3 * g))
        img[:] = img * (1 - 0.55 * g) + hexa("#FFE9A8") * 0.55 * g
    ray &= _yy > 86
    img[ray] = hexa("#FFFFFF") if ok else hexa("#FFC23A")
    nz = np.sqrt(np.clip(1 - _D ** 2, 0, 1))
    gran = 0.06 * np.sin(_xx * 1.3 + f * 0.35) * np.sin(_yy * 1.1 - f * 0.27)
    b = np.clip(0.22 + 0.8 * nz + gran, 0, 0.999)
    pal = [hexa(h) for h in (("#B83A0E", "#E8701A", "#FFA726", "#FFD54A", "#FFF3A0") if not ok else ("#C9D4FF", "#E4EAFF", "#F4F7FF", "#FFFFFF", "#FFFFFF"))]
    q = np.clip((b * 5 + DITH * 0.9).astype(int), 0, 4)
    for k in range(5):
        img[m & (q == k)] = pal[k]
    p = np.pad(m, 1)
    img[(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m] = C['k']
    # the solar-filter lens
    Lr = np.hypot(_xx - lx, _yy - UY)
    glass = Lr < LR
    if not ok:
        img[glass] = img[glass] * 0.30 + hexa("#14306A") * 0.38          # blue-tinted glass, so it reads as a lens, not the Moon
        ga = np.arctan2(_yy - UY, _xx - lx)
        img[(Lr > LR - 7) & (Lr < LR - 4) & (ga > -2.5) & (ga < -1.5)] = hexa("#DDEBFF")   # glint
    hx, hy = lx + LR * 0.72, UY + LR * 0.72
    line(img, hx, hy, hx + 16, hy + 16, 5.5, C['k']); line(img, hx, hy, hx + 16, hy + 16, 3.2, hexa("#8A7BB8"))
    rim = (Lr >= LR) & (Lr < LR + 2.6)
    img[(Lr >= LR + 2.6) & (Lr < LR + 3.6)] = C['k']
    img[(Lr >= LR - 1) & (Lr < LR)] = C['k']
    img[rim] = hexa("#FFD27A") if ok else hexa("#5E6384")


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
    j = i - m
    img = BG.copy()
    if ok:
        rr = np.hypot(_X, _Y)
        w = np.floor((_AN / TAU + 0.5) * 28).astype(int) % 2 == 0
        img[w] = hexa("#5866A8"); img[~w] = hexa("#2C3A78")
        lim = 72 + DITH * 18
        img[w & (rr < lim)] = hexa("#F4F7FF"); img[~w & (rr < lim - 14)] = hexa("#C9D4FF")
    sun(img, f, ok, lens_x(f), j)
    if ok:
        for t, h in ((4, "#140F2E"), (3, "#FFD27A")):
            img[edge(1.06, t)] = hexa(h)
        for a in range(8):                                # sparkle bursts
            an = a * TAU / 8 + 0.2
            x0, y0 = UX + math.cos(an) * UR * 1.35, UY + math.sin(an) * UR * 1.35
            for t, h in ((5.4, "#140F2E"), (3, "#FFFFFF")):
                line(img, x0, y0, x0 + math.cos(an) * 12, y0 + math.sin(an) * 12, t, hexa(h))
    bob = int(round(1.2 * math.sin(f * TAU / 11)))
    if ok:
        cat_big(img, CX, CY - 16, 50, f, True, force="joy", bibbed=False)
    elif j > 0:
        cat_big(img, CX + (1 if f % 2 else -1), CY, 50, f, False, force="cry" if j > 9 else "worry", look=1.2, bibbed=False)
    else:
        cat_big(img, CX, CY + bob, 50, f, False, force="sniff", look=1.4, bibbed=False)
    ground(img, False)
    return np.clip(img, 0, 255).astype(np.uint8)


def ui(c, f):
    n, i, m, L = where(f)
    ok = i == m
    j = i - m
    a, b = "WHAT COLOR IS", "THE SUN, REALLY?"
    fa = font(TF_BLACK, fit_size(a, TF_BLACK, 112, 950)); fb = font(TF_BLACK, fit_size(b, TF_BLACK, 118, 980))
    shadow_text(c, a, W / 2, 216, fa, WHITE, 1); shadow_text(c, b, W / 2, 330, fb, GOLD if not ok else WHITE, 1)
    if not ok:
        late = j > 0
        if late:
            rrect(c, W / 2 - 300, 360, W / 2 + 300, 494, 30, P("#140F2E", 0.88))
        shadow_text(c, "TOO LATE!" if late else "PAUSE WHEN IT LINES UP", W / 2, 404, font(TF_BLACK, 50), "#FF6A84" if late else GOLD, 1, track=1)
        s = f"{abs(j)} OFF \u00b7 {abs(j) * 33} ms {'LATE' if late else 'EARLY'}"
        shadow_text(c, s, W / 2, 470, font(TF_BLACK, 40), "#FF6A84" if late else "#7EF0C8", 1, track=1)
        if late or (IG and f % N >= ROUNDS[0][0]):
            fs1, fs2 = font(TF_BLACK, 44), font(TF_BLACK, 40)
            l1, l2 = "SHARE THIS WITH A FRIEND", "WHO'D SAY THE SUN IS YELLOW"
            w = max(fs1.measureText(l1), fs2.measureText(l2)) / 2 + 34
            rrect(c, W / 2 - w, 1008, W / 2 + w, 1158, 30, P("#140F2E", 0.92))
            rrect(c, W / 2 - w, 1008, W / 2 + w, 1158, 30, P(GOLD, stroke=8))
            draw_text(c, l1, W / 2, 1074, fs1, P(GOLD)); draw_text(c, l2, W / 2, 1134, fs2, P(WHITE))
        shadow_text(c, "@thespacecut", 540, 1478, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    else:
        rrect(c, W / 2 - 230, 428, W / 2 + 230, 492, 30, P("#140F2E", 0.9))
        shadow_text(c, "0 OFF \u00b7 PERFECT", W / 2, 474, font(TF_BLACK, 44), GOLD, 1, track=1)
        c.save(); c.translate(640, 1310); c.rotate(-4)
        rrect(c, -248, -170, 248, 170, 34, P("#140F2E", 0.97)); rrect(c, -248, -170, 248, 170, 34, P(GOLD, stroke=10))
        for l_, y_, sz, h_ in (("IT'S", -60, 110, WHITE), ("WHITE!", 52, 140, WHITE), ("ALL COLORS MIXED \u00b7 SEEN FROM SPACE", 104, 36, "#C9D4FF"), ("YOU CAUGHT IT \u00b7 SHARE THIS", 146, 34, GOLD)):
            draw_text(c, l_, 0, y_, font(TF_BLACK, fit_size(l_, TF_BLACK, sz, 450)), P(h_))
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    if f >= N - 3:
        f = 0
    big = np.repeat(np.repeat(scene(f), S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    n, i, m, L = where(f)
    amp = 8 * (1 - (i - m) / 6) if 0 < i - m < 6 else 0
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
        q = 0.0
        while q < 0.97:                                   # ticks speed up as the lens closes in
            A.tick(t0 + q * (tm - t0), g=0.16 + 0.12 * q, f=1500 + 900 * q); A.thump(t0 + q * (tm - t0), 0.22 + 0.2 * q, 95 + 60 * q, dec=0.05)
            q += 0.17 * (1 - q) + 0.022
        A.sweep(t0, tm, 160, 520, g=0.05)
        A.chime(tm, 1318.5, g=0.2, dec=0.2); A.chime(tm + 0.04, 1975.5, g=0.12, dec=0.25)
        A.sweep(tm + 0.1, (s + L - 3) / FPS, 900, 2400, g=0.035)   # glare hiss rising
        s += L
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o)); o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
