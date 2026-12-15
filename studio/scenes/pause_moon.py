"""Pause challenge #4 — land on the Moon at EXACTLY 0.0 m (Apollo 'Contact light').
Spec from Muse chat 2026-12-15: 15.0 m -> 0.0 m at 0.2 m/frame (success = frame 75, one frame),
overshoot crash + score card hold, rewind loop. Cosmo rides inside the lander window."""
import math, random, sys
import numpy as np
import cv2
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, sphere_px, disk_px, tri_px, LW, LH, S, _xx, _yy

STEP = 0.2
F_OK = 75                 # 15.0 m / 0.2  -> success frame (2.5 s)
F_PAD = 83                # footpads hit (+1.6 m)
F_TOP = 85                # counter stops at +2.0 m
F_RW = 111                # rewind starts
N = 130
DUR = N / FPS

TIP0, TIP1 = 1004.0, 1300.0          # probe-tip y (output px): first frame -> touchdown
HORIZON = 150                        # low-res row of the horizon
LCX = 540                            # lander centre x (output px)

# ------------------------------------------------------------------ palette for the lander
P2 = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in {
    'k': "#140F2E", 'a': "#D9DCE8", 'A': "#A3A8BE", 'b': "#6B6F85", 'f': "#FFD24A", 'F': "#E0A12E",
    'h': "#A8741E", 'n': "#3A3D52", 'N': "#22243A", 'L': "#4CC3FF", 'l': "#9AE6FF", 'x': "#5C6075",
}.items()}

SW, SH = 72, 56


def lander_base():
    g = np.full((SH, SW), '.', dtype='<U1')
    yy, xx = np.mgrid[0:SH, 0:SW]
    # legs (behind)
    def line(x0, y0, x1, y1, ch, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for t in np.linspace(0, 1, n):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for dx in range(w):
                xi, yi = int(round(x)) + dx, int(round(y))
                if 0 <= xi < SW and 0 <= yi < SH:
                    g[yi, xi] = ch
    line(16, 36, 4, 51, 'A', 2); line(55, 36, 67, 51, 'A', 2)
    line(20, 41, 6, 50, 'b'); line(51, 41, 65, 50, 'b')
    # descent stage (gold foil)
    g[(yy >= 29) & (yy <= 41) & (xx >= 13) & (xx <= 58)] = 'F'
    g[(yy >= 30) & (yy <= 40) & (xx >= 15) & (xx <= 56) & ((xx // 4) % 2 == 0)] = 'f'
    g[(yy == 35) & (xx >= 13) & (xx <= 58)] = 'h'
    # engine bell
    for y in range(42, 47):
        w = 4 + (y - 42)
        g[y, 36 - w:36 + w] = 'n'
    # front leg + ladder
    line(36, 41, 36, 51, 'A', 1); line(35, 41, 35, 51, 'b', 1)
    # footpads
    for fx in (5, 36, 67):
        g[(yy >= 51) & (yy <= 53) & (np.abs(xx - fx) <= 4)] = 'a'
        g[(yy == 53) & (np.abs(xx - fx) <= 4)] = 'A'
    # ascent stage (silver, faceted)
    poly = np.array([[20, 13], [26, 4], [46, 4], [52, 13], [52, 29], [20, 29]], np.int32)
    m = np.zeros((SH, SW), np.uint8); cv2.fillPoly(m, [poly], 1)
    g[m > 0] = 'a'
    g[(m > 0) & (xx > 42)] = 'A'
    g[(m > 0) & (yy >= 25)] = 'A'
    # antenna + dish
    line(46, 4, 50, 0, 'A'); g[0:2, 49:53] = 'a'
    line(26, 4, 24, 1, 'A')
    # window frame
    d = np.hypot(xx + 0.5 - 36, yy + 0.5 - 16)
    g[(d <= 12.6) & (d > 11)] = 'N'
    # contact light lamp (off)
    g[6:8, 21:23] = 'x'
    # outline
    solid = g != '.'
    edge = np.zeros_like(solid)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= np.roll(np.roll(solid, dy, 0), dx, 1) & ~solid
    g[edge] = 'k'
    return g


BASE = lander_base()
_WIN = np.hypot(np.mgrid[0:SH, 0:SW][1] + 0.5 - 36, np.mgrid[0:SH, 0:SW][0] + 0.5 - 16) <= 11


def lander_rgba(expr, lamp=False):
    """RGBA low-res lander with Cosmo in the window."""
    out = np.zeros((SH, SW, 4), np.uint8)
    for ch, colr in P2.items():
        out[BASE == ch, :3] = colr
        out[BASE == ch, 3] = 255
    # window interior: helmet glass colour, then Cosmo crop
    out[_WIN, :3] = C['G']; out[_WIN, 3] = 255
    cat = SPR[expr]                       # 50 x 36 chars, helmet centre (19, 17)
    for y in range(SH):
        for x in range(SW):
            if not _WIN[y, x]:
                continue
            cy, cx = y - 16 + 17, x - 36 + 19
            if 0 <= cy < cat.shape[0] and 0 <= cx < cat.shape[1] and cat[cy, cx] in C:
                out[y, x, :3] = C[cat[cy, cx]]
    if expr == "hero":      # raised paw in the window
        for (y, x0, x1) in ((9, 43, 46), (10, 42, 47), (11, 42, 47), (12, 42, 47), (13, 43, 46), (14, 43, 46),
                            (15, 43, 46), (16, 43, 46)):
            out[y, x0:x1, :3] = C['o']; out[y, x0:x1, 3] = 255
            out[y, x0 - 1, :3] = C['k']; out[y, x1, :3] = C['k']
        out[8, 43:46, :3] = C['k']
        out[10, 43, :3] = C['p']; out[10, 45, :3] = C['p']
    if lamp:
        out[5:9, 20:24, :3] = P2['l']; out[6:8, 21:23, :3] = (255, 255, 255)
    return out


SPRITES = {(e, l): cv2.resize(lander_rgba(e, l), (SW * S, SH * S), interpolation=cv2.INTER_NEAREST)
           for e in ("calm", "worry", "shock", "hero") for l in (False, True)}

# ------------------------------------------------------------------ static background
_r = random.Random(4)


def make_bg():
    img = np.zeros((LH, LW, 3), np.uint8)
    for y in range(HORIZON):
        u = y / HORIZON
        img[y] = (np.array([5, 6, 26]) * (1 - u) + np.array([16, 18, 46]) * u).astype(np.uint8)
    for _ in range(70):
        x, y = _r.randrange(LW), _r.randrange(HORIZON - 4)
        img[y, x] = (200, 205, 255) if _r.random() < 0.7 else (255, 255, 255)
    # regolith
    for y in range(HORIZON, LH):
        u = (y - HORIZON) / (LH - HORIZON)
        img[y] = (np.array([150, 152, 166]) * (1 - u) + np.array([70, 72, 88]) * u).astype(np.uint8)
    img[HORIZON] = (196, 198, 212)
    img[HORIZON + 1] = (176, 178, 192)
    # distant hills
    for x in range(LW):
        h = int(3 + 2.5 * math.sin(x * 0.09) + 1.5 * math.sin(x * 0.23 + 1))
        img[HORIZON - h:HORIZON, x] = (120, 122, 138)
        img[HORIZON - h, x] = (160, 162, 178)
    # craters
    for (cx, cy, rx) in ((14, 176, 9), (118, 170, 7), (100, 200, 12), (26, 214, 8), (70, 226, 10), (122, 228, 6)):
        ry = rx * 0.32
        m = ((_xx + 0.5 - cx) / rx) ** 2 + ((_yy + 0.5 - cy) / ry) ** 2 <= 1
        img[m] = (96, 98, 114)
        m2 = ((_xx + 0.5 - cx) / rx) ** 2 + ((_yy + 0.5 - cy - ry * 0.35) / (ry * 0.75)) ** 2 <= 1
        img[m & ~m2] = (186, 188, 202)
    for _ in range(140):
        x, y = _r.randrange(LW), _r.randrange(HORIZON + 3, LH)
        img[y, x] = (126, 128, 142) if _r.random() < 0.5 else (170, 172, 186)
    sphere_px(img, 20, 98, 8, 1.2, "earth")
    return img


BG = make_bg()
DUST = [(_r.uniform(-1, 1), _r.uniform(0.2, 1.0), _r.random()) for _ in range(70)]


def tip_y(f):
    """probe-tip y in output px and tilt (deg)"""
    if f <= F_OK:
        return lerp(TIP0, TIP1, f / F_OK), 0.0
    if f <= F_RW:
        sink = min(f, F_PAD) - F_OK
        y = TIP1 + 8 * sink                     # probes crumple, footpads come down fast
        tilt = 6 * back_out(cl((f - F_PAD) / 6)) if f > F_PAD else 0.0
        return y, tilt
    u = sss(cl((f - F_RW) / (N - 1 - F_RW)))
    y_end = TIP1 + 8 * (F_PAD - F_OK)
    return lerp(y_end, TIP0, u), 6 * (1 - u)


GOFF0 = 100.0                        # ground starts this many px lower and rises into place


def goff(f):
    if f <= F_OK:
        return GOFF0 * (1 - f / F_OK)
    if f <= F_RW:
        return 0.0
    return GOFF0 * sss(cl((f - F_RW) / (N - 1 - F_RW)))


def alt(f):
    if f <= F_TOP:
        return 15.0 - STEP * f                  # negative = overshoot
    if f <= F_RW:
        return 15.0 - STEP * F_TOP
    u = sss(cl((f - F_RW) / (N - 1 - F_RW)))
    return lerp(0.2, 15.0, u)


def status(f):
    a = round(alt(f), 1)
    if f > F_RW and f < N - 4:
        return "REWIND", "#9AA0C8"
    if f == F_OK:
        return "CONTACT LIGHT!", MINT
    if a > 0.45:
        return "TOO EARLY", "#FF8A5C"
    if a > 0:
        return "SO CLOSE!", GOLD
    return "TOO LATE", RED


def scene(f, t):
    img = BG.copy()
    ty, tilt = tip_y(f)
    a = alt(f)
    tip_lr = ty / S
    # target ring on the ground (pulses at 3.0 m and 1.0 m)
    pulse = max(math.exp(-abs(f - 60) / 2.5), math.exp(-abs(f - 70) / 2.5)) if f <= F_OK else 0
    rx, ry = 24 + 4 * pulse, 4.2 + 0.8 * pulse
    gy = TIP1 / S + 1
    d = ((_xx + 0.5 - LCX / S) / rx) ** 2 + ((_yy + 0.5 - gy) / ry) ** 2
    ring = (d <= 1) & (d >= 0.72) & (((_xx + _yy) % 2 == 0) | (pulse > 0.3))
    img[ring] = C['m'] if (pulse > 0.3 or f == F_OK) else (212, 170, 80)
    # shadow grows as the lander nears the ground
    if f <= F_RW or f > F_RW:
        near = cl(1 - (ty - TIP1) / (TIP0 - TIP1)) if ty < TIP1 else 1.0
        sr = 10 + 18 * near
        sh = ((_xx + 0.5 - LCX / S) / sr) ** 2 + ((_yy + 0.5 - gy - 1) / (2.2 + 1.5 * near)) ** 2 <= 1
        img[sh] = (img[sh] * (0.82 - 0.3 * near)).astype(np.uint8)
    # dust kicked up when low (or by the crash)
    blow = cl((5.0 - a) / 5.0) if f <= F_OK else (1.0 if f <= F_PAD + 10 else cl(1 - (f - F_PAD - 10) / 14))
    if f > F_RW:
        blow = 0
    if blow > 0.02:
        for (dx, sp, ph) in DUST:
            k = (t * 1.7 * sp + ph) % 1.0
            x = LCX / S + dx * (6 + 40 * k)
            y = gy - 1 - 7 * k * (1 - k) * 4 * sp * blow
            if _r.random() < blow and 0 <= x < LW and 0 <= y < LH:
                img[int(y), int(x)] = (214, 214, 226) if k < 0.5 else (170, 170, 186)
    # flag + pawprint only on the success frame
    if f == F_OK:
        fx, fy = 24, int(gy) + 3
        img[fy - 34:fy, fx:fx + 2] = (236, 236, 246)
        img[fy - 34:fy - 20, fx + 2:fx + 22] = C['r']
        img[fy - 31:fy - 23, fx + 5:fx + 11] = (255, 255, 255)
        img[fy - 34, fx + 2:fx + 22] = (255, 120, 120)
        for (px, py) in ((18, 178), (21, 180)):
            disk_px(img, px, py, 1.6, (96, 98, 114))
            for o in (-2, 0, 2):
                img[py - 3, px + o] = (96, 98, 114)
    return img, ty, tilt


def compose(f, t):
    img, ty, tilt = scene(f, t)
    out = np.repeat(np.repeat(img, S, 0), S, 1)
    off = int(round(goff(f)))
    if off > 0:
        cut = (HORIZON - 9) * S
        out[cut + off:] = out[cut:H - off].copy()
        out[cut:cut + off] = (16, 18, 46)
    if f == F_OK:
        expr = "hero"
    elif F_OK < f <= F_RW:
        expr = "shock"
    elif 46 <= f < F_OK:
        expr = "worry"
    else:
        expr = "calm"
    spr = SPRITES[(expr, f == F_OK)].copy()
    # flame (behind legs) while descending
    if f < F_OK or f > F_RW + 4:
        fl = 7 + 3 * (f % 2) + int(2 * math.sin(f * 1.7))
        flame = np.zeros((SH, SW, 4), np.uint8)
        tmp = np.zeros((SH, SW, 3), np.uint8)
        for (w, ln, colr) in ((5, fl, C['Y']), (3, fl * 0.65, C['y']), (1.5, fl * 0.35, C['w'])):
            pts = np.array([[36 - w, 47], [36 + w, 47], [36, 47 + ln]], np.float32)
            m = np.zeros((SH, SW), np.uint8)
            cv2.fillConvexPoly(m, np.round(pts).astype(np.int32), 1)
            tmp[m > 0] = colr; flame[m > 0, 3] = 255
        flame[..., :3] = tmp
        big = cv2.resize(flame, (SW * S, SH * S), interpolation=cv2.INTER_NEAREST)
        under = spr[..., 3] == 0
        spr[under] = big[under]
    # probes: from footpads down to the tip (crumpled when below ground)
    probe_len = 7 * S
    pad_bottom = 54 * S
    y_top = int(round(ty - (pad_bottom + probe_len)))      # sprite top in output px
    ground = TIP1 + goff(f)
    for px in (5, 36, 67):
        x0 = px * S - 3
        y0 = pad_bottom
        avail = int(min(probe_len, max(0, ground - (y_top + pad_bottom))))
        if avail > 0 and y0 + avail <= spr.shape[0] + probe_len:
            pass
    canvas = np.zeros((SH * S + probe_len, SW * S, 4), np.uint8)
    canvas[:SH * S] = spr
    for px in (5, 36, 67):
        x0 = px * S - 3
        avail = int(min(probe_len, max(0, ground - (y_top + pad_bottom))))
        if avail > 0:
            canvas[pad_bottom:pad_bottom + avail, x0:x0 + 6, :3] = (200, 204, 220)
            canvas[pad_bottom:pad_bottom + avail, x0:x0 + 6, 3] = 255
            canvas[pad_bottom:pad_bottom + avail, x0 + 4:x0 + 6, :3] = (120, 124, 140)
    if tilt:
        M = cv2.getRotationMatrix2D((SW * S * 0.92, SH * S), tilt, 1.0)
        canvas = cv2.warpAffine(canvas, M, (canvas.shape[1], canvas.shape[0]), flags=cv2.INTER_NEAREST)
    x0 = LCX - SW * S // 2
    ys, ye = max(0, y_top), min(H, y_top + canvas.shape[0])
    if ye > ys:
        part = canvas[ys - y_top:ye - y_top]
        al = part[..., 3:4] > 0
        region = out[ys:ye, x0:x0 + SW * S]
        out[ys:ye, x0:x0 + SW * S] = np.where(al, part[..., :3], region)
    if f == F_OK:   # confetti
        for (x, y, ck) in PX.CONF:
            out[y * S:(y + 2) * S, x * S:(x + 1) * S] = C[ck]
    return out


def ui(c, f):
    a = alt(f)
    st, sc = status(f)
    ok = f == F_OK
    # title
    f2 = font(TF_BLACK, fit_size("PAUSE AT EXACTLY 0.0 m", TF_BLACK, 80, 960))
    w1 = f2.measureText("PAUSE AT EXACTLY "); w2 = f2.measureText("0.0 m")
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, "PAUSE AT EXACTLY ", x + w1 / 2, 250, f2, WHITE, 1)
    shadow_text(c, "0.0 m", x + w1 + w2 / 2, 250, f2, GOLD, 1)
    draw_text(c, "ONE FRAME ONLY", W / 2, 306, font(TF_BOLD, 36), P("#C9CCE8"), track=4)
    # big altitude counter
    if f > F_RW:
        num = f"{a:.1f} m"
    elif a < -1e-6 or (F_OK < f):
        num = f"+{-a:.1f} m"
    else:
        num = f"{max(a, 0):.1f} m"
    fn = font(TF_NUM, 150)
    draw_text(c, num, W / 2 + 4, 476, fn, P("#05071A", 0.7, blur=8))
    draw_text(c, num, W / 2, 470, fn, P(sc if (f >= 60 and f < N - 4) or ok else WHITE))
    # status / score card over the ground
    l, r = 120, 960
    if ok:
        tp, b = 1330, 1478
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 14, tp - 14, r + 14, b + 14), 40, 40), P(MINT, 0.55, blur=22))
        rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9)); rrect(c, l, tp, r, b, 30, P(MINT, stroke=6))
        draw_text(c, "CONTACT LIGHT!", W / 2, tp + 82, font(TF_BLACK, 78), P(MINT))
        draw_text(c, "Screenshot this & comment \"0.0 m\"", W / 2, tp + 128, font(TF_BOLD, 34), P(WHITE))
    elif F_TOP <= f <= F_RW:
        k = back_out(cl((f - F_TOP) / 5))
        c.save(); c.translate(W / 2, 1440); c.rotate(-4); c.scale(k, k)
        rrect(c, -420, -78, 420, 78, 24, P("#0A0820", 0.9)); rrect(c, -420, -78, 420, 78, 24, P(RED, stroke=7))
        draw_text(c, "TOO LATE  +2.0 m", 0, -8, font(TF_BLACK, 66), P(RED))
        draw_text(c, "BEAT MY LANDING · COMMENT YOUR ALTITUDE", 0, 46, font(TF_BOLD, 28), P(WHITE), track=1)
        c.restore()
        # share call-to-action in the empty sky while the fail card holds
        k2 = back_out(cl((f - F_TOP + 1) / 4))           # pops in together with the fail card
        if k2 > 0:
            c.save(); c.translate(W / 2, 640); c.scale(k2, k2)
            rrect(c, -400, -92, 400, 92, 30, P("#0A0820", 0.88)); rrect(c, -400, -92, 400, 92, 30, P(GOLD, stroke=6))
            draw_text(c, "SEND THIS TO A FRIEND", 0, -14, font(TF_BLACK, 60), P(GOLD))
            draw_text(c, "WHO WOULD CRASH IT", 0, 56, font(TF_BLACK, 52), P(WHITE))
            c.restore()
    else:
        tp, b = 1352, 1452
        rrect(c, 250, tp, 830, b, 50, P("#0A0820", 0.82)); rrect(c, 250, tp, 830, b, 50, P(sc, stroke=4))
        draw_text(c, st, W / 2, tp + 68, font(TF_BLACK, fit_size(st, TF_BLACK, 58, 520)), P(sc))
    if not ok and not (F_TOP <= f <= F_RW):
        draw_text(c, "MOON GRAVITY 1.62 m/s²", W / 2, 1500, font(TF_SEMI, 24), P("#C9CCE0", 0.8), track=2)


def render(c, t):
    f = int(round(t * FPS))
    out = compose(f, t)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = out; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.rumble(0.0, (F_OK + 1) / FPS, g=0.35, env=lambda u: 0.7 + 0.3 * u)
    for k in range(0, F_OK, 5):                       # one beep per 1.0 m
        a = 15.0 - STEP * k
        A.beep(k / FPS, 620 if a > 3.01 else 620 + 120 * (3.0 - a) * 2.2, 0.035, g=0.07)
    A.chime(F_OK / FPS, 1318.5, g=0.14, dec=0.35)     # ding only on the contact frame
    A.thump(F_PAD / FPS, 0.7, 48, dec=0.5)
    A.whoosh(F_PAD / FPS, F_PAD / FPS + 0.6, g=0.18, lo=300, hi=2500)
    A.sweep(F_RW / FPS, DUR, 2200, 500, g=0.07, saw=True)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
