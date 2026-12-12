"""Apophis 2029 + every known near-Earth asteroid (real NASA/JPL SBDB orbits). Neon data-viz.
Structure (Muse feedback): shock first -> pull back to the swarm -> save-worthy distance ladder
-> one-letter A/B question -> zoom back in = seamless loop. 11 s.
Data file: data/neo.json (JPL SBDB query, sb-group=neo)."""
import json, math, os, sys
import numpy as np
import cv2
import skia
from flatkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "neo.json")
EARTH_TEX = os.path.join(HERE, "..", "data", "earth_2k.jpg")
DUR = 11.0
N = int(DUR * FPS)
AU_KM = 1.495978707e8
JD0 = 2462240.407                    # 2029-04-13 21:46 UTC (Apophis closest approach)
K = 0.01720209895                    # Gaussian gravitational constant, rad/day

FD = "/usr/share/fonts/opentype/inter/"
TF_LIGHT = skia.Typeface.MakeFromFile(FD + "Inter-Light.otf")
TF_REG = skia.Typeface.MakeFromFile(FD + "Inter-Regular.otf")
TF_MED = skia.Typeface.MakeFromFile(FD + "Inter-Medium.otf")
TF_MONO = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Regular.ttf") \
    or skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")

C_APO, C_AMO, C_ATE = "#FF4FD8", "#3FD0FF", "#FFB547"
C_EARTH = "#7CF3FF"
C_APOPHIS = "#FF7A2E"
C_TXT = "#E9ECFF"
C_DIM = "#8A90C0"

# ---------------------------------------------------------------- data
_raw = json.load(open(DATA))
_rows = [r for r in _raw["data"] if r[8] in ("APO", "AMO", "ATE", "IEO") and float(r[2]) < 0.97]
N_AST = len(_rows)
N_LABEL = sum(1 for r in _raw['data'] if r[8] in ('APO', 'AMO', 'ATE', 'IEO'))
EL = np.array([[float(x) for x in r[1:8]] for r in _rows])          # a e i om w ma epoch
CLS = np.array([r[8] for r in _rows])
COLS = np.where(CLS == "APO", 0, np.where(CLS == "AMO", 1, 2))
rng = np.random.default_rng(3)
ORBIT_IDX = rng.choice(N_AST, 700, replace=False)


def kepler_xyz(el, jd):
    a, e, inc, om, w, ma, ep = [el[:, k] for k in range(7)]
    n = K / a ** 1.5
    M = np.radians(ma) + n * (jd - ep)
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M)
    for _ in range(6):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    xp = a * (np.cos(E) - e)
    yp = a * np.sqrt(1 - e * e) * np.sin(E)
    i, O, W = np.radians(inc), np.radians(om), np.radians(w)
    cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(W), np.sin(W), np.cos(i), np.sin(i)
    x = (cO * cw - sO * sw * ci) * xp + (-cO * sw - sO * cw * ci) * yp
    y = (sO * cw + cO * sw * ci) * xp + (-sO * sw + cO * cw * ci) * yp
    z = (sw * si) * xp + (cw * si) * yp
    return np.stack([x, y, z], -1)


EARTH_EL = np.array([[1.00000261, 0.01671123, 0.0, 0.0, 102.93768, -2.47333, 2451545.0]])


def earth_pos(jd):
    return kepler_xyz(EARTH_EL, jd)[0]


def orbit_poly(el, n=96):
    """points along each orbit (rows of el), shape (len, n, 3)"""
    a, e, inc, om, w = [el[:, k][:, None] for k in range(5)]
    E = np.linspace(0, 2 * np.pi, n)[None, :]
    xp = a * (np.cos(E) - e); yp = a * np.sqrt(1 - e * e) * np.sin(E)
    i, O, W = np.radians(inc), np.radians(om), np.radians(w)
    cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(W), np.sin(W), np.cos(i), np.sin(i)
    x = (cO * cw - sO * sw * ci) * xp + (-cO * sw - sO * cw * ci) * yp
    y = (sO * cw + cO * sw * ci) * xp + (-sO * sw + cO * cw * ci) * yp
    z = (sw * si) * xp + (cw * si) * yp
    return np.stack([x, y, z], -1)


ORBITS = orbit_poly(EL[ORBIT_IDX])
EARTH_ORBIT = orbit_poly(EARTH_EL, 256)[0]

# ---------------------------------------------------------------- timeline
T_A = 2.0          # cold open ends
T_B = 6.0          # swarm reveal ends
T_C = 8.6          # distance ladder ends
T_Z = 10.55        # zoom back in starts
S0 = 420.0 / (42164 / AU_KM)   # px per AU: GEO ring radius = 420 px
S1 = 300.0                     # px per AU: inner solar system fills the frame


def zoom_u(t):
    """0 = close to Earth, 1 = solar system"""
    if t < T_A:
        return 0.0
    if t < T_B:
        return sss(seg(t, T_A, T_A + 1.4))
    if t < T_Z:
        return 1.0
    return 1 - ein(seg(t, T_Z + 0.12, DUR - 1 / FPS))


def scale_at(t):
    u = zoom_u(t)
    push = 1 + 0.05 * (t / T_A if t < T_A else (1.0 if t < T_Z else 0.0))
    return math.exp(lerp(math.log(S0 * push), math.log(S1), u))


def sim_jd(t):
    # time crawls in the close-up, then races (days/frame) while the swarm is on screen
    if t < T_A:
        return JD0 + (t - 1.25) * 0.02
    d = 0.0
    tt = T_A
    step = 1 / FPS
    while tt < t:
        d += 3.2 * sss(seg(tt, T_A + 0.5, T_B)) + 0.0
        tt += step
    return JD0 + (T_A - 1.25) * 0.02 + d


def view(t):
    tilt = math.radians(lerp(62, 58, zoom_u(t)))
    yaw = math.radians(-35 + 22 * t / DUR)
    return tilt, yaw


def project(P, center, s, tilt, yaw, cx=W / 2, cy=860):
    q = P - center
    cyw, syw = math.cos(yaw), math.sin(yaw)
    x = q[..., 0] * cyw - q[..., 1] * syw
    y = q[..., 0] * syw + q[..., 1] * cyw
    z = q[..., 2]
    sx = cx + s * x
    sy = cy - s * (y * math.cos(tilt) + z * math.sin(tilt))
    depth = y * math.sin(tilt) - z * math.cos(tilt)
    return sx, sy, depth


# ---------------------------------------------------------------- Earth sphere (textured, neon-graded)
_tex = cv2.cvtColor(cv2.imread(EARTH_TEX), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
_grade = np.array([0.55, 0.85, 1.15], np.float32)


def earth_sprite(r_px, rot):
    R = int(max(2, r_px))
    n = 2 * R + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32) / R
    d2 = xx * xx + yy * yy
    m = d2 <= 1
    zz = np.sqrt(np.clip(1 - d2, 0, 1))
    lon = np.arctan2(xx, zz) + rot
    lat = np.arcsin(np.clip(-yy, -1, 1))
    u = ((lon / (2 * np.pi)) % 1.0) * (_tex.shape[1] - 1)
    v = (0.5 - lat / np.pi) * (_tex.shape[0] - 1)
    col = _tex[v.astype(int), u.astype(int)]
    L = np.array([-0.55, -0.45, 0.70]); L /= np.linalg.norm(L)
    lit = np.clip(xx * L[0] + yy * L[1] + zz * L[2], 0, 1) * 0.95 + 0.05
    col = col * _grade * lit[..., None]
    rim = np.clip((1 - zz) ** 3, 0, 1)[..., None] * np.array([0.25, 0.85, 1.0]) * 0.9
    col = np.clip(col + rim, 0, 1)
    img = np.zeros((n, n, 4), np.uint8)
    img[..., :3] = (col * 255).astype(np.uint8)
    img[..., 3] = (m * 255).astype(np.uint8)
    img[..., :3] *= m[..., None]
    return img


# ---------------------------------------------------------------- drawing helpers
def add_paint(h, a, w=2.0):
    p = P(h, a, stroke=w); p.setBlendMode(skia.BlendMode.kPlus); p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def poly(c, xs, ys, paint, closed=True):
    pth = skia.Path()
    pth.moveTo(float(xs[0]), float(ys[0]))
    for x, y in zip(xs[1:], ys[1:]):
        pth.lineTo(float(x), float(y))
    if closed:
        pth.close()
    c.drawPath(pth, paint)


def glow(arr, strength=1.0):
    small = cv2.resize(arr[..., :3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(small, (0, 0), 3)
    b2 = cv2.GaussianBlur(small, (0, 0), 12)
    g = cv2.addWeighted(b1, 0.9 * strength, b2, 0.8 * strength, 0)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    out = arr.copy()
    out[..., :3] = cv2.add(arr[..., :3], g)
    return out


def label(c, x, y, title, sub, colr, a=1.0, align="l"):
    draw_text(c, title, x, y, font(TF_MED, 30), P(colr, a), align=align, track=4)
    if sub:
        draw_text(c, sub, x, y + 34, font(TF_MONO, 25), P(C_DIM, a), align=align)


# ---------------------------------------------------------------- scene layers
def space(c, t, s, center, tilt, yaw, earth_P, u):
    # stars / faint dust (static per yaw) drawn as additive points
    rs = np.random.default_rng(7)
    sx = (rs.random(900) * W + yaw * 400) % W
    sy = rs.random(900) * H
    br = rs.random(900)
    pts = [skia.Point(float(a), float(b)) for a, b, k in zip(sx, sy, br) if k < 0.85]
    c.drawPoints(skia.Canvas.kPoints_PointMode, pts, add_paint("#9AA3D8", 0.35, 1.6))
    pts = [skia.Point(float(a), float(b)) for a, b, k in zip(sx, sy, br) if k >= 0.85]
    c.drawPoints(skia.Canvas.kPoints_PointMode, pts, add_paint("#FFFFFF", 0.7, 2.4))


def swarm(c, t, s, center, tilt, yaw, a_mul):
    if a_mul <= 0.01:
        return
    jd = sim_jd(t)
    dt = max(0.4, (sim_jd(t) - sim_jd(max(0, t - 1 / FPS))))
    # faint orbit lines
    ox, oy, _ = project(ORBITS, center, s, tilt, yaw)
    for k in range(len(ORBIT_IDX)):
        ci = COLS[ORBIT_IDX[k]]
        poly(c, ox[k], oy[k], add_paint([C_APO, C_AMO, C_ATE][ci], 0.045 * a_mul, 1.2))
    # asteroids with short motion trails
    for j in range(6):
        Pj = kepler_xyz(EL, jd - j * dt * 1.6)
        sx, sy, _ = project(Pj, center, s, tilt, yaw)
        ok = (sx > -20) & (sx < W + 20) & (sy > -20) & (sy < H + 20)
        for ci, colr in enumerate((C_APO, C_AMO, C_ATE)):
            m = ok & (COLS == ci)
            if not m.any():
                continue
            pts = [skia.Point(float(a), float(b)) for a, b in zip(sx[m], sy[m])]
            c.drawPoints(skia.Canvas.kPoints_PointMode, pts,
                         add_paint(colr, a_mul * (0.55 if j == 0 else 0.22 * (1 - j / 6)), 2.6 if j == 0 else 2.0))


def sun(c, s, center, tilt, yaw, a):
    sx, sy, _ = project(np.zeros(3), center, s, tilt, yaw)
    if a <= 0:
        return
    for r, al in ((90, 0.10), (40, 0.25), (14, 0.9)):
        c.drawCircle(float(sx), float(sy), r, P("#FFE7A8", al * a, blur=r * 0.6))
    c.drawCircle(float(sx), float(sy), 6, P("#FFFFFF", a))


def apophis_close(t):
    """position of Apophis in the Earth-centred close-up (AU offsets), straight-line flyby"""
    tc = 0.75                                     # closest approach moment in the cold open
    v = np.array([0.80, -0.45, 0.40]); v /= np.linalg.norm(v)
    perp = np.cross(v, np.array([0, 0, 1.0])); perp /= np.linalg.norm(perp)
    d_ca = 38017 / AU_KM
    speed = 30000 / AU_KM                        # cinematic: ~30,000 km per second of video
    return perp * d_ca + v * speed * (t - tc), v


def render(c, t):
    f = int(round(t * FPS))
    u = zoom_u(t)
    s = scale_at(t)
    tilt, yaw = view(t)
    jd = sim_jd(t)
    E = earth_pos(jd)
    w = ss(seg(u, 0.35, 0.95))                    # camera target: Earth -> Sun
    if t >= T_Z:                                  # loop: pan to Earth first, then dive in
        w = 1 - ss(seg(t, T_Z, T_Z + 0.16))
    center = E * (1 - w)
    surf = skia.Surface(W, H)
    g = surf.getCanvas()
    g.clear(skia.Color(4, 5, 14))
    space(g, t, s, center, tilt, yaw, E, u)
    # Sun + Earth orbit
    sun(g, s, center, tilt, yaw, ss(seg(u, 0.25, 0.6)))
    ex, ey, _ = project(EARTH_ORBIT, center, s, tilt, yaw)
    poly(g, ex, ey, add_paint(C_EARTH, 0.55 * ss(seg(u, 0.2, 0.5)), 2.4))
    # swarm
    a_sw = ss(seg(u, 0.3, 0.65))
    swarm(g, t, s, center, tilt, yaw, a_sw)
    # Earth-centred rings (GEO + Moon) and Earth itself
    ring = np.linspace(0, 2 * np.pi, 180)
    for rad_km, colr, al in ((42164, C_EARTH, 0.85), (384400, "#C9D2FF", 0.5)):
        R = rad_km / AU_KM
        Pr = E[None, :] + np.stack([R * np.cos(ring), R * np.sin(ring), np.zeros_like(ring)], -1)
        rx, ry, _ = project(Pr, center, s, tilt, yaw)
        a_r = al * (1 - ss(seg(u, 0.25 if rad_km < 1e5 else 0.45, 0.4 if rad_km < 1e5 else 0.6)))
        if a_r > 0.01:
            poly(g, rx, ry, add_paint(colr, a_r, 2.2))
    # GEO satellites (tiny dots riding the ring)
    a_geo = 1 - ss(seg(u, 0.2, 0.35))
    if a_geo > 0.01:
        R = 42164 / AU_KM
        ang = np.linspace(0, 2 * np.pi, 140, endpoint=False) + t * 0.05
        Ps = E[None, :] + np.stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)], -1)
        px, py, _ = project(Ps, center, s, tilt, yaw)
        g.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(float(a), float(b)) for a, b in zip(px, py)],
                     add_paint("#FFFFFF", 0.8 * a_geo, 3.2))
    # Earth
    esx, esy, _ = project(E, center, s, tilt, yaw)
    r_px = s * 6371 / AU_KM
    if r_px > 2.5:
        spr = earth_sprite(r_px, 2.1 + t * 0.05)
        img = skia.Image.fromarray(spr, colorType=skia.kRGBA_8888_ColorType)
        g.drawImage(img, float(esx - spr.shape[1] / 2), float(esy - spr.shape[0] / 2))
    else:
        g.drawCircle(float(esx), float(esy), 6, P(C_EARTH, 1.0))
        g.drawCircle(float(esx), float(esy), 18, P(C_EARTH, 0.4, blur=8))
    # Apophis
    a_ap = 1 - ss(seg(u, 0.55, 0.8))
    if a_ap > 0.01:
        off, v = apophis_close(t if t < T_A else min(t, T_A + 1.2))
        if t >= T_Z:
            off, v = apophis_close(lerp(-0.4, 0.0, ein(seg(t, T_Z, DUR - 1 / FPS))))
        trail = [E + off - v * (k * 2600 / AU_KM) for k in range(14)]
        tx, ty, _ = project(np.array(trail), center, s, tilt, yaw)
        for k in range(13, 0, -1):
            g.drawLine(float(tx[k]), float(ty[k]), float(tx[k - 1]), float(ty[k - 1]),
                       add_paint(C_APOPHIS, a_ap * 0.9 * (1 - k / 14), 5 * (1 - k / 16)))
        g.drawCircle(float(tx[0]), float(ty[0]), 7, P("#FFFFFF", a_ap))
        g.drawCircle(float(tx[0]), float(ty[0]), 22, P(C_APOPHIS, 0.55 * a_ap, blur=10))
        AP = (float(tx[0]), float(ty[0]))
    else:
        AP = None
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    arr = glow(arr, 0.9 - 0.35 * ss(seg(u, 0.3, 0.8)))
    c.drawImage(skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    if u > 0.5:
        a = ss(seg(u, 0.5, 0.8))
        c.drawCircle(float(esx), float(esy), 16, P(C_EARTH, 0.9 * a, stroke=2))
        draw_text(c, "EARTH", float(esx), float(esy) - 30, font(TF_MED, 26), P(C_EARTH, a), track=4)
    hud(c, t, u, AP, (float(esx), float(esy)), r_px, jd)


# ---------------------------------------------------------------- HUD
def hud(c, t, u, AP, EP, r_px, jd):
    # constant corner tags (documentary instrument look)
    draw_text(c, "REAL ORBITS · NASA / JPL SBDB", 70, 272, font(TF_MONO, 24), P(C_DIM, 0.9), align="l")
    yr = 2029 + (jd - JD0) / 365.25
    days = jd - JD0
    tag = "APR 13, 2029  21:46 UTC" if days < 0.5 else f"+{days:,.0f} DAYS"
    draw_text(c, tag, W - 70, 272, font(TF_MONO, 24), P(C_DIM, 0.9), align="r")
    c.drawLine(70, 290, W - 70, 290, P(C_DIM, 0.25, stroke=1))
    # ---- A: shock first
    a = 1.0 if t < T_A else 1 - ss(seg(t, T_A, T_A + 0.4))
    if t >= T_Z:
        a = ss(seg(t, DUR - 0.3, DUR - 1 / FPS))
    if a > 0.01:
        draw_text(c, "APRIL 13, 2029", W / 2, 360, font(TF_MED, 30), P(C_APOPHIS, a), track=8)
        f1 = font(TF_REG, fit_size("A 340 m asteroid will fly", TF_REG, 60, 960))
        draw_text(c, "A 340 m asteroid will fly", W / 2, 440, f1, P(C_TXT, a))
        draw_text(c, "inside our satellite ring.", W / 2, 512, f1, P(C_TXT, a))
        if AP and (t < T_A + 0.4 or t >= T_Z):
            x, y = AP
            c.drawLine(x + 16, y + 16, x + 70, y + 90, P(C_APOPHIS, 0.8 * a, stroke=2))
            label(c, max(70, min(W - 330, x + 78)), y + 104, "APOPHIS", "31,600 km up", C_APOPHIS, a)
        # GEO ring label under Earth
        ex, ey = EP
        label(c, W / 2, ey + 330, "GEOSTATIONARY SATELLITES", "35,786 km up", C_EARTH, 0.9 * a, align="c")
    # ---- B: swarm + counter
    a = ss(seg(t, T_A + 0.9, T_A + 1.4)) * (1 - ss(seg(t, T_B + 0.2, T_B + 0.5)))
    if a > 0.01:
        cnt = int(N_LABEL * ss(seg(t, T_A + 1.0, T_B - 0.8)))
        draw_text(c, "NEAR-EARTH ASTEROIDS WE KNOW", W / 2, 1300, font(TF_MED, 30), P(C_TXT, a), track=6)
        draw_text(c, f"{cnt:,}", W / 2, 1420, font(TF_LIGHT, 120), P("#FFFFFF", a))
        lx = W / 2 - 300
        for k, (nm, colr) in enumerate((("APOLLO", C_APO), ("AMOR", C_AMO), ("ATEN", C_ATE))):
            x = lx + k * 220
            c.drawCircle(x, 1478, 7, P(colr, a))
            draw_text(c, nm, x + 18, 1487, font(TF_MONO, 26), P(C_DIM, a), align="l")
    # ---- C: save-worthy distance ladder
    a = ss(seg(t, T_B + 0.2, T_B + 0.6)) * (1 - ss(seg(t, T_C - 0.25, T_C)))
    if a > 0.01:
        l, r, top, bot = 70, W - 70, 1010, 1540
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, top, r, bot), 28, 28), P("#05061A", 0.78 * a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, top, r, bot), 28, 28), P("#2B2F6B", a, stroke=2))
        draw_text(c, "HOW CLOSE IS 31,600 KM?", W / 2, top + 70, font(TF_MED, 34), P(C_TXT, a), track=4)
        rows = [("ISS", 400, "#9AA3D8"), ("APOPHIS · 2029", 31600, C_APOPHIS),
                ("GEO SATELLITES", 35786, C_EARTH), ("THE MOON", 384400, "#C9D2FF")]
        lo, hi = math.log10(100), math.log10(500000)
        for k, (nm, km, colr) in enumerate(rows):
            y = top + 150 + k * 92
            grow = ss(seg(t, T_B + 0.35 + 0.12 * k, T_B + 0.85 + 0.12 * k))
            frac = (math.log10(km) - lo) / (hi - lo) * grow
            draw_text(c, nm, l + 40, y, font(TF_MED, 28), P(colr, a), align="l", track=2)
            draw_text(c, f"{km:,} km", r - 40, y, font(TF_MONO, 30), P(colr, a), align="r")
            bx0, bx1 = l + 40, r - 40
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, y + 18, bx1, y + 30), 6, 6), P("#FFFFFF", 0.07 * a))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, y + 18, bx0 + (bx1 - bx0) * frac, y + 30), 6, 6),
                        P(colr, 0.95 * a))
        draw_text(c, "log scale  ·  save this for April 13, 2029", W / 2, bot - 40, font(TF_MONO, 24), P(C_DIM, a))
    # ---- D: one-letter A/B question
    a = ss(seg(t, T_C, T_C + 0.3)) * (1 - ss(seg(t, T_Z, T_Z + 0.2)))
    if a > 0.01:
        draw_text(c, "Will Apophis hit Earth in 2029?", W / 2, 1180,
                  font(TF_REG, fit_size("Will Apophis hit Earth in 2029?", TF_REG, 62, 960)), P(C_TXT, a))
        for k, (letter, word, colr) in enumerate((("A", "YES", "#FF5A6E"), ("B", "NO", "#5CF2B0"))):
            pop = back_out(cl((t - T_C - 0.25 - 0.12 * k) / 0.25))
            x0 = W / 2 - 400 + k * 420
            c.save(); c.translate(x0 + 190, 1320); c.scale(pop, pop)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-190, -62, 190, 62), 62, 62), P(colr, 0.16 * a))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-190, -62, 190, 62), 62, 62), P(colr, a, stroke=3))
            draw_text(c, f"{letter}   {word}", 0, 18, font(TF_MED, 52), P("#FFFFFF", a), track=4)
            c.restore()
        draw_text(c, "comment A or B", W / 2, 1470, font(TF_MONO, 30), P(C_DIM, a))



def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55.0, 82.41, 110.0, 164.81, 207.65, 246.94), gain=0.10)
    A.whoosh(0.6, 1.5, g=0.22, lo=200, hi=2500)          # Apophis pass
    A.thump(1.25, 0.6, 46, dec=0.6)
    A.rumble(T_A, T_B, g=0.22, env=lambda x: math.sin(math.pi * x) if np.isscalar(x) else np.sin(np.pi * x))
    A.whoosh(T_A, T_A + 1.4, g=0.25, lo=150, hi=1800)
    for k in range(18):
        A.tick(T_A + 0.9 + k * 0.14, g=0.05, f=2600)
    for k in range(4):
        A.chime(T_B + 0.4 + 0.12 * k, [392.0, 523.25, 587.33, 783.99][k], g=0.05, dec=0.9)
    A.chime(T_C + 0.25, 659.25, g=0.07, dec=1.0)
    A.chime(T_C + 0.37, 783.99, g=0.07, dec=1.0)
    A.sweep(T_Z - 0.3, DUR, 300, 2400, g=0.06)
    A.whoosh(T_Z, DUR, g=0.3, lo=300, hi=4000)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
