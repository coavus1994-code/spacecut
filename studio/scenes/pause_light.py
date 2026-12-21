"""Pause challenge #11 — Can You Outpause Light? (speed of light in REAL TIME + question title, Christmas).
Cosmo fires a laser at the Moon's Christmas tree. Light covers 299,792 km/s / 30 fps = 9,993 km in one video frame, so
one frame = 10,000 km of light, and the average surface-to-surface gap (384,400 - 6,371 - 1,737 = 376,292 km) is crossed
in 1.255 s: the first frame after arrival is frame 38 after launch (1.27 s). Pause = Cosmo switches the laser off.
ONE frame (52) = the Moon turns gold and is wrapped in Christmas lights. Every other frame shows the score:
"N0,000 km OFF · N FRAMES · N×33 ms EARLY/LATE". Miss it -> the laser stays on, the Moon melts like cheese and buries the
village and Cosmo; then everything rewinds to frame 0.
Fiction / simplified: a laser cannot melt or light up the Moon, a beam is invisible from the side in space, seeing the Moon
light up from Earth takes another 1.3 s, the big picture is not to scale (the strip on top is).
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, tri_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa
from pause_crush import stamp, new
from pause_bh import kick

C_KM_F = 299792.458 / 30          # km of light per video frame
GAP_KM = 384400 - 6371 - 1737     # 376,292 km
G_FIRE = 14
F_OK = 52                         # 1.73 s: first frame after the light has arrived
F_MELT = 60
F_CARD = 66
F_RW = 95
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
assert (F_OK - G_FIRE) * C_KM_F >= GAP_KM > (F_OK - 1 - G_FIRE) * C_KM_F

# ---------------------------------------------------------------- geometry (low-res px)
MX, MY, MR = 90.0, 101.0, 19.0    # Moon
BX, BY = 34.0, 150.0              # laser pivot
_d = math.hypot(MX - BX, MY - BY)
UX, UY = (MX - BX) / _d, (MY - BY) / _d
BARREL = 9.0
GX, GY = BX + BARREL * UX, BY + BARREL * UY                # muzzle
GAP = _d - BARREL - MR                                     # muzzle -> Moon surface
HX, HY = GX + GAP * UX, GY + GAP * UY                      # impact point
SC = 0.66
CX, CY = 15.0, 139.0
PX0, PX1, PY0, PY1 = 62, 1018, 1320, 1564                  # bottom instrument panel


def ground(x):
    return 155 + 7 * ((x - 40) / 95.0) ** 2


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


def light_frac(g):
    """how much of the gap the light has crossed (0..1)"""
    return cl((g - G_FIRE) * C_KM_F / GAP_KM)


# ---------------------------------------------------------------- deterministic randomness
_r = random.Random(23)
TW = [(_r.randrange(LW), _r.randrange(48, 135), _r.random()) for _ in range(26)]
SNOW = [(_r.uniform(0, LW), _r.uniform(0, 1), _r.uniform(0.35, 0.8), _r.uniform(0, 6)) for _ in range(34)]
CHG = [(_r.uniform(0, TAU), _r.uniform(9, 22), _r.uniform(0, 1)) for _ in range(16)]
CONF = [(_r.randrange(2, LW - 2), _r.randrange(66, 160), _r.choice('ympqr')) for _ in range(70)]
FW_ = [(18, 84, 11, 'y'), (46, 72, 9, 'p'), (124, 74, 8, 'q'), (66, 108, 8, 'm'), (124, 136, 9, 'y'), (22, 108, 8, 'r')]
DRIP = [(-0.86, 4, 1.2, 2), (-0.62, 0, 2.1, 3), (-0.36, 6, 1.5, 2), (-0.1, 1, 2.6, 4), (0.18, 5, 1.7, 2), (0.42, 2, 2.3, 3), (0.72, 7, 1.4, 2)]
HOLES = [(_r.uniform(0, LW), _r.uniform(-60, 60), _r.uniform(1.2, 2.8)) for _ in range(80)]
BITES = [(-0.95, -0.35, 0.36, F_MELT + 56), (0.98, 0.0, 0.40, F_MELT + 72), (-0.35, -1.0, 0.38, F_MELT + 88), (0.62, -0.85, 0.36, F_MELT + 102), (-0.80, 0.25, 0.42, F_MELT + 114), (0.1, -0.55, 0.36, F_MELT + 124)]
CRAT = [(-0.35, -0.42, 0.20), (0.30, -0.15, 0.26), (-0.10, 0.38, 0.17), (0.52, 0.42, 0.14), (-0.62, 0.12, 0.12), (0.12, -0.68, 0.12), (0.28, 0.72, 0.10)]
ICE = [(_r.randrange(2, LW - 4), _r.randrange(176, 238)) for _ in range(46)]
BG = PX.BG.astype(np.float32)

MOON = [hexa(h) for h in ("#5D6488", "#9299BC", "#C9CEE6", "#F1F3FF")]
GOLDM = [hexa(h) for h in ("#C97A12", "#FFB627", "#FFD95A", "#FFF6C8")]
CHEESE = [hexa(h) for h in ("#D98A14", "#FFB627", "#FFCF3E", "#FFE98A")]
BULB = ["#FF4E4E", "#7EF0C8", "#4CC3FF", "#FFE066", "#FF7AE0"]


# ---------------------------------------------------------------- sprites
HATY = 13


def santa(expr, f=0, kicking=False, cheesy=False):
    """Cosmo with a Santa hat (canvas is HATY rows taller than the base sprite)"""
    g0 = kick(SPR[expr], f) if kicking else SPR[expr]
    h, w = g0.shape
    g = np.full((h + HATY, w), '.', dtype='<U1')
    g[HATY:] = g0
    g[HATY - 2:HATY + 2, 26:32][np.isin(g[HATY - 2:HATY + 2, 26:32], ['r', 's', 'k'])] = '.'
    for y in range(12):                                   # cone, leaning right
        half = 1.5 + 0.68 * y
        cx = 19 + 5.0 * (1 - y / 11) ** 1.6
        for x in range(w):
            if abs(x + 0.5 - cx) <= half:
                g[y + 2, x] = 'r'
    for y in range(HATY - 0, HATY + 4):                   # fur band
        r = {0: 9, 1: 10, 2: 11, 3: 10}[y - HATY]
        g[y, 19 - r:19 + r] = 'c' if y < HATY + 3 else 's'
    g[0:4, 23:28] = 'c'; g[0, 23] = g[0, 27] = g[3, 23] = '.'
    rgb, m = new(*g.shape)
    for k, colr in C.items():
        rgb[g == k] = colr
    m[:] = g != '.'
    if cheesy:                                            # fondue poured over the hat and helmet
        yy, xx = np.mgrid[0:g.shape[0], 0:w]
        edge = 20 + 5 * np.sin(xx * 0.9) + 3 * np.sin(xx * 0.37 + 1)
        c_ = m & (yy < edge) & (yy > 5)
        rgb[c_] = CHEESE[2]; rgb[c_ & (yy > edge - 2)] = CHEESE[0]; rgb[c_ & (yy < 9)] = CHEESE[3]
    return rgb, m


def grid_spr(rows, pal):
    rgb, m = new(len(rows), len(rows[0]))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                rgb[y, x] = hexa(pal[ch]); m[y, x] = True
    return rgb, m


HOUSE = grid_spr(["...ww....", "..wwww...", ".wwwwwww.", "wwbbbbbww", ".byybyyb.", ".byybyyb.", ".bbbdbbb.", ".bbbdbbb."],
                 {'w': "#F4F6FF", 'b': "#B5533C", 'y': "#FFE066", 'd': "#5A2A22"})
PINE = grid_spr(["...w...", "..gwg..", "..ggg..", ".wgggw.", ".ggggg.", "wgggggw", "ggggggg", "...t..."],
                {'w': "#F4F6FF", 'g': "#1F7A47", 't': "#7A4A2A"})
MOUSE = grid_spr([".kk...kk.", "kppk.kppk", "kpgkkkgpk", ".kgggggk.", ".geggegg.", ".gggpggg.", "..ggggg.."],
                 {'k': "#6E77A8", 'p': "#FF8FA3", 'g': "#C3C8D6", 'e': "#140F2E"})
TREE_ROWS = [".....g.....", "....ggg....", "....ggg....", "...ggggg...", "..ggggggg..", "...ggggg...", "..ggggggg..", ".ggggggggg.",
             "..ggggggg..", ".ggggggggg.", "ggggggggggg", ".....t.....", ".....t....."]


def tree(lit):
    rgb, m = grid_spr(TREE_ROWS, {'g': "#2FB56A" if lit else "#1B5E3C", 't': "#7A4A2A"})
    for i, (x, y) in enumerate([(5, 2), (4, 4), (7, 4), (5, 6), (3, 7), (7, 8), (4, 9), (9, 10), (6, 10), (2, 10)]):
        rgb[y, x] = hexa(BULB[i % 5]) if lit else hexa("#39406B")
    return rgb, m


STAR = grid_spr(["...s...", "...s...", "sssssss", ".sssss.", "..sss..", ".ss.ss.", ".s...s."], {'s': "#8C92A8"})
TREE = {k: tree(k) for k in (False, True)}


def star_px(img, cx, cy, r, colr):
    dx, dy = np.abs(_xx + 0.5 - cx), np.abs(_yy + 0.5 - cy)
    img[(np.sqrt(dx) + np.sqrt(dy)) <= math.sqrt(r)] = colr


# ---------------------------------------------------------------- melt state
def melt(g):
    """(cx, cy, rx, ry) of the sagging Moon"""
    if g == F_OK:                                         # the lit Moon pops bigger on the one frame
        return MX, MY, MR * 1.16, MR * 1.16
    if g < F_MELT:
        return MX, MY, MR, MR
    u = g - F_MELT
    q = ss(u / 32)
    q2 = cl((u - 35) / 100)
    k = 1 - 0.30 * q2
    return MX, MY + 5 * q + 4 * q2, MR * (1 + 0.10 * q) * k, MR * (1 - 0.30 * q) * k


def cheese_y(x, g):
    """surface of the cheese flood (low-res y); below the ground = nothing there yet"""
    u = g - F_MELT - 5
    if u <= 0:
        return np.full_like(np.asarray(x, float), 200.0)
    top = min(34.0, 1.6 * u) + (16 * cl((u - 34) / 100) if u > 34 else 0)
    front = MX - 5.2 * u
    h = np.minimum(top, np.maximum(0, (x - front) * 0.8))
    return 171 - h + 1.0 * np.sin(np.asarray(x) * 0.16 + g * 0.35)


# ---------------------------------------------------------------- drawing
def moon(img, g, jack):
    cx, cy, rx, ry = melt(g)
    dx, dy = (_xx + 0.5 - cx) / rx, (_yy + 0.5 - cy) / ry
    d2 = dx ** 2 + dy ** 2
    inn = d2 <= 1
    b = dx * -0.45 + dy * -0.5 + np.sqrt(np.clip(1 - d2, 0, 1)) * 0.74
    band = np.where(b > 0.84, 3, np.where(b > 0.42, 2, np.where(b > 0.05, 1, 0)))
    pal = np.stack(GOLDM if jack else MOON)
    for (px, py, pr, gb) in BITES:                        # IG: the mice eat the Moon bite by bite
        if g >= gb:
            inn &= np.hypot(dx - px, dy - py) > pr
    colr = pal[band]
    crat = np.zeros_like(inn)
    for (px, py, pr) in CRAT:
        d = np.hypot(dx - px, dy - py)
        crat |= d < pr
    colr = np.where(crat[..., None], pal[np.maximum(0, band - 1)], colr)
    late = g > F_OK
    if late:                                              # heat spreads from the impact point, then it is all cheese
        u = g - F_OK
        hd = np.hypot(dx - (HX - MX) / MR, dy - (HY - MY) / MR)
        ch = np.stack(CHEESE)[np.where(crat, np.maximum(0, band - 1), band)]
        q = hd < 0.30 * u
        colr = np.where(q[..., None], ch, colr)
        hot = 0.60 * cl(1.4 - u / 9)                      # the whole face flushes red at once, with glowing cracks
        colr = colr * (1 - hot) + hexa("#E8182E") * hot
        crack = (np.abs(np.sin(np.arctan2(dy - (HY - MY) / MR, dx - (HX - MX) / MR) * 9 + 2.2 * np.sin(hd * 7))) < 0.16) & (hd < 0.55 + 0.3 * u)
        colr = np.where((crack & (u < 9))[..., None], hexa("#FFD23E"), colr)
        ring = (hd >= 0.30 * u - 0.32) & (hd < 0.30 * u)
        colr = np.where(ring[..., None], hexa("#FF4E4E"), colr)
        core = hd < 0.34 + 0.05 * math.sin(g * 1.7)
        colr = np.where(core[..., None], hexa("#FFF6C8"), colr)
    edge = (d2 > 1) & (np.hypot(_xx + 0.5 - cx, (_yy + 0.5 - cy) * rx / ry) <= rx + 1.3)
    p_ = np.pad(inn, 1)
    if g >= BITES[0][3]:                                  # outline follows the bites
        edge = (p_[:-2, 1:-1] | p_[2:, 1:-1] | p_[1:-1, :-2] | p_[1:-1, 2:]) & ~inn
    img[edge] = C['k']
    img[inn] = colr[inn]
    if jack:                                              # thick strings of Christmas lights wrapped around it
        for k, off in enumerate((-0.66, -0.16, 0.36, 0.78)):
            hw = math.sqrt(max(0.0, 1 - min(1, abs(off)) ** 2))
            for i in range(60):
                t = -1 + 2 * i / 59
                x = cx + rx * hw * t * 0.99
                y = cy + ry * (off + 0.20 * (1 - t * t) - 0.10 * t)
                if (x - cx) ** 2 + (y - cy) ** 2 < (rx + 0.5) ** 2:
                    img[int(y):int(y) + 2, int(x)] = hexa("#14523A")
            nb = 6 if k in (1, 2) else 4
            for i in range(nb):
                t = -0.9 + 1.8 * i / (nb - 1)
                x = cx + rx * hw * t
                y = cy + ry * (off + 0.20 * (1 - t * t) - 0.10 * t)
                xi, yi = int(x), int(y)
                disk_px(img, xi + 1, yi + 1.5, 3.7, C['k'])          # fat glowing bulbs
                disk_px(img, xi + 1, yi + 1.5, 2.7, hexa(BULB[(i + k) % 5]))
                img[yi:yi + 2, xi:xi + 1] = 255


def tree_on_moon(img, g, jack):
    cx, cy, rx, ry = melt(g)
    x, y, rot = cx + 3, cy - ry - 5.0, 0.12
    u = g - F_MELT - 6
    if u > 0:                                             # slides off the melting Moon and lands in the cheese
        q = cl(u / 14)
        x += 17 * q + (0 if q < 1 else 0)
        y = y + (6 * q + 62 * q ** 2.2)
        rot += 1.9 * q
        ys = float(cheese_y(x, g)) if q >= 1 else 999
        y = min(y, ys + 1) if q >= 1 else min(y, 158)
        x = min(x, LW - 14)
    elif g > F_OK:
        x += 0.8 * (1 if g % 2 else -1)
    stamp(img, TREE[jack], x, y, rot=rot, outline=True)
    if u <= 0:
        sx, sy = x + 0.9, y - 7.5
        if jack:
            star_px(img, sx, sy, 17, hexa("#FFB627")); star_px(img, sx, sy, 12, hexa("#FFF6C8"))
            disk_px(img, sx, sy, 2.6, C['y'])
        else:
            stamp(img, STAR, sx, sy, outline=True)


def beam(img, g, jack):
    if g < G_FIRE:                                        # charging: sparks are sucked into the muzzle
        q = (g + 1) / G_FIRE
        for (a, r0, ph) in CHG:
            u = (g / 9 + ph) % 1
            r = r0 * (1 - u)
            x, y = GX + r * math.cos(a), GY + r * math.sin(a)
            if 0 <= x < LW - 1 and 0 <= y < 168:
                img[int(y):int(y) + 1 + (u > .5), int(x):int(x) + 1 + (u > .5)] = hexa("#FF7A7A" if u < .5 else "#FFE066")
        r = 1.5 + 3.5 * q + (0.8 if g % 2 else 0)
        disk_px(img, GX + UX, GY + UY, r + 1.4, hexa("#FF4E4E")); disk_px(img, GX + UX, GY + UY, r, hexa("#FFF6C8"))
        return
    fr = light_frac(g)
    tx, ty = _xx + 0.5 - GX, _yy + 0.5 - GY
    t = tx * UX + ty * UY
    s = np.abs(-tx * UY + ty * UX)
    L = fr * GAP
    if g > F_OK:
        cx, cy, rx, ry = melt(g)
        L = GAP + 1.5 * (1 if g % 2 else 0) + (cy - MY) * 0.4
    on = (t >= 0) & (t <= L)
    pul = 0.35 * (1 if g % 2 else -1)
    wd = 2.0 if jack else 0.0
    gl = on & (s < 3.6 + wd + pul)
    img[gl] = img[gl] * 0.45 + hexa("#FFB627" if jack else "#FF2E4E") * 0.55
    img[on & (s < 2.1 + wd)] = hexa("#FFD95A") if jack else hexa("#FF6A5A")
    img[on & (s < 1.1 + wd * 0.6)] = hexa("#FFFFFF")
    if g < F_OK and L > 1:                                # photon head: its TIP is the true light front
        k = np.clip((L - t) / 9.0, 0, 1)
        head = (t <= L) & (t > L - 9) & (s < 4.4 * np.sqrt(k) * np.where(k < .5, 1, (1 - k) * 2 * .6 + .4) + 0.5)
        img[head] = hexa("#FFE066")
        img[(t <= L) & (t > L - 7) & (s < 2.6 * np.sqrt(np.clip((L - t) / 7, 0, 1)) + 0.4)] = 255
        for i in range(8):                                # sparks trail behind it
            a = ((g * 3 + i * 5) % 17) + 6
            o = (3 + (i * 7 + g) % 4) * (1 if i % 2 else -1)
            x, y = GX + (L - a) * UX - o * UY, GY + (L - a) * UY + o * UX
            if L - a > 0 and 0 <= x < LW and 0 <= y < LH:
                img[int(y), int(x)] = hexa("#FFB27A" if i % 3 else "#FFFFFF")
    elif g > F_OK and g < F_MELT + 12:                    # sparks fly off the impact point
        for i in range(12):
            a = math.atan2(-UY, -UX) + (i - 5.5) * 0.24
            r = 4 + ((g * 3 + i * 5) % 13)
            x, y = HX + r * math.cos(a), HY + r * math.sin(a)
            if 0 <= x < LW - 1:
                img[int(y):int(y) + 2, int(x):int(x) + 2] = hexa("#FFE066" if i % 2 else "#FF6A5A")


def muzzle_flash(img, g):
    if G_FIRE <= g < G_FIRE + 5:
        k = 1 - (g - G_FIRE) / 5
        star_px(img, GX + 2 * UX, GY + 2 * UY, 21 * k, hexa("#FF6A5A")); star_px(img, GX + 2 * UX, GY + 2 * UY, 13 * k, hexa("#FFE066"))
        disk_px(img, GX + 2 * UX, GY + 2 * UY, 4.5 * k, hexa("#FFFFFF"))


def cannon(img, g, jack):
    tx, ty = _xx + 0.5 - BX, _yy + 0.5 - BY
    t = tx * UX + ty * UY
    s = np.abs(-tx * UY + ty * UX)
    rec = 1.2 if G_FIRE <= g < G_FIRE + 3 else 0
    m = (t > -7 - rec) & (t < BARREL - rec)
    img[m & (s < 4.6)] = C['k']
    img[m & (t > -6 - rec) & (t < BARREL - 1 - rec) & (s < 3.6)] = hexa("#D9364C")
    img[m & (t > 0) & (t < 2) & (s < 3.6)] = hexa("#F4F6FF")               # candy-cane stripes
    img[m & (t > 4) & (t < 6) & (s < 3.6)] = hexa("#F4F6FF")
    img[m & (t > BARREL - 3 - rec) & (s < 5.4)] = C['k']
    img[m & (t > BARREL - 2.2 - rec) & (t < BARREL - .8) & (s < 4.6)] = C['Y'] if jack else hexa("#AEB7DC")
    gy = int(ground(BX))
    disk_px(img, BX, BY + 2, 4.6, C['k']); disk_px(img, BX, BY + 2, 3.4, hexa("#7C86B4")); disk_px(img, BX, BY + 2, 1.4, C['y'])
    img[gy - 1:gy + 2, int(BX) - 6:int(BX) + 7] = C['k']; img[gy:gy + 1, int(BX) - 5:int(BX) + 6] = hexa("#AEB7DC")


def earth(img, jack, dk):
    gy = 155 + 7 * ((_xx + 0.5 - 40) / 95.0) ** 2
    d = _yy + 0.5 - gy
    sn = [hexa(h) for h in ("#FFFFFF", "#D3E4FF", "#8FB4F0", "#4F78D0")]
    if jack:
        sn = [hexa(h) for h in ("#FFFFFF", "#FFF6C8", "#FFE066", "#E8A93A")]
    for lo, hi, k in ((0, 2, 0), (2, 5, 1), (5, 10, 2), (10, 16, 3)):
        img[(d >= lo) & (d < hi)] = sn[k] * dk
    for lo, hi, h_ in ((16, 24, "#2C4296"), (24, 36, "#1F2C70"), (36, 52, "#171F54"), (52, 99, "#10143C")):   # deep blue under the snow
        img[(d >= lo) & (d < hi)] = hexa(h_) * dk
        edge = (d >= lo) & (d < lo + 2) & ((_xx + _yy) % 2 == 0)
        img[edge] = (sn[3] if lo == 16 else hexa({24: "#2C4296", 36: "#1F2C70", 52: "#171F54"}[lo])) * dk
    for (x, y) in ICE:
        img[y, x:x + 2] = hexa("#5B86DA") * dk
    img[(d >= -1) & (d < 0)] = C['k']
    for (x, spr) in ((56, PINE), (68, HOUSE), (81, PINE), (92, HOUSE), (105, PINE), (118, HOUSE), (129, PINE)):
        stamp(img, spr, x, ground(x) - 3, outline=True, dim=max(dk, 0.75))


def cheese(img, g):
    """drips from the Moon + the flood"""
    if g < F_MELT:
        return
    u = g - F_MELT
    cx, cy, rx, ry = melt(g)
    for (rel, dl, sp, wdt) in DRIP:
        x = cx + rel * rx * 0.92
        y0 = cy + ry * math.sqrt(max(0.0, 1 - (rel * 0.92) ** 2)) - 2
        ln = max(0.0, u - dl) * sp * 1.25
        if ln <= 0:
            continue
        y1 = min(y0 + ln, float(cheese_y(x, g)) + 1, ground(x) + 2)
        hw = np.maximum(wdt * 0.5, wdt * 1.25 - (_yy - y0) * 0.25)
        m = (_yy >= y0) & (_yy <= y1) & (np.abs(_xx + 0.5 - x) <= hw)
        img[(_yy >= y0 + 3) & (_yy <= y1) & (np.abs(_xx + 0.5 - x) <= hw + 1)] = CHEESE[0]
        img[m] = CHEESE[1]; img[m & (_xx + 0.5 - x < -hw * 0.2)] = CHEESE[3]
        disk_px(img, x, y1, wdt * 0.5 + 2.0, CHEESE[0]); disk_px(img, x, y1, wdt * 0.5 + 1.1, CHEESE[2])


def flood(img, g):
    ys = cheese_y(np.arange(LW) + 0.5, g)
    d = _yy + 0.5 - ys[None, :]
    gy = ground(np.arange(LW) + 0.5)[None, :]
    vis = (ys[None, :] < gy + 4) & (_yy + 0.5 < gy + 11 + ((_xx * 7) % 5) * 0.5)      # piled on the snow
    m = (d >= 0) & vis
    if not m.any():
        return
    img[m] = CHEESE[1]
    img[m & (_yy + 0.5 > gy + 7)] = CHEESE[0]
    for (hx, hd, hr) in HOLES:
        y = 172 - hd
        hm = (np.hypot(_xx + 0.5 - hx, (_yy + 0.5 - y) * 1.2) < hr) & (d > 4) & vis
        img[hm] = CHEESE[0]
    img[(d >= 0) & (d < 4) & vis] = CHEESE[2]
    img[(d >= 0) & (d < 1.6) & vis] = CHEESE[3]
    img[(d >= -1) & (d < 0) & vis] = CHEESE[0] * 0.6


def scene(g, f):
    jack = g == F_OK
    late = g > F_OK
    u = g - F_MELT
    img = BG.copy()
    dk = 1.0
    if u >= 0:                                            # the moonlight goes out
        dk = 1 - 0.38 * cl(u / 30) - 0.15 * cl((u - 35) / 100)
        img = img * dk
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 4 != 0:
            img[y, x] = 255 * dk if (g // 3 + int(ph * 7)) % 4 == 1 else 150 * dk
    if jack:                                              # Christmas rays fill the whole sky
        ang = np.arctan2(_yy + 0.5 - MY, _xx + 0.5 - MX)
        w = np.floor((ang / TAU + 0.5) * 32).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - MX, _yy + 0.5 - MY)
        img[w] = hexa("#B3203F"); img[~w] = hexa("#0F5C40")
        img[w & (rr < 46)] = hexa("#FFB627"); img[~w & (rr < 40)] = hexa("#E0603A")
        for (x, y, r, ck) in FW_:
            for i in range(12):
                a = TAU * i / 12
                for q in range(3, r):
                    if q % 3 != 0:
                        X, Y = int(x + q * math.cos(a)), int(y + q * math.sin(a))
                        if 0 <= X < LW and 0 <= Y < LH:
                            img[Y, X] = C[ck] if q < r - 2 else 255
    earth(img, jack, dk)
    moon(img, g, jack)
    cheese(img, g)
    tree_on_moon(img, g, jack)
    if u < 24:
        beam(img, g, jack)
    cannon(img, g, jack)
    muzzle_flash(img, g)
    if not jack:                                          # falling snow (turns to cheese drops when it melts)
        for (x0, ph, sp, wob) in SNOW:
            y = 70 + ((ph * 90 + g * sp * 1.6) % 90)
            x = (x0 + 2.0 * math.sin(g * 0.12 + wob)) % LW
            if y < ground(x):
                img[int(y), int(x)] = (hexa("#FFFFFF") if u < 6 else CHEESE[2]) * max(dk, .7)
    # Cosmo
    off = -HATY / 2 * SC
    if jack:
        flood(img, g)
        stamp(img, santa("hero"), CX + 5, CY - 19 + off, sx=SC * 1.25, sy=SC * 1.25)
        for (x, y, ck) in CONF:
            if math.hypot(x - MX, y - MY) > 31 and math.hypot(x - CX - 4, y - CY + 17) > 24:
                img[y:y + 2, x:x + 2] = C[ck]
    elif not late:
        expr = "calm" if g < 26 else "worry"
        hop = 1 if g % 6 < 3 else 0
        if G_FIRE <= g < G_FIRE + 3:
            hop = -1
        stamp(img, santa(expr, g, g >= 38), CX, CY - hop + off, sx=SC, sy=SC)
    elif u < 0:
        stamp(img, santa("shock"), CX + (1 if g % 2 else -1), CY + off, sx=SC, sy=SC)
    else:
        ys = float(cheese_y(CX + 4, g))
        hit = ys < ground(CX) + 1
        y = min(CY, ys - 7)
        x, rot = CX, 0.0
        if hit:
            v = cl((ground(CX) - ys) / 14)
            x = CX + 9 * v + 3 * math.sin(g * 0.11)
            rot = 0.26 * math.sin(g * 0.19) * v
            y += 1.0 * math.sin(g * 0.35)
        else:
            x += (1 if g % 2 else -1)
        flood_first = not hit
        stamp(img, santa("shock", cheesy=hit), x, y + off, rot=rot, sx=SC, sy=SC)
        flood(img, g)                                     # he sinks into it up to the waist
        if hit and u >= 40:                               # IG: mice arrive for the fondue
            nm = min(5, 1 + (u - 40) // 22)
            for i in range(nm):
                mx = (52, 78, 106, 65, 92)[i]
                age = u - 40 - 22 * i
                my = float(cheese_y(mx, g)) - 1 + 7 * (1 - back_out(cl(age / 5))) - (1 if (g // 4 + i) % 2 else 0)
                stamp(img, MOUSE, mx, my, sx=1.2, sy=1.2)
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- crisp UI
def km(d):
    return f"{d * 10000:,} km" if d else "0 km"


def status(f):
    g = CFG["g_of"](f)
    d = abs(g - F_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "HIT", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def display(c, f):
    g = CFG["g_of"](f)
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
        l1, l2 = "0 km OFF · 0 ms", "MOON LIT!"
    else:
        l1 = f"TOO {st} · {d} FRAME{'S' if d > 1 else ''} · {int(round(d * 1000 / FPS))} ms"
        l2 = f"{km(d)} OFF"
    draw_text(c, l1, l + 36, tp + 42, font(TF_XB, fit_size(l1, TF_XB, 30, 520)), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 136, font(TF_BLACK, fit_size(l2, TF_BLACK, 74 if ok else 60, 590)), P(GOLD if ok else sc), align="l")
    lt = max(0, g - G_FIRE) / FPS
    label = "MELTING!" if g >= F_MELT else ("CHARGING…" if g < G_FIRE else ("LASER STILL ON!" if g > F_OK else "FLIGHT TIME"))
    draw_text(c, label, r - 36, tp + 42, font(TF_XB, 25), P("#D3D8F5"), align="r")
    draw_text(c, f"{lt:.2f} s", r - 36, tp + 136, font(TF_NUM, 62), P(sc), align="r")
    x0, x1, y = l + 40, r - 40, tp + 180
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 24, xc, y + 19, P(WHITE, stroke=7))
    if st != "REWIND":
        gm0, gm1 = CFG["gmin"], CFG["gmax"]
        mx = lerp(x0, xc, cl((g - gm0) / (F_OK - gm0))) if g <= F_OK else lerp(xc, x1, cl((g - F_OK) / (gm1 - F_OK)))
        if ok:
            c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
        c.drawCircle(mx, y, 25, P(WHITE)); c.drawCircle(mx, y, 25, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, "EARTH", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "HITS MOON", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "MELTS", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


def legend(c, g):
    """true-scale Earth-Moon strip with the light crossing it in real time"""
    ok = g == F_OK
    rrect(c, 60, 346, 1020, 498, 26, P("#0A0820", 0.90 if ok else 0.62))
    xe, xm, y = 120.0, 950.0, 404.0
    k = (xm - xe) / 384400.0
    re, rm = 6371 * k, 1737 * k
    a, b = xe + re, xm - rm
    for i in range(24):
        q = (i + 0.5) / 24
        c.drawCircle(a + (b - a) * q, y, 2.4, P("#8C92C8", 0.8))
    if g >= G_FIRE:
        x = a + (b - a) * light_frac(g)
        c.drawLine(a, y, x, y, P(GOLD if ok else "#FF4E4E", stroke=9)); c.drawLine(a, y, x, y, P(WHITE, stroke=3))
        c.drawCircle(x, y, 17, P("#FFE066", 0.85, blur=7)); c.drawCircle(x, y, 8, P(WHITE))
    c.drawCircle(xe, y, re, P("#2E6FEA")); c.drawCircle(xe - 3, y - 3, re * 0.45, P("#36B35E"))
    c.drawCircle(xm, y, rm + 9, P(GOLD, stroke=3)); c.drawCircle(xm, y, rm, P(GOLD if ok else "#F1F3FF"))
    draw_text(c, "TRUE SCALE · REAL TIME", W / 2, y - 24, font(TF_XB, 26), P("#C9CCE8"), track=1)
    f2 = font(TF_BLACK, 36)
    draw_text(c, "APOLLO 11: 3 DAYS", 92, 474, f2, P("#C9CCE8"), align="l")
    draw_text(c, "LIGHT: 1.3 SEC" + (" ✓" if ok else ""), 988, 474, f2, P(MINT if ok else GOLD), align="r")


def title(c, f):
    t1, t2 = "CAN YOU OUTPAUSE ", "LIGHT?"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 88, 990))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 236, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 236, f2, "#FFE066", 1)


def share_banner(c, k):
    c.save(); c.translate(W / 2, 436); c.scale(k, k)
    rrect(c, -450, -106, 450, 106, 32, P("#0A0820", 0.95)); rrect(c, -450, -106, 450, 106, 32, P(GOLD, stroke=7))
    l1 = "SHARE THIS WITH A FRIEND"
    draw_text(c, l1, 0, -16, font(TF_BLACK, fit_size(l1, TF_BLACK, 66, 840)), P(GOLD))
    l2 = "WHO'D MELT THE MOON"
    draw_text(c, l2, 0, 60, font(TF_BLACK, fit_size(l2, TF_BLACK, 66, 830)), P(WHITE))
    c.restore()


def target(c, g):
    """where the light has to land: a mint reticle on the Moon until it arrives"""
    x, y = HX * S, HY * S
    r = 30 + 5 * math.sin(g * 0.7)
    c.drawCircle(x, y, r, P("#0A0820", 0.8, stroke=13)); c.drawCircle(x, y, r, P(MINT, stroke=7))
    for a in range(4):
        ca, sa = math.cos(a * math.pi / 2 + g * 0.1), math.sin(a * math.pi / 2 + g * 0.1)
        c.drawLine(x + ca * (r - 2), y + sa * (r - 2), x + ca * (r + 15), y + sa * (r + 15), P(MINT, stroke=7))


def ui(c, f):
    g = CFG["g_of"](f)
    ok = g == F_OK
    fN = f % CFG["N"]
    title(c, f)
    card = CFG["card"]
    fail = fN >= card and ((CFG["ig"] and fN < CFG["N"] - 3) or fN <= F_RW)
    sub = "COMMENT YOUR km OFF + ms" if fail else "PAUSE WHEN THE LASER HITS THE MOON"
    shadow_text(c, sub, W / 2, 304, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=1)
    if not fail:
        legend(c, g)
    if g < F_OK:
        target(c, g)
    if ok:
        c.save(); c.translate(W / 2 + 70, 1216); c.rotate(-4)
        rrect(c, -340, -84, 340, 78, 28, P("#0A0820", 0.94)); rrect(c, -340, -84, 340, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "MOON LIT!", 0, 0, font(TF_BLACK, 104), P(GOLD))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, l2, 0, 52, font(TF_BLACK, fit_size(l2, TF_BLACK, 30, 630)), P(WHITE))
        c.restore()
    display(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 150, 1622, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if fail:
        share_banner(c, min(back_out(cl((fN - card + 1) / 4)), cl((CFG["N"] - 3 - fN) / 3) if CFG["ig"] else 1.0))
    rw = CFG["rewinding"](f)
    if F_MELT <= g < F_MELT + 11 and not rw:
        k = back_out(cl((g - F_MELT + 1) / 3), 2.4)
        c.save(); c.translate(290, 800); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "SIZZLE!", 0, 50, font(TF_BLACK, 116), "#FFCF3E", 1)
        c.restore()
    u = g - F_MELT
    if 19 <= u < 32 and not rw:
        k = back_out(cl((u - 18) / 3), 2.4)
        c.save(); c.translate(290, 742); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "FONDUE!", 0, 50, font(TF_BLACK, 104), "#FFCF3E", 1)
        c.restore()
    if u >= 42 and (u - 42) % 22 < 10 and not rw:
        k = back_out(cl(((u - 42) % 22 + 1) / 3), 2.4)
        i = (u - 42) // 22
        c.save(); c.translate((416, 600, 760, 500, 780)[i % 5], 960 - 30 * (i % 2)); c.rotate(-10); c.scale(k, k)
        fnt = font(TF_BLACK, 84)
        draw_text(c, "NOM!", 0, 30, fnt, P("#140F2E", stroke=18)); draw_text(c, "NOM!", 0, 30, fnt, P("#FFFFFF"))
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if G_FIRE <= g < G_FIRE + 5:
        amp = 12 * (1 - (g - G_FIRE) / 5)
    elif F_OK < g < F_MELT:
        amp = 4 + 2 * (g - F_OK)
    elif F_MELT <= g <= F_MELT + 8:
        amp = 18 * (1 - (g - F_MELT) / 9)
    loop = f == 0 or (f >= CFG["N"] - 8 and g == CFG["gmin"])                 # the frames equal to frame 0: no shake, no flash
    if CFG["rewinding"](f) or loop:
        amp = 0
    sx_, sy_ = amp * (1 if g % 2 else -1), amp * 0.6 * (1 if g % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        k = max(1.02, 1 + 2 * (amp + 2) / W)              # overscan so the shake never shows an edge
        c.scale(k, k)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if g == G_FIRE and not CFG["rewinding"](f) and not loop:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFB0A0", 0.30))
    ui(c, f)


def audio_events(A, gf, n):
    prev = None
    for i in range(n):
        g = gf(i)
        t = i / FPS
        rw = prev is not None and g < prev
        new_ = g != prev
        if not rw and new_ and g < G_FIRE and g % 2 == 0:                  # charge ticks
            A.beep(t, 260 + 40 * g, 0.04, g=0.06)
        if not rw and new_ and g == G_FIRE:
            A.thump(t, 0.7, 70, dec=0.22); A.sweep(t, t + 0.16, 2400, 300, g=0.22, saw=True)
        if not rw and new_ and G_FIRE < g < F_OK and (g - G_FIRE) % 3 == 0:  # light front: rising blips
            A.beep(t, 520 + 22 * (g - G_FIRE), 0.05, g=0.08)
        if not rw and new_ and g == F_OK:
            for k, (fr, gg) in enumerate(((1318.5, .34), (1661.2, .22), (1975.5, .20), (2637, .12))):
                A.chime(t + 0.02 * k, fr, g=gg, dec=0.4)
            for k in range(4):                                              # sleigh-bell shimmer
                A.tick(t + 0.04 * k, g=0.12, f=7200)
        if not rw and new_ and F_OK < g < F_MELT:
            A.beep(t, 700 + 50 * (g - F_OK), 0.025, g=0.05)
        if not rw and new_ and g == F_MELT:
            A.thump(t, 0.8, 50, dec=0.35); A.whoosh(t, t + 0.9, g=0.34, lo=3000, hi=9000)   # sizzle
        if not rw and new_ and g > F_MELT + 6 and (g - F_MELT) % 8 == 0:   # gloop
            A.sweep(t, t + 0.10, 340, 130, g=0.14)
        if not rw and new_ and g - F_MELT >= 40 and (g - F_MELT - 40) % 22 == 0:            # mouse squeak
            A.sweep(t, t + 0.07, 1800, 2700, g=0.07)
        prev = g


def write_wav(A, n, drive, level, path):
    from scipy.io import wavfile
    o = A.out[:int(round(n / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(drive * o) / np.tanh(drive) * level
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(65.41, 98, 130.81, 196), gain=0.07)
    A.sweep(G_FIRE / FPS, F_MELT / FPS + 0.6, 180, 420, g=0.07, saw=True)    # laser hum
    audio_events(A, g_of, N)
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    write_wav(A, N, 2.0, 0.62, path)


assert [f for f in range(N) if g_of(f) == F_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
