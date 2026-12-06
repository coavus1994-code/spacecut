"""v2 — You just jumped into Jupiter. There is no ground.
Shot list (story time s): space dive -> clouds + lightning -> Galileo probe dies -> sky becomes ocean ->
cutaway diagram with YOU pin -> core.  Rewind replays the story backwards (VHS) into frame 0.
Counter = pressure on you in multiples of Earth's sea-level air. Sourced keys: 1 bar cloud tops; Galileo lost
at ~23 bar / 152 C after ~58 min (NASA); metallic hydrogen ~2 million bar, 8,000-10,000 C (Juno/SwRI);
centre ~45 million bar, ~20,000 C (Juno/SwRI). Jupiter ~11x Earth's diameter. In-between values are a smooth
log interpolation (visual only)."""
import math, random, sys
import skia
from flatkit import *
from astro import draw_astro, blend

DUR = 15.0
KEYS = [(2.0, 1.0), (3.9, 23.0), (7.5, 2.0e6), (10.6, 4.5e7)]
KHOLD = 0.5
T_CORE = 10.6
RW_A, RW_B = 12.0, 14.45
S_CLOUD, S_PROBE, S_LIQ, S_CUT = 2.0, 3.9, 5.6, 7.3


def story(t):
    if t < RW_A:
        return t
    if t < RW_B:
        return lerp(RW_A, RW_B - DUR, sss(seg(t, RW_A, RW_B)))
    return t - DUR


def tau(s):
    if s < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b = KEYS[k][0]
        if s < a:
            return k - 1.0
        if s < b:
            u = (s - a) / (b - a)
            return (k - 1) + (ein(u) * 0.5 + u * 0.5 if k == 3 else ss(u))
    return 3.0


def pressure(tv):
    k = min(2, int(tv))
    return math.exp(lerp(math.log(KEYS[k][1]), math.log(KEYS[k + 1][1]), tv - k))


def camera(c, z, fx, fy):
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)


_rd = random.Random(31)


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
BUBBLES = [(_rd.uniform(40, W - 40), _rd.uniform(0, 2600), _rd.uniform(6, 26), _rd.uniform(0, 6.28)) for _ in range(54)]
FOG = [(_rd.uniform(-100, W + 100), _rd.uniform(0, 2600), _rd.uniform(500, 900), _rd.uniform(60, 140)) for _ in range(12)]
STARS = Stars(seed=12)
HOOK = Hook("YOU JUST JUMPED", "INTO JUPITER")

BANDS_J = [(-0.92, 0.10, "#E9D3AE"), (-0.78, 0.12, "#C98C58"), (-0.60, 0.10, "#F2E2C4"), (-0.44, 0.16, "#B9784A"),
           (-0.22, 0.12, "#EED8B2"), (-0.05, 0.14, "#D59A62"), (0.12, 0.12, "#F4E6CC"), (0.28, 0.18, "#C07A4C"),
           (0.50, 0.12, "#EAD2AA"), (0.66, 0.14, "#B7744A"), (0.83, 0.16, "#DDB98E")]


def draw_jupiter(c, x, y, r, t):
    c.drawCircle(x, y, r * 1.06, P("#FFD9A0", 0.16, blur=r * 0.06))
    c.drawCircle(x, y, r, P("#E3B27A"))
    c.save()
    pth = skia.Path(); pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    for k, (fy, fh, cc) in enumerate(BANDS_J):
        top = y + fy * r
        bp = skia.Path(); bp.moveTo(x - r, top)
        for j in range(41):
            xx = x - r + j * r / 20
            bp.lineTo(xx, top + r * 0.012 * math.sin(j * 0.9 + k + t * 0.6))
        for j in range(40, -1, -1):
            xx = x - r + j * r / 20
            bp.lineTo(xx, top + fh * r + r * 0.012 * math.sin(j * 0.7 + k * 2 - t * 0.5))
        bp.close()
        c.drawPath(bp, P(cc))
    # Great Red Spot
    gx, gy = x + r * 0.32, y + r * 0.36
    c.drawOval(skia.Rect.MakeLTRB(gx - r * 0.2, gy - r * 0.09, gx + r * 0.2, gy + r * 0.09), P("#F0D2B0"))
    c.drawOval(skia.Rect.MakeLTRB(gx - r * 0.16, gy - r * 0.065, gx + r * 0.16, gy + r * 0.065), P("#C8553A"))
    c.drawOval(skia.Rect.MakeLTRB(gx - r * 0.08, gy - r * 0.03, gx + r * 0.08, gy + r * 0.03), P("#E07A50"))
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.28)
    c.drawCircle(x, y, r - max(1.5, r * 0.006), P("#FFF1D8", 0.55, stroke=max(3, r * 0.012)))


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


# ---------------------------------------------------------------- shots
def shot_space(c, s, t):
    bg_gradient(c)
    STARS.draw(c, t, scroll=t * 10)
    q = max(0.0, s + 0.55)
    r = 430 * math.exp(3.6 * (q / 2.55) ** 2)
    cy = 1180 + (r - 430) * 0.9
    # two Galilean moons for scale/depth
    for (mx, my, mr, mc) in [(150, 820, 22, "#E8D27A"), (960, 760, 16, "#D8CFC2")]:
        k = cl(1 - q / 1.6)
        if k > 0:
            c.drawCircle(mx, my + q * 260, mr, P(mc, k)); planet_shadow(c, mx, my + q * 260, mr, a=0.3 * k)
    draw_jupiter(c, W / 2, cy, r, t)
    sc = lerp(0.36, 0.95, ss(cl(q / 2.55)))
    ay = lerp(930, 1060, ss(cl(q / 2.55)))
    heat = cl((q - 0.6) / 1.6)
    entry_trail(c, W / 2, ay - 70 * sc, sc, heat)
    draw_astro(c, W / 2 + 10 * math.sin(t * 2), ay, blend("leap", "spread", ss(cl(q / 0.8))), scale=sc,
               rot=8 * math.sin(t * 1.7), heat=heat * 0.7)
    # cloud wipe covering the cut into the atmosphere
    w = seg(s, 1.55, 2.0)
    if 0 < w < 1:
        for k in range(6):
            yy = lerp(H + 500, -900, ss(w)) + k * 260 - 300
            puff(c, (k * 397) % W, yy, 900, "#FFF3DE", "#E6C9A0", a=1.0, seed=k)


def shot_clouds(c, s, t, dark=0.0):
    """dark: 0 = sunlit cream deck, 1 = deep brown (used for the probe shot)"""
    top = mix("#F2DDBA", "#7A3A26", dark)
    bot = mix("#D49A64", "#3E1A1E", dark)
    bg_gradient(c, top, bot)
    sc = 2600 * (s - S_CLOUD) + 1400 * max(0.0, s - S_PROBE - KHOLD) * -0.3
    sc = 2600 * min(s - S_CLOUD, S_PROBE - S_CLOUD) + 900 * max(0.0, s - S_PROBE)
    flash = 0.0
    for lt in (2.55, 3.25, 4.75):
        if lt <= s < lt + 0.22:
            flash = max(flash, 1 - (s - lt) / 0.22)
    for li, (f, items) in enumerate(PUFFS):
        for (x, y0, w, seed) in items:
            y = (y0 - sc * f) % 3200 - 400
            base = mix(mix("#FFF4E0", "#E8B482", li * 0.25), mix("#9A4A2E", "#5A2420", li * 0.3), dark)
            shade = mix(base, "#5A2A20", 0.35)
            base = mix(base, "#FFFFFF", flash * 0.6 * (1 - li * 0.3))
            a = [0.55, 0.8, 0.95][li]
            puff(c, x, y, w, base, shade, a=a, seed=seed, blur=[3, 0, 6][li])
    return flash


def bolt(c, x, y, seed, a):
    rnd = random.Random(seed)
    pth = skia.Path(); pth.moveTo(x, y)
    for _ in range(8):
        x += rnd.uniform(-50, 50); y += rnd.uniform(28, 60)
        pth.lineTo(x, y)
    c.drawPath(pth, P("#BFEFFF", 0.6 * a, stroke=16, blur=10))
    c.drawPath(pth, P(WHITE, a, stroke=5))


def draw_probe(c, s, t):
    if s < S_PROBE - 1.2:
        return None
    if s < S_PROBE:
        y = 1040 + (S_PROBE - s) * 900
    else:
        y = 1040 - (s - S_PROBE) * 110
    x = 730 + 10 * math.sin(t * 1.7)
    dead = ss(seg(s, 4.15, 4.6))
    c.save(); c.translate(x, y); c.rotate(6 * math.sin(t * 2.1) + 28 * dead)
    # parachute: tears into two flapping halves when the probe dies
    for side in (-1, 1):
        c.save(); c.translate(side * 40 * dead, -40 * dead); c.rotate(side * 25 * dead)
        pth = skia.Path(); pth.moveTo(0, -260); pth.cubicTo(side * 80, -270, side * 110, -220, side * 110, -170)
        pth.lineTo(0, -170); pth.close()
        c.drawPath(pth, P(mix("#FFFFFF", "#8A8AA8", dead)))
        c.drawPath(pth, P(mix(RED, "#6A5A70", dead), 0.9, stroke=6) if False else P("#E8ECFF", 0.0))
        for k in range(3):
            c.drawLine(side * (k * 50), -170, 0, -40, P("#E8ECFF", 0.8 * (1 - dead), stroke=2.5))
        c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-110, -176, 110, -164), P(RED, 0.9 * (1 - dead)))
    sq = 1 - 0.25 * dead
    c.scale(1 + 0.15 * dead, sq)
    pr = skia.Path(); pr.moveTo(-55, -40); pr.lineTo(55, -40); pr.lineTo(36, 30); pr.lineTo(-36, 30); pr.close()
    c.drawPath(pr, P(mix("#E8C070", "#6A5A4A", dead)))
    c.drawRect(skia.Rect.MakeLTRB(-58, -50, 58, -36), P(mix("#F4F6FF", "#8A8AA0", dead)))
    c.drawCircle(0, -5, 10, P(mix(MINT, RED, dead)))
    c.restore()
    if 4.15 <= s < 4.8:
        rnd = random.Random(int(s * 30))
        for _ in range(10):
            ang = rnd.uniform(0, 6.28); d = rnd.uniform(30, 140) * seg(s, 4.15, 4.8)
            c.drawCircle(x + math.cos(ang) * d, y + math.sin(ang) * d, rnd.uniform(3, 7), P(GOLD, 1 - seg(s, 4.15, 4.8)))
    return x, y


def telemetry(c, s, t):
    a = cl((s - 3.3) / 0.25) * (1 - cl((s - 5.35) / 0.25))
    if a <= 0:
        return
    L, T_, R, B = 70, 730, 510, 900
    rrect(c, L, T_, R, B, 22, P("#0B1030", 0.82 * a))
    dead = s >= 4.15
    accent = RED if dead else MINT
    rrect(c, L, T_, R, B, 22, P(accent, 0.9 * a, stroke=3))
    draw_text(c, "NASA GALILEO PROBE", L + 24, T_ + 38, font(TF_XB, 24), P(WHITE, a), align="l", track=2)
    pth = skia.Path()
    for j in range(61):
        x = L + 24 + j * (R - L - 48) / 60
        tt = s * 2.2 - j * 0.035
        beat = 0.0
        if tt < 4.15 * 2.2:
            ph = tt % 1.0
            beat = (-34 if 0.10 < ph < 0.14 else 30 if 0.14 <= ph < 0.18 else 0)
        y = T_ + 102 + beat
        pth.lineTo(x, y) if j else pth.moveTo(x, y)
    c.drawPath(pth, P(accent, a, stroke=4))
    if dead and int(t * 4) % 2 == 0:
        draw_text(c, "SIGNAL LOST", (L + R) / 2, T_ + 140, font(TF_BLACK, 26), P(RED, a), track=3)


def shot_liquid(c, s, t):
    k = seg(s, S_LIQ, S_CUT)
    bg_gradient(c, mix("#5A1E2E", "#24103A", k), mix("#2E0F2A", "#120A26", k))
    sc = 900 * (s - S_LIQ) + 600 * t
    for (x, y0, w, h) in FOG:
        y = (y0 - sc * 0.8) % 2600 - 300
        c.drawOval(skia.Rect.MakeLTRB(x - w / 2, y - h / 2, x + w / 2, y + h / 2), P(mix("#C0506A", "#6A4AB0", k), 0.22 + 0.2 * k, blur=40))
    liq = ss(seg(s, S_LIQ + 0.5, S_LIQ + 1.3))
    for (x, y0, r, ph) in BUBBLES:
        y = (y0 - sc * 1.1) % 2600 - 200
        xx = x + 16 * math.sin(t * 2 + ph)
        rr = r * (0.6 + 0.6 * liq)
        c.drawCircle(xx, y, rr, P("#F0D8FF", 0.5 * liq, stroke=3))
        c.drawCircle(xx - rr * 0.35, y - rr * 0.35, rr * 0.22, P(WHITE, 0.6 * liq))
    # caustic ripples once it's a liquid
    for j in range(5):
        y = (j * 460 - sc * 0.5) % 2300 - 100
        pth = skia.Path(); pth.moveTo(-20, y)
        for i in range(23):
            pth.lineTo(i * 50, y + 22 * math.sin(i * 0.6 + t * 3 + j))
        c.drawPath(pth, P("#E8C8FF", 0.18 * liq, stroke=8))


R_MET, R_CORE = 0.70, 0.17


def depth_frac(s):
    tv = tau(s)
    if tv < 1:
        return 0.02 * tv
    if tv < 2:
        return 0.02 + 0.28 * (tv - 1)
    return 0.30 + 0.70 * (tv - 2)


CX, CY, CR = 540, 1135, 420


def shot_cutaway(c, s, t):
    bg_gradient(c)
    STARS.draw(c, t, scroll=t * 6)
    # Earth for scale (Jupiter is ~11x wider)
    ex, ey, er = 175, 790, CR / 11
    draw_earth(c, ex, ey, er, spin=t * 0.1)
    draw_text(c, "EARTH", ex, ey + er + 30, font(TF_XB, 22), P(WHITE, 0.9), track=3)
    draw_jupiter(c, CX, CY, CR, t)
    # cutaway wedge (top-right quadrant)
    open_ = ss(seg(s, S_CUT, S_CUT + 0.35))
    sweep = 90 * open_
    if sweep > 0.5:
        rect = lambda rr: skia.Rect.MakeLTRB(CX - rr, CY - rr, CX + rr, CY + rr)
        def wedge(rr, paint):
            pth = skia.Path(); pth.moveTo(CX, CY); pth.arcTo(rect(rr), -90, sweep, False); pth.close()
            c.drawPath(pth, paint)
        wedge(CR * 1.0, P("#F2DDBA"))
        wedge(CR * 0.965, lin_grad(CX, CY - CR, CX, CY, ["#B8693E", "#6A2A2E"]))
        wedge(CR * R_MET, P("#5A5AA8"))
        # electric shimmer in the metallic layer
        c.save()
        pth = skia.Path(); pth.moveTo(CX, CY); pth.arcTo(rect(CR * R_MET), -90, sweep, False); pth.close()
        c.clipPath(pth, doAntiAlias=True)
        for k in range(6):
            rr = CR * (R_CORE + (R_MET - R_CORE) * (k + 0.5) / 6)
            c.drawCircle(CX, CY, rr, P("#B8B4FF", 0.25 + 0.15 * math.sin(t * 6 + k), stroke=5))
        rnd = random.Random(int(t * 10))
        for _ in range(2):
            ang = math.radians(rnd.uniform(-85, -5)); rr = CR * rnd.uniform(0.3, 0.6)
            x, y = CX + math.cos(ang) * rr, CY + math.sin(ang) * rr
            bp = skia.Path(); bp.moveTo(x, y)
            for _j in range(4):
                x += rnd.uniform(-22, 22); y += rnd.uniform(-22, 22); bp.lineTo(x, y)
            c.drawPath(bp, P("#DFF6FF", 0.8, stroke=3))
        c.restore()
        wedge(CR * R_CORE * 1.5, P("#FF8A3C", 0.35))
        wedge(CR * R_CORE, rad_grad(CX, CY, CR * R_CORE, ["#FFF6DA", "#FFD27A", "#FF8A3C"]))
        # layer tags along the wedge's vertical edge
        la = ss(seg(s, S_CUT + 0.25, S_CUT + 0.6))
        for (rf, name) in [(0.985, "CLOUDS"), (0.83, "LIQUID HYDROGEN"), (0.44, "METALLIC HYDROGEN"), (0.0, "CORE")]:
            yy = CY - CR * rf + (16 if rf > 0.9 else 0) - (CR * R_CORE * 0.5 if rf == 0 else 0)
            f_ = font(TF_XB, 19)
            tw = text_w(name, f_, 1.5)
            rrect(c, CX + 10, yy - 15, CX + 30 + tw, yy + 15, 10, P("#0B1030", 0.7 * la))
            draw_text(c, name, CX + 20, yy + 7, f_, P(WHITE, la), align="l", track=1.5)
        # wedge edges
        c.drawLine(CX, CY, CX, CY - CR, P(WHITE, 0.7, stroke=3))
        ang = math.radians(-90 + sweep)
        c.drawLine(CX, CY, CX + math.cos(ang) * CR, CY + math.sin(ang) * CR, P(WHITE, 0.7, stroke=3))
    # YOU pin on the -45 deg radius
    d = depth_frac(s)
    ang = math.radians(-32)
    rr = CR * (1 - d)
    px_, py_ = CX + math.cos(ang) * rr, CY + math.sin(ang) * rr
    sx_, sy_ = CX + math.cos(ang) * CR, CY + math.sin(ang) * CR
    pa = ss(seg(s, S_CUT + 0.2, S_CUT + 0.45))
    if pa > 0:
        n = int(max(1, (1 - (rr / CR)) * 40))
        for j in range(n):
            u0, u1 = j / n, (j + 0.5) / n
            c.drawLine(lerp(sx_, px_, u0), lerp(sy_, py_, u0), lerp(sx_, px_, u1), lerp(sy_, py_, u1), P(MINT, pa, stroke=5))
        pulse = (t * 1.6) % 1.0
        c.drawCircle(px_, py_, 14 + 34 * pulse, P(MINT, pa * (1 - pulse), stroke=4))
        c.drawCircle(px_, py_, 14, P(MINT, pa)); c.drawCircle(px_, py_, 14, P(WHITE, pa, stroke=4))
        rrect(c, px_ + 22, py_ - 62, px_ + 112, py_ - 22, 14, P(MINT, pa))
        draw_text(c, "YOU", px_ + 67, py_ - 32, font(TF_BLACK, 26), P(NAVY, pa), track=2)
    # boundary flash when you cross into metal
    bf = math.sin(math.pi * seg(s, 7.45, 8.0))
    if bf > 0 and sweep > 0.5:
        c.drawCircle(CX, CY, CR * R_MET, P("#DFF6FF", bf, stroke=8, blur=6))
    return px_, py_


def shot_core(c, s, t):
    bg_gradient(c, "#FF9A4A", "#FFE3A8")
    cy = 1700
    for k in range(5):
        rr = 1300 - k * 180 + 30 * math.sin(t * 3 + k)
        c.drawCircle(W / 2, cy + 400, rr, P(mix("#FFB060", "#FFFFFF", k / 5), 0.35 + 0.1 * k, blur=30))
    rnd = random.Random(5)
    for k in range(18):
        x = rnd.uniform(0, W); y0 = rnd.uniform(0, 2000); r = rnd.uniform(30, 90)
        y = (y0 - t * 200) % 2000
        c.drawCircle(x, y, r * (0.8 + 0.2 * math.sin(t * 3 + k)), P("#FFF6DA", 0.35, blur=18))
    for j in range(6):
        y = 760 + j * 140
        pth = skia.Path(); pth.moveTo(-20, y)
        for i in range(23):
            pth.lineTo(i * 50, y + 10 * math.sin(i * 0.8 + t * 6 + j))
        c.drawPath(pth, P(WHITE, 0.18, stroke=4))


# ---------------------------------------------------------------- frame
def draw_world(c, s, t):
    if s < S_CLOUD:
        shot_space(c, s, t)
        return
    if s < S_CUT:
        c.save()
        z, fx, fy = 1.0, W / 2, 1100
        if s >= S_PROBE - 0.3 and s < S_LIQ:
            z = 1 + 0.28 * math.sin(math.pi * seg(s, S_PROBE - 0.3, S_LIQ))
            fx, fy = 700, 1000
        camera(c, z, fx, fy)
        if s < S_LIQ:
            dark = ss(seg(s, 3.4, 4.6)) * 0.85
            flash = shot_clouds(c, s, t, dark)
            if flash > 0:
                bolt(c, 260 if s < 3 else (820 if s < 4 else 300), 740, int(s * 3), flash)
            pr = draw_probe(c, s, t)
            ax = lerp(W / 2, 360, ss(seg(s, 3.3, 3.9))) if s < 4.9 else lerp(360, W / 2, ss(seg(s, 4.9, 5.6)))
            heat = 0.0
        else:
            # cross-fade from the probe shot's colours
            shot_liquid(c, s, t)
            ax = W / 2
            heat = 0.25 + 0.6 * seg(s, S_LIQ, S_CUT)
            flash = 0.0
        ay = 1120 + 18 * math.sin(t * 2.1)
        glow = ("#FFFFFF", 0.7 * flash, -1) if flash > 0 else None
        draw_astro(c, ax + 20 * math.sin(t * 1.3), ay, blend("spread", "leap", 0.15 + 0.15 * math.sin(t * 3)), scale=0.95,
                   rot=12 * math.sin(t * 1.1) + (40 * math.sin(t * 0.9) if s < S_PROBE else 0), heat=heat, glow=glow)
        if s >= S_LIQ - 0.25 and s < S_LIQ:
            pass
        c.restore()
        if flash > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P("#FFFFFF", 0.35 * flash))
        if S_PROBE <= s < S_LIQ + 0.2:
            telemetry(c, s, t)
        # brown -> crimson blend at the probe/liquid seam
        bl = seg(s, S_LIQ - 0.35, S_LIQ)
        if 0 < bl < 1 and s < S_LIQ:
            c.drawRect(skia.Rect.MakeWH(W, H), P("#5A1E2E", bl))
        return
    if s < T_CORE:
        c.save()
        d = depth_frac(s)
        ang = math.radians(-32)
        px_, py_ = CX + math.cos(ang) * CR * (1 - d), CY + math.sin(ang) * CR * (1 - d)
        zin = 3.2 * (1 - ss(seg(s, S_CUT, S_CUT + 0.6)))
        zcore = ein(seg(s, 9.95, T_CORE)) * 7
        z = 1 + zin + zcore
        if zcore > 0:
            camera(c, z, CX, CY)
        else:
            camera(c, z, px_, py_)
        shot_cutaway(c, s, t)
        c.restore()
        f = 1 - seg(s, S_CUT, S_CUT + 0.18)
        if f > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, 0.85 * f))
        if s > 10.3:
            c.drawRect(skia.Rect.MakeWH(W, H), P("#FFE3A8", seg(s, 10.3, T_CORE)))
        return
    shot_core(c, s, t)
    sink = seg(s, T_CORE, 12.0)
    draw_astro(c, W / 2 + 20 * math.sin(t * 1.5), lerp(1060, 1180, sink), "spread", scale=0.85, rot=10 * math.sin(t),
               heat=1.0)


# ---------------------------------------------------------------- HUD
LAYER_NAMES = [(0.55, "AMMONIA CLOUDS"), (1.35, "THICK, HOT GAS"), (1.95, "LIQUID HYDROGEN"), (2.62, "METALLIC HYDROGEN"),
               (9.0, "THE CORE")]


def layer_name(tv):
    for lim, n in LAYER_NAMES:
        if tv < lim:
            return n
    return LAYER_NAMES[-1][1]


def layer_age(t):
    n0 = layer_name(tau(story(t)))
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if layer_name(tau(story(tt))) != n0:
            return (k - 0.5) / 120
    return 9.0


def draw_hud(c, t, s):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 720), lin_grad(0, 0, 0, 720, [("#0B1030", 0.8), ("#0B1030", 0.55), ("#0B1030", 0.0)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, W, H), lin_grad(0, 1520, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.7), ("#0B1030", 0.88)]))
    tv = tau(s)
    pv = pressure(tv)
    moving = (KEYS[0][0] < s < T_CORE and not any(kt <= s < kt + KHOLD for kt, _ in KEYS[1:-1])) or RW_A < t < RW_B
    rate = abs(pressure(tau(story(t + 1 / FPS))) - pv)
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    colr = GOLD if pop > 0.05 else (RED if tv > 1.9 and t < RW_A else WHITE)
    slot_number(c, f"{round(pv):,}", pv, 0, W / 2, 470, 190, color=colr, rolling=moving, rate=rate, scale=1 + pop)
    unit_text(c, "× EARTH'S AIR PRESSURE", W / 2, 540, 9.0)
    draw_text(c, "PUSHING ON YOU", W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    age = layer_age(t)
    lp = math.sin(math.pi * cl(age / 0.35)) * 0.14 if age < 0.35 else 0.0
    pill(c, layer_name(tv), W / 2, 640, accent=mix(MINT, RED, cl((tv - 1.5) / 1.2)), pop=lp,
         glyph=lambda cc, x, y, a: icon(cc, "jupiter", x, y, s=0.36))


CAPS = [
    (1.05, 1.95, "THERE IS NO GROUND.", "Jupiter is gas. All the way down.", WHITE, "jupiter"),
    (2.05, 3.85, "LAYER 1: CLOUDS", "Ammonia ice... then lightning storms.", WHITE, "wind"),
    (3.95, 5.5, "NASA'S PROBE DIED HERE", "Galileo, 1995. 58 minutes in. 152 °C.", GOLD, "probe"),
    (5.65, 7.25, "THE SKY TURNS INTO AN OCEAN", "No surface. The gas just gets thicker...", WHITE, "wave"),
    (7.55, 9.1, "HYDROGEN TURNS TO METAL", "Up to 10,000 °C. Hotter than the Sun's surface.", WHITE, "sun"),
    (9.15, 10.5, "STILL FALLING...", "Jupiter is 11× wider than Earth.", WHITE, "earth"),
    (10.65, 12.0, "THE CORE", "45 million × Earth's air. About 20,000 °C.", GOLD, "boom"),
    (12.05, 15.0, "STILL WANT TO JUMP?", "Even the core might not be solid.", MINT, None),
]


def render(c, t):
    s = story(t)
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (1.9, 10, 0.4), (2.55, 8, 0.3), (3.25, 8, 0.3), (4.15, 12, 0.5), (7.5, 8, 0.5),
                          (T_CORE, 26, 0.9)])
    c.save(); c.translate(sx, sy)
    draw_world(c, s, t)
    c.restore()
    if T_CORE - 0.05 <= t < 11.6:
        c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, (1 - seg(t, T_CORE + 0.05, 11.6)) * 0.9))
    if RW_A <= t < RW_B:
        k = math.sin(math.pi * seg(t, RW_A, RW_B))
        for j in range(16):
            y = (j * 137 + t * 1100) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 5), P(WHITE, 0.08 * k))
        c.drawRect(skia.Rect.MakeWH(W, H), P("#7EF0C8", 0.05 * k))
        draw_text(c, "◀◀  REWIND", 60, 772, font(TF_BLACK, 34), P(WHITE, 0.75 * k), align="l", track=2)
    draw_hud(c, t, s)
    HOOK.draw(c, t)
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR, seed=8)
    A.pad(freqs=(87.31, 130.81, 174.61, 207.65, 261.63, 392.0), gain=0.09)
    A.thump(0.0, 0.75)
    for k in range(1, 5):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    A.rumble(0.3, 2.0, g=0.3, env=lambda u: u ** 1.5)          # entry roar
    A.whoosh(1.5, 2.15, g=0.35, lo=300, hi=3000)               # punch through the cloud deck
    A.thump(1.95, 0.5, 45)
    A.whoosh(2.1, 3.9, g=0.18, lo=250, hi=1800)
    for lt in (2.55, 3.25):                                     # lightning cracks
        A.tick(lt, 0.25, 3200); A.thump(lt + 0.02, 0.45, 70, dec=0.15); A.rumble(lt, lt + 0.7, g=0.25, env=lambda u: (1 - u) ** 2)
    for k in range(5):                                          # telemetry beeps, then flatline
        A.beep(3.35 + k * 0.16, 1320, 0.05, 0.06)
    A.beep(4.15, 1320, 0.8, 0.07)
    A.thump(4.15, 0.45, 55); A.whoosh(4.1, 4.6, g=0.15, lo=600, hi=4000)
    for (kt, _) in KEYS[1:-1]:
        A.chime(kt, 659.25 if kt < 6 else 784, g=0.07, dec=0.6)
    for k in range(10):                                         # liquid blubs
        A.thump(5.8 + k * 0.17, 0.1, 110 + 35 * (k % 3), dec=0.07)
    A.whoosh(7.2, 7.5, g=0.25, lo=800, hi=5000)                  # cut to diagram
    A.thump(7.5, 0.4, 50)
    rnd = random.Random(3)
    t = 7.6
    while t < T_CORE:
        A.tick(t, 0.08, rnd.choice([1800, 2600, 3400]))
        t += rnd.uniform(0.07, 0.25)
    A.rumble(8.6, T_CORE, g=0.35, env=lambda u: u ** 2)
    A.whoosh(9.95, T_CORE + 0.05, g=0.3, lo=200, hi=3000)
    A.thump(T_CORE, 1.0, 38, dec=0.9)
    A.rumble(T_CORE, T_CORE + 1.6, g=0.5, env=lambda u: (1 - u) ** 2)
    A.sweep(RW_A, RW_B, 500, 2200, g=0.08, saw=True)
    A.chime(RW_B, 523.25, g=0.10, dec=1.0)
    A.chime(RW_B + 0.12, 659.25, g=0.07, dec=1.0)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
