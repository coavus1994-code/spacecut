"""Pause challenge #7 — Cosmo's hydraulic press crushes Earth into a black hole (size comparison + pause).
Pause = fire the golden seal. Pause at EXACTLY 9 mm (Earth's Schwarzschild radius, 8.87 mm) to trap the newborn black hole.
Earth's radius drops 1 mm per frame (69 mm -> 9 mm), so 9 mm is ONE frame (2.0 s). Every other frame shows your
score: "N mm OFF · N×33 ms EARLY/LATE". Miss it -> the loose black hole eats the lab (marble, golf ball, baseball,
press, posts, Cosmo), burps out his boots, then spits everything back out = frame 0.

Facts: r_s(Earth) = 2GM/c^2 = 8.87 mm. Earth (until 9 mm) and the balls share one scale, K px per mm of RADIUS:
baseball 37 mm, golf ball 21.3 mm, marble 8 mm.
Simplified: no press could do this, the seal is fiction, and a real black hole doubles its radius only by swallowing
its own mass again (one more Earth). After birth the dark disc is drawn larger than scale."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import is_land, hexa, LUSH, ICEP, LON_C
from pause_bh import kick

R0, R_OK = 69, 9
F_OK = 60                     # jackpot frame: exactly 9 mm (2.0 s)
F_CARD = 78                   # share banner
F_RW = 103                    # spit-out (rewind) starts after this frame
N = 118
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
K = 0.48                      # low-res px per mm of radius
CX, ANVIL = 84, 166           # press axis, anvil surface
PL, PR = 46, 122              # press posts
BX, BY = CX, 132              # black hole centre
HEAD_H = 10
VIO = "#B98CFF"
SEAL = 26                     # golden seal ring radius


def g_of(f):
    """scene frame: plays forward, then runs back to 0 (the hole spits everything out); skips the birth frames"""
    f = f % N
    if f <= F_RW:
        return f
    if f >= N - 3:
        return 0
    g = int(round(F_RW * (1 - ss((f - F_RW) / (N - 3 - F_RW)))))
    return 56 if 56 < g <= 62 else g


def shown(f):
    g = g_of(f)
    return R0 - g if g <= F_OK else R_OK + (g - F_OK)


assert [f for f in range(N) if shown(f) == R_OK] == [F_OK]


# ---------------------------------------------------------------- sprites as (rgb, mask)
def new(h, w):
    return np.zeros((h, w, 3), np.float32), np.zeros((h, w), bool)


def cosmo(expr, f=0, kicking=False):
    g = kick(SPR[expr], f) if kicking else SPR[expr]
    rgb, m = new(*g.shape)
    for k, colr in C.items():
        rgb[g == k] = colr
    m[:] = g != '.'
    return rgb, m


def ball(kind):
    r = {"baseball": 37.0, "golf": 21.3, "marble": 8.0}[kind] * K
    n = int(math.ceil(r)) * 2 + 2
    rgb, m = new(n, n)
    yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = (xx + 0.5 - n / 2) / r, (yy + 0.5 - n / 2) / r
    d2 = dx ** 2 + dy ** 2
    m[:] = d2 <= 1
    b = dx * -0.45 + dy * -0.6 + np.sqrt(np.clip(1 - d2, 0, 1)) * 0.66
    pal = {"baseball": ("#8E86A8", "#C9C2D6", "#F3EEE6", "#FFFFFF"), "golf": ("#7F8FB0", "#B9C6E0", "#E9F0FF", "#FFFFFF"),
           "marble": ("#0F5E6E", "#16A0A8", "#4CE0D2", "#D8FFF6")}[kind]
    for q, t in enumerate((-2, 0.12, 0.45, 0.86)):
        rgb[m & (b > t)] = hexa(pal[q])
    if kind == "baseball":
        for s_ in (-1, 1):
            dd = np.hypot(dx - s_ * 1.28, dy)
            rgb[m & (np.abs(dd - 0.86) < 0.045)] = hexa("#E23B3B")
            ang = np.arctan2(dy, dx - s_ * 1.28)
            rgb[m & (np.abs(dd - 0.86) < 0.13) & (np.sin(ang * 22) > 0.55)] = hexa("#E23B3B")
    if kind == "golf":
        rgb[m & (((xx + 2 * (yy % 4 // 2)) % 4) == 0) & (yy % 2 == 0) & (b > 0.05) & (b < 0.9)] = hexa("#A9B8D6")
    if kind == "marble":
        rgb[m & (np.abs(dx * 0.7 + dy * 0.7 + 0.25 * np.sin(dy * 4)) < 0.2)] = hexa("#FFD27A")
    return rgb, m


def head():
    w = PR - PL + 9
    rgb, m = new(HEAD_H, w)
    m[:] = True
    rgb[:] = hexa("#5B6288")
    rgb[0:2] = hexa("#AEB7DC"); rgb[-1] = hexa("#2A2D4A")
    yy, xx = np.mgrid[0:HEAD_H, 0:w]
    st = ((xx + yy) // 5) % 2 == 0
    band = (yy >= 3) & (yy <= 7)
    rgb[band & st] = hexa("#FFC62E"); rgb[band & ~st] = hexa("#1B1730")
    for x0 in (0, w - 9):                                # sleeves around the posts
        rgb[:, x0:x0 + 9] = hexa("#7C86B4"); rgb[0:2, x0:x0 + 9] = hexa("#D5DCF6"); rgb[:, x0 + 8] = hexa("#3B4066")
    return rgb, m


def post():
    h = ANVIL - 84
    rgb, m = new(h, 5)
    m[:] = True
    rgb[:] = hexa("#8C96C4"); rgb[:, 0] = hexa("#D5DCF6"); rgb[:, 3:] = hexa("#4B5280")
    rgb[:3] = hexa("#FF4E4E")
    return rgb, m


def shelf(w):
    rgb, m = new(3, w)
    m[:] = True
    rgb[0] = hexa("#D5A86A"); rgb[1:] = hexa("#8A5A34")
    return rgb, m


def boot():
    rgb, m = new(7, 8)
    m[0:5, 1:5] = True; m[4:7, 1:8] = True
    rgb[0:4, 1:5] = C['w']; rgb[4:7, 1:8] = C['S']; rgb[0:1, 1:5] = C['r']; rgb[6, 1:8] = C['D']
    return rgb, m


COS = {e: cosmo(e) for e in SPR}
BALLS = {k: ball(k) for k in ("baseball", "golf", "marble")}
HEAD, POST, BOOT = head(), post(), boot()
SH_S = shelf(34)


def stamp(img, spr, cx, cy, rot=0.0, sx=1.0, sy=1.0, outline=True, dim=1.0):
    """nearest-neighbour affine draw, centred on (cx, cy)"""
    rgb, m = spr
    h, w = m.shape
    if sx < 0.06 or sy < 0.06:
        return
    c_, s_ = math.cos(rot), math.sin(rot)
    X, Y = _xx + 0.5 - cx, _yy + 0.5 - cy
    u = (X * c_ + Y * s_) / sx + w / 2
    v = (-X * s_ + Y * c_) / sy + h / 2
    ui_, vi = np.floor(u).astype(int), np.floor(v).astype(int)
    ok = (ui_ >= 0) & (ui_ < w) & (vi >= 0) & (vi < h)
    hit = np.zeros_like(ok)
    hit[ok] = m[vi[ok], ui_[ok]]
    if outline:
        p = np.pad(hit, 1)
        nb = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~hit
        img[nb] = C['k']
    img[hit] = rgb[vi[hit], ui_[hit]] * dim


def suck(img, spr, x, y, g, a, b, spin=2.2, **kw):
    """object spirals into the hole between frames a and b; returns False once it is gone"""
    q = cl((g - a) / (b - a))
    if q >= 1:
        return False
    e = q ** 1.7
    dx, dy = x - BX, y - BY
    r, th = math.hypot(dx, dy) * (1 - e), math.atan2(dy, dx) + 1.5 * e
    shiver = 0.6 * math.sin(g * 2.1 + x) if F_OK < g and q == 0 else 0
    s_ = 1 - 0.85 * e
    stamp(img, spr, BX + r * math.cos(th) + shiver, BY + r * math.sin(th), rot=spin * e, sx=s_ * (1 + 0.5 * math.sin(math.pi * q)), sy=s_, **kw)
    return True


# ---------------------------------------------------------------- the lab
_r = random.Random(27)
TILE = [(_r.random(), _r.random()) for _ in range(400)]
DEB = [(_r.uniform(0, TAU), _r.random(), _r.uniform(0.6, 1.3), _r.choice(("#AEB7DC", "#FFC62E", "#5B6288", "#D5A86A", "#8CC8FF"))) for _ in range(70)]
SPARK = [(_r.choice((-1, 1)), _r.uniform(0.2, 1.2), _r.random(), _r.uniform(0.7, 1.4)) for _ in range(22)]
CONF = [(_r.randrange(2, LW - 2), _r.randrange(48, 166), _r.choice('ympqr')) for _ in range(80)]


def lab():
    img = np.zeros((LH, LW, 3), np.float32)
    img[:] = hexa("#123A4A")
    for ty in range(0, 22):
        for tx in range(0, 13):
            a = TILE[ty * 13 + tx][0]
            y0, x0 = ty * 11 - 3, tx * 11 - 4
            ya, yb, xa, xb = max(0, y0), max(0, y0 + 10), max(0, x0), max(0, x0 + 10)
            if yb > ya and xb > xa:
                img[ya:yb, xa:xb] = lerp(hexa("#174657"), hexa("#1D5566"), round(a * 2) / 2)
    shade = np.clip((46 - _yy) / 46.0, 0, 1)[..., None]
    shade = np.round(shade * 5) / 5
    img = img * (1 - 0.72 * shade) + hexa("#071A26") * 0.72 * shade       # dark band behind the title
    img[ANVIL:] = hexa("#0D2230")                                        # floor
    for y in range(194, LH, 7):
        img[y] = hexa("#14303F")
    for x in range(0, LW, 15):
        for y in range(194, LH):
            img[y, int(x + (x - 67) * (y - 194) / 90) % LW] = hexa("#14303F")
    return img


LAB = lab()


def machine(img, g):
    """machine base that carries the display"""
    x0, x1, y0, y1 = PL - 5, PR + 9, ANVIL, 191
    img[y0:y1, x0:x1] = hexa("#343A5E")
    img[y0:y0 + 2, x0:x1] = hexa("#AEB7DC")
    img[y0:y1, x0:x0 + 1] = C['k']; img[y0:y1, x1 - 1:x1] = C['k']; img[y1 - 2:y1, x0:x1] = hexa("#1B1730")


# ---------------------------------------------------------------- Earth under the press
def earth(img, cx, cy, r, heat, spin):
    dx, dy = (_xx + 0.5 - cx) / (r * 1.0), (_yy + 0.5 - cy) / r
    d2 = dx ** 2 + dy ** 2
    inn = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(dy, -1, 1)); lon = np.arctan2(dx, nz) + LON_C + spin
    b = dx * -0.42 + dy * -0.52 + nz * 0.74
    band = np.where(b > 0.80, 3, np.where(b > 0.42, 2, np.where(b > 0.05, 1, 0)))
    land = is_land(lon, lat)
    ice = np.abs(lat + 0.06 * np.sin(lon * 9)) > 1.2
    cloud = (np.sin(lon * 3.3 + lat * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat)) > 1.35
    hotp = [hexa(h) for h in ("#7A1420", "#D63A1E", "#FF8A2A", "#FFE27A")]
    h1 = round(heat * 8) / 8
    for q in range(4):
        m = inn & (band == q)
        img[m & ~land] = lerp(LUSH[0][q], hotp[q], h1)
        img[m & land] = lerp(LUSH[1][q], hotp[q] * 0.72, h1)
        if heat < 0.35:
            img[m & ice] = ICEP[q]; img[m & cloud] = LUSH[2][q]
    w = 0.03 + 0.17 * heat                                # cracks open from the first frames
    cr = np.abs(np.sin(lon * 5.3 + 2.2 * np.sin(lat * 5)) * np.cos(lat * 5.1 + 1.6 * np.sin(lon * 4))) < w
    near = np.abs(dy) > 1.05 - 1.3 * cl(0.28 + heat * 1.4)     # cracks run in from both plates
    img[inn & cr & near] = hexa("#FFF0A8") if heat > 0.5 else hexa("#FFC84A")
    rr = np.sqrt(d2)
    img[(rr > 1) & (rr <= 1 + 1.6 / r)] = lerp(hexa("#8CC8FF"), hexa("#FFB347"), cl(heat * 1.6))
    if heat > 0.25:                                       # glow gets wider as it is squeezed
        wd = 3 + 9 * heat
        out = (rr > 1 + 1.6 / r) & (rr <= 1 + wd / r) & (_yy < ANVIL) & (_yy > cy - r - 0.5)
        img[out & ((_xx + _yy) % 2 == 0)] = hexa("#FF8A2A")
        img[out & (rr <= 1 + wd * 0.5 / r) & ((_xx + _yy) % 2 == 1)] = hexa("#FFD27A")


def hole(img, f, shadow, disk, jack=False):
    """black hole: dark disc, photon ring, tilted cyan/violet accretion disc"""
    dx, dy = _xx + 0.5 - BX, _yy + 0.5 - BY
    d = np.hypot(dx, dy)
    ca, sa = math.cos(-0.28), math.sin(-0.28)
    u, v = dx * ca + dy * sa, -dx * sa + dy * ca
    e = np.hypot(u, v / 0.30)
    ang = np.arctan2(v / 0.30, u)
    swirl = np.sin(ang * 3 + e * 0.55 - f * 0.9)
    pal = [hexa(h) for h in ("#5A2BD6", "#B04CFF", "#FF7AE0", "#FFFFFF")]
    # lensed halo
    halo = (d > shadow) & (d <= shadow + (disk - shadow) * 0.42)
    q = np.clip((d - shadow) / max(1e-6, (disk - shadow) * 0.42), 0, 1)
    img[halo] = np.where((q < 0.3)[..., None], pal[2], np.where((q < 0.65)[..., None], pal[1], pal[0]))[halo]
    img[halo & (q > 0.8) & ((_xx + _yy) % 2 == 0)] = hexa("#2A1466")
    img[d <= shadow] = hexa("#000000")
    img[(d > shadow) & (d <= shadow + 1.3)] = pal[3]
    ring = (e > shadow * 1.12) & (e <= disk * 1.12) & ((v > 0) | (d > shadow + 1.3))
    q = np.clip((e - shadow * 1.12) / (disk * 1.12 - shadow * 1.12), 0, 1)
    col_ = np.where((q < 0.22)[..., None], pal[3], np.where((q < 0.55)[..., None], hexa("#7DE8FF"), hexa("#4A7BFF")))
    col_ = np.where(((swirl > 0.35) & (q > 0.2))[..., None], pal[2], col_)
    keep = ring & ((q < 0.85) | ((_xx + _yy) % 2 == 0))
    img[keep] = col_[keep]


def bolt(img, p0, p1, seed, th=2):
    """thick golden lightning with a dark edge"""
    rnd = random.Random(seed)
    n = 6
    pts = [p0]
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    nx, ny = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L
    for k in range(1, n):
        o = rnd.uniform(-0.16, 0.16) * L
        pts.append((lerp(p0[0], p1[0], k / n) + nx * o, lerp(p0[1], p1[1], k / n) + ny * o))
    pts.append(p1)
    path = []
    for a, b in zip(pts, pts[1:]):
        m = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))) * 2 + 1
        path += [(lerp(a[0], b[0], i / m), lerp(a[1], b[1], i / m)) for i in range(m + 1)]
    for rad, colr in ((th + 1.2, C['k']), (th, C['Y']), (th - 1.0, hexa("#FFF6C8"))):
        for (x, y) in path[::2]:
            x0, x1, y0, y1 = int(x - rad), int(x + rad) + 1, int(y - rad), int(y + rad) + 1
            img[max(0, y0):y1, max(0, x0):x1] = colr


def head_bottom(g):
    if g < F_OK:
        return ANVIL - 2 * K * (R0 - g)
    if g == F_OK:
        return BY - SEAL - 4
    return BY - SEAL - 4 + 1.5 * math.sin(g * 1.9)


def scene(f):
    g = g_of(f)
    v = shown(f)
    jack = g == F_OK
    late = g > F_OK
    heat = cl(g / F_OK) ** 1.5 if not late else 0
    dk = (0.25 + 0.5 * cl((g - F_OK) / (F_RW - F_OK))) if late else 0
    img = LAB.copy()
    if jack:                                              # gold + violet rays fill the whole lab
        ang = np.arctan2(_yy + 0.5 - BY, _xx + 0.5 - BX)
        w = np.floor((ang / TAU + 0.5) * 32).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - BX, _yy + 0.5 - BY)
        img[w] = hexa("#5B2BC4"); img[~w] = hexa("#2A1466")
        img[w & (rr < 74)] = hexa("#FFB627"); img[w & (rr < 74) & (rr > 58) & ((_xx + _yy) % 2 == 0)] = hexa("#5B2BC4")
        img[~w & (rr < 60)] = hexa("#7A2FE0")
    elif not late:                                        # the glowing Earth lights the lab in stepped rings, pulsing
        rr = np.hypot(_xx + 0.5 - CX, _yy + 0.5 - (ANVIL - K * v))
        R_ = 46 + 50 * heat + 3 * math.sin(g * 0.9) * (1 if g else 0)
        a = np.ceil(np.clip(1 - rr / (R_ * 1.6), 0, 1) * 4) / 4 * (0.16 + 0.42 * heat)
        a = np.where(_yy < ANVIL, a, 0)[..., None]
        img = img * (1 - a) + lerp(hexa("#4FB4FF"), hexa("#FF6A2E"), cl(heat * 2.2)) * a
    else:                                                 # tiles get pulled in: the wall breaks up around the hole
        rr = np.hypot(_xx + 0.5 - BX, _yy + 0.5 - BY)
        reach = 30 + 62 * cl((g - F_OK) / 34)
        tid = (((_yy + 3) // 11) * 13 + (_xx + 4) // 11) % 400
        tr = np.array([t[1] for t in TILE])[tid]
        gone = (rr < reach * (0.75 + 0.5 * tr)) & (_yy < ANVIL)
        img[gone] = hexa("#0A0718")
        st = gone & ((np.sin(np.arctan2(_yy - BY, _xx - BX) * 9 + rr * 0.22 + g * 0.8)) > 0.93) & (rr > 22)
        img[st] = hexa("#4B2E8C")
    if dk:
        img = img * (1 - dk) + hexa("#04020E") * dk

    # shelves with the size twins (same scale as Earth)
    sx_ = 22
    machine(img, g)
    rows = [("baseball", ANVIL, 70, 79, 0), ("golf", 119, 66, 74, 26), ("marble", 88, 62, 69, 42)]
    img[ANVIL:ANVIL + 3, 4:40] = hexa("#8A5A34"); img[ANVIL, 4:40] = hexa("#D5A86A")
    for (kind, y, a, b, fin) in rows:
        spr = BALLS[kind]
        hh = spr[1].shape[0]
        r_ = (hh - 2) / 2
        if y != ANVIL and g >= fin - 5:                   # the shelf slides in just before its ball drops
            xs = sx_ - 40 * (1 - cl((g - fin + 6) / 5.0)) ** 2
            suck(img, SH_S, xs, y + 1.5, g, b - 1, b + 7)
        yb = y - {"baseball": 37.0, "golf": 21.3, "marble": 8.0}[kind] * K
        if g < fin:
            continue
        if kind != "baseball" and g < fin + 5:            # drops in and bounces
            yb -= 16 * (1 - (g - fin) / 5.0) ** 2
        hop = 1 if (kind == "baseball" and 0 < g < F_OK and g % 4 < 2) else 0
        if jack:
            hop = 3
        suck(img, spr, sx_, yb - hop, g, a, b, spin=4)

    # press posts with the golden seal emitters
    hb = head_bottom(g)
    ph = POST[1].shape[0]
    for x, a, b in ((PL, 79, 87), (PR, 84, 91)):
        bend = 0.10 * cl((g - 64) / 14) * (1 if x == PL else -1) if late else 0
        if suck(img, POST, x, ANVIL - ph / 2, g, a, b, spin=1.6 if x == PL else -1.6) and not late:
            img[BY - 4:BY + 5, x - 4:x + 5] = C['k']
            img[BY - 3:BY + 4, x - 3:x + 4] = C['Y']
            img[BY - 1:BY + 2, x - 1:x + 2] = hexa("#FFF6C8") if (g // 3) % 2 == 0 or jack else C['r']

    r = K * v
    if g < F_OK:
        cy = ANVIL - r
        earth(img, CX, cy, r, heat, 0.010 * g)
        if g > 22:                                        # seal emitters aim at Earth
            for s_ in (-1, 1):
                xe = PL + 4 if s_ < 0 else PR - 4
                xt = CX + s_ * (r + 3)
                n = int(abs(xt - xe))
                for k in range(0, n, 3):
                    x = int(xe - s_ * k)
                    yy_ = int(lerp(BY, cy, k / max(1, n)))
                    img[yy_, x] = C['y'] if (k // 3 + g) % 2 else hexa("#B08A2E")
        # loose screws start to drift toward Earth: gravity is winning
        if g > 30:
            for (a_, p, w, hc) in DEB[:int(40 * (g - 30) / 30)]:
                q = (p + (g - 30) / 22.0 * w) % 1.0
                R_ = r + 4 + 46 * (1 - q) ** 1.5
                x, y = int(CX + R_ * math.cos(a_)), int(cy + R_ * math.sin(a_))
                if PL + 4 < x < PR - 4 and hb + 1 < y < ANVIL - 1:
                    img[y, x] = hexa(hc)
    elif jack:
        # triple shock rings + sealed hole
        hole(img, g, 12, 24, True)
        d = np.hypot(_xx + 0.5 - BX, _yy + 0.5 - BY)
        img[(d > SEAL - 2.6) & (d <= SEAL + 2.6)] = C['k']
        a_ = np.arctan2(_yy + 0.5 - BY, _xx + 0.5 - BX)
        rg = (d > SEAL - 1.7) & (d <= SEAL + 1.7)
        img[rg] = C['Y']; img[rg & (d > SEAL) & (np.sin(a_ * 12) > 0)] = hexa("#FFF6C8")
        for k in range(8):
            t = k * TAU / 8 + TAU / 16
            x, y = BX + SEAL * math.cos(t), BY + SEAL * math.sin(t)
            disk_px(img, x, y, 3.4, C['k']); disk_px(img, x, y, 2.5, C['y'])
        for j, (p0, p1) in enumerate((((PL + 4, BY), (BX - SEAL - 2, BY)), ((PR - 4, BY), (BX + SEAL + 2, BY)),
                                      ((PL + 2, ANVIL - 5), (BX - SEAL * 0.74, BY + SEAL * 0.74)),
                                      ((PR - 2, ANVIL - 5), (BX + SEAL * 0.74, BY + SEAL * 0.74)),
                                      ((PL + 2, hb + 2), (BX - SEAL * 0.74, BY - SEAL * 0.74)),
                                      ((PR - 2, hb + 2), (BX + SEAL * 0.74, BY - SEAL * 0.74)))):
            bolt(img, p0, p1, 40 + j, 2.0)
    else:
        sh = 12 + 12 * cl((g - F_OK) / (F_RW - F_OK)) ** 0.9
        gulp = 0
        for e in (69, 74, 79, 86, 91):
            if 0 <= g - e < 3:
                gulp = 1.6 - 0.6 * (g - e)
        if 93 <= g < 97:
            gulp = -2.5
        sh += gulp
        # debris streams
        for (a_, p, w, hc) in DEB:
            q = (p + (g - F_OK) / 16.0 * w) % 1.0
            R_ = sh + 2 + 58 * (1 - q) ** 1.4
            t = a_ + 2.6 * q ** 2
            for k in range(3):
                x, y = int(BX + (R_ + k * 1.4) * math.cos(t - 0.03 * k)), int(BY + (R_ + k * 1.4) * math.sin(t - 0.03 * k))
                if 0 <= x < LW and 46 < y < ANVIL:
                    img[y, x] = hexa(hc)
        hole(img, g, sh, sh * 1.75)

    # press head + Cosmo riding it
    hx = (PL + PR) / 2
    if g < F_OK or jack:
        stamp(img, HEAD, hx, hb - HEAD_H / 2)
    else:
        suck(img, HEAD, hx, hb - HEAD_H / 2, g, 75, 85, spin=1.9)
    feet = hb - HEAD_H
    if jack:
        stamp(img, COS["hero"], CX - 1, feet - 10 - 24)
    elif g < F_OK:
        # stomps the press down
        st = (g % 10) / 10.0
        hop = int(round(min(4, g / 3) * math.sin(math.pi * st))) if g < 56 else (1 if g % 2 else 0)
        expr = "calm" if g < 26 else ("worry" if g < 56 else "shock")
        stamp(img, COS[expr], CX - 1, round(feet) - 24 - hop)
        if g % 10 in (0, 1) and g > 1:                    # stomp dust
            for s_ in (-1, 1):
                for k in range(4):
                    x, y = int(CX + s_ * (14 + 2 * k + 3 * (g % 10))), int(feet - 1 - k % 2)
                    if 0 <= x < LW:
                        img[y, x] = hexa("#E8ECFF")
    elif g < 91:
        if g < 75:                                        # thrown off balance on the shaking head
            stamp(img, cosmo("shock", g, True), CX - 1 + (1 if g % 2 else -1), round(feet) - 24, rot=0.07 * math.sin(g * 1.4))
        else:                                             # hangs on to the last post like a flag, then in he goes
            q = cl((g - 75) / 4)
            q2 = cl((g - 84) / 7)
            x0, y0 = lerp(CX - 1, 101, ss(q)), lerp(feet - 24, 99, ss(q))
            e = q2 ** 1.6
            rot = lerp(0, 1.25, ss(q)) + 0.10 * math.sin(g * 1.7) + 3.2 * e
            s_ = 1 - 0.88 * e
            stamp(img, cosmo("shock", g, True), lerp(x0, BX, e), lerp(y0, BY, e), rot=rot, sx=s_, sy=s_)
    if late and g >= 94:                                  # BURP: only the boots come back
        q = (g - 94) / 9.0
        for s_, x1, sp in ((-1, 24, 5.2), (1, 108, -4.4)):
            u = cl(q * 1.05)
            x = lerp(BX + s_ * 8, x1, u)
            y = lerp(BY, ANVIL - 4, u) - 46 * u * (1 - u) * 1.6
            stamp(img, BOOT, x, y, rot=sp * (1 - u), sx=1.25, sy=1.25)
        for k in range(9):                                # green burp cloud
            a_ = -math.pi / 2 + (k - 4) * 0.30
            dd = 16 + 22 * eout(q) + (k % 3) * 3
            rr = (4.6 - 3.2 * q) * (0.7 + 0.15 * (k % 3))
            if rr > 0.8:
                disk_px(img, BX + dd * math.cos(a_), BY + dd * math.sin(a_), rr, C['m'] if k % 2 else C['M'])
    # sparks + steam where the plates bite
    if 0 < g < F_OK:
        for (s_, a_, p, w) in SPARK:
            q = (p + g / 9.0 * w) % 1.0
            for y0, up in ((hb + 1, 1), (ANVIL - 1, -1)):
                x = CX + s_ * (min(r * 0.35, 12) + 30 * q * w)
                y = y0 + up * (14 * q * a_ - 10 * q * q)
                xi, yi = int(x), int(y)
                if PL + 3 < xi < PR - 2 and hb < yi < ANVIL:
                    img[yi, xi] = C['y'] if q < 0.6 else C['Y']
    if jack:
        for (x, y, ck) in CONF:
            if math.hypot(x - BX, y - BY) > SEAL + 5 and not (CX - 19 < x < CX + 18 and y < 90):
                img[y:y + 2, x:x + 2] = C[ck]
        for (x, y) in ((CX - 32, 62), (CX + 30, 56), (CX + 34, 84), (CX - 30, 90), (14, 70)):
            img[y, x - 3:x + 4] = C['y']; img[y - 3:y + 4, x] = C['y']; img[y, x] = 255
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- crisp UI
# wide instrument panel with a gauge bar, same format as the two breakout videos (asteroid, escape speed)
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564


def status(f):
    v, g = shown(f), g_of(f)
    d = abs(v - R_OK)
    if f > F_RW and g > 0:
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "SEALED!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def display(c, f):
    v, g = shown(f), g_of(f)
    d = abs(v - R_OK)
    st, sc = status(f)
    ok = f == F_OK
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.75, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=7 if ok else 4))
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "0 mm OFF · 0 ms", "SEALED!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms", f"{d} mm OFF"
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, 32), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, 80 if ok else 70), P(GOLD if ok else sc), align="l")
    draw_text(c, "HOLE (NOT TO SCALE)" if g > F_OK else "BLACK HOLE" if ok else "EARTH'S RADIUS", r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r")
    draw_text(c, f"{v} mm", r - 36, tp + 120, font(TF_NUM, 82), P(sc), align="r")
    # gauge: constant speed, the ONE perfect frame sits exactly in the centre
    x0, x1, y = l + 40, r - 40, tp + 154
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    mx = lerp(x0, x1, g / (2 * F_OK))
    if ok:
        c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
    c.drawCircle(mx, y, 26 if ok else 25, P(WHITE)); c.drawCircle(mx, y, 26 if ok else 25, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, "69 mm", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "9 mm", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO FAR", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


def ui(c, f):
    g, v = g_of(f), shown(f)
    ok = f == F_OK
    t1, t2 = "PAUSE AT EXACTLY ", "9 mm"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 92, 980))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 240, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 240, f2, MINT, 1)
    if not ok:
        sub = "COMMENT YOUR mm OFF + ms" if F_CARD <= f <= F_RW else "CRUSH EARTH INTO A BLACK HOLE"
        shadow_text(c, sub, W / 2, 296, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    # size labels
    if g < 62 and not ok:
        fl = font(TF_BLACK, 27)
        for name, y, mm, fin in (("BASEBALL", 1024, 37, 0), ("GOLF BALL", 772, 21, 31), ("MARBLE", 622, 8, 47)):
            if g >= fin:
                near = abs(v - mm) <= 4 and not ok
                shadow_text(c, name, 180, y, fl, MINT if near else WHITE, 1 if near else 0.9, track=1)
    display(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 150, 1622, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if F_CARD <= f <= F_RW:
        k = back_out(cl((f - F_CARD + 1) / 4))
        c.save(); c.translate(W / 2, 486); c.scale(k, k)
        rrect(c, -450, -106, 450, 106, 32, P("#0A0820", 0.95)); rrect(c, -450, -106, 450, 106, 32, P(GOLD, stroke=7))
        draw_text(c, "SEND THIS TO A FRIEND", 0, -16, font(TF_BLACK, 66), P(GOLD))
        l2 = "WHO'D CRUSH EARTH TOO FAR"
        draw_text(c, l2, 0, 60, font(TF_BLACK, fit_size(l2, TF_BLACK, 60, 830)), P(WHITE))
        c.restore()
    if 94 <= f <= F_RW:
        k = back_out(cl((f - 93) / 4), 2.4)
        c.save(); c.translate(BX * 8, 716); c.rotate(-7); c.scale(k, k)
        shadow_text(c, "BURP!", 0, 40, font(TF_BLACK, 130), MINT, 1)
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    g = g_of(f)
    img = scene(f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_OK:
        amp = 2 + 9 * (g / F_OK) ** 2 + (5 if g % 10 == 0 else 0)
    elif F_OK < g <= F_OK + 8:
        amp = 16 * (1 - (g - F_OK) / 9)
    elif 94 <= g <= 97:
        amp = 12
    sx_, sy_ = amp * (1 if f % 2 else -1), amp * 0.6 * (1 if f % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    z = 1.025
    c.scale(z, z) if amp else None
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(49, 73.42, 98, 146.83), gain=0.07)
    A.rumble(0.0, F_OK / FPS, g=0.42, env=lambda u: 0.35 + 0.65 * u)
    A.whoosh(0.0, F_OK / FPS + 0.1, g=0.16, lo=1500, hi=6000)     # hydraulic hiss
    for k in range(0, F_OK, 10):
        A.thump(k / FPS, 0.30 + 0.004 * k, 75, dec=0.12)          # Cosmo stomps
    for k in range(0, F_OK, 4):
        A.beep(k / FPS, 420 + 11 * k, 0.03, g=0.07)               # pressure alarm climbs
    for k in (26, 42):
        A.tick((k + 5) / FPS, g=0.25, f=1500)
    A.chime(F_OK / FPS, 1318.5, g=0.36, dec=0.32); A.chime(F_OK / FPS, 1975.5, g=0.16, dec=0.4)
    A.thump((F_OK + 1) / FPS, 0.75, 38, dec=0.6)
    A.sweep((F_OK + 1) / FPS, 92 / FPS, 900, 120, g=0.10, saw=True)   # suction
    A.whoosh((F_OK + 1) / FPS, 93 / FPS, g=0.22, lo=200, hi=1400)
    for k, e in enumerate((69, 74, 79, 86, 91)):                  # gulps
        A.thump(e / FPS, 0.30, 150 - 14 * k, dec=0.07)
    # the burp: rough low growl, 94 -> 101
    t = A.t; a, b = 94 / FPS, 102 / FPS
    m = (t >= a) & (t < b); u = (t[m] - a) / (b - a)
    fr = 105 - 38 * u + 9 * np.sin(2 * np.pi * 27 * t[m])
    ph = np.cumsum(fr) / 44100
    s = np.sign(np.sin(2 * np.pi * ph)) * 0.6 + 0.4 * np.sin(4 * np.pi * ph)
    s *= 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 31 * t[m]))
    A.out[m] += A.lp(s, 900) * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** 0.5 * 0.42
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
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
