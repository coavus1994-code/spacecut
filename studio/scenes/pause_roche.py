"""Pause challenge #14 — Pause Before the Moon Breaks (Roche limit, 12/29).
Cosmo stands on Earth and reels the Moon in with a fishing rod: the Earth-Moon centre distance drops 1,000 km per frame
(70,000 km -> ...). A gold dashed circle around Earth marks the fluid Roche limit (about 18,000 km from Earth's centre).
The ONE frame where the distance is 18,000 km is frame 52 (1.73 s). Pause = Cosmo stops reeling. That frame: gold/violet
rays, a golden smiling Moon, thick gold fishing line and solid gold circle, Cosmo jumps, confetti, MOON SAVED!
Every other frame shows the score: "N OFF · N×33 ms · N,000 KM EARLY/LATE".
Miss it -> the Moon cracks, shatters, the pieces spread into a ring along the circle and rocks rain on Cosmo (BONK!).
Then everything rewinds to frame 0 (last 3 frames = frame 0).
Real: fluid Roche limit d = 2.44 R_E (rho_E/rho_M)^(1/3) ~ 18,000-18,500 km; rigid estimate ~9,500 km; today the Moon is
384,400 km away (NASA NSSDC). Fiction: the Moon is not reeled in; sizes and distances not to scale.
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa
from pause_crush import stamp, cosmo, new

D0, DD, D_OK = 70000, 1000, 18000   # Earth-Moon centre distance in km
F_OK = (D0 - D_OK) // DD           # 52 -> 1.73 s
F_BREAK = 58                       # the Moon shatters
F_CARD = 66
F_RW = 95
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564

# ---------------------------------------------------------------- geometry (low-res px)
EX, EY, ER = 34.0, 178.0, 40.0     # Earth (bottom left, bottom hidden under the panel)
RL = 72.0                          # Roche circle radius on screen
DIR = (math.cos(-0.88), math.sin(-0.88))
CXc, CYc = 27.0, 126.0             # Cosmo on Earth
TIP = (52.0, 100.0)                # rod tip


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


def dist_km(g):
    return D0 - DD * g


def moon_pos(g):
    """Moon centre and radius (low-res px)"""
    d = max(dist_km(g), 12000) / 1000
    s = RL + 1.2 * (d - 18)
    r = 7.0 + 15.0 * cl((70 - d) / 52) ** 1.3
    return EX + DIR[0] * s, EY + DIR[1] * s, r


_r = random.Random(26)
CONF = [(_r.randrange(2, LW - 2), _r.randrange(62, 166), _r.choice('ympqr')) for _ in range(90)]
TW = [(_r.randrange(LW), _r.randrange(62, 166), _r.random()) for _ in range(30)]
CRAT = [(_r.uniform(-0.6, 0.6), _r.uniform(-0.6, 0.6), _r.uniform(0.12, 0.26)) for _ in range(7)]
CHUNK = [(_r.uniform(-1, 1), _r.uniform(0.6, 1.0), _r.uniform(1.6, 4.2), _r.random()) for _ in range(40)]
RAIN = [(_r.uniform(-9, 9), _r.uniform(0, 1), _r.uniform(1.2, 2.2)) for _ in range(9)]
CRACK = [(_r.uniform(0, TAU), _r.uniform(0.6, 1.0)) for _ in range(7)]
BG = PX.BG.astype(np.float32)
COS = {e: cosmo(e) for e in SPR}


def line_px(img, x0, y0, x1, y1, colr, w=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        u = i / max(n, 1)
        x, y = int(round(x0 + (x1 - x0) * u)), int(round(y0 + (y1 - y0) * u))
        if 0 <= x < LW and 0 <= y < LH:
            img[max(0, y - w):y + w + 1, max(0, x - w):x + w + 1] = colr


def roche_circle(img, g, jack, broken):
    d = np.hypot(_xx + 0.5 - EX, _yy + 0.5 - EY)
    if jack:
        img[np.abs(d - RL) < 2.2] = C['k']
        img[np.abs(d - RL) < 1.5] = C['Y']
        img[np.abs(d - RL) < 0.6] = hexa("#FFF3B0")
        return
    a = np.arctan2(_yy + 0.5 - EY, _xx + 0.5 - EX)
    dash = (np.floor(a * RL / 3) % 2 == 0)
    img[(np.abs(d - RL) < 0.6) & dash & (_yy < 167)] = C['Y'] if not broken else hexa("#8C7A50")


def earth(img, g):
    PX.sphere_px(img, EX, EY, ER, g * 0.05, "earth")


def moon(img, g, jack):
    x, y, r = moon_pos(g)
    if g >= F_BREAK:
        return
    st = min(1.45, 1 + 0.30 * (18000 / max(dist_km(g), 12000)) ** 3)   # tidal stretch along the line to Earth
    dx, dy = _xx + 0.5 - x, _yy + 0.5 - y
    u = (dx * DIR[0] + dy * DIR[1]) / (r * st)
    v = (-dx * DIR[1] + dy * DIR[0]) / (r / st ** 0.5)
    d = np.hypot(u, v)
    img[d <= 1 + 1.3 / r] = C['k']
    m = d <= 1
    shade = np.clip(0.5 + 0.5 * (dx * 0.5 + dy * 0.7) / r, 0, 1)[..., None]
    lit = hexa("#FFE7A0") if jack else hexa("#D2D5E8")
    drk = hexa("#E8B850") if jack else hexa("#8E93B6")
    img[m] = (lit * (1 - shade) + drk * shade)[m]
    for (cx_, cy_, cr) in CRAT:
        disk_px(img, x + cx_ * r, y + cy_ * r, cr * r, hexa("#E0B048") if jack else hexa("#A3A8C8"))
    if jack:                                              # happy face
        for s_ in (-1, 1):
            disk_px(img, x + s_ * 0.3 * r, y - 0.15 * r, 0.1 * r, C['k'])
        for i in range(9):
            a = math.pi * (0.15 + 0.7 * i / 8)
            disk_px(img, x + 0.45 * r * math.cos(a), y + 0.1 * r + 0.32 * r * math.sin(a), 0.05 * r + 0.4, C['k'])
    if g > F_OK:                                          # cracks grow
        k = (g - F_OK) / (F_BREAK - F_OK)
        for (a, ln) in CRACK:
            line_px(img, x, y, x + math.cos(a) * r * ln * k, y + math.sin(a) * r * ln * k, hexa("#FF4E4E") if g % 2 else C['k'])
    if not jack and g < F_OK:                             # speed lines behind the Moon
        for i in range(-2, 3):
            ox, oy = -DIR[1] * i * r * 0.4, DIR[0] * i * r * 0.4
            L0 = r + 2 + (g * 2 + i * 3) % 4
            line_px(img, x + ox + DIR[0] * L0, y + oy + DIR[1] * L0, x + ox + DIR[0] * (L0 + 4 + r * 0.25), y + oy + DIR[1] * (L0 + 4 + r * 0.25), hexa("#9AA3D8"))


def fishing(img, g, jack):
    x, y, r = moon_pos(g)
    hx, hy = CXc + 5, CYc - 2                             # Cosmo's paws
    if g >= F_BREAK:                                      # snapped rod, slack line
        line_px(img, hx, hy, hx + 9, hy - 9, hexa("#8B5A2B"))
        line_px(img, hx + 9, hy - 9, hx + 14, hy - 3, hexa("#8B5A2B"))
        for i in range(12):
            img[int(hy - 3 + i * 0.9 + 2 * math.sin(i * 0.8 + g * 0.5)), int(min(LW - 1, hx + 14 + i))] = hexa("#DDE3FF")
        return
    line_px(img, hx, hy, TIP[0], TIP[1], C['k'], 2)
    line_px(img, hx, hy, TIP[0], TIP[1], hexa("#C98A44"), 1)
    ex_, ey_ = x - DIR[0] * r * 0.95, y - DIR[1] * r * 0.95
    if jack:
        line_px(img, TIP[0], TIP[1], ex_, ey_, C['k'], 1)
        line_px(img, TIP[0], TIP[1], ex_, ey_, C['Y'], 0)
    else:
        line_px(img, TIP[0], TIP[1], ex_, ey_, hexa("#EEF2FF"))
        n = 3                                             # yellow pull chevrons moving toward Cosmo
        for k in range(n):
            u = 1 - ((g * 0.09 + k / n) % 1)
            px_, py_ = TIP[0] + (ex_ - TIP[0]) * u, TIP[1] + (ey_ - TIP[1]) * u
            for j in range(-2, 3):
                bx, by = px_ + abs(j) * 1.2 * (ex_ - TIP[0]) / max(1, math.hypot(ex_ - TIP[0], ey_ - TIP[1])), py_ + j * 1.0
                if 0 <= int(bx) < LW and 0 <= int(by) < LH:
                    img[int(by), int(bx)] = C['y']
    rx_, ry_ = hx + 0.4 * (TIP[0] - hx) + 3, hy + 0.4 * (TIP[1] - hy) + 3                             # big reel with a spinning crank
    disk_px(img, rx_, ry_, 5.0, C['k']); disk_px(img, rx_, ry_, 4.0, hexa("#FFB627" if jack else "#E8344A"))
    disk_px(img, rx_, ry_, 1.6, C['k'])
    a = -g * 1.1
    kx, ky = rx_ + 4.5 * math.cos(a), ry_ + 4.5 * math.sin(a)
    line_px(img, rx_, ry_, kx, ky, C['k'], 1)
    disk_px(img, kx, ky, 1.8, C['k']); disk_px(img, kx, ky, 1.1, hexa("#FFE066"))


def chunks(img, g):
    if g < F_BREAK:
        return
    u = g - F_BREAK
    mx, my, _ = moon_pos(F_BREAK)
    a0 = math.atan2(my - EY, mx - EX)
    for (side, sp, sz, ph) in CHUNK:                      # spread along the Roche circle into a ring
        a = a0 + side * min(2.2, 0.045 * u * sp * (1 + ph))
        rr = RL + (ph - 0.5) * 6 * min(1, u / 8)
        x, y = EX + rr * math.cos(a), EY + rr * math.sin(a)
        if u < 8:                                          # first: big pieces burst out of the Moon
            k = 1 - u / 8
            x, y = x * (1 - k) + (mx + side * 14 * (u / 8) * sp) * k, y * (1 - k) + (my + (ph - 0.5) * 22 * (u / 8)) * k
        if y < 167:
            disk_px(img, x, y, sz * (1.4 if u < 6 else 1.0), C['k'])
            disk_px(img, x, y, sz * (1.4 if u < 6 else 1.0) - 0.6, hexa("#B9BEDA") if ph > 0.4 else hexa("#8E93B6"))


def rain(img, g):
    """one big Moon rock lands on Cosmo's helmet every 14 frames (BONK), pebbles drizzle down"""
    if g < F_BREAK + 2:
        return
    for (ox, ph, sz) in RAIN:
        t = ((g - F_BREAK) * 0.06 + ph) % 1
        x, y = CXc + 14 + ox * 2.2, 66 + 90 * t
        if y < 167:
            disk_px(img, x, y, sz * 0.6 + 0.5, C['k']); disk_px(img, x, y, sz * 0.6, hexa("#A3A8C8"))
    q = (g - F_BREAK) % 14
    if q >= 3:
        t = (q - 3) / 11
        x, y = CXc + 18 * (1 - t), 64 + (CYc - 17 - 64) * t * t
    else:
        x, y = CXc + 5 * q, CYc - 17 - 5 * q + q * q
    disk_px(img, x, y, 4.6, C['k']); disk_px(img, x, y, 3.8, hexa("#B9BEDA")); disk_px(img, x - 1, y + 1, 1.2, hexa("#8E93B6"))


def cosmo_draw(img, g, jack):
    SC = 0.6
    if jack:
        stamp(img, COS["hero"], CXc + 2, CYc - 22, sx=SC * 1.35, sy=SC * 1.35)
        return
    if g < F_BREAK:
        expr = "calm" if g < 30 else ("worry" if g < F_OK + 1 else "shock")
        bob = abs(math.sin(g * 0.9)) * 1.0
        stamp(img, cosmo(expr, g, False), CXc, CYc - bob, rot=-0.12, sx=SC, sy=SC)
        return
    hit = g >= F_BREAK + 14 and (g - F_BREAK) % 14 < 3
    stamp(img, COS["shock"], CXc + (1 if hit and g % 2 else 0), CYc + (2 if hit else 0), rot=-0.1, sx=SC * (1.1 if hit else 1), sy=SC * (0.85 if hit else 1))
    if hit:
        for k in range(5):
            a = k * TAU / 5 + g * 0.4
            sx, sy = CXc + 10 * math.cos(a), CYc - 14 + 4 * math.sin(a)
            if 0 <= sx < LW and 0 <= sy < LH:
                img[int(sy), int(sx)] = C['y']


def scene(g, f):
    jack = g == F_OK
    img = BG.copy()
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 5 == 0:
            img[y, x] = 255
    if jack:                                             # gold + violet rays around the Moon
        mx, my, mr = moon_pos(g)
        ang = np.arctan2(_yy + 0.5 - my, _xx + 0.5 - mx)
        w = np.floor((ang / TAU + 0.5) * 30).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - mx, _yy + 0.5 - my)
        img[w] = hexa("#5B2BC4"); img[~w] = hexa("#2A1466")
        img[w & (rr < 60)] = hexa("#FFB627")
        img[~w & (rr < 52)] = hexa("#7A2FE0")
    roche_circle(img, g, jack, g >= F_BREAK)
    earth(img, g)
    moon(img, g, jack)
    chunks(img, g)
    fishing(img, g, jack)
    rain(img, g)
    cosmo_draw(img, g, jack)
    if jack:
        mx, my, mr = moon_pos(g)
        for (x, y, ck) in CONF:
            if math.hypot(x - mx, y - my) > mr + 6 and math.hypot(x - EX, y - EY) > ER + 3:
                img[y:y + 2, x:x + 2] = C[ck]
    if g > F_OK:                                         # it's getting out of hand: red dusty haze
        hz = cl((g - F_OK) / 60)
        img = img * (1 - 0.22 * hz) + np.array([120, 70, 90]) * 0.22 * hz
    return np.clip(img, 0, 255).astype(np.uint8)


def status(f):
    g = CFG["g_of"](f)
    d = abs(g - F_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "SAVED!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def display(c, f):
    g = CFG["g_of"](f)
    v = dist_km(g)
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
        l1, l2 = "0 OFF · 0 ms · 0 KM", "MOON SAVED!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms · {d * DD:,} KM", f"{d} OFF"
    draw_text(c, l1, l + 36, tp + 40, font(TF_XB, 30), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 66 if ok else 60, 520)), P(GOLD if ok else sc), align="l")
    label = "PERFECT!" if ok else ("PAST THE BREAK LINE" if g > F_OK else "MOON DISTANCE")
    draw_text(c, label, r - 36, tp + 36, font(TF_XB, 26), P("#D3D8F5"), align="r")
    draw_text(c, f"{v:,} km" if g < F_BREAK else "SMASHED", r - 36, tp + 122, font(TF_NUM, 64), P(sc), align="r")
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
    draw_text(c, f"{dist_km(CFG['gmin']):,} km", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "BREAK 18,000", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO CLOSE", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


LEG = (("TODAY", "384,400 km"), ("BREAK LINE", "≈18,000 km"), ("EARTH RADIUS", "6,371 km"))


def legend(c, g):
    ok = g == F_OK
    rrect(c, 40, 340, 1040, 470, 24, P("#0A0820", 0.80 if not ok else 0.9))
    for i, (name, km) in enumerate(LEG):
        x, y = 207 + i * 333, 392
        br = name == "BREAK LINE"
        draw_text(c, name, x, y - 4, font(TF_BLACK if br else TF_XB, 34 if br else 30),
                  P((MINT if ok else GOLD) if br else "#D3D8F5"), track=1)
        draw_text(c, km, x, y + 46, font(TF_XB, 30), P(WHITE if br else "#B9BEDF"))


def title(c, f):
    t1, t2 = "PAUSE BEFORE THE MOON ", "BREAKS"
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
    l2 = "WHO'D SHATTER THE MOON"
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
        sub = "COMMENT YOUR OFF + ms" if fail else ("COSMO REELS IN THE MOON" if g < 24 else "PAUSE ON THE GOLD LINE")
        shadow_text(c, sub, W / 2, 312, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    else:
        shadow_text(c, "COSMO STOPPED REELING!", W / 2, 312, font(TF_XB, 46), MINT, 1, track=2)
    if not fail:
        legend(c, g)
    if g < F_BREAK and not ok:
        a_ = -0.33
        shadow_text(c, "BREAK LINE", (EX + (RL + 9) * math.cos(a_)) * S + 30, (EY + (RL + 9) * math.sin(a_)) * S, font(TF_BLACK, 36), GOLD, 1)
    if ok:
        c.save(); c.translate(W / 2, 1240); c.rotate(-4)
        rrect(c, -340, -78, 340, 78, 28, P("#0A0820", 0.92)); rrect(c, -340, -78, 340, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "MOON SAVED!", 0, -2, font(TF_BLACK, 86), P(GOLD))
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
    if F_BREAK <= g < F_BREAK + 12 and not rw:
        pop(c, "SHATTERED!", W / 2 + 120, 760, back_out(cl((g - F_BREAK + 1) / 3), 2.4), "#FF9A3A", 104)
    if F_BREAK + 14 <= g and (g - F_BREAK - 14) % 28 < 13 and not rw:
        k = back_out(cl(((g - F_BREAK - 14) % 28 + 1) / 3), 2.4)
        msg = ("EARTH GOT RINGS!", "IT'S RAINING MOON!", "SORRY COSMO!")[((g - F_BREAK - 14) // 28) % 3]
        pop(c, msg, W / 2 + 90, 760, k, "#FFD27A", fit_size(msg, TF_BLACK, 92, 820), rot=-5)
    if g >= F_BREAK + 14 and (g - F_BREAK) % 14 < 4 and not rw:
        pop(c, "BONK!", 470, 930, back_out(cl(((g - F_BREAK) % 14 + 1) / 2), 2.4), "#9AE6FF", 70, rot=10)


def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if g < F_OK:
        amp = 1 + 4 * (g / F_OK) ** 2
    elif F_OK < g < F_BREAK:
        amp = 3 + 1.0 * (g - F_OK)
    elif F_BREAK <= g <= F_BREAK + 6:
        amp = 14 * (1 - (g - F_BREAK) / 7)
    elif g > F_BREAK + 6:
        amp = 3 if (g - F_BREAK) % 14 < 3 else 1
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
    if g == F_BREAK and not CFG["rewinding"](f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#FFD27A", 0.30))
    ui(c, f)


def audio_events(A, gf, n):
    prev = None
    for i in range(n):
        g = gf(i)
        t = i / FPS
        rw = prev is not None and g < prev
        if prev is None and g == CFG["gmin"]:
            A.whoosh(t, t + 0.35, g=0.18, lo=300, hi=3000)
        if not rw and g < F_OK:
            A.tick(t, g=0.10, f=1400 + 10 * g)            # reel click, one per frame
        if not rw and g == F_OK:
            A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.06, 2637, g=0.10, dec=0.4)
            A.chime(t + 0.1, 3135.96, g=0.08, dec=0.5)    # sleigh-bell sparkle
        if not rw and F_OK < g < F_BREAK:
            A.beep(t, 300 + 60 * (g - F_OK), 0.03, g=0.07)      # cracking
        if not rw and g == F_BREAK:
            A.thump(t, 0.8, 50, dec=0.40); A.whoosh(t, t + 0.8, g=0.22, lo=200, hi=2400)
        if not rw and g >= F_BREAK + 14 and (g - F_BREAK) % 14 == 0:
            A.thump(t, 0.35, 140, dec=0.12)               # BONK on the helmet
        prev = g


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.07)
    audio_events(A, lambda i: g_of(i), N)
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(2.6 * o) / np.tanh(2.6) * 0.72
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


assert [f for f in range(N) if dist_km(g_of(f)) == D_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
