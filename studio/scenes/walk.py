"""The Space Cut — How long to WALK to the edge of the universe?  1080x1920 @30fps, 15s."""
import math, random, sys, os, subprocess
import numpy as np
import skia

W, H, FPS, DUR = 1080, 1920, 30, 15.0
N = int(DUR * FPS)
ROAD_Y = 1330
WALK_X = 400

FONT_DIR = "/usr/share/fonts/opentype/inter/"
TF_BLACK = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-Black.otf")
TF_XB = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-ExtraBold.otf")
TF_BOLD = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-Bold.otf")
TF_SEMI = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-SemiBold.otf")
TF_NUM = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf")

MINT, GOLD, RED, WHITE = "#7EF0C8", "#FFD27A", "#FF4E4E", "#FFFFFF"


def col(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.ColorSetARGB(max(0, min(255, int(a * 255))), r, g, b)


def P(h=WHITE, a=1.0, stroke=0, cap=True, blur=0):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ss(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def sss(x):  # smootherstep
    x = cl(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def ein(x):
    x = cl(x)
    return x * x * x


def eout(x):
    x = cl(x)
    return 1 - (1 - x) ** 3


def back_out(x, s=1.7):
    x = cl(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, u):
    return a + (b - a) * u


def seg(t, a, b):
    return cl((t - a) / (b - a)) if b != a else float(t >= a)


# ---------------------------------------------------------------- timeline
HOUR_YR = 1.0 / (365.25 * 24)
STOPS = [  # name, years, arrive_t
    ("earth", 0.0, 0.0),
    ("moon", 8.77, 2.3),
    ("sun", 3413.0, 4.5),
    ("proxima", 9.166e8, 6.7),
    ("andromeda", 5.476e14, 8.9),
    ("edge", 1.004e19, 11.1),
]
HOLD = 0.75
WALK_START = 0.9
REWIND_A, REWIND_B = 13.9, 14.6

RAMPS = []  # (a, b, logy0, logy1)
RAMPS.append((WALK_START, STOPS[1][2], math.log10(HOUR_YR), math.log10(STOPS[1][1])))
for i in range(1, 5):
    RAMPS.append((STOPS[i][2] + HOLD, STOPS[i + 1][2], math.log10(STOPS[i][1]), math.log10(STOPS[i + 1][1])))


def years_at(t):
    if t < WALK_START:
        return 0.0
    for (a, b, l0, l1) in RAMPS:
        if a <= t < b:
            u = sss((t - a) / (b - a))
            return 10 ** lerp(l0, l1, u)
    for i in range(1, 5):
        if STOPS[i][2] <= t < STOPS[i][2] + HOLD:
            return STOPS[i][1]
    if t < REWIND_A:
        return STOPS[5][1]
    if t < REWIND_B:
        u = ss((t - REWIND_A) / (REWIND_B - REWIND_A))
        return 10 ** lerp(math.log10(STOPS[5][1]), math.log10(HOUR_YR), u)
    return 0.0


def fmt(y):
    if y <= 0:
        return "0", "HOURS"
    hours = y / HOUR_YR
    if hours < 48:
        return f"{int(hours)}", "HOUR" if int(hours) == 1 else "HOURS"
    days = y * 365.25
    if days < 730:
        return f"{int(days)}", "DAY" if int(days) == 1 else "DAYS"
    if y < 10:
        return f"{y:.1f}", "YEARS"
    if y < 1e6:
        return f"{int(round(y)):,}", "YEARS"
    for sc, nm in [(1e18, "QUINTILLION"), (1e15, "QUADRILLION"), (1e12, "TRILLION"), (1e9, "BILLION"), (1e6, "MILLION")]:
        if y >= sc:
            v = y / sc
            s = f"{v:.1f}" if v < 10 else f"{v:.0f}"
            if s.endswith(".0"):
                s = s[:-2]
            return s, nm + " YEARS"


def ramp_bump(t):
    """0..1 time-lapse intensity and stage index"""
    best, idx = 0.0, 0
    for i, (a, b, _, _) in enumerate(RAMPS):
        if a <= t <= b:
            u = (t - a) / (b - a)
            v = math.sin(math.pi * u) ** 2
            if v > best:
                best, idx = v, i
    return best, idx


BOOST = [700, 1100, 1600, 2100, 2600]


def speed(t):
    """screen scroll speed px/s (positive = walking right)"""
    base = 150.0 * ss(t / 0.25 + 0.6)  # already moving on frame 0
    v, i = ramp_bump(t)
    s = base + v * BOOST[i]
    # edge: universe pulls away -> stars keep sliding a bit faster
    if REWIND_A <= t <= REWIND_B + 0.25:
        u = (t - REWIND_A) / (REWIND_B + 0.25 - REWIND_A)
        s = base - math.sin(math.pi * cl(u)) ** 2 * 2600 - 0
        if t > REWIND_B + 0.1:
            s = lerp(s, base, seg(t, REWIND_B + 0.1, REWIND_B + 0.25))
    return s


def cadence(t):
    """steps (full gait cycles) per second, sign follows direction"""
    v, i = ramp_bump(t)
    c = 0.95 + v * 1.6
    if REWIND_A <= t <= REWIND_B + 0.25:
        u = (t - REWIND_A) / (REWIND_B + 0.25 - REWIND_A)
        c = 0.95 - math.sin(math.pi * cl(u)) ** 2 * 4.0
    return c


# integrate scroll + gait phase on a fine grid (deterministic for parallel workers)
_DT = 1.0 / 600
_T = np.arange(0, DUR + 0.5, _DT)
_SC = np.cumsum([speed(x) * _DT for x in _T])
_PH = np.cumsum([cadence(x) * _DT for x in _T])
# make the loop seamless: frame N must equal frame 0 -> shift so walk phase at DUR matches 0 (mod 1)
_ph_end = np.interp(DUR, _T, _PH)
_PH_FIX = (round(_ph_end) - _ph_end) / DUR


def scroll(t):
    return float(np.interp(t, _T, _SC))


def gait(t):
    return float(np.interp(t, _T, _PH)) + _PH_FIX * t


# ---------------------------------------------------------------- text helpers
def font(tf, size):
    f = skia.Font(tf, size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def text_w(s, f, track=0.0):
    return f.measureText(s) + track * max(0, len(s) - 1)


def draw_text(c, s, x, y, f, paint, align="c", track=0.0):
    w = text_w(s, f, track)
    if align == "c":
        x -= w / 2
    elif align == "r":
        x -= w
    if track == 0:
        c.drawString(s, x, y, f, paint)
    else:
        for ch in s:
            c.drawString(ch, x, y, f, paint)
            x += f.measureText(ch) + track


def fit_size(s, tf, size, maxw, track=0.0):
    while size > 10 and text_w(s, font(tf, size), track * size / 100) > maxw:
        size -= 1
    return size


def shadow_text(c, s, x, y, f, h, a, track=0.0):
    draw_text(c, s, x, y + 4, f, P("#05071A", 0.55 * a, blur=6), track=track)
    draw_text(c, s, x, y, f, P(h, a), track=track)


# ---------------------------------------------------------------- background
rng = random.Random(7)
STAR_LAYERS = []
for f_, n, rad, a in [(0.04, 120, 1.4, 0.45), (0.12, 70, 2.2, 0.65), (0.35, 34, 3.2, 0.9)]:
    STAR_LAYERS.append((f_, rad, a, [(rng.uniform(0, W + 60), rng.uniform(0, ROAD_Y - 20), rng.uniform(0.5, 1.0), rng.uniform(0, 6.28)) for _ in range(n)]))


def draw_bg(c, t):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, H)], [col("#0B1030"), col("#1D1446")]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    sc = scroll(t)
    v = speed(t)
    for f_, rad, a, stars in STAR_LAYERS:
        streak = abs(v) * f_ / FPS * 1.4
        for (x0, y0, s, ph) in stars:
            x = (x0 - sc * f_) % (W + 60) - 30
            tw = 0.75 + 0.25 * math.sin(t * 3 + ph)
            al = a * s * tw
            r = rad * s
            if streak > r * 1.5:
                d = 1 if v > 0 else -1
                c.drawLine(x, y0, x + d * streak, y0, P(WHITE, al * 0.8, stroke=r * 1.4))
            else:
                c.drawCircle(x, y0, r, P(WHITE, al))


def draw_speedlines(c, t):
    v, i = ramp_bump(t)
    sp = speed(t)
    k = max(v, cl(-sp / 2600))
    if k < 0.05:
        return
    r2 = random.Random(3)
    for j in range(22):
        y = r2.uniform(700, ROAD_Y - 30)
        L = r2.uniform(120, 340) * (0.6 + k)
        sp_ = r2.uniform(1.2, 2.2)
        x = (r2.uniform(0, W + 600) - scroll(t) * sp_ * 0.5) % (W + 600) - 300
        c.drawLine(x, y, x + L, y, P(WHITE, 0.10 * k * r2.uniform(0.5, 1), stroke=3))


def draw_road(c, t):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, ROAD_Y), skia.Point(0, H)], [col("#221A55"), col("#35277A")]))
    c.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y, W, H), p)
    c.drawLine(0, ROAD_Y + 2, W, ROAD_Y + 2, P("#5B63A8", 1, stroke=5, cap=False))
    sc = scroll(t)
    sp = abs(speed(t))
    stretch = min(1.0, sp / FPS / 120)
    period = 130
    off = sc % period
    for k in range(-1, W // period + 3):
        x = k * period - off
        L = 56 + stretch * 70
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, ROAD_Y + 24, L, 8), 4, 4),
                    P("#8E95D0", 0.55 * (1 - 0.5 * stretch)))


# ---------------------------------------------------------------- bodies
def circle_shadow(c, x, y, r, light_dx=-1, a=0.28):
    """flat shadow half-moon: clip to body, draw offset dark circle"""
    c.save()
    pth = skia.Path()
    pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    c.drawCircle(x - light_dx * r * 0.55, y + r * 0.1, r * 1.02, P("#0B1030", a))
    c.restore()


def draw_earth(c, x, y, r):
    c.drawCircle(x, y, r * 1.12, P("#3C8CFF", 0.18, blur=r * 0.12))
    c.drawCircle(x, y, r, P("#2D6FE8"))
    c.save()
    pth = skia.Path()
    pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    g = "#3DBE6B"
    for (dx, dy, rx, ry, rot) in [(-0.35, -0.35, 0.38, 0.26, -20), (0.25, -0.1, 0.3, 0.42, 25), (-0.15, 0.45, 0.32, 0.2, 10),
                                  (0.55, 0.5, 0.2, 0.15, 0), (-0.7, 0.15, 0.18, 0.3, 0)]:
        c.save()
        c.translate(x + dx * r, y + dy * r)
        c.rotate(rot)
        c.drawOval(skia.Rect.MakeLTRB(-rx * r, -ry * r, rx * r, ry * r), P(g))
        c.restore()
    for (dx, dy, L) in [(-0.2, -0.62, 0.35), (0.3, 0.25, 0.25), (-0.5, 0.7, 0.3)]:
        c.drawLine(x + dx * r, y + dy * r, x + (dx + L) * r, y + dy * r, P(WHITE, 0.55, stroke=r * 0.05))
    c.drawCircle(x + r * 0.5, y + r * 0.05, r * 1.0, P("#0B1030", 0.25))
    c.restore()
    c.drawCircle(x, y, r - 3, P("#8FC4FF", 0.6, stroke=5))


def draw_moon(c, x, y, r):
    c.drawCircle(x, y, r * 1.15, P("#DDE1F0", 0.12, blur=r * 0.15))
    c.drawCircle(x, y, r, P("#C9CCD8"))
    for (dx, dy, rr) in [(-0.3, -0.3, 0.2), (0.25, 0.1, 0.27), (-0.2, 0.42, 0.13), (0.4, -0.45, 0.1), (-0.55, 0.1, 0.09)]:
        c.drawCircle(x + dx * r, y + dy * r, rr * r, P("#A2A6B6"))
        c.drawCircle(x + dx * r + rr * r * 0.18, y + dy * r + rr * r * 0.18, rr * r * 0.75, P("#B3B7C6"))
    circle_shadow(c, x, y, r, light_dx=-1, a=0.35)
    c.drawCircle(x, y, r - 2, P(WHITE, 0.35, stroke=4))


def draw_sun(c, x, y, r, t):
    c.drawCircle(x, y, r * 2.0, P("#FFB23E", 0.22, blur=r * 0.5))
    c.save()
    c.translate(x, y)
    c.rotate(t * 12)
    for k in range(14):
        c.save()
        c.rotate(k * 360 / 14)
        pth = skia.Path()
        pth.moveTo(-r * 0.12, -r * 1.12)
        pth.lineTo(0, -r * 1.42)
        pth.lineTo(r * 0.12, -r * 1.12)
        pth.close()
        c.drawPath(pth, P("#FFC93C"))
        c.restore()
    c.restore()
    c.drawCircle(x, y, r, P("#FFC93C"))
    c.drawCircle(x - r * 0.12, y - r * 0.12, r * 0.78, P("#FFE27A"))
    c.drawCircle(x - r * 0.3, y - r * 0.32, r * 0.22, P("#FFF4C2", 0.8))


def draw_proxima(c, x, y, r, t):
    pulse = 1 + 0.04 * math.sin(t * 5)
    c.drawCircle(x, y, r * 2.4 * pulse, P("#FF5A2E", 0.25, blur=r * 0.8))
    c.drawCircle(x, y, r, P("#FF6A3D"))
    c.drawCircle(x - r * 0.1, y - r * 0.1, r * 0.75, P("#FF8F5A"))
    c.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.2, P("#FFD0B0", 0.85))


def draw_andromeda(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.rotate(-24)
    c.drawOval(skia.Rect.MakeLTRB(-330 * s, -120 * s, 330 * s, 120 * s), P("#8EA2FF", 0.30, blur=40 * s))
    c.drawOval(skia.Rect.MakeLTRB(-250 * s, -82 * s, 250 * s, 82 * s), P("#B9C6FF", 0.30, blur=18 * s))
    rot = t * 0.15
    for arm in range(2):
        pth = skia.Path()
        for k in range(70):
            th = k / 69 * 4.0 + arm * math.pi + rot
            rr = 34 * math.exp(0.40 * (k / 69 * 4.0)) * s
            px, py = rr * math.cos(th), rr * math.sin(th) * 0.34
            (pth.moveTo if k == 0 else pth.lineTo)(px, py)
        c.drawPath(pth, P("#DCE3FF", 0.55, stroke=16 * s, blur=5 * s))
        c.drawPath(pth, P("#FFFFFF", 0.55, stroke=5 * s))
    # dust lane
    c.drawCircle(0, 0, 70 * s, P("#FFE9B8", 0.55, blur=26 * s))
    c.drawOval(skia.Rect.MakeLTRB(-42 * s, -22 * s, 42 * s, 22 * s), P("#FFF6DC"))
    c.restore()
    c.drawCircle(x + 120 * s, y - 120 * s, 9 * s, P("#E8ECFF", 0.9))
    c.drawCircle(x - 150 * s, y + 40 * s, 7 * s, P("#E8ECFF", 0.7))


_r3 = random.Random(11)
CMB_BLOBS = [(_r3.uniform(0, 1100), _r3.uniform(0, 760), _r3.uniform(18, 70),
              _r3.choice(["#FF8A5B", "#FFD27A", "#59C3FF", "#3B6DFF", "#FF5E7A", "#FFB36B"])) for _ in range(150)]


def draw_edge(c, xl, t, alpha=1.0):
    """glowing wall of the observable universe (CMB mottling), left boundary at xl"""
    top, bot = 600, ROAD_Y
    c.saveLayer(skia.Rect.MakeLTRB(xl - 200, top - 50, W + 1300, bot + 10), None)
    # base
    c.drawRect(skia.Rect.MakeLTRB(xl, top, xl + 1300, bot), P("#E86A3A"))
    pth = skia.Path()
    pth.addRect(skia.Rect.MakeLTRB(xl, top, xl + 1300, bot))
    for (bx, by, br, bc) in CMB_BLOBS:
        wob = 1 + 0.08 * math.sin(t * 2 + bx)
        c.drawCircle(xl + 20 + bx, top + by, br * wob, P(bc, 0.75, blur=br * 0.35))
    # wavy glowing boundary
    edgep = skia.Path()
    for k in range(0, 41):
        yy = top + (bot - top) * k / 40
        xx = xl + 10 * math.sin(yy * 0.025 + t * 4)
        (edgep.moveTo if k == 0 else edgep.lineTo)(xx, yy)
    c.drawPath(edgep, P("#FFF1C9", 0.9, stroke=60, blur=30))
    c.drawPath(edgep, P("#FFFFFF", 1.0, stroke=8))
    # fade at top so it melts into the sky
    fade = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, top - 50), skia.Point(0, top + 260)], [col("#000000", 0), col("#000000", 1)]))
    fade.setBlendMode(skia.BlendMode.kDstIn)
    c.drawRect(skia.Rect.MakeLTRB(xl - 200, top - 50, W + 1300, bot + 10), fade)
    # whole layer alpha
    if alpha < 1:
        ap = skia.Paint(Color=col("#000000", alpha))
        ap.setBlendMode(skia.BlendMode.kDstIn)
        c.drawRect(skia.Rect.MakeLTRB(xl - 200, top - 50, W + 1300, bot + 10), ap)
    c.restore()


# ---------------------------------------------------------------- walker
def limb(c, x, y, a1, l1, bend, l2, paint, boot=None):
    kx, ky = x + l1 * math.sin(a1), y + l1 * math.cos(a1)
    a2 = a1 - bend
    fx, fy = kx + l2 * math.sin(a2), ky + l2 * math.cos(a2)
    pth = skia.Path()
    pth.moveTo(x, y)
    pth.lineTo(kx, ky)
    pth.lineTo(fx, fy)
    c.drawPath(pth, paint)
    if boot:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx - 16, fy - 8, 44, 22), 10, 10), boot)
    return fx, fy


def draw_walker(c, t):
    ph = gait(t) * 2 * math.pi
    s1 = math.sin(ph)
    v, _ = ramp_bump(t)
    lean = 4 + 6 * v
    bob = 9 * abs(math.sin(ph))  # hips lowest at full stride
    x, y = WALK_X, ROAD_Y - 2
    # shadow
    c.drawOval(skia.Rect.MakeLTRB(x - 75, y - 9, x + 75, y + 11), P("#05071A", 0.45))
    c.save()
    c.translate(x, y)
    c.rotate(lean)
    hip_y = -128 + bob
    sh_y = hip_y - 92
    amp = 0.48
    back_c, front_c, boot_c = "#BFC6E6", "#F4F6FF", "#5A6390"
    stroke_leg, stroke_arm = 30, 22

    def leg(a, front):
        bend = 0.65 * max(0.0, math.sin(a / amp * math.pi / 2 * -1 + 0.0)) if False else 0
        return a

    # leg angles (rad, + = forward)
    aF, aB = amp * s1, -amp * s1
    # knee bend when the leg swings forward (moving forward phase)
    cF = math.cos(ph)
    bendF = 0.75 * max(0.0, cF) ** 1.5
    bendB = 0.75 * max(0.0, -cF) ** 1.5
    L1, L2 = 66, 62
    # back arm + back leg (behind body)
    limb(c, -4, sh_y + 6, -0.55 * s1 * 0.9, 50, -0.5, 46, P(back_c, 1, stroke=stroke_arm))
    limb(c, -6, hip_y, aB, L1, -bendB, L2, P(back_c, 1, stroke=stroke_leg), boot=P("#454C75"))
    # backpack
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-62, sh_y - 14, -22, hip_y - 14), 14, 14), P("#8C93C0"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-56, sh_y + 4, -40, sh_y + 40), 6, 6), P(MINT, 0.9))
    # torso
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34, sh_y - 18, 36, hip_y + 12), 30, 30), P(front_c))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34, hip_y - 14, 36, hip_y + 2), 6, 6), P("#C9CFEA"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(4, sh_y + 14, 26, sh_y + 34), 5, 5), P(RED, 0.9))
    # front leg
    limb(c, 4, hip_y, aF, L1, -bendF, L2, P(front_c, 1, stroke=stroke_leg), boot=P(boot_c))
    # helmet
    hx, hy = 6, sh_y - 52
    c.drawCircle(hx, hy, 46, P(front_c))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 2, hy - 24, hx + 42, hy + 18), 20, 20), P("#1E2457"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx + 2, hy - 20, hx + 38, hy + 14), 17, 17), P(MINT, 0.9))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx + 10, hy - 15, hx + 22, hy - 6), 4, 4), P(WHITE, 0.85))
    c.drawCircle(hx, hy, 45, P("#C9CFEA", 1, stroke=3))
    # front arm
    limb(c, 6, sh_y + 6, 0.55 * s1 * 0.9, 50, -0.55, 46, P(front_c, 1, stroke=stroke_arm))
    c.restore()
    # footstep dust puffs (half-cycles = foot plants), function of time only
    hc = gait(t) * 2
    direction = 1 if speed(t) >= 0 else -1
    for n in range(int(math.floor(hc)) - 3, int(math.floor(hc)) + 1):
        age = hc - n
        if age < 0 or age > 2.2:
            continue
        a = 0.35 * (1 - age / 2.2)
        px = x - direction * (10 + age * 55) + (n % 2) * 14
        c.drawCircle(px, y - 8 - age * 6, 8 + age * 9, P("#C7CCF0", a))


# ---------------------------------------------------------------- objects timeline
def obj_x(t, T, enter=1.0, x_hold=(740, 690), out=0.9):
    a, b = x_hold
    if t < T - enter:
        return None
    if t < T:
        return lerp(1400, a, eout((t - (T - enter)) / enter))
    if t < T + HOLD:
        return lerp(a, b, (t - T) / HOLD)
    if t < T + HOLD + out:
        return lerp(b, -520, ein((t - T - HOLD) / out))
    return None


def draw_objects(c, t):
    # Earth: at start and after rewind
    if t < 2.0:
        ex = lerp(150, -420, ein(seg(t, WALK_START, 1.9)))
        draw_earth(c, ex, 1040, 300)
    elif t >= REWIND_A + 0.1:
        ex = lerp(-420, 150, eout(seg(t, REWIND_A + 0.1, REWIND_B)))
        draw_earth(c, ex, 1040, 300)
    for name, _, T in STOPS[1:5]:
        x = obj_x(t, T)
        if x is None:
            continue
        if name == "moon":
            draw_moon(c, x, 990, 120)
        elif name == "sun":
            draw_sun(c, x + 20, 980, 165, t)
        elif name == "proxima":
            draw_proxima(c, x, 990, 80, t)
        elif name == "andromeda":
            draw_andromeda(c, x, 990, 1.25, t)
    # edge of the universe
    T = STOPS[5][2]
    if T - 1.0 <= t < REWIND_B:
        if t < T:
            xl = lerp(1250, 700, eout((t - (T - 1.0)) / 1.0))
        elif t < 12.45:
            xl = lerp(700, 680, (t - T) / (12.45 - T))
        elif t < REWIND_A:
            xl = lerp(680, 1010, ein(seg(t, 12.45, REWIND_A)) * 0.5 + ss(seg(t, 12.45, REWIND_A)) * 0.5)
        else:
            xl = lerp(1010, 1500, ein(seg(t, REWIND_A, REWIND_A + 0.4)))
        draw_edge(c, xl, t)


# ---------------------------------------------------------------- HUD
HOOK1, HOOK2 = "YOU'RE WALKING", "TO THE EDGE OF THE UNIVERSE."
F_H1_BIG = fit_size(HOOK1, TF_BLACK, 104, 960)
F_H2_BIG = fit_size(HOOK2, TF_BLACK, 104, 960)
F_H1_SMALL, F_H2_SMALL = 40, fit_size(HOOK2, TF_BLACK, 40, 900)


def draw_hook(c, t):
    dock = sss(seg(t, 0.62, 1.0))
    words1, words2 = HOOK1.split(" "), HOOK2.split(" ")
    allw = [(1, w) for w in words1] + [(2, w) for w in words2]
    # slam times: first word visible on frame 0
    times = [-0.16] + [0.0 + i * 0.07 for i in range(len(allw) - 1)]
    widx = 0
    for line, words, fbig, fsm, yb, ys, colr in [
        (1, words1, F_H1_BIG, F_H1_SMALL, 780, 108, WHITE),
        (2, words2, F_H2_BIG, F_H2_SMALL, 780 + F_H1_BIG * 0.98, 156, MINT)]:
        size = lerp(fbig, fsm, dock)
        y = lerp(yb, ys, dock)
        f = font(TF_BLACK, size)
        full = " ".join(words)
        x = W / 2 - text_w(full, f) / 2
        sp = f.measureText(" ")
        for w in words:
            idx = widx
            widx += 1
            u = seg(t, times[idx], times[idx] + 0.16)
            if u <= 0:
                x += f.measureText(w) + sp
                continue
            sc = lerp(1.7, 1.0, back_out(u, 1.2)) if dock == 0 else 1.0
            ww = f.measureText(w)
            c.save()
            c.translate(x + ww / 2, y - size * 0.35)
            c.scale(sc, sc)
            a = cl(u * 2)
            if dock < 1:
                c.drawString(w, -ww / 2, size * 0.35 + 5, f, P("#05071A", 0.6 * a, blur=8))
            c.drawString(w, -ww / 2, size * 0.35, f, P(colr, a))
            c.restore()
            x += ww + sp


F_NUM_SIZE = 190


def draw_counter(c, t):
    y = years_at(t)
    num, unit = fmt(y)
    # landing pop
    pop = 0.0
    for name, yrs, T in STOPS[1:]:
        if T - 0.02 <= t < T + 0.35:
            pop = math.sin(math.pi * seg(t, T - 0.02, T + 0.35)) * 0.13
    if REWIND_B - 0.02 <= t < REWIND_B + 0.3:
        pop = math.sin(math.pi * seg(t, REWIND_B - 0.02, REWIND_B + 0.3)) * 0.08
    size = F_NUM_SIZE
    f = font(TF_NUM, size)
    while text_w(num, f) > 980:
        size -= 4
        f = font(TF_NUM, size)
    cy = 470
    c.save()
    c.translate(W / 2, cy - size * 0.36)
    c.scale(1 + pop, 1 + pop)
    draw_text(c, num, 0, size * 0.36 + 6, f, P("#05071A", 0.6, blur=10))
    numc = GOLD if pop > 0.05 else WHITE
    draw_text(c, num, 0, size * 0.36, f, P(numc))
    c.restore()
    fu = font(TF_BOLD, 40 if len(unit) < 14 else 36)
    draw_text(c, unit, W / 2, cy + 70, fu, P(MINT), track=6)
    fi = font(TF_SEMI, 27)
    draw_text(c, "NONSTOP AT 5 KM/H (3 MPH)", W / 2, cy + 118, fi, P(GOLD, 0.9), track=1.5)


CAPS = [
    # (t0, t1, title, sub, title_color)
    (2.2, 3.55, "THE MOON", "Nonstop. No sleep. No snacks.", WHITE),
    (4.4, 5.75, "THE SUN", "Leave in ancient Egypt. Arrive today.", WHITE),
    (6.6, 7.95, "PROXIMA CENTAURI", "The first dinosaurs? Only 230 million years ago.", WHITE),
    (8.8, 10.15, "ANDROMEDA GALAXY", "40,000× the age of the universe.", WHITE),
    (11.0, 12.45, "EDGE OF THE OBSERVABLE UNIVERSE", "The last stars die out long before you arrive.", WHITE),
    (12.45, 13.88, "YOU'D NEVER ARRIVE.", "That edge is moving away faster than light.", MINT),
    (13.95, 15.2, None, "Maybe just stay home.", WHITE),
]


def draw_caption(c, t):
    for (t0, t1, title, sub, tc) in CAPS:
        if not (t0 <= t < t1):
            continue
        a_in = eout(seg(t, t0, t0 + 0.18))
        a_out = 1 - seg(t, t1 - 0.15, t1) if t1 < 15 else 1.0
        a = a_in * a_out
        dy = (1 - a_in) * 30
        if title:
            size = fit_size(title, TF_BLACK, 66, 980)
            f = font(TF_BLACK, size)
            shadow_text(c, title, W / 2, 1660 + dy, f, tc, a)
            fs = font(TF_SEMI, fit_size(sub, TF_SEMI, 38, 980))
            shadow_text(c, sub, W / 2, 1722 + dy, fs, "#D6D8F5", a)
        else:
            f = font(TF_XB, 58)
            shadow_text(c, sub, W / 2, 1700 + dy, f, WHITE, a)


def shake(t):
    amp = 0.0
    for T, A, d in [(STOPS[5][2], 14, 0.5), (0.0, 6, 0.25)]:
        if T <= t < T + d:
            amp += A * (1 - (t - T) / d)
    if amp == 0:
        return 0, 0
    return amp * math.sin(t * 91), amp * math.cos(t * 77)


def render(i):
    t = i / FPS
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx, sy = shake(t)
    c.save()
    c.translate(sx, sy)
    draw_bg(c, t)
    draw_speedlines(c, t)
    draw_objects(c, t)
    draw_road(c, t)
    draw_walker(c, t)
    c.restore()
    draw_counter(c, t)
    draw_hook(c, t)
    draw_caption(c, t)
    # flash on edge arrival
    T = STOPS[5][2]
    if T - 0.03 <= t < T + 0.3:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFF4DE", 0.38 * (1 - seg(t, T - 0.03, T + 0.3))))
    img = surf.makeImageSnapshot()
    arr = img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return arr


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        from PIL import Image
        out = sys.argv[2]
        times = [float(x) for x in sys.argv[3].split(",")]
        ims = [Image.fromarray(render(int(round(tt * FPS)) if tt < DUR else N - 1)[:, :, :3]) for tt in times]
        cols = min(5, len(ims))
        rows = (len(ims) + cols - 1) // cols
        sw, sh = W // 3, H // 3
        sheet = Image.new("RGB", (cols * sw, rows * sh), "black")
        for k, im in enumerate(ims):
            sheet.paste(im.resize((sw, sh)), ((k % cols) * sw, (k // cols) * sh))
        sheet.save(out)
    elif mode == "frame":
        from PIL import Image
        Image.fromarray(render(int(sys.argv[2]))[:, :, :3]).save(sys.argv[3])
    elif mode == "video":
        from multiprocessing import Pool
        out = sys.argv[2]
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for k, arr in enumerate(pool.imap(render, range(N), chunksize=3)):
                ff.stdin.write(arr.tobytes())
                if k % 60 == 0:
                    print("frame", k, flush=True)
        ff.stdin.close()
        ff.wait()
