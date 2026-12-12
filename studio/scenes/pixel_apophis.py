"""Apophis 2029 — PIXEL + Cosmo version of neo_swarm (same story beats, real NASA/JPL orbits).
Scene drawn on a 135x240 pixel grid (x8), UI crisp at full res."""
import math, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, sphere_px, disk_px, tri_px, LW, LH, S
import neo_swarm as NS
from neo_swarm import kepler_xyz, earth_pos, EL, COLS, ORBITS, ORBIT_IDX, EARTH_ORBIT, AU_KM, JD0, N_LABEL

DUR = NS.DUR
N = NS.N
T_A, T_B, T_C, T_Z = NS.T_A, NS.T_B, NS.T_C, NS.T_Z
sim_jd = NS.sim_jd
Z0 = T_A - 0.35                                      # zoom-out starts before the title leaves


def zoom_u(t):
    if t < Z0:
        return 0.0
    if t < T_Z:
        return sss(seg(t, Z0, T_A + 1.0))
    return NS.zoom_u(t)


AP_IDX = [i for i, r in enumerate(NS._rows) if "Apophis" in r[0]][0]
CX, CY = 70, 104                                     # low-res screen centre of the scene
S0 = 58.0 / (42164 / AU_KM)                          # GEO ring radius = 58 px
S1 = 40.0                                            # px per AU


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


SW = [(hexc("#FF5FD7"), hexc("#7A2A78")), (hexc("#4CD8FF"), hexc("#1C4E8C")), (hexc("#FFC247"), hexc("#7A4A16"))]
ORB_COL = [hexc("#3A1A4A"), hexc("#14304F"), hexc("#3E2A14")]
EARTH_RING = hexc("#7CF3FF")
GEO_DOT = hexc("#E3F4FF")
MOON_RING = hexc("#6F7FD6")


def scale_at(t):
    u = zoom_u(t)
    push = 1 + 0.05 * (t / Z0 if t < Z0 else (1.0 if t < T_Z else 0.0))
    return math.exp(lerp(math.log(S0 * push), math.log(S1), u))


def proj(P, center, s, t):
    tilt = math.radians(lerp(62, 58, zoom_u(t)))
    yaw = math.radians(-35 + 22 * t / DUR)
    q = P - center
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    x = q[..., 0] * cy_ - q[..., 1] * sy_
    y = q[..., 0] * sy_ + q[..., 1] * cy_
    z = q[..., 2]
    return CX + s * x, CY - s * (y * math.cos(tilt) + z * math.sin(tilt))


def plot(img, xs, ys, col, every=1):
    xs = np.round(xs).astype(int)[::every]; ys = np.round(ys).astype(int)[::every]
    ok = (xs >= 0) & (xs < LW) & (ys >= 0) & (ys < LH)
    img[ys[ok], xs[ok]] = col


def ring_px(img, Ecen, rad_km, center, s, t, col, dotted=2):
    ang = np.linspace(0, 2 * np.pi, 720)
    R = rad_km / AU_KM
    Pr = Ecen[None, :] + np.stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)], -1)
    x, y = proj(Pr, center, s, t)
    xs, ys = np.round(x).astype(int), np.round(y).astype(int)
    keep = ((xs + ys) % dotted == 0) if dotted > 1 else np.ones_like(xs, bool)
    ok = keep & (xs >= 0) & (xs < LW) & (ys >= 0) & (ys < LH)
    img[ys[ok], xs[ok]] = col


def apophis_off(t):
    tc = 0.75
    v = np.array([0.80, -0.45, 0.40]); v /= np.linalg.norm(v)
    perp = np.cross(v, np.array([0, 0, 1.0])); perp /= np.linalg.norm(perp)
    return perp * (38017 / AU_KM) + v * (30000 / AU_KM) * (t - tc), v


def scene(t):
    f = int(round(t * FPS))
    img = PX.BG.copy()
    for (x, y, ph) in PX.TWINK:
        if math.sin(t * 6 + ph * 20) > 0.2:
            img[y, x] = (255, 255, 255)
    u = zoom_u(t)
    s = scale_at(t)
    jd = sim_jd(t)
    E = earth_pos(jd)
    w = ss(seg(u, 0.35, 0.95))
    if t >= T_Z:
        w = 1 - ss(seg(t, T_Z, T_Z + 0.16))
    center = E * (1 - w)
    # --- solar-system layer
    a_sw = ss(seg(u, 0.04, 0.3))
    s_sw = math.exp(lerp(math.log(S1 * 7), math.log(S1), ss(seg(u, 0.04, 1.0))))   # swarm 'pulls back' with no empty gap
    if t >= T_Z:                                     # loop back: physical zoom, swarm leaves early
        a_sw, s_sw = ss(seg(u, 0.3, 0.65)), s
    if a_sw > 0.02:
        s, s_true = s_sw, s
        ox, oy = proj(ORBITS, center, s, t)
        for k in range(0, len(ORBIT_IDX), 3):
            plot(img, ox[k], oy[k], ORB_COL[COLS[ORBIT_IDX[k]]], every=3)
        dt = max(0.4, sim_jd(t) - sim_jd(max(0, t - 1 / FPS)))
        keep = np.random.default_rng(1).random(len(EL)) < a_sw * 0.15  # pixel-friendly density
        for j in (3, 0):
            Pj = kepler_xyz(EL, jd - j * dt * 1.6)
            x, y = proj(Pj, center, s, t)
            for ci in (1, 0, 2):
                m = keep & (COLS == ci)
                plot(img, x[m], y[m], SW[ci][0] if j == 0 else SW[ci][1])
        ex, ey = proj(EARTH_ORBIT, center, s, t)
        plot(img, ex, ey, EARTH_RING)
        sx, sy = proj(np.zeros(3), center, s, t)
        if -10 < sx < LW + 10:
            disk_px(img, sx, sy, 7, hexc("#7A4A16"))
            disk_px(img, sx, sy, 5, C['Y'])
            disk_px(img, sx, sy, 3, C['y'])
        s = s_true
    APS = None
    a_hi = ss(seg(t, T_B - 1.0, T_B - 0.7)) * (1 - ss(seg(t, T_B + 0.3, T_B + 0.5)))
    if a_hi > 0.05:
        Pa = kepler_xyz(EL[AP_IDX:AP_IDX + 1], jd)[0]
        ax, ay = proj(Pa, center, s, t)
        rr = 5 + (f % 12 < 6)
        ring_ang = np.linspace(0, 2 * np.pi, 64)
        plot(img, ax + rr * np.cos(ring_ang), ay + rr * np.sin(ring_ang), hexc("#FF9A4D"))
        disk_px(img, ax, ay, 1.6, hexc("#FF9A4D"))
        APS = (ax, ay, a_hi)
    # --- Earth-centred layer
    a_geo = 1 - ss(seg(u, 0.2, 0.35))
    if 1 - ss(seg(u, 0.45, 0.6)) > 0.05:
        ring_px(img, E, 384400, center, s, t, MOON_RING, 3)
    if a_geo > 0.05:
        inside = 0.14 < t < 1.36
        flash = inside and int(t * 10) % 2 == 0
        ring_px(img, E, 42164, center, s, t, C['Y'] if flash else (hexc("#FF9A4D") if inside else EARTH_RING), 2)
        ang = np.linspace(0, 2 * np.pi, 40, endpoint=False) + t * 0.05
        R = 42164 / AU_KM
        Ps = E[None, :] + np.stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)], -1)
        x, y = proj(Ps, center, s, t)
        plot(img, x, y, GEO_DOT)
    esx, esy = proj(E, center, s, t)
    r_px = s * 6371 / AU_KM
    if r_px >= 2.5:
        sphere_px(img, esx, esy, r_px, 2.1 + t * 0.4, "earth")
    elif a_sw > 0.02:
        esx, esy = proj(E, center, s_sw, t)
        disk_px(img, esx, esy, 3.2, C['k'])
        disk_px(img, esx, esy, 2.2, C['Q'])
        disk_px(img, esx, esy, 1.2, C['g'])
    elif 0 <= esx < LW and 0 <= esy < LH:
        disk_px(img, esx, esy, 3.2, C['k'])
        disk_px(img, esx, esy, 2.2, C['Q'])
        disk_px(img, esx, esy, 1.2, C['g'])
    # --- Apophis
    AP = None
    if 1 - ss(seg(u, 0.55, 0.8)) > 0.05:
        tt = t if t < T_A else min(t, T_A + 1.2)
        if t >= T_Z:
            tt = lerp(-0.4, 0.0, ein(seg(t, T_Z, DUR - 1 / FPS)))
        off, v = apophis_off(tt)
        x0, y0 = proj(E + off, center, s, t)
        x1, y1 = proj(E + off - v * 12000 / AU_KM, center, s, t)
        dx, dy = x0 - x1, y0 - y1
        L = math.hypot(dx, dy) or 1
        dx, dy = dx / L, dy / L
        r = 3.2 if r_px > 2.5 else 1.5
        px_, py_ = -dy, dx
        tl = 16 if r_px > 2.5 else 6
        tri_px(img, (x0 + px_ * r, y0 + py_ * r), (x0 - px_ * r, y0 - py_ * r), (x0 - dx * tl, y0 - dy * tl), C['r'])
        tri_px(img, (x0 + px_ * r * .6, y0 + py_ * r * .6), (x0 - px_ * r * .6, y0 - py_ * r * .6), (x0 - dx * tl * .6, y0 - dy * tl * .6), C['Y'])
        sphere_px(img, x0, y0, r, f * 0.4, "rock", hot=1.0, hx=dx, hy=dy)
        AP = (x0, y0)
    # --- Cosmo
    if t < T_A:
        expr = "worry" if t < 0.5 else "shock"
    elif t < T_B:
        expr = "worry" if t < T_A + 1.2 else "calm"
    elif t < T_C:
        expr = "calm"
    elif t < T_Z:
        expr = "worry"
    else:
        expr = "worry"
    bob = int(round(1.5 * math.sin(t * 5)))
    blit(img, SPR[expr], 2, 141 + bob)
    return img, AP, (esx, esy), u, APS


def ui(c, t, AP, EP, u, APS):
    jd = sim_jd(t)
    days = jd - JD0
    draw_text(c, "REAL NASA DATA", 70, 272, font(TF_BOLD, 26), P("#9AA0C8"), align="l", track=3)
    draw_text(c, "APR 13, 2029" if (t < Z0 + 0.3 or t >= T_Z + 0.2) else "TIME-LAPSE", W - 70, 272, font(TF_BOLD, 26),
              P("#9AA0C8"), align="r", track=2)
    # A: shock first
    a = 1.0 if t < Z0 else 1 - ss(seg(t, Z0, Z0 + 0.3))
    if t >= T_Z:
        a = ss(seg(t, DUR - 0.3, DUR - 1 / FPS))
    if a > 0.01:
        shadow_text(c, "FRIDAY, APRIL 13, 2029", W / 2, 352, font(TF_BLACK, 40), "#FF9A4D", a, track=4)
        f1 = font(TF_BLACK, fit_size("CLOSER THAN GEO SATELLITES", TF_BLACK, 64, 980))
        shadow_text(c, "A 340 m ASTEROID WILL FLY", W / 2, 428, f1, WHITE, a)
        shadow_text(c, "CLOSER THAN GEO SATELLITES", W / 2, 500, f1, WHITE, a)
        if AP and (t < Z0 + 0.3 or t >= T_Z):
            x, y = AP[0] * S, AP[1] * S
            lx = min(W - 300, x + 40)
            c.drawLine(x + 16, y + 24, lx, y + 74, P("#FF9A4D", a, stroke=4))
            rrect(c, lx - 4, y + 80, lx + 236, y + 196, 14, P("#07061A", 0.75 * a))
            draw_text(c, "APOPHIS", lx + 10, y + 122, font(TF_BLACK, 40), P("#FF9A4D", a), align="l")
            draw_text(c, "31,600 km up", lx + 10, y + 176, font(TF_BOLD, 30), P(WHITE, a), align="l")
        ex, ey = EP[0] * S, EP[1] * S
        draw_text(c, "GEO SATELLITES", 700, ey + 470, font(TF_BLACK, 34), P("#7CF3FF", 0.95 * a), track=2)
        draw_text(c, "35,786 km up", 700, ey + 510, font(TF_BOLD, 28), P(WHITE, 0.95 * a))
    # B: counter
    a = ss(seg(t, T_A + 0.9, T_A + 1.4)) * (1 - ss(seg(t, T_B + 0.2, T_B + 0.5)))
    if a > 0.01:
        cnt = int(N_LABEL * ss(seg(t, T_A + 1.0, T_B - 0.8)))
        rrect(c, 330, 1200, 1010, 1520, 30, P("#07061A", 0.85 * a))
        rrect(c, 330, 1200, 1010, 1520, 30, P("#43308A", a, stroke=4))
        draw_text(c, "NEAR-EARTH ASTEROIDS", 670, 1262, font(TF_BLACK, 34), P(WHITE, a), track=2)
        draw_text(c, f"{cnt:,}", 670, 1400, font(TF_NUM, 130), P("#FFD27A", a))
        for k, (nm, colr) in enumerate((("APOLLO", "#FF5FD7"), ("AMOR", "#4CD8FF"), ("ATEN/ATIRA", "#FFC247"))):
            x = 380 + k * 190
            c.drawRect(skia.Rect.MakeXYWH(x, 1462, 16, 16), P(colr, a))
            draw_text(c, nm, x + 26, 1479, font(TF_BOLD, 26), P("#9AA0C8", a), align="l")
    if APS:
        x, y, ah = APS[0] * S, APS[1] * S, APS[2]
        lx = max(70, min(x - 200, W - 560))
        ly = y - 120 if y > 700 else y + 150
        c.drawLine(x, y + (-48 if ly < y else 48), lx + 200, ly + (16 if ly < y else -46), P("#FF9A4D", ah, stroke=4))
        rrect(c, lx - 20, ly - 52, lx + 520, ly + 18, 16, P("#07061A", 0.85 * ah))
        draw_text(c, "APOPHIS IS ONE OF THEM", lx + 250, ly, font(TF_BLACK, 40), P("#FF9A4D", ah))
    # C: save-worthy ladder
    a = ss(seg(t, T_B + 0.2, T_B + 0.6)) * (1 - ss(seg(t, T_C - 0.25, T_C)))
    if a > 0.01:
        l, r, top, bot = 330, 1010, 1000, 1540
        rrect(c, l, top, r, bot, 30, P("#07061A", 0.88 * a))
        rrect(c, l, top, r, bot, 30, P("#43308A", a, stroke=4))
        draw_text(c, "HOW CLOSE IS IT?", (l + r) / 2, top + 66, font(TF_BLACK, 40), P(WHITE, a), track=2)
        draw_text(c, "DISTANCE FROM EARTH'S SURFACE  ·  NOT TO SCALE", (l + r) / 2, top + 104, font(TF_BOLD, 20),
                  P("#9AA0C8", a), track=2)
        rows = [("ISS", 400, "#9AA0C8"), ("APOPHIS", 31600, "#FF9A4D"), ("GEO SATS", 35786, "#7CF3FF"),
                ("MOON", 384400, "#D3D7F0")]
        lo, hi = math.log10(100), math.log10(500000)
        for k, (nm, km, colr) in enumerate(rows):
            y = top + 150 + k * 90
            grow = ss(seg(t, T_B + 0.35 + 0.12 * k, T_B + 0.85 + 0.12 * k))
            frac = (math.log10(km) - lo) / (hi - lo) * grow
            draw_text(c, nm, l + 36, y, font(TF_BLACK, 30), P(colr, a), align="l")
            draw_text(c, f"{km:,} km", r - 36, y, font(TF_BOLD, 30), P(colr, a), align="r")
            # chunky pixel bar
            bx0, bx1 = l + 36, r - 36
            nblk = int((bx1 - bx0) / 16 * frac)
            for bb in range(int((bx1 - bx0) / 16)):
                c.drawRect(skia.Rect.MakeXYWH(bx0 + bb * 16, y + 16, 13, 13), P(colr if bb < nblk else "#FFFFFF",
                                                                                   a if bb < nblk else 0.08 * a))
        draw_text(c, "SAVE THIS FOR APRIL 13, 2029", (l + r) / 2, bot - 38, font(TF_BOLD, 26), P("#FFD27A", a), track=2)
    # D: A/B
    a = ss(seg(t, T_C, T_C + 0.3)) * (1 - ss(seg(t, T_Z, T_Z + 0.2)))
    if a > 0.01:
        rrect(c, 330, 1060, 1010, 1520, 30, P("#07061A", 0.88 * a))
        rrect(c, 330, 1060, 1010, 1520, 30, P("#43308A", a, stroke=4))
        f2 = font(TF_BLACK, 46)
        draw_text(c, "WOULD YOU WATCH", 670, 1150, f2, P(WHITE, a))
        draw_text(c, "IT FLY BY?", 670, 1206, f2, P(WHITE, a))
        for k, (letter, word, colr) in enumerate((("A", "YES", "#7EF0C8"), ("B", "TOO CLOSE", "#FF9A4D"))):
            pop = back_out(cl((t - T_C - 0.25 - 0.12 * k) / 0.25))
            cx_ = 500 + k * 340
            c.save(); c.translate(cx_, 1320); c.scale(pop, pop)
            rrect(c, -155, -54, 155, 54, 20, P(colr, 0.18 * a))
            rrect(c, -155, -54, 155, 54, 20, P(colr, a, stroke=5))
            draw_text(c, f"{letter}  {word}", 0, 17, font(TF_BLACK, fit_size(f"{letter}  {word}", TF_BLACK, 50, 270)), P(WHITE, a))
            c.restore()
        draw_text(c, "COMMENT A OR B", 670, 1450, font(TF_BOLD, 30), P("#FFD27A", a), track=3)
    draw_text(c, "@thespacecut", W / 2, 1600, font(TF_SEMI, 24), P("#9AA0C8"), track=1)


def render(c, t):
    img, AP, EP, u, APS = scene(t)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    ui(c, t, AP, EP, u, APS)


audio = NS.audio

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
