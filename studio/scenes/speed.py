"""How fast are you moving right now?  You stand on Earth scrolling your phone; the camera pulls out
through four nested motions, then snaps back to you feeling nothing.
Speeds (each relative to its own parent, they do NOT simply add up):
  Earth's spin at the equator  ~1,670 km/h (~1,040 mph)            [Space.com, Big Think]
  Earth around the Sun          ~107,000 km/h (~30 km/s, ~66,500 mph) [Space.com]
  Sun around the galaxy         ~220 km/s ~ 800,000 km/h (~500,000 mph); one lap ~230 Myr (220-250) [Big Think, SciAm]
  Local Group vs the cosmic microwave background  627 km/s ~ 2,260,000 km/h (~1.4 million mph) [SciAm]
Pill timer: km travelled around the Sun since frame 0 (29.8 km/s).
Loop: the last scene is the opening framing again (you + phone on the little Earth), and the closing line
"...you think you're sitting still" hands over to the hook."""
import math, random, sys
import skia
from flatkit import *
from astro import draw_astro, blend, POSES

DUR = 15.0
EC = (540.0, 1330.0)     # Earth centre in the opening framing
ER = 240.0
SA = 0.9                 # astronaut scale
SUNC = (540.0, 1150.0)   # Sun centre in the solar-system framing
GALC = (540.0, 1150.0)   # galaxy centre
GR = 460.0               # galaxy radius
E_ORB, E_R = 360.0, 32.0 # Earth orbit radius / Earth radius in the solar system view
ORB_Y = 0.62             # orbit ellipse flattening
MW_D = (400.0, 1170.0)   # Milky Way position in the last space view
MW_S = 0.42              # its scale there

# stage windows
AB = (3.0, 3.9)
BC = (6.9, 7.9)
CD = (10.3, 11.2)
WARP = (13.15, 13.5)

KEYS = [(1.2, 0.0), (2.35, 1670.0), (3.1, 1670.0), (4.1, 107000.0), (7.0, 107000.0), (8.0, 800000.0),
        (10.4, 800000.0), (11.4, 2260000.0)]
T_FEEL = 13.45
MPH = [(0.0, "≈ 1,040 MPH"), (3.6, "≈ 66,500 MPH"), (7.5, "≈ 500,000 MPH"), (10.9, "≈ 1.4 MILLION MPH"),
       (T_FEEL, "WHAT YOU FEEL")]


def speed(t):
    if t >= T_FEEL:
        return 0.0
    if t < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a, va = KEYS[k - 1]
        b, vb = KEYS[k]
        if t < b:
            if va == vb:
                return va
            u = ss(seg(t, a, b))
            if va <= 0:
                return vb * u
            return math.exp(lerp(math.log(va), math.log(vb), u))
    return KEYS[-1][1]


def rolling(t):
    if t >= T_FEEL:
        return False
    return any(KEYS[k - 1][0] < t < KEYS[k][0] and KEYS[k - 1][1] != KEYS[k][1] for k in range(1, len(KEYS)))


def landed(t):
    """time since the counter last arrived at a value (for pops)"""
    best = 99.0
    for (kt, v) in [KEYS[k] for k in (1, 3, 5, 7)] + [(T_FEEL, 0.0)]:
        if t >= kt:
            best = min(best, t - kt)
    return best


def stage(t):
    """-> name, transition progress"""
    if t < AB[0]:
        return "A", 0.0
    if t < AB[1]:
        return "AB", seg(t, *AB)
    if t < BC[0]:
        return "B", 0.0
    if t < BC[1]:
        return "BC", seg(t, *BC)
    if t < CD[0]:
        return "C", 0.0
    if t < CD[1]:
        return "CD", seg(t, *CD)
    if t < WARP[1] - 0.05:
        return "D", 0.0
    return "A", 0.0


# ---------------------------------------------------------------- Earth + you
def loop_t(t):
    return t if t > 7 else t + DUR      # continuous across the loop seam


CONTS = [   # irregular flat continents = a few overlapping ovals each
    (-0.4, -0.5, [(0, 0, 0.3, 0.2, -15), (0.18, 0.15, 0.2, 0.22, 20), (-0.2, 0.12, 0.14, 0.12, 0)]),
    (0.5, 0.05, [(0, 0, 0.18, 0.34, 12), (0.1, -0.28, 0.2, 0.14, -10), (-0.06, 0.3, 0.1, 0.12, 0)]),
    (1.35, -0.35, [(0, 0, 0.34, 0.18, 8), (0.2, 0.2, 0.18, 0.16, 0), (-0.25, 0.12, 0.12, 0.1, 0)]),
    (-1.3, 0.35, [(0, 0, 0.22, 0.24, -6), (0.14, -0.22, 0.16, 0.12, 15)]),
    (-0.1, 0.62, [(0, 0, 0.26, 0.12, 0), (0.22, 0.06, 0.12, 0.1, 0)]),
]


def spin_extra(t):
    # Earth visibly speeds up as the counter rolls (zero before 1.2 s, so the loop seam still matches)
    if t >= 7 or t < 1.2:
        return 0.0
    u = cl((t - 1.2) / 1.15)
    return 0.35 * (u * u * u / 3 * 1.15 * 3) if t < 2.35 else 0.35 * 1.15 + 0.35 * 3 * (t - 2.35)


def draw_earth_small(c, x, y, r, t):
    spin = 0.11 * loop_t(t) + spin_extra(t)
    c.drawCircle(x, y, r * 1.09, P("#3C8CFF", 0.22, blur=max(1.5, r * 0.06)))
    c.drawCircle(x, y, r, P("#2D6FE8"))
    c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
    for (dx, dy, blobs) in CONTS:
        xx = ((dx - spin + 1.7) % 3.4) - 1.7
        if abs(xx) > 1.6:
            continue
        for (ox, oy, rx, ry, rot) in blobs:
            px = xx + ox
            if abs(px) > 1.5:
                continue
            sq = math.sqrt(max(0.1, 1 - min(1, abs(px)) ** 2))   # foreshorten toward the limb
            c.save(); c.translate(x + px * r, y + (dy + oy) * r); c.rotate(rot)
            c.drawOval(skia.Rect.MakeLTRB(-rx * r * sq, -ry * r, rx * r * sq, ry * r), P("#3DBE6B"))
            c.restore()
    for (dx, dy, L) in [(-0.2, -0.45, 0.4), (0.4, 0.05, 0.3), (-0.6, 0.4, 0.35), (0.1, 0.75, 0.3)]:   # clouds
        xx = ((dx - spin * 1.25 + 1.4) % 2.8) - 1.4
        c.drawLine(x + xx * r, y + dy * r, x + (xx + L) * r, y + dy * r, P(WHITE, 0.6, stroke=max(1.2, r * 0.05)))
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.25)
    c.drawCircle(x, y, r - max(1, r * 0.012), P("#8FC4FF", 0.7, stroke=max(1.2, r * 0.025)))


PHONE = dict(la=0.2, lb=0.3, ra=0.55, rb=2.1, lla=0.08, llb=0.0, rla=0.08, rlb=0.0, hy=0.0)
POSES["phone"] = PHONE


def you_pose(t):
    if t < 7:
        return "phone", 0.0
    # final beat: look up, small shrug, back to the phone (opening pose) by 14.7
    sh = bell(t, 13.8, 14.05, 14.45, 14.85)
    return blend("phone", "spread", 0.38 * sh), sh


def draw_you(c, x, feet_y, s, t, alpha=1.0):
    """astronaut standing with feet at feet_y, scale s (relative to SA)"""
    if alpha <= 0.01 or s < 0.02:
        return
    pose, sh = you_pose(t)
    bob = 3 * math.sin(2 * math.pi * loop_t(t) / 1.5)
    c.drawOval(skia.Rect.MakeLTRB(x - 82 * s, feet_y - 12 * s, x + 82 * s, feet_y + 10 * s), P("#0B1030", 0.6 * alpha))
    if alpha < 0.99:
        c.saveLayerAlpha(None, int(255 * alpha))
    draw_astro(c, x, feet_y - (132 - bob * 0.0) * SA * s, pose, scale=SA * s, phone=1.0 - 0.0 * sh)
    if alpha < 0.99:
        c.restore()


def draw_wind(c, t, x, y, s, a):
    """horizontal wind streaks past you: the ground is moving at 1,670 km/h"""
    if a <= 0.01:
        return
    rd = random.Random(12)
    for k in range(9):
        yy = y + (rd.uniform(-330, 20)) * s
        L = rd.uniform(90, 200) * s
        ph = rd.uniform(0, 1)
        sp = rd.uniform(1.1, 1.7)
        xx = x + ((((loop_t(t) * sp + ph) % 1.0) * 2 - 1) * 620 * s)
        al = a * 0.45 * math.sin(math.pi * (((loop_t(t) * sp + ph) % 1.0)))
        c.drawLine(xx, yy, xx + L, yy, P("#CFE6FF", al, stroke=max(1, 5 * s)))


def spin_arrows(c, x, y, r, t, a):
    if a <= 0.01:
        return
    for k, base in enumerate((200, 340)):
        ang0 = base + 25 * math.sin(t * 2 + k)
        rr = r * 1.13
        rect = skia.Rect.MakeLTRB(x - rr, y - rr, x + rr, y + rr)
        c.drawArc(rect, ang0, 40, False, P(MINT, 0.85 * a, stroke=max(1.5, r * 0.03)))
        ae = math.radians(ang0 + 40)
        hx, hy = x + rr * math.cos(ae), y + rr * math.sin(ae)
        tx, ty = -math.sin(ae), math.cos(ae)
        nx, ny = math.cos(ae), math.sin(ae)
        hs = r * 0.07
        pth = skia.Path(); pth.moveTo(hx + tx * hs * 1.4, hy + ty * hs * 1.4)
        pth.lineTo(hx - tx * hs * 0.3 + nx * hs, hy - ty * hs * 0.3 + ny * hs)
        pth.lineTo(hx - tx * hs * 0.3 - nx * hs, hy - ty * hs * 0.3 - ny * hs); pth.close()
        c.drawPath(pth, P(MINT, 0.85 * a))


def draw_A(c, t, x, y, r, you_a=1.0, extras=1.0):
    """you on the little Earth, Earth centre (x, y), radius r"""
    s = r / ER
    draw_wind(c, t, x, y - r, s, extras)
    spin_arrows(c, x, y, r, t, extras)
    draw_earth_small(c, x, y, r, t)
    draw_you(c, x, y - r + 6 * s, s, t, you_a)


# ---------------------------------------------------------------- solar system
PLANETS = [("mercury", 168, 10, "#B9B2A8", 2.3), ("venus", 258, 17, "#E9C98B", 1.55), ("earth", E_ORB, E_R, None, 1.0),
           ("mars", 462, 14, "#D9643A", 0.62)]
W_E = 2 * math.pi / 3.4      # Earth's (sped-up) angular speed, rad/s


def orbit_pos(R, ang):
    return SUNC[0] + R * math.cos(ang), SUNC[1] + ORB_Y * R * math.sin(ang)


def earth_ang(t):
    return 0.9 + W_E * (t - AB[0])


def earth_B(t):
    return orbit_pos(E_ORB, earth_ang(t))


def draw_sun(c, x, y, r, t):
    c.drawCircle(x, y, r * 1.5, P("#FFB347", 0.18, blur=r * 0.25))
    c.drawCircle(x, y, r * 1.12, P("#FFD27A", 0.35, blur=r * 0.06))
    c.drawCircle(x, y, r, rad_grad(x, y - r * 0.3, r * 1.3, ["#FFE58A", "#FFC93C", "#FF9A3C"]))
    for k in range(10):
        a_ = k * math.pi / 5 + t * 0.6
        c.drawCircle(x + 0.55 * r * math.cos(a_), y + 0.55 * r * math.sin(a_), r * (0.12 + 0.04 * math.sin(t * 4 + k)),
                     P("#FFE9A8", 0.7))


def draw_B(c, t, you_tag=1.0, earth_draw=True):
    """solar system in its own world coords (Sun at SUNC)."""
    # orbits
    for (nm, R, pr, colr, w) in PLANETS:
        c.drawOval(skia.Rect.MakeLTRB(SUNC[0] - R, SUNC[1] - ORB_Y * R, SUNC[0] + R, SUNC[1] + ORB_Y * R),
                   P("#8C93C0", 0.35 if nm != "earth" else 0.6, stroke=3))
    items = []
    for (nm, R, pr, colr, w) in PLANETS:
        ang = earth_ang(t) * w + (0 if nm == "earth" else {"mercury": 2.0, "venus": 4.1, "mars": 5.3}[nm])
        if nm == "earth":
            ang = earth_ang(t)
        x, y = orbit_pos(R, ang)
        items.append((y, nm, x, pr, colr, ang, R))
    behind = [it for it in items if it[0] < SUNC[1]]
    front = [it for it in items if it[0] >= SUNC[1]]

    def planet(it):
        y, nm, x, pr, colr, ang, R = it
        if nm == "earth":
            # motion trail
            N = 48
            pts = []
            for k in range(N + 1):
                a_ = ang - k * 1.3 / N
                px, py = orbit_pos(R, a_)
                tx, ty = -R * math.sin(a_), ORB_Y * R * math.cos(a_)
                L = math.hypot(tx, ty) or 1.0
                wdt = E_R * 0.85 * (1 - k / N) ** 0.8
                pts.append((px, py, -ty / L * wdt, tx / L * wdt))
            rib = skia.Path()
            rib.moveTo(pts[0][0] + pts[0][2], pts[0][1] + pts[0][3])
            for (px, py, nx, ny) in pts[1:]:
                rib.lineTo(px + nx, py + ny)
            for (px, py, nx, ny) in reversed(pts):
                rib.lineTo(px - nx, py - ny)
            rib.close()
            x_end, y_end = pts[-1][0], pts[-1][1]
            c.drawPath(rib, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [skia.Point(x, y), skia.Point(x_end, y_end)], [col(MINT, 0.8), col(MINT, 0.0)])))
            if earth_draw:
                draw_earth_small(c, x, y, pr, t)
            if you_tag > 0.01:
                c.save(); c.translate(x, y - pr - 40)
                sc = you_tag
                c.scale(sc, sc)
                rrect(c, -40, -22, 40, 20, 12, P("#0B1030", 0.75)); rrect(c, -40, -22, 40, 20, 12, P(MINT, 1, stroke=3))
                draw_text(c, "YOU", 0, 8, font(TF_BLACK, 24), P(WHITE), track=2)
                pth = skia.Path(); pth.moveTo(-8, 20); pth.lineTo(8, 20); pth.lineTo(0, 30); pth.close()
                c.drawPath(pth, P(MINT))
                c.restore()
        else:
            c.drawCircle(x, y, pr, P(colr))
            planet_shadow(c, x, y, pr, dx=-1, a=0.3)

    for it in sorted(behind):
        planet(it)
    draw_sun(c, SUNC[0], SUNC[1], 92, t)
    for it in sorted(front):
        planet(it)


# ---------------------------------------------------------------- galaxy
_rg = random.Random(31)
ARM_PTS = []
for arm in range(2):
    for k in range(240):
        f = k / 240
        th = f * 3.4 * math.pi + arm * math.pi
        rr = 0.1 + 0.9 * f
        ARM_PTS.append((th + _rg.gauss(0, 0.16), rr * (1 + _rg.gauss(0, 0.05)), _rg.uniform(3, 9) * (1.15 - 0.5 * f),
                        _rg.choice(["#FFFFFF", "#CFC4FF", "#B9A8FF", "#9FE8FF", "#FFE2BC"]), _rg.uniform(0.5, 1.0)))
DUST = [(_rg.uniform(0, 2 * math.pi), math.sqrt(_rg.uniform(0.0, 1.0)), _rg.uniform(1.5, 3.5)) for _ in range(160)]
SUN_GAL_R = 0.6
SUN_GAL_TH = 1.7 * math.pi + 0.35


def gal_rot(t):
    return 0.22 * t


def gal_xy(th, rr, t, cx=GALC[0], cy=GALC[1], R=GR, flat=0.62):
    a = th + gal_rot(t)
    return cx + R * rr * math.cos(a), cy + R * flat * rr * math.sin(a)


def sun_C(t):
    return gal_xy(SUN_GAL_TH, SUN_GAL_R, t)


def draw_galaxy(c, t, R=GR, cx=GALC[0], cy=GALC[1], flat=0.62, marker=1.0, detail=1.0, zoom=1.0):
    dz = 1.0 / max(1.0, zoom) ** 0.85     # keep star dots small when the camera is zoomed in on them
    c.drawOval(skia.Rect.MakeLTRB(cx - R * 1.05, cy - R * flat * 1.05, cx + R * 1.05, cy + R * flat * 1.05),
               P("#6A5BD8", 0.10, blur=R * 0.08))
    # arm bands
    for arm in range(2):
        pth = skia.Path()
        for k in range(60):
            f = k / 59
            th = f * 3.4 * math.pi + arm * math.pi
            x, y = gal_xy(th, 0.1 + 0.9 * f, t, cx, cy, R, flat)
            (pth.moveTo if k == 0 else pth.lineTo)(x, y)
        c.drawPath(pth, P("#8F7BFF", 0.22, stroke=R * 0.16))
        c.drawPath(pth, P("#B9A8FF", 0.25, stroke=R * 0.06))
    for (th, rr, sz) in DUST:
        x, y = gal_xy(th, rr, t, cx, cy, R, flat)
        c.drawCircle(x, y, sz * R / GR * dz, P("#CFC4FF", 0.35))
    for (th, rr, sz, colr, a) in ARM_PTS:
        x, y = gal_xy(th, rr, t, cx, cy, R, flat)
        c.drawCircle(x, y, max(0.6, sz * R / GR * dz), P(colr, a * 0.9))
    # core
    c.drawOval(skia.Rect.MakeLTRB(cx - R * 0.26, cy - R * 0.26 * flat, cx + R * 0.26, cy + R * 0.26 * flat),
               P("#FFD27A", 0.45, blur=R * 0.06))
    c.drawOval(skia.Rect.MakeLTRB(cx - R * 0.13, cy - R * 0.13 * flat, cx + R * 0.13, cy + R * 0.13 * flat), P("#FFF1CC"))
    if marker > 0.01:
        # the Sun's lap around the galaxy + the marker
        c.drawOval(skia.Rect.MakeLTRB(cx - R * SUN_GAL_R, cy - R * SUN_GAL_R * flat, cx + R * SUN_GAL_R, cy + R * SUN_GAL_R * flat),
                   P(GOLD, 0.55 * marker, stroke=3))
        sx, sy = gal_xy(SUN_GAL_TH, SUN_GAL_R, t, cx, cy, R, flat)
        # trail
        for k in range(18):
            x0, y0 = gal_xy(SUN_GAL_TH - (k + 1) * 0.035, SUN_GAL_R, t, cx, cy, R, flat)
            x1, y1 = gal_xy(SUN_GAL_TH - k * 0.035, SUN_GAL_R, t, cx, cy, R, flat)
            c.drawLine(x0, y0, x1, y1, P(GOLD, 0.9 * marker * (1 - k / 18), stroke=9 * (1 - k / 22)))
        pr = 1 + 0.5 * ((t * 1.4) % 1.0)
        c.drawCircle(sx, sy, 16 * pr, P(GOLD, marker * 0.8 * (1 - (pr - 1) / 0.5), stroke=3))
        c.drawCircle(sx, sy, 10, P("#FFC93C", marker))
        c.drawCircle(sx, sy, 10, P(WHITE, marker, stroke=2.5))
        if detail > 0.01:
            a = marker * detail
            c.save(); c.translate(sx, sy - 56)
            rrect(c, -122, -24, 122, 22, 14, P("#0B1030", 0.8 * a)); rrect(c, -122, -24, 122, 22, 14, P(GOLD, a, stroke=3))
            draw_text(c, "YOU ARE HERE", 0, 9, font(TF_BLACK, 25), P(WHITE, a), track=2)
            pth = skia.Path(); pth.moveTo(-9, 22); pth.lineTo(9, 22); pth.lineTo(0, 34); pth.close()
            c.drawPath(pth, P(GOLD, a))
            c.restore()


# ---------------------------------------------------------------- deep space (Local Group racing through the web)
_rw = random.Random(77)
WEB = [(_rw.uniform(-200, 1480), _rw.uniform(700, 1650)) for _ in range(34)]
WEB_EDGES = []
for i, (x, y) in enumerate(WEB):
    ds = sorted(((math.hypot(x - x2, y - y2), j) for j, (x2, y2) in enumerate(WEB) if j != i))[:2]
    for d, j in ds:
        if d < 380 and (j, i) not in WEB_EDGES:
            WEB_EDGES.append((i, j))
FAR_GAL = [(_rw.uniform(0, 1680), _rw.uniform(720, 1620), _rw.uniform(8, 22), _rw.uniform(0, 180), _rw.uniform(0.3, 0.7),
            _rw.choice(["#CFC4FF", "#9FE8FF", "#FFE2BC"])) for _ in range(26)]
DEEP_SPEED = 430.0   # px/s background drift (shows the motion)


def draw_D_bg(c, t, a):
    if a <= 0.01:
        return
    off = (t - CD[0]) * DEEP_SPEED
    span = 1680
    for (i, j) in WEB_EDGES:
        x1, y1 = WEB[i]; x2, y2 = WEB[j]
        dx = -((off + 0) % span)
        for rep in (0, span):
            c.drawLine(x1 + dx + rep, y1, x2 + dx + rep, y2, P("#7A6BE8", 0.16 * a, stroke=22, blur=6))   # soft filament
            c.drawLine(x1 + dx + rep, y1, x2 + dx + rep, y2, P("#9A8BFF", 0.3 * a, stroke=4))
    for (x, y, r, rot, al, colr) in FAR_GAL:
        xx = (x - off * 1.6) % span - 160
        c.save(); c.translate(xx, y); c.rotate(rot)
        c.drawOval(skia.Rect.MakeLTRB(-r, -r * 0.4, r, r * 0.4), P(colr, al * a))
        c.drawCircle(0, 0, r * 0.25, P(WHITE, al * a))
        c.restore()
        # streak behind (we are moving -> they slide left)
        c.drawLine(xx + r, y, xx + r + 60, y, P(colr, al * a * 0.35, stroke=3))


def andromeda(c, t, x, y, s, a):
    if a <= 0.01:
        return
    c.save(); c.translate(x, y); c.rotate(-32); c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-170, -52, 170, 52), P("#8F7BFF", 0.25 * a, blur=10))
    c.drawOval(skia.Rect.MakeLTRB(-150, -40, 150, 40), P("#B9A8FF", 0.45 * a))
    c.drawOval(skia.Rect.MakeLTRB(-110, -26, 110, 26), P("#CFC4FF", 0.6 * a))
    c.drawOval(skia.Rect.MakeLTRB(-150, -40, 150, 40), P("#6A5BD8", 0.6 * a, stroke=5))
    c.drawOval(skia.Rect.MakeLTRB(-40, -14, 40, 14), P("#FFF1CC", a))
    c.restore()


def draw_motion_arrow(c, x, y, t, a):
    if a <= 0.01:
        return
    # chevrons streaming ahead of the group (to the right)
    for k in range(4):
        ph = ((t * 1.6) + k / 4) % 1.0
        xx = x + 40 + ph * 190
        al = a * math.sin(math.pi * ph)
        pth = skia.Path(); pth.moveTo(xx, y - 26); pth.lineTo(xx + 26, y); pth.lineTo(xx, y + 26)
        c.drawPath(pth, P(MINT, al, stroke=9))


def mw_D(t):
    return MW_D[0] + 10 * math.sin(t * 1.3), MW_D[1] + 8 * math.sin(t * 0.9)


def draw_D(c, t, bg=1.0, others=1.0):
    draw_D_bg(c, t, bg)
    mx, my = mw_D(t)
    # speed lines trailing the Milky Way
    for k in range(7):
        yy = my - 90 + k * 30
        L = 120 + 60 * math.sin(t * 7 + k)
        c.drawLine(mx - 150 - L, yy, mx - 150, yy, P("#CFE6FF", 0.3 * others, stroke=5))
    andromeda(c, t, mx + 380, my - 250 + 6 * math.sin(t * 1.1), 1.05, others)
    for (dx, dy, r) in [(-170, 170, 16), (200, 120, 11), (90, -230, 9), (-60, -200, 12)]:   # dwarf galaxies
        c.drawCircle(mx + dx, my + dy, r, P("#CFC4FF", 0.55 * others))
    draw_galaxy(c, t, R=GR * MW_S, cx=mx, cy=my, marker=0.0)
    draw_motion_arrow(c, mx + 250, my + 10, t, others)


# ---------------------------------------------------------------- world compositing per stage
STARS = Stars(seed=44)


def draw_world(c, t):
    bg_gradient(c)
    st, u = stage(t)
    vs = {"A": 60, "AB": 400, "B": 120, "BC": 900, "C": 160, "CD": 900, "D": 260}[st]
    STARS.draw(c, t, scroll=loop_t(t) * 60 if st == "A" else t * 200, speed=vs if st in ("AB", "BC", "CD") else 0)
    if st == "A":
        push = (1.0 + 0.06 * eout(seg(t, 1.2, 1.5)) + 0.03 * ss(seg(t, 1.5, 2.3)) + 0.06 * eout(seg(t, 2.35, 2.6)) + 0.03 * ss(seg(t, 2.6, 3.0))) if t < 7 \
            else 0.96 + 0.04 * ss(seg(t, 13.45, 15.0))
        c.save(); c.translate(EC[0], EC[1] - ER); c.scale(push, push); c.translate(-EC[0], -(EC[1] - ER))
        draw_A(c, t, EC[0], EC[1], ER)
        c.restore()
    elif st == "AB":
        e = sss(u)
        ex, ey = earth_B(t)
        R = math.exp(lerp(math.log(ER * 1.05), math.log(E_R), e))
        k = R / E_R
        cx, cy = lerp(EC[0], ex, e), lerp(EC[1], ey, e)
        c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-ex, -ey)
        draw_B(c, t, you_tag=0.0, earth_draw=False)
        c.restore()
        draw_A(c, t, cx, cy, R, you_a=1 - seg(u, 0.35, 0.7), extras=1 - seg(u, 0.0, 0.35))
        if u > 0.75:
            c.save(); c.translate(cx, cy); c.scale(1, 1); c.translate(-ex, -ey)
            c.restore()
        _you_tag_at(c, cx, cy, R, seg(u, 0.75, 1.0))
    elif st == "B":
        z = 1.0 + 0.06 * ss(seg(t, AB[1], BC[0]))
        c.save(); c.translate(SUNC[0], SUNC[1]); c.scale(z, z); c.translate(-SUNC[0], -SUNC[1])
        draw_B(c, t)
        c.restore()
    elif st == "BC":
        e = sss(u)
        sx, sy = sun_C(t)
        F = math.exp(lerp(math.log(1.06), math.log(0.04), e))
        px, py = lerp(SUNC[0], sx, e), lerp(SUNC[1], sy, e)
        ga = ss(seg(u, 0.15, 0.75))
        c.save(); c.translate(px, py); c.scale(F * 25 / 1.06, F * 25 / 1.06); c.translate(-sx, -sy)
        c.saveLayerAlpha(None, int(255 * ga))
        draw_galaxy(c, t, marker=seg(u, 0.6, 1.0), detail=seg(u, 0.8, 1.0), zoom=F * 25 / 1.06)
        c.restore(); c.restore()
        ba = 1 - ss(seg(u, 0.55, 0.9))
        if ba > 0.01:
            c.save(); c.translate(px, py); c.scale(F, F); c.translate(-SUNC[0], -SUNC[1])
            c.saveLayerAlpha(None, int(255 * ba))
            draw_B(c, t, you_tag=1 - seg(u, 0.0, 0.3))
            c.restore(); c.restore()
    elif st == "C":
        e = ss(seg(t, BC[1] + 0.3, CD[0]))
        z = 1.0 + 0.32 * e
        sx_, sy_ = sun_C(t)
        fx, fy = lerp(GALC[0], sx_, 0.55 * e), lerp(GALC[1], sy_, 0.55 * e)   # drift the focus toward the marker
        c.save(); c.translate(GALC[0], GALC[1]); c.scale(z, z); c.translate(-fx, -fy)
        draw_galaxy(c, t)
        c.restore()
    elif st == "CD":
        e = sss(u)
        mx, my = mw_D(t)
        sx_, sy_ = sun_C(t)
        z0 = 1.32
        F = math.exp(lerp(math.log(z0), math.log(MW_S), e))
        c0x = GALC[0] + z0 * (GALC[0] - lerp(GALC[0], sx_, 0.55))
        c0y = GALC[1] + z0 * (GALC[1] - lerp(GALC[1], sy_, 0.55))
        cx, cy = lerp(c0x, mx, e), lerp(c0y, my, e)
        bga = ss(seg(u, 0.2, 0.9))
        c.save(); c.translate(mx, my); c.scale(lerp(2.2, 1.0, e), lerp(2.2, 1.0, e)); c.translate(-mx, -my)
        c.saveLayerAlpha(None, int(255 * bga))
        draw_D_bg(c, t, 1.0)
        c.restore(); c.restore()
        oa = ss(seg(u, 0.5, 1.0))
        if oa > 0.01:
            c.saveLayerAlpha(None, int(255 * oa))
            andromeda(c, t, mx + 380 + 500 * (1 - e), my - 250, 1.05, 1.0)
            draw_motion_arrow(c, mx + 250, my + 10, t, 1.0)
            c.restore()
        draw_galaxy(c, t, R=GR * F, cx=cx, cy=cy, marker=1 - seg(u, 0.0, 0.5), detail=1 - seg(u, 0.0, 0.25))
    elif st == "D":
        zin = ein(seg(t, WARP[0], WARP[1]))
        mx, my = mw_D(t)
        z = 1.0 + 0.12 * ss(seg(t, CD[1], WARP[0])) + 7.0 * zin
        c.save(); c.translate(mx, my); c.scale(z, z); c.translate(-mx, -my)
        draw_D(c, t)
        c.restore()
        if zin > 0:
            warp_streaks(c, t, zin, mx, my)


def _you_tag_at(c, x, y, r, a):
    if a <= 0.01:
        return
    c.save(); c.translate(x, y - r - 40); c.scale(a, a)
    rrect(c, -40, -22, 40, 20, 12, P("#0B1030", 0.75)); rrect(c, -40, -22, 40, 20, 12, P(MINT, 1, stroke=3))
    draw_text(c, "YOU", 0, 8, font(TF_BLACK, 24), P(WHITE), track=2)
    pth = skia.Path(); pth.moveTo(-8, 20); pth.lineTo(8, 20); pth.lineTo(0, 30); pth.close()
    c.drawPath(pth, P(MINT))
    c.restore()


def warp_streaks(c, t, k, cx, cy):
    rd = random.Random(5)
    for j in range(60):
        ang = rd.uniform(0, 2 * math.pi)
        r0 = rd.uniform(60, 700) * (1 + 2 * k)
        L = 80 + 900 * k
        c.drawLine(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * (r0 + L), cy + math.sin(ang) * (r0 + L),
                   P(WHITE, 0.7 * k, stroke=3 + 5 * k))


def transit_streaks(c, t):
    st, u = stage(t)
    if st not in ("AB", "BC", "CD"):
        return
    k = math.sin(math.pi * u)
    rd = random.Random(8)
    cx, cy = W / 2, 1150
    for j in range(36):
        ang = rd.uniform(0, 2 * math.pi)
        ph = (rd.uniform(0, 1) + t * 2.2) % 1.0
        r1 = 900 * (1 - ph) + 80          # pulling out: streaks fly inward
        L = 160 * k
        c.drawLine(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1, cx + math.cos(ang) * (r1 + L), cy + math.sin(ang) * (r1 + L),
                   P("#CFE6FF", 0.35 * k * ph, stroke=4))


# ---------------------------------------------------------------- HUD
HOOK = Hook("HOW FAST ARE YOU", "MOVING RIGHT NOW?", y_big=640, dock_a=0.95, dock_b=1.25)


def mph_label(t):
    lab = MPH[0][1]
    for (kt, s) in MPH:
        if t >= kt:
            lab = s
    return lab


def draw_hud(c, t):
    st_, u_ = stage(t)
    k_ = math.sin(math.pi * u_) if st_ == "AB" else 0.0
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 720), lin_grad(0, 0, 0, 720, [("#0B1030", 0.78 + 0.2 * k_), ("#0B1030", 0.5 + 0.47 * k_), ("#0B1030", 0.0)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1500, W, H), lin_grad(0, 1500, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.8), ("#0B1030", 0.94)]))
    ha = ss(seg(t, 1.1, 1.3)) * fade_end(t)
    if ha <= 0.004:
        return
    c.saveLayerAlpha(None, int(255 * ha))
    v = speed(t)
    s = f"{int(round(v)):,}" if not rolling(t) else f"{int(v):,}"
    lt = landed(t)
    pop = math.sin(math.pi * lt / 0.35) * 0.13 if lt < 0.35 else 0.0
    if t >= 14.35:   # the 0 keeps breathing to the end
        pop = 0.07 * math.sin(math.pi * seg(t, 14.35, 15.0))
    rate = abs(speed(t + 1 / FPS) - v) * 3
    colr = GOLD if pop > 0.04 else (MINT if t >= T_FEEL else WHITE)
    slot_number(c, s, v, 0, W / 2, 470, 190, color=colr, rolling=rolling(t), rate=rate, scale=1 + pop, maxw=980 / (1 + pop) - 20)
    unit_text(c, "KM/H", W / 2, 540, 9.0)
    lab = {0: "", 1670: "≈ 1,040 MPH", 107000: "≈ 66,500 MPH", 800000: "≈ 500,000 MPH", 2260000: "≈ 1.4 MILLION MPH"}.get(int(round(v)), "")
    if t >= T_FEEL:
        lab = "WHAT YOU FEEL"
    la = 0.0 if rolling(t) else eout(cl(lt / 0.25))
    draw_text(c, lab, W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9 * la), track=3)
    km = 29.8 * t
    pill(c, f"SINCE YOU HIT PLAY: {int(km):,} KM AROUND THE SUN", W / 2, 640, accent=MINT, size=25)
    c.restore()


CAPS = [
    (1.45, 3.0, "EARTH SPINS", "1,670 km/h at the equator.", WHITE, "earth"),
    (3.9, 6.9, "EARTH ORBITS THE SUN", "107,000 km/h. 30 km every second.", WHITE, "sun"),
    (7.9, 10.3, "THE SUN ORBITS THE GALAXY", "~220 km/s. One lap takes ~230 million years.", GOLD, "star"),
    (11.2, 13.2, "OUR GALAXY GROUP", "627 km/s vs. the Big Bang's afterglow.", WHITE, "speed"),
    (13.5, 15.0, "AND YOU FEEL...", "nothing. You think you're sitting still.", MINT, None),
]


def render(c, t):
    st, u = stage(t)
    ev = [(KEYS[k][0], 7, 0.3) for k in (1, 3, 5, 7)] + [(WARP[1], 14, 0.35), (0.0, 5, 0.2)]
    sx, sy = shake_xy(t, ev)
    c.save(); c.translate(sx, sy)
    draw_world(c, t)
    transit_streaks(c, t)
    c.restore()
    if WARP[1] - 0.08 <= t < WARP[1] + 0.35:      # warp flash, then you
        c.drawRect(skia.Rect.MakeWH(W, H), P("#EAF6FF", 0.85 * (1 - seg(t, WARP[1] - 0.02, WARP[1] + 0.35)) * min(1, seg(t, WARP[1] - 0.08, WARP[1] - 0.02) + (t >= WARP[1] - 0.02))))
    draw_hud(c, t)
    HOOK.draw(c, t, alpha=fade_end(t))
    for (t0, t1, *_r) in CAPS:
        if t0 <= t < t1:
            pa = ss(seg(t, t0, t0 + 0.18)) * (1 - seg(t, t1 - 0.15, t1) if t1 < 14.99 else 1.0) * fade_end(t)
            rrect(c, 50, 1592, W - 50, 1758, 30, P("#0B1030", 0.55 * pa))
    ra = bell(t, 8.1, 8.3, 12.95, 13.15)
    if ra > 0:
        fn = font(TF_SEMI, 32)
        tw = text_w("*each speed vs. a different reference point", fn)
        rrect(c, W / 2 - tw / 2 - 22, 1528, W / 2 + tw / 2 + 22, 1576, 22, P("#0B1030", 0.8 * ra))
        draw_text(c, "*each speed vs. a different reference point", W / 2, 1563, fn, P("#D6D8F5", 0.95 * ra))
    c.saveLayerAlpha(None, int(255 * fade_end(t)))
    caption(c, t, CAPS)
    c.restore()


def fade_end(t):
    return 1 - ss(seg(t, 14.75, 14.99))


def audio(path):
    A = Audio(DUR, seed=41)
    A.pad(freqs=(98, 146.83, 196, 246.94, 293.66, 440), gain=0.09)
    A.thump(0.0, 0.75)
    for k in range(1, 6):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    # wind on Earth (fades during the pull-outs)
    A.whoosh(0.0, 3.7, g=0.07, lo=200, hi=1200)
    A.whoosh(13.45, 15.0, g=0.05, lo=200, hi=1200)
    notes = [659.25, 739.99, 830.61, 987.77]
    for n, k in enumerate((1, 3, 5, 7)):
        a, b = KEYS[k - 1][0], KEYS[k][0]
        tt = a + 0.04
        while tt < b - 0.04:
            A.tick(tt, 0.05, 2300)
            tt += 0.05
        A.thump(b, 0.35 + 0.1 * n, 55 - 4 * n, dec=0.3)
        A.chime(b + 0.02, notes[n], g=0.075, dec=0.7)
    for (a, b) in (AB, BC, CD):
        A.whoosh(a - 0.05, b + 0.1, g=0.24, lo=250, hi=2600)
        A.sweep(a, b, 220, 90, g=0.05)
    A.rumble(CD[1], WARP[0], g=0.14, env=lambda u: 0.6 + 0.4 * np.sin(u * 7) ** 2)
    A.sweep(WARP[0], WARP[1], 200, 2400, g=0.07, saw=True)
    A.whoosh(WARP[0], WARP[1] + 0.05, g=0.3, lo=500, hi=5000)
    A.thump(WARP[1], 0.42, 45, dec=0.4)
    A.chime(T_FEEL + 0.1, 523.25, g=0.08, dec=1.0)
    A.sweep(13.75, 14.1, 600, 380, g=0.035)        # little "huh?" shrug
    tt = 1.2
    while tt < 13.1:            # soft pulse bed so the holds don't go quiet
        A.thump(tt, 0.1, 70, dec=0.12)
        A.tick(tt + 0.25, 0.025, 1800)
        tt += 0.5
    A.thump(14.35, 0.12, 80, dec=0.15)
    pk = np.max(np.abs(A.out))
    A.out = np.tanh(A.out / pk * 3.6)
    from scipy.io import wavfile
    o = A.out / np.max(np.abs(A.out)) * 0.79          # ~-2 dBFS sample peak -> true peak under -1 dBTP after AAC
    wavfile.write(path, SR, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
