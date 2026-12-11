"""You just jumped into Venus.  Same format family as jupiter2 (best APV on the channel): POV dive, layer pill,
rolling counter.  Counter = temperature around you (deg C).
Shots (story time s): space dive -> 360 km/h cloud-top winds -> the 'nice' layer (~50 km) -> sulfuric acid clouds ->
orange haze (lead melts) -> slow landing at bike speed -> surface + Venera 13 -> camera rises back to space where the
next jumper (you) drops in = frame 0.
Sourced: 360 km/h cloud-top winds, ~50 km up 30-70 C with Earth-like pressure (NASA science.nasa.gov/venus/facts);
clouds ~50-70 km (HyperPhysics); surface ~470 C avg (Planetary Society), 'hot enough to melt lead' (NASA), ~90x Earth
pressure (HyperPhysics); Venera 13 survived 127 min on 1 Mar 1982, 89 atm ~ 1 km under the ocean (Guinness).
Estimates (idealised skydiver drag through a VIRA-style atmosphere): ~63 min fall from 70 km, ~26 km/h at touchdown,
lead's melting point (327 C) reached ~17 km up.  Cloud-top temperature ~ -43 C at 70 km (VIRA)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
from astro import blend
from catastro import draw_cat, FOOT

DUR = 15.0
KEYS = [(2.0, -43.0), (3.6, 30.0), (7.2, 327.0), (10.4, 470.0)]
KHOLD = 0.5
S_CLOUD, S_NICE, S_ACID, S_BELOW, S_GROUND, T_LAND = 2.0, 3.6, 4.9, 6.2, 8.6, 10.4
T_PULL = 13.4

# altitude (km) and fall minutes vs story time (from the drag simulation; visual interpolation between)
ALT_KEYS = [(2.0, 70), (3.6, 55), (4.1, 55), (4.9, 55), (6.2, 48), (7.2, 17.45), (7.7, 17.45), (8.6, 11), (9.4, 4), (9.8, 0.8), (10.1, 0.08), (10.4, 0)]
# temperature vs altitude: VIRA-style profile (K -> C); surface set to the sourced ~470 C average
T_OF_ALT = [(0, 470), (5, 424), (10, 385), (15, 348), (20, 306), (25, 264), (30, 223), (35, 180), (40, 143), (45, 110),
            (50, 77), (55, 29), (60, -10), (65, -30), (70, -43)]
MIN_OF_ALT = [(0, 63.1), (10, 42.7), (20, 27.5), (30, 16.5), (40, 8.9), (50, 4.2), (60, 1.5), (70, 0.0)]


def interp(x, pts):
    xs, ys = zip(*pts)
    return float(np.interp(x, xs, ys))


def tau(s):
    if s < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b = KEYS[k][0]
        if s < a:
            return k - 1.0
        if s < b:
            return (k - 1) + ss((s - a) / (b - a))
    return 3.0


def temp_at(s):
    return interp(interp(s, ALT_KEYS), T_OF_ALT)


def hud_s(t):
    """story time the HUD shows: while the camera rises at the end the readout runs back up through the layers"""
    if t < T_PULL:
        return t
    return lerp(T_LAND, 1.0, ss(seg(t, T_PULL, 14.3)))


# fall speed of the world past the camera (px/s) -> integrated scroll, so the slowdown is visible
VEL = [(2.0, 2600), (3.5, 2600), (3.75, 700), (4.1, 700), (4.5, 1800), (6.2, 1500), (8.6, 800), (10.0, 260), (10.4, 0)]
_SS = np.arange(2.0, 10.41, 1 / 300)
_SC = np.concatenate([[0], np.cumsum([interp(x, VEL) / 300 for x in _SS[:-1]])])


def scroll(s):
    return float(np.interp(s, _SS, _SC))


def camera(c, z, fx, fy):
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)


_rd = random.Random(41)


# ---------------------------------------------------------------- shared drawing
def puff(c, x, y, w, base, shade, a=1.0, seed=0, blur=0):
    r = random.Random(seed)
    h = w * 0.34
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, y - h * 0.2, x + w / 2, y + h * 0.5), h * 0.35, h * 0.35), P(shade, a, blur=blur))
    n = 5
    for k in range(n):
        cx = x - w * 0.38 + k * w * 0.76 / (n - 1) + r.uniform(-w * 0.04, w * 0.04)
        rr = w * (0.13 + 0.09 * math.sin(math.pi * k / (n - 1))) * r.uniform(0.85, 1.15)
        c.drawCircle(cx, y - rr * 0.35, rr, P(base, a, blur=blur))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2 + 6, y - h * 0.22, x + w / 2 - 6, y + h * 0.22), h * 0.3, h * 0.3), P(base, a, blur=blur))


PUFFS = []
for (f, n, wmin, wmax) in [(0.45, 7, 220, 380), (0.9, 6, 320, 520), (1.6, 4, 520, 820)]:
    PUFFS.append((f, [(_rd.uniform(-150, W + 150), _rd.uniform(0, 3200), _rd.uniform(wmin, wmax), _rd.randint(0, 999)) for _ in range(n)]))
WIND = [(_rd.uniform(0, W + 400), _rd.uniform(700, 1560), _rd.uniform(120, 360), _rd.uniform(0.7, 1.4)) for _ in range(26)]
DROPS = [(_rd.uniform(20, W - 20), _rd.uniform(0, 2400), _rd.uniform(0.6, 1.3)) for _ in range(46)]
HAZE = [(_rd.uniform(-100, W + 100), _rd.uniform(0, 2600), _rd.uniform(500, 900), _rd.uniform(50, 120)) for _ in range(12)]
PLATES = [(_rd.uniform(-0.2, 1.2), _rd.uniform(0, 1), _rd.uniform(0.08, 0.2)) for _ in range(40)]
STARS = Stars(seed=19)
HOOK = Hook("YOU JUST JUMPED", "INTO VENUS", y_big=500)
HOOK.f1 = HOOK.f2 = 84

def draw_venus(c, x, y, r, t):
    """smooth cream ball (Venus is featureless in visible light) with a few faint sideways-Y cloud swirls"""
    c.drawCircle(x, y, r * 1.07, P("#FFE6B0", 0.18, blur=r * 0.06))
    c.drawCircle(x, y, r, rad_grad(x - r * 0.25, y - r * 0.3, r * 1.3, ["#FBEFD2", "#F0D9A6", "#DDBE84"]))
    c.save()
    pth = skia.Path(); pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    for k, (fy, cc, a) in enumerate([(-0.45, "#E6C88E", 0.45), (-0.05, "#FFF6E0", 0.5), (0.35, "#E2C285", 0.4), (0.62, "#FFF3D8", 0.4)]):
        sw = skia.Path()
        for j in range(41):
            u = -1.1 + j * 2.2 / 40
            yy = y + fy * r + r * 0.22 * (1 - abs(u)) * (1 if fy < 0.1 else -1) + r * 0.015 * math.sin(u * 4 + k + t * 0.6)
            (sw.moveTo if j == 0 else sw.lineTo)(x + u * r, yy)
        c.drawPath(sw, P(cc, a, stroke=r * 0.07, blur=r * 0.02))
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.11)
    c.drawCircle(x, y, r - max(1.5, r * 0.006), P("#FFF4DA", 0.6, stroke=max(3, r * 0.012)))


def entry_trail(c, x, y, sc, a):
    if a <= 0:
        return
    pth = skia.Path()
    pth.moveTo(x - 60 * sc, y - 40 * sc)
    pth.quadTo(x - 20 * sc, y - 520 * sc, x, y - 760 * sc)
    pth.quadTo(x + 20 * sc, y - 520 * sc, x + 60 * sc, y - 40 * sc)
    pth.close()
    p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [skia.Point(x, y), skia.Point(x, y - 760 * sc)], [col("#FFE0A0", 0.9 * a), col("#FF7A3C", 0.5 * a), col("#FF5A2A", 0.0)]))
    c.drawPath(pth, p)
    c.drawCircle(x, y - 40 * sc, 150 * sc, P("#FFB060", 0.45 * a, blur=40 * sc))


def mood(s):
    """mascot expression per story beat"""
    if s < S_NICE - 0.1:
        return "shock"          # 360 km/h winds
    if s < S_ACID:
        return "hero"           # the nice layer
    if s < S_BELOW:
        return "worry"          # acid
    if s < 7.7:
        return "shock"          # oven / lead melts
    if s < T_DIE:
        return "worry"
    return "shock"              # the lander dies


def jumper_xy(s):
    q = s + 0.55
    u = ss(cl(q / 2.55))
    return lerp(0.6, 1.0, u), lerp(930, 1060, u)


# ---------------------------------------------------------------- shots
def shot_space(c, s, t, drop=0.0):
    """s may be negative (end of the video: the camera is still pulling away when the next jumper arrives)"""
    bg_gradient(c)
    STARS.draw(c, t, scroll=t * 10)
    # the Sun is close: warm glare top-right
    c.drawCircle(1010, 330, 260, P("#FFD27A", 0.10, blur=90))
    c.drawCircle(1010, 330, 70, P("#FFE6A8", 0.5, blur=30))
    q = s + 0.55
    r = 430 * math.exp(3.6 * (q / 2.55) ** 2)
    cy = 1180 + (r - 430) * 0.9
    draw_venus(c, W / 2, cy, r, t)
    sc, ay = jumper_xy(s)
    ay -= drop
    heat = cl((q - 0.6) / 1.6)
    entry_trail(c, W / 2, ay - 70 * sc, sc, heat)
    draw_cat(c, W / 2 + 10 * math.sin(t * 2), ay, blend("leap", "spread", ss(cl(q / 0.8))), scale=sc, t=t,
             expr="hero" if q < 1.9 else "shock",
               rot=8 * math.sin(t * 1.7), heat=heat * 0.6)
    w = seg(s, 1.55, 2.0)
    if 0 < w < 1:
        for k in range(6):
            yy = lerp(H + 500, -900, ss(w)) + k * 260 - 300
            puff(c, (k * 397) % W, yy, 900, "#FFF6DE", "#EBD3A0", a=1.0, seed=k)


def sky_cols(s):
    """(top, bottom, puff base, puff shade) per layer, blended at the seams"""
    tops = ("#FFF2D2", "#F0CC86", "#FFF8E6", "#E8C890")
    nice = ("#FFF8E4", "#F7DDA2", "#FFFFFF", "#F0D6A6")
    acid = ("#D6D468", "#7C7A26", "#E4EC7A", "#9AA03A")
    below = ("#E8843C", "#6E2616", "#F0A05A", "#B4562A")
    def m(a, b, u):
        return tuple(mix(x, y, u) for x, y in zip(a, b))
    if s < S_NICE:
        return tops
    if s < S_ACID - 0.3:
        return m(tops, nice, ss(seg(s, S_NICE, S_NICE + 0.3)))
    if s < S_BELOW - 0.3:
        return m(nice, acid, ss(seg(s, S_ACID - 0.3, S_ACID + 0.2)))
    return m(acid, below, ss(seg(s, S_BELOW - 0.3, S_BELOW + 0.3)))


def shot_sky(c, s, t):
    top, bot, pb, psh = sky_cols(s)
    bg_gradient(c, top, bot)
    sc = scroll(s)
    nice = bell(s, S_NICE, S_NICE + 0.3, S_ACID - 0.6, S_ACID - 0.2)
    if nice > 0:      # sunlight breaks through in the 'nice' layer
        c.drawCircle(860, 760, 320, P("#FFFFFF", 0.35 * nice, blur=90))
        for k in range(5):
            ang = math.radians(100 + k * 12 + 3 * math.sin(t))
            c.drawLine(860, 760, 860 + math.cos(ang) * 1400, 760 + math.sin(ang) * 1400, P("#FFFFFF", 0.10 * nice, stroke=60, blur=20))
    wind = bell(s, S_CLOUD, S_CLOUD + 0.2, S_NICE - 0.15, S_NICE + 0.1)
    wx = 1500 * t
    cloud_a = 1.0 - 0.75 * ss(seg(s, S_BELOW, S_BELOW + 0.6))      # clouds thin out below the cloud base
    for li, (f, items) in enumerate(PUFFS):
        for (x, y0, w, seed) in items:
            y = (y0 - sc * f) % 3200 - 400
            xx = (x - wx * f * wind * 0.5) % (W + 600) - 300 if wind > 0 else x
            base = mix(pb, psh, li * 0.25)
            puff(c, xx, y, w, base, mix(base, psh, 0.6), a=[0.55, 0.8, 0.95][li] * cloud_a, seed=seed, blur=[3, 0, 6][li])
    if wind > 0:       # 360 km/h: streaks rip across the frame
        for (x0, y, L, sp) in WIND:
            x = W + 300 - ((x0 + t * 2600 * sp) % (W + 700))
            c.drawLine(x, y, x + L, y, P(WHITE, 0.55 * wind, stroke=5))
    hz = ss(seg(s, S_BELOW - 0.2, S_BELOW + 0.6))
    if hz > 0:         # thick orange haze + heat shimmer
        for (x, y0, w, h) in HAZE:
            y = (y0 - sc * 0.7) % 2600 - 300
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, h / 2), P("#FFB070", 0.16 * hz))
        for j in range(16):            # falling-speed streaks (thinning as the air thickens and you slow down)
            x = (j * 67 + 23) % W
            y = (j * 251 - sc * 1.6) % (H + 400) - 200
            c.drawLine(x, y, x, y + 160, P("#FFE6C0", 0.28 * hz * cl(1.2 - seg(s, 8.6, T_LAND)), stroke=4))
        for j in range(6):
            y = (j * 330 - sc * 0.5) % 1980 - 30
            pth = skia.Path(); pth.moveTo(-20, y)
            for i in range(23):
                pth.lineTo(i * 50, y + 12 * math.sin(i * 0.7 + t * 5 + j))
            c.drawPath(pth, P("#FFE0B0", 0.16 * hz, stroke=5))
    return wind


def acid_rain(c, s, t, ax, ay):
    a = bell(s, S_ACID - 0.1, S_ACID + 0.3, S_BELOW - 0.3, S_BELOW + 0.1)
    if a <= 0:
        return 0.0
    sc = scroll(s)
    for (x, y0, k) in DROPS:
        y = (y0 - sc * 1.25 * k) % 2400 - 200
        r = 13 * k                       # teardrop (tip up: it streams up past you as you outfall it)
        c.drawLine(x, y + r * 1.4, x, y + r * 1.4 + 70 * k, P("#F0F89A", 0.30 * a, stroke=5 * k))
        dp = skia.Path(); dp.moveTo(x, y - r * 1.6)
        dp.cubicTo(x + r * 0.5, y - r * 0.6, x + r, y, x + r, y + r * 0.35)
        dp.cubicTo(x + r, y + r * 1.0, x + r * 0.55, y + r * 1.4, x, y + r * 1.4)
        dp.cubicTo(x - r * 0.55, y + r * 1.4, x - r, y + r * 1.0, x - r, y + r * 0.35)
        dp.cubicTo(x - r, y, x - r * 0.5, y - r * 0.6, x, y - r * 1.6); dp.close()
        c.drawPath(dp, P("#E4F05A", a))
        c.drawCircle(x - r * 0.35, y + r * 0.45, r * 0.28, P(WHITE, 0.7 * a))
    # suit fizz: bubbles pop on the suit, yellow smoke peels upward
    for k in range(14):
        ph = (t * 1.8 + k / 14) % 1.0
        ang = k * 2.4
        bx = ax + math.cos(ang) * 70 + 6 * math.sin(t * 3 + k)
        by = ay - 60 + math.sin(ang) * 110
        c.drawCircle(bx, by, 6 + 14 * ph, P("#F4FF9A", a * (1 - ph), stroke=4))
    for k in range(7):
        ph = (t * 0.9 + k / 7) % 1.0
        c.drawCircle(ax + (k - 3) * 30 + 20 * math.sin(t * 2 + k), ay - 200 - ph * 260, 26 + 40 * ph, P("#E6E8A0", 0.30 * a * (1 - ph), blur=14))
    return a


# ---------------------------------------------------------------- surface
WALK_A, WALK_B, WALK_X = 10.75, 12.1, 580
GROUND_Y = 1390          # where the feet touch at landing
HORIZON = 1080


def ground_off(s):
    return (1 - eout(seg(s, S_GROUND, T_LAND))) * 1150


T_DIE = 12.85


def draw_lander(c, x, y, a=1.0, glow=0.0, dead=0.0, t=0.0):
    c.drawOval(skia.Rect.MakeLTRB(x - 120, y - 16, x + 120, y + 18), P("#2A120A", 0.45 * a))
    c.save(); c.translate(x, y); c.rotate(-9 * dead); c.translate(-x, -y)
    # crown ring + legs
    c.drawOval(skia.Rect.MakeLTRB(x - 92, y - 34, x + 92, y + 4), P("#8C93C0", a))
    c.drawOval(skia.Rect.MakeLTRB(x - 76, y - 32, x + 76, y - 6), P("#5A6390", a))
    for dx in (-48, 0, 48):
        c.drawLine(x + dx, y - 22, x + dx * 0.4, y - 70, P("#C9CCD8", a, stroke=8))
    # pressure sphere
    c.drawCircle(x, y - 110, 62, P("#D6D9E6", a))
    c.drawCircle(x - 18, y - 128, 18, P(WHITE, 0.5 * a))
    planet_shadow(c, x, y - 110, 62, dx=-1, a=0.25 * a)
    c.drawRect(skia.Rect.MakeLTRB(x - 62, y - 114, x + 62, y - 104), P(GOLD, 0.9 * a))
    # disk antenna on a mast
    c.drawLine(x, y - 172, x, y - 200, P("#C9CCD8", a, stroke=8))
    c.save(); c.translate(x, y - 196); c.rotate(28 * dead)          # the antenna droops when it dies
    rrect(c, -74, -20, 74, 0, 10, P(mix("#E8ECFF", "#7A6A70", dead), a))
    c.restore()
    if glow > 0:
        c.drawCircle(x, y - 110, 120, P("#FF8A3C", 0.25 * glow, blur=40))
    if dead > 0:
        c.drawCircle(x, y - 110, 62, P("#2A1A20", 0.45 * dead))
        u = seg(t, T_DIE, T_DIE + 0.6)
        if u < 1:                                                       # sparks
            rnd = random.Random(9)
            for _ in range(16):
                ang = rnd.uniform(-3.0, -0.1); d = rnd.uniform(40, 190) * eout(u)
                c.drawCircle(x + math.cos(ang) * d, y - 150 + math.sin(ang) * d + 120 * u * u, rnd.uniform(4, 9), P(GOLD, 1 - u))
        for k in range(5):                                              # black smoke
            ph = (t * 0.8 + k / 5) % 1.0
            c.drawCircle(x - 20 + k * 10, y - 190 - ph * 280, (20 + 40 * ph) * dead, P("#3A2A2A", 0.4 * (1 - ph) * dead, blur=10))
    c.restore()


def shot_surface(c, s, t, off):
    hy = HORIZON + off
    # sky: thick, dim orange
    c.drawRect(skia.Rect.MakeLTRB(0, hy - 40, W, H), P("#C86A30"))
    # distant volcano (Maat Mons-like shield)
    pth = skia.Path(); pth.moveTo(-50, hy); pth.lineTo(250, hy - 150); pth.quadTo(330, hy - 190, 410, hy - 150)
    pth.lineTo(760, hy); pth.close()
    c.drawPath(pth, P("#A04A26"))
    pth = skia.Path(); pth.moveTo(620, hy); pth.lineTo(900, hy - 90); pth.quadTo(960, hy - 110, 1020, hy - 88); pth.lineTo(1200, hy); pth.close()
    c.drawPath(pth, P("#B05A2C"))
    c.drawRect(skia.Rect.MakeLTRB(0, hy - 30, W, hy + 10), P("#E89050", 0.35, blur=16))
    # ground: flat basalt slabs (like the Venera 13 photos), drawn in rows with perspective
    c.drawRect(skia.Rect.MakeLTRB(0, hy, W, H + 200), lin_grad(0, hy, 0, hy + 800, ["#9A5028", "#6A2E16"]))
    for (u, v, wd) in PLATES:
        y = hy + 8 + (v ** 1.6) * 900
        k = 0.25 + 1.6 * v
        x = W / 2 + (u - 0.5) * W * (0.6 + 1.4 * v)
        w_, h_ = wd * W * k, 26 * k
        pth = skia.Path()
        pth.moveTo(x - w_ / 2, y); pth.lineTo(x + w_ / 2 - 10 * k, y - 4 * k); pth.lineTo(x + w_ / 2, y + h_); pth.lineTo(x - w_ / 2 + 8 * k, y + h_ + 3 * k)
        pth.close()
        c.drawPath(pth, P("#B0603A", 0.55))
        c.drawPath(pth, P("#4E2010", 0.5, stroke=max(1.5, 2.5 * k)))
    # heat shimmer over the ground
    for j in range(4):
        y = hy - 60 + j * 120
        pth = skia.Path(); pth.moveTo(-20, y)
        for i in range(23):
            pth.lineTo(i * 50, y + 8 * math.sin(i * 0.9 + t * 6 + j))
        c.drawPath(pth, P("#FFD0A0", 0.14, stroke=4))


# ---------------------------------------------------------------- frame
def draw_fall(c, s, t):
    """2.0 <= s: cloud tops -> acid -> haze -> landing -> standing on the surface"""
    off = ground_off(s) if s >= S_GROUND else None
    z, fx, fy = 1.0, W / 2, 1150
    if T_LAND - 0.25 <= s < T_LAND + 0.9:
        z = 1 + 0.12 * math.sin(math.pi * seg(s, T_LAND - 0.25, T_LAND + 0.9))
        fy = 1260
    if S_BELOW <= s < T_LAND - 0.25:   # slow push-in through the haze so it never sits still
        z = 1 + 0.14 * math.sin(math.pi * seg(s, S_BELOW, T_LAND - 0.25))
        fy = 1150
    if s >= T_LAND + 0.5:      # push-in on the surface, then hard onto the lander as it dies
        z *= (1 + 0.3 * ss(seg(s, T_LAND + 0.4, 12.0))) * (1 + 0.25 * ss(seg(s, 12.0, 12.9)))
        fx, fy = lerp(640, 780, ss(seg(s, 12.0, 12.9))), 1300
    c.save()
    camera(c, z, fx, fy)
    if off is None or off > 0:
        shot_sky(c, s, t)
    if off is not None:
        # haze sky dims into the surface sky as the ground rises
        c.drawRect(skia.Rect.MakeWH(W, H), P("#C86A30", 0.6 * ss(seg(s, S_GROUND, S_GROUND + 1.0))))
        shot_surface(c, s, t, off)
        draw_lander(c, 840, GROUND_Y + 40 + off, a=cl((1530 - (GROUND_Y + 40 + off)) / 30),   # rises out from behind the caption scrim
                    glow=bell(s, 12.0, 12.2, 12.8, 12.9), dead=ss(seg(s, T_DIE, T_DIE + 0.35)), t=t)
    wind = bell(s, S_CLOUD, S_CLOUD + 0.2, S_NICE - 0.15, S_NICE + 0.1)
    # astronaut: wind shoves sideways, relaxes in the nice layer, cooks below
    ax = W / 2 + 20 * math.sin(t * 1.3) - 120 * wind * (0.6 + 0.4 * math.sin(t * 5))
    ay = 1120 + 18 * math.sin(t * 2.1)
    landed = ss(seg(s, T_LAND - 0.15, T_LAND + 0.25))
    if s >= 9.4:
        ay = lerp(ay, GROUND_Y - FOOT * 0.95, ss(seg(s, 9.4, T_LAND)))
        ax = lerp(ax, 420, ss(seg(s, 9.4, T_LAND)))
    walk = 0.0
    if s >= T_LAND:
        ay = GROUND_Y - FOOT * 0.95 + 14 * math.sin(math.pi * seg(s, T_LAND, T_LAND + 0.3))    # knees soak the bump
        wu = seg(s, WALK_A, WALK_B)
        ax = lerp(420, WALK_X, wu)
        walk = math.sin(math.pi * wu) ** 0.3 if 0 < wu < 1 else 0.0
        ay -= 10 * walk * abs(math.sin(t * 9))
    heat = 0.0
    if s >= S_BELOW - 0.3:
        heat = lerp(0.15, 0.75, seg(s, S_BELOW - 0.3, T_LAND + 1.0)) + 0.25 * seg(s, T_LAND + 1.0, T_PULL)
    acid = bell(s, S_ACID - 0.1, S_ACID + 0.3, S_BELOW - 0.3, S_BELOW + 0.1)
    glow = ("#D8F04A", 0.45 * acid, -1) if acid > 0.05 else None
    if s < T_LAND:
        pose = blend("spread", "leap", 0.15 + 0.15 * math.sin(t * 3))
        if S_BELOW < s < 9.4:      # flailing in the heat
            pose = blend(pose, blend("leap", "crouch", 0.5 + 0.5 * math.sin(t * 4.5)), 0.45 * bell(s, S_BELOW, S_BELOW + 0.4, 9.0, 9.4))
        if S_NICE < s < S_ACID:     # arms out, enjoying it
            pose = blend(pose, "spread", bell(s, S_NICE, S_NICE + 0.3, S_ACID - 0.4, S_ACID))
        if s > 9.6:
            pose = blend(pose, "stand", ss(seg(s, 9.6, T_LAND)))
        rot = 12 * math.sin(t * 1.1) + 35 * wind * math.sin(t * 4)
    else:
        pose = blend("land", "stand", ss(seg(s, T_LAND + 0.1, T_LAND + 0.6)))
        if walk > 0:           # heavy steps toward the lander (front view: knees lift in turn)
            ph = math.sin(t * 9)
            pose = dict(pose, llb=pose["llb"] + 0.9 * walk * max(0, ph), rlb=pose["rlb"] + 0.9 * walk * max(0, -ph),
                        la=pose["la"] + 0.3 * walk * ph, ra=pose["ra"] - 0.3 * walk * ph)
        rot = 4 * walk * math.sin(t * 9)
    if off is not None:   # contact shadow grows as the ground arrives
        k = ss(seg(s, 9.45, 9.8)) * lerp(0.6, 1.0, seg(s, 9.8, T_LAND))
        c.drawOval(skia.Rect.MakeLTRB(ax - 90 * k, GROUND_Y + off - 12, ax + 90 * k, GROUND_Y + off + 14), P("#2A120A", 0.55 * k))
    csc = lerp(1.1, 0.95, ss(seg(s, 9.4, T_LAND)))     # mascot a bit bigger while falling, true size on the ground
    draw_cat(c, ax, ay, pose, scale=csc, rot=rot, heat=heat, glow=glow, t=t, expr=mood(s))
    acid_rain(c, s, t, ax, ay)
    if s >= T_LAND:        # dust puff on touchdown, then smoke curls off the cooking suit
        u = seg(s, T_LAND, T_LAND + 0.9)
        if u < 1:
            for k in range(9):
                d = (-1 if k % 2 else 1) * (40 + 220 * eout(u)) * (0.6 + 0.1 * k)
                c.drawCircle(ax + d, GROUND_Y - 10 - 50 * u * (k % 3) / 2, 30 + 30 * u, P("#C07A4A", 0.55 * (1 - u), blur=6))
        for k in range(6):
            ph = (t * 0.7 + k / 6) % 1.0
            c.drawCircle(ax - 40 + k * 16 + 20 * math.sin(t * 2 + k), ay - 180 - ph * 300, 18 + 34 * ph, P("#F4E0D0", 0.28 * (1 - ph), blur=12))
    c.restore()
    if T_LAND <= s < T_LAND + 0.25:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFE3A8", 0.35 * (1 - seg(s, T_LAND, T_LAND + 0.25))))
    # Venera tag
    va = bell(s, 12.0, 12.2, 13.2, 13.4)
    if va > 0:
        L, T_ = 600, 760 + 20 * (1 - va)
        dead = s >= T_DIE
        rrect(c, L, T_, L + 400, T_ + 96, 20, P("#0B1030", 0.82 * va))
        rrect(c, L, T_, L + 400, T_ + 96, 20, P(RED if dead else GOLD, 0.9 * va, stroke=3))
        if dead and int(t * 6) % 2 == 0:
            rrect(c, L + 40, T_ + 108, L + 360, T_ + 162, 16, P("#0B1030", 0.85 * va))
            draw_text(c, "SIGNAL LOST", L + 200, T_ + 148, font(TF_BLACK, 40), P(RED, va), track=3)
        draw_text(c, "VENERA 13  ·  1982", L + 200, T_ + 40, font(TF_XB, 26), P(WHITE, va), track=2)
        mins = int(min(127, 127 * seg(s, 12.1, 12.9)))
        draw_text(c, f"SURVIVED {mins} MIN", L + 200, T_ + 78, font(TF_BLACK, 28), P(GOLD, va), track=2)


def draw_rise(c, t):
    """13.4 -> 14.25: the camera shoots straight up: ground drops away, back through haze, acid, cloud tops"""
    u = seg(t, T_PULL, 14.25)
    s_look = lerp(S_BELOW + 0.4, S_CLOUD + 0.3, ss(u))     # which layer's colours we are passing through
    top, bot, pb, psh = sky_cols(s_look)
    bg_gradient(c, top, bot)
    sc = -9000 * ss(u)          # everything streams DOWN past the rising camera
    for li, (f, items) in enumerate(PUFFS):
        for (x, y0, w, seed) in items:
            y = (y0 - sc * f) % 3200 - 400
            base = mix(pb, psh, li * 0.25)
            puff(c, x, y, w, base, mix(base, psh, 0.6), a=[0.55, 0.8, 0.95][li], seed=seed, blur=[3, 0, 6][li])
    for j in range(18):         # vertical speed lines
        x = (j * 61) % W
        y = ((j * 233) + 4200 * (t - T_PULL)) % (H + 400) - 200
        c.drawLine(x, y, x, y + 220, P(WHITE, 0.35, stroke=5))
        c.drawLine(x + 30, y + 400, x + 30, y + 560, P("#C89A5A", 0.45 * ss(seg(t, 13.8, 14.0)), stroke=6))
    g = 1 - ss(seg(t, T_PULL, T_PULL + 0.3))      # the ground and the cooking astronaut fall out of frame
    if g > 0:
        off = (1 - g) * 1400
        c.save(); c.translate(0, off)
        shot_surface(c, T_LAND + 3, t, 0)
        draw_lander(c, 840, GROUND_Y + 40)
        draw_cat(c, WALK_X, GROUND_Y - FOOT * 0.95, "stand", scale=0.95, heat=1.0, t=t, expr="shock")
        c.restore()
    w = seg(t, 13.95, 14.25)        # cloud wipe out into space
    if 0 < w < 1:
        for k in range(6):
            yy = lerp(-900, H + 500, ss(w)) - k * 260 + 300
            puff(c, (k * 397) % W, yy, 900, "#FFF6DE", "#EBD3A0", a=1.0, seed=k)


def draw_world(c, t):
    if t < S_CLOUD:
        shot_space(c, t, t)
    elif t < T_PULL:
        draw_fall(c, t, t)
    elif t < 14.25:
        draw_rise(c, t)
    else:
        # camera still pulling away from Venus; the next jumper (you) drops in from the top -> frame 0
        k = 15.0 - t
        s = -k - 2.5 * k * k
        drop = 1250 * (1 - eout(seg(t, 14.25, 14.9)))
        shot_space(c, s, t, drop=drop)
        w = seg(t, 13.95, 14.4)
        if 0 < w < 1:
            for kk in range(6):
                yy = lerp(-900, H + 500, ss(w)) - kk * 260 + 300
                puff(c, (kk * 397) % W, yy, 900, "#FFF6DE", "#EBD3A0", a=1.0, seed=kk)


# ---------------------------------------------------------------- HUD
LAYERS = [(S_CLOUD, "VENUS"), (S_NICE + 0.05, "CLOUD TOPS"), (S_ACID, "THE 'NICE' LAYER"), (S_BELOW, "SULFURIC ACID CLOUDS"),
          (9.9, "THICK, HOT HAZE"), (99, "THE SURFACE")]


def layer_name(s):
    for lim, n in LAYERS:
        if s < lim:
            return n
    return LAYERS[-1][1]


def layer_age(t):
    n0 = layer_name(hud_s(t))
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if layer_name(hud_s(tt)) != n0:
            return (k - 0.5) / 120
    return 9.0


def fmt_temp(v):
    r = int(round(v))
    return ("−" if r < 0 else "") + f"{abs(r)}"


def draw_hud(c, t):
    s = hud_s(t)
    v = temp_at(s)
    held = any(kt <= s < kt + KHOLD for kt, _ in KEYS[1:-1])
    moving = ((KEYS[0][0] < s < T_LAND and not held) or T_PULL < t < 14.3) and v >= 0
    rate = abs(temp_at(hud_s(t + 1 / FPS)) - v)
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    colr = GOLD if pop > 0.05 else (MINT if 3.0 < s < S_ACID else (RED if v > 200 else WHITE))
    slot_number(c, fmt_temp(v), v if v >= 0 else None, 0, W / 2 - 40, 470, 190, color=colr, rolling=moving, rate=rate, scale=1 + pop)
    # degree mark sits right of the number
    f = font(TF_NUM, 190)
    tw = text_w(fmt_temp(v), f)
    draw_text(c, "°C", W / 2 - 40 + tw / 2 * (1 + pop) + 70, 470 - 80, font(TF_NUM, 96), P(colr), align="c")
    unit_text(c, "AROUND YOU" if s >= S_CLOUD else "AT THE CLOUD TOPS", W / 2, 540, 9.0)
    alt = interp(s, ALT_KEYS)
    if s < S_CLOUD:
        desc = "YOUR FIRST STOP, 70 KM UP"
    elif s < T_LAND:
        up = f"{alt:.0f} KM UP" if alt >= 1 else f"{alt * 1000:.0f} M UP"
        desc = f"{up}  ·  {interp(alt, MIN_OF_ALT):.0f} MIN INTO THE FALL"
    else:
        desc = "ON THE GROUND  ·  63 MIN INTO THE FALL"
    shadow_text(c, desc, W / 2, 588, font(TF_BOLD, 31), GOLD, 1.0, track=2)
    age = layer_age(t)
    lp = math.sin(math.pi * cl(age / 0.35)) * 0.14 if age < 0.35 else 0.0
    acc = MINT if s < S_ACID else ("#D8F04A" if s < S_BELOW else RED)
    pill(c, layer_name(s), W / 2, 646, accent=acc, pop=lp, size=28, glyph=lambda cc, x, y, a: icon(cc, "venus", x, y, s=0.36))


CAPS = [
    (0.85, 1.98, "IT LOOKS PEACEFUL.", "Venus is almost Earth's size.", WHITE, "venus"),
    (2.05, 3.55, "FIRST: 360 KM/H WINDS", "Stronger than a Category 5 hurricane.", WHITE, "wind"),
    (3.62, 4.9, "SOLAR SYSTEM'S NICEST SPOT?", "~55 km up: ~30 °C. Room temp!", MINT, "sun"),
    (4.95, 6.15, "THE CLOUDS? SULFURIC ACID.", "Thicker the deeper you go.", WHITE, "drop"),
    (6.25, 8.55, "LEAD MELTS AT 327 °C", "You pass that ~17 km above the ground.", WHITE, "thermo"),
    (8.65, 10.35, "~1 HOUR OF FALLING...", "Air so thick you land at bike speed (est.)", WHITE, "slow"),
    (10.45, 11.95, "THE GROUND: ~470 °C", "90× Earth's air pressure.", GOLD, "boom"),
    (12.0, 13.38, "RECORD: 127 MINUTES", "Soviet lander, 1982. Then it died.", WHITE, "lander"),
    (13.42, 14.6, "STILL WANT TO JUMP?", "Venus: Earth's evil twin.", MINT, None),
]


def caption_narrow(c, t, caps, y_title=1660, y_sub=1724, maxw=900):
    """flatkit.caption with a narrower max width"""
    for (t0, t1, title, sub, tc, ic) in caps:
        if not (t0 <= t < t1):
            continue
        a_in = eout(seg(t, t0, t0 + 0.18))
        a_out = 1 - seg(t, t1 - 0.15, t1) if t1 < 14.99 else 1.0
        a = a_in * a_out
        dy = (1 - a_in) * 30
        ipop = max(0.01, back_out(seg(t, t0 + 0.05, t0 + 0.35), 2.2))
        size = fit_size(title, TF_BLACK, 64, maxw - (96 if ic else 0))
        f = font(TF_BLACK, size)
        tw = text_w(title, f)
        total = (94 if ic else 0) + tw
        x0 = W / 2 - total / 2
        if ic:
            icon(c, ic, x0 + 36, y_title - size * 0.36 + dy, s=ipop, a=a, t=t)
        shadow_text(c, title, x0 + (94 if ic else 0) + tw / 2, y_title + dy, f, tc, a)
        if sub:
            fs = font(TF_SEMI, fit_size(sub, TF_SEMI, 38, maxw))
            shadow_text(c, sub, W / 2, y_sub + dy, fs, "#D6D8F5", a)


def render(c, t):
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (1.9, 10, 0.4), (2.2, 6, 1.2), (S_ACID, 6, 0.4), (T_LAND, 7, 0.4), (11.0, 3, 1.0), (T_DIE, 9, 0.4), (T_PULL, 10, 0.5)])
    c.save(); c.translate(sx, sy)
    if sx or sy:                     # overscan so the shake never shows the frame edge
        c.translate(W / 2, H / 2); c.scale(1.025, 1.025); c.translate(-W / 2, -H / 2)
    draw_world(c, t)
    c.restore()
    # seams: soft cream flash hides the space/cloud cuts
    for (a_, b_, c_, d_) in ((1.72, 1.9, 1.98, 2.15), (13.98, 14.12, 14.22, 14.42)):
        f = bell(t, a_, b_, c_, d_)
        if f > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P("#FFF6DE", 0.75 * f))
    # the counter pops in once the hook has docked (a fresh event right where viewers usually drop at ~1 s);
    # it fades out again before the loop point so the last frame matches frame 0
    ha = ss(seg(t, 0.85, 1.05)) * (1 - ss(seg(t, 13.35, 13.55)))
    ga = ss(seg(t, 0.85, 1.05)) * (1 - ss(seg(t, 13.95, 14.25)))       # top shade follows the docked header
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 760), lin_grad(0, 0, 0, 760, [("#0B1030", 0.9 * ga), ("#0B1030", 0.82 * ha), ("#0B1030", 0.0)]))
    ba = ss(seg(t, 0.7, 0.9)) * (1 - ss(seg(t, 14.55, 14.8)))         # caption scrim only while captions show
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, W, H), lin_grad(0, 1520, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.82 * ba), ("#0B1030", 0.94 * ba)]))
    if ha > 0:
        c.saveLayerAlpha(skia.Rect.MakeLTRB(0, 0, W, 760), int(255 * ha))
        draw_hud(c, t)
        c.restore()
    HOOK.draw(c, t, alpha=1 - ss(seg(t, 13.95, 14.25)))
    caption_narrow(c, t, CAPS)


def audio(path):
    A = Audio(DUR, seed=11)
    A.pad(freqs=(98.0, 146.83, 196.0, 233.08, 293.66, 440.0), gain=0.09)
    A.thump(0.0, 0.45)
    for k in range(1, 5):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    A.rumble(0.3, 2.0, g=0.3, env=lambda u: u ** 1.5)           # entry roar
    A.sweep(0.6, 1.3, 220, 700, g=0.05); A.whoosh(0.7, 1.3, g=0.12, lo=600, hi=3500)   # riser as the HUD lands
    A.whoosh(1.5, 2.15, g=0.35, lo=300, hi=3000)                # punch through the cloud tops
    A.thump(1.95, 0.5, 45)
    A.whoosh(2.05, 3.7, g=0.30, lo=900, hi=5000)                # 360 km/h wind
    A.rumble(2.05, 3.7, g=0.22, env=lambda u: np.sin(np.pi * u))
    A.chime(3.6, 783.99, g=0.08, dec=0.9); A.chime(3.72, 987.77, g=0.06, dec=0.9)   # the nice layer
    A.whoosh(4.8, 5.1, g=0.2, lo=400, hi=2500)
    A.whoosh(4.95, 6.6, g=0.22, lo=3000, hi=9000)               # acid fizz
    A.rumble(4.9, 6.6, g=0.18, env=lambda u: 0.7 + 0.3 * np.sin(np.pi * u))
    rnd = random.Random(7)
    tt = 5.0
    while tt < 6.5:
        A.tick(tt, 0.11, rnd.choice([3800, 4600, 5200])); tt += rnd.uniform(0.04, 0.12)
    A.rumble(6.5, 9.5, g=0.30, env=lambda u: 0.4 + 0.6 * u)     # deep hot haze
    A.chime(7.2, 523.25, g=0.08, dec=0.8); A.thump(7.2, 0.3, 55)
    A.whoosh(9.2, T_LAND, g=0.12, lo=200, hi=900)
    A.thump(T_LAND, 0.38, 55, dec=0.22)
    A.whoosh(T_LAND, T_LAND + 0.8, g=0.18, lo=200, hi=1500)     # dust
    A.chime(T_LAND + 0.05, 440.0, g=0.08, dec=1.0)
    A.rumble(T_LAND, 13.4, g=0.18, env=lambda u: 0.6 + 0.0 * u)
    for k in range(6):                                          # lander beeps, then gone
        A.beep(12.05 + k * 0.15, 1320, 0.05, 0.06)
    A.beep(T_DIE, 660, 0.45, 0.07); A.thump(T_DIE, 0.3, 70, dec=0.15)
    for k in range(6):
        A.tick(T_DIE + 0.03 + k * 0.06, 0.08, 4200)
    A.whoosh(T_PULL, 14.3, g=0.35, lo=300, hi=4000)             # camera shoots back up
    A.sweep(T_PULL, 14.3, 300, 1400, g=0.06)
    A.whoosh(14.25, 15.0, g=0.3, lo=300, hi=2500)               # the next jumper drops in
    A.rumble(14.25, 15.0, g=0.2, env=lambda u: u)
    A.whoosh(9.3, 9.9, g=0.12, lo=300, hi=1500); A.chime(9.55, 392.0, g=0.05, dec=0.8)   # lander comes into view
    from scipy.io import wavfile
    o = np.tanh(A.out / np.max(np.abs(A.out)) * 2.2)          # gentle limiter: louder without clipping
    o[-int(0.02 * SR):] *= np.linspace(1, 0.3, int(0.02 * SR))
    o = o / np.max(np.abs(o)) * 0.80                            # leaves room for AAC overshoot (true peak < -1 dB)
    wavfile.write(path, SR, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
