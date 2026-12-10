"""Pause challenge v3 — true pixel art (135x240 grid, x8) + crisp UI.
0 ms (one frame) = jackpot frame: shield up, YOU SAVED EARTH."""
import math, random, sys
import numpy as np
import skia
from flatkit import *

LW, LH, S = 135, 240, 8
F_IMP, F_RW, N = 30, 62, 80
DUR = N / FPS

C = {k: np.array([int(v[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for k, v in {
    'k': "#140F2E", 'w': "#F4F6FF", 's': "#A9B1D6", 'S': "#6E77A8", 'o': "#C3C8D6", 'd': "#8C92A8", 'D': "#55597A",
    'c': "#F7F8FD", 'p': "#FF8FA3", 'g': "#E3F4FF", 'G': "#1E1F55", 'H': "#2A2C6E", 'R': "#6F7FD6", 'm': "#7EF0C8", 'M': "#2FB58A",
    'r': "#FF4E4E", 'y': "#FFE066", 'Y': "#FFB627", 'e': "#140F2E", 'q': "#9AE6FF", 'Q': "#4CC3FF",
}.items()}

# ---------------------------------------------------------------- cat sprite (procedural pixel art)

FACE_L = [
    "...k.......",
    "..kok......",
    "..kopk...kk",
    "..koppkkkoo",
    "..koppooooo",
    ".koooooodod",
    ".koooooodod",
    "koooooooooo",
    "koooweeoooo",
    "koooeeeoooo",
    "kdooeeeoooo",
    "koppooooccp",
    "koooooockck",
    ".kooooocckc",
    ".kooooocccc",
    "..koooooooo",
    "....kkkkkkk",
]
FW = 22


def face(expr):
    g = np.array([list(r + r[::-1]) for r in FACE_L], dtype='<U1')
    def setp(r, c_, k):
        g[r, c_] = k; g[r, FW - 1 - c_] = k
    if expr in ("worry", "shock", "hero"):
        setp(12, 10, 'c'); setp(12, 8, 'c'); setp(13, 9, 'c')
    if expr == "worry":
        setp(7, 4, 'D'); setp(6, 5, 'D'); setp(6, 6, 'D')
        setp(13, 10, 'k')
    elif expr == "shock":
        for r in (8, 9, 10):
            for c_ in (4, 5, 6): setp(r, c_, 'w')
        setp(9, 5, 'e')
        setp(13, 10, 'D'); setp(14, 10, 'D')
    elif expr == "hero":
        for r in (8, 9, 10):
            for c_ in (4, 5, 6): setp(r, c_, 'o')
        setp(9, 4, 'e'); setp(8, 5, 'e'); setp(9, 6, 'e')
        setp(13, 9, 'D'); setp(13, 10, 'D'); setp(14, 10, 'p')
    return g

def cat_sprite(expr="calm"):
    Wd, Ht = 36, 50
    g = np.full((Ht, Wd), '.', dtype='<U1')

    def put(x, y, k):
        if 0 <= x < Wd and 0 <= y < Ht: g[y, x] = k

    def disk(cx, cy, r, k, rr2=None):
        for y in range(Ht):
            for x in range(Wd):
                d2 = (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2
                if d2 <= r * r and (rr2 is None or d2 >= rr2 * rr2): g[y, x] = k

    def ell(cx, cy, rx, ry, k):
        for y in range(Ht):
            for x in range(Wd):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1: g[y, x] = k

    def rect(x0, y0, x1, y1, k):
        g[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = k

    hx, hy = 19, 17
    # tail (behind)
    for (x, y) in [(10, 41), (9, 41), (8, 40), (7, 40), (6, 39), (5, 38), (5, 37), (4, 36), (4, 35), (4, 34), (5, 33), (5, 32)]:
        rect(x, y, x + 1, y + 1, 'o')
    rect(5, 31, 6, 32, 'c'); put(6, 39, 'd'); put(4, 35, 'd')
    # body
    arms_up = expr in ("shock",)
    hero = expr == "hero"
    rect(12, 31, 26, 42, 'w'); rect(25, 32, 26, 42, 's'); rect(12, 42, 26, 42, 's')
    rect(15, 34, 22, 38, 'm'); rect(15, 38, 22, 38, 'M'); put(17, 36, 'r'); put(20, 36, 'e')
    rect(10, 30, 28, 31, 's')                                   # collar
    # arms
    if arms_up:
        rect(8, 22, 11, 31, 'w'); rect(8, 20, 11, 22, 'c')
        rect(27, 22, 30, 31, 'w'); rect(27, 20, 30, 22, 'c'); rect(30, 22, 30, 31, 's')
    elif hero:
        rect(8, 32, 11, 38, 'w'); rect(8, 39, 11, 40, 'c')
        rect(27, 14, 30, 31, 'w'); rect(27, 11, 30, 14, 'c'); rect(30, 14, 30, 31, 's')
    else:
        rect(8, 32, 11, 38, 'w'); rect(8, 39, 11, 40, 'c')
        rect(27, 32, 30, 38, 'w'); rect(30, 32, 30, 38, 's'); rect(27, 39, 30, 40, 'c')
    # legs
    rect(13, 43, 17, 46, 'w'); rect(21, 43, 25, 46, 'w'); rect(13, 46, 17, 47, 'S'); rect(21, 46, 25, 47, 'S')
    # helmet glass
    disk(hx, hy, 14.2, 'G')
    # suit shoulders inside the helmet so the head sits on a body
    for y in range(hy + 8, hy + 14):
        for x in range(hx - 12, hx + 12):
            if (x + 0.5 - hx) ** 2 + (y + 0.5 - hy) ** 2 <= 14.4 ** 2:
                g[y, x] = 's' if y < hy + 10 else 'w'
    fc = face(expr)
    fy, fx = hy - 7, hx - 11
    m_ = fc != '.'
    g[fy:fy + fc.shape[0], fx:fx + FW][m_] = fc[m_]
    if expr == "worry":
        put(hx + 11, hy - 2, 'q'); put(hx + 11, hy - 1, 'q'); put(hx + 12, hy - 1, 'Q'); put(hx + 11, hy, 'Q')
    # glass reflections over the face, inner rim
    disk(hx, hy, 14.2, 'R', rr2=13.4) if False else None
    for (x, y) in [(hx - 11, hy - 1), (hx - 11, hy - 2), (hx - 11, hy - 3), (hx - 10, hy - 5), (hx - 10, hy - 6),
                   (hx - 9, hy - 7), (hx - 8, hy - 8), (hx - 7, hy - 9), (hx - 6, hy - 10), (hx - 5, hy - 11)]:
        put(x, y, 'g')
    for (x, y) in [(hx - 8, hy - 5), (hx - 7, hy - 6), (hx - 6, hy - 7)]:
        put(x, y, 'g')
    for (x, y) in [(hx + 10, hy + 4), (hx + 10, hy + 5), (hx + 9, hy + 7)]:
        put(x, y, 'R')
    # helmet ring + highlight
    disk(hx, hy, 15.2, 'w', rr2=14.2)
    for (x, y) in [(hx - 10, hy - 6), (hx - 11, hy - 4), (hx - 11, hy - 3), (hx - 9, hy - 8), (hx - 8, hy - 9), (hx - 6, hy - 10)]:
        put(x, y, 'g')
    put(hx + 9, hy - 9, 'g')
    # antenna
    for y in range(0, 3):
        put(hx + 9, y + 1, 's')
    rect(hx + 8, 0, hx + 10, 1, 'r') if True else None
    # auto outline
    m = g != '.'
    pad = np.pad(m, 1)
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    g[(~m) & nb] = 'k'
    return g


SPR = {e: cat_sprite(e) for e in ("calm", "worry", "shock", "hero")}


def blit(img, spr, x0, y0):
    for k, colr in C.items():
        ys, xs = np.nonzero(spr == k)
        ys, xs = ys + y0, xs + x0
        ok = (ys >= 0) & (ys < LH) & (xs >= 0) & (xs < LW)
        img[ys[ok], xs[ok]] = colr


# ---------------------------------------------------------------- procedural pixel spheres
EX, EY, ER = 80, 150, 44
_yy, _xx = np.mgrid[0:LH, 0:LW]
LIGHT = np.array([0.62, -0.55, 0.56]); LIGHT /= np.linalg.norm(LIGHT)
EPAL = {'ocean': ["#0E2466", "#1A44B8", "#2E6FEA", "#5FA0FF"], 'land': ["#0F3D2A", "#1F7A47", "#36B35E", "#7BE07A"],
        'cloud': ["#5B6094", "#B9C0E0", "#F4F6FF", "#FFFFFF"]}
EPAL = {k: [np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for h in v] for k, v in EPAL.items()}


def sphere_px(img, cx, cy, r, rot, kind, hot=0.0, hx=0, hy=0):
    dx = (_xx + 0.5 - cx) / r; dy = (_yy + 0.5 - cy) / r
    d2 = dx * dx + dy * dy
    inside = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    b = dx * LIGHT[0] + dy * LIGHT[1] + nz * LIGHT[2]
    band = np.where(b > 0.62, 3, np.where(b > 0.28, 2, np.where(b > -0.05, 1, 0)))
    if kind == "earth":
        lon = np.arctan2(dx, nz) + rot; lat = np.arcsin(np.clip(dy, -1, 1))
        n = np.sin(lon * 2.1 + 1) * np.cos(lat * 3.1) + 0.6 * np.sin(lon * 4.7 + lat * 2.3) + 0.35 * np.cos(lon * 7.3 - lat * 5.1)
        land = n > 0.55
        cn = np.sin(lon * 3.3 + lat * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat)
        cloud = (cn > 1.15) & (np.abs(lat) < 1.2)
        for k in range(4):
            img[inside & (band == k) & ~land & ~cloud] = EPAL['ocean'][k]
            img[inside & (band == k) & land & ~cloud] = EPAL['land'][k]
            img[inside & (band == k) & cloud] = EPAL['cloud'][k]
        if hot > 0:
            dd = np.hypot(_xx - hx, _yy - hy)
            img[inside & (dd < 14 * hot)] = C['Y']; img[inside & (dd < 8 * hot)] = C['y']
        # atmosphere rim (lit side)
        rim = (d2 > 1) & (d2 <= ((r + 1.6) / r) ** 2) & (dx * LIGHT[0] + dy * LIGHT[1] > -0.3)
        img[rim] = np.array([140, 200, 255], np.uint8)
    else:  # asteroid
        lon = np.arctan2(dx, nz) + rot; lat = np.arcsin(np.clip(dy, -1, 1))
        cr = np.sin(lon * 5 + 1) * np.sin(lat * 5 + 2) > 0.55
        pal = [C['k'], np.array([92, 74, 62], np.uint8), np.array([140, 116, 96], np.uint8), np.array([188, 162, 134], np.uint8)]
        for k in range(4):
            img[inside & (band == k)] = pal[max(0, k - 1) if True else k] if False else pal[k]
        img[inside & cr & (band >= 1)] = pal[1]
        if hot > 0:
            front = inside & ((dx * hx + dy * hy) > 0.35)
            img[front] = C['Y']
        edge = (d2 > 1) & (d2 <= ((r + 1) / r) ** 2)
        img[edge] = C['k']


def disk_px(img, cx, cy, r, colr, ring=None):
    d = np.hypot(_xx + 0.5 - cx, _yy + 0.5 - cy)
    m = d <= r if ring is None else (d <= r) & (d > r - ring)
    img[m] = colr


def tri_px(img, p0, p1, p2, colr):
    (x0, y0), (x1, y1), (x2, y2) = p0, p1, p2
    xx, yy = _xx + 0.5, _yy + 0.5
    d1 = (xx - x1) * (y0 - y1) - (x0 - x1) * (yy - y1)
    d2 = (xx - x2) * (y1 - y2) - (x1 - x2) * (yy - y2)
    d3 = (xx - x0) * (y2 - y0) - (x2 - x0) * (yy - y0)
    neg = (d1 < 0) | (d2 < 0) | (d3 < 0); pos = (d1 > 0) | (d2 > 0) | (d3 > 0)
    img[~(neg & pos)] = colr


# ---------------------------------------------------------------- background (built once)
def make_bg():
    img = np.zeros((LH, LW, 3), np.uint8)
    bands = ["#0A0820", "#110D33", "#1A1446", "#241A5A", "#2F216E"]
    edges = [0, 60, 110, 160, 205, LH]
    for k in range(5):
        img[edges[k]:edges[k + 1]] = C['k'] * 0 + np.array([int(bands[k][i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
        if k > 0:   # checker transition rows
            y = edges[k]
            for dy in (0, 1):
                xs = np.arange((dy % 2), LW, 2)
                img[y + dy, xs] = np.array([int(bands[k - 1][i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
    rnd = random.Random(3)
    for _ in range(70):
        x, y = rnd.randrange(LW), rnd.randrange(LH)
        img[y, x] = (200, 205, 240) if rnd.random() < 0.6 else (120, 125, 180)
    return img


BG = make_bg()
_r = random.Random(8)
TWINK = [(_r.randrange(4, LW - 4), _r.randrange(55, 140), _r.random()) for _ in range(9)]
DEB = [(_r.uniform(-math.pi * 0.95, -0.05), _r.uniform(14, 40), _r.choice('yYor')) for _ in range(24)]
CONF = [(_r.randrange(LW), _r.randrange(50, 200), _r.choice('ymqpr')) for _ in range(60)]
HIT_A = math.radians(-62)
HIT = (EX + ER * math.cos(HIT_A), EY + ER * math.sin(HIT_A))
A0 = (126, 66)


def prog(f):
    u = cl(f / F_IMP)
    return 0.35 * u + 0.65 * u ** 2.2


def ms_of(f):
    if f <= F_RW:
        return round((f - F_IMP) * 1000 / FPS)
    v0 = (F_RW - F_IMP) * 1000 / FPS; v1 = (-1 - F_IMP) * 1000 / FPS
    return round(lerp(v0, v1, sss((f - F_RW) / (N - 1 - F_RW))))


def scene(f, t):
    img = BG.copy()
    for (x, y, ph) in TWINK:
        if math.sin(t * 6 + ph * 20) > 0.2:
            img[y, x] = (255, 255, 255); img[y - 1, x] = img[y + 1, x] = img[y, x - 1] = img[y, x + 1] = (170, 175, 230)
    jackpot = f == F_IMP
    after = f > F_IMP
    u = (f - F_IMP) / FPS
    rw = cl((f - F_RW) / (N - 1 - F_RW))
    sh = 0
    if after and u < 0.6:
        sh = int(round(3 * (1 - u / 0.6))) * (1 if f % 2 else -1)
    elif F_IMP - 8 < f < F_IMP:
        sh = 1 if f % 2 else -1
    ex = EX + sh
    dxv, dyv = HIT[0] - A0[0], HIT[1] - A0[1]
    L = math.hypot(dxv, dyv); dxv /= L; dyv /= L
    hot = 0.0
    if after:
        hot = (1 - rw) * (1 - 0.5 * cl(u / 1.2))
    sphere_px(img, ex, EY, ER, t * 0.25, "earth", hot=hot, hx=HIT[0] + sh, hy=HIT[1])
    if jackpot:   # SHIELD: pixel dome + sparkle burst
        disk_px(img, ex, EY, ER + 7, C['Q'], ring=2)
        disk_px(img, ex, EY, ER + 9, C['q'], ring=1)
        d = np.hypot(_xx + 0.5 - ex, _yy + 0.5 - EY)
        dome = (d <= ER + 5) & (d > ER + 1) & (((_xx + _yy) % 3) == 0)
        img[dome] = C['q']
    # asteroid
    if not after:
        p = prog(f)
        ax, ay = lerp(A0[0], HIT[0] - dxv * 9, p), lerp(A0[1], HIT[1] - dyv * 9, p)
        r = lerp(6, 8, p)
        if jackpot:
            ax, ay = HIT[0] - dxv * 14, HIT[1] - dyv * 14
        trail = 6 + 26 * p
        px_, py_ = -dyv, dxv
        if not jackpot:
            tri_px(img, (ax + px_ * r, ay + py_ * r), (ax - px_ * r, ay - py_ * r), (ax - dxv * trail, ay - dyv * trail), C['r'])
            tri_px(img, (ax + px_ * r * 0.7, ay + py_ * r * 0.7), (ax - px_ * r * 0.7, ay - py_ * r * 0.7), (ax - dxv * trail * 0.7, ay - dyv * trail * 0.7), C['Y'])
            tri_px(img, (ax + px_ * r * 0.4, ay + py_ * r * 0.4), (ax - px_ * r * 0.4, ay - py_ * r * 0.4), (ax - dxv * trail * 0.4, ay - dyv * trail * 0.4), C['y'])
        sphere_px(img, ax, ay, r, f * 0.4, "rock", hot=cl(p * 1.4) if not jackpot else 0, hx=dxv, hy=dyv)
        if jackpot:   # bonk sparks
            for k in range(8):
                a = k * math.pi / 4
                for s_ in range(3, 7):
                    x, y = int(ax + dxv * 7 + math.cos(a) * s_), int(ay + dyv * 7 + math.sin(a) * s_)
                    if 0 <= x < LW and 0 <= y < LH: img[y, x] = C['y']
    else:
        hx, hy = HIT[0] + sh, HIT[1]
        fade = 1 - rw
        if fade > 0:
            k = eout(cl(u / 0.4))
            if u < 0.35:
                disk_px(img, hx, hy, 4 + 22 * k, C['y']); disk_px(img, hx, hy, 2 + 12 * k, C['w'])
            for j in range(2):
                uu = cl((u - 0.06 * j) / 0.7)
                if 0 < uu < 1:
                    disk_px(img, hx, hy, 6 + (28 + 14 * j) * eout(uu), C['Y'] if j else C['y'], ring=2 if uu < 0.6 else 1)
            for (ang, sp, ck) in DEB:
                if u < 0.8:
                    d = sp * eout(cl(u / 0.7))
                    x, y = int(hx + math.cos(ang) * d), int(hy + math.sin(ang) * d)
                    if 0 <= x < LW - 1 and 0 <= y < LH - 1: img[y:y + 2, x:x + 2] = C[ck]
            for j in range(6):   # smoke puffs
                ang = -math.pi / 2 + (j - 2.5) * 0.45
                d = 4 + 10 * eout(cl(u / 0.5))
                rr = (3 + j % 3) * (0.6 + 0.5 * eout(cl(u / 0.5))) * (1 if u < 1.2 else max(0.0, 1 - (u - 1.2) / 0.6))
                if rr > 0.6:
                    cx, cy = hx + math.cos(ang) * d, hy + math.sin(ang) * d - u * 3
                    disk_px(img, cx, cy, rr + 1, C['k']); disk_px(img, cx, cy, rr, C['s'] if u > 0.4 else C['Y'])
                    disk_px(img, cx - rr * 0.3, cy - rr * 0.3, rr * 0.5, C['w'] if u > 0.4 else C['y'])
        if rw > 0:
            if rw > 0.5:
                sphere_px(img, A0[0], A0[1], 6, f * 0.4, "rock")
    # cat
    if jackpot:
        expr = "hero"
    elif F_IMP - 4 <= f <= F_RW + 6 and f != F_IMP:
        expr = "shock"
    else:
        expr = "worry" if f > 10 else "calm"
    bob = int(round(1.5 * math.sin(t * 5)))
    lift = -3 if (after and u < 0.3) else 0
    blit(img, SPR[expr], 3, 64 + bob + lift)
    if jackpot:
        for (x, y, ck) in CONF:
            img[y:y + 2, x:x + 1] = C[ck]
        for (x, y) in [(2, 62), (36, 60), (40, 92), (1, 100)]:
            img[y, x - 2:x + 3] = C['y']; img[y - 2:y + 3, x] = C['y']
    return img


# ---------------------------------------------------------------- crisp UI
def ui(c, f):
    ms = ms_of(f)
    perfect = ms == 0
    if perfect: status, sc = "PERFECT!", MINT
    elif abs(ms) <= 100: status, sc = "SO CLOSE!", GOLD
    elif ms < 0: status, sc = "TOO EARLY", RED
    else: status, sc = "TOO LATE", RED
    shadow_text(c, "PAUSE BEFORE IT HITS EARTH!", W / 2, 318, font(TF_BLACK, fit_size("PAUSE BEFORE IT HITS EARTH!", TF_BLACK, 66, 980)), WHITE, 1)
    shadow_text(c, "Can you stop at exactly 0 ms?", W / 2, 372, font(TF_BOLD, 38), GOLD, 1)
    l, tp, r, b = 70, 1330, 1010, 1550
    if perfect:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.6, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9))
    rrect(c, l, tp, r, b, 30, P(MINT if perfect else "#43308A", stroke=5 if perfect else 4))
    draw_text(c, "TIME TO IMPACT", l + 40, tp + 50, font(TF_SEMI, 27), P("#9AA0C8"), align="l", track=3)
    draw_text(c, status, l + 40, tp + 122, font(TF_BLACK, 66), P(sc), align="l")
    num = (f"+{ms:,}" if ms > 0 else f"{ms:,}").replace("-", "−") + " ms"
    draw_text(c, num, r - 40, tp + 124, font(TF_NUM, 78), P(sc), align="r")
    bx0, bx1, by = l + 40, r - 40, tp + 168
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, bx1, by + 11), 11, 11),
                lin_grad(bx0, 0, bx1, 0, ["#FF4E4E", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF4E4E"]))
    cx = (bx0 + bx1) / 2
    c.drawLine(cx, by - 22, cx, by + 22, P(WHITE, stroke=5))
    mx = lerp(bx0, bx1, cl((ms + 1000) / 2000))
    c.drawCircle(mx, by, 21, P(WHITE)); c.drawCircle(mx, by, 21, P("#0A0820", stroke=6))
    fs = font(TF_SEMI, 22)
    draw_text(c, "−1000", bx0, by + 44, fs, P("#9AA0C8"), align="l")
    draw_text(c, "0 ms", cx, by + 44, fs, P(MINT))
    draw_text(c, "+1000", bx1, by + 44, fs, P("#9AA0C8"), align="r")
    draw_text(c, "@thespacecut  ·  0 ms challenge", W / 2, 1600, font(TF_SEMI, 24), P("#9AA0C8"), track=1)
    if perfect:   # jackpot banner
        rrect(c, 90, 980, 990, 1200, 34, P("#0A0820", 0.82))
        rrect(c, 90, 980, 990, 1200, 34, P(GOLD, stroke=6))
        f1 = font(TF_BLACK, fit_size("YOU SAVED EARTH!", TF_BLACK, 104, 860))
        draw_text(c, "YOU SAVED EARTH!", W / 2, 1100, f1, P("#05071A", 0.7, blur=8))
        draw_text(c, "YOU SAVED EARTH!", W / 2, 1094, f1, P(GOLD))
        draw_text(c, "Screenshot this & comment \"0 ms\"", W / 2, 1160, font(TF_BOLD, 40), P(WHITE))


def render(c, t):
    f = int(round(t * FPS))
    img = scene(f, t)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    if F_IMP < f < F_IMP + 6:
        c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, 0.55 * (1 - (f - F_IMP - 1) / 5)))
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    for k in range(0, F_IMP, 3):
        A.tick(k / FPS, g=0.10 + 0.12 * k / F_IMP, f=2400)
    A.whoosh(0.0, F_IMP / FPS + 0.03, g=0.35, lo=300, hi=4000)
    A.chime(F_IMP / FPS, 1318.5, g=0.12, dec=0.25)          # tiny 'ding' exactly on the 0 ms frame
    A.thump(F_IMP / FPS + 1 / FPS, 1.0, 40, dec=0.6)
    A.rumble(F_IMP / FPS, F_IMP / FPS + 1.0, g=0.45, env=lambda u: (1 - u) ** 2)
    A.sweep(F_RW / FPS, DUR, 2000, 600, g=0.07, saw=True)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
