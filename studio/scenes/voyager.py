"""B: You send "HI" to Voyager 1 — light-time counter. (Voyager 1 reached one light-day ~Nov 18 2026.)"""
import math, random, sys
import numpy as np
import skia
from flatkit import *

DUR = 15.0
C_KM = 299792.458
SEND = 0.75
STOPS = [  # name, light seconds, arrive t
    ("moon", 384400 / C_KM, 2.3),
    ("mars", 22.3 * 60, 4.4),
    ("neptune", 4.5e9 / C_KM, 6.5),
    ("voyager", 86400.0, 8.8),
]
HOLD = 0.7
REPLY_A, REPLY_B = 9.6, 11.3
RW_A, RW_B = 13.6, 14.55

RAMPS = [(SEND + 0.25, STOPS[0][2], math.log10(0.05), math.log10(STOPS[0][1]))]
for i in range(1, 4):
    RAMPS.append((STOPS[i - 1][2] + HOLD, STOPS[i][2], math.log10(STOPS[i - 1][1]), math.log10(STOPS[i][1])))


def tau(t):
    if t < SEND + 0.25:
        return 0.0
    for (a, b, l0, l1) in RAMPS:
        if a <= t < b:
            return 10 ** lerp(l0, l1, sss((t - a) / (b - a)))
    for (n, v, T) in STOPS:
        if T <= t < T + HOLD:
            return v
    if t < REPLY_A:
        return 86400.0
    if t < REPLY_B:
        return lerp(86400.0, 172800.0, sss(seg(t, REPLY_A, REPLY_B)))
    if t < RW_A:
        return 172800.0
    if t < RW_B:
        u = sss(seg(t, RW_A, RW_B))
        return 10 ** lerp(math.log10(172800.0), math.log10(0.05), u) if u < 1 else 0.0
    return 0.0


def fmt_lt(s):
    if s <= 0.05:
        return "0", "SECONDS", 0.0, 0
    if s < 10:
        return f"{s:.1f}", "SECONDS", s, 1
    if s < 60:
        return f"{int(s)}", "SECONDS", s, 0
    if s < 3600:
        m = s / 60
        return f"{int(m)}", ("MINUTE" if int(m) == 1 else "MINUTES"), m, 0
    h = s / 3600
    if h < 10:
        return f"{h:.1f}", "HOURS", h, 1
    return f"{int(round(h)) if abs(h - round(h)) < 0.02 else int(h)}", "HOURS", h, 0


def unit_age(t):
    u0 = fmt_lt(tau(t))[1]
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if fmt_lt(tau(tt))[1] != u0:
            return (k - 0.5) / 120
    return 9.0


def bump(t):
    best = 0.0
    for (a, b, _, _) in RAMPS:
        if a <= t <= b:
            best = max(best, math.sin(math.pi * (t - a) / (b - a)) ** 2)
    return best


def speed(t):
    s = 90.0 * ss(seg(t, SEND, SEND + 0.5)) + 2400 * bump(t)
    if REPLY_A <= t <= REPLY_B:
        s -= 900 * math.sin(math.pi * seg(t, REPLY_A, REPLY_B)) ** 2
    if RW_A <= t <= RW_B + 0.2:
        s -= 3000 * math.sin(math.pi * seg(t, RW_A, RW_B + 0.2)) ** 2
    return s


_DT = 1 / 600
_T = np.arange(0, DUR + 0.5, _DT)
_SC = np.cumsum([speed(x) * _DT for x in _T])


def scroll(t):
    return float(np.interp(t, _T, _SC))


# ---------------------------------------------------------------- drawing
STARS = Stars(seed=33)
HOOK = Hook('YOU SEND "HI"', "TO VOYAGER 1.")
BX, BY = 400, 1040          # bubble rest position


def obj_x(t, T, enter=1.0, hx=(800, 760), out=0.9):
    if t < T - enter:
        return None
    if t < T:
        return lerp(1450, hx[0], eout((t - (T - enter)) / enter))
    if t < T + HOLD:
        return lerp(hx[0], hx[1], (t - T) / HOLD)
    if t < T + HOLD + out:
        return lerp(hx[1], -560, ein((t - T - HOLD) / out))
    return None


def draw_mars(c, x, y, r):
    c.drawCircle(x, y, r * 1.15, P("#FF7A45", 0.15, blur=r * 0.15))
    c.drawCircle(x, y, r, P("#D9643A"))
    for (dx, dy, rr) in [(-0.3, -0.2, 0.25), (0.3, 0.3, 0.18), (0.1, -0.5, 0.12), (-0.45, 0.4, 0.1)]:
        c.drawCircle(x + dx * r, y + dy * r, rr * r, P("#B04A28"))
    c.drawOval(skia.Rect.MakeLTRB(x - r * 0.35, y - r * 0.98, x + r * 0.35, y - r * 0.78), P("#F4F6FF", 0.9))
    planet_shadow(c, x, y, r, dx=-1, a=0.3)


def draw_neptune(c, x, y, r):
    c.drawCircle(x, y, r * 1.15, P("#4C7DFF", 0.18, blur=r * 0.15))
    c.drawCircle(x, y, r, P("#3E66D8"))
    c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
    for yy, hh, cc in [(-0.35, 0.12, "#5A86F0"), (0.05, 0.18, "#3357C2"), (0.42, 0.1, "#5A86F0")]:
        c.drawRect(skia.Rect.MakeLTRB(x - r, y + yy * r - hh * r / 2, x + r, y + yy * r + hh * r / 2), P(cc))
    c.drawOval(skia.Rect.MakeLTRB(x - r * 0.1, y - r * 0.05, x + r * 0.32, y + r * 0.12), P("#1E2E86"))
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.3)
    c.drawCircle(x, y, r - 2, P("#9FC0FF", 0.5, stroke=4))


def draw_voyager(c, x, y, s, t, blink=0.0):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-8)
    # booms
    c.drawLine(-20, 30, -230, 150, P("#C9CFEA", 1, stroke=6))            # magnetometer boom
    for k in range(1, 8):
        bx, by = lerp(-20, -230, k / 8), lerp(30, 150, k / 8)
        c.drawLine(bx - 6, by - 10, bx + 6, by + 10, P("#9AA3D6", 0.8, stroke=2))
    c.drawLine(10, 40, 150, 140, P("#C9CFEA", 1, stroke=8))              # RTG boom
    for k in range(3):
        rrect(c, 110 + k * 22 - 12, 105 + k * 16 - 12, 110 + k * 22 + 12, 105 + k * 16 + 12, 5, P("#8C93C0"))
    c.drawLine(-10, 40, -110, 120, P("#C9CFEA", 1, stroke=6))            # science boom
    rrect(c, -140, 108, -96, 140, 6, P("#B9C0E6"))
    # bus (decagon)
    pth = skia.Path()
    for k in range(10):
        a = k * math.pi / 5
        (pth.moveTo if k == 0 else pth.lineTo)(46 * math.cos(a), 30 + 22 * math.sin(a))
    pth.close()
    c.drawPath(pth, P(GOLD)); c.drawPath(pth, P("#B98A3A", 1, stroke=3))
    # golden record
    c.drawCircle(18, 34, 11, P("#F6D88A")); c.drawCircle(18, 34, 4, P("#B98A3A"))
    # dish
    c.drawOval(skia.Rect.MakeLTRB(-120, -78, 120, 18), P("#F4F6FF"))
    c.drawOval(skia.Rect.MakeLTRB(-104, -66, 104, 6), P("#DDE2F6"))
    c.drawOval(skia.Rect.MakeLTRB(-120, -78, 120, 18), P("#9AA3D6", 1, stroke=4))
    c.drawLine(0, -30, 0, -96, P("#C9CFEA", 1, stroke=5))
    c.drawCircle(0, -100, 9, P("#C9CFEA"))
    if blink > 0:
        c.drawCircle(0, -100, 30, P(MINT, 0.7 * blink, blur=12))
        c.drawCircle(0, -100, 10, P(MINT, blink))
    c.restore()


def draw_dish(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(35)
    rrect(c, -10, 0, 10, 60, 5, P("#C9CFEA"))
    c.drawLine(-36, 66, 36, 66, P("#9AA3D6", 1, stroke=10))
    pth = skia.Path(); pth.addArc(skia.Rect.MakeLTRB(-70, -60, 70, 30), 0, 180)
    pth.close()
    c.save(); c.rotate(180); c.translate(0, 20)
    c.drawPath(pth, P("#F4F6FF")); c.drawPath(pth, P("#9AA3D6", 1, stroke=4))
    c.restore()
    c.drawLine(0, -20, 0, -60, P("#C9CFEA", 1, stroke=4)); c.drawCircle(0, -62, 7, P(MINT))
    c.restore()


def bubble_pos(t):
    """world-space position of the HI bubble"""
    sx, sy = 352, 790   # dish
    if t < SEND:
        return None
    if t < SEND + 0.45:
        u = eout(seg(t, SEND, SEND + 0.45))
        return lerp(sx, BX, u), lerp(sy, BY, u), u
    if t < STOPS[3][2] - 0.05:
        return BX, BY + 8 * math.sin(t * 5), 1.0
    if t < STOPS[3][2] + 0.25:   # flies into Voyager's dish
        vx = lerp(1450, 760, eout(seg(t, STOPS[3][2] - 1.0, STOPS[3][2])))
        u = ein(seg(t, STOPS[3][2] - 0.05, STOPS[3][2] + 0.25))
        return lerp(BX, vx - 30, u), lerp(BY, BY - 150, u), 1 - u
    return None


def reply_pos(t):
    if REPLY_A - 0.1 <= t < REPLY_A + 0.7:
        u = ein(seg(t, REPLY_A - 0.1, REPLY_A + 0.7))
        return lerp(730, -200, u), lerp(BY - 150, BY - 60, u), 1.0
    return None


def draw_bubble(c, x, y, a, text="HI", flip=False, t=0.0):
    if a <= 0.01:
        return
    # signal rings trailing behind
    for k in range(4):
        ph = (t * 1.6 + k / 4) % 1.0
        rr = 60 + ph * 140
        c.drawArc(skia.Rect.MakeLTRB(x - rr, y - rr, x + rr, y + rr), 150 if not flip else -30, 60, False,
                  P(MINT, a * 0.5 * (1 - ph), stroke=6))
    c.drawCircle(x, y, 95, P(MINT, 0.25 * a, blur=30))
    c.save(); c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    rrect(c, -86, -58, 86, 52, 40, P(WHITE, a))
    pth = skia.Path(); pth.moveTo(-50, 40); pth.lineTo(-74, 82); pth.lineTo(-18, 48); pth.close()
    c.drawPath(pth, P(WHITE, a))
    if flip:
        c.scale(-1, 1)
    draw_text(c, text, 0, 20, font(TF_BLACK, 58), P("#1E2457", a))
    c.restore()


def draw_world(c, t):
    bg_gradient(c)
    STARS.draw(c, t, scroll=scroll(t), speed=speed(t))
    v = max(bump(t), cl(-speed(t) / 3000))
    if v > 0.05:
        r2 = random.Random(3)
        for j in range(22):
            y = r2.uniform(700, 1500)
            L = r2.uniform(120, 340) * (0.6 + v)
            x = (r2.uniform(0, W + 600) - scroll(t) * r2.uniform(1.2, 2.2) * 0.5) % (W + 600) - 300
            c.drawLine(x, y, x + L, y, P(WHITE, 0.10 * v, stroke=3))
    # Earth + dish at start / after rewind
    ex = None
    if t < 2.0:
        ex = lerp(150, -480, ein(seg(t, SEND + 0.3, 1.9)))
    elif t >= RW_A + 0.15:
        ex = lerp(-480, 150, eout(seg(t, RW_A + 0.15, RW_B)))
    if ex is not None:
        draw_earth(c, ex, 1040, 300)
        draw_dish(c, ex + 202, 790 - 2, 1.0)
    for name, _, T in STOPS:
        if name == "voyager":
            continue
        x = obj_x(t, T)
        if x is None:
            continue
        if name == "moon":
            draw_moon(c, x, 960, 110)
        elif name == "mars":
            draw_mars(c, x, 960, 100)
        elif name == "neptune":
            draw_neptune(c, x, 960, 135)
    # Voyager stays after arrival, drifts on, then leaves on rewind
    T = STOPS[3][2]
    if T - 1.0 <= t < RW_A + 0.5:
        if t < T:
            vx = lerp(1450, 760, eout((t - (T - 1.0)) / 1.0))
        elif t < RW_A:
            vx = lerp(760, 730, seg(t, T, RW_A))
        else:
            vx = lerp(730, 1600, ein(seg(t, RW_A, RW_A + 0.5)))
        blink = bell(t, T + 0.1, T + 0.2, T + 0.5, T + 0.8) + bell(t, REPLY_A - 0.3, REPLY_A - 0.2, REPLY_A, REPLY_A + 0.2)
        draw_voyager(c, vx, BY + 10 * math.sin(t * 1.3), 1.25, t, blink)
    bp = bubble_pos(t)
    if bp:
        draw_bubble(c, bp[0], bp[1], bp[2], "HI", t=t)
    rp = reply_pos(t)
    if rp:
        draw_bubble(c, rp[0], rp[1], 1.0, "hi!", flip=True, t=t)
    # floor band for captions
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, W, H), lin_grad(0, 1520, 0, H, [("#1D1648", 0.0), ("#1D1648", 0.85), "#2A1F5C"]))


def fmt_km(km):
    if km < 1e6:
        return f"{int(round(km, -2)):,} KM"
    if km < 1e9:
        return f"{km / 1e6:,.0f} MILLION KM"
    return f"{km / 1e9:.1f} BILLION KM"


def draw_hud(c, t):
    ts = tau(t)
    s, unit, m, dec = fmt_lt(ts)
    moving = (any(a < t < b for (a, b, _, _) in RAMPS) or REPLY_A < t < REPLY_B or RW_A < t < RW_B)
    s2, u2, m2, _ = fmt_lt(tau(t + 1 / FPS))
    rate = abs(m2 - m) if u2 == unit else 0.0
    pop = 0.0
    for (_, _, T) in STOPS:
        if T - 0.02 <= t < T + 0.35:
            pop = math.sin(math.pi * seg(t, T - 0.02, T + 0.35)) * 0.12
    if REPLY_B - 0.02 <= t < REPLY_B + 0.35:
        pop = math.sin(math.pi * seg(t, REPLY_B - 0.02, REPLY_B + 0.35)) * 0.12
    slot_number(c, s, m, dec, W / 2, 470, 190, color=GOLD if pop > 0.05 else WHITE, rolling=moving, rate=rate, scale=1 + pop)
    unit_text(c, unit, W / 2, 540, unit_age(t))
    label = "ROUND TRIP" if REPLY_A - 0.1 <= t < RW_A + 0.3 else "AT THE SPEED OF LIGHT"
    draw_text(c, label, W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    if t < REPLY_A:
        km = ts * C_KM
    elif t < RW_A:
        km = 86400 * C_KM
    else:
        km = min(ts, 86400) * C_KM
    pill(c, "DISTANCE  " + fmt_km(km), W / 2, 640, accent=MINT, glyph=lambda cc, x, y, a: cc.drawCircle(x, y, 8, P(MINT)))


CAPS = [
    (2.25, 3.55, "THE MOON", "1.3 seconds. Basically instant.", WHITE, "moon"),
    (4.35, 5.65, "MARS", "Up to 22 minutes. No video calls.", WHITE, "mars"),
    (6.45, 7.75, "NEPTUNE", "4.2 hours. The last planet.", WHITE, "neptune"),
    (8.75, 10.3, "VOYAGER 1", "One light-day away. It crossed that line last month.", WHITE, "probe"),
    (10.35, 11.95, "ITS REPLY?", "Another 24 hours. 2 days for one \"hi\".", WHITE, "signal"),
    (12.0, 13.6, "49 YEARS", "That's how long Voyager took to get there.", GOLD, "clock"),
    (13.65, 15.0, None, "Light does it in a day.", MINT, "sun"),
]


def render(c, t):
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (STOPS[3][2], 8, 0.4), (12.0, 6, 0.35)])
    c.save(); c.translate(sx, sy)
    draw_world(c, t)
    c.restore()
    if RW_A <= t < RW_B:
        k = math.sin(math.pi * seg(t, RW_A, RW_B))
        for j in range(14):
            y = (j * 157 + t * 900) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 4), P(WHITE, 0.06 * k))
        draw_text(c, "◀◀", 70, 760, font(TF_BLACK, 44), P(WHITE, 0.7 * k), align="l")
    draw_hud(c, t)
    HOOK.draw(c, t)
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(110, 164.81, 220, 277.18, 329.63, 554.37), gain=0.10)
    A.thump(0.0, 0.75)
    for k in range(1, 5):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    A.beep(SEND, 1320, 0.07, 0.10); A.beep(SEND + 0.09, 1760, 0.09, 0.10)
    for (a, b, _, _) in RAMPS:
        A.whoosh(a, b, g=0.15, lo=350, hi=2600)
    notes = [659.25, 739.99, 880.0]
    for k, (_, _, T) in enumerate(STOPS[:3]):
        A.chime(T, notes[k], g=0.10)
    T = STOPS[3][2]
    A.thump(T, 0.5, 55)
    A.beep(T + 0.12, 1568, 0.08, 0.10); A.beep(T + 0.26, 2093, 0.12, 0.10)
    A.beep(REPLY_A - 0.15, 2093, 0.08, 0.08); A.beep(REPLY_A - 0.02, 1568, 0.12, 0.08)
    A.whoosh(REPLY_A, REPLY_B, g=0.12, lo=250, hi=1800)
    A.chime(REPLY_B, 987.77, g=0.10)
    A.thump(12.0, 0.45, 48)
    A.sweep(RW_A, RW_B, 500, 2200, g=0.08, saw=True)
    A.chime(RW_B, 523.25, g=0.10, dec=1.0)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
