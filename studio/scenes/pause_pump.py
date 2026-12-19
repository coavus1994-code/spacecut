"""Pause challenge #9 — Cosmo pumps Earth up to Jupiter's size (size comparison + pause, the opposite of 9 mm).
Pause = Cosmo locks the valve. Pause when Earth's radius is EXACTLY Jupiter's (69,911 km, shown rounded to 70,000 km).
Earth's radius grows 1,000 km per frame (18,000 -> 70,000 km), so the match is ONE frame (1.73 s). Every other frame
shows your score: "N,000 km OFF · N×33 ms EARLY/LATE". Rings at the same scale: Neptune 24,622 km, Saturn 58,232 km,
Jupiter 69,911 km (NASA NSSDC volumetric mean radii); real Earth 6,371 km is shown as a tiny reference.
Miss it -> Earth keeps stretching, POPs like a balloon, the escaping air flies Cosmo around like a let-go balloon and
the empty Earth skin lands on his head as a hat; then everything rewinds to frame 0.
Simplified: the pump and the balloon Earth are fiction, radii are rounded to 1,000 km, Earth starts at 18,000 km.
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import is_land, hexa, LUSH, LON_C
from pause_crush import stamp, cosmo, new
from pause_bh import kick

V0, V_OK = 18, 70             # radius in thousands of km
F_OK = 52                     # jackpot frame (1.73 s)
F_POP = 60
F_CARD = 66                   # fail card + share banner
F_RW = 95                    # rewind starts (YouTube)
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
EX, EY = 72, 112              # centre of Earth and the rings (low-res px)
RJ = 40                       # Jupiter's ring radius (px)
K = RJ / 69.911               # px per 1,000 km
RINGS = [("NEPTUNE", 24.622, "#6FD6FF", 1), ("SATURN", 58.232, "#E8C77A", 1), ("JUPITER", 69.911, "#FF9E5A", 2)]
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564      # bottom instrument panel (same as the breakout videos)
PUMP_X, PUMP_BASE = 22, 166
STROKE = 6


def g_of(f):
    """scene frame: forward to F_RW, then everything rewinds to 0 (skips the jackpot frames)"""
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


def val(g):
    return V0 + g


# ---------------------------------------------------------------- sprites / deterministic randomness
_r = random.Random(21)
CHUNKS = [(_r.uniform(0, TAU), _r.uniform(0.55, 1.25), _r.uniform(2.6, 5.2), _r.choice("LLLOOc"), _r.uniform(-0.5, 0.5))
          for _ in range(46)]
BIG = [(_r.uniform(0, TAU), _r.uniform(14, 30), _r.uniform(4.5, 7.0), _r.choice("LLO"), _r.uniform(-0.12, 0.12)) for _ in range(7)]
DROPS = [(_r.uniform(0, TAU), _r.uniform(0.7, 1.5)) for _ in range(40)]
CONF = [(_r.randrange(2, LW - 2), _r.randrange(52, 166), _r.choice('ympqr')) for _ in range(90)]
TW = [(_r.randrange(LW), _r.randrange(48, 168), _r.random()) for _ in range(14)]
NOISE = np.array([[random.Random(i * 97 + j).random() for j in (range(72))] for i in range(36)], np.float32)


def skin():
    """deflated Earth balloon (crumpled rubber) used as a hat"""
    rows = ["....mmmmmm....",
            "..mmOOOmOOmm..",
            ".mOOLLOOOLLOm.",
            "mOOLLLOOOOLOOm",
            "mOOOOOLLOOOOOm",
            ".mOmOOmOOmOOm.",
            "..m.mm.mm.m..."]
    pal = {'m': hexa("#14345E"), 'O': hexa("#5FA0FF"), 'L': hexa("#36B35E")}
    rgb, m = new(len(rows), len(rows[0]))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                rgb[y, x] = pal[ch]; m[y, x] = True
    rgb[0:2, 5:9] = hexa("#FF4E4E")                        # the red valve on top
    return rgb, m


SKIN = skin()
BG = PX.BG.astype(np.float32)


# ---------------------------------------------------------------- Earth balloon
PALE = [hexa(h) for h in ("#3E6FB8", "#76A8F0", "#A9CCFF", "#E6F1FF")]
PINK = hexa("#FF7A9A")


def earth(img, r, g, jack, sx=1.0, sy=1.0):
    v = val(g)
    t = cl((v - V0) / (V_OK - V0))
    late = cl((g - F_OK) / (F_POP - F_OK)) if g > F_OK else 0.0
    dx, dy = (_xx + 0.5 - EX) / (r * sx), (_yy + 0.5 - EY) / (r * sy)
    d2 = dx ** 2 + dy ** 2
    inn = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(dy, -1, 1)); lon = np.arctan2(dx, nz) + LON_C + 0.012 * g
    b = dx * -0.45 + dy * -0.55 + nz * 0.72
    band = np.where(b > 0.80, 3, np.where(b > 0.42, 2, np.where(b > 0.05, 1, 0)))
    land = is_land(lon, lat)
    # stretched rubber: continents tear into islands as Earth inflates
    li = np.clip(((lat / math.pi + 0.5) * 36).astype(int), 0, 35); lj = ((lon / TAU + 0.5) * 72).astype(int) % 72
    holes = NOISE[li, lj] < (0.0 if jack else 0.55 * t + 0.3 * late)
    land_s = land & ~holes
    cloud = (np.sin(lon * 3.3 + lat * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat)) > 1.45
    for q in range(4):
        m = inn & (band == q)
        oc = lerp(LUSH[0][q], PALE[q], 0.85 * t)
        la = LUSH[1][q] if jack else lerp(LUSH[1][q], hexa("#7BE07A"), 0.4 * t)
        if late:
            oc = lerp(oc, PINK * (0.55 + 0.15 * q), 0.55 * late); la = lerp(la, PINK * 0.7, 0.4 * late)
        img[m & ~land_s] = oc
        img[m & land_s] = la
        if not jack:
            img[m & cloud] = LUSH[2][q] if t < 0.85 else lerp(LUSH[2][q], PALE[q], 0.5)
    if jack:
        # Jupiter's cloud belts + Great Red Spot laid over Earth at ~35 %, continents still outlined
        belt = np.sin(lat * 7.5 + 0.4) > 0.35
        img[inn & belt] = img[inn & belt] * 0.62 + hexa("#E39B52") * 0.38
        grs = ((dx - 0.32) / 0.30) ** 2 + ((dy - 0.36) / 0.17) ** 2 <= 1
        img[inn & grs] = img[inn & grs] * 0.55 + hexa("#D2452E") * 0.45
        p = np.pad(land, 1)
        edge = land & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        img[inn & edge] = hexa("#0F3D2A")
    # rubber shine grows as it inflates
    hl = ((dx + 0.42) / (0.16 + 0.14 * t)) ** 2 + ((dy + 0.48) / (0.10 + 0.08 * t)) ** 2 <= 1
    img[inn & hl] = hexa("#FFFFFF")
    if late:                                              # stretch marks
        sm = (np.abs(np.sin(lon * 11 + lat * 2)) < 0.06 + 0.10 * late) & (np.abs(dy) < 0.75)
        img[inn & sm & (d2 > 0.08)] = hexa("#FFE6EE")
    rr = np.sqrt(d2)
    img[(rr > 1) & (rr <= 1 + 1.3 / r)] = hexa("#8CC8FF") if not late else hexa("#FFB3C6")
    if jack:                                              # aurora at both poles
        for pole in (-1, 1):
            a_ = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
            cap = (np.abs(a_ - pole * math.pi / 2) < 0.75) & (rr > 1.0 + 1.3 / r) & (rr < 1 + 8 / r)
            wav = np.sin(a_ * 14) * 1.5
            img[cap & (rr < 1 + (5 + wav) / r)] = hexa("#7EF0C8")
            img[cap & (rr < 1 + (2.8 + wav * 0.5) / r) & (rr > 1 + 1.3 / r)] = hexa("#C9FFE8")


def valve_pos(r, sy=1.0):
    return EX, EY + r * sy + 1


def valve(img, r, sy, locked):
    x, y = valve_pos(r, sy)
    x, y = int(x), int(y)
    img[y - 1:y + 4, x - 3:x + 3] = C['k']
    img[y:y + 3, x - 2:x + 2] = C['Y'] if locked else C['r']
    img[y, x - 2:x + 2] = C['y'] if locked else hexa("#FF9A9A")


def curve(img, p0, p1, ctrl, colr, th):
    n = 60
    for i in range(n + 1):
        u = i / n
        x = (1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * ctrl[0] + u * u * p1[0]
        y = (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * ctrl[1] + u * u * p1[1]
        x0, y0 = int(round(x - th / 2)), int(round(y - th / 2))
        img[max(0, y0):max(0, y0 + th), max(0, x0):max(0, x0 + th)] = colr


def pump(img, g, down):
    """floor pump: barrel, base, T-handle (down = 0..1 stroke depth)"""
    x = PUMP_X
    top = PUMP_BASE - 22
    img[PUMP_BASE - 2:PUMP_BASE + 1, x - 8:x + 9] = C['k']; img[PUMP_BASE - 1:PUMP_BASE, x - 7:x + 8] = hexa("#5B6288")
    img[top:PUMP_BASE - 1, x - 3:x + 3] = C['k']; img[top + 1:PUMP_BASE - 2, x - 2:x + 2] = hexa("#FF4E4E")
    img[top + 1:PUMP_BASE - 2, x - 2] = hexa("#FF9A9A")
    hy = int(round(top - 8 + 7 * down))
    img[hy:top + 1, x - 1:x + 1] = hexa("#C3C8D6")
    img[hy - 1:hy + 3, x - 9:x + 10] = C['k']; img[hy:hy + 2, x - 8:x + 9] = hexa("#343A5E")
    return hy


def stroke_depth(g):
    p = (g % STROKE) / STROKE
    return math.sin(math.pi * p) ** 2


# ---------------------------------------------------------------- the frame
def scene(g, f):
    v = val(g)
    jack = g == F_OK
    late = g > F_OK
    popped = g >= F_POP
    img = BG.copy()
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 5 == 0:
            img[y, x] = 255
    if jack:                                              # gold + violet rays fill the sky
        ang = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
        w = np.floor((ang / TAU + 0.5) * 28).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
        img[w] = hexa("#5B2BC4"); img[~w] = hexa("#2A1466")
        img[w & (rr < 60)] = hexa("#FFB627")
        img[~w & (rr < 52)] = hexa("#7A2FE0")
    # real Earth reference (tiny) next to the legend
    if g < F_CARD and not jack:
        disk_px(img, 9.5, 54.5, 6.371 * K, hexa("#2E6FEA"))   # true scale
        img[53:55, 8:10] = hexa("#36B35E")
    # rings at the same scale (dashed; Jupiter thicker); each turns mint once Earth passes it
    rr = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
    ang = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
    for name, rad, colr, th in RINGS:
        R = rad * K
        passed = v >= rad and not popped
        ring = np.abs(rr - R) <= th * 0.5 + 0.2
        if name == "JUPITER" and jack:
            img[np.abs(rr - R) <= 2.9] = C['k']
            img[np.abs(rr - R) <= 2.0] = C['Y']
            img[(np.abs(rr - R) <= 0.8) & (np.sin(ang * 18) > 0)] = hexa("#FFF6C8")
            continue
        dash = np.sin(ang * (14 + 10 * (R > 20)) + (0 if late else g * 0.12)) > -0.15
        cc = hexa(MINT) if passed and name != "JUPITER" else hexa(colr)
        if popped:
            cc = cc * 0.6
        img[ring & dash] = cc
    # Earth (squashes a little on every pump stroke)
    r = K * min(v, V_OK + (F_POP - F_OK))
    sx = sy = 1.0
    if not late and g > 0:
        dpt = stroke_depth(g)
        sx, sy = 1 + 0.05 * dpt, 1 - 0.04 * dpt
    if late and not popped:
        wob = 0.03 * (g - F_OK)
        sx, sy = 1 + wob * math.sin(g * 2.3), 1 - wob * math.sin(g * 2.3)
    if not popped:
        earth(img, r, g, jack, sx, sy)
        valve(img, r, sy, jack)
    else:
        u = g - F_POP
        rp = K * (V_OK + F_POP - F_OK)
        if u < 3:                                         # the POP flash ring
            for rad_, colr in ((rp + 4 + 7 * u, hexa("#FFFFFF")), (rp + 1 + 7 * u, hexa("#FFE066"))):
                img[np.abs(rr - rad_) <= 1.6] = colr
            if u == 0:
                img[rr <= rp * 0.45] = hexa("#FFF6C8")
        dk = 0.15 + 0.5 * cl(u / 30)
        img = img * (1 - dk) + hexa("#05030F") * dk
        for (a_, w, sz, kind, sp) in CHUNKS:              # continent / ocean / cloud chunks fly out
            dist = rp * 0.45 + 62 * w * (1 - math.exp(-u / 20.0))
            x, y = EX + dist * math.cos(a_ + 0.004 * u), EY + dist * math.sin(a_) + 0.03 * u * u * 0.2
            colr = {"L": hexa("#36B35E"), "O": hexa("#2E6FEA"), "c": hexa("#F4F6FF")}[kind]
            s_ = sz * (1 - 0.35 * cl(u / 60))
            rot = sp * u
            for k in range(-2, 3):
                for j in range(-2, 3):
                    px_ = x + s_ * 0.3 * (k * math.cos(rot) - j * math.sin(rot))
                    py_ = y + s_ * 0.3 * (k * math.sin(rot) + j * math.cos(rot))
                    if 0 <= px_ < LW and 46 <= py_ < 168:
                        img[int(py_), int(px_)] = (C['k'] if max(abs(k), abs(j)) == 2 else colr) if kind != "L" or (k + j) % 3 else hexa("#1F7A47")
        for (a_, dmax, sz, kind, sp) in BIG:              # big torn continents drift and tumble mid-screen
            dist = 6 + dmax * (1 - math.exp(-u / 10.0)) + 0.06 * u
            x, y = EX + dist * math.cos(a_), EY + dist * math.sin(a_) + 0.002 * u * u
            rot = sp * u + a_
            colr = hexa("#36B35E") if kind == "L" else hexa("#2E6FEA")
            dd = np.hypot((_xx + 0.5 - x) * math.cos(rot) + (_yy + 0.5 - y) * math.sin(rot),
                          (-(_xx + 0.5 - x) * math.sin(rot) + (_yy + 0.5 - y) * math.cos(rot)) * 1.7)
            jag = dd + 0.9 * np.sin(np.arctan2(_yy - y, _xx - x) * 5 + a_)
            img[(jag <= sz + 0.9) & (_yy > 46)] = C['k']
            img[(jag <= sz) & (_yy > 46)] = colr
            img[(jag <= sz * 0.45) & (_yy > 46)] = hexa("#7BE07A") if kind == "L" else hexa("#5FA0FF")
        for (a_, w) in DROPS:
            dist = rp * 0.7 + 58 * w * (1 - math.exp(-u / 14.0))
            for k in range(3):
                x, y = EX + (dist - k * 1.5) * math.cos(a_), EY + (dist - k * 1.5) * math.sin(a_)
                if 0 <= x < LW and 46 <= y < 168:
                    img[int(y), int(x)] = hexa("#9AE6FF") if k == 0 else hexa("#4CC3FF")

    # pump + hose + Cosmo
    down = 0.0
    if not late and g > 0:
        down = stroke_depth(g)
    hy = pump(img, g, down if not popped else 0.0)
    hose0 = (PUMP_X + 3, PUMP_BASE - 3)
    if not popped:
        vx, vy = valve_pos(r, sy)
        ctrl = (EX - 18, PUMP_BASE + 2)
        if jack:                                          # the hose becomes a thick golden link
            curve(img, hose0, (vx, vy + 2), ctrl, C['k'], 4)
            curve(img, hose0, (vx, vy + 2), ctrl, C['Y'], 2)
        else:
            curve(img, hose0, (vx, vy + 2), ctrl, C['k'], 3)
            curve(img, hose0, (vx, vy + 2), ctrl, hexa("#4B5280"), 1)
    sc = 0.78
    ch = 50 * sc
    if jack:
        stamp(img, COS["hero"], PUMP_X, hy - ch / 2 - 18, sx=sc, sy=sc)
        for (x, y, ck) in CONF:
            if math.hypot(x - EX, y - EY) > RJ + 4 and y > 50:
                img[y:y + 2, x:x + 2] = C[ck]
    elif not late:
        expr = "calm" if g < 24 else ("worry" if g < 42 else "shock")
        hop = int(round(3 * (1 - down))) if g > 0 else 0
        stamp(img, cosmo(expr, g, g >= 42), PUMP_X, hy - ch / 2 + 1 - hop, sx=sc, sy=sc)
    elif not popped:                                      # frozen in horror while Earth over-stretches
        stamp(img, COS["shock"], PUMP_X + (1 if g % 2 else -1), hy - ch / 2 + 1, sx=sc, sy=sc)
    else:
        u = g - F_POP
        if u < 24:                                        # let-go balloon flight, propelled by the escaping air
            q = u / 24
            x = PUMP_X + 50 * math.sin(q * 5.1) * (1 - q) + 40 * q * (1 - q) * 2 + 10 * math.sin(u * 1.7) * (1 - q)
            y = 132 - 42 * math.sin(math.pi * q) + 8 * math.sin(u * 2.3)
            x = lerp(x, PUMP_X, ss(cl((q - 0.75) / 0.25)))
            y = lerp(y, hy - ch / 2 + 6, ss(cl((q - 0.75) / 0.25)))
            stamp(img, cosmo("shock", g, True), x, y, rot=u * 0.9, sx=sc, sy=sc)
            for k in range(1, 5):                         # air jet trail
                tx, ty = x - 4 * k * math.cos(u * 0.9), y + 4 * k * math.sin(u * 0.9)
                if 0 <= tx < LW and 46 <= ty < 168:
                    disk_px(img, tx, ty, 1.6 - 0.25 * k, hexa("#E8ECFF"))
        else:                                             # sits dazed, the empty Earth skin lands on his head
            cy = hy - ch / 2 + 6
            if u >= 40:                                   # (long IG cut) he never learns: pumps a new mini Earth ... POP
                cc = (u - 40) % 30
                kk = (u - 40) // 30
                per = max(3, STROKE - kk)                 # pumps faster every round
                dpt = math.sin(math.pi * (cc % per) / per) ** 2 if cc < 24 else 0.0
                hy = pump(img, g, dpt)
                cy = hy - ch / 2 + 1 - int(round(3 * (1 - dpt)))
                rm = 4 + (20 + 4 * min(kk, 4)) * (min(cc, 24) / 24)
                if cc < 24:
                    earth(img, rm, F_POP - 1, False)
                    vx, vy = valve_pos(rm)
                    curve(img, hose0, (vx, vy + 2), (EX - 18, PUMP_BASE + 2), C['k'], 3)
                    curve(img, hose0, (vx, vy + 2), (EX - 18, PUMP_BASE + 2), hexa("#4B5280"), 1)
                    valve(img, rm, 1.0, False)
                else:
                    rr2 = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
                    img[np.abs(rr2 - (rm + (2 + kk) * (cc - 23))) <= 1.0 + 0.3 * kk] = hexa("#FF9AD6")
                    if cc == 24:
                        img[rr2 <= rm + 2] = hexa("#FFF6C8")
                    for k in range(8):
                        a_ = k * TAU / 8
                        disk_px(img, EX + (rm + (4 + kk) * (cc - 23)) * math.cos(a_), EY + (rm + (4 + kk) * (cc - 23)) * math.sin(a_), 1.4 + 0.3 * kk, hexa("#36B35E") if k % 2 else hexa("#2E6FEA"))
            rnd_ = (u - 40) // 30 if u >= 40 else -1
            popping = u >= 40 and (u - 40) % 30 >= 22
            tilt = 0.18 * math.sin((u - 40) * 0.5) if popping and rnd_ % 3 == 2 else 0.0
            stamp(img, COS["shock" if popping else "worry"], PUMP_X + (1 if popping and u % 2 else 0), cy, rot=tilt, sx=sc, sy=sc)
            slip = 3 if popping and rnd_ % 3 == 1 else 0
            hu = u - 24
            top = cy - ch / 2 + 2
            if hu < 6:
                hy_ = lerp(46, top, ein(hu / 6))
                stamp(img, SKIN, PUMP_X + 6 * (1 - hu / 6), hy_, rot=1.2 * (1 - hu / 6), sx=1.3, sy=1.3)
            else:
                sq = 1 - 0.25 * math.exp(-(hu - 6) / 2) * math.cos((hu - 6) * 1.6)
                stamp(img, SKIN, PUMP_X + slip, top + 1 + slip, rot=0.35 * (slip > 0), sx=1.3 / sq, sy=1.3 * sq)
                for k in range(3):                        # dizzy stars
                    a_ = (hu * 0.35 + k * TAU / 3)
                    x, y = PUMP_X + 11 * math.cos(a_), top - 2 + 3 * math.sin(a_)
                    img[int(y), int(x) - 1:int(x) + 2] = C['y']; img[int(y) - 1:int(y) + 2, int(x)] = C['y']
    return np.clip(img, 0, 255).astype(np.uint8)


COS = {e: cosmo(e) for e in SPR}


# ---------------------------------------------------------------- crisp UI
def status(f):
    g = CFG["g_of"](f)
    v = val(g)
    d = abs(v - V_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "MATCH!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def km(n):
    return f"{n:,},000 km" if n else "0 km"


def display(c, f):
    g = CFG["g_of"](f)
    v = val(g)
    d = abs(v - V_OK)
    st, sc = status(f)
    ok = g == F_OK
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.75, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=7 if ok else 4))
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "0 km OFF · 0 ms", "MATCH!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms", f"{km(d)} OFF"
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, 32), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 80 if ok else 64, 520)), P(GOLD if ok else sc), align="l")
    label = "DEBRIS CLOUD" if g >= F_POP else ("= JUPITER!" if ok else "EARTH'S RADIUS")
    draw_text(c, label, r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r")
    draw_text(c, f"{v:,},000 km", r - 36, tp + 120, font(TF_NUM, 76), P(sc), align="r")
    x0, x1, y = l + 40, r - 40, tp + 154
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    if st != "REWIND":                                    # hidden while rewinding so it never "passes" the target again
        gm0, gm1 = CFG["gmin"], CFG["gmax"]
        mx = lerp(x0, xc, cl((g - gm0) / (F_OK - gm0))) if g <= F_OK else lerp(xc, x1, cl((g - F_OK) / (gm1 - F_OK)))
        if ok:
            c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
        c.drawCircle(mx, y, 26 if ok else 25, P(WHITE)); c.drawCircle(mx, y, 26 if ok else 25, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, f"{val(CFG['gmin']):,},000 km", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "JUPITER", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO BIG", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


def legend(c, g):
    v = val(g)
    popped = g >= F_POP
    items = [("REAL EARTH", "6,371 km", "#5FA0FF", False), ("NEPTUNE", "24,622 km", RINGS[0][2], v >= 24.622),
             ("SATURN", "58,232 km", RINGS[1][2], v >= 58.232), ("JUPITER", "69,911 km", RINGS[2][2], g == F_OK)]
    fn, fv = font(TF_BLACK, 38), font(TF_BOLD, 26)
    if g == F_OK:
        rrect(c, 30, 392, 1050, 532, 24, P("#0A0820", 0.88))
    for i, (name, rad, colr, ok) in enumerate(items):
        x = (120 if i == 0 else 92) if i % 2 == 0 else 640
        y = 446 + 64 * (i // 2)
        okc = ok and not popped
        if i:
            c.drawCircle(x - 30, y - 9, 11, P(MINT if okc else colr))
        txt = name + (" ✓" if okc else "")
        draw_text(c, txt, x - 8, y, fn, P(MINT if okc else WHITE), align="l", track=1)
        draw_text(c, rad, x - 8 + fn.measureText(txt) + 10, y, fv, P("#C9CCE8"), align="l")


def title(c, f):
    t1, t2 = "PAUSE WHEN EARTH = ", "JUPITER"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 84, 990))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 240, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 240, f2, "#FF9E5A", 1)


def share_banner(c, k):
    c.save(); c.translate(W / 2, 486); c.scale(k, k)
    rrect(c, -450, -106, 450, 106, 32, P("#0A0820", 0.95)); rrect(c, -450, -106, 450, 106, 32, P(GOLD, stroke=7))
    l1 = "SHARE THIS WITH A FRIEND"
    draw_text(c, l1, 0, -16, font(TF_BLACK, fit_size(l1, TF_BLACK, 66, 840)), P(GOLD))
    l2 = "WHO'D OVERINFLATE EARTH"
    draw_text(c, l2, 0, 60, font(TF_BLACK, fit_size(l2, TF_BLACK, 60, 830)), P(WHITE))
    c.restore()


def ui(c, f):
    g = CFG["g_of"](f)
    ok = g == F_OK
    fN = f % CFG["N"]
    title(c, f)
    card = CFG["card"]
    fail = fN >= card and ((CFG["ig"] and fN < CFG["N"] - 3) or fN <= F_RW)
    if not ok:
        sub = "COMMENT YOUR km OFF + ms" if fail else "COSMO IS PUMPING EARTH UP"
        shadow_text(c, sub, W / 2, 300, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    if not fail:
        legend(c, g)
    if ok:
        k = 1.0
        c.save(); c.translate(W / 2, 1238); c.rotate(-4)
        rrect(c, -330, -78, 330, 78, 28, P("#0A0820", 0.92)); rrect(c, -330, -78, 330, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "MATCH!", 0, -2, font(TF_BLACK, 96), P(GOLD))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, l2, 0, 50, font(TF_BLACK, fit_size(l2, TF_BLACK, 30, 620)), P(WHITE))
        c.restore()
    display(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 150, 1622, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if fail:
        share_banner(c, min(back_out(cl((fN - card + 1) / 4)), cl((CFG["N"] - 3 - fN) / 3) if CFG["ig"] else 1.0))
    if F_POP <= g < F_POP + 10 and not CFG["rewinding"](f):
        k = back_out(cl((g - F_POP + 1) / 3), 2.4)
        c.save(); c.translate(EX * 8, EY * 8); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "POP!", 0, 50, font(TF_BLACK, 170), "#FF7AE0", 1)
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_OK:
        amp = 1 + 5 * (g / F_OK) ** 2 + (4 if g % STROKE == 3 else 0)
    elif F_OK < g < F_POP:
        amp = 4 + 2 * (g - F_OK)
    elif F_POP <= g <= F_POP + 6:
        amp = 22 * (1 - (g - F_POP) / 7)
    if g >= F_POP + 40 and 24 <= (g - F_POP - 40) % 30 <= 28:
        amp = (8 + 4 * min(4, (g - F_POP - 40) // 30)) * (1 - ((g - F_POP - 40) % 30 - 24) / 5)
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
    if g == F_POP and not CFG["rewinding"](f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFFFFF", 0.35))
    if g >= F_POP + 40 and (g - F_POP - 40) % 30 == 24 and not CFG["rewinding"](f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFFFFF", 0.35))
    ui(c, f)


def audio_events(A, gf, n):
    """sound keyed to scene frames: gf(i) = scene frame g of video frame i"""
    prev = None
    for i in range(n):
        g = gf(i)
        t = i / FPS
        rw = prev is not None and g < prev
        if not rw and 0 < g < F_OK and g % STROKE == 3:   # pump stroke: thump + air squeak, pitch climbs
            A.thump(t, 0.32, 70 + g, dec=0.10)
            A.sweep(t, t + 0.09, 700 + 14 * g, 1100 + 18 * g, g=0.06)
        if not rw and g == F_OK:
            A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.06, 2637, g=0.10, dec=0.4)
        if not rw and F_OK < g < F_POP:
            A.beep(t, 900 + 60 * (g - F_OK), 0.025, g=0.06)                  # rubber creak
        if not rw and g == F_POP:
            A.thump(t, 0.95, 45, dec=0.45)
            A.out[(A.t >= t) & (A.t < t + 0.12)] += A.rng.normal(0, 1, ((A.t >= t) & (A.t < t + 0.12)).sum()) * 0.55 * np.exp(-(A.t[(A.t >= t) & (A.t < t + 0.12)] - t) / 0.03)
            # let-go balloon squeal: wobbling saw falling in pitch
            a, b = t + 0.03, t + 24 / FPS
            m = (A.t >= a) & (A.t < b); u = (A.t[m] - a) / (b - a)
            fr = 640 - 330 * u + 70 * np.sin(2 * np.pi * 9 * A.t[m])
            ph = np.cumsum(fr) / 44100
            A.out[m] += A.lp(2 * (ph % 1) - 1, 2600) * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 0.4 * 0.16
        if not rw and g == F_POP + 30:
            A.sweep(t, t + 0.16, 300, 140, g=0.18)                           # boing: hat lands
            A.thump(t, 0.3, 110, dec=0.08)
        if not rw and g >= F_POP + 40:                    # long IG cut: mini Earth pumping + small pops
            cc = (g - F_POP - 40) % 30
            if cc < 24 and cc % STROKE == 3:
                A.thump(t, 0.22, 90 + 3 * cc, dec=0.08)
                A.sweep(t, t + 0.07, 900 + 20 * cc, 1300 + 25 * cc, g=0.05)
            if cc == 24:
                A.thump(t, 0.45, 70, dec=0.18)
                A.chime(t, 1760, g=0.08, dec=0.15)
        if rw and (prev is None or prev >= F_POP > g or i == 0):
            pass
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


assert [f for f in range(N) if val(g_of(f)) == V_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
