"""Pause challenge #2 — stop at EXACTLY 11.2 km/s (Earth's escape velocity).
Single run, gauge moves from frame 0, 0.2 km/s per frame -> 11.2 is ONE frame (jackpot).
Same pixel kit + Cosmo as pause_px."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, sphere_px, disk_px, tri_px, LW, LH, S, _xx, _yy

STEP = 0.2                    # km/s per frame (game design value)
F_ESC = 56                    # 56 * 0.2 = 11.2 km/s  (jackpot frame)
F_ORB = 39                    # 7.8 km/s
F_TOP = 63                    # 12.6 km/s
F_RW = 84                     # rewind starts
N = 105
DUR = N / FPS
RX, RY = 90, 62               # rocket position (low-res)

ROCKET = [
    "....k....",
    "...krk...",
    "..krrrk..",
    "..krrrk..",
    ".kwwwwwk.",
    ".kwwkwwk.",
    ".kwkHkwk.",
    ".kwwkwwk.",
    ".kwwwwwk.",
    ".kwwwwwk.",
    ".ksssssk.",
    "krkwwwkrk",
    "krkwwwkrk",
    "krrkkkrrk",
    "kk.kkk.kk",
]
_RSPR = np.repeat(np.repeat(np.array([list(r) for r in ROCKET]), 2, 0), 2, 1)   # 18x30

_r = random.Random(11)
STREAK = [(_r.randrange(LW), _r.random() * LH, _r.choice([1, 1, 2])) for _ in range(46)]
CONF = PX.CONF


def speed(f):
    if f <= F_TOP:
        return STEP * f
    if f <= F_RW:
        return STEP * F_TOP
    return STEP * F_TOP * (1 - sss(cl((f - F_RW) / (N - 1 - F_RW))))


def dist(f):
    """distance from Earth's centre in Earth radii (visual)"""
    if f <= F_RW:
        u = min(f, F_RW) / F_ESC
        return 1 + 3.2 * u ** 1.7
    d_end = 1 + 3.2 * (F_RW / F_ESC) ** 1.7
    return lerp(d_end, 1.0, sss(cl((f - F_RW) / (N - 1 - F_RW))))


def flight(f):
    """cumulative star scroll"""
    return sum(speed(k) for k in range(f + 1)) * 2.4 if f <= F_RW else \
        sum(speed(k) for k in range(F_RW + 1)) * 2.4 * (1 - sss(cl((f - F_RW) / (N - 1 - F_RW))))


FLIGHT = [flight(f) for f in range(N)]


def scene(f, t):
    img = PX.BG.copy()
    v = speed(f)
    jackpot = f == F_ESC
    # speed streaks (stars rushing past)
    for (x, y0, w) in STREAK:
        y = int((y0 + FLIGHT[f]) % LH)
        ln = int(1 + v * (0.9 if f <= F_RW else 0.5))
        y1 = min(LH, y + ln)
        img[y:y1, x:x + w] = (150, 155, 215) if w == 1 else (210, 215, 255)
    for (x, y, ph) in PX.TWINK:
        if math.sin(t * 6 + ph * 20) > 0.2:
            img[y, x] = (255, 255, 255)
    # Earth drops away below the rocket
    D = dist(f)
    z = D ** -0.6
    er = 44 * z
    ecx, ecy = RX, RY + 29 + er + 44 * (D - 1) * z
    sphere_px(img, ecx, ecy, er, 1.6 + 0.25 * math.sin(2 * math.pi * t / DUR), "earth")
    # low orbit ring (7.8 km/s) — lights up once passed
    ang = np.linspace(0, 2 * np.pi, 400)
    ro = er * 1.16
    xs = np.round(ecx + ro * np.cos(ang)).astype(int); ys = np.round(ecy + ro * 0.32 * np.sin(ang)).astype(int)
    front = np.sin(ang) > 0
    keep = ((xs + ys) % 2 == 0) & (xs >= 0) & (xs < LW) & (ys >= 0) & (ys < LH) & (front | (np.hypot(xs - ecx, ys - ecy) > er))
    lit = f >= F_ORB and f <= F_RW
    img[ys[keep], xs[keep]] = C['m'] if lit else C['R']
    # flame
    fl = 4 + v * 2.2 + (2 if f % 2 else 0)
    bx, by = RX, RY + 29
    if f <= F_RW:
        col_out, col_in = (C['m'], C['g']) if jackpot else (C['Y'], C['y'])
        tri_px(img, (bx - 5, by), (bx + 5, by), (bx, by + fl), col_out)
        tri_px(img, (bx - 3, by), (bx + 3, by), (bx, by + fl * 0.6), col_in)
        tri_px(img, (bx - 1.5, by), (bx + 1.5, by), (bx, by + fl * 0.3), C['w'])
    # rocket (slight shake grows with speed)
    sh = (1 if f % 2 else -1) if (v > 6 and f <= F_RW) else 0
    blit(img, _RSPR, RX - 9 + sh, RY - 1)
    if jackpot:   # escape burst
        disk_px(img, RX, RY + 14, 22, C['Q'], ring=1)
        disk_px(img, RX, RY + 14, 25, C['q'], ring=1)
        for k in range(8):
            a = k * math.pi / 4
            for s_ in range(28, 34):
                x, y = int(RX + math.cos(a) * s_), int(RY + 14 + math.sin(a) * s_)
                if 0 <= x < LW and 0 <= y < LH: img[y, x] = C['y']
    # Cosmo
    if jackpot:
        expr = "hero"
    elif F_ESC < f <= F_RW:
        expr = "shock"
    elif f >= 18 and f < F_ESC:
        expr = "worry"
    else:
        expr = "calm"
    bob = int(round(1.5 * math.sin(t * 5)))
    blit(img, SPR[expr], 3, 66 + bob - (3 if jackpot else 0))
    if jackpot:
        for (x, y, ck) in CONF:
            img[y:y + 2, x:x + 1] = C[ck]
    return img


def status(f, v):
    if f > F_RW:
        return "REWIND", "#9AA0C8"
    if f == F_ESC:
        return "PERFECT ESCAPE!", MINT
    if abs(v - 11.2) < 0.21:
        return "SO CLOSE!", GOLD
    if v < 7.8 - 1e-6:
        return "TOO SLOW", RED
    if v < 11.2:
        return "ORBIT ONLY", GOLD
    return "TOO FAST", RED


def ui(c, f):
    v = speed(f)
    if f > F_RW and abs(round(v, 1) - 11.2) < 0.05:
        v = 11.1                                       # never fake the jackpot number during rewind
    st, sc = status(f, v)
    perfect = f == F_ESC
    shadow_text(c, "PAUSE AT EXACTLY 11.2 km/s", W / 2, 318,
                font(TF_BLACK, fit_size("PAUSE AT EXACTLY 11.2 km/s", TF_BLACK, 68, 980)), WHITE, 1)
    shadow_text(c, "Earth's escape speed · ONE FRAME ONLY", W / 2, 372, font(TF_BOLD, 36), GOLD, 1)
    l, tp, r, b = 70, 1330, 1010, 1560
    if perfect:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.6, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9))
    rrect(c, l, tp, r, b, 30, P(MINT if perfect else "#43308A", stroke=5 if perfect else 4))
    draw_text(c, "SPEED", l + 40, tp + 50, font(TF_SEMI, 27), P("#9AA0C8"), align="l", track=3)
    draw_text(c, st, l + 40, tp + 122, font(TF_BLACK, fit_size(st, TF_BLACK, 62, 480)), P(sc), align="l")
    draw_text(c, f"{v:.1f} km/s", r - 40, tp + 124, font(TF_NUM, 78), P(sc), align="r")
    bx0, bx1, by = l + 40, r - 40, tp + 172
    vmax = 14.0
    X = lambda q: lerp(bx0, bx1, q / vmax)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, bx1, by + 11), 11, 11),
                skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                    [skia.Point(bx0, 0), skia.Point(bx1, 0)],
                    [skia.Color4f(skia.Color(*[int(h[i:i + 2], 16) for i in (1, 3, 5)])).toColor() for h in
                     ("#FF4E4E", "#FF4E4E", "#FFD27A", "#7EF0C8", "#FF4E4E")],
                    [0, 0.45, 7.8 / vmax, 11.2 / vmax, 1])))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, X(v), by + 11), 11, 11), P(WHITE, 0.25))
    for q, lab, colr in ((7.8, "ORBIT ≈ 7.8", GOLD), (11.2, "ESCAPE 11.2", MINT)):
        c.drawLine(X(q), by - 22, X(q), by + 22, P(WHITE if q == 11.2 else colr, stroke=5 if q == 11.2 else 3))
        draw_text(c, lab, X(q), by + 46, font(TF_SEMI, 22), P(colr))
    draw_text(c, "0", bx0, by + 46, font(TF_SEMI, 22), P("#9AA0C8"), align="l")
    mx = X(v)
    c.drawCircle(mx, by, 21, P(WHITE)); c.drawCircle(mx, by, 21, P("#0A0820", stroke=6))
    draw_text(c, "@thespacecut  ·  escape challenge", W / 2, 1610, font(TF_SEMI, 24), P("#9AA0C8"), track=1)
    if perfect:
        rrect(c, 90, 960, 990, 1200, 34, P("#0A0820", 0.82))
        rrect(c, 90, 960, 990, 1200, 34, P(GOLD, stroke=6))
        f1 = font(TF_BLACK, fit_size("YOU ESCAPED EARTH!", TF_BLACK, 100, 860))
        draw_text(c, "YOU ESCAPED EARTH!", W / 2, 1082, f1, P("#05071A", 0.7, blur=8))
        draw_text(c, "YOU ESCAPED EARTH!", W / 2, 1076, f1, P(GOLD))
        draw_text(c, "Screenshot this & comment \"11.2\"", W / 2, 1150, font(TF_BOLD, 40), P(WHITE))
    if F_TOP < f <= F_RW:     # overshoot stamp
        k = back_out(cl((f - F_TOP - 1) / 5))
        c.save(); c.translate(W / 2, 1080); c.rotate(-6); c.scale(k, k)
        rrect(c, -400, -80, 400, 80, 22, P("#0A0820", 0.85))
        rrect(c, -400, -80, 400, 80, 22, P(RED, stroke=7))
        draw_text(c, "ESCAPED — BUT NOT EXACT", 0, -2, font(TF_BLACK, fit_size("ESCAPED — BUT NOT EXACT", TF_BLACK, 56, 720)), P(RED))
        draw_text(c, "TRY AGAIN", 0, 52, font(TF_BOLD, 34), P(WHITE))
        c.restore()


def render(c, t):
    f = int(round(t * FPS))
    img = scene(f, t)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    if F_ESC < f < F_ESC + 4:
        c.drawRect(skia.Rect.MakeWH(W, H), P(MINT, 0.35 * (1 - (f - F_ESC - 1) / 3)))
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    for k in range(0, F_TOP + 1, 2):
        A.beep(k / FPS, 500 + 15 * k, 0.03, g=0.06)
    A.rumble(0.0, F_RW / FPS, g=0.35, env=lambda u: np.minimum(1, u * 3) * (1 - u) ** 0.5)
    A.whoosh(0.0, F_TOP / FPS, g=0.25, lo=200, hi=3500)
    A.chime(F_ESC / FPS, 1318.5, g=0.14, dec=0.3)       # 'ding' exactly on 11.2
    A.thump((F_TOP + 1) / FPS, 0.6, 52, dec=0.5)
    A.sweep(F_RW / FPS, DUR, 2400, 500, g=0.07, saw=True)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
