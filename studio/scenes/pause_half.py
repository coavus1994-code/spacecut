"""Pause challenge #15 — a greedy black hole eats Earth like a cookie. Pause when EXACTLY half of Earth (by volume) is left.
Earth loses 1 % of its volume per frame (95 % -> 50 % at frame 45 = 1.5 s), so 50 % is ONE frame. Every other frame shows
your score: "N% OFF - N x 33 ms". Miss it -> the rest is gulped down whole, then Cosmo, then BURP, then it all rewinds.
Finer pixel grid than the older episodes (180x320 x6). The cut plane x0 is solved from the sphere-volume formula, so the
picture and the number always agree. Fiction: the black hole's face; layers are to scale (core radii 1,221 / 3,480 km of 6,371).
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, os, random, sys
import numpy as np
import skia
from PIL import Image
from flatkit import *
import pause_px as PX
from pause_bh import kick

LW, LH, S = 180, 320, 6
V0, V_OK = 95, 50
F_OK = V0 - V_OK              # 45 -> 1.50 s
F_GULP = 57                   # the rest goes down in one gulp
F_SUCK, F_GONE = 64, 71       # Cosmo follows
F_CARD = 70
F_BURP = 83
F_RW = 100
N = 113
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
ECX, ECY, ER = 64, 152, 54
FACE = 0.30                   # foreshortening of the cut face
_yy, _xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
_yy += 0.5; _xx += 0.5
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - 0.47
DITH = np.tile(BAYER, (LH // 4 + 1, LW // 4 + 1))[:LH, :LW]


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


C = {k: v.astype(np.float32) for k, v in PX.C.items()}


def g_of(f):
    f = f % N
    if f <= F_RW:
        return f
    if f >= N - 3:
        return 0
    g = int(round(F_RW * (1 - ss((f - F_RW) / (N - 3 - F_RW)))))
    return F_OK - 5 if F_OK - 5 < g <= F_OK + 4 else g


def rewinding(f):
    return f % N > F_RW and g_of(f) > 0


def val(g):
    if g < F_GULP:
        return V0 - g
    return [28, 17, 7, 0][min(3, g - F_GULP)]


def cut_of(v):
    """x0 (in Earth radii) of the plane that leaves v % of the sphere's volume on its left"""
    a, b = -1.0, 1.0
    for _ in range(40):
        m = (a + b) / 2
        if (2 + 3 * m - m ** 3) / 4 < v / 100:
            a = m
        else:
            b = m
    return (a + b) / 2


CUT = {g: cut_of(val(g)) for g in range(0, F_GULP)}
CUT[F_OK] = 0.0

# ---------------------------------------------------------------- textures
_im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "earth_2k.jpg")).convert("RGB")
_a = np.asarray(_im.resize((720, 360), Image.BOX)).astype(np.float32)
LAND = ~((_a[..., 2] > _a[..., 0] * 1.25) & (_a[..., 2] > _a[..., 1] * 1.02) & (_a[..., 0] < 110))
DRY = LAND & (_a[..., 0] > _a[..., 2] * 1.45) & (_a[..., 0] > 105)
ICE = LAND & (_a.min(-1) > 170)
OC = [hexa(h) for h in ("#0B1C5E", "#143A9E", "#1F5FDB", "#3F8CFF", "#86BEFF")]
LA = [hexa(h) for h in ("#0C3A2B", "#14663E", "#27994F", "#4FC766", "#A5EC7E")]
DR = [hexa(h) for h in ("#5B3A22", "#8F6130", "#C48E45", "#E8BD68", "#FBE3A0")]
CLD = [hexa(h) for h in ("#5B6AA8", "#93A5D8", "#CBD8F7", "#F2F6FF", "#FFFFFF")]


def make_bg():
    img = np.zeros((LH, LW, 3), np.float32)
    pal = [hexa(h) for h in ("#070516", "#0D0926", "#150F39", "#20164E", "#2D1E66", "#3C2680")]
    n = 0.5 * np.sin(_xx * 0.031 + _yy * 0.017 + 1.0) + 0.35 * np.sin(_xx * 0.052 - _yy * 0.041 + 2.2) + 0.25 * np.sin(_xx * 0.09 + _yy * 0.075)
    q = _yy / LH * 2.4 + 0.9 * n + 1.3 + DITH * 0.9
    qi = np.clip(q.astype(int), 0, 5)
    for k in range(6):
        img[qi == k] = pal[k]
    r = random.Random(4)
    for _ in range(170):
        x, y = r.randrange(LW), r.randrange(LH)
        img[y, x] = hexa(r.choice(("#5A5F9A", "#8F96CF", "#C9D0FF", "#FFE9C2")))
    for _ in range(12):
        x, y = r.randrange(3, LW - 3), r.randrange(50, LH - 90)
        img[y, x - 1:x + 2] = hexa("#8F96CF"); img[y - 1:y + 2, x] = hexa("#8F96CF"); img[y, x] = 255
    return img


BG = make_bg()
_r = random.Random(11)
CR = [(_r.random(), _r.uniform(-0.8, 0.8), _r.uniform(-1, 1), _r.uniform(0.8, 1.25), _r.randrange(15), _r.choice("ollyOOLw"), _r.random()) for _ in range(70)]
CONF = [(_r.randrange(2, LW - 3), _r.randrange(56, 216), _r.choice("ympqrQ"), _r.randrange(2, 4)) for _ in range(120)]
STREAK = [(_r.uniform(0, TAU), _r.uniform(48, 135), _r.randrange(24)) for _ in range(34)]


# ---------------------------------------------------------------- Cosmo (bigger expressions than the older episodes)
def _faces():
    base = PX.face

    def f2(expr):
        if expr == "scream":
            g = base("worry")
            def setp(r, c_, k):
                g[r, c_] = k; g[r, PX.FW - 1 - c_] = k
            for r in (7, 8, 9, 10):
                for c_ in (3, 4, 5, 6):
                    setp(r, c_, 'w')
            setp(9, 5, 'e'); setp(6, 3, 'D'); setp(5, 4, 'D'); setp(5, 5, 'D')
            for r in (12, 13, 14, 15):
                for c_ in (8, 9, 10):
                    setp(r, c_, 'k')
            setp(14, 10, 'p'); setp(15, 9, 'p'); setp(15, 10, 'p'); setp(11, 10, 'p')
            return g
        if expr == "blank":
            g = base("calm")
            def setp(r, c_, k):
                g[r, c_] = k; g[r, PX.FW - 1 - c_] = k
            for r in (8, 9, 10):
                for c_ in (4, 5, 6):
                    setp(r, c_, 'w')
            setp(9, 5, 'e'); setp(13, 10, 'k'); setp(13, 9, 'k')
            return g
        return base(expr)
    PX.face = f2
    out = {}
    for e in ("calm", "worry", "shock", "hero"):
        out[e] = PX.cat_sprite(e)
    PX.face = lambda e: f2("scream")
    out["scream"] = PX.cat_sprite("shock")
    PX.face = lambda e: f2("blank")
    out["blank"] = PX.cat_sprite("calm")
    PX.face = base
    return out


RAW = _faces()


def spr(e, f=0, kicking=False):
    g = kick(RAW[e], f) if kicking else RAW[e]
    rgb = np.zeros((*g.shape, 3), np.float32)
    for k, colr in C.items():
        rgb[g == k] = colr
    return rgb, g != '.'


def stamp(img, sp, cx, cy, rot=0.0, sx=1.0, sy=1.0, dim=1.0, outline=True):
    rgb, m = sp
    h, w = m.shape
    if sx < 0.05 or sy < 0.05:
        return
    c_, s_ = math.cos(rot), math.sin(rot)
    X, Y = _xx - cx, _yy - cy
    u = np.floor((X * c_ + Y * s_) / sx + w / 2).astype(int)
    v = np.floor((-X * s_ + Y * c_) / sy + h / 2).astype(int)
    ok = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    hit = np.zeros_like(ok)
    hit[ok] = m[v[ok], u[ok]]
    if outline:
        p = np.pad(hit, 1)
        img[(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~hit] = C['k']
    img[hit] = rgb[v[hit], u[hit]] * dim


def disc(img, cx, cy, rx, ry, colr, rot=0.0):
    X, Y = _xx - cx, _yy - cy
    if rot:
        X, Y = X * math.cos(rot) + Y * math.sin(rot), -X * math.sin(rot) + Y * math.cos(rot)
    m = (X / rx) ** 2 + (Y / ry) ** 2 <= 1
    img[m] = colr
    return m


# ---------------------------------------------------------------- Earth, cut open
def ramp(img, m, b, pal):
    q = np.clip((b * 5 + DITH * 0.85).astype(int), 0, 4)
    for k in range(5):
        img[m & (q == k)] = pal[k]


def earth(img, g, x0, cx, cy, r, jack=False):
    dx, dy = (_xx - cx) / r, (_yy - cy) / r
    d2 = dx * dx + dy * dy
    rf2 = max(0.0, 1 - x0 * x0)
    rag = 0 if jack else 0.05 * np.abs(np.sin(dy * 8.5 + 0.35 * (g // 6))) - 0.02     # tooth marks on the rim
    fu = (dx - x0) / FACE
    face = fu * fu + dy * dy <= rf2 * (1 if jack else (1 - 0.06 * np.abs(np.sin(np.arctan2(dy, fu) * 7 + g // 6))))
    body = (d2 <= 1) & (dx <= x0 - rag) & ~face
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(dy, -1, 1)); lon = np.arctan2(dx, nz) + math.radians(28) + 0.006 * g
    j = np.clip(((lat / math.pi + 0.5) * 360).astype(int), 0, 359); i = ((lon / TAU + 0.5) * 720).astype(int) % 720
    b = np.clip(0.12 + 0.95 * (dx * -0.50 + dy * -0.52 + nz * 0.70), 0, 0.999)
    ramp(img, body, b, OC)
    ramp(img, body & LAND[j, i], b, LA)
    ramp(img, body & DRY[j, i], b, DR)
    cn = np.sin(lon * 3.3 + lat * 6 + 2 + 0.01 * g) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat) + 0.4 * np.sin(lon * 13 + lat * 9)
    ramp(img, body & ((cn > 1.35) | ICE[j, i] | (np.abs(lat) > 1.30)), np.clip(b + 0.15, 0, 0.999), CLD)
    # the exposed inside: spherical shells seen on the cut plane
    rad = np.sqrt(x0 * x0 + fu * fu + dy * dy)
    lit = 0.10 * (dy * -1) + DITH * 0.05 + (0.05 if jack else 0.02 * np.sin(np.arctan2(dy, fu) * 9 + g // 6))
    q = rad - lit * 0.6
    lay = [(9, "#8A2A1E"), (0.90, "#B93A22"), (0.78, "#D9532A"), (0.66, "#F07A2E"), (0.555, "#FFA531"), (0.44, "#FFC542"),
           (0.32, "#FFE066"), (0.20, "#FFF6C4"), (0.11, "#FFFFFF")]
    for t, h in lay:
        img[face & (q < t)] = hexa(h)
    img[face & (np.abs(rad - 0.555) < 0.012)] = hexa("#FFE9A0")
    img[face & (rad > 0.965)] = hexa("#5B2A1E")
    whole = body | face
    p = np.pad(whole, 1)
    er = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    edge = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~whole
    out = np.sqrt(d2)
    img[edge] = hexa("#7CC4FF") if not jack else C['Y']
    img[edge & (dx > x0 - 0.02)] = hexa("#FF7A2E") if not jack else C['Y']
    img[body & ~er & (dx < x0 - 0.04)] = hexa("#B9E2FF")
    if not jack:                                          # atmosphere halo, dithered
        halo = (out > 1.02) & (out < 1.10) & (dx < x0 - 0.08) & (DITH > 0.05)
        img[halo] = hexa("#3F7BE0")
    return whole


# ---------------------------------------------------------------- the black hole (a glutton)
def hole(img, g, bx, by, r, mood, opn=0.5, look=(-1, 0), inside=None):
    X, Y = _xx - bx, _yy - by
    rr, an = np.hypot(X, Y), np.arctan2(Y, X)
    # tilted accretion disk behind the body
    c_, s_ = math.cos(-0.32), math.sin(-0.32)
    u, v = X * c_ + Y * s_, (-X * s_ + Y * c_) / 0.27
    dr = np.hypot(u, v); da = np.arctan2(v, u)
    tex = 0.5 + 0.5 * np.sin(da * 3 - g * 0.55 + dr * 0.16) + DITH * 0.7
    for lo, hi, h1, h2 in ((1.42, 1.86, "#7A1F6B", "#B5316E"), (1.18, 1.62, "#D9482F", "#FF8A2E"), (1.0, 1.36, "#FFB627", "#FFE27A")):
        m = (dr > r * lo) & (dr < r * hi) & ((X > -r * 0.5) | (mood not in ("hungry", "stun")))   # never hides the cut face
        img[m & (tex < 0.55)] = hexa(h1); img[m & (tex >= 0.55)] = hexa(h2)
    # photon ring (bent light) + body
    wob = 0.6 * np.sin(an * 5 + g * 0.6)
    tw = np.sin(an * 2 - g * 0.5) + DITH
    m = rr < r + 7 + wob
    img[m & (tw > -0.2)] = hexa("#C8371F"); img[m & (tw <= -0.2)] = hexa("#8E1F5E")
    m = rr < r + 5 + wob * 0.6
    img[m] = hexa("#FF8A2E"); img[m & (tw > 0.3)] = hexa("#FFC24A")
    img[(rr < r + 2.6)] = hexa("#FFF1B8")
    body = rr < r + 1
    img[body] = hexa("#05030C")
    rim = body & (rr > r - 4) & (DITH > (r - 1.5 - rr) * -0.3 + 0.1)
    img[rim & (X + Y > 0)] = hexa("#2B1458")
    img[body & (rr > r * 0.72) & (Y > 0) & (DITH > 0.25)] = hexa("#160B30")
    if inside is not None:
        inside(img)
    k = r / 31
    ex1, ex2, ey = bx - 13 * k, bx + 7 * k, by - 14 * k
    W_, K_ = hexa("#FFFFFF"), hexa("#05030C")
    mx, my = bx - (20 if mood == "hungry" else 9) * k, by + (9 if mood == "hungry" else 10) * k
    if mood == "full":                                    # blissful closed eyes
        for ex in (ex1, ex2):
            a = (np.abs(np.hypot((_xx - ex) / 1.0, (_yy - ey - 3 * k)) - 6 * k) < 1.1) & (_yy < ey + 2 * k)
            img[a] = hexa("#FFE27A")
        a = (np.abs(np.hypot(_xx - mx, (_yy - my + 9 * k)) - 12 * k) < 1.3) & (_yy > my - 1 * k)
        img[a] = hexa("#FFE27A")
        for ex in (ex1 - 7 * k, ex2 + 8 * k):
            disc(img, ex, ey + 9 * k, 3.5 * k, 2 * k, hexa("#C2417A"))
        return mx, my
    ew = {"hungry": 7.5, "stun": 9.5, "gulp": 8.5, "burp": 7}[mood] * k
    for q_, ex in enumerate((ex1, ex2)):
        disc(img, ex, ey, ew + 1.4, ew + 1.4, hexa("#FF8A2E") if mood != "stun" else hexa("#9AE6FF"))
        disc(img, ex, ey, ew, ew, W_)
        pr = {"hungry": 3.4, "stun": 1.7, "gulp": 2.6, "burp": 3.0}[mood] * k
        px_, py_ = ex + look[0] * (ew - pr - 1.2), ey + look[1] * (ew - pr - 1.2)
        disc(img, px_, py_, pr, pr, K_)
        if mood != "stun":
            img[int(py_ - 1), int(px_ + 1)] = W_
        if mood in ("hungry", "gulp"):                    # angry lids slanting to the middle
            sl = 0.45 if q_ == 0 else -0.45
            lid = (np.hypot(_xx - ex, _yy - ey) <= ew + 1.6) & (_yy < ey - 2.6 * k + sl * (_xx - ex))
            img[lid] = K_
            br = (np.abs(_yy - (ey - 2.6 * k + sl * (_xx - ex))) < 1.2) & (np.abs(_xx - ex) < ew + 1.5)
            img[br] = hexa("#FF5A2E")
    if mood == "stun":                                    # cheated: tiny "o" mouth, big sweat drop
        disc(img, mx + 2, my + 3, 6.5, 5.5, hexa("#FFE27A")); disc(img, mx + 2, my + 3, 5.2, 4.2, hexa("#5A0F2E"))
        disc(img, bx + 22, by - 20, 3.4, 4.6, hexa("#4CC3FF")); disc(img, bx + 21, by - 19, 1.2, 1.8, W_)
        return mx, my
    mw, mh = (19 if mood == "hungry" else 17 if mood != "gulp" else 21) * k, (2.5 + 13 * opn) * k
    disc(img, mx, my, mw + 1.8, mh + 1.8, hexa("#FF8A2E"))
    mo = disc(img, mx, my, mw, mh, hexa("#3A0820"))
    sp = np.sin(np.arctan2(_yy - my, _xx - mx) * 2 + np.hypot((_xx - mx) / mw, (_yy - my) / max(mh, 1)) * 7 + g * 0.8)
    img[mo & (sp > 0.35)] = hexa("#7A1238")
    disc(img, mx + 1, my + 1, mw * 0.42, mh * 0.42, hexa("#05030C"))
    nt = 5
    for t in range(nt):                                   # teeth
        tx = mx - mw + (t + 0.5) * 2 * mw / nt
        e = math.sqrt(max(0.0, 1 - ((tx - mx) / mw) ** 2)) * mh
        L = min(6.5 * k, e * 0.95)
        hw = mw / nt
        up = (np.abs(_xx - tx) < hw * (1 - (_yy - (my - e)) / L)) & (_yy >= my - e - 1.5) & (_yy < my - e + L)
        lo = (np.abs(_xx - tx) < hw * (1 - ((my + e) - _yy) / L)) & (_yy <= my + e + 1.5) & (_yy > my + e - L)
        img[(up | lo)] = W_
        img[(up | lo) & (_xx > tx + hw * 0.35)] = hexa("#C9D0FF")
    return mx, my


def chomp(g):
    p = ((g + 1) % 6) / 6                               # frame 0 = jaws wide open on Earth, frame 2 = crunch
    return 0.12 + 0.95 * (0.5 + 0.5 * math.cos(TAU * p)), 0.5 - 0.5 * math.cos(TAU * p)     # mouth opening, lunge


def hole_pos(g):
    x0 = CUT[min(g, F_GULP - 1)]
    fr = FACE * math.sqrt(1 - x0 * x0)
    return ECX + ER * (x0 + fr) + 37, ECY - 2


# ---------------------------------------------------------------- the frame
def cat_foot(r=ER, a=-120):
    return ECX + r * math.cos(math.radians(a)), ECY + r * math.sin(math.radians(a))


def scene(g, f):
    img = BG.copy()
    jack = g == F_OK
    bx, by = hole_pos(g)
    if jack:
        an, rr = np.arctan2(_yy - ECY, _xx - ECX), np.hypot(_xx - ECX, _yy - ECY)
        w = np.floor((an / TAU + 0.5) * 32).astype(int) % 2 == 0
        img[w] = hexa("#6A32DB"); img[~w] = hexa("#3A1A8C")
        lim = 92 + DITH * 26
        img[w & (rr < lim)] = hexa("#FFB627"); img[~w & (rr < lim - 16)] = hexa("#FF7A3D")
        img[w & (rr < lim - 26)] = hexa("#FFE27A")
    else:
        for (a, d, off) in STREAK:                        # stars dragged into the hole
            q = ((g + off) % 24) / 24
            d_ = d * (1 - q) + r_hole(g) * q
            for s_ in range(5):
                aa = a + 1.5 * q + 0.03 * s_
                x, y = bx + (d_ + s_ * 1.6) * math.cos(aa), by + (d_ + s_ * 1.6) * math.sin(aa)
                if 0 <= x < LW and 50 <= y < 222:
                    img[int(y), int(x)] = hexa(("#FFFFFF", "#C9D0FF", "#8F96CF", "#5A5F9A", "#41407A")[s_])
    if g < F_GULP:
        x0 = CUT[g]
        # ghost of what is already eaten + the gold half line
        dd = np.hypot(_xx - ECX, _yy - ECY); an = np.arctan2(_yy - ECY, _xx - ECX)
        gh = (np.abs(dd - ER) < 0.8) & (_xx > ECX + x0 * ER) & (np.sin(an * 26) > 0)
        img[gh] = hexa("#8FA6FF") if not jack else hexa("#FFFFFF")
        opn, lun = chomp(g)
        late = g > F_OK
        earth(img, g, x0, ECX, ECY, ER, jack)
        if jack:
            hole(img, g, bx + 9, by, 31, "stun", look=(-0.3, 0.2))
        else:
            hole(img, g, bx - 9 * lun, by, 31 + (0.25 * (g - F_OK) if late else 0), "hungry", opn, look=(-0.9, 0.25))
        if not jack:
            ly = (np.abs(_xx - ECX) < 1.6) & (_yy > ECY - ER - 9) & (_yy < ECY + ER + 9) & ((_yy.astype(int) // 4) % 2 == 0)
            img[ly] = C['Y'] if not late else hexa("#FF7AE0")
            for (a, yy0, cv, sp, off, ck, jj) in CR:      # crumbs fly from the bite into the mouth
                age = (g + off) % 15
                b0 = g - age
                if b0 < 0:
                    b0 = 0
                xa = CUT[min(b0, F_GULP - 1)]
                rf = math.sqrt(1 - xa * xa)
                sxp, syp = ECX + ER * (xa + FACE * rf * 0.8 * a), ECY + ER * rf * yy0
                q = cl(age / 14 * sp)
                if q >= 1:
                    continue
                tx, ty = bx - 18 - 9 * lun, by + 9
                x = lerp(sxp, tx, q ** 1.4) + 8 * math.sin(math.pi * q) * a; y = lerp(syp, ty, q ** 1.2) + 16 * cv * math.sin(math.pi * q)
                sz = 3 if jj > 0.75 and q < 0.6 else (2 if q < 0.8 else 1)
                colr = {"o": "#F07A2E", "l": "#D9532A", "y": "#FFE066", "O": "#3F8CFF", "L": "#4FC766", "w": "#FFF6C4"}[ck]
                xi, yi = int(x), int(y)
                if 1 <= xi < LW - 4 and 50 <= yi < 222:
                    img[yi:yi + sz, xi:xi + sz] = hexa(colr)
        fx, fy = cat_foot()
        if jack:
            stamp(img, spr("hero"), fx - 2, fy - 24)
            for (x, y, ck, s_) in CONF:
                if math.hypot(x - ECX, y - ECY) > ER + 3 and math.hypot(x - bx - 7, y - by) > 40 and not (abs(x - fx + 2) < 20 and fy - 52 < y < fy + 2):
                    img[y:y + s_, x:x + s_ - 1] = C[ck]
        else:
            e = "shock" if g < 12 else "scream"
            jit = (1 if g % 2 else -1) if g >= 12 else 0
            hop = int(round(2 * lun)) if g else 0
            stamp(img, spr(e, g, g >= 12), fx - 2 + jit, fy - 24 - hop)
    else:
        u = g - F_GULP
        grow = ss(cl(u / 6))
        px_ = 5 * math.exp(-max(0, u - 5) / 5) * math.sin((u - 5) * 1.1) if u >= 5 else 0
        r = lerp(33, 45, grow) + px_
        hx, hy_ = lerp(bx, 100, grow), lerp(by, ECY + 6, grow)
        gone = g >= F_GONE

        def inside(im):                                   # Cosmo + a crumb of Earth float in its stomach
            if not gone:
                return
            v = g - F_GONE
            a = 0.12 * v
            disc(im, hx - 2, hy_ + 33 + 1.5 * math.sin(a), 6, 6, hexa("#1F5FDB")); disc(im, hx - 4, hy_ + 31 + 1.5 * math.sin(a), 2.6, 2.6, hexa("#4FC766"))
            stamp(im, spr("blank" if g < F_BURP else "scream"), hx + 17 + 2 * math.sin(a), hy_ + 17, rot=0.25 * math.sin(a), sx=0.72, sy=0.72, dim=0.92)
        sucking = F_SUCK - 2 <= g < F_GONE
        if u < 5:
            mood, o = "gulp", 1.25
        elif sucking:
            mood, o = "gulp", 1.1
        elif F_BURP <= g < F_BURP + 8:
            mood, o = "burp", 0.75 + 0.2 * math.sin(g * 2.4)
        else:
            mood, o = "full", 0
        mx, my = hole(img, g, hx, hy_, r, mood, o, look=(-0.6, -0.6) if sucking else (-0.9, 0.3), inside=inside)
        if u < 4:                                         # last chunk slides down whole
            q = [0.0, 0.35, 0.68, 0.9][u]
            earth(img, g, CUT[F_GULP - 1], lerp(ECX, mx, q), lerp(ECY, my, q), ER * (1 - 0.86 * q))
        fx, fy = cat_foot()
        cx, cy = fx - 2, fy - 24
        if g < F_SUCK:                                    # hangs in empty space, realises
            stamp(img, spr("blank"), cx, cy + (1 if g % 4 < 2 else 0))
        elif not gone:                                    # noodle
            q = cl((g - F_SUCK + 1) / (F_GONE - F_SUCK))
            e = q ** 1.6
            x, y = lerp(cx, mx, e), lerp(cy, my, e)
            rot = math.atan2(my - cy, mx - cx) - math.pi / 2
            stamp(img, spr("scream", g, True), x, y, rot=rot * min(1, q * 2), sx=1 - 0.75 * q, sy=1 + 0.9 * math.sin(math.pi * min(q, 0.85)) - 0.55 * q)
        if F_BURP <= g < F_BURP + 12:                     # burp cloud
            v = g - F_BURP
            for k_ in range(9):
                d = 6 + (3.2 + 0.7 * (k_ % 4)) * v
                a = math.pi + (k_ - 4) * 0.13
                sz = (2.2 + (k_ % 3)) * (1 + 0.10 * v) * (1 if v < 8 else 1 - (v - 8) / 4)
                if sz > 0.8:
                    disc(img, mx - 8 + d * math.cos(a), my + d * math.sin(a) * 0.9, sz + 1, sz + 1, hexa("#2A7A4A"))
                    disc(img, mx - 8 + d * math.cos(a), my + d * math.sin(a) * 0.9, sz, sz, hexa("#A5EC7E") if k_ % 2 else hexa("#D8F7A8"))
    return np.clip(img, 0, 255).astype(np.uint8)


def r_hole(g):
    return 31 if g < F_GULP else 45


# ---------------------------------------------------------------- crisp UI
PX0, PX1, PY0, PY1 = 62, 1018, 1352, 1560


def status(f):
    g = g_of(f)
    if rewinding(f):
        return "REWIND", "#C9CCE8"
    if g == F_OK:
        return "PERFECT", GOLD
    if g > F_OK:
        return "TOO LATE", "#FF7AE0"
    return "TOO EARLY", (GOLD if F_OK - g <= 3 else "#FFB27A")


def panel(c, f):
    g = g_of(f)
    v = val(g)
    d = abs(v - V_OK)
    st, sc = status(f)
    ok = g == F_OK
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.8, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=8 if ok else 4))
    num = "??" if st == "REWIND" else f"{v}"
    draw_text(c, num + "%", l + 34, tp + 128, font(TF_BLACK, 132), P(MINT if ok else WHITE), align="l")
    draw_text(c, "OF EARTH LEFT" if not ok else "EXACTLY HALF", r - 36, tp + 46, font(TF_XB, 30), P("#D3D8F5"), align="r")
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "0% OFF · 0 ms", "PERFECT!"
    else:
        l1, l2 = f"{int(round(abs(g - F_OK) * 1000 / FPS))} ms {'EARLY' if g < F_OK else 'LATE'}", f"{d}% OFF"
    draw_text(c, l2, r - 36, tp + 108, font(TF_BLACK, 66), P(sc), align="r")
    draw_text(c, l1, r - 36, tp + 144, font(TF_XB, 30), P(WHITE, 0.92), align="r")
    x0, x1, y = l + 36, r - 36, tp + 178
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13), P("#2A2350"))
    if st != "REWIND" and v > 0:
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13), skia.ClipOp.kIntersect, True)
        xe = lerp(x0, x1, v / 100)
        c.drawRect(skia.Rect.MakeLTRB(x0, y - 13, xe, y + 13), lin_grad(x0, 0, x1, 0, ["#2E6FEA", "#36B35E", "#7EF0C8"]) if v >= V_OK else P("#FF7AE0"))
        c.drawRect(skia.Rect.MakeLTRB(xe - 7, y - 13, xe, y + 13), P(WHITE))
        c.restore()
    xc = (x0 + x1) / 2
    c.drawLine(xc, y - 22, xc, y + 22, P(GOLD, stroke=8))


def ui(c, f):
    g = g_of(f)
    ok = g == F_OK
    rw = rewinding(f)
    t1, t2 = "PAUSE AT ", "50%"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 140, 960))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 262, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 262, f2, GOLD, 1)
    if ok:
        c.save(); c.translate(W / 2 + 20, 1262); c.rotate(-4)
        rrect(c, -400, -84, 400, 84, 28, P("#0A0820", 0.94)); rrect(c, -400, -84, 400, 84, 28, P(GOLD, stroke=8))
        draw_text(c, "PERFECT HALF!", 0, 4, font(TF_BLACK, 90), P(GOLD))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, l2, 0, 54, font(TF_BLACK, fit_size(l2, TF_BLACK, 32, 730)), P(WHITE))
        c.restore()
    panel(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1578, W / 2 + 140, 1624, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1610, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if not rw and F_GULP <= g < F_GULP + 6:
        k = back_out(cl((g - F_GULP + 1) / 3), 2.4)
        c.save(); c.translate(690, 560); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "GULP!", 0, 50, font(TF_BLACK, 165), "#FF7AE0", 1); c.restore()
    if not rw and F_BURP <= g < F_BURP + 12:
        k = back_out(cl((g - F_BURP + 1) / 3), 2.4)
        c.save(); c.translate(225, 1215); c.rotate(-10); c.scale(k, k)
        shadow_text(c, "BURP", 0, 40, font(TF_BLACK, 130), "#A5EC7E", 1); c.restore()
    if not rw and g >= F_CARD:
        k = back_out(cl((g - F_CARD + 1) / 4))
        c.save(); c.translate(W / 2, 432); c.scale(k, k)
        rrect(c, -460, -108, 460, 108, 32, P("#0A0820", 0.95)); rrect(c, -460, -108, 460, 108, 32, P(GOLD, stroke=7))
        a_, b_ = "SHARE THIS WITH A FRIEND", "WHO'D LET IT EAT EARTH"
        draw_text(c, a_, 0, -16, font(TF_BLACK, fit_size(a_, TF_BLACK, 66, 850)), P(GOLD))
        draw_text(c, b_, 0, 62, font(TF_BLACK, fit_size(b_, TF_BLACK, 62, 850)), P(WHITE))
        c.restore()
        shadow_text(c, "COMMENT YOUR %", W / 2, 612, font(TF_BLACK, 62), MINT, cl((g - F_CARD - 2) / 3), track=2)


def render(c, t):
    f = int(round(t * FPS)) % N
    g = g_of(f)
    big = np.repeat(np.repeat(scene(g, f), S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_GULP and g != F_OK:
        amp = 2 + (9 if g % 6 == 2 else 3 if g % 6 == 3 else 0)
    elif F_GULP <= g < F_GULP + 7:
        amp = 24 * (1 - (g - F_GULP) / 7)
    elif F_BURP <= g < F_BURP + 8:
        amp = 9
    if rewinding(f):
        amp = 0
    sx_, sy_ = amp * (1 if g % 2 else -1), amp * 0.6 * (1 if g % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        c.scale(1.025, 1.025)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0, skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    ui(c, f)


def audio(path):
    from scipy.io import wavfile
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 146.83), gain=0.06)
    rng = np.random.default_rng(3)

    def crunch(t, g, lo=900, dec=0.035):
        for k in range(3):
            a = t + k * 0.022
            m = (A.t >= a) & (A.t < a + 0.12)
            A.out[m] += A.bp(rng.normal(0, 1, m.sum()), lo * (1 - 0.15 * k), 5200) * np.exp(-(A.t[m] - a) / dec) * g * (1 - 0.22 * k)
    for g in range(2, F_GULP, 6):
        if abs(g - F_OK) > 0:
            crunch(g / FPS, 0.75); A.thump(g / FPS, 0.55, 78, dec=0.12)
        A.tick(g / FPS + 0.1, g=0.08, f=1500 + 25 * g)
    t = F_OK / FPS
    A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.05, 2637, g=0.10, dec=0.4)
    t = F_GULP / FPS
    A.sweep(t, t + 0.22, 520, 90, g=0.34); A.thump(t + 0.17, 0.95, 46, dec=0.4)
    t = F_SUCK / FPS
    A.sweep(t, t + 0.24, 500, 1900, g=0.13); A.thump(F_GONE / FPS, 0.5, 90, dec=0.12); A.sweep(F_GONE / FPS, F_GONE / FPS + 0.08, 300, 900, g=0.12)
    a, b = F_BURP / FPS, (F_BURP + 11) / FPS              # burp: rough, wobbling low saw
    m = (A.t >= a) & (A.t < b); u = (A.t[m] - a) / (b - a)
    fr = (118 - 46 * u) * (1 + 0.16 * np.sin(2 * np.pi * 27 * A.t[m]))
    ph = np.cumsum(fr) / 44100
    A.out[m] += A.lp(2 * (ph % 1) - 1, 1100) * np.sin(np.pi * u) ** 0.5 * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 23 * A.t[m]))) * 0.85
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.09, saw=True)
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
