"""Pause challenge #6 (v3, Muse 40/40 design) — a rogue planet drags Earth away from the Sun.
Pause = Cosmo fires the anchor. Pause at EXACTLY 15 °C (Earth's average surface temperature) to save Earth.
The counter drops 1 °C per frame (75 °C -> -28 °C), so 15 °C is ONE frame (jackpot: green Earth, aurora,
golden anchor chain to the Sun). Every other frame shows your score: "N° off · N×33 ms early/late".
Miss it -> Earth freezes over and Cosmo ends up inside an ice cube, then a fast rewind loops to frame 0.

Physics used: T ~ 1/sqrt(distance), with today's Earth (15 °C at 1 AU) as the reference, so
75 °C -> 0.69 AU (inside Venus' orbit), 15 °C -> 1.00 AU, -28 °C -> 1.38 AU. The Sun's drawn size follows 1/distance.
Simplified: the rogue planet is fiction, atmosphere and reflectivity stay as they are today, and the change takes seconds."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, disk_px, LW, LH, S, _xx, _yy
from pause_bh import kick

T0_, STEP, T_OK = 75, 1, 15
F_OK = 60                     # jackpot frame: exactly 15 °C (2.0 s)
F_TOP = 78                    # fail card (counter keeps falling: Earth is dragged into the dark)
F_RW = 103                    # rewind starts
N = 118
DUR = (N + 0.5) / FPS         # +0.5 frame so int(DUR*FPS) == N
TAU = 2 * math.pi

EX, EY, ER = 62, 184, 42      # Earth (low-res px)
FEET = EY - ER                # Cosmo stands on top
ICE = "#7FD8FF"


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def run_u(f):
    """0 at frame 0, 1 at F_RW, back to 0 at frame N (== frame 0)"""
    if f <= F_RW:
        return f / F_RW
    return 1 - ss(cl((f - F_RW) / (N - 3 - F_RW)))


def temp_c(f):
    """continuous temperature (°C)"""
    return T0_ - STEP * F_RW * run_u(f)


def shown(f):
    """integer on the counter; exactly 15 only on F_OK"""
    if f >= N - 3:
        return T0_
    if f <= F_RW:
        return T0_ - STEP * f
    v = T0_ - STEP * int(round((T0_ - temp_c(f)) / STEP))
    return 16 if v == T_OK else v


def off_ms(v):
    d = abs(v - T_OK)
    return d, int(round(d * 1000 / FPS))


def au(T):
    return (288.15 / (T + 273.15)) ** 2


assert [f for f in range(N) if shown(f) == T_OK] == [F_OK]

# ---------------------------------------------------------------- Earth, coloured by temperature
# palettes: 4 light bands each for (ocean basin, land)
PAL = [  # (temp, ocean bands, land bands)
    (75, ["#5A0F14", "#B32A16", "#F2631F", "#FFB347"], ["#2E0A12", "#5E1718", "#8F2B1C", "#C24A24"]),
    (55, ["#4A1512", "#9A3A1A", "#D9742C", "#F5AE5A"], ["#33130F", "#6B2C1A", "#A14A26", "#CC7238"]),
    (40, ["#3B2A22", "#7A5A3C", "#B48A58", "#D9B67E"], ["#35221A", "#6E4A2C", "#9C6E3E", "#C2935A"]),
    (28, ["#4A2E1C", "#8A5530", "#C4823F", "#E8B06A"], ["#3A2416", "#6E4426", "#9E6634", "#C98E4E"]),
    (18, ["#2C3036", "#4C5157", "#6F7376", "#979A98"], ["#3A3024", "#5F5038", "#83704E", "#A89270"]),   # dull, dusty
]
LUSH = (["#0E2466", "#1A44B8", "#2E6FEA", "#5FA0FF"], ["#0F3D2A", "#1F7A47", "#36B35E", "#7BE07A"],
        ["#5B6094", "#B9C0E0", "#F4F6FF", "#FFFFFF"])
COLD = (["#122250", "#23407E", "#3F66A8", "#6A92CC"], ["#25304A", "#46587A", "#6F84A6", "#9DB0CC"])
ICEP = ["#4C6AA8", "#8FB4E4", "#CFE6FF", "#FFFFFF"]
PAL = [(t, [hexa(h) for h in a], [hexa(h) for h in b]) for t, a, b in PAL]
LUSH = [[hexa(h) for h in x] for x in LUSH]
COLD = [[hexa(h) for h in x] for x in COLD]
ICEP = [hexa(h) for h in ICEP]


def hot_pal(T):
    for (ta, oa, la), (tb, ob, lb) in zip(PAL, PAL[1:]):
        if T >= tb:
            u = cl((ta - T) / (ta - tb))
            return [lerp(a, b, u) for a, b in zip(oa, ob)], [lerp(a, b, u) for a, b in zip(la, lb)]
    return PAL[-1][1], PAL[-1][2]


_dx, _dy = (_xx + 0.5 - EX) / ER, (_yy + 0.5 - EY) / ER
_D2 = _dx ** 2 + _dy ** 2
_IN = _D2 <= 1
_NZ = np.sqrt(np.clip(1 - _D2, 0, 1))
_LAT = np.arcsin(np.clip(_dy, -1, 1))
_LON0 = np.arctan2(_dx, _NZ)


def _land_map():
    """real continents: land mask + ice from the 2k Earth texture, shrunk to pixel-art resolution"""
    import os
    from PIL import Image
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "earth_2k.jpg")).convert("RGB")
    a = np.asarray(im.resize((360, 180), Image.BOX)).astype(np.float32)
    sea = (a[..., 2] > a[..., 0] * 1.25) & (a[..., 2] > a[..., 1] * 1.02) & (a[..., 0] < 110)
    return ~sea


LANDMAP = _land_map()
LON_C = math.radians(8)                                  # Africa + Europe face us


def is_land(lon, lat):
    j = np.clip(((lat / math.pi + 0.5) * 180).astype(int), 0, 179)      # lat: north is negative (image rows)
    i = ((lon / TAU + 0.5) * 360).astype(int) % 360
    return LANDMAP[j, i]


def earth(img, f, T, sx, sy, jack):
    L = np.array([(sx - EX) / ER, (sy - EY) / ER, 0.9]); L = L / np.linalg.norm(L)
    b = _dx * L[0] + _dy * L[1] + _NZ * L[2]
    band = np.where(b > 0.80, 3, np.where(b > 0.42, 2, np.where(b > 0.05, 1, 0)))
    lon = _LON0 + LON_C + 0.55 * (0.77 - run_u(f)); lat = _LAT
    land = is_land(lon, lat)
    cn = np.sin(lon * 3.3 + lat * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat)
    ice = np.zeros_like(land)
    cloud = np.zeros_like(land)
    if jack:
        oc, la = LUSH[0], LUSH[1]
        cloud = (cn > 1.38)
        ice = np.abs(lat + 0.06 * np.sin(lon * 9)) > 1.22
    elif T > T_OK:
        oc, la = hot_pal(T)
    else:
        oc, la = COLD
        k = cl((T_OK - T) / 30.0)                        # ice sheets close in from both poles
        lim = lerp(1.12, -0.12, k)
        ice = np.abs(lat) + 0.10 * np.sin(lon * 6 + 1) + 0.07 * np.sin(lon * 13) > lim
    for q in range(4):
        m = _IN & (band == q)
        img[m & ~land] = oc[q]
        img[m & land] = la[q]
        img[m & ice] = ICEP[q]
        if jack:
            img[m & cloud] = LUSH[2][q]
    if T > 42 and not jack:                              # glowing cracks
        k = cl((T - 42) / 30)
        cr = np.abs(np.sin(lon * 6.3 + 2.2 * np.sin(lat * 5)) * np.cos(lat * 6.1 + 1.6 * np.sin(lon * 4))) < 0.07 * k
        img[_IN & land & cr & (band > 0)] = hexa("#FFC84A")
    if T < -8 and not jack:                             # cracks in the ice
        cr = np.abs(np.sin(lon * 5.3 + 2 * np.sin(lat * 4)) * np.cos(lat * 5.1 + 1.2 * np.sin(lon * 5))) < 0.03
        img[_IN & ice & cr & (band > 0)] = hexa("#6FA0DC")
    rimc = hexa("#8CC8FF") if jack else (lerp(hexa("#FFD9A0"), hexa("#FF7A2E"), cl((T - 18) / 50)) if T > T_OK else hexa("#BFE6FF"))
    rr = np.sqrt(_D2)
    lit = _dx * L[0] + _dy * L[1] > -0.35
    img[(rr > 1) & (rr <= 1 + 1.6 / ER) & lit] = rimc
    if jack:                                             # big aurora curtains over both poles
        ang = np.arctan2(_dy, _dx)
        for (b0, b1, base, h) in ((-2.85, -0.30, 1.16, 0.42), (0.75, 2.40, 1.10, 0.22)):
            t_ = np.clip((ang - b0) / (b1 - b0), 0, 1)
            inarc = (ang > b0) & (ang < b1)
            lo = base + 0.06 * np.sin(t_ * 9.0) + 0.03 * np.sin(t_ * 23 + 1)
            hi = lo + h * (0.55 + 0.45 * np.sin(math.pi * t_)) * (0.8 + 0.2 * np.sin(t_ * 14 + 2))
            cur = inarc & (rr > lo) & (rr < hi)
            q = np.clip((rr - lo) / (hi - lo + 1e-6), 0, 1)
            fold = (np.sin(t_ * 70) > 0.2)
            cg = np.where(fold[..., None], hexa("#7DFFC2"), hexa("#3EE89A"))
            m1 = cur & (q < 0.6)
            img[m1] = cg[m1]
            m2 = cur & (q >= 0.6) & (q < 0.82) & (((_xx + _yy) % 2 == 0) | fold)
            img[m2] = hexa("#C8FFE4")
            m3 = cur & (q >= 0.82) & ((_xx + _yy) % 2 == 0)
            img[m3] = hexa("#FF7AD9")
        img[(rr > 1 + 1.6 / ER) & (rr <= 1 + 3.2 / ER) & (((_xx + _yy) % 2) == 0)] = C['m']


# ---------------------------------------------------------------- static scenery
_r = random.Random(19)
DUST = [(_r.random(), _r.random(), _r.choice((0.5, 0.8, 1.3))) for _ in range(54)]


def _clean_bg():
    g = PX.BG.copy()
    x0, x1, y0, y1 = 4, 131, 22, 76                      # title + counter area: no fixed stars behind letters
    for y in range(y0, y1):
        for par in (0, 1):
            vals, cnt = np.unique(g[y, par::2], axis=0, return_counts=True)
            base = vals[np.argmax(cnt)]
            xs = np.arange(x0 + (par - x0) % 2, x1, 2)
            g[y, xs] = base
    return g


BG = _clean_bg()


def in_text(x, y):
    return (6 <= x <= 128 and 24 <= y <= 43) or (38 <= x <= 97 and 43 < y <= 74)


STEAM = [(_r.choice((-1, 1)) * _r.uniform(0.28, 1.25), _r.random(), _r.uniform(0.8, 1.4)) for _ in range(26)]
SNOW = [(_r.random(), _r.random(), _r.uniform(0.6, 1.3), _r.choice((1, 1, 2))) for _ in range(60)]
CONF = [(_r.randrange(LW), _r.randrange(92, 204), _r.choice('ympqr')) for _ in range(90)]


def sun_state(f):
    d = au(temp_c(f))
    r = 13.6 / d
    u = cl((36 - r) / 27)
    return lerp(108, 116, u), lerp(122, 110, u), r


def sun(img, f, x, y, r):
    d = np.hypot(_xx + 0.5 - x, _yy + 0.5 - y)
    ang = np.arctan2(_yy + 0.5 - y, _xx + 0.5 - x)
    ray = r * (1.32 + 0.10 * np.sin(ang * 10 + f * 0.5)) + 2
    img[(d <= ray) & (((_xx + _yy) % 2) == 0)] = hexa("#FF8A3D")
    img[(d <= ray * 0.9) & (((_xx + _yy) % 2) == 1)] = hexa("#C2410C")
    img[d <= r] = C['Y']
    img[d <= r * 0.86] = C['y']
    img[d <= r * 0.55] = hexa("#FFF6C8")


def scene(f):
    T = temp_c(f)
    u = run_u(f)
    jack = f == F_OK
    img = BG.astype(np.float32)
    hot, cold = cl((T - 15) / 60), cl((15 - T) / 43)
    if not jack:                                         # the whole sky warms / cools (stepped, pixel style)
        stepq = lambda v: round(v * 6) / 6
        a = 0.50 * stepq(hot)
        img = img * (1 - a) + hexa("#7A1E1E") * a
        a = 0.42 * stepq(cold)
        img = img * (1 - a) + hexa("#1E5C9A") * a
    # dust rushes toward the Sun = we are drifting away from it
    run = 260 * u
    sp = 260 / F_RW if f <= F_RW else 9
    for (a, b, w) in DUST:
        x = (a * 175 + run * 0.62 * w) % 175 - 20
        y = (b * 260 - run * 0.78 * w) % 260 - 10
        n = int(2 + 1.1 * sp * w) if sp > 1 else 1
        for k in range(n):
            xi, yi = int(x - 0.62 * k), int(y + 0.78 * k)
            if 0 <= xi < LW and 0 <= yi < LH and not in_text(xi, yi):
                img[yi, xi] = (205, 210, 245) if w > 1 else (140, 146, 200)
    sx, sy, sr = sun_state(f)
    sun(img, f, sx, sy, sr)
    rogue(img, f, u)
    earth(img, f, T, sx, sy, jack)
    # steam from the boiling planet
    if T > 30 and not jack:
        k = cl((T - 30) / 35)
        for (a, ph, w) in STEAM:
            q = (ph + f / 24 * w) % 1.0
            x = EX + (ER + 1) * math.sin(a) + 3 * math.sin(q * 7 + a * 5)
            y = EY - (ER + 1) * math.cos(a) - 20 * q
            rr = 3.4 * k * math.sin(math.pi * cl(q * 1.05)) * w
            if rr > 0.7 and abs(x - EX) > 13:
                disk_px(img, x, y, rr, hexa("#FFE3C8") if q < 0.5 else hexa("#D9A79A"))
    # ---- Cosmo
    if jack:
        expr = "hero"
    elif T < T_OK:
        expr = "shock"
    else:
        expr = "worry"
    spr = SPR[expr]
    hop = 0
    shx = 0
    if jack:
        hop = 11
    elif T > T_OK:                                       # hot feet: hops quickly, slower as it cools down
        per = 8
        hop = int(round((1 + 5 * hot) * abs(math.sin(math.pi * f / per))))
        spr = kick(spr, f)
    elif F_OK < f < 73:
        shx = 1 if f % 2 else -1
    elif F_TOP < f <= F_RW:
        shx = (0, 0, 1, 0, -1, 0)[f % 6]
    x0, y0 = EX - 19 + shx, FEET - 48 - hop
    if f > F_RW and T <= T_OK:
        y0 = FEET - 48
    # red-hot / blue-cold tint is applied on the sprite's area only
    before = img.copy()
    blit(img, spr, x0, y0)
    m = np.any(before != img, axis=2)
    if hot > 0.05 and not jack:
        a = 0.28 * hot
        img[m] = img[m] * (1 - a) + hexa("#FF4A2A") * a
    if cold > 0.05:
        a = 0.22 * cold
        img[m] = img[m] * (1 - a) + hexa("#4FA8FF") * a
    anchor(img, f, x0, y0, sx, sy, sr, jack)
    # sweat drops fly off while it is hot
    if T > 24:
        for j in range(4):
            q = (f / 11 + j * 0.27) % 1.0
            s_ = -1 if j % 2 else 1
            x, y = x0 + 19 + s_ * (16 + 9 * q), y0 + 8 + 4 * j - 10 * q + 22 * q * q
            xi, yi = int(x), int(y)
            if 0 <= xi < LW - 1 and 0 <= yi < LH - 2:
                img[yi:yi + 2, xi] = C['q']; img[yi + 1, xi] = C['Q']
    # ice cube climbs up around Cosmo
    if f > F_OK:
        ck = cl((f - 66) / 11) if f <= F_RW else cl((-T - 5) / 20)
        if ck > 0:
            bx0, bx1 = EX - 23, EX + 20
            by1 = FEET + 2
            by0 = int(round(lerp(by1, FEET - 52, ck)))
            reg = img[by0:by1, bx0:bx1]
            reg[:] = reg * 0.72 + hexa("#9ADCFF") * 0.28
            for k in range(0, by1 - by0):                # glossy diagonals
                for w0 in (4, 5, 11):
                    xx = bx0 + w0 + int((by1 - by0 - k) * 0.35)
                    if bx0 < xx < bx0 + 17 and (by0 + k) < FEET - 20:
                        img[by0 + k, xx] = img[by0 + k, xx] * 0.5 + 127
            img[by0:by1, bx0] = img[by0:by1, bx1 - 1] = hexa("#EAF8FF")
            img[by0, bx0:bx1] = hexa("#FFFFFF")
            img[by1 - 1, bx0:bx1] = hexa("#7FB8E8")
            img[by0 - 1, bx0:bx1] = C['k']; img[by0:by1, bx0 - 1] = C['k']; img[by0:by1, bx1] = C['k']
            for (qx, qy) in ((bx0, by0), (bx1 - 1, by0)):   # chipped corners
                img[qy, qx] = C['k']
            if ck > 0.3:                                 # snow cap + icicles
                for x in range(bx0 + 1, bx1 - 1):
                    h_ = 1 + int(1.6 + 1.6 * math.sin(x * 1.1) + 1.2 * math.sin(x * 0.47 + 2))
                    img[by0 + 1:by0 + 1 + h_, x] = 255
            if ck >= 1 and (f // 4) % 3 == 0:            # sparkle on the cube
                px, py = bx1 - 7, by0 + 6
                img[py, px - 2:px + 3] = 255; img[py - 2:py + 3, px] = 255
    # snow
    if T < 6:
        k = cl((6 - T) / 25)
        for (a, b, w, sz) in SNOW[:int(60 * k)]:
            x = int((a * LW + 5 * math.sin(f / 9 + a * 20)) % LW)
            y = int((b * 190 + f * 1.5 * w) % 190) + 48
            if 0 <= x < LW - 1 and y < LH - 1 and not in_text(x, y):
                img[y:y + sz, x:x + sz] = (240, 248, 255)
    if jack:
        for (x, y, ck) in CONF:
            if not (EX - 20 <= x <= EX + 20 and 88 <= y <= FEET) and math.hypot(x - EX, y - EY) > ER + 4:
                img[y:y + 2, x:x + 1] = C[ck]
        for (x, y) in ((EX - 27, 104), (EX + 27, 100), (EX - 30, 128)):
            img[y, x - 2:x + 3] = C['y']; img[y - 2:y + 3, x] = C['y']
        # a little flag-sized flower field on top of the world
        def bloom(x, y, ck):
            img[y - 1:y + 2, x] = C['M']
            img[y - 5:y - 1, x - 1:x + 2] = C[ck]; img[y - 4:y - 2, x - 2:x + 3] = C[ck]
            img[y - 3, x] = C['Y']
        for x, ck in ((EX - 34, 'p'), (EX - 28, 'y'), (EX - 22, 'r'), (EX + 20, 'p'), (EX + 26, 'y'), (EX + 32, 'r')):
            y = int(EY - math.sqrt(ER ** 2 - (x - EX) ** 2))
            bloom(x, y, ck)
        for (x, y, ck) in ((EX - 20, EY - 6, 'p'), (EX - 8, EY + 8, 'y'), (EX + 6, EY - 12, 'r'),
                           (EX + 14, EY + 14, 'p'), (EX - 26, EY + 18, 'y'), (EX + 24, EY - 2, 'y')):
            bloom(x, y, ck)
    dk = 0.55 * cl((u - F_TOP / F_RW) / (1 - F_TOP / F_RW))   # dragged into the dark
    if dk > 0:
        img = img * (1 - dk) + hexa("#02030C") * dk
    return np.clip(img, 0, 255).astype(np.uint8)


RX, RY = -4, 112


def rogue(img, f, u):
    """the rogue planet that drags Earth away: dark violet, lit on the Sun side, pulling streaks toward it"""
    r = 30 + 12 * u
    d = np.hypot(_xx + 0.5 - RX, _yy + 0.5 - RY)
    m = d <= r
    lx = (_xx + 0.5 - RX) / r
    img[m] = hexa("#1C1230")
    img[m & (lx > 0.35)] = hexa("#3A2560")
    img[m & (lx > 0.70)] = hexa("#6B3FA8")
    for (cx, cy, cr) in ((0.25, -0.35, 0.16), (0.45, 0.30, 0.12), (-0.1, 0.1, 0.2)):
        img[np.hypot(_xx + 0.5 - (RX + cx * r), _yy + 0.5 - (RY + cy * r)) <= cr * r] = hexa("#140B24")
    img[(d > r) & (d <= r + 1.2) & (lx > 0.2)] = hexa("#B98CFF")
    # gravity pull: dotted streaks from Earth toward the rogue planet, dots flowing in
    for j, (a0, a1) in enumerate(((-0.95, -0.55), (-0.45, -0.25), (0.05, 0.25))):
        p0 = (EX + ER * math.cos(math.pi + a0 + 0.6), EY + ER * math.sin(math.pi + a0 + 0.6) - 8)
        ang = math.atan2(p0[1] - RY, p0[0] - RX)
        p1 = (RX + (r + 3) * math.cos(ang), RY + (r + 3) * math.sin(ang))
        L_ = math.hypot(p0[0] - p1[0], p0[1] - p1[1])
        for k in range(int(L_ // 2)):
            q = (k * 2 + (f + j) % 2) / L_
            x, y = int(lerp(p0[0], p1[0], q)), int(lerp(p0[1], p1[1], q))
            if 0 <= x < LW and 0 <= y < LH and not in_text(x, y):
                img[y, x] = hexa("#D2B4FF")


def anchor(img, f, x0, y0, sx, sy, sr, jack):
    """Cosmo's anchor: aim line + reticle on the Sun; on the jackpot frame a golden chain locks Earth to the Sun"""
    hx, hy = x0 + 31, y0 + 22
    ang = math.atan2(sy - hy, sx - hx)
    ex, ey = sx - (sr + 2) * math.cos(ang), sy - (sr + 2) * math.sin(ang)
    L_ = math.hypot(ex - hx, ey - hy)
    if jack:
        for k in range(int(L_)):
            x, y = int(lerp(hx, ex, k / L_)), int(lerp(hy, ey, k / L_))
            img[y - 2:y + 3, x] = C['k']
        for k in range(int(L_)):
            x, y = int(lerp(hx, ex, k / L_)), int(lerp(hy, ey, k / L_))
            img[y - 1:y + 2, x] = C['Y']
            img[y - 1, x] = hexa("#FFF6C8")
            if k % 4 == 0:
                img[y - 1:y + 2, x] = C['y']
        ax, ay = int(ex), int(ey)                        # the anchor hook bites the Sun
        img[ay - 4:ay + 5, ax - 1:ax + 2] = C['k']; img[ay - 3:ay + 4, ax] = C['y']
        img[ay - 4, ax - 3:ax + 4] = C['k']; img[ay + 4, ax - 3:ax + 4] = C['k']
        return
    if F_TOP < f < N - 4:
        return
    on = (f // 2) % 2 == 0
    for k in range(0, int(L_), 3):
        x, y = int(lerp(hx, ex, k / L_)), int(lerp(hy, ey, k / L_))
        img[y, x] = C['y'] if on else hexa("#B08A2E")
    rr = sr + 4
    for a in np.linspace(0, TAU, 40, endpoint=False):
        if (a % (TAU / 4)) < TAU / 4 * 0.6:
            x, y = int(sx + rr * math.cos(a + f * 0.1)), int(sy + rr * math.sin(a + f * 0.1))
            if 0 <= x < LW and 0 <= y < LH:
                img[y, x] = C['y']
    # the anchor launcher in Cosmo's paw
    img[hy - 1:hy + 2, hx - 3:hx + 3] = C['k']; img[hy, hx - 2:hx + 2] = hexa("#C9CCE8"); img[hy, hx + 2] = C['y']


# ---------------------------------------------------------------- crisp UI
def status(f):
    v = shown(f)
    if F_RW < f < N - 3:
        return "REWIND", "#C9CCE8"
    if v == T_OK:
        return "JUST RIGHT!", MINT
    if abs(v - T_OK) <= 3:
        return "SO CLOSE!", GOLD
    return ("TOO HOT", "#FF7A5C") if v > T_OK else ("TOO COLD", ICE)


def ui(c, f):
    v = shown(f)
    st, sc = status(f)
    ok = f == F_OK
    size = fit_size("PAUSE AT EXACTLY 15°C", TF_BLACK, 84, 960)
    f2 = font(TF_BLACK, size)
    w1, w2 = f2.measureText("PAUSE AT EXACTLY "), f2.measureText("15°C")
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, "PAUSE AT EXACTLY ", x + w1 / 2, 282, f2, WHITE, 1)
    shadow_text(c, "15°C", x + w1 + w2 / 2, 282, f2, MINT, 1)
    sub = "A ROGUE PLANET IS DRAGGING EARTH AWAY"
    draw_text(c, sub, W / 2, 334, font(TF_BOLD, fit_size(sub, TF_BOLD, 36, 940)), P("#E4E6FA"), track=2)
    num = f"{v}°C".replace("-", "−")
    fn = font(TF_NUM, 150)
    draw_text(c, num, W / 2 + 4, 498, fn, P("#05071A", 0.75, blur=9))
    draw_text(c, num, W / 2, 492, fn, P(sc))
    fv = int(round(v * 9 / 5 + 32))
    draw_text(c, f"{fv}°F".replace("-", "−"), W / 2 + fn.measureText(num) / 2 + 24, 492, font(TF_BOLD, 40),
              P(MINT if ok else "#C9CCE8", 1.0 if ok else 0.85), align="l")
    if not ok:
        fr = font(TF_BLACK, 24)
        for i, w_ in enumerate(("ROGUE", "PLANET")):
            draw_text(c, w_, 20, 870 + 30 * i, fr, P("#D2B4FF", 0.95), align="l", track=2)
    shadow_text(c, "@thespacecut", W / 2, 1600, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    fail = F_TOP + 2 <= f <= F_RW
    if ok:
        l, tp, r, b = 110, 526, 970, 694
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 14, tp - 14, r + 14, b + 14), 42, 42), P(MINT, 0.55, blur=22))
        rrect(c, l, tp, r, b, 32, P("#0A0820", 0.92)); rrect(c, l, tp, r, b, 32, P(MINT, stroke=6))
        draw_text(c, "JUST RIGHT!", W / 2, tp + 90, font(TF_BLACK, 92), P(MINT))
        draw_text(c, "EARTH ANCHORED · 0° off · 0 ms", W / 2, tp + 142, font(TF_BOLD, 38), P(WHITE))
        return
    if fail:
        k = back_out(cl((f - F_TOP - 1) / 4))
        c.save(); c.translate(W / 2, 614); c.scale(k, k)
        rrect(c, -420, -88, 420, 88, 30, P("#0A0820", 0.9)); rrect(c, -420, -88, 420, 88, 30, P(GOLD, stroke=6))
        draw_text(c, "SEND THIS TO A FRIEND", 0, -12, font(TF_BLACK, 62), P(GOLD))
        draw_text(c, "WHO'D FREEZE EARTH", 0, 56, font(TF_BLACK, 54), P(WHITE))
        c.restore()
        k = back_out(cl((f - F_TOP - 2) / 5))
        c.save(); c.translate(490, 1392); c.rotate(-4); c.scale(k, k)
        rrect(c, -390, -84, 390, 84, 24, P("#0A0820", 0.92)); rrect(c, -390, -84, 390, 84, 24, P(ICE, stroke=7))
        draw_text(c, "TOO LATE · EARTH FROZE", 0, -8, font(TF_BLACK, fit_size("TOO LATE · EARTH FROZE", TF_BLACK, 62, 710)), P(ICE))
        draw_text(c, "COMMENT YOUR ° OFF + ms", 0, 50, font(TF_BOLD, 36), P(WHITE), track=1)
        c.restore()
        return
    # status pill: your personal score on every frame
    fs, fs2 = font(TF_BLACK, 46), font(TF_BOLD, 34)
    if st == "REWIND":
        l1, l2 = "REWIND", "ONE MORE TRY?"
    else:
        d, ms = off_ms(v)
        l1, l2 = f"{st} · {d}° OFF", f"{ms} ms {'EARLY' if v > T_OK else 'LATE'}"
    pw = max(fs.measureText(l1), fs2.measureText(l2)) / 2 + 44
    rrect(c, W / 2 - pw, 516, W / 2 + pw, 624, 34, P("#0A0820", 0.85)); rrect(c, W / 2 - pw, 516, W / 2 + pw, 624, 34, P(sc, stroke=4))
    draw_text(c, l1, W / 2, 566, fs, P(sc))
    draw_text(c, l2, W / 2, 607, fs2, P(WHITE, 0.9), track=1)
    # where Earth is: distance from the Sun, true scale
    x0, x1, y = 150, 930, 664
    X = lambda d: lerp(x0, x1, cl((d - 0.66) / (1.40 - 0.66)))
    rrect(c, x0 - 34, y - 26, x1 + 34, y + 62, 28, P("#0A0820", 0.72))
    xe = X(1.0)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 8, x1, y + 8), 8, 8), skia.Paint(
        AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
        [col("#FF4E4E"), col("#FFB04A"), col(MINT), col("#58B8FF"), col("#4F7BFF")], [0, 0.36, (xe - x0) / (x1 - x0), 0.74, 1])))
    fl = font(TF_BOLD, 28)
    draw_text(c, "VENUS", x0 - 6, y + 46, fl, P("#FFB9A6"), align="l", track=1)
    draw_text(c, "EARTH'S ORBIT", xe, y + 46, fl, P(MINT), track=1)
    draw_text(c, "DEEP SPACE", x1 + 6, y + 46, fl, P("#B9D6FF"), align="r", track=1)
    c.drawLine(xe, y - 18, xe, y + 18, P(WHITE, stroke=5))
    mx = X(au(temp_c(f)))
    c.drawCircle(mx, y, 19, P(WHITE)); c.drawCircle(mx, y, 19, P("#0A0820", stroke=6))


def render(c, t):
    f = int(round(t * FPS)) % N
    img = scene(f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    sx_ = sy_ = 0.0
    if 77 <= f <= 82:                                    # the cube snaps shut
        k = (83 - f) / 6
        sx_, sy_ = 12 * k * (1 if f % 2 else -1), 7 * k * (1 if f % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    z = 1.015 if sx_ else 1.0
    c.scale(z, z); c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if f in (77, 78, 79):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#DFF4FF", (0.45, 0.28, 0.12)[f - 77]))
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.08)
    A.whoosh(0.0, F_OK / FPS, g=0.22, lo=900, hi=5000)           # sizzling heat dies down
    A.rumble(0.0, F_OK / FPS, g=0.25, env=lambda u: (1 - u))
    for f in range(0, F_OK, 4):
        A.beep(f / FPS, 1000 - 7 * f, 0.03, g=0.07)               # falling pitch = falling temperature
    A.chime(F_OK / FPS, 1318.5, g=0.34, dec=0.32)                 # 'ding' exactly on 15 °C
    A.chime(F_OK / FPS, 659.25, g=0.16, dec=0.6)
    for k in range(6):                                            # ice crackles up
        A.tick((66 + 2 * k) / FPS, g=0.16, f=3200 + 350 * k)
    A.thump(77 / FPS, 0.34, 60, dec=0.35)
    A.chime(77 / FPS, 2093, g=0.10, dec=0.5); A.chime(79 / FPS, 2637, g=0.07, dec=0.5)
    A.whoosh(80 / FPS, F_RW / FPS, g=0.10, lo=500, hi=1200)       # cold wind
    A.sweep(F_RW / FPS, DUR, 500, 2000, g=0.06, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
