"""C: What if Earth stopped spinning?"""
import math, random, sys
import skia
from flatkit import *
import walk2
walk2.ramp_bump = lambda t: (0.0, 0)
draw_astronaut = walk2.draw_astronaut

DUR = 15.0
HOR = 1330
STOP_T = 0.9
# (arrive t, seconds since stop)
KEYS = [(STOP_T, 0.0), (1.05, 1.0), (2.65, 60.0), (4.45, 86400.0), (6.25, 91.3 * 86400), (8.05, 273.9 * 86400)]
KHOLD = 0.75
SPACE_A, SPACE_B = 9.75, 13.75
RW_A, RW_B = 13.8, 14.55


def since(t):
    if t < STOP_T:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b, vb = KEYS[k]
        va = KEYS[k - 1][1]
        if t < a:
            return va
        if t < b:
            u = sss((t - a) / (b - a))
            if va <= 0:
                return vb * u
            return 10 ** lerp(math.log10(va), math.log10(vb), u)
    if t < RW_A:
        return KEYS[-1][1]
    if t < RW_B:
        u = sss(seg(t, RW_A, RW_B))
        return 0.0 if u >= 1 else 10 ** lerp(math.log10(KEYS[-1][1]), -1.3, u)
    return 0.0


def fmt_since(s):
    if s < 0.1:
        return "0", "SECONDS", 0.0, 0
    if s < 60:
        return f"{int(s)}", ("SECOND" if int(s) == 1 else "SECONDS"), s, 0
    if s < 3600:
        m = s / 60
        return f"{int(m)}", ("MINUTE" if int(m) == 1 else "MINUTES"), m, 0
    if s < 86400:
        h = s / 3600
        return f"{int(h)}", ("HOUR" if int(h) == 1 else "HOURS"), h, 0
    d = s / 86400
    if d < 60:
        return f"{int(d)}", ("DAY" if int(d) == 1 else "DAYS"), d, 0
    mo = d / 30.44
    return f"{int(round(mo)) if abs(mo - round(mo)) < 0.05 else int(mo)}", "MONTHS", mo, 0


def unit_age(t):
    u0 = fmt_since(since(t))[1]
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if fmt_since(since(tt))[1] != u0:
            return (k - 0.5) / 120
    return 9.0


# ---------------------------------------------------------------- ground scene
STARS = Stars(seed=44, ymax=HOR)
SPACE_STARS = Stars(seed=45)
HOOK = Hook("WHAT IF EARTH", "STOPPED SPINNING?")
_r = random.Random(12)
DEBRIS = [(_r.uniform(0, 1), _r.uniform(760, 1300), _r.uniform(6, 16), _r.choice(["#3DBE6B", "#8BD86A", "#C98A2E", "#E8ECFF"]), _r.uniform(0, 6))
          for _ in range(60)]
WINDL = [(_r.uniform(0, 1), _r.uniform(700, 1320), _r.uniform(140, 380)) for _ in range(34)]
HOUSES = [(560, 90, 70), (700, 110, 80), (850, 80, 64), (980, 100, 70)]
TREES = [(140, 70), (470, 90), (640, 60), (930, 75)]


def flung(t):
    """0..1 how hard the wind/inertia is pulling things east"""
    return ss(seg(t, STOP_T, STOP_T + 0.12)) * (1 - ss(seg(t, 3.9, 4.4)))


def sun_state(t):
    """(x, y, sky_mode 0=day 1=sunset 2=night)"""
    a = KEYS[3][0] + KHOLD          # 5.2: sun starts moving (1 day -> 3 months)
    b = KEYS[4][0]                  # 6.25 sunset
    if t >= RW_A or t < a:
        return 540, 820, 0.0
    if t < b:
        u = ss(seg(t, a, b))
        return lerp(540, 900, u), lerp(820, HOR + 40, u ** 1.6), u
    c, d = KEYS[4][0] + KHOLD, KEYS[5][0]   # night 7.0 -> sunrise 8.05
    if t < c:
        return 900, HOR + 80, 1 + ss(seg(t, b, b + 0.4))
    if t < d:
        u = ss(seg(t, 7.55, d))
        return lerp(170, 300, u), lerp(HOR + 80, HOR - 120, u), 2 - u
    u = ss(seg(t, d, d + 1.2))
    return lerp(300, 380, u), lerp(HOR - 120, 980, u), max(0.0, 1 - u * 1.2)


def sky_colors(mode):
    day = ("#3E6FD8", "#8EC2FF")
    sunset = ("#3B2A78", "#FF9A5A")
    night = ("#0B1030", "#1D1446")
    if mode <= 1:
        return mix(day[0], sunset[0], mode), mix(day[1], sunset[1], mode)
    return mix(sunset[0], night[0], mode - 1), mix(sunset[1], night[1], mode - 1)


def draw_tree(c, x, base, h, bend, t):
    sway = bend * (0.9 + 0.1 * math.sin(t * 30 + x))
    c.drawLine(x, base, x + sway * 30, base - h, P("#6B4A2E", 1, stroke=12))
    c.save(); c.translate(x + sway * 60, base - h); c.scale(1 + 0.25 * sway, 1 - 0.15 * sway)
    c.drawCircle(0, 0, 42, P("#2FA05A")); c.drawCircle(-14, -10, 26, P("#3DBE6B"))
    c.restore()


def draw_house(c, x, w, h, roof_off, wall="#E8ECFF"):
    base = HOR + 4
    c.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, base), P(wall))
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.38, base - h * 0.55, x + w * 0.62, base), P("#5A6390"))
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.1, base - h * 0.85, x + w * 0.3, base - h * 0.65), P(GOLD, 0.9))
    rx, ry, rot = roof_off
    c.save(); c.translate(x + w / 2 + rx, base - h + ry); c.rotate(rot)
    pth = skia.Path(); pth.moveTo(-w / 2 - 10, 0); pth.lineTo(0, -h * 0.5); pth.lineTo(w / 2 + 10, 0); pth.close()
    c.drawPath(pth, P(RED))
    c.restore()


def draw_ground_scene(c, t):
    sx, sy, mode = sun_state(t)
    top, bot = sky_colors(mode)
    c.drawRect(skia.Rect.MakeWH(W, H), lin_grad(0, 0, 0, HOR, [top, bot]))
    STARS.draw(c, t, scroll=t * 6, alpha=cl(mode - 1.2) * 1.0)
    # sun
    c.drawCircle(sx, sy, 150, P("#FFD27A", 0.35, blur=50))
    c.drawCircle(sx, sy, 72, P("#FFC93C")); c.drawCircle(sx - 10, sy - 10, 54, P("#FFE27A"))
    f = flung(t)
    # far hills
    pth = skia.Path(); pth.moveTo(0, HOR)
    for k in range(0, 23):
        x = k * 50
        pth.lineTo(x, HOR - 40 - 30 * math.sin(k * 0.7) - 20 * math.sin(k * 1.9))
    pth.lineTo(W, HOR); pth.close()
    c.drawPath(pth, P(mix("#3C5BB0", "#20285E", cl(mode - 0.6))))
    # trees + houses
    for (x, h) in TREES:
        draw_tree(c, x, HOR + 4, h + 60, f, t)
    roof_t = seg(t, 2.65, 3.6)
    for k, (x, w, h) in enumerate(HOUSES):
        off = (0, 0, 0)
        if roof_t > 0 and k % 2 == 1 and t < 4.6:
            u = roof_t
            off = (u * 900, -u * 220 - 30 * math.sin(u * 9), u * 260)
        draw_house(c, x, w, h, off)
    # ground
    c.drawRect(skia.Rect.MakeLTRB(0, HOR, W, H), lin_grad(0, HOR, 0, H, [mix("#2F8A55", "#1C3A3A", cl(mode - 0.6)), "#22184F", "#2A1F5C"]))
    c.drawLine(0, HOR + 2, W, HOR + 2, P("#5BD08A", 0.6 * (1 - cl(mode - 0.6)), stroke=4))
    # lamp post the astronaut grabs
    px = 330
    c.drawLine(px, HOR + 4, px, HOR - 300, P("#3A3F6E", 1, stroke=14))
    c.drawLine(px, HOR - 300, px + 50, HOR - 300, P("#3A3F6E", 1, stroke=10))
    c.drawCircle(px + 56, HOR - 290, 16, P(GOLD, 0.95 if mode > 1 else 0.5))
    # astronaut: stands; when flung, hangs sideways from the post like a flag
    grip = (px - 4, HOR - 200)
    if f > 0.02:
        ang = -84 * f + 7 * math.sin(t * 34) * f
        c.save(); c.translate(*grip); c.rotate(-ang * -1)
        c.translate(-grip[0], -grip[1])
        c.save(); c.translate(grip[0] - 220 + 10, 0)
        draw_astronaut(c, 220, t, 0.9 + 0.3 * math.sin(t * 40), MINT, scale=0.9, baton=False, shadow=False)
        c.restore()
        c.restore()
    else:
        land = back_out(seg(t, 4.4, 4.7), 2.0) if t > 4.3 else 1.0
        c.save(); c.translate(0, (1 - land) * -60)
        draw_astronaut(c, px - 70, t, 0.0, MINT, scale=0.9, baton=False, light=("#FFD27A", 0.4 * (1 - cl(mode - 1)), 1 if sx > px else -1))
        c.restore()
    # wind streaks + debris
    if f > 0.02:
        for (ph, y, L) in WINDL:
            x = ((ph + t * 3.2) % 1.4) * (W + 600) - 400
            c.drawLine(x, y, x + L, y, P(WHITE, 0.35 * f, stroke=4))
        for (ph, y, s, cc, rot) in DEBRIS:
            x = ((ph + t * 1.6) % 1.2) * (W + 300) - 150
            c.save(); c.translate(x, y + 20 * math.sin(t * 6 + rot)); c.rotate(t * 400 + rot * 57)
            rrect(c, -s, -s * 0.6, s, s * 0.6, s * 0.3, P(cc, 0.95 * f))
            c.restore()


# ---------------------------------------------------------------- space scene
def draw_space_scene(c, t):
    bg_gradient(c)
    SPACE_STARS.draw(c, t, scroll=t * 4)
    x, y, r = 540, 1030, 360
    c.drawCircle(-300, 700, 420, P("#FFC93C", 0.25, blur=160))   # sunlight from the left
    u = ss(seg(t, 10.0, 11.4)) * (1 - ss(seg(t, 11.9, 12.5)))      # ocean migration
    spin = 0.0 if t < 12.0 else (t - 12.0) * 0.6                    # spinning again
    c.drawCircle(x, y, r * 1.1, P("#3C8CFF", 0.2, blur=r * 0.12))
    c.drawCircle(x, y, r, P("#2D6FE8"))
    c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
    if u < 0.99:
        c.saveLayerAlpha(None, int(255 * (1 - u)))
        conts = [(-0.35, -0.35, 0.38, 0.26, -20), (0.25, -0.1, 0.3, 0.42, 25), (-0.15, 0.45, 0.32, 0.2, 10),
                 (0.55, 0.5, 0.2, 0.15, 0), (-0.7, 0.15, 0.18, 0.3, 0)]
        for (dx, dy, rx, ry, rot) in conts:
            xx = ((dx + spin + 1.6) % 3.2) - 1.6
            if abs(xx) > 1.45:
                continue
            sq = math.sqrt(max(0.05, 1 - min(1, abs(xx)) ** 2))
            c.save(); c.translate(x + xx * r, y + dy * r); c.rotate(rot)
            c.drawOval(skia.Rect.MakeLTRB(-rx * r * sq, -ry * r, rx * r * sq, ry * r), P("#3DBE6B"))
            c.restore()
        c.restore()
    if u > 0.01:
        c.saveLayerAlpha(None, int(255 * u))
        band = skia.Path()
        hh = 0.42 * r
        band.moveTo(x - r, y - hh)
        for k in range(0, 41):
            xx = x - r + 2 * r * k / 40
            band.lineTo(xx, y - hh - 18 * math.sin(k * 0.9) - 10 * math.sin(k * 2.3))
        for k in range(40, -1, -1):
            xx = x - r + 2 * r * k / 40
            band.lineTo(xx, y + hh + 18 * math.sin(k * 1.1) + 10 * math.sin(k * 2.7))
        band.close()
        c.drawPath(band, P("#3DBE6B"))
        c.drawPath(band, P("#2FA05A", 1, stroke=6))
        c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y - r * 0.82), P("#4FA3FF"))   # deeper polar oceans
        c.drawRect(skia.Rect.MakeLTRB(x - r, y + r * 0.82, x + r, y + r), P("#4FA3FF"))
        c.restore()
    c.drawCircle(x + r * 0.55, y + r * 0.05, r * 1.0, P(NAVY, 0.35))    # night side (right)
    c.restore()
    c.drawCircle(x, y, r - 3, P("#8FC4FF", 0.6, stroke=6))
    # equator + pole arrows during migration
    if u > 0.05:
        for sgn in (-1, 1):
            ax = x + 150
            c.drawLine(ax, y + sgn * 60, ax, y + sgn * 230, P(WHITE, 0.8 * u, stroke=8))
            pth = skia.Path(); pth.moveTo(ax - 18, y + sgn * 210); pth.lineTo(ax, y + sgn * 250); pth.lineTo(ax + 18, y + sgn * 210); pth.close()
            c.drawPath(pth, P(WHITE, 0.8 * u))
    # spin arrow when it spins again
    if t > 12.0:
        a = ss(seg(t, 12.0, 12.3))
        c.drawArc(skia.Rect.MakeLTRB(x - r - 50, y - 120, x + r + 50, y + 120), 20, 140, False, P(MINT, 0.85 * a, stroke=8))
        pth = skia.Path(); pth.moveTo(x - r - 66, y + 30); pth.lineTo(x - r - 40, y + 70); pth.lineTo(x - r - 20, y + 22); pth.close()
        c.drawPath(pth, P(MINT, 0.85 * a))
    c.drawRect(skia.Rect.MakeLTRB(0, 1500, W, H), lin_grad(0, 1500, 0, H, [("#1D1648", 0.0), ("#1D1648", 0.85), "#2A1F5C"]))


# ---------------------------------------------------------------- HUD
def draw_hud(c, t, scrim):
    if scrim > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 720), lin_grad(0, 0, 0, 720, [("#0B1030", 0.65 * scrim), ("#0B1030", 0.45 * scrim), ("#0B1030", 0.0)]))
    s_ = since(t)
    s, unit, m, dec = fmt_since(s_)
    moving = any(KEYS[k - 1][0] + (KHOLD if k > 1 else 0) < t < KEYS[k][0] for k in range(1, len(KEYS))) or RW_A < t < RW_B
    s2, u2, m2, _ = fmt_since(since(t + 1 / FPS))
    rate = abs(m2 - m) if u2 == unit else 0.0
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    slot_number(c, s, m, dec, W / 2, 470, 190, color=GOLD if pop > 0.05 else WHITE, rolling=moving, rate=rate, scale=1 + pop)
    unit_text(c, unit, W / 2, 540, unit_age(t))
    draw_text(c, "SINCE EARTH STOPPED", W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    if t < KEYS[3][0] - 0.1 and t >= STOP_T:
        sp = 1670 * ss(seg(t, STOP_T, STOP_T + 0.12))
        pill(c, f"YOUR SPEED  {int(round(sp, -1)):,} KM/H", W / 2, 640, accent=RED, glyph=lambda cc, x, y, a: cc.drawCircle(x, y, 8, P(RED)))
    elif t < STOP_T or t >= RW_B:
        pill(c, "ONE DAY = 24 HOURS", W / 2, 640, accent=MINT, glyph=lambda cc, x, y, a: cc.drawCircle(x, y, 8, P(GOLD)))
    else:
        pill(c, "ONE DAY = ONE YEAR", W / 2, 640, accent=GOLD, glyph=lambda cc, x, y, a: cc.drawCircle(x, y, 8, P(GOLD)))


CAPS = [
    (1.0, 2.55, "1 SECOND", "You keep going at 1,670 km/h. Faster than sound.", WHITE, "speed"),
    (2.65, 4.35, "1 MINUTE", "The air keeps going too. Supersonic winds.", WHITE, "wind"),
    (4.45, 6.15, "1 DAY", "The Sun hasn't moved. Still noon.", WHITE, "sun"),
    (6.25, 7.95, "3 MONTHS", "Finally... sunset.", WHITE, "sunset"),
    (8.05, 9.7, "9 MONTHS", "After 6 months of night: sunrise.", WHITE, "moonnight"),
    (9.85, 11.8, "EVENTUALLY", "Oceans flow to the poles. One giant continent.", WHITE, "continent"),
    (11.85, 13.75, "RELAX.", "It IS slowing down... by 1.8 ms per century.", MINT, "slow"),
    (13.85, 15.0, None, "See you tomorrow.", WHITE, "sun"),
]


def render(c, t):
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (STOP_T, 22, 0.6), (2.65, 6, 0.4)])
    space = ss(seg(t, SPACE_A - 0.15, SPACE_A + 0.25)) * (1 - ss(seg(t, SPACE_B - 0.1, SPACE_B + 0.25)))
    c.save(); c.translate(sx, sy)
    if space < 0.999:
        draw_ground_scene(c, t if t < SPACE_B else 0.0 if t >= RW_A else t)
    if space > 0.001:
        c.saveLayerAlpha(None, int(255 * space))
        # zoom-out feel: scale from big to normal
        k = lerp(1.6, 1.0, eout(seg(t, SPACE_A - 0.15, SPACE_A + 0.6)))
        c.save(); c.translate(540, 1030); c.scale(k, k); c.translate(-540, -1030)
        draw_space_scene(c, t)
        c.restore()
        c.restore()
    c.restore()
    # skid flash at the stop
    if STOP_T - 0.02 <= t < STOP_T + 0.25:
        c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, 0.45 * (1 - seg(t, STOP_T, STOP_T + 0.25))))
    if RW_A <= t < RW_B:
        kk = math.sin(math.pi * seg(t, RW_A, RW_B))
        for j in range(14):
            y = (j * 157 + t * 900) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 4), P(WHITE, 0.06 * kk))
        draw_text(c, "◀◀", 70, 760, font(TF_BLACK, 44), P(WHITE, 0.7 * kk), align="l")
    _, _, mode = sun_state(t)
    draw_hud(c, t, scrim=max(0.55, 1 - cl(mode)) * (1 - space) + space * 0.3)
    HOOK.draw(c, t)
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(110, 138.59, 164.81, 220, 277.18, 329.63), gain=0.10)
    A.thump(0.0, 0.7)
    for k in range(1, 5):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    # screech + crash at the stop
    A.sweep(STOP_T - 0.25, STOP_T + 0.1, 2400, 900, g=0.10, saw=True)
    A.thump(STOP_T, 0.9, 40, dec=0.6)
    A.rumble(STOP_T, 4.4, g=0.35, env=lambda u: (1 - u) ** 1.5)
    A.whoosh(STOP_T, 4.3, g=0.30, lo=400, hi=4000)
    A.thump(2.75, 0.35, 70)
    notes = [587.33, 659.25, 739.99, 880.0]
    for k, (kt, _) in enumerate(KEYS[2:]):
        A.chime(kt, notes[k % 4], g=0.10)
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0)
        if k > 2:
            A.whoosh(a, KEYS[k][0], g=0.10, lo=300, hi=2000)
    A.whoosh(SPACE_A - 0.2, SPACE_A + 0.6, g=0.18, lo=200, hi=2500)
    A.chime(11.85, 1046.5, g=0.09)
    A.sweep(RW_A, RW_B, 500, 2200, g=0.08, saw=True)
    A.chime(RW_B, 523.25, g=0.10, dec=1.0)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
