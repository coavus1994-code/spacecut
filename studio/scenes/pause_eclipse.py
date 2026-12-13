"""Pause challenge #3 — pause at TOTAL ECLIPSE (exactly 100 % of the Sun covered).
The Moon slides across the Sun at a constant pixel speed; only ONE frame is 100 % (jackpot: corona + stars).
Day sky darkens with coverage, Cosmo wears eclipse glasses (off only during totality — NASA safety rule).
Loop: Moon exits left, sky is day again, next frame the Moon enters from the right."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, disk_px, tri_px, LW, LH, S, _xx, _yy

SX, SY, SRAD = 72, 92, 28          # Sun (low-res px)
MRAD = 29                          # Moon looks ~3.6 % bigger -> a total eclipse is possible
STEP = 1.25                        # Moon speed, px per frame (constant through the measured part)
F_TOT = 48                         # dx == 0 -> 100 % (one frame only: |dx| must be <= MRAD-SRAD = 1)
F_OFF = 94                         # coverage back to 0 -> Moon speeds off screen
F_NEXT = 100                       # Moon gone; the next Moon glides in from the right (seamless loop)
N = 108
DUR = N / FPS
GROUND = 158


def moon_dx(f):
    if f <= F_OFF:
        return STEP * (F_TOT - f)
    if f < F_NEXT:                                   # exit: speeds up and leaves on the left
        u = (f - F_OFF) / (F_NEXT - F_OFF)
        return STEP * (F_TOT - F_OFF) - (STEP * (F_NEXT - F_OFF) * u + 40 * u * u)
    u = (f - F_NEXT) / (N - F_NEXT)                  # next Moon: enters from off-screen right,
    return STEP * F_TOT + 10 * (1 - u) + 30 * (1 - u) ** 2   # slows to exactly the frame-0 position and speed


def coverage(d, R=SRAD, r=MRAD):
    """fraction of the Sun's disk area hidden by the Moon (exact circle overlap)"""
    d = abs(d)
    if d >= R + r:
        return 0.0
    if d <= r - R:
        return 1.0
    a1 = R * R * math.acos(cl((d * d + R * R - r * r) / (2 * d * R), -1, 1))
    a2 = r * r * math.acos(cl((d * d + r * r - R * R) / (2 * d * r), -1, 1))
    a3 = 0.5 * math.sqrt(max(0.0, (-d + r + R) * (d + r - R) * (d - r + R) * (d + r + R)))
    return (a1 + a2 - a3) / (math.pi * R * R)


COV = [coverage(moon_dx(f)) for f in range(N)]
assert COV[F_TOT] == 1.0 and COV[F_TOT - 1] < 1.0 and COV[F_TOT + 1] < 1.0


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


DAY = [hexrgb(h) for h in ("#2A5CC0", "#3870D4", "#4A88E4", "#62A0EE", "#8CC0F6")]
NIGHT = [hexrgb(h) for h in ("#0A0820", "#110D33", "#1A1446", "#2E1C5E", "#8A4A78")]   # 360° sunset glow at horizon
EDGES = [0, 62, 104, 132, 148, GROUND + 6]
G_DAY = [hexrgb("#3FA45E"), hexrgb("#2C7C47"), hexrgb("#1F5E37"), hexrgb("#16452A")]
G_NIGHT = [hexrgb("#16173A"), hexrgb("#100F2C"), hexrgb("#0B0A20"), hexrgb("#07061A")]


def darkness(f):
    if f == F_TOT:
        return 1.0
    c = COV[f]
    return 0.82 * c ** 3.2 + (0.12 if c > 0.985 else 0.0)


def q(x, steps=10):                      # quantised blend keeps flat pixel-art bands
    return round(x * steps) / steps


_r = random.Random(21)
STARS = [(_r.randrange(LW), _r.randrange(48, 150), _r.random()) for _ in range(46)]
CLOUDS = [(18, 66, 0.0), (104, 120, 0.5), (60, 140, 0.25)]
HILL = np.array([GROUND + 2.5 * math.sin(x * 0.07 + 1) + 1.6 * math.sin(x * 0.23) for x in range(LW)])


def sky(f, t):
    d = q(darkness(f))
    img = np.zeros((LH, LW, 3), np.uint8)
    for k in range(5):
        colr = (DAY[k] * (1 - d) + NIGHT[k] * d).astype(np.uint8)
        img[EDGES[k]:EDGES[k + 1]] = colr
        if k > 0:
            prev = (DAY[k - 1] * (1 - d) + NIGHT[k - 1] * d).astype(np.uint8)
            y = EDGES[k]
            for dy in (0, 1):
                img[y + dy, np.arange(dy % 2, LW, 2)] = prev
    # stars come out as it darkens
    for (x, y, ph) in STARS:
        if d > 0.55 + 0.4 * ph:
            tw = math.sin(t * 7 + ph * 30) > -0.3
            img[y, x] = (255, 255, 255) if tw else (160, 165, 220)
    return img, d


def clouds(img, d, t):
    ca = 1 - q(d)
    if ca > 0.25:
        for (cx0, cy, ph) in CLOUDS:
            cx = cx0 + 7 * math.sin(2 * math.pi * t / DUR + ph * 6)      # gentle drift, seamless over the loop
            colr = (np.array([244, 246, 255]) * ca + DAY[2] * (1 - ca)).astype(np.uint8)
            sh = (np.array([200, 214, 245]) * ca + DAY[2] * (1 - ca)).astype(np.uint8)
            for (ox, oy, rr) in ((0, 0, 5), (6, -2, 6), (12, 0, 4.5)):
                disk_px(img, cx + ox, cy + oy, rr, colr)
            img[cy + 3:cy + 5, max(0, int(cx - 4)):max(0, min(LW, int(cx + 16)))] = sh


def sun_moon(img, f, d):
    dx = moon_dx(f)
    mx = SX + dx
    rs = np.hypot(_xx + 0.5 - SX, _yy + 0.5 - SY)
    rm = np.hypot(_xx + 0.5 - mx, _yy + 0.5 - SY)
    jackpot = f == F_TOT
    near = abs(f - F_TOT) <= 1
    # --- corona (only when the bright face is (almost) gone)
    if jackpot or near:
        th = np.arctan2(_yy + 0.5 - SY, _xx + 0.5 - SX)
        streak = 0.5 + 0.5 * np.abs(np.sin(2 * th + 0.4)) ** 3 + 0.14 * np.sin(7 * th) + 0.06 * np.sin(17 * th + 1)
        reach = SRAD + 3 + 13 * streak * (1.0 if jackpot else 0.45)
        o = rs - SRAD
        img[(rs > SRAD) & (rs <= reach) & (((_xx + _yy) % 2) == 0)] = (150, 160, 215)
        img[(rs > SRAD) & (rs <= SRAD + (reach - SRAD) * 0.62)] = (206, 216, 248)
        img[(rs > SRAD) & (rs <= SRAD + (reach - SRAD) * 0.3)] = (255, 255, 255)
        if jackpot:      # pink prominences on the limb
            for a in (0.5, 2.4, 4.1):
                px_, py_ = SX + (SRAD + 2) * math.cos(a), SY + (SRAD + 2) * math.sin(a)
                disk_px(img, px_, py_, 2.3, (255, 110, 150))
                disk_px(img, px_ + 2 * math.cos(a), py_ + 2 * math.sin(a), 1.3, (255, 150, 180))
    # --- sun glow + rays (fade as it is covered)
    glow = (1 - COV[f]) ** 0.7
    if glow > 0.05 and not near:
        halo = (rs > SRAD) & (rs <= SRAD + 3 + 3 * glow)
        img[halo & (((_xx + _yy) % 2) == 0)] = (255, 236, 160)
        for k in range(12):
            a = k * math.pi / 6 + 0.26
            for s_ in range(int(SRAD + 6), int(SRAD + 6 + 9 * glow)):
                x, y = int(SX + math.cos(a) * s_), int(SY + math.sin(a) * s_)
                if 0 <= x < LW and 0 <= y < LH: img[y, x] = (255, 224, 120)
    # --- sun disk
    sun = rs <= SRAD
    img[sun] = C['Y']
    img[rs <= SRAD - 2] = C['y']
    img[(rs <= SRAD * 0.55) & (np.hypot(_xx + 0.5 - (SX - 7), _yy + 0.5 - (SY - 7)) < SRAD * 0.45)] = (255, 246, 196)
    # --- moon (new-moon silhouette)
    moon = rm <= MRAD
    img[moon] = (24, 20, 56)
    img[moon & (rm > MRAD - 1)] = (40, 34, 86) if d < 0.5 else (14, 11, 34)
    for (ox, oy, rr) in ((-9, -6, 4), (7, 5, 5), (-2, 12, 3), (11, -10, 2.5)):
        img[np.hypot(_xx + 0.5 - (mx + ox), _yy + 0.5 - (SY + oy)) <= rr] = (31, 26, 68)
    # --- diamond ring: the last/first bead of sunlight right next to totality
    if near and not jackpot:
        bead = sun & ~moon
        ys, xs = np.nonzero(bead)
        if len(xs):
            bx, by = xs.mean(), ys.mean()
            img[bead] = (255, 255, 255)
            for (ddx, ddy, ln) in ((1, 0, 11), (-1, 0, 11), (0, 1, 8), (0, -1, 8), (1, 1, 4), (1, -1, 4), (-1, 1, 4), (-1, -1, 4)):
                for s_ in range(1, ln):
                    x, y = int(bx + ddx * s_), int(by + ddy * s_)
                    if 0 <= x < LW and 0 <= y < LH: img[y, x] = (255, 255, 255) if s_ < ln * 0.5 else (255, 230, 150)
            disk_px(img, bx, by, 2.2, (255, 255, 255))


def pixel_bloom(img, f):
    """diamond-ring glare drawn as dithered pixel rings (no smooth gradients)"""
    if not (F_TOT - 1 <= f <= F_TOT + 3) or f == F_TOT:
        return
    k = {F_TOT - 1: 0.6, F_TOT + 1: 1.0, F_TOT + 2: 0.6, F_TOT + 3: 0.3}[f]
    bx = SX + (SRAD - 1) * (1 if f > F_TOT else -1)
    d = np.hypot(_xx + 0.5 - bx, _yy + 0.5 - SY)
    r1, r2 = 4 + 5 * k, 7 + 10 * k
    img[(d <= r1) & (((_xx + _yy) % 2) == 0)] = (255, 255, 255)
    img[(d > r1) & (d <= r2) & ((_xx % 2) == 0) & ((_yy % 2) == 0)] = (255, 244, 200)
    disk_px(img, bx, SY, 1.5 + 1.5 * k, (255, 255, 255))


_g = random.Random(5)
TUFTS = [(_g.randrange(2, LW - 3), _g.randrange(GROUND + 8, 226), _g.random()) for _ in range(34)]


def telescope(img, d):
    """little pixel telescope on a tripod, aimed at the Sun (solar filter cap = gold)"""
    bx, by = 116, GROUND - 13
    ang = math.atan2(SY - by, SX - bx)
    ux, uy = math.cos(ang), math.sin(ang)
    for s_ in np.arange(-6, 9, 0.5):
        for w in np.arange(-2, 2.5, 0.5):
            x, y = int(bx + ux * s_ - uy * w), int(by + uy * s_ + ux * w)
            if 0 <= x < LW and 0 <= y < LH:
                img[y, x] = C['k'] if abs(w) > 1.5 else (C['w'] if w < 0 else C['s'])
    tx, ty = int(bx + ux * 9), int(by + uy * 9)
    img[ty - 2:ty + 3, tx - 1:tx + 2] = C['Y']
    for (lx, ly) in ((-7, 0), (6, 0), (0, 1)):
        for k in range(14):
            x, y = int(bx + lx * k / 13), int(by + 1 + k)
            if 0 <= x < LW and 0 <= y < LH: img[y, x] = C['S'] if lx else C['D']
    sh = (_yy >= GROUND - 1) & (_yy <= GROUND + 1) & (np.abs(_xx + 0.5 - bx) <= 9)
    img[sh] = (np.array(img[GROUND + 3, 2]) * 0.6).astype(np.uint8)


def ground(img, d):
    dd = q(d)
    for k, (y0, y1) in enumerate(((0, 2), (2, 5), (5, 16), (16, 99))):
        colr = (G_DAY[k] * (1 - dd) + G_NIGHT[k] * dd).astype(np.uint8)
        m = (_yy >= HILL[None, :] + y0) & (_yy < HILL[None, :] + y1)
        img[m] = colr
    # grass tufts, flowers and pebbles so the lower ground isn't a flat slab
    lite = (G_DAY[0] * (1 - dd) + G_NIGHT[0] * dd).astype(np.uint8)
    for (x, y, ph) in TUFTS:
        if ph < 0.6:
            img[y, x] = lite; img[y - 1, x - 1] = lite; img[y - 1, x + 1] = lite; img[y - 2, x] = lite
        elif ph < 0.8:
            img[y - 1, x] = (np.array([255, 210, 122]) * (1 - dd) + np.array([90, 80, 120]) * dd).astype(np.uint8)
            img[y, x] = lite
        else:
            img[y, x:x + 2] = (np.array([120, 130, 150]) * (1 - dd) + np.array([40, 40, 70]) * dd).astype(np.uint8)


def with_glasses(spr):
    g = spr.copy()
    for (c0, c1) in ((11, 15), (22, 26)):
        g[17:21, c0:c1 + 1] = 'k'
        g[18, c0 + 1] = 'R'
    g[16, 10:28] = 'Y'
    g[17, 16:22] = 'Y'
    g[16:19, 10] = 'Y'; g[16:19, 27] = 'Y'
    return g


SPR_G = {e: with_glasses(SPR[e]) for e in ("calm", "worry", "shock")}


def scene(f, t):
    img, d = sky(f, t)
    sun_moon(img, f, d)
    pixel_bloom(img, f)
    clouds(img, d, t)
    ground(img, d)
    if f != F_TOT:                     # jackpot banner sits over it on that frame
        telescope(img, d)
    jackpot = f == F_TOT
    if jackpot:
        spr, lift = SPR["hero"], -3
    elif F_TOT < f <= F_TOT + 14:
        spr, lift = SPR_G["shock"], -2 if f <= F_TOT + 3 else 0
    elif COV[f] > 0.5 and f < F_TOT:
        spr, lift = SPR_G["worry"], 0
    else:
        spr, lift = SPR_G["calm"], 0
    bob = int(round(1.2 * math.sin(2 * math.pi * 3 * t / DUR)))
    x0, y0 = 4, GROUND - 47 + bob + lift
    # contact shadow on the ground
    sh = (_yy >= GROUND - 1) & (_yy <= GROUND + 1) & (np.abs(_xx + 0.5 - (x0 + 19)) <= 13 - abs(bob + lift))
    img[sh] = (np.array(img[GROUND, 2]) * 0.55).astype(np.uint8)
    blit(img, spr, x0, y0)
    if jackpot:
        for (x, y, ck) in PX.CONF:
            if y < 150: img[y:y + 2, x:x + 1] = C[ck]
    return img


def status(f):
    c = COV[f]
    if f == F_TOT:
        return "TOTALITY!", MINT
    if c >= 0.985:
        return ("SO CLOSE!" if f < F_TOT else "JUST MISSED!"), GOLD
    if f < F_TOT:
        return "TOO EARLY", RED
    return ("TOO LATE" if c > 0 else "TRY AGAIN"), (RED if c > 0 else "#9AA0C8")


def pct(f):
    if f == F_TOT:
        return "100%"
    v = min(99.9, math.floor(COV[f] * 1000) / 10)     # never show a fake 100 %
    return f"{v:.1f}%"


def ui(c, f):
    perfect = f == F_TOT
    st, sc = status(f)
    shadow_text(c, "PAUSE AT TOTAL ECLIPSE", W / 2, 318, font(TF_BLACK, fit_size("PAUSE AT TOTAL ECLIPSE", TF_BLACK, 74, 980)), WHITE, 1)
    fs2 = font(TF_BLACK, 46)
    draw_text(c, "Only ONE frame hits 100%", W / 2, 384, fs2, P("#05071A", 0.85, blur=6))
    draw_text(c, "Only ONE frame hits 100%", W / 2, 384, fs2, P("#05071A", stroke=8))
    draw_text(c, "Only ONE frame hits 100%", W / 2, 384, fs2, P(GOLD))
    l, tp, r, b = 60, 1330, 960, 1560
    if perfect:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.6, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9))
    rrect(c, l, tp, r, b, 30, P(MINT if perfect else "#43308A", stroke=5 if perfect else 4))
    draw_text(c, "SUN COVERED", l + 40, tp + 50, font(TF_SEMI, 27), P("#9AA0C8"), align="l", track=3)
    draw_text(c, st, l + 40, tp + 122, font(TF_BLACK, fit_size(st, TF_BLACK, 64, 500)), P(sc), align="l")
    draw_text(c, pct(f), r - 40, tp + 124, font(TF_NUM, 80), P(sc), align="r")
    bx0, bx1, by = l + 40, r - 40, tp + 172
    X = lambda v: lerp(bx0, bx1, v)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, bx1, by + 11), 11, 11),
                skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                    [skia.Point(bx0, 0), skia.Point(bx1, 0)],
                    [skia.Color(*[int(h[i:i + 2], 16) for i in (1, 3, 5)]) for h in ("#FF4E4E", "#FF4E4E", "#FFD27A", "#7EF0C8")],
                    [0, 0.6, 0.93, 1.0])))
    cv = 1.0 if perfect else min(0.999, COV[f])
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, max(bx0 + 22, X(cv)), by + 11), 11, 11), P(WHITE, 0.25))
    c.drawLine(X(1.0) - 2, by - 22, X(1.0) - 2, by + 22, P(WHITE, stroke=5))
    draw_text(c, "0%", bx0, by + 46, font(TF_SEMI, 22), P("#9AA0C8"), align="l")
    draw_text(c, "50%", X(0.5), by + 46, font(TF_SEMI, 22), P("#9AA0C8"))
    draw_text(c, "TOTAL 100%", bx1, by + 46, font(TF_SEMI, 22), P(MINT), align="r")
    mx = X(cv)
    c.drawCircle(mx, by, 21, P(WHITE)); c.drawCircle(mx, by, 21, P("#0A0820", stroke=6))
    draw_text(c, "@thespacecut  ·  eclipse challenge", (l + r) / 2, 1610, font(TF_SEMI, 24), P("#9AA0C8"), track=1)
    if perfect:
        l2, t2, r2, b2 = 330, 1110, 950, 1300
        cx2 = (l2 + r2) / 2
        rrect(c, l2, t2, r2, b2, 30, P("#0A0820", 1.0))
        rrect(c, l2, t2, r2, b2, 30, P(GOLD, stroke=6))
        f1 = font(TF_BLACK, fit_size("YOU SAW TOTALITY!", TF_BLACK, 90, 560))
        draw_text(c, "YOU SAW TOTALITY!", cx2, 1204, f1, P("#05071A", 0.7, blur=8))
        draw_text(c, "YOU SAW TOTALITY!", cx2, 1198, f1, P(GOLD))
        draw_text(c, "Screenshot & comment \"100%\"", cx2, 1262, font(TF_BOLD, fit_size("Screenshot & comment \"100%\"", TF_BOLD, 38, 540)), P(WHITE))


def render(c, t):
    f = int(round(t * FPS))
    img = scene(f, t)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(110, 164.81, 220, 329.63, 440, 659.25), gain=0.05)
    T = F_TOT / FPS
    for k in range(3, F_TOT, 3):        # ticks speed up their pitch as the light goes
        A.tick(k / FPS, g=0.08 + 0.10 * COV[k], f=1800 + 900 * COV[k])
    A.sweep(0.0, T + 0.05, 70, 140, g=0.16)            # low drone rising toward totality
    A.whoosh(0.0, T, g=0.18, lo=200, hi=1800)
    A.chime(T, 1318.5, g=0.14, dec=0.4)                # 'ding' exactly on the 100 % frame
    A.chime(T, 1975.5, g=0.07, dec=0.5)
    A.chime(T + 1 / FPS, 2637.0, g=0.08, dec=0.25)     # diamond-ring sparkle
    A.thump(T + 1 / FPS, 0.5, 48, dec=0.5)
    A.whoosh(F_OFF / FPS - 0.1, F_NEXT / FPS + 0.1, g=0.3, lo=500, hi=4000)
    A.whoosh(F_NEXT / FPS, DUR, g=0.18, lo=300, hi=2500)
    for k in range(F_TOT + 6, F_OFF, 4):
        A.tick(k / FPS, g=0.05 + 0.06 * COV[k], f=1500 + 700 * COV[k])
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
