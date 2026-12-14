"""Pause challenge #3 — pause at TOTAL ECLIPSE (Moon covers 100% of the Sun).
Moon and Sun drawn the same apparent size (real: Sun ~400x wider and ~400x farther), so 100.0% is ONE frame.
Moon crosses right -> left (as seen from the northern hemisphere). Cosmo wears eclipse glasses until totality.
Same pixel kit + Cosmo as pause_px. Loop: Moon leaves left, next pass enters from the right; every
time-based wobble is periodic in DUR so the 2x loop has no seam."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, disk_px, LW, LH, S, _xx, _yy

F_TOT = 36                      # jackpot frame (100.0 %)
N = 66
DUR = N / FPS
SX, SY, SR = 82, 96, 24        # Sun (low-res px)
K_LIN = 1.15                    # moon speed at totality (px/frame)
D_IN, D_OUT = 70, 126           # start: Moon peeking in at the right edge; end: fully off the left edge
C3_IN = (D_IN - K_LIN * F_TOT) / F_TOT ** 3
C3_OUT = (D_OUT - K_LIN * (N - F_TOT)) / (N - F_TOT) ** 3
GROUND = 152
TAU = 2 * math.pi


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def moon_xy(f):
    u = f - F_TOT
    c3 = C3_IN if u < 0 else C3_OUT
    x = SX - (K_LIN * u + c3 * u ** 3)
    return x, SY + (x - SX) * 0.28                 # rises to the left -> passes above Cosmo's helmet


def coverage(f):
    """fraction of the Sun disk hidden by an equal-size Moon disk"""
    x, y = moon_xy(f)
    d = math.hypot(x - SX, y - SY) / SR
    if d >= 2:
        return 0.0
    a = 2 * math.acos(d / 2) - (d / 2) * math.sqrt(4 - d * d)
    return a / math.pi


COV = [coverage(f) for f in range(N)]


def pct(f):
    if f == F_TOT:
        return 100.0
    return min(99.9, math.floor(COV[f] * 1000) / 10)


assert all(pct(f) < 100 for f in range(N) if f != F_TOT)

# sky palettes (5 bands): bright day -> dusk -> totality night
DAY = [hexa(h) for h in ("#3C67C9", "#4A78D6", "#5A89E0", "#6E9BEA", "#86B0F2")]
DUSK = [hexa(h) for h in ("#151A4A", "#1C2058", "#272866", "#353073", "#433A80")]
NIGHT = [hexa(h) for h in ("#05040F", "#080718", "#0D0B24", "#141030", "#1B143C")]
EDGES = [0, 60, 105, 135, 150, LH]
_r = random.Random(21)
STARS = [(_r.randrange(LW), _r.randrange(4, 148), _r.random()) for _ in range(80)]
CORONA = [(k * TAU / 30 + _r.uniform(-0.06, 0.06), _r.uniform(5, 24) * (1.35 if k % 5 == 0 else 1)) for k in range(30)]
PROM = [(-2.3, 3), (-0.4, 2), (0.9, 3), (2.6, 2)]       # pink prominences (angle, size)
TUFTS = [(_r.randrange(46, LW - 2), _r.choice((1, 2))) for _ in range(12)]
ROCKS = [(_r.randrange(6, LW - 6), _r.randrange(GROUND + 14, LH - 4), _r.choice((1, 2))) for _ in range(16)]
CONF2 = [(_r.randrange(LW - 2), _r.randrange(54, 148), _r.choice('ympr')) for _ in range(40)]
FLOW = [(_r.randrange(4, LW - 4), _r.randrange(GROUND + 6, GROUND + 60), _r.choice('ypq')) for _ in range(14)]


def _hill(x):
    h = GROUND + 3 * math.sin(x * 0.09 + 1) + 2 * math.sin(x * 0.23)
    w = cl((x - 46) / 10)                       # flat ground under Cosmo, blends into hills
    return int(round(lerp(GROUND, h, w)))


HILLS = [_hill(x) for x in range(LW)]


def with_glasses(spr):
    g = spr.copy()
    g[17:21, 11:16] = 'Y'; g[17:21, 22:27] = 'Y'          # cardboard eclipse-glasses frames
    g[18:20, 12:15] = 'e'; g[18:20, 23:26] = 'e'           # black solar-filter lenses
    g[18, 16:22] = 'Y'                                     # bridge
    return g


SPR_G = {e: with_glasses(SPR[e]) for e in ("calm", "worry", "shock")}
SPR_HERO = SPR["hero"]                     # glasses off: totality is the only safe moment to look


def sky(dark):
    img = np.zeros((LH, LW, 3), np.float32)
    for k in range(5):
        if dark < 0.5:
            c_ = DAY[k] + (DUSK[k] - DAY[k]) * (dark / 0.5)
        else:
            c_ = DUSK[k] + (NIGHT[k] - DUSK[k]) * ((dark - 0.5) / 0.5)
        img[EDGES[k]:EDGES[k + 1]] = c_
        if k > 0:                                  # checker dither between bands
            y = EDGES[k]
            for dy in (0, 1):
                xs = np.arange(dy % 2, LW, 2)
                img[y + dy, xs] = img[y - 1, 0]
    return img


def put(img, x, y, colr):
    x, y = int(x), int(y)
    if 0 <= x < LW and 0 <= y < LH:
        img[y, x] = colr


def scene(f):
    tt = f / FPS
    ph = tt / DUR                                  # 0..1 loop phase
    cov = COV[f]
    jack = f == F_TOT
    dark = 1.0 if jack else 0.5 * cov ** 4 + 0.25 * cl((cov - 0.9) / 0.1) ** 2   # stays bright until ~90%, black only at 100%
    img = sky(dark)
    for (x, y, p) in STARS:                        # stars appear as the sky darkens
        a = cl((dark - 0.35 - p * 0.4) / 0.2)
        if a > 0:
            tw = 0.75 + 0.25 * math.sin(TAU * 6 * ph + p * 30)
            img[y, x] = img[y, x] * (1 - a) + np.array([235, 238, 255], np.float32) * a * tw
    img = np.clip(img, 0, 255).astype(np.uint8)
    # --- Sun
    if not jack:
        ray_a = 1 - cl((cov - 0.55) / 0.3)
        if ray_a > 0:                                         # rotating pixel rays, attached to the disk
            for k in range(8):
                a = (math.pi / 2) * ph + k * math.pi / 4     # 1/4 turn per loop: ray k lands on k+2 (same parity) = seamless
                L = ((6 if k % 2 else 9) + 1.5 * math.sin(TAU * 2 * ph + (k % 2) * math.pi)) * ray_a
                for s_ in np.arange(SR + 1, SR + 1 + L, 0.5):
                    put(img, SX + math.cos(a) * s_, SY + math.sin(a) * s_, C['Y'])
                    if s_ < SR + 1 + L * 0.5:
                        put(img, SX + math.cos(a) * s_ + 1, SY + math.sin(a) * s_, C['Y'])
        disk_px(img, SX, SY, SR, C['Y'])
        disk_px(img, SX + 2, SY - 2, SR - 4, C['y'])
        disk_px(img, SX + 5, SY - 5, SR - 12, np.array([255, 246, 196], np.uint8))
        for (dx, dy) in [(-9, 6), (-6, 9), (7, 8)]:
            img[SY + dy, SX + dx] = np.array([232, 140, 40], np.uint8)
    else:                                                     # TOTALITY: corona
        d = np.hypot(_xx + 0.5 - SX, _yy + 0.5 - SY)
        img[(d > SR) & (d <= SR + 7) & (((_xx + _yy) % 3) == 0)] = C['s']       # dithered pearly outer glow
        img[(d > SR) & (d <= SR + 4) & (((_xx + _yy) % 2) == 0)] = C['g']       # dithered inner glow
        for (a, L) in CORONA:
            if abs(math.remainder(a - math.pi, TAU)) < 0.35:      # no streamer pointing at Cosmo
                L = min(L, 8)
            for s_ in np.arange(SR + 1, SR + 1 + L, 0.5):
                colr = C['w'] if s_ < SR + 1 + L * 0.45 else (C['g'] if s_ < SR + 1 + L * 0.75 else C['s'])
                put(img, SX + math.cos(a) * s_, SY + math.sin(a) * s_, colr)
                if L > 18 and s_ < SR + 1 + L * 0.5:
                    put(img, SX + math.cos(a) * s_ + 1, SY + math.sin(a) * s_, colr)
        disk_px(img, SX, SY, SR + 1.6, C['w'], ring=1.6)
        for (a, sz) in PROM:                                  # prominences
            for j in range(sz + 1):
                for w in (-1, 0, 1):
                    put(img, SX + math.cos(a + w * 0.04) * (SR + 1 + j), SY + math.sin(a + w * 0.04) * (SR + 1 + j), C['p'])
    # --- Moon (dark disk, faint craters) — exactly the Sun's radius
    mx, my = (SX, SY) if jack else moon_xy(f)
    if -SR - 1 < mx < LW + SR + 1:
        if jack:                                              # darkest thing on screen at totality
            disk_px(img, mx, my, SR, np.array([2, 2, 6], np.uint8))
        else:
            disk_px(img, mx, my, SR, np.array([28, 26, 62], np.uint8))
            for (dx, dy, r) in [(-8, -6, 4), (7, 5, 3), (-2, 11, 2.5), (9, -9, 2)]:
                disk_px(img, mx + dx, my + dy, r, np.array([40, 38, 84], np.uint8))
    # diamond-ring glint on the last sliver (pre/post totality): 4-point pixel sparkle
    if not jack and cov > 0.9:
        ang = math.atan2(SY - my, SX - mx)
        gx, gy = int(round(SX + math.cos(ang) * (SR - 0.5))), int(round(SY + math.sin(ang) * (SR - 0.5)))
        L = 3 + int(6 * cl((cov - 0.9) / 0.08))
        for s_ in range(-L, L + 1):
            k = C['w'] if abs(s_) <= L // 2 else C['q']
            put(img, gx + s_, gy, k); put(img, gx, gy + s_, k)
        img[gy - 1:gy + 2, gx - 1:gx + 2] = C['w']
    # --- ground (dims with the sky)
    gc = np.array([31, 122, 71], np.float32) * (1 - 0.75 * dark)
    gt = (np.array([54, 179, 94], np.float32) * (1 - 0.75 * dark)).astype(np.uint8)
    gd = (gc * 0.72).astype(np.uint8); gdd = (gc * 0.5).astype(np.uint8); gc = gc.astype(np.uint8)
    for x in range(LW):
        h = HILLS[x]
        img[h:, x] = gc
        img[h, x] = gt
        img[GROUND + 12 + (x % 2):, x] = gd                    # dithered depth bands
        img[GROUND + 40 + (x % 2):, x] = gdd
    for (x, hgt) in TUFTS:
        y = HILLS[x]
        img[y - hgt:y, x] = gt; img[y - 1, x - 1] = gt; img[y - 1, x + 1] = gt
    for (x, y, r) in ROCKS:
        img[y:y + r, x:x + r + 1] = gdd; img[y - 1, x:x + r] = gc
    # --- Cosmo: on flat ground, ellipse shadow, glasses on until totality
    if jack:
        spr = SPR_HERO
    elif cov > 0.75 and f < F_TOT:
        spr = SPR_G["worry"]
    elif f > F_TOT and cov > 0.3:
        spr = SPR_G["shock"]
    else:
        spr = SPR_G["calm"]
    bob = int(round(1.2 * math.sin(TAU * 3 * ph)))
    lift = 1 if jack else max(0, -bob)
    cx0, cy0 = 6, GROUND - 48
    srx = 12 - 2 * lift
    sh = np.array([4, 14, 8], np.uint8)
    m = (((_xx + 0.5 - (cx0 + 19)) / srx) ** 2 + ((_yy + 0.5 - (GROUND + 0.5)) / 1.7) ** 2) <= 1
    img[m] = sh
    blit(img, spr, cx0, cy0 - lift)
    if jack:
        for k, (x, y, ck) in enumerate(PX.CONF + CONF2):
            on_cosmo = 2 <= x <= 47 and 96 <= y <= 155
            if y < GROUND - 3 and y > 52 and not on_cosmo and math.hypot(x - SX, y - SY) > SR + 26:
                img[y:y + 2, x:x + 2] = C[ck]
    return img


def status(f):
    if f == F_TOT:
        return "PERFECT!", MINT
    p = pct(f)
    if p >= 95:
        return "SO CLOSE!", GOLD
    return ("TOO EARLY", RED) if f < F_TOT else ("TOO LATE", RED)


def ui(c, f):
    p = pct(f)
    st, sc = status(f)
    perfect = f == F_TOT
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, 250, W - 40, 400), 36, 36), P("#0A0820", 0.42))
    if perfect:
        f1 = font(TF_BLACK, fit_size("TOTAL ECLIPSE!", TF_BLACK, 92, 960))
        draw_text(c, "TOTAL ECLIPSE!", W / 2, 334, f1, P("#05071A", 0.7, blur=8))
        draw_text(c, "TOTAL ECLIPSE!", W / 2, 328, f1, P(GOLD))
        shadow_text(c, "Screenshot this & comment \"100%\"", W / 2, 382, font(TF_BOLD, 38), WHITE, 1)
    else:
        shadow_text(c, "PAUSE AT TOTAL ECLIPSE", W / 2, 318,
                    font(TF_BLACK, fit_size("PAUSE AT TOTAL ECLIPSE", TF_BLACK, 74, 980)), WHITE, 1)
        shadow_text(c, "Can you stop at exactly 100%?", W / 2, 376, font(TF_BOLD, 42), GOLD, 1)
    l, tp, r, b = 90, 1330, 920, 1560                  # right edge clear of the Shorts/Reels button column
    if perfect:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.6, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9))
    rrect(c, l, tp, r, b, 30, P(MINT if perfect else "#43308A", stroke=5 if perfect else 4))
    draw_text(c, "SUN COVERED", l + 40, tp + 52, font(TF_SEMI, 30), P("#9AA0C8"), align="l", track=3)
    draw_text(c, st, l + 40, tp + 124, font(TF_BLACK, fit_size(st, TF_BLACK, 64, 470)), P(sc), align="l")
    draw_text(c, f"{p:.1f}%", r - 40, tp + 126, font(TF_NUM, 80), P(sc), align="r")
    bx0, bx1, by = l + 40, r - 40, tp + 170
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, bx1, by + 11), 11, 11),
                lin_grad(bx0, 0, bx1, 0, ["#FF4E4E", "#FF4E4E", "#FFD27A", "#7EF0C8"]))
    X = lambda q: lerp(bx0, bx1, q / 100)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, X(p), by + 11), 11, 11), P(WHITE, 0.25))
    c.drawLine(X(95), by - 18, X(95), by + 18, P(GOLD, stroke=3))
    draw_text(c, "0%", bx0, by + 48, font(TF_SEMI, 30), P("#B8BEE0"), align="l")
    draw_text(c, "100% TOTAL", bx1, by + 48, font(TF_SEMI, 30), P(MINT), align="r")
    mx = X(p)
    c.drawCircle(mx, by, 21, P(WHITE)); c.drawCircle(mx, by, 21, P("#0A0820", stroke=6))
    draw_text(c, "@thespacecut", (l + r) / 2, 1612, font(TF_SEMI, 28), P("#B8BEE0"), track=1)


def render(c, t):
    f = int(round(t * FPS)) % N
    img = scene(f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(110, 164.81, 220, 277.18, 329.63, 440), gain=0.07)
    for f in range(1, F_TOT):                                   # tick on each 10% step of coverage
        if int(COV[f] * 10) != int(COV[f - 1] * 10):
            A.tick(f / FPS, g=0.12 + 0.12 * COV[f], f=1800 + 900 * COV[f])
    A.sweep(0.2, F_TOT / FPS + 0.02, 180, 520, g=0.09)          # tension rises as the sky darkens
    A.whoosh(0.0, F_TOT / FPS + 0.05, g=0.16, lo=250, hi=2500)
    t0 = F_TOT / FPS
    A.chime(t0, 1318.5, g=0.26, dec=0.30)                       # 'ding' exactly on 100%
    A.chime(t0, 659.25, g=0.14, dec=0.8)
    A.chime(t0, 987.77, g=0.11, dec=0.8)
    A.thump(t0 + 1 / FPS, 0.30, 55, dec=0.15)
    A.thump(t0 + 1 / FPS, 0.22, 150, dec=0.10)                  # audible body on phone speakers
    A.sweep(t0 + 0.1, DUR - 0.05, 520, 260, g=0.05)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
