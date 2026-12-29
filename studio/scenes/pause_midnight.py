"""Pause challenge — New Year's: Cosmo lowers the REAL Moon as the New Year ball. Pause at EXACTLY midnight.
Same skeleton as the breakout videos (15 C, Earth = Jupiter): ~3.7 s, one big changing picture, one gauge, ONE winning
frame (g = 52, 1.73 s), a disaster if you are late, then a rewind to frame 0. The clock is the video's own time, so
"ms early / late" needs no conversion. Cosmo is the counterweight: the Moon goes down, he gets dragged and lifted up.
Late -> the Moon flattens the 2027 sign, rolls into the city, the 7 flies away and an old 6 drops in: stuck in 2026.
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa
from pause_crush import stamp, cosmo, new

F_OK, F_POP, F_CARD, F_RW, N = 52, 58, 67, 95, 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564
CX = 80                                # pole, pulley, sign centre
PUL_Y = 45                             # pulley
RM = 18                                # Moon radius
M0, M1 = 68.0, 105.0                   # Moon centre: start / resting on the sign at midnight
SIGN_Y = 135                           # centre of the digits
ROOF_Y = 141
SC = 0.74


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


CFG = dict(g_of=g_of, rewinding=rewinding, N=N, card=F_CARD)

# ------------------------------------------------------------ pixel sprites
GL = {"2": ["11110", "00001", "00001", "01110", "10000", "10000", "11111"],
      "0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
      "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
      "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"]}


def digit(ch, colr, hi, u=3):
    """chunky marquee digit, u px per dot, bevelled"""
    rows = GL[ch]
    rgb, m = new(7 * u, 5 * u)
    for y, r in enumerate(rows):
        for x, b in enumerate(r):
            if b == "1":
                rgb[y * u:(y + 1) * u, x * u:(x + 1) * u] = hexa(colr)
                if y == 0 or rows[y - 1][x] != "1":
                    rgb[y * u, x * u:(x + 1) * u] = hexa(hi)
                if y == 6 or rows[y + 1][x] != "1":
                    rgb[(y + 1) * u - 1, x * u:(x + 1) * u] = hexa(colr) * 0.72
                m[y * u:(y + 1) * u, x * u:(x + 1) * u] = True
    return rgb, m


OFF = {c: digit(c, "#7379B4", "#AAB0E2") for c in "2067"}
GOLDD = {c: digit(c, "#FFC43A", "#FFF6C8") for c in "2067"}
RED = {c: digit(c, "#FF4E4E", "#FFB0A0") for c in "2067"}
DIMR = {c: digit(c, "#8E2B45", "#B84A5E") for c in "2067"}
DX = [CX - 27, CX - 9, CX + 9, CX + 27]

HATPAL = {"k": hexa("#140F2E"), "a": hexa("#FF4FA0"), "b": hexa("#FFE066"), "w": hexa("#FFFFFF")}


def hat():
    rows = ["....ww....", "....ww....", "....aa....", "...abba...", "...aaaa...", "..bbaaab..", "..aabbaa..", ".aaaaaabb.", ".bbaaaaaa."]
    rgb, m = new(len(rows), 10)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                rgb[y, x] = HATPAL[ch]; m[y, x] = True
    return rgb, m


HAT = hat()
_r = random.Random(27)

# ------------------------------------------------------------ background: night sky + pixel city
CRAT = [(-0.42, -0.30, 0.24), (0.34, -0.46, 0.15), (0.10, 0.10, 0.19), (-0.30, 0.44, 0.17), (0.55, 0.22, 0.20), (-0.70, 0.12, 0.11), (0.28, 0.66, 0.13), (-0.05, -0.74, 0.11)]


def make_city():
    img = np.zeros((LH, LW, 3), np.float32)
    top, bot = hexa("#0A0C2C"), hexa("#45277E")
    for y in range(LH):
        img[y] = lerp(top, bot, cl((y - 30) / 125) ** 1.4)
    for _ in range(80):
        img[_r.randrange(0, 118), _r.randrange(LW)] = _r.choice([hexa("#FFFFFF"), hexa("#8E95D8"), hexa("#5F66AE")])
    wins = []
    for layer, (base, colr, hmin, hmax) in enumerate(((0, "#2B2266", 26, 58), (0, "#1C1850", 14, 38))):
        x = -3
        while x < LW:
            w = _r.randrange(9, 17); h = _r.randrange(hmin, hmax)
            if layer == 1 and 36 < x + w / 2 < 124:
                h = min(h, 16)
            y0 = 170 - h
            img[y0:172, max(0, x):x + w] = hexa(colr)
            img[y0, max(0, x):x + w] = hexa("#5A49AE" if layer == 0 else "#40359A")
            for yy in range(y0 + 3, 168, 4):
                for xx in range(x + 2, x + w - 2, 3):
                    if 0 <= xx < LW - 1 and _r.random() < (0.38 if layer else 0.30):
                        wins.append((yy, xx, _r.random()))
            x += w + _r.randrange(0, 2)
    for (yy, xx, p) in wins:
        img[yy:yy + 2, xx] = hexa("#FFD27A") if p < 0.7 else hexa("#7EE0F0")
    img[168:] = hexa("#120E38")
    return img, wins


BG, WINS = make_city()
TW = [(_r.randrange(LW), _r.randrange(40, 110), _r.random()) for _ in range(16)]
CONF = [(_r.randrange(1, LW - 2), _r.randrange(38, 166), _r.choice("ympqr"), _r.random()) for _ in range(150)]
SHARD = [(_r.uniform(math.pi * 1.02, math.pi * 1.98), _r.uniform(0.6, 1.7), _r.choice(["#FFC43A", "#8086BC", "#D7DBEE", "#FF4FA0", "#A9B1D6"]), _r.randrange(2, 4)) for _ in range(44)]
DUST = [(_r.uniform(-1, 1), _r.uniform(2.5, 6.5), _r.uniform(0.3, 1.0)) for _ in range(26)]
CROWD = [(6 + i * 13.6 + _r.uniform(-1.2, 1.2), _r.randrange(0, 4), _r.choice(["#F2A65A", "#9BA1C6", "#F4F1EA", "#6B6E98", "#E9C48E"]), _r.choice(["#FF4FA0", "#7EF0C8", "#FFE066", "#6FD6FF"]), _r.random()) for i in range(10)]
HEAD = ["..k.......k..", ".kfk.....kfk.", ".kfpk...kpfk.", ".kfffkkkfffk.", "kfffffffffffk", "kfffffffffffk", "kfefffffffefk", "kfefffpfffefk", "kwfffwwwfffwk", "kfffffffffffk", ".kfffffffffk.", ".kfffffffffk."]
HEAD_O = HEAD[:6] + ["kweeffffeewfk"[:13], "kweeffpffeewk", "kwfffkkkfffwk", "kffffkkkffffk"] + HEAD[10:]
PHAT = ["...b...", "...a...", "..aba..", "..aaa..", ".abaab.", ".aaaaa."]


def catspr(fur, ht, shocked):
    f_ = hexa(fur); pal = {"k": hexa("#140F2E"), "f": f_, "p": hexa("#FF8FA3"), "e": hexa("#140F2E"), "w": np.minimum(f_ * 0.4 + 255 * 0.6, 255)}
    rows = HEAD_O if shocked else HEAD
    rgb, m = new(17, 13)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal:
                rgb[y + 5, x] = pal[ch]; m[y + 5, x] = True
    if shocked:
        for x0 in (2, 8):
            rgb[10:13, x0:x0 + 3] = 255; rgb[11, x0 + 1] = pal["e"]
    for y, r in enumerate(PHAT):
        for x, ch in enumerate(r):
            if ch != ".":
                rgb[y, x + 3] = hexa(ht) if ch == "a" else 255; m[y, x + 3] = True
    return rgb, m


CSPR = [(catspr(c[2], c[3], False), catspr(c[2], c[3], True)) for c in CROWD]


def crowd(img, g):
    jack = g == F_OK
    late = g >= F_POP
    for i, (x, dy, fur, ht, ph) in enumerate(CROWD):
        hop = abs(math.sin(g * 0.30 + ph * 6)) * 2.4
        y = 159.5 + dy - hop
        if jack:
            y = 155 + dy
            x_, y_ = int(round(x)), int(round(y))
            img[y_ + 6:172, max(0, x_ - 6):x_ + 7] = C["k"]; img[y_ + 6:172, max(0, x_ - 5):x_ + 6] = hexa(fur) * 0.9
            for s_ in (-1, 1):                     # little paws waving next to the cheeks
                disk_px(img, x + s_ * 7, y + 1, 2.7, C["k"]); disk_px(img, x + s_ * 7, y + 1, 1.8, hexa(fur))
        if late:
            y = 162 + dy * 0.6 + (1 if (g + i) % 2 and g < F_POP + 14 else 0)
        stamp(img, CSPR[i][1 if late else 0], x, y)


def moon(img, x, y, r, rot, jack=False, squash=0.0, hurt=False, g=0):
    sx, sy = 1 + squash, 1 - squash
    dx, dy = (_xx + 0.5 - x) / (r * sx), (_yy + 0.5 - y) / (r * sy)
    d2 = dx * dx + dy * dy
    inn = d2 <= 1
    out = (np.sqrt(d2) <= 1 + 1.3 / r) & ~inn
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    b = dx * -0.5 + dy * -0.55 + nz * 0.70
    pal = ("#C88A1E", "#FFC43A", "#FFE58A", "#FFFBE0") if jack else ("#6A6E9C", "#A5AACF", "#D5D9EE", "#FFFFFF")
    for q, t in enumerate((-2, 0.08, 0.45, 0.87)):
        img[inn & (b > t)] = hexa(pal[q])
    c_, s_ = math.cos(rot), math.sin(rot)
    u, v = dx * c_ + dy * s_, -dx * s_ + dy * c_
    for (a_, b_, rr) in CRAT:
        d = np.hypot(u - a_, v - b_)
        img[inn & (d < rr)] = hexa("#E09A20" if jack else "#8287B4")
        img[inn & (d < rr) & (d > rr - 0.075) & (dy > (-a_ * -s_ + b_ * c_))] = hexa("#FFF3B8" if jack else "#EEF0FB")
    img[out] = C["k"]
    # party lights: a garland round the Moon, chasing bulbs
    if not hurt:
        for j, (y_a, sag) in enumerate(((-0.12, 0.34), (0.52, 0.16))):      # two drooping strings of bulbs
            for i in range(41):
                q = -0.97 + 1.94 * i / 40
                xx_, yy_ = x + r * sx * q, y + r * sy * (y_a + sag * (1 - q * q))
                if ((xx_ - x) / (r * sx)) ** 2 + ((yy_ - y) / (r * sy)) ** 2 < 0.93:
                    img[int(yy_), int(xx_)] = hexa("#B06A10" if jack else "#5B608F")
            n_ = 6 if j == 0 else 4
            for i in range(n_):
                q = (-0.80 + 1.60 * i / (n_ - 1)) * (1 if j == 0 else 0.72)
                xx_, yy_ = int(x + r * sx * q), int(y + r * sy * (y_a + sag * (1 - q * q))) + 1
                on = (i + j + g // 4) % 2 == 0 or jack
                colr = hexa(["#FF4FA0", "#2FE0A0", "#FFC93A", "#3FB8FF"][(i + 2 * j) % 4])
                img[yy_:yy_ + 2, xx_ - 1:xx_ + 1] = colr if on else colr * 0.55
    else:                                          # bandage-like crack
        for i in range(9):
            q = i / 8
            px_, py_ = x + r * (-0.5 + q * 0.9), y + r * (-0.2 + 0.18 * (i % 2) + 0.2 * q)
            img[int(py_), int(px_):int(px_) + 2] = C["k"]


def line(img, x0, y0, x1, y1, colr, th=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 2
    for i in range(n + 1):
        x, y = lerp(x0, x1, i / n), lerp(y0, y1, i / n)
        a_, b_ = int(round(x - th / 2)), int(round(y - th / 2))
        img[max(0, b_):max(0, b_ + th), max(0, a_):max(0, a_ + th)] = colr


def rope(img, *pts):
    for p, q in zip(pts, pts[1:]):
        line(img, *p, *q, C["k"], 3)
    for p, q in zip(pts, pts[1:]):
        line(img, *p, *q, hexa("#E8B56A"), 1)


# ------------------------------------------------------------ motion
def moon_y(g):
    return lerp(M0, M1, cl(g / F_OK) ** 1.12)


D0 = 95.0                                        # rope on Cosmo's side at g = 0


def cos_pos(g):
    """he stands on the roof, slides, then the Moon pulls him off his feet towards the pulley (rope length is constant)"""
    d = D0 - 1.25 * (moon_y(g) - M0)
    foot = 118.0
    x = CX - math.sqrt(max(0, d * d - (foot - PUL_Y) ** 2)) if d > foot - PUL_Y else 99
    if x <= 26:
        return x, foot, False
    x1 = 26.0
    d1 = math.hypot(CX - x1, foot - PUL_Y)
    q = d / d1
    sw = math.sin(g * 0.42) * 1.6 * cl((g - 10) / 14)
    return CX - (CX - x1) * q + sw, PUL_Y + (foot - PUL_Y) * q, True


def late_state(g):
    """Moon + Cosmo after midnight"""
    u = g - F_POP
    if g < F_POP:                                 # the sign gives way
        k = (g - F_OK) / (F_POP - F_OK)
        my = M1 + 23 * k ** 1.6
        x0, y0, _ = cos_pos(F_OK)
        kk = k ** 1.5
        return (CX, my, 0.0, 0.10 * k), (lerp(x0, CX - 9, kk), lerp(y0, PUL_Y + 13, kk), 0.7 * kk, "shock")
    q = cl(u / 17)
    mx = CX + 40 * eout(q) if u < 17 else CX + 40
    hop = 26 * math.sin(math.pi * cl(u / 9)) if u < 9 else 7 * math.sin(math.pi * cl((u - 9) / 6))
    my = lerp(M1 + 23, 151, q) - hop
    rot = 2.6 * eout(q)
    if u < 15:                                    # over the pulley, spinning, then down on the sign
        w = u / 15
        cx = lerp(CX - 9, CX - 12, w); cy = lerp(PUL_Y + 13, 106.5, w) - 34 * math.sin(math.pi * w) * (1 - 0.35 * w)
        rc = 0.7 + (TAU - 0.7) * w
    else:
        cx, cy, rc = CX - 12, 106.5 + (1.5 * math.exp(-(u - 15) / 2) * math.cos((u - 15) * 1.7) * -2), 0.0
    return (mx, my, rot, 0.0), (cx, cy, rc, "shock" if u < 15 or 20 <= u < 27 else "worry")


COS = {e: cosmo(e) for e in SPR}


def fireworks(img, big):
    for (x, y, r, colr, c2) in big:
        for k in range(18):
            a_ = k * TAU / 18
            for j, rr in enumerate((0.42, 0.62, 0.80, 0.93, 1.0)):
                px_, py_ = x + r * rr * math.cos(a_), y + r * rr * math.sin(a_) + 1.5 * rr * rr
                if 0 <= px_ < LW - 1 and 36 <= py_ < 167:
                    s_ = 2 if j >= 3 else 1
                    img[int(py_):int(py_) + s_, int(px_):int(px_) + s_] = hexa(c2 if j == 4 else colr)


def sign(img, g):
    jack = g == F_OK
    u = g - F_POP
    # frame and legs
    x0, x1, y0, y1 = CX - 40, CX + 40, SIGN_Y - 14, SIGN_Y + 14
    if jack:                                       # the sign blazes: stepped golden halo
        q = np.maximum(np.maximum(x0 - _xx, _xx - x1 + 1), np.maximum(y0 - _yy, _yy - y1 - 1))
        for d_, colr, a_ in ((9, "#FFB627", 0.45), (6, "#FFD85A", 0.75), (3, "#FFFBE0", 1.0)):
            m = (q <= d_) & (_yy < 168)
            img[m] = img[m] * (1 - a_) + hexa(colr) * a_
    if g < F_POP:
        k = cl((g - F_OK) / (F_POP - F_OK)) if g > F_OK else 0
        sq = int(round(11 * k ** 1.5))
        img[y1:172, x0 + 8:x0 + 12] = C["k"]; img[y1:172, x1 - 12:x1 - 8] = C["k"]
        img[y0 + sq:y1 + 2, x0 - 1:x1 + 1] = C["k"]
        img[y0 + 1 + sq:y1 + 1, x0:x1] = hexa("#FFF6C8" if jack else "#3A3480")
        img[y0 + 3 + sq:y1 - 1, x0 + 2:x1 - 2] = hexa("#7A1FD0" if jack else "#17133F")
        for i, xx in enumerate(range(x0 + 1, x1 - 1, 5)):          # marquee bulbs
            on = jack or (i + g // 3) % 3 == 0
            for yy in (y0 + 1 + sq, y1):
                img[yy:yy + 1, xx:xx + 2] = hexa("#FFFFFF" if jack else ("#FFD27A" if on else "#6A5FC0"))
        for ch, x in zip("2027", DX):
            stamp(img, (GOLDD if jack else OFF)[ch], x, SIGN_Y + sq / 2, sx=1, sy=1.1 if jack else max(0.4, 1 - sq / 22))
        return
    # broken: crooked frame, digits bounce, 7 flies off, 6 drops in
    img[y1:172, x0 + 8:x0 + 12] = C["k"]; img[y1:172, x1 - 12:x1 - 8] = C["k"]
    slope = 0.06
    yb = SIGN_Y + 12 + (_xx - CX) * slope
    band = (_xx >= x0) & (_xx < x1) & (np.abs(_yy - yb) < 3.2)
    img[band] = C["k"]
    img[band & (np.abs(_yy - yb) < 2.1)] = hexa("#5A49AE")
    lit = g >= F_POP + 21 and ((g - F_POP - 21) % 6 < 4 or g > F_POP + 33)
    for i, (ch, x, tilt) in enumerate(zip("202", DX, (-0.16, 0.10, -0.08))):
        w = cl(u / (11 + 2 * i))
        hop = (16 + 5 * i) * math.sin(math.pi * w)
        rot = tilt + (1 - w) * 2.2 * (-1) ** i
        stamp(img, (RED if lit else DIMR if g >= F_POP + 21 else OFF)[ch], x, SIGN_Y - 1 + (x - CX) * slope - hop, rot=rot)
    if u < 24:                                    # the 7 leaves
        x, y = DX[3] - 2 + 1.3 * u, SIGN_Y - 9.5 * u ** 0.92 + 0.30 * u * u
        if y > 30:
            stamp(img, GOLDD["7"], x, y, rot=0.55 * u)
    v = u - 12                                    # an old 6 drops in
    if v >= 0:
        w = cl(v / 9)
        y = lerp(30, SIGN_Y + 1 + (DX[3] - CX) * slope, w * w)
        if v > 9:
            y -= 5 * abs(math.sin((v - 9) * 0.55)) * math.exp(-(v - 9) / 4)
        stamp(img, (RED if lit else DIMR)["6"], DX[3], y, rot=0.14 + (1 - w) * 1.4)


def scene(g, f):
    jack, late = g == F_OK, g > F_OK
    img = BG.copy()
    if jack:
        ang = np.arctan2(_yy + 0.5 - M1, _xx + 0.5 - CX)
        w = np.floor((ang / TAU + 0.5) * 30).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - CX, _yy + 0.5 - M1)
        sky = np.all(np.abs(BG - BG[:, :1]) < 1e9, axis=2)
        img[w] = hexa("#7A2FE0"); img[~w] = hexa("#3A1788")
        img[w & (rr < 62)] = hexa("#FFB627"); img[~w & (rr < 52)] = hexa("#B03BD8")
        city = np.any(np.abs(BG - np.stack([lerp(hexa("#0A0C2C"), hexa("#45277E"), cl((y - 30) / 125) ** 1.4) for y in range(LH)])[:, None]) > 6, axis=2) & (_yy > 100)
        img[city] = BG[city] * 1.25
        fireworks(img, [(18, 56, 17, "#FF4FA0", "#FFFFFF"), (118, 60, 18, "#7EF0C8", "#FFFFFF"), (44, 44, 11, "#FFE066", "#FFFFFF"), (122, 98, 11, "#6FD6FF", "#FFFFFF"), (12, 104, 10, "#FFE066", "#FFFFFF")])
    else:
        for (x, y, ph) in TW:
            if (g // 3 + int(ph * 7)) % 5 == 0:
                img[y, x] = 255
        for i, (yy, xx, p) in enumerate(WINS):     # lights go out after the crash
            if g >= F_POP + 2 and (p * 1.3) < (g - F_POP) / 14:
                img[yy:yy + 2, xx] = hexa("#231C5C")
    # roof Cosmo stands on
    img[ROOF_Y - 1:172, 0:36] = C["k"]; img[ROOF_Y:172, 0:35] = hexa("#332A78"); img[ROOF_Y:ROOF_Y + 3, 0:35] = hexa("#6A5AC8")
    for yy in range(ROOF_Y + 6, 166, 6):
        for xx in range(4, 32, 6):
            if g < F_POP + 6:
                img[yy:yy + 3, xx:xx + 3] = hexa("#FFD27A") if (xx * 7 + yy) % 5 else hexa("#4A3F98")
    # pole + pulley (behind the Moon)
    img[PUL_Y:SIGN_Y - 13, CX - 2:CX + 3] = C["k"]; img[PUL_Y:SIGN_Y - 13, CX - 1:CX + 2] = hexa("#8C92A8" if not jack else "#FFE58A")
    img[PUL_Y:SIGN_Y - 13, CX - 1] = hexa("#D3D8F5")

    if not late:
        my = moon_y(g)
        x, y, air = cos_pos(g)
        sign(img, g)
        rope(img, (x, y - 1), (CX - 4, PUL_Y)); rope(img, (CX, PUL_Y), (CX, my - RM))
        moon(img, CX, my, RM, 0.05 * math.sin(g * 0.3), jack=jack, g=g)
        tilt = 0.0
        if jack:
            expr = "hero"
        else:
            expr = "calm" if g < 8 else ("worry" if g < 30 else "shock")
            tilt = (-0.10 if not air else 0.20 * math.sin(g * 0.42) + 0.12)
        if not air and g > 0:                      # skidding boots
            for k in range(3):
                img[ROOF_Y - 2 - (g + k) % 3, max(0, int(x) - 10 - 3 * k)] = hexa("#D3D8F5")
        stamp(img, COS[expr] if jack or not air else cosmo(expr, g, True), x, y, rot=tilt, sx=SC, sy=SC)
        if jack:                                   # happy ^ ^ eyes (the sprite's thin ones vanish at this scale)
            ex, ey = int(round(x)), int(round(y)) - 5
            for s_ in (-5, 4):
                img[ey, ex + s_] = C["k"]; img[ey + 1, ex + s_ - 1] = C["k"]; img[ey + 1, ex + s_ + 1] = C["k"]
        hx, hy = x + 17.5 * math.sin(tilt), y - 22.5 * math.cos(tilt)
        stamp(img, HAT, hx, hy, rot=tilt, sx=0.9, sy=0.9)
        # rope round the belly
        bx, by = int(round(x)), int(round(y + 8))
        img[by - 1:by + 2, bx - 8:bx + 9] = C["k"]; img[by, bx - 8:bx + 9] = hexa("#E8B56A")
        line(img, x, y - 1 + 8, CX - 4, PUL_Y, C["k"], 1) if False else None
    else:
        (mx, my, rot, sq), (x, y, rc, expr) = late_state(g)
        u = g - F_POP
        if g < F_POP:
            sign(img, g)
            rope(img, (x, y), (CX - 4, PUL_Y)); rope(img, (CX, PUL_Y), (CX, my - RM))
            moon(img, mx, my, RM, rot, squash=sq, g=g)
        else:
            if u >= 6:
                moon(img, mx, my, RM, rot, hurt=True); sign(img, g)
            else:
                sign(img, g); moon(img, mx, my, RM, rot, hurt=True, squash=0.16 * (1 - u / 6))
            if u < 3:
                rr = np.hypot(_xx + 0.5 - CX, (_yy + 0.5 - 140) * 1.4)
                for rad_, colr in ((24 + 12 * u, "#FFFFFF"), (20 + 12 * u, "#FFE066")):
                    img[np.abs(rr - rad_) <= 1.7] = hexa(colr)
            for (a_, w, colr, sz) in SHARD:
                t_ = u
                px_ = CX + 34 * w * (1 - math.exp(-t_ / 9)) * math.cos(a_) * 1.5
                py_ = 128 + 52 * w * (1 - math.exp(-t_ / 9)) * math.sin(a_) + 0.075 * t_ * t_
                if 0 <= px_ < LW - 3 and 36 <= py_ < 168:
                    img[int(py_):int(py_) + sz, int(px_):int(px_) + sz] = hexa(colr)
            for (d, rr_, w) in DUST:
                a2 = cl(u / 16)
                if a2 < 1:
                    disk_px(img, CX + d * (20 + 46 * eout(a2)), 152 - 12 * w * a2, rr_ * (1 - a2), hexa("#8C86C4" if w > .6 else "#6C64AE"))
            line(img, CX, PUL_Y, CX + 3 * math.sin(g * .7), PUL_Y + 9, hexa("#E8B56A"), 1)
        stamp(img, cosmo(expr, g, True) if u < 15 else COS[expr], x, y, rot=rc, sx=SC, sy=SC)
        if u < 15:
            q = cl((g - F_OK) / 21)
            stamp(img, HAT, x + 17 * math.sin(rc) + 10 * q, y - 22.5 * math.cos(rc) - 14 * math.sin(math.pi * q), rot=rc + 3 * q, sx=0.9, sy=0.9)
        else:
            stamp(img, HAT, x + 4, y - 20.5, rot=0.5, sx=0.9, sy=0.9)
            for k in range(3):
                a_ = u * 0.35 + k * TAU / 3
                sx_, sy_ = x + 13 * math.cos(a_), y - 20 + 3.5 * math.sin(a_)
                img[int(sy_), int(sx_) - 1:int(sx_) + 2] = C["y"]; img[int(sy_) - 1:int(sy_) + 2, int(sx_)] = C["y"]
    # pulley wheel on top
    disk_px(img, CX, PUL_Y, 5.2, C["k"]); disk_px(img, CX, PUL_Y, 4.0, hexa("#FFC43A")); disk_px(img, CX, PUL_Y, 1.4, C["k"])
    a_ = g * 0.25
    for s_ in (0, TAU / 3, 2 * TAU / 3):
        img[int(PUL_Y + 2.6 * math.sin(a_ + s_)), int(CX + 2.6 * math.cos(a_ + s_))] = hexa("#9A5B12")
    crowd(img, g)
    if jack:
        for (x_, y_, ck, p) in CONF:
            if math.hypot(x_ - CX, y_ - M1) > RM + 3 and not (CX - 42 < x_ < CX + 41 and 119 < y_ < 151):
                img[y_:y_ + 2, x_:x_ + (2 if p > .5 else 1)] = C[ck]
    return np.clip(img, 0, 255).astype(np.uint8)


# ------------------------------------------------------------ crisp UI
def clock(g):
    ms = int(round((g - F_OK) * 1000 / FPS))
    if ms < 0:
        t = 60000 + ms
        return f"11:59:{t / 1000:05.2f}"
    return "12:00:00" if ms == 0 else f"12:00:{ms / 1000:05.2f}"


def status(f):
    g = g_of(f)
    if rewinding(f):
        return "REWIND", "#C9CCE8"
    if g == F_OK:
        return "OK", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if F_OK - g <= 3 else "#FFB27A")


def display(c, f):
    g = g_of(f); st, sc = status(f); ok = st == "OK"
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.75, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=7 if ok else 4))
    ms = int(round(abs(g - F_OK) * 1000 / FPS))
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "0 ms OFF", "MIDNIGHT!"
    elif st == "LATE":
        l1, l2 = ("STUCK IN 2026" if g >= F_POP + 21 else "TOO LATE"), f"{ms} ms LATE"
    else:
        l1, l2 = "TOO EARLY", f"{ms} ms EARLY"
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, 32), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 74 if ok else 60, 424)), P(GOLD if ok else sc), align="l")
    draw_text(c, "HAPPY 2027!" if ok else "CLOCK", r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r")
    draw_text(c, clock(g), r - 36, tp + 118, font(TF_NUM, 72), P(sc), align="r")
    x0, x1, y = l + 40, r - 40, tp + 154
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    if st != "REWIND":
        mx = lerp(x0, xc, g / F_OK) if g <= F_OK else lerp(xc, x1, cl((g - F_OK) / F_OK))
        if ok:
            c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
        c.drawCircle(mx, y, 26, P(WHITE)); c.drawCircle(mx, y, 26, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, "11:59:58", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "MIDNIGHT", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO LATE", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


def title(c):
    t1, t2 = "PAUSE AT EXACTLY ", "MIDNIGHT"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 84, 990))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 214, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 214, f2, GOLD, 1)


def share_banner(c, k):
    c.save(); c.translate(W / 2, 440); c.scale(k, k)
    rrect(c, -450, -100, 450, 100, 32, P("#0A0820", 0.95)); rrect(c, -450, -100, 450, 100, 32, P(GOLD, stroke=7))
    l1, l2 = "SHARE THIS WITH A FRIEND", "WHO'D MISS MIDNIGHT"
    draw_text(c, l1, 0, -14, font(TF_BLACK, fit_size(l1, TF_BLACK, 66, 840)), P(GOLD))
    draw_text(c, l2, 0, 62, font(TF_BLACK, fit_size(l2, TF_BLACK, 62, 830)), P(WHITE))
    c.restore()


def ui(c, f):
    g = g_of(f); ok = g == F_OK; fN = f % N
    title(c)
    fail = F_CARD <= fN <= F_RW
    if not ok:
        sub = "COMMENT YOUR ms" if fail else "COSMO IS DROPPING THE REAL MOON"
        shadow_text(c, sub, W / 2, 280, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    else:
        shadow_text(c, "SHARE THIS WITH A FRIEND · BET THEY MISS", W / 2, 280, font(TF_XB, 40), WHITE, 1, track=1)
    display(c, f)
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if fail:
        share_banner(c, back_out(cl((fN - F_CARD + 1) / 4)))
    if F_POP <= g < F_POP + 9 and not rewinding(f):
        k = back_out(cl((g - F_POP + 1) / 3), 2.4)
        c.save(); c.translate(CX * 8 - 80, 800); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "CRASH!", 0, 50, font(TF_BLACK, 180), "#FFE066", 1)
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    g = g_of(f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_OK:
        amp = 5 * (g / F_OK) ** 3
    elif F_OK < g < F_POP:
        amp = 5 + 2 * (g - F_OK)
    elif F_POP <= g <= F_POP + 9:
        amp = 30 * (1 - (g - F_POP) / 10)
    elif F_POP + 21 <= g <= F_POP + 24:
        amp = 10 * (1 - (g - F_POP - 21) / 4)
    if rewinding(f):
        amp = 0
    sx_, sy_ = amp * (1 if g % 2 else -1), amp * 0.6 * (1 if g % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        c.scale(1.03, 1.03)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0, skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if g == F_POP and not rewinding(f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFFFFF", 0.35))
    ui(c, f)


def noise(A, t, dur, g, tau):
    m = (A.t >= t) & (A.t < t + dur)
    A.out[m] += A.rng.normal(0, 1, m.sum()) * g * np.exp(-(A.t[m] - t) / tau)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.06)
    prev = None
    for i in range(N):
        g = g_of(i); t = i / FPS
        rw = prev is not None and g < prev
        if not rw:
            if g < F_OK and g % 8 == 4:                        # clock: tick, tock, louder towards midnight
                k = g / F_OK
                A.tick(t, 0.16 + 0.20 * k, 2300 if (g // 8) % 2 else 1700)
                A.thump(t, 0.16 + 0.22 * k, 90 + 40 * k, dec=0.09)
            if 14 <= g < F_OK and g % 5 == 0:
                A.beep(t, 260 + 6 * g, 0.03, g=0.035)          # rope creak
            if g == F_OK:
                for fr, ga in ((1046.5, .30), (1318.5, .24), (1568, .22), (2093, .16)):
                    A.chime(t, fr, g=ga, dec=0.45)
            if g == F_OK + 1:
                A.sweep(t, t + 0.2, 500, 1500, g=0.12)         # Cosmo gets yanked
            if g == F_POP:
                A.thump(t, 1.0, 42, dec=0.55); noise(A, t, 0.35, 0.5, 0.07)
                for k in range(5):
                    A.chime(t + 0.03 * k, 1500 + 420 * k, g=0.07, dec=0.18)
            if g == F_POP + 4:
                A.sweep(t, t + 0.33, 1500, 280, g=0.13)        # falling whistle
            if g == F_POP + 9:
                A.thump(t, 0.5, 60, dec=0.2); noise(A, t, 0.12, 0.15, 0.03)
            if g == F_POP + 15:
                A.thump(t, 0.5, 105, dec=0.10); A.sweep(t, t + 0.14, 320, 150, g=0.15)
            if g == F_POP + 21:
                A.thump(t, 0.5, 130, dec=0.08); A.beep(t + 0.03, 196, 0.16, g=0.16); A.beep(t + 0.22, 147, 0.30, g=0.18)   # wrong-year buzzer
        prev = g
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


assert [f for f in range(N) if g_of(f) == F_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
