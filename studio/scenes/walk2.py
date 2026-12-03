"""v2: generations relay, log-zoom minimap, camera moves, per-stop lighting + icons, slot counter."""
import math, random, sys, subprocess
import skia
import walk as B
from walk import (W, H, FPS, DUR, N, ROAD_Y, WALK_X, P, col, cl, ss, sss, ein, eout, back_out, lerp, seg,
                  font, text_w, draw_text, fit_size, shadow_text, TF_BLACK, TF_XB, TF_BOLD, TF_SEMI, TF_NUM,
                  MINT, GOLD, RED, WHITE, STOPS, HOLD, RAMPS, WALK_START, REWIND_A, REWIND_B, HOUR_YR,
                  years_at, ramp_bump, speed, scroll, gait, limb)

ACCENTS = [MINT, GOLD, "#FF7AB6", "#7AB8FF", "#C38BFF", "#FF9F5A"]
STOP_ACCENT = {2: "#FF7AB6", 3: "#7AB8FF", 4: "#C38BFF", 5: "#FF9F5A"}
HAND_A, HAND_B = 3.2, 3.55          # relay handoff (gen 1 -> gen 2)
FX, FY = 590, 1170                 # camera focal point
GEN_YEARS = 25.0


# ---------------------------------------------------------------- numbers
def fmt2(y):
    """-> (text, unit, mantissa, decimals)"""
    if y <= 0:
        return "0", "HOURS", 0.0, 0
    hours = y / HOUR_YR
    if hours < 48:
        return f"{int(hours)}", ("HOUR" if int(hours) == 1 else "HOURS"), hours, 0
    days = y * 365.25
    if days < 730:
        return f"{int(days)}", ("DAY" if int(days) == 1 else "DAYS"), days, 0
    if y < 10:
        m = round(y, 1)
        return f"{m:.1f}", "YEARS", y, 1
    if y < 1e6:
        return f"{int(round(y)):,}", "YEARS", y, 0
    for sc, nm in [(1e18, "QUINTILLION"), (1e15, "QUADRILLION"), (1e12, "TRILLION"), (1e9, "BILLION"), (1e6, "MILLION")]:
        if y >= sc:
            v = y / sc
            if v < 10:
                s, d = f"{v:.1f}", 1
                if s.endswith(".0"):
                    s, d = s[:-2], 0
            else:
                s, d = f"{v:.0f}", 0
            return s, nm + " YEARS", v, d


def gen_at(t):
    return int(years_at(t) // GEN_YEARS) + 1


def fmt_gen(g):
    if g < 1e6:
        return f"#{g:,}"
    for sc, nm in [(1e18, "QUINTILLION"), (1e15, "QUADRILLION"), (1e12, "TRILLION"), (1e9, "BILLION"), (1e6, "MILLION")]:
        if g >= sc:
            v = g / sc
            return f"#{v:.1f} {nm}" if v < 100 else f"#{v:.0f} {nm}"


def unit_change_age(t):
    u0 = fmt2(years_at(t))[1]
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if fmt2(years_at(tt))[1] != u0:
            return (k - 0.5) / 120
    return 9.0


def unit_change_times():
    out, prev = [], None
    tt = 0.0
    while tt < DUR:
        u = fmt2(years_at(tt))[1]
        if prev is not None and u != prev:
            out.append(tt)
        prev = u
        tt += 1 / 600
    return out


# ---------------------------------------------------------------- camera
def zoom(t):
    z = 1.0
    for i in range(1, 5):
        T = STOPS[i][2]
        z += 0.075 * (ss(seg(t, T - 0.3, T + 0.1)) - ss(seg(t, T + HOLD - 0.1, T + HOLD + 0.35)))
    v, i = ramp_bump(t)
    if t < STOPS[5][2] - 0.3:
        z -= 0.07 * v
    T = STOPS[5][2]
    if t >= T - 0.3:
        punch = 0.08 * ss(seg(t, T - 0.3, T + 0.05))
        out = 0.43 * sss(seg(t, T + 0.15, 12.7))
        back = sss(seg(t, REWIND_A, REWIND_B))
        z = (1 + punch - out) * (1 - back) + 1.0 * back
    return z


def light_at(t):
    """(color, strength, direction) — direction +1 = light from the right"""
    best = ("#5AA0FF", 0.0, -1)
    cands = []
    if t < 2.0:
        ex = lerp(150, -420, ein(seg(t, WALK_START, 1.9)))
        cands.append(("#5AA0FF", 0.35 * cl(1 - abs(ex - 150) / 500), -1))
    elif t >= REWIND_A + 0.1:
        ex = lerp(-420, 150, eout(seg(t, REWIND_A + 0.1, REWIND_B)))
        cands.append(("#5AA0FF", 0.35 * cl(1 - abs(ex - 150) / 500), -1))
    LIGHTS = {"moon": ("#E3E9FF", 0.4), "sun": ("#FFB23E", 0.95), "proxima": ("#FF5A2E", 0.7), "andromeda": ("#B9A8FF", 0.6)}
    for name, _, T in STOPS[1:5]:
        x = B.obj_x(t, T)
        if x is None:
            continue
        colr, s = LIGHTS[name]
        cands.append((colr, s * cl(1 - abs(x - 720) / 650), 1))
    T = STOPS[5][2]
    if T - 1.0 <= t < REWIND_B:
        k = ss(seg(t, T - 1.0, T)) * (1 - ss(seg(t, 12.6, REWIND_A + 0.3)))
        cands.append(("#FF9A5A", 0.95 * k, 1))
    for cnd in cands:
        if cnd[1] > best[1]:
            best = cnd
    return best


# ---------------------------------------------------------------- walker v2
def accent_at(t):
    if t < HAND_A + 0.15:
        return MINT
    if REWIND_A <= t < REWIND_B - 0.05:
        return ACCENTS[int(t * 10) % 6]
    if t >= REWIND_B - 0.05:
        return MINT
    for i in range(1, 5):
        a = STOPS[i][2] + HOLD if i > 1 else HAND_B + 0.1
        b = STOPS[i + 1][2] - 0.15
        if a <= t < b:
            return ACCENTS[int(t * 10) % 6]
        if b <= t < (STOPS[i + 1][2] + HOLD if i < 4 else REWIND_A):
            return STOP_ACCENT[i + 1]
    return GOLD


def draw_astronaut(c, x, t, ph, accent, beard=0.0, alpha=1.0, scale=1.0, baton=False, light=None, lean_extra=0.0,
                   shadow=True):
    s1 = math.sin(ph)
    v, _ = ramp_bump(t)
    lean = 4 + 6 * v + lean_extra
    bob = 9 * abs(math.sin(ph))
    y = ROAD_Y - 2
    lc, ls, ld = light if light else ("#FFFFFF", 0.0, 1)
    if shadow:
        sl = 60 * ls
        c.drawOval(skia.Rect.MakeLTRB(x - 75 * scale - (sl if ld > 0 else 0), y - 9, x + 75 * scale + (sl if ld < 0 else 0), y + 11),
                   P("#05071A", 0.45 * alpha))
    lay = skia.Paint(Alphaf=alpha)
    c.saveLayer(skia.Rect.MakeLTRB(x - 200, y - 380, x + 200, y + 40), lay)
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    c.rotate(lean)
    hip_y = -128 + bob
    sh_y = hip_y - 92
    amp = 0.48
    back_c, front_c, boot_c = "#BFC6E6", "#F4F6FF", "#5A6390"
    aF, aB = amp * s1, -amp * s1
    cF = math.cos(ph)
    bendF = 0.75 * max(0.0, cF) ** 1.5
    bendB = 0.75 * max(0.0, -cF) ** 1.5
    L1, L2 = 66, 62
    limb(c, -4, sh_y + 6, -0.55 * s1 * 0.9, 50, -0.5, 46, P(back_c, 1, stroke=22))
    limb(c, -6, hip_y, aB, L1, -bendB, L2, P(back_c, 1, stroke=30), boot=P("#454C75"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-62, sh_y - 14, -22, hip_y - 14), 14, 14), P("#8C93C0"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-56, sh_y + 4, -40, sh_y + 40), 6, 6), P(accent, 0.95))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34, sh_y - 18, 36, hip_y + 12), 30, 30), P(front_c))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34, hip_y - 14, 36, hip_y + 2), 6, 6), P("#C9CFEA"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(4, sh_y + 14, 26, sh_y + 34), 5, 5), P(accent, 0.95))
    limb(c, 4, hip_y, aF, L1, -bendF, L2, P(front_c, 1, stroke=30), boot=P(boot_c))
    hx, hy = 6, sh_y - 52
    c.drawCircle(hx, hy, 46, P(front_c))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 2, hy - 24, hx + 42, hy + 18), 20, 20), P("#1E2457"))
    vis = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx + 2, hy - 20, hx + 38, hy + 14), 17, 17)
    c.drawRRect(vis, P(accent, 0.9))
    if beard > 0.01:   # grows inside the visor
        c.save()
        c.clipRRect(vis, doAntiAlias=True)
        top = hy + 13 - 15 * beard
        pth = skia.Path()
        pth.moveTo(hx + 2, top + 3)
        pth.quadTo(hx + 21, top - 7, hx + 40, top + 3)
        pth.lineTo(hx + 40, hy + 16)
        pth.lineTo(hx + 2, hy + 16)
        pth.close()
        c.drawPath(pth, P("#EDE7DA"))
        c.drawPath(pth, P("#BDB4A3", 1, stroke=2))
        c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx + 10, hy - 15, hx + 22, hy - 6), 4, 4), P(WHITE, 0.85))
    c.drawCircle(hx, hy, 45, P("#C9CFEA", 1, stroke=3))
    hand = limb(c, 6, sh_y + 6, 0.55 * s1 * 0.9, 50, -0.55, 46, P(front_c, 1, stroke=22))
    if baton:
        bx, by = hand
        c.save()
        c.translate(bx, by)
        c.rotate(-20 + 25 * s1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-6, -30, 6, 18), 6, 6), P(GOLD, 0.6, blur=6))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-5, -28, 5, 16), 5, 5), P(GOLD))
        c.restore()
    c.restore()
    # rim light: tint only the walker pixels on the light side
    if ls > 0.02:
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(x + 70 * ld * scale, 0), skia.Point(x - 30 * ld * scale, 0)], [col(lc, 0.75 * ls), col(lc, 0.0)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(skia.Rect.MakeLTRB(x - 200, y - 380, x + 200, y + 40), tint)
    c.restore()
    return hand


def draw_dust(c, t):
    hc = gait(t) * 2
    direction = 1 if speed(t) >= 0 else -1
    y = ROAD_Y - 2
    for n in range(int(math.floor(hc)) - 3, int(math.floor(hc)) + 1):
        age = hc - n
        if age < 0 or age > 2.2:
            continue
        a = 0.35 * (1 - age / 2.2)
        px = WALK_X - direction * (10 + age * 55) + (n % 2) * 14
        c.drawCircle(px, y - 8 - age * 6, 8 + age * 9, P("#C7CCF0", a))


def draw_walkers(c, t):
    light = light_at(t)
    # ghost trail of earlier generations during time-lapse (after the first handoff)
    v, i = ramp_bump(t)
    if v > 0.05 and t > HAND_B and t < REWIND_A:
        for k in range(4):
            p = (t * 280 + k * 110) % 440
            gx = WALK_X - 100 - p
            a = 0.38 * v * (1 - p / 440)
            ci = (int((t * 280 + k * 110) // 440) * 4 + k) % 6
            draw_astronaut(c, gx, t, gait(t) * 2 * math.pi + k * 1.3, ACCENTS[ci], alpha=a, scale=0.94, shadow=False)
    draw_dust(c, t)
    ph = gait(t) * 2 * math.pi
    if t < HAND_A:
        beard = ss(seg(t, 1.0, 2.3)) if t >= 0.9 else 0.0
        draw_astronaut(c, WALK_X, t, ph, MINT, beard=beard, baton=True, light=light)
        return
    if t < 3.95:
        # old walker (gen 1) stops, gets left behind, fades
        t_stop = HAND_A + 0.12
        ox = WALK_X if t < t_stop else WALK_X - (scroll(t) - scroll(t_stop))
        oph = gait(min(t, t_stop)) * 2 * math.pi
        oa = 1 - ss(seg(t, 3.45, 3.9))
        if oa > 0.01 and ox > -200:
            draw_astronaut(c, ox, t, oph, MINT, beard=1.0, alpha=oa, baton=t < 3.38, light=light, lean_extra=14 * seg(t, t_stop, t_stop + 0.2))
        nx = lerp(WALK_X - 230, WALK_X, eout(seg(t, HAND_A, HAND_B)))
        na = ss(seg(t, HAND_A, HAND_A + 0.12))
        draw_astronaut(c, nx, t, ph + 0.6, GOLD, alpha=na, baton=t >= 3.38, light=light, lean_extra=6 * (1 - seg(t, HAND_A, HAND_B)))
        return
    acc = accent_at(t)
    draw_astronaut(c, WALK_X, t, ph + 0.6 * (1 - seg(t, REWIND_A, REWIND_B)), acc, baton=True, light=light)


def draw_light_pool(c, t):
    lc, ls, ld = light_at(t)
    if ls < 0.03:
        return
    x = WALK_X + 330 * ld
    c.drawOval(skia.Rect.MakeLTRB(x - 420, ROAD_Y - 18, x + 420, ROAD_Y + 40), P(lc, 0.28 * ls, blur=22))


# ---------------------------------------------------------------- world (camera space)
def draw_road_wide(c, t):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, ROAD_Y), skia.Point(0, H)], [col("#221A55"), col("#35277A")]))
    c.drawRect(skia.Rect.MakeLTRB(-1400, ROAD_Y, W + 1400, H + 1400), p)
    c.drawLine(-1400, ROAD_Y + 2, W + 1400, ROAD_Y + 2, P("#5B63A8", 1, stroke=5, cap=False))
    sc = scroll(t)
    sp = abs(speed(t))
    stretch = min(1.0, sp / FPS / 120)
    period = 130
    off = sc % period
    for k in range(-12, W // period + 14):
        x = k * period - off
        L = 56 + stretch * 70
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, ROAD_Y + 24, L, 8), 4, 4),
                    P("#8E95D0", 0.55 * (1 - 0.5 * stretch)))


def draw_edge_v2(c, xl, t, z):
    top = FY + (640 - FY) / z
    bot = ROAD_Y
    c.saveLayer(skia.Rect.MakeLTRB(xl - 200, top - 60, xl + 2600, bot + 10), None)
    c.drawRect(skia.Rect.MakeLTRB(xl, top, xl + 2600, bot), P("#E86A3A"))
    hh = bot - top
    for (bx, by, br, bc) in B.CMB_BLOBS:
        for rep in range(2):
            wob = 1 + 0.08 * math.sin(t * 2 + bx)
            c.drawCircle(xl + 20 + bx + rep * 1100, top + by / 760 * hh, br * wob, P(bc, 0.75, blur=br * 0.3))
    edgep = skia.Path()
    for k in range(0, 61):
        yy = top + hh * k / 60
        xx = xl + 10 * math.sin(yy * 0.025 + t * 4)
        (edgep.moveTo if k == 0 else edgep.lineTo)(xx, yy)
    c.drawPath(edgep, P("#FFF1C9", 0.9, stroke=60, blur=30))
    c.drawPath(edgep, P("#FFFFFF", 1.0, stroke=8))
    fade = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, top - 60), skia.Point(0, top + 0.35 * hh)], [col("#000000", 0), col("#000000", 1)]))
    fade.setBlendMode(skia.BlendMode.kDstIn)
    c.drawRect(skia.Rect.MakeLTRB(xl - 200, top - 60, xl + 2600, bot + 10), fade)
    c.restore()


def draw_objects_v2(c, t, z):
    if t < 2.0:
        ex = lerp(150, -420, ein(seg(t, WALK_START, 1.9)))
        B.draw_earth(c, ex, 1040, 300)
    elif t >= REWIND_A + 0.1:
        ex = lerp(-420, 150, eout(seg(t, REWIND_A + 0.1, REWIND_B)))
        B.draw_earth(c, ex, 1040, 300)
    for name, _, T in STOPS[1:5]:
        x = B.obj_x(t, T)
        if x is None:
            continue
        if name == "moon":
            B.draw_moon(c, x, 990, 120)
        elif name == "sun":
            B.draw_sun(c, x + 20, 980, 165, t)
        elif name == "proxima":
            B.draw_proxima(c, x, 990, 80, t)
        elif name == "andromeda":
            B.draw_andromeda(c, x, 990, 1.25, t)
    T = STOPS[5][2]
    if T - 1.0 <= t < REWIND_B:
        if t < T:
            xl = lerp(1250, 700, eout((t - (T - 1.0)) / 1.0))
        elif t < 12.45:
            xl = lerp(700, 680, (t - T) / (12.45 - T))
        elif t < REWIND_A:
            xl = lerp(680, 1180, ein(seg(t, 12.45, REWIND_A)) * 0.5 + ss(seg(t, 12.45, REWIND_A)) * 0.5)
        else:
            xl = lerp(1180, 2200, ein(seg(t, REWIND_A, REWIND_A + 0.4)))
        draw_edge_v2(c, xl, t, z)


# ---------------------------------------------------------------- minimap (screen space)
MAP_X0, MAP_X1, MAP_Y = 110, 970, 1452
MARKERS = [("EARTH", 0.0, "#4C8DFF"), ("MOON", 384400, "#C9CCD8"), ("SUN", 1.496e8, "#FFC93C"),
           ("PROXIMA", 4.0175e13, "#FF6A3D"), ("ANDROMEDA", 2.4e19, "#B9A8FF"), ("EDGE", 4.4e23, "#FF9A5A")]
KM_PER_YR = 5 * 365.25 * 24


def sig3(x):
    if x <= 0:
        return 0
    p = 10 ** (math.floor(math.log10(x)) - 2)
    return round(x / p) * p


def fmt_dist(km):
    if km < 1e8:
        return f"{int(sig3(km)):,} KM"
    au = km / 1.496e8
    if au < 3000:
        return f"{sig3(au):,.0f} AU" if au >= 10 else f"{au:.1f} AU"
    ly = km / 9.4607e12
    if ly < 1:
        return f"{ly:.2f} LIGHT-YEARS"
    if ly < 1e6:
        return f"{int(sig3(ly)):,} LIGHT-YEARS"
    if ly < 1e9:
        return f"{sig3(ly) / 1e6:g} MILLION LIGHT-YEARS"
    return f"{sig3(ly) / 1e9:g} BILLION LIGHT-YEARS"


def draw_minimap(c, t):
    d = years_at(t) * KM_PER_YR
    D = max(d, 1500.0) * 1.35
    a_in = 1.0
    span = MAP_X1 - MAP_X0
    xyou = MAP_X0 + span * d / D
    c.drawLine(MAP_X0, MAP_Y, MAP_X1, MAP_Y, P("#454C8E", 1, stroke=6))
    if xyou > MAP_X0 + 1:
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [skia.Point(MAP_X0, 0), skia.Point(max(xyou, MAP_X0 + 2), 0)], [col(MINT, 0.25), col(MINT, 1.0)]))
        g.setStyle(skia.Paint.kStroke_Style)
        g.setStrokeWidth(6)
        g.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(MAP_X0, MAP_Y, xyou, MAP_Y, g)
    # tick marks give a sense of the scale
    for k in range(1, 10):
        x = MAP_X0 + span * k / 10
        c.drawLine(x, MAP_Y - 5, x, MAP_Y + 5, P("#5B63A8", 0.8, stroke=2))
    fl = font(TF_BOLD, 21)
    last_lab = -999
    for name, km, mc in MARKERS:
        x = MAP_X0 + span * km / D
        if x > MAP_X1 + 6:
            continue
        c.drawCircle(x, MAP_Y, 9, P(mc))
        c.drawCircle(x, MAP_Y, 9, P("#0B1030", 0.6, stroke=2))
        if x - last_lab > 120:
            al = "l" if x < MAP_X0 + 40 else ("r" if x > MAP_X1 - 40 else "c")
            xx = x - 8 if al == "l" else (x + 8 if al == "r" else x)
            draw_text(c, name, xx, MAP_Y + 38, fl, P("#B4B9E6", 0.95), align=al, track=1.5)
            last_lab = x
        elif name != "EARTH":
            pass
    acc = accent_at(t)
    c.drawCircle(xyou, MAP_Y, 20, P(acc, 0.35, blur=8))
    c.drawCircle(xyou, MAP_Y, 11, P(acc))
    c.drawCircle(xyou, MAP_Y, 11, P(WHITE, 1, stroke=3))
    fy = font(TF_XB, 22)
    draw_text(c, "YOU", xyou, MAP_Y - 24, fy, P(WHITE), track=2)
    fw = font(TF_SEMI, 20)
    draw_text(c, "MAP WIDTH  " + fmt_dist(D), MAP_X1, MAP_Y + 72, fw, P("#8088C4"), align="r", track=1)


# ---------------------------------------------------------------- icons
def icon(c, kind, cx, cy, s=1.0, a=1.0):
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    if kind == "zzz":
        for k, (dx, dy, sz) in enumerate([(-18, 14, 20), (-2, -2, 26), (16, -20, 32)]):
            f = font(TF_BLACK, sz)
            draw_text(c, "Z", dx, dy + sz * 0.35, f, P("#B9C2FF", a))
        c.drawLine(-30, 26, 30, -30, P(RED, a, stroke=7))
    elif kind == "pyramid":
        pth = skia.Path(); pth.moveTo(-34, 26); pth.lineTo(0, -28); pth.lineTo(34, 26); pth.close()
        c.drawPath(pth, P("#F2B84B", a))
        pth2 = skia.Path(); pth2.moveTo(0, -28); pth2.lineTo(34, 26); pth2.lineTo(8, 26); pth2.close()
        c.drawPath(pth2, P("#C98A2E", a))
        for yy in (-6, 10):
            c.drawLine(-20 + (yy + 28) * 0.1, yy, 4, yy, P("#C98A2E", 0.6 * a, stroke=2))
        c.drawLine(-40, 27, 40, 27, P("#C98A2E", a, stroke=3))
    elif kind == "dino":
        g = P("#7BD389", a)
        c.drawOval(skia.Rect.MakeLTRB(-22, -6, 14, 18), g)
        neck = skia.Path(); neck.moveTo(4, 2); neck.quadTo(16, -14, 18, -30); neck.lineTo(26, -30); neck.quadTo(24, -10, 12, 10); neck.close()
        c.drawPath(neck, g)
        c.drawOval(skia.Rect.MakeLTRB(16, -36, 34, -26), g)
        tail = skia.Path(); tail.moveTo(-20, 2); tail.quadTo(-34, 6, -42, 18); tail.quadTo(-30, 14, -18, 12); tail.close()
        c.drawPath(tail, g)
        for lx in (-16, -8, 0, 8):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(lx - 3, 10, lx + 4, 28), 3, 3), g)
    elif kind == "hourglass":
        c.drawLine(-22, -30, 22, -30, P("#E8ECFF", a, stroke=5))
        c.drawLine(-22, 30, 22, 30, P("#E8ECFF", a, stroke=5))
        frame = skia.Path(); frame.moveTo(-18, -28); frame.lineTo(18, -28); frame.lineTo(3, 0); frame.lineTo(18, 28)
        frame.lineTo(-18, 28); frame.lineTo(-3, 0); frame.close()
        c.drawPath(frame, P("#E8ECFF", 0.25 * a))
        c.drawPath(frame, P("#E8ECFF", a, stroke=3))
        sand = skia.Path(); sand.moveTo(-14, 26); sand.lineTo(14, 26); sand.lineTo(0, 10); sand.close()
        c.drawPath(sand, P(GOLD, a))
        sand2 = skia.Path(); sand2.moveTo(-9, -12); sand2.lineTo(9, -12); sand2.lineTo(0, -2); sand2.close()
        c.drawPath(sand2, P(GOLD, a))
    elif kind == "deadstar":
        for k in range(8):
            ang = k * math.pi / 4
            c.drawLine(22 * math.cos(ang), 22 * math.sin(ang), 32 * math.cos(ang), 32 * math.sin(ang), P("#8A8FB0", 0.7 * a, stroke=4))
        c.drawCircle(0, 0, 18, P("#6E6A80", a))
        c.drawCircle(-5, -5, 6, P("#8C86A0", a))
    elif kind == "house":
        roof = skia.Path(); roof.moveTo(-36, -2); roof.lineTo(0, -32); roof.lineTo(36, -2); roof.close()
        c.drawPath(roof, P(RED, a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-26, -4, 26, 30), 4, 4), P("#F4F6FF", a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-7, 8, 7, 30), 3, 3), P("#5A6390", a))
        c.drawRect(skia.Rect.MakeLTRB(12, 4, 22, 14), P(GOLD, a))
    elif kind == "runaway":
        for k in range(3):
            c.drawLine(-34 + k * 4, -14 + k * 14, -12 + k * 4, -14 + k * 14, P(WHITE, 0.5 * a, stroke=4))
        pth = skia.Path(); pth.moveTo(-4, -18); pth.lineTo(30, 0); pth.lineTo(-4, 18); pth.close()
        c.drawPath(pth, P("#FF9A5A", a))
    c.restore()


CAPS2 = [
    (2.2, 3.55, "THE MOON", "8.8 years. Nonstop. No sleep.", WHITE, "zzz"),
    (4.4, 5.75, "THE SUN", "Leave in ancient Egypt. Arrive today.", WHITE, "pyramid"),
    (6.6, 7.95, "PROXIMA CENTAURI", "The first dinosaurs? Only 230 million years ago.", WHITE, "dino"),
    (8.8, 10.15, "ANDROMEDA GALAXY", "40,000× the age of the universe.", WHITE, "hourglass"),
    (11.0, 12.45, "EDGE OF THE OBSERVABLE UNIVERSE", "The last stars die out long before you arrive.", WHITE, "deadstar"),
    (12.45, 13.88, "YOU'D NEVER ARRIVE.", "That edge is moving away faster than light.", MINT, "runaway"),
    (13.95, 15.2, None, "Maybe just stay home.", WHITE, "house"),
]


def draw_caption_v2(c, t):
    for (t0, t1, title, sub, tc, ic) in CAPS2:
        if not (t0 <= t < t1):
            continue
        a_in = eout(seg(t, t0, t0 + 0.18))
        a_out = 1 - seg(t, t1 - 0.15, t1) if t1 < 15 else 1.0
        a = a_in * a_out
        dy = (1 - a_in) * 30
        ipop = back_out(seg(t, t0 + 0.05, t0 + 0.35), 2.2)
        if title:
            size = fit_size(title, TF_BLACK, 64, 980 - 96)
            f = font(TF_BLACK, size)
            tw = text_w(title, f)
            total = 72 + 22 + tw
            x0 = W / 2 - total / 2
            icon(c, ic, x0 + 36, 1660 - size * 0.36 + dy, s=max(0.01, ipop), a=a)
            shadow_text(c, title, x0 + 94 + tw / 2, 1660 + dy, f, tc, a)
            fs = font(TF_SEMI, fit_size(sub, TF_SEMI, 38, 980))
            shadow_text(c, sub, W / 2, 1724 + dy, fs, "#D6D8F5", a)
        else:
            f = font(TF_XB, 58)
            tw = text_w(sub, f)
            total = 72 + 22 + tw
            x0 = W / 2 - total / 2
            icon(c, ic, x0 + 36, 1680 + dy, s=max(0.01, ipop), a=a)
            shadow_text(c, sub, x0 + 94 + tw / 2, 1700 + dy, f, WHITE, a)


# ---------------------------------------------------------------- counter v2 (slot roll + unit flip + gen badge)
def draw_counter_v2(c, t):
    y = years_at(t)
    s, unit, m, dec = fmt2(y)
    pop = 0.0
    for name, yrs, T in STOPS[1:]:
        if T - 0.02 <= t < T + 0.35:
            pop = math.sin(math.pi * seg(t, T - 0.02, T + 0.35)) * 0.13
    if REWIND_B - 0.02 <= t < REWIND_B + 0.3:
        pop = math.sin(math.pi * seg(t, REWIND_B - 0.02, REWIND_B + 0.3)) * 0.08
    ua = unit_change_age(t)
    upop = 0.06 * (1 - cl(ua / 0.25)) if ua < 0.25 else 0.0
    # rolling only while the numbers are moving
    v, _ = ramp_bump(t)
    rolling = (WALK_START < t < STOPS[5][2] and not any(STOPS[i][2] <= t < STOPS[i][2] + HOLD for i in range(1, 5))) \
              or (REWIND_A < t < REWIND_B)
    s2, unit2, m2, _ = fmt2(years_at(t + 1 / FPS))
    rate = abs(m2 - m) if unit2 == unit else 0.0   # mantissa change per frame
    size = 190
    f = font(TF_NUM, size)
    dig_w = max(f.measureText(str(k)) for k in range(10))

    def layout_w(sz):
        ff = font(TF_NUM, sz)
        dw = max(ff.measureText(str(k)) for k in range(10))
        return sum(dw if ch.isdigit() else ff.measureText(ch) for ch in s), ff, dw

    tw, f, dig_w = layout_w(size)
    while tw > 980:
        size -= 4
        tw, f, dig_w = layout_w(size)
    cy = 470
    numc = GOLD if pop > 0.05 else WHITE
    sc = 1 + pop + upop
    c.save()
    c.translate(W / 2, cy - size * 0.36)
    c.scale(sc, sc)
    # place values of each digit
    int_digits = sum(1 for ch in s.split(".")[0] if ch.isdigit())
    mr = m + (0.5 * 10 ** -dec if not rolling else 0)
    x = -tw / 2
    base = size * 0.36
    cap_h = size * 0.87
    k_int = 0
    after_dot = False
    clip = skia.Rect.MakeLTRB(-tw / 2 - 20, base - cap_h - 10, tw / 2 + 20, base + 12)
    c.save()
    c.clipRect(clip, skia.ClipOp.kIntersect, True)
    for ch in s:
        if not ch.isdigit():
            if ch == ".":
                after_dot = True
            wch = f.measureText(ch)
            c.drawString(ch, x, base + 6, f, P("#05071A", 0.6, blur=10))
            c.drawString(ch, x, base, f, P(numc))
            x += wch
            continue
        if after_dot:
            place = 10 ** -1
        else:
            place = 10 ** (int_digits - 1 - k_int)
            k_int += 1
        d = int(ch)
        frac = 0.0
        if rolling:
            cv = (mr / place)
            frac = cv - math.floor(cv)
        dr = rate / place      # digits per frame at this place
        blur = min(7.0, dr * 2.5) if rolling and dr > 0.5 else 0
        off = frac * (cap_h + 30)
        cxx = x + (dig_w - f.measureText(ch)) / 2
        p_main = P(numc, 0.9 if blur else 1.0, blur=blur)
        c.drawString(ch, cxx, base + 6 - off, f, P("#05071A", 0.6, blur=10))
        c.drawString(ch, cxx, base - off, f, p_main)
        if frac > 0.02:
            nd = str((d + 1) % 10)
            nx = x + (dig_w - f.measureText(nd)) / 2
            c.drawString(nd, nx, base - off + cap_h + 30, f, p_main)
        x += dig_w
    c.restore()
    c.restore()
    # unit with flip on change
    flip = eout(cl(ua / 0.16)) if ua < 0.16 else 1.0
    fu = font(TF_BOLD, 40 if len(unit) < 14 else 36)
    c.save()
    c.translate(W / 2, cy + 70 - 14)
    c.scale(1.0, max(0.02, flip))
    ucol = GOLD if ua < 0.3 else MINT
    draw_text(c, unit, 0, 14, fu, P(ucol), track=6)
    c.restore()
    fi = font(TF_SEMI, 27)
    draw_text(c, "NONSTOP AT 5 KM/H (3 MPH)", W / 2, cy + 116, fi, P(GOLD, 0.9), track=1.5)
    # generation badge
    g = gen_at(t)
    gtxt = "GENERATION " + fmt_gen(g)
    fg = font(TF_XB, 25)
    gw = text_w(gtxt, fg, 2)
    acc = accent_at(t)
    gp = 0.0
    if HAND_A + 0.2 <= t < HAND_A + 0.6:
        gp = math.sin(math.pi * seg(t, HAND_A + 0.2, HAND_A + 0.6)) * 0.15
    c.save()
    c.translate(W / 2, cy + 160)
    c.scale(1 + gp, 1 + gp)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-gw / 2 - 52, -24, gw / 2 + 24, 22), 23, 23)
    c.drawRRect(rr, P("#0B1030", 0.55))
    c.drawRRect(rr, P(acc, 0.9, stroke=3))
    # tiny person glyph
    c.drawCircle(-gw / 2 - 28, -8, 6, P(acc))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-gw / 2 - 36, 0, -gw / 2 - 20, 14), 5, 5), P(acc))
    draw_text(c, gtxt, 12 - 14, 9, fg, P(WHITE), track=2)
    c.restore()


# ---------------------------------------------------------------- render
def render(i):
    t = i / FPS
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx, sy = B.shake(t)
    z = zoom(t)
    c.save()
    c.translate(sx, sy)
    B.draw_bg(c, t)
    B.draw_speedlines(c, t)
    c.save()
    c.translate(FX, FY)
    c.scale(z, z)
    c.translate(-FX, -FY)
    draw_objects_v2(c, t, z)
    draw_road_wide(c, t)
    draw_light_pool(c, t)
    draw_walkers(c, t)
    c.restore()
    c.restore()
    draw_minimap(c, t)
    draw_counter_v2(c, t)
    B.draw_hook(c, t)
    draw_caption_v2(c, t)
    T = STOPS[5][2]
    if T - 0.03 <= t < T + 0.3:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFF4DE", 0.38 * (1 - seg(t, T - 0.03, T + 0.3))))
    img = surf.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        from PIL import Image
        out = sys.argv[2]
        times = [float(x) for x in sys.argv[3].split(",")]
        ims = [Image.fromarray(render(min(N - 1, int(round(tt * FPS))))[:, :, :3]) for tt in times]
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
                if k % 90 == 0:
                    print("frame", k, flush=True)
        ff.stdin.close()
        ff.wait()
