"""A: What if the Moon fell to Earth?  (radial free fall from 384,400 km, Earth+Moon point masses)"""
import math, random, sys
import skia
from flatkit import *
import walk2
walk2.ramp_bump = lambda t: (0.0, 0)   # standing astronaut: no walk-lean from the other video's timeline
draw_astronaut = walk2.draw_astronaut

DUR = 15.0
HOR = 1330
# ---- physics
GM = 3.986004e14 * 1.0123
R0 = 3.844e8
RC = 6.371e6 + 1.737e6
TT = math.pi * math.sqrt(R0 ** 3 / (8 * GM))


def t_of_r(r):
    eta = math.acos(2 * r / R0 - 1)
    return TT / math.pi * (eta + math.sin(eta))


T_IMPACT = t_of_r(RC)   # seconds (≈4.817 d)


def r_of_t(ts):
    if ts <= 0:
        return R0
    if ts >= T_IMPACT:
        return RC
    lo, hi = 0.0, math.pi
    for _ in range(60):
        mid = (lo + hi) / 2
        if TT / math.pi * (mid + math.sin(mid)) < ts:
            lo = mid
        else:
            hi = mid
    return R0 / 2 * (1 + math.cos(lo))


DAY = 86400.0
KEYS = [(0.9, 0.0), (2.5, 3.0 * DAY), (3.9, t_of_r(R0 / 2)), (5.6, t_of_r(R0 / 5)), (7.3, t_of_r(R0 / 10)),
        (9.0, t_of_r(R0 / 20.8)), (10.6, T_IMPACT)]
KHOLD = 0.5
T_HIT = 10.6
RW_A, RW_B = 12.0, 14.45


def tau(t):
    """elapsed real seconds since the Moon stopped"""
    if t < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b, vb = KEYS[k]
        va = KEYS[k - 1][1]
        if t < a:
            return va
        if t < b:
            u = (t - a) / (b - a)
            e = (ein(u) * 0.6 + u * 0.4) if b == T_HIT else ss(u)
            return lerp(va, vb, e)
    if t < RW_A:
        return T_IMPACT
    if t < RW_B:
        return T_IMPACT * (1 - sss(seg(t, RW_A, RW_B)))
    return 0.0


def size_factor(t):
    return R0 / r_of_t(tau(t))


def fmt_left(sec):
    if sec >= 48 * 3600:
        d = sec / DAY
        return f"{d:.1f}", "DAYS", d, 1
    if sec >= 2 * 3600:
        h = sec / 3600
        return (f"{h:.1f}", "HOURS", h, 1) if h < 10 else (f"{round(h)}", "HOURS", h, 0)
    if sec >= 120:
        m = sec / 60
        return f"{round(m)}", "MINUTES", m, 0
    s = max(0.0, sec)
    return f"{int(s)}", "SECONDS", s, 0


def left_at(t):
    return T_IMPACT - tau(t)


def unit_age(t):
    u0 = fmt_left(left_at(t))[1]
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if fmt_left(left_at(tt))[1] != u0:
            return (k - 0.5) / 120
    return 9.0


# ---- scene
STARS = Stars(seed=21, ymax=HOR)
HOOK = Hook("WHAT IF THE MOON", "FELL TO EARTH?")
_rd = random.Random(9)
DEBRIS = [(_rd.uniform(0, 2 * math.pi), _rd.uniform(0.9, 1.6), _rd.uniform(0.02, 0.06), _rd.uniform(0, 1)) for _ in range(40)]
CITY = [(_rd.uniform(560, 1080), _rd.uniform(20, 70), _rd.uniform(18, 40)) for _ in range(16)]


def moon_center(F):
    k = cl((F - 1) / 30)
    return lerp(720, 600, k), lerp(800, 980, k)


def draw_ocean(c, t, F, mx):
    amp = min(520.0, 7.0 * (F - 1) ** 1.35) if F > 1 else 0.0
    width = 220 + 14 * F
    pth = skia.Path()
    pth.moveTo(-10, H)
    pth.lineTo(-10, HOR)
    for k in range(0, 109):
        x = k * 10
        wave = 5 * math.sin(x * 0.03 + t * 3) + 3 * math.sin(x * 0.07 - t * 2)
        bump = amp * math.exp(-((x - mx) / width) ** 2)
        pth.lineTo(x, HOR - bump + wave)
    pth.lineTo(W + 10, HOR)
    pth.lineTo(W + 10, H)
    pth.close()
    c.drawPath(pth, lin_grad(0, HOR - amp - 20, 0, HOR + 120, ["#4FA3FF", "#2D6FE8", "#1D3F9E"]))
    # moonlight glitter on water
    for k in range(9):
        y = HOR + 18 + k * 13
        w = 120 - k * 9 + 20 * math.sin(t * 4 + k)
        c.drawLine(mx - w / 2, y, mx + w / 2, y, P("#E8ECFF", 0.25 * (1 - k / 9) * cl(F / 3 + 0.4), stroke=4))


def draw_land(c, t):
    # far shore city silhouette
    for (x, h, w) in CITY:
        rrect(c, x, HOR - h - 6, x + w, HOR + 4, 3, P("#141A44"))
        if h > 40:
            c.drawRect(skia.Rect.MakeXYWH(x + w * 0.3, HOR - h + 8, 5, 5), P(GOLD, 0.6))
    # near hill with the astronaut
    pth = skia.Path()
    pth.moveTo(-20, H)
    pth.lineTo(-20, HOR - 60)
    pth.cubicTo(120, HOR - 90, 300, HOR - 80, 470, HOR + 30)
    pth.lineTo(470, H)
    pth.close()
    c.drawPath(pth, lin_grad(0, HOR - 90, 0, H, ["#2A2160", "#1C1648", "#2F2470"]))
    c.drawPath(pth, P("#5B63A8", 0.6, stroke=4))


def draw_scene(c, t):
    F = size_factor(t)
    k = cl((F - 1) / 20)
    bg_gradient(c, mix("#0B1030", "#2B2F6E", k), mix("#1D1446", "#4A3A8A", k))
    STARS.draw(c, t, scroll=t * 10, alpha=1 - cl((F - 2) / 8))
    mx, my = moon_center(F)
    r = 55 * F
    # heat glow when very close
    hot = cl((F - 18) / 20)
    if hot > 0:
        c.drawCircle(mx, my, r * 1.08, P("#FF8A3C", 0.55 * hot, blur=r * 0.06))
    draw_moon(c, mx, my, r, crack=cl((F - 12) / 9), glow=0.12 + 0.2 * cl(F / 10))
    if hot > 0:
        c.drawCircle(mx, my, r, rad_grad(mx, my, r, [("#FF8A3C", 0.0), ("#FF8A3C", 0.0), ("#FF6A2E", 0.55 * hot)]))
    # debris peeling off near Roche limit
    deb = cl((F - 14) / 8)
    if deb > 0:
        for (ang, dist, sz, ph) in DEBRIS:
            prog = (t * 0.35 + ph) % 1.0
            d = r * (1.0 + 0.25 * dist * prog * deb)
            x, y = mx + math.cos(ang) * d, my + math.sin(ang) * d * 0.9
            s = r * sz * (0.6 + 0.4 * deb)
            c.save(); c.translate(x, y); c.rotate(ang * 57 + t * 60)
            rrect(c, -s, -s * 0.7, s, s * 0.7, s * 0.3, P("#A9ADBE", 0.9 * deb))
            c.restore()
    draw_ocean(c, t, F, mx)
    draw_land(c, t)
    c.save(); c.translate(0, -74)
    draw_astronaut(c, 210, t, 0.0, MINT, alpha=1.0, scale=0.82, baton=False,
                   light=("#E3E9FF", 0.25 + 0.6 * cl(F / 12), 1), lean_extra=-10 * cl(F / 6))
    c.restore()
    # ground strip for captions
    c.drawRect(skia.Rect.MakeLTRB(0, HOR + 150, W, H), lin_grad(0, HOR + 150, 0, H, [("#1D1648", 0.0), ("#1D1648", 0.92), "#2A1F5C"]))
    return F


def draw_hud(c, t, F):
    # scrim when the moon is behind the numbers
    sc = cl((F - 3) / 5)
    if sc > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 760), lin_grad(0, 0, 0, 760, [("#0B1030", 0.75 * sc), ("#0B1030", 0.55 * sc), ("#0B1030", 0.0)]))
    left = left_at(t)
    s, unit, m, dec = fmt_left(left)
    moving = (KEYS[0][0] < t < T_HIT and not any(kt <= t < kt + KHOLD for kt, _ in KEYS[1:-1])) or RW_A < t < RW_B
    s2, u2, m2, _ = fmt_left(left_at(t + 1 / FPS))
    rate = abs(m2 - m) if u2 == unit else 0.0
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    colr = GOLD if pop > 0.05 else (RED if (T_HIT - 1.2 < t < RW_A) else WHITE)
    slot_number(c, s, m, dec, W / 2, 470, 190, color=colr, rolling=moving, rate=rate, scale=1 + pop)
    unit_text(c, unit, W / 2, 540, unit_age(t))
    draw_text(c, "UNTIL IMPACT", W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    fs = f"{F:.1f}×" if F < 10 else f"{F:.0f}×"
    pill(c, "MOON SIZE IN THE SKY  " + fs, W / 2, 640, accent=mix(MINT, RED, cl((F - 5) / 15)),
         glyph=lambda cc, x, y, a: cc.drawCircle(x, y, 9, P("#C9CCD8")))


CAPS = [
    (1.0, 3.0, "DAYS 1 – 3", "It just looks... a little bigger.", WHITE, "moon"),
    (3.85, 5.15, "DAY 3.9", "Twice as big. 21 hours left.", WHITE, "clock"),
    (5.55, 6.85, "5× BIGGER", "The oceans start rising toward it.", WHITE, "wave"),
    (7.25, 8.55, "10× BIGGER", "87 minutes left.", WHITE, "clock"),
    (8.95, 10.5, "IT STARTS TO CRACK", "Earth's gravity is ripping it apart.", WHITE, "crack"),
    (10.65, 12.0, "IMPACT", "35,000 km/h. Just 4.8 days after it fell.", GOLD, "boom"),
    (12.05, 15.0, "RELAX.", "It's drifting AWAY. 3.8 cm every year.", MINT, "away"),
]


def render(c, t):
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (7.3, 4, 3.3), (T_HIT, 26, 0.9)])
    c.save()
    c.translate(sx, sy)
    F = draw_scene(c, t)
    c.restore()
    # impact: white flash -> orange burn -> rewind haze
    if T_HIT - 0.05 <= t < 12.3:
        u = seg(t, T_HIT - 0.05, T_HIT + 0.1)
        fade = 1 - 0.55 * seg(t, T_HIT + 0.15, 11.3) - 0.45 * seg(t, 11.8, 12.3)
        c.drawRect(skia.Rect.MakeWH(W, H), P(mix("#FFFFFF", "#FF8A3C", seg(t, T_HIT + 0.1, 11.1)), min(1.0, u) * fade * 0.95))
    if RW_A <= t < RW_B:   # rewind scanlines
        k = math.sin(math.pi * seg(t, RW_A, RW_B))
        for j in range(14):
            y = (j * 157 + t * 900) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 4), P(WHITE, 0.06 * k))
        draw_text(c, "◀◀", 70, 760, font(TF_BLACK, 44), P(WHITE, 0.7 * k), align="l")
    draw_hud(c, t, F)
    HOOK.draw(c, t)
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(98, 146.83, 196, 233.08, 293.66, 440), gain=0.10)
    A.thump(0.0, 0.75)
    for k in range(1, 6):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    for (kt, _) in KEYS[1:-1]:
        A.thump(kt, 0.35, 50)
        A.chime(kt, 659.25 if kt < 6 else 784, g=0.07, dec=0.6)
    # heartbeat that speeds up
    t = 1.0
    while t < T_HIT - 0.1:
        A.thump(t, 0.18 + 0.15 * (t / T_HIT), 45, dec=0.12)
        A.thump(t + 0.16, 0.1 + 0.1 * (t / T_HIT), 45, dec=0.1)
        t += lerp(1.0, 0.38, (t / T_HIT) ** 1.5)
    A.rumble(7.0, T_HIT, g=0.35, env=lambda u: u ** 2)
    A.whoosh(9.2, T_HIT + 0.05, g=0.25, lo=200, hi=3000)
    A.thump(T_HIT, 1.0, 38, dec=0.9)
    A.rumble(T_HIT, T_HIT + 1.6, g=0.5, env=lambda u: (1 - u) ** 2)
    A.sweep(RW_A, RW_B, 500, 2200, g=0.08, saw=True)
    A.chime(RW_B, 523.25, g=0.10, dec=1.0)
    A.chime(RW_B + 0.12, 659.25, g=0.07, dec=1.0)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
