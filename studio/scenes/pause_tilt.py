"""Pause challenge #12 — Pause When Earth Tilts 23° (axial tilt + size-free comparison, Christmas Eve).
An asteroid has knocked Earth over to 75°. Cosmo, on the Moon, winches Earth's North Pole back up with a rope:
the tilt drops 1° per frame (75° -> ...), so the real tilt, 23.44° shown rounded to 23°, is ONE frame (52, 1.73 s).
Pause = Cosmo locks the winch. That frame: the northern half turns white with snow, a giant gold wreath rings Earth,
the axis turns gold on the gold target line, the North Pole village lights up, Cosmo jumps.
Every other frame shows the score: "N° OFF · N×33 ms EARLY/LATE".
Miss it -> the winch keeps pulling: 0° (NO SEASONS), then the North Pole leans toward the Sun, Christmas turns into summer,
the snow and the snowman melt into a puddle, the sky goes orange, and the crank spins Cosmo round and round.
Then everything rewinds to frame 0.
Real: obliquity Jupiter 3.13°, Earth 23.44°, Mars 25.19°, Uranus 97.77° (NASA NSSDC fact sheets); the Moon keeps Earth's
tilt within about 22.1°-24.5° (Laskar et al. 1993). Fiction: the asteroid, rope and winch, snowman and village; not to scale.
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa, is_land, LUSH, ICEP, LON_C
from pause_crush import stamp, cosmo, new

T0, T_OK = 75, 23                  # tilt in degrees
F_OK = T0 - T_OK                   # 52 -> 1.73 s
F_LOCK = 60                        # crank starts spinning Cosmo
F_ZERO = T0                        # 75: 0° -> NO SEASONS
F_CARD = 66
F_RW = 95
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi

# ---------------------------------------------------------------- geometry (low-res px)
EX, EY, ER = 67.5, 118.0, 30.0     # Earth
POLE = 47.0                        # axis half-length (tip distance from centre)
MX, MY, MR = 24.0, 106.0, 12.0     # Moon (upper left)
WX, WY = MX + 9.0, MY - MR - 9.0   # winch drum, standing on top of the Moon
CRANK = 6.5                        # crank arm length
COSX = MX - 10.0                   # Cosmo stands left of the winch, holding the crank
SC = 0.5                           # Cosmo scale
SUN = (-24.0, 150.0)
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564


def g_of(f):
    f = f % N
    if f <= F_RW:
        return f
    if f >= N - 3:
        return 0
    g = int(round(F_RW * (1 - ss((f - F_RW) / (N - 3 - F_RW)))))
    return F_OK - 4 if F_OK - 4 < g <= F_OK + 4 else g


def rewinding(f):
    return f % N > F_RW and g_of(f) > 0


CFG = dict(g_of=g_of, rewinding=rewinding, N=N, card=F_CARD, ig=False, gmin=0, gmax=2 * F_OK)


def tilt(g):
    return T0 - g


def melt_of(g):
    """0 = full winter, 1 = everything melted (only after the jackpot)"""
    return cl((g - F_OK - 4) / 34)


def kfr(g):
    """frames since the round started (the asteroid hit is always at the start, also in the IG cut)"""
    return g - CFG["gmin"]


HIT_A = math.radians(24)
HIT = (EX + ER * math.cos(HIT_A), EY + ER * math.sin(HIT_A))


def tip(g, L=POLE):
    th = math.radians(tilt(g))
    return EX + L * math.sin(th), EY - L * math.cos(th)


# ---------------------------------------------------------------- deterministic randomness
_r = random.Random(24)
CONF = [(_r.randrange(2, LW - 2), _r.randrange(52, 166), _r.choice('ympqr')) for _ in range(90)]
TW = [(_r.randrange(LW), _r.randrange(50, 175), _r.random()) for _ in range(16)]
FLAKES = [(_r.uniform(0, LW), _r.uniform(0, 1), _r.uniform(0.6, 1.4)) for _ in range(60)]
DEB = [(_r.uniform(-0.6, 0.6), _r.uniform(0.6, 1.5), _r.choice(("#AEB7DC", "#8C7A6A", "#FFC62E", "#5B6288"))) for _ in range(16)]
BERRY = [(_r.uniform(0, TAU), _r.choice((0, 1))) for _ in range(26)]
BG = PX.BG.astype(np.float32)
COS = {e: cosmo(e) for e in SPR}

SNOWMAN = ["...kkk...",
           "..kkkkk..",
           "..wwwww..",
           ".wwkwkww.",
           ".wwwowww.",
           "..wwwww..",
           ".rrrrrrr.",
           "wwwwwwwww",
           "wwwwkwwww",
           "wwwwwwwww",
           "wwwwkwwww",
           ".wwwwwww."]
HOUSE = ["..rr..",
         ".rrrr.",
         "rrrrrr",
         ".wywy.",
         ".wwww."]


def spr_of(rows, pal):
    rgb, m = new(len(rows), len(rows[0]))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                rgb[y, x] = pal[ch]; m[y, x] = True
    return rgb, m


PAL = {'k': hexa("#140F2E"), 'w': hexa("#F4F8FF"), 'o': hexa("#FF8A3D"), 'r': hexa("#E8344A"), 'y': hexa("#FFE066")}
SNOW_S = spr_of(SNOWMAN, PAL)
HOUSE_S = spr_of(HOUSE, PAL)
HOUSE_D = spr_of(HOUSE, dict(PAL, y=hexa("#3A3D86")))

HOTP = [hexa(h) for h in ("#5A2A1A", "#A8552A", "#E0913A", "#FFD27A")]


# ---------------------------------------------------------------- drawing
def sun(img, g):
    hot = cl((g - F_OK) / 40)
    for r_, colr in ((46 + 8 * hot, "#3A1E5A"), (38 + 8 * hot, "#6A2E5E"), (30 + 7 * hot, "#C8553A"),
                     (23 + 6 * hot, "#FF9A3A"), (16 + 5 * hot, "#FFD27A")):
        disk_px(img, SUN[0], SUN[1], r_, hexa(colr))


def earth(img, g, jack):
    th = math.radians(tilt(g))
    dx, dy = (_xx + 0.5 - EX) / ER, (_yy + 0.5 - EY) / ER
    d2 = dx * dx + dy * dy
    inn = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    sinlat = dx * math.sin(th) - dy * math.cos(th)           # along the north axis
    latN = np.arcsin(np.clip(sinlat, -1, 1))
    e1 = dx * math.cos(th) + dy * math.sin(th)
    lon = np.arctan2(e1, nz) + LON_C + 0.06 * g
    land = is_land(lon, -latN)
    # light from the Sun (lower left)
    L = np.array([SUN[0] - EX, SUN[1] - EY, 70.0]); L /= np.linalg.norm(L)
    b = dx * L[0] + dy * L[1] + nz * L[2]
    band = np.where(b > 0.62, 3, np.where(b > 0.30, 2, np.where(b > 0.02, 1, 0)))
    m = melt_of(g)
    if jack:
        snow_lat = math.radians(18)
    else:
        snow_lat = math.radians(60 + 31 * m)                  # winter cap shrinks away as it melts
    snow = latN > snow_lat
    sea_ice = latN > math.radians(64 + 27 * m)
    hot = cl((g - F_ZERO + 6) / 26)
    for q in range(4):
        mq = inn & (band == q)
        oc, ld = LUSH[0][q], LUSH[1][q]
        if hot > 0:
            ld = lerp(ld, HOTP[q], round(hot * 6) / 6 * 0.8)
            oc = lerp(oc, hexa("#2E8FD0") * (0.5 + 0.17 * q), round(hot * 6) / 6 * 0.5)
        img[mq & ~land] = oc
        img[mq & land] = ld
        if jack:
            img[mq & snow] = ICEP[min(3, q + 1)]          # the whole northern half under fresh snow
            img[mq & ~snow & land] = LUSH[1][min(3, q + 1)]
            img[mq & ~snow & ~land] = LUSH[0][min(3, q + 1)]
        else:
            img[mq & (snow & land | sea_ice)] = ICEP[q]
    rr = np.sqrt(d2)
    rim = (rr > 1) & (rr <= 1 + 1.6 / ER)
    img[rim] = lerp(hexa("#8CC8FF"), hexa("#FFB347"), hot)


def pole_line(img, g, jack, front):
    """candy-cane axis; drawn whole (behind) then Earth covers the middle"""
    th = math.radians(tilt(g))
    ax, ay = math.sin(th), -math.cos(th)
    for k in range(-int(POLE) - 1, int(POLE) + 2):
        x, y = EX + k * ax, EY + k * ay
        if front and math.hypot(x - EX, y - EY) < ER + 0.5:
            continue
        stripe = ((k + 200) // 3) % 2
        colr = (C['Y'] if stripe else hexa("#FFF6C8")) if jack else (hexa("#E8344A") if stripe else hexa("#F4F8FF"))
        for (ox, oy) in (((-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)) if jack else ((0, 0), (1, 0), (0, 1), (1, 1))):
            xi, yi = int(x + ox - 0.5), int(y + oy - 0.5)
            if 0 <= xi < LW and 0 <= yi < LH:
                img[yi, xi] = colr
    # knob on the north tip
    nx, ny = tip(g, POLE + 1)
    disk_px(img, nx, ny, 2.6, C['k']); disk_px(img, nx, ny, 1.8, C['Y'] if jack else hexa("#E8344A"))


def guides(img, g, jack):
    """dashed orbit-normal (0°) and the gold 23° target line outside Earth"""
    th = math.radians(T_OK)
    for k in range(int(ER + 3), int(POLE + 10)):
        if jack or (k // 2) % 2 == 0:
            x, y = EX + k * math.sin(th), EY - k * math.cos(th)
            img[int(y), int(x)] = C['Y']
            if jack:
                img[int(y), int(x) + 1] = C['Y']; img[int(y) + 1, int(x)] = hexa("#FFF6C8")


def moon(img, g, jack):
    disk_px(img, MX, MY, MR + 1, C['k'])
    disk_px(img, MX, MY, MR, hexa("#C9CCE0") if not jack else hexa("#FFE7A0"))
    disk_px(img, MX - 3, MY - 2, 3.6, hexa("#9EA3C4"))
    disk_px(img, MX + 4.5, MY + 4, 2.8, hexa("#9EA3C4"))
    disk_px(img, MX - 4, MY + 6, 1.8, hexa("#9EA3C4"))


def winch(img, g, jack):
    """big winch on top of the Moon: A-frame legs, drum with flanges and rope coils, crank that Cosmo turns"""
    wx, wy = int(WX), int(WY)
    base = int(MY - MR + 2)
    for s_ in (-1, 1):                                    # legs
        for y in range(wy, base + 1):
            x = wx + s_ * (6 + (y - wy) * 0.6)
            img[y, int(x) - 1:int(x) + 2] = C['k']
            img[y, int(x)] = hexa("#8C93C0")
    img[base - 1:base + 1, wx - 11:wx + 12] = C['k']      # foot plate
    gold = C['Y']
    for fx in (wx - 9, wx + 8):                           # side flanges (dark discs seen edge-on)
        img[wy - 8:wy + 9, fx - 1:fx + 3] = C['k']
        img[wy - 7:wy + 8, fx:fx + 2] = hexa("#5B6288") if not jack else gold
    img[wy - 5:wy + 6, wx - 7:wx + 8] = C['k']            # drum core
    coils = (4 + min(5, max(0, g - CFG["gmin"]) // 9)) if g <= F_OK else 9
    for k in range(coils):                                # thick rope coils, more as Cosmo winds it in
        y = wy + 4 - k
        img[y, wx - 7:wx + 8] = (hexa("#E8C77A") if k % 2 else hexa("#B8894A")) if not jack else (gold if k % 2 else hexa("#FFF6C8"))
    # crank on the left flange
    cx0, cy0 = wx - 10.5, wy + 0.5
    if jack:
        a = math.pi                                       # locked, handle pointing at Cosmo
    elif g < F_OK:
        a = math.pi + 0.9 * g                             # Cosmo cranks
    else:
        a = math.pi + 0.9 * F_OK + 0.75 * (g - F_OK) + 0.01 * (g - F_OK) ** 2
    hx, hy = cx0 + CRANK * math.cos(a), cy0 + CRANK * math.sin(a)
    for t in np.linspace(0, 1, 14):
        x, y = cx0 + (hx - cx0) * t, cy0 + (hy - cy0) * t
        img[int(y) - 1:int(y) + 1, int(x) - 1:int(x) + 1] = C['k']
        img[int(y), int(x)] = hexa("#DDE2F2")
    disk_px(img, cx0, cy0, 2.2, C['k']); disk_px(img, cx0, cy0, 1.2, hexa("#DDE2F2"))
    disk_px(img, hx, hy, 3.2, C['k']); disk_px(img, hx, hy, 2.3, gold if jack else hexa("#E8344A"))
    return hx, hy


def rope_pts(g):
    nx, ny = tip(g, POLE + 1)
    x0, y0 = WX + 7.0, WY - 4.0
    mx, my = (x0 + nx) / 2, (y0 + ny) / 2 - 6           # lifted so it clears the globe
    n = int(math.hypot(nx - x0, ny - y0) * 1.3) + 2
    t = np.linspace(0, 1, n)
    xs = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * nx
    ys = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * ny
    return xs, ys


def rope(img, g, jack):
    xs, ys = rope_pts(g)
    for i, (x, y) in enumerate(zip(xs, ys)):
        xi, yi = int(x), int(y)
        if 0 <= xi < LW and 1 <= yi < LH - 1:
            img[yi - 1, xi] = C['k'] if not jack else C['Y']
            img[yi + 1, xi] = C['k'] if not jack else hexa("#FFF6C8")
    for i, (x, y) in enumerate(zip(xs, ys)):
        xi, yi = int(x), int(y)
        if 0 <= xi < LW and 0 <= yi < LH:
            img[yi, xi] = C['Y'] if jack else (hexa("#E8C77A") if (i // 2) % 2 else hexa("#B8894A"))
    nx, ny = tip(g, POLE + 1)                            # rope loop tied round the pole tip
    disk_px(img, nx, ny, 4.2, C['k'], ring=1.2); disk_px(img, nx, ny, 3.2, C['Y'] if jack else hexa("#E8C77A"), ring=1.0)
    if g >= F_OK:
        return
    # bold PULL arrows sliding along the rope toward the winch
    n = len(xs)
    step = 16
    off = int((g * 2) % step)
    for j in range(n - 1 - off - 6, 8, -step):
        cx, cy = xs[j], ys[j]
        dx, dy = xs[j - 4] - xs[j], ys[j - 4] - ys[j]
        L = math.hypot(dx, dy) or 1
        dx, dy = dx / L, dy / L
        px_, py_ = -dy, dx
        for arm in (-1, 1):
            for t in np.arange(0, 4.6, 0.5):
                x, y = cx - dx * t + arm * px_ * t, cy - dy * t + arm * py_ * t
                for (ox, oy) in ((0, 0), (0, -1), (1, 0)):
                    xi, yi = int(x) + ox, int(y) + oy
                    if 0 <= xi < LW and 0 <= yi < LH:
                        img[yi, xi] = hexa("#FFE066")


def north_props(img, g, jack):
    """snowman + village on the North Pole, standing on the surface"""
    th = math.radians(tilt(g))
    m = melt_of(g)
    px, py = EX + (ER + 0.5) * math.sin(th), EY - (ER + 0.5) * math.cos(th)
    ux, uy = math.sin(th), -math.cos(th)              # outward
    vx, vy = math.cos(th), math.sin(th)               # along the surface
    # houses either side of the pole
    for side in (-1, 1):
        hx = px + side * 7.5 * vx + 2.8 * ux - side * 0.6 * ux
        hy = py + side * 7.5 * vy + 2.8 * uy
        stamp(img, HOUSE_S if (jack or m < 0.5) else HOUSE_D, hx, hy, rot=th, sx=1.0, sy=1.0)
    # snowman: shrinks into a puddle (keeps hat + carrot)
    h = 12 * (1 - 0.82 * m)
    sx_, sy_ = 1.0 + 0.6 * m, max(0.18, 1 - 0.82 * m)
    sc = 1.5 if jack else 1.0
    cx, cy = px + (h * sc / 2) * ux, py + (h * sc / 2) * uy
    stamp(img, SNOW_S, cx, cy, rot=th, sx=sx_ * sc, sy=sy_ * sc)
    if m > 0.4:                                       # puddle
        for k in range(-6, 7):
            x, y = px + k * vx + 0.3 * ux, py + k * vy + 0.3 * uy
            img[int(y), int(x)] = hexa("#7FD0FF")


def wreath(img):
    rr = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
    ring = (rr > ER + 3) & (rr <= ER + 8)
    ang = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
    leaf = (np.sin(ang * 26) > 0)
    img[(rr > ER + 2) & (rr <= ER + 9)] = C['k']
    img[ring & leaf] = hexa("#1F7A47")
    img[ring & ~leaf] = hexa("#36B35E")
    img[ring & (np.abs(rr - (ER + 5.5)) < 0.9) & (np.sin(ang * 13) > 0.3)] = C['Y']   # gold garland
    for (a, k) in BERRY:
        x, y = EX + (ER + 5.5) * math.cos(a), EY + (ER + 5.5) * math.sin(a)
        disk_px(img, x, y, 1.3, hexa("#E8344A") if k else C['Y'])
    # big gold bow at the bottom
    bx, by = EX, EY + ER + 6
    for s in (-1, 1):
        for i in range(7):
            for j in range(-2 - i // 2, 3 + i // 2):
                x, y = int(bx + s * (i + 2)), int(by + j * 0.7)
                img[y, x] = C['Y'] if abs(j) < 2 + i // 2 else C['k']
    disk_px(img, bx, by, 2.6, C['k']); disk_px(img, bx, by, 1.8, hexa("#FFF6C8"))
    for s in (-1, 1):
        for i in range(8):
            img[int(by + 2 + i), int(bx + s * (1 + i * 0.5))] = C['Y']


def asteroid(img, g):
    """the hit that knocked Earth over: incoming path, impact burst, bounce away (relative to the round start)"""
    k = kfr(g)
    if k > 44 or g >= F_OK:
        return
    hx, hy = HIT
    if k < 16:                                            # dashed incoming path from the upper right
        for i in range(4, 60, 3):
            x, y = hx + i * 0.95, hy - i * 0.30
            if 0 <= x < LW and 0 <= y < LH and (i // 3) % 2 == 0:
                img[int(y), int(x)] = hexa("#FF8A3D")
    if k < 7:                                             # impact burst
        rr = 9 - k
        for j in range(12):
            a = j * TAU / 12 + 0.2
            for t in range(2, int(rr) + 2):
                x, y = hx + t * math.cos(a), hy + t * math.sin(a)
                if 0 <= x < LW and 0 <= y < LH:
                    img[int(y), int(x)] = hexa("#FFF6C8") if t < rr * 0.6 else hexa("#FFC62E")
        disk_px(img, hx, hy, 4.5 - 0.5 * k, hexa("#FFFFFF"))
    ax, ay = hx + 9 + 1.6 * k, hy + 4 + 1.1 * k           # bounces off to the lower right
    for (a_, sp, colr) in DEB:
        x, y = hx + 2 + (1.6 + a_) * k * sp, hy + 1 + (1.1 - a_) * k * sp
        if 0 <= x < LW - 1 and 0 <= y < LH - 1:
            img[int(y), int(x)] = hexa(colr)
    for j in range(1, 7):
        x, y = ax - 1.6 * j * 1.2, ay - 1.1 * j * 1.2
        if 0 <= x < LW and 0 <= y < LH and k > 1:
            disk_px(img, x, y, 3.2 - 0.4 * j, hexa("#FF8A3D") if j < 4 else hexa("#FFD27A"))
    if ax < LW + 8:
        PX.sphere_px(img, ax, ay, 8.5, g * 0.4, "rock")


def crater(img, g):
    k = kfr(g)
    if k < 22 and g < F_OK:
        hx, hy = HIT
        disk_px(img, hx - 1.5, hy + 0.5, 4.2 - k * 0.12, hexa("#FF8A3D"))
        disk_px(img, hx - 1.5, hy + 0.5, 2.2 - k * 0.06, hexa("#FFE27A"))


def cosmo_draw(img, g, jack):
    top = MY - MR - 25 * SC / 2 - 0.5
    if jack:
        stamp(img, COS["hero"], COSX, top - 2, sx=SC * 1.25, sy=SC * 1.25)
        return
    if g < F_OK:
        expr = "calm" if g < 30 else ("worry" if g < 46 else "shock")
        lean = math.cos(math.pi + 0.9 * g) * 0.8          # body follows the crank handle
        stamp(img, cosmo(expr, g, g >= 46), COSX + lean, top - abs(lean) * 0.5, sx=SC, sy=SC)
        return
    if g < F_LOCK:
        stamp(img, COS["shock"], COSX + (1 if g % 2 else -1), top, sx=SC, sy=SC)
        return
    u = g - F_LOCK                                       # the crank spins him round the winch
    a = -math.pi / 2 + 0.55 * u + 0.004 * min(u, 40) ** 2 + 0.32 * max(0, u - 40)
    rad = 11 + 3 * cl(u / 10)
    x, y = WX - 4 + rad * math.cos(a), WY + 8 + 5.5 * math.sin(a)      # flat orbit, stays under the share banner
    stamp(img, COS["shock"], x, y, rot=a + math.pi / 2, sx=SC, sy=SC)
    for k in range(3):                                   # sweat drops fly off
        t = ((u * 0.9 + k * 3) % 8) / 8
        sx, sy = x + (6 + 10 * t) * math.cos(a + 0.8 + k), y + (6 + 10 * t) * math.sin(a + 0.8 + k)
        if 0 <= sx < LW and 0 <= sy < LH:
            img[int(sy), int(sx)] = hexa("#7FD0FF")


def scene(g, f):
    jack = g == F_OK
    img = BG.copy()
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 5 == 0:
            img[y, x] = 255
    if jack:                                             # gold + violet rays
        ang = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
        w = np.floor((ang / TAU + 0.5) * 30).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
        img[w] = hexa("#5B2BC4"); img[~w] = hexa("#2A1466")
        img[w & (rr < 70)] = hexa("#FFB627")
        img[~w & (rr < 62)] = hexa("#7A2FE0")
    sun(img, g)
    guides(img, g, jack)
    asteroid(img, g)
    pole_line(img, g, jack, front=False)
    if jack:
        wreath(img)
    earth(img, g, jack)
    crater(img, g)
    pole_line(img, g, jack, front=True)
    north_props(img, g, jack)
    moon(img, g, jack)
    rope(img, g, jack)
    winch(img, g, jack)
    cosmo_draw(img, g, jack)
    if jack:
        for (x, y, ck) in CONF:
            if math.hypot(x - EX, y - EY) > ER + 12 and math.hypot(x - MX, y - MY) > MR + 14:
                img[y:y + 2, x:x + 2] = C[ck]
        for (x, ph, sp) in FLAKES:                       # snow falling on the north side
            y = 50 + ph * 110
            if math.hypot(x - EX, y - EY) > ER + 10:
                img[int(y), int(x)] = hexa("#FFFFFF")
    if g > F_OK:                                         # summer heat: sky warms up, gets hazy
        hot = cl((g - F_OK) / 45)
        tint = hexa("#FF8A3D")
        img = img * (1 - 0.30 * hot) + tint * 0.30 * hot
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- crisp UI
def status(f):
    g = CFG["g_of"](f)
    d = abs(g - F_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "23°!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def display(c, f):
    g = CFG["g_of"](f)
    v = tilt(g)
    d = abs(g - F_OK)
    st, sc = status(f)
    ok = g == F_OK
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.75, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=7 if ok else 4))
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "0° OFF · 0 ms", "WINTER SAVED!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms", f"{d}° OFF"
    draw_text(c, l1, l + 36, tp + 40, font(TF_XB, 30), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 66 if ok else 60, 520)), P(GOLD if ok else sc), align="l")
    label = ("UPSIDE DOWN!" if v < -90 else "WRONG WAY · TOWARD SUN") if v < 0 else ("PERFECT TILT!" if ok else "EARTH'S TILT")
    draw_text(c, label, r - 36, tp + 36, font(TF_XB, 26), P("#D3D8F5"), align="r")
    draw_text(c, f"{v}°".replace("-", "−"), r - 36, tp + 122, font(TF_NUM, 68), P(sc), align="r")
    x0, x1, y = l + 40, r - 40, tp + 154
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    if st != "REWIND":
        gm0, gm1 = CFG["gmin"], CFG["gmax"]
        mx = lerp(x0, xc, cl((g - gm0) / (F_OK - gm0))) if g <= F_OK else lerp(xc, x1, cl((g - F_OK) / (gm1 - F_OK)))
        if ok:
            c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
        c.drawCircle(mx, y, 26 if ok else 25, P(WHITE)); c.drawCircle(mx, y, 26 if ok else 25, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, f"{tilt(CFG['gmin'])}°", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "23°", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "FLIPPED", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


LEG = (("JUPITER", 3, "#D9AE62"), ("EARTH", 23, "#2E6FEA"), ("MARS", 25, "#D6643A"), ("URANUS", 98, "#7FE0E8"))


def legend(c, g):
    ok = g == F_OK
    rrect(c, 40, 340, 1040, 470, 24, P("#0A0820", 0.80 if not ok else 0.9))
    for i, (name, deg, colr) in enumerate(LEG):
        x, y = 160 + i * 253, 386
        earth_ = name == "EARTH"
        a = math.radians(deg)
        ax, ay = math.sin(a), -math.cos(a)
        c.drawLine(x - 32 * ax, y - 32 * ay, x + 32 * ax, y + 32 * ay, P(GOLD if earth_ else "#C9CCE8", stroke=7))
        c.drawCircle(x, y, 20, P(colr)); c.drawCircle(x, y, 20, P("#0A0820", stroke=4))
        lbl = f"{name} {deg}°"
        draw_text(c, lbl, x, 452, font(TF_BLACK if earth_ else TF_XB, 36 if earth_ else 32),
                  P((MINT if ok else GOLD) if earth_ else "#D3D8F5"), track=1)


def title(c, f):
    t1, t2 = "PAUSE WHEN EARTH TILTS ", "23°"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 84, 990))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 240, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 240, f2, GOLD, 1)


def share_banner(c, k):
    c.save(); c.translate(W / 2, 452); c.scale(k * 0.88, k * 0.88)
    rrect(c, -450, -106, 450, 106, 32, P("#0A0820", 0.95)); rrect(c, -450, -106, 450, 106, 32, P(GOLD, stroke=7))
    l1 = "SHARE THIS WITH A FRIEND"
    draw_text(c, l1, 0, -16, font(TF_BLACK, fit_size(l1, TF_BLACK, 66, 840)), P(GOLD))
    l2 = "WHO'D MELT CHRISTMAS"
    draw_text(c, l2, 0, 60, font(TF_BLACK, fit_size(l2, TF_BLACK, 60, 830)), P(WHITE))
    c.restore()


def pop(c, text, x, y, k, colr, size=130, rot=-8):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    shadow_text(c, text, 0, 40, font(TF_BLACK, size), colr, 1)
    c.restore()


def ui(c, f):
    g = CFG["g_of"](f)
    ok = g == F_OK
    fN = f % CFG["N"]
    title(c, f)
    card = CFG["card"]
    fail = fN >= card and ((CFG["ig"] and fN < CFG["N"] - 3) or fN <= F_RW)
    if not ok:
        sub = "COMMENT YOUR ° OFF + ms" if fail else ("AN ASTEROID KNOCKED EARTH OVER!" if kfr(g) < 24 else "COSMO WINCHES IT BACK TO 23°")
        shadow_text(c, sub, W / 2, 312, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    else:
        shadow_text(c, "COSMO LOCKED THE WINCH!", W / 2, 312, font(TF_XB, 46), MINT, 1, track=2)
    if not fail:
        legend(c, g)
    # target label next to the gold dashed line
    th = math.radians(T_OK)
    lx, ly = (EX + (POLE + 13) * math.sin(th)) * S, (EY - (POLE + 13) * math.cos(th)) * S
    if not ok:
        shadow_text(c, "NORMAL 23°", lx + 70, ly + 12, font(TF_BLACK, 34), GOLD, 1)
    if ok:
        c.save(); c.translate(W / 2, 1240); c.rotate(-4)
        rrect(c, -340, -78, 340, 78, 28, P("#0A0820", 0.92)); rrect(c, -340, -78, 340, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "WINTER SAVED!", 0, -2, font(TF_BLACK, 86), P(GOLD))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, l2, 0, 50, font(TF_BLACK, fit_size(l2, TF_BLACK, 30, 620)), P(WHITE))
        c.restore()
    display(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 150, 1622, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if fail:
        share_banner(c, min(back_out(cl((fN - card + 1) / 4)), cl((CFG["N"] - 3 - fN) / 3) if CFG["ig"] else 1.0))
    rw = CFG["rewinding"](f)
    if F_ZERO <= g < F_ZERO + 12 and not rw:
        pop(c, "NO SEASONS!", W / 2 + 60, 1190, back_out(cl((g - F_ZERO + 1) / 3), 2.4), "#FF9A3A", 104)
    if F_ZERO + 14 <= g and (g - F_ZERO - 14) % 30 < 14 and not rw:
        k = back_out(cl(((g - F_ZERO - 14) % 30 + 1) / 3), 2.4)
        msg = ("SUMMER CHRISTMAS?!", "IT'S MELTING!", "EARTH UPSIDE DOWN!" if tilt(g) < -90 else "DRIP...")[((g - F_ZERO - 14) // 30) % 3]
        pop(c, msg, W / 2 + 20, 1170, k, "#FFD27A", fit_size(msg, TF_BLACK, 96, 900), rot=-5)
    k = kfr(g)
    if k < 9 and not rw and not fail:
        pop(c, "BONK!", HIT[0] * S - 60, HIT[1] * S + 150, back_out(cl((k + 1) / 2), 2.4), "#FFC62E", 120, rot=10)
    if F_LOCK <= g < F_LOCK + 10 and not rw:
        pop(c, "WHEEE!", 720, 1190, back_out(cl((g - F_LOCK + 1) / 3), 2.4), "#9AE6FF", 90, rot=8)


def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if kfr(g) < 8:
        amp = 16 * (1 - kfr(g) / 8)                       # the asteroid hit still shaking
    elif g < F_OK:
        amp = 1 + 4 * (g / F_OK) ** 2
    elif F_OK < g < F_ZERO:
        amp = 3 + 0.4 * (g - F_OK)
    elif F_ZERO <= g <= F_ZERO + 6:
        amp = 14 * (1 - (g - F_ZERO) / 7)
    if CFG["rewinding"](f):
        amp = 0
    sx_, sy_ = amp * (1 if g % 2 else -1), amp * 0.6 * (1 if g % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        c.scale(1.02, 1.02)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if g == F_ZERO and not CFG["rewinding"](f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFD27A", 0.30))
    ui(c, f)


def audio_events(A, gf, n):
    prev = None
    for i in range(n):
        g = gf(i)
        t = i / FPS
        rw = prev is not None and g < prev
        if prev is None and g == CFG["gmin"]:
            A.thump(t, 0.9, 46, dec=0.38)                 # the asteroid hit (BONK)
            A.whoosh(t, t + 0.35, g=0.18, lo=300, hi=3000)
        if not rw and g < F_OK:
            A.tick(t, g=0.10, f=1800 + 14 * g)            # winch ratchet, one click per degree
        if not rw and g == F_OK:
            A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.06, 2637, g=0.10, dec=0.4)
            A.chime(t + 0.1, 3135.96, g=0.08, dec=0.5)    # sleigh-bell sparkle
        if not rw and F_OK < g < F_ZERO:
            A.beep(t, 700 + 30 * (g - F_OK), 0.025, g=0.05)
        if not rw and g == F_ZERO:
            A.thump(t, 0.8, 50, dec=0.40); A.whoosh(t, t + 0.8, g=0.22, lo=200, hi=2400)
        if not rw and g > F_ZERO and (g - F_ZERO) % 8 == 0:
            A.sweep(t, t + 0.09, 900, 300, g=0.08)        # drip
        prev = g


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.07)
    audio_events(A, lambda i: g_of(i), N)
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


assert [f for f in range(N) if tilt(g_of(f)) == T_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
