"""Quiz + pause #8 — HOW MANY MOONS TO GET HOME?  Cosmo is stuck on the Moon and stacks copies of the Moon into a
tower toward Earth. The counter adds ONE Moon per frame (48 -> 151). Exactly 108 Moons (frame 60 = 2.0 s) is the
ONLY frame where the tower touches Earth: golden road home, Earth lights up with aurora, Cosmo leaps home.
Every other frame shows your score: "N MOONS OFF · N×33 ms EARLY/LATE". Too late -> the tower shoves Earth away,
bends, falls apart, the sky goes dark and a falling Moon flattens Cosmo (only his tail sticks out); then a fast
rewind loops to frame 0.

Facts (NASA NSSDC Moon Fact Sheet): mean Earth-Moon distance 384,400 km (centre to centre), Moon mean radius
1,737.4 km, Earth mean radius 6,371.0 km -> surface-to-surface gap 376,291.6 km / Moon diameter 3,474.8 km = 108.3.
Perigee (363,300 km) ~102 Moons, apogee (405,500 km) ~114 Moons. Same scale on screen: Earth diameter = 3.67 Moons.
Simplified / fiction: the Moon copier and the tower; the gap is the AVERAGE distance; the mini-map is to scale
(1 Moon = 1 low-res px)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, disk_px, sphere_px, LW, LH, S, _xx, _yy
from pause_bh import kick

N0, N_OK = 48, 108
F_OK = 60                     # jackpot frame: exactly 108 Moons (2.0 s)
F_TOP = 78                    # fail card + share banner (78..103 = 26 frames = 0.87 s)
F_RW = 103                    # rewind starts after this frame
N = 118
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi

D = 16                        # Moon diameter, low-res px
ER = D * 6371.0 / 3474.8      # Earth radius on the same scale (29.3 px)
TX, TOPY = 72, 120            # tower axis, tower top surface while the camera follows the top
CX0, CY0 = 30, 96             # Cosmo clinging to the side of the top Moon


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def g_of(f):
    """scene frame: plays forward, then rewinds to 0; never shows the jackpot again while rewinding"""
    f = f % N
    if f <= F_RW:
        return f
    if f >= N - 3:
        return 0
    g = int(round(F_RW * (1 - ss((f - F_RW) / (N - 3 - F_RW)))))
    return 56 if 56 < g <= 64 else g


def shown(f):
    return N0 + g_of(f)


assert [f for f in range(N) if shown(f) == N_OK] == [F_OK]
assert all(g_of(f) == 0 for f in range(N - 3, N))

# ---------------------------------------------------------------- static scenery
_r = random.Random(108)
STARS = [(_r.random() * LW, _r.random() * 400, _r.choice((0.15, 0.3, 0.6))) for _ in range(70)]
CONF = [(_r.randrange(LW), _r.randrange(58, 166), _r.choice('ympqr')) for _ in range(80)]
# Moons that rain down when the tower breaks: (spawn frame, start x offset, vx, spin)
DEBRIS = [(76 + 1.1 * k, _r.uniform(-14, 30), _r.uniform(-1.6, 2.6), _r.uniform(-0.3, 0.3)) for k in range(22)]

MOON_PAL = [hexa(h) for h in ("#3A3D55", "#7C8096", "#B8BCCB", "#E6E8F0")]
CRATER = hexa("#8E92A6")
_mr = random.Random(5)
CRATERS = [(_mr.uniform(-0.55, 0.55), _mr.uniform(-0.55, 0.55), _mr.uniform(0.12, 0.24)) for _ in range(5)]


def moon(img, cx, cy, r, sx=1.0, sy=1.0, seed=0, gold=False, dim=1.0):
    """pixel Moon: 4 light bands, craters, dark outline"""
    x0, x1 = int(max(0, cx - r * sx - 2)), int(min(LW, cx + r * sx + 3))
    y0, y1 = int(max(0, cy - r * sy - 2)), int(min(LH, cy + r * sy + 3))
    if x1 <= x0 or y1 <= y0:
        return
    xx, yy = _xx[y0:y1, x0:x1], _yy[y0:y1, x0:x1]
    dx, dy = (xx + 0.5 - cx) / (r * sx), (yy + 0.5 - cy) / (r * sy)
    d2 = dx * dx + dy * dy
    reg = img[y0:y1, x0:x1]
    inside = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    b = dx * 0.55 - dy * 0.5 + nz * 0.67
    band = np.where(b > 0.72, 3, np.where(b > 0.38, 2, np.where(b > 0.02, 1, 0)))
    for q in range(4):
        reg[inside & (band == q)] = MOON_PAL[q] * dim
    rot = seed * 1.7
    for (a, bb, cr) in CRATERS:
        ax = a * math.cos(rot) - bb * math.sin(rot)
        ay = a * math.sin(rot) + bb * math.cos(rot)
        m = inside & ((dx - ax) ** 2 + (dy - ay) ** 2 <= cr * cr) & (band >= 1)
        reg[m] = CRATER * dim
    edge = (d2 > 1) & (d2 <= ((r + 1.2) / r) ** 2)
    reg[edge] = hexa("#FFC93C") if gold else C['k']
    if gold:
        reg[(d2 > ((r + 1.2) / r) ** 2) & (d2 <= ((r + 2.3) / r) ** 2)] = hexa("#FFF1B0")


def earth_glow(img, k):
    """blue light from Earth (above) grows at a constant rate"""
    if k <= 0:
        return img
    w = np.clip(1 - _yy / 120.0, 0, 1)[..., None] * k
    return img * (1 - 0.45 * w) + hexa("#3C7BFF") * 0.45 * w


def aurora(img, cx, cy, r):
    """aurora curtains over the TOP half of Earth only"""
    dx, dy = _xx + 0.5 - cx, _yy + 0.5 - cy
    rr = np.hypot(dx, dy) / r
    ang = np.arctan2(dy, dx)                                 # top half: ang in (-pi, 0)
    for (b0, b1, base, h) in ((-2.75, -1.75, 1.06, 0.36), (-1.55, -0.40, 1.08, 0.42)):
        t_ = np.clip((ang - b0) / (b1 - b0), 0, 1)
        inarc = (ang > b0) & (ang < b1)
        lo = base + 0.05 * np.sin(t_ * 9.0)
        hi = lo + h * (0.55 + 0.45 * np.sin(math.pi * t_))
        cur = inarc & (rr > lo) & (rr < hi)
        q = np.clip((rr - lo) / (hi - lo + 1e-6), 0, 1)
        fold = np.sin(t_ * 60) > 0.2
        img[cur & (q < 0.6) & fold] = hexa("#7DFFC2")
        img[cur & (q < 0.6) & ~fold] = hexa("#3EE89A")
        img[cur & (q >= 0.6) & (q < 0.85) & (((_xx + _yy) % 2 == 0) | fold)] = hexa("#C8FFE4")
        img[cur & (q >= 0.85) & ((_xx + _yy) % 2 == 0)] = hexa("#FF7AD9")


def earth(img, cx, cy, jack, light):
    sphere_px(img, cx, cy, ER, 0.9 + 0.02 * cy, "earth")
    if jack:
        dd = np.hypot(_xx + 0.5 - cx, _yy + 0.5 - cy)
        ins = dd <= ER
        img[ins] = img[ins] * 0.78 + hexa("#5BFF9A") * 0.22       # lush, glowing green
        ring = (dd > ER + 1.6) & (dd <= ER + 3.4) & (((_xx + _yy) % 2) == 0)
        img[ring] = C['m']
    else:
        dd = np.hypot(_xx + 0.5 - cx, _yy + 0.5 - cy)
        ins = dd <= ER
        img[ins] = img[ins] * (0.55 + 0.25 * light)              # dim until Cosmo reaches it


def cosmo_flat(img, x0, y0, f):
    """Cosmo flattened under a Moon: only his (big) tail sticks out and flaps hard"""
    ph = (f // 2) % 3                                        # 3-pose flap
    curl = (-4, 0, 4)[ph]
    for k in range(14):                                      # thick tail, 3 px wide, curling at the tip
        u = k / 13
        x = int(x0 - k)
        y = int(y0 - 2 - 9 * u * u - curl * u * u)
        img[y - 1:y + 2, x - 1:x + 2] = C['k']
    for k in range(14):
        u = k / 13
        x = int(x0 - k)
        y = int(y0 - 2 - 9 * u * u - curl * u * u)
        img[y:y + 1, x - 1:x + 1] = C['o'] if k < 11 else C['c']
        img[y - 1, x] = C['w'] if k < 11 else C['c']
    for (dx, dy) in ((-2, 2), (2, 2)):                       # boots sticking out under the Moon
        img[y0 + dy:y0 + dy + 3, x0 + 8 + 10 * (dx > 0) + dx:x0 + 12 + 10 * (dx > 0) + dx] = C['S']


def scene(f):
    g = g_of(f)
    n = N0 + g
    jack = g == F_OK
    img = BG.astype(np.float32)
    # ---------------------------------------------------------------- camera
    if g <= F_OK:
        top = TOPY                                           # camera follows the growing top
        cam = n * D
    else:
        top = TOPY - (g - F_OK) * D                          # camera stops; the tower keeps growing up and out
        cam = N_OK * D
    if jack:
        img = img * 0.6 + hexa("#0E5A5A") * 0.4                # sky turns teal
    # stars scroll down while we climb (parallax)
    for (sx, sy, w) in STARS:
        y = int((sy + cam * w) % 400) - 80
        x = int(sx)
        if 0 <= y < LH and 0 <= x < LW:
            img[y, x] = (205, 210, 245) if w > 0.3 else (130, 136, 190)
            if g <= F_OK and w > 0.3 and y > 0:
                img[max(0, y - 2):y, x] = (110, 116, 170)
    img = earth_glow(img, (g / F_OK if g <= F_OK else max(0.0, 1 - (g - F_OK) / 8)) * (1 if not jack else 1.3))
    # ---------------------------------------------------------------- Earth
    ey = top - ER                                            # Earth's bottom rests exactly on the tower top
    ey_free = TOPY - (N_OK - n) * D - ER                     # before contact: Earth hangs where it is
    if g <= F_OK:
        ey = ey_free
    if ey + ER > -2 and ey - ER < LH:
        earth(img, TX, ey, jack, cl(g / F_OK))
        if jack:
            aurora(img, TX, ey, ER)
    # ---------------------------------------------------------------- tower
    bend = cl((g - 70) / 26) ** 1.6 if g > 70 else 0.0
    gone = 0.0 if g < 76 else (g - 76) * 6.5               # px of tower height (from screen top) already fallen
    i = n
    while True:
        y = top + (n - i + 0.5) * D
        if y - D > LH:
            break
        if i < 1:
            break
        if y + D / 2 >= -4:
            h = cl((TOPY - y) / 150.0)
            xo = 46 * bend * h * h
            if not (g >= 76 and y < gone - 20):
                sq = (1.18, 0.8) if (i == n and g <= F_OK and not jack) else (1.0, 1.0)
                moon(img, TX + xo, y, D / 2, sq[0], sq[1], seed=i, gold=jack,
                     dim=1.0 - 0.35 * cl((g - 76) / 25))
        i -= 1
    # fresh Moon pops out of Cosmo's copier on the top (one per frame)
    if g < F_OK:
        cy = top + D / 2
        for a in np.linspace(0, TAU, 16, endpoint=False):
            x, y = int(TX + (D / 2 + 3) * math.cos(a)), int(cy + (D / 2 + 3) * math.sin(a))
            if 0 <= x < LW and 0 <= y < LH and (int(a * 10) + g) % 2 == 0:
                img[y, x] = (255, 255, 255)
    if jack:                                                 # golden link where the tower meets Earth
        img[top - 2:top + 2, TX - 9:TX + 10] = C['k']
        img[top - 1:top + 1, TX - 8:TX + 9] = C['Y']
        img[top - 1, TX - 8:TX + 9] = hexa("#FFF6C8")
        for (x, y) in ((TX - 13, top - 3), (TX + 13, top - 1), (TX - 11, top + 4)):
            img[y, x - 2:x + 3] = C['y']; img[y - 2:y + 3, x] = C['y']
    # falling debris Moons (tower breaks)
    for (s0, x0, vx, spin) in DEBRIS:
        if g >= s0 and g <= F_RW + 1:
            t_ = g - s0
            x = TX + 30 + x0 + vx * t_ * 2.0
            y = -8 + 1.8 * t_ + 0.42 * t_ * t_
            if -12 < y < LH + 12:
                moon(img, x, y, D / 2, seed=int(s0 * 3), dim=0.8)
    # ---------------------------------------------------------------- Cosmo
    if jack:
        spr = SPR["hero"]
        x0, y0 = 2, 56                                       # big leap: high in the air beside Earth
        for k in range(5):                                   # jump streaks from where he was
            x = x0 + 12 + 4 * k
            img[y0 + 54:y0 + 66 + 3 * k, x] = C['y'] if k % 2 == 0 else C['w']
        blit(img, spr, x0, y0)
        for (x, y, ck) in CONF:
            if not (x0 - 2 <= x <= x0 + 38 and y0 - 2 <= y <= y0 + 52) and math.hypot(x - TX, y - ey) > ER + 4:
                img[y:y + 2, x:x + 1] = C[ck]
    elif g <= F_OK:
        spr = kick(SPR["worry"], f) if g % 6 < 3 else SPR["worry"]
        bob = (0, 1, 1, 0)[g % 4]
        blit(img, spr, CX0, CY0 + bob)
        # Moon copier in the right paw, aimed at the top
        hx, hy = CX0 + 30, CY0 + bob + 36
        img[hy - 4:hy + 2, hx:hx + 4] = C['k']; img[hy - 3:hy + 1, hx + 1:hx + 3] = hexa("#C9CCE8")
        img[hy - 6:hy - 4, hx + 1:hx + 3] = C['y'] if g % 2 == 0 else C['Y']
        fl = 3 if g % 2 == 0 else 2                          # muzzle flash
        img[hy - 7 - fl:hy - 5, hx + 2] = (255, 255, 255)
        img[hy - 6, hx + 2 - fl:hx + 3 + fl] = (255, 255, 255)
        for k in range(0, 40, 2):                            # beam to the top Moon
            y = hy - 6 - k
            x = hx + 2 + k // 8
            if y < top - D + 4:
                break
            img[y, x:x + 2] = C['y'] if (k // 2 + g) % 2 == 0 else C['Y']
    else:
        squash_at = 88
        if g < squash_at:
            spr = SPR["shock"]
            sh = (1, -1)[g % 2]
            blit(img, spr, CX0 + sh, CY0)
        else:
            # flattened under a Moon stuck to the tower side; only the tail flaps
            pass                                             # drawn after the darkening (stays readable)
            if g < squash_at + 4:
                for (x, y) in ((CX0 + 2, CY0 + 34), (CX0 + 40, CY0 + 36)):
                    img[y, x - 3:x + 4] = C['y']; img[y - 2:y + 3, x] = C['y']
    dk = 0.6 * cl((g - 76) / 25)                             # the sky goes dark as the tower falls apart
    if dk > 0:
        img = img * (1 - dk) + hexa("#02030C") * dk
    if g > F_OK and g >= 88:
        moon(img, CX0 + 20, CY0 + 44, D / 2 + 3, 1.25, 0.8, seed=3, dim=1.1)
        cosmo_flat(img, CX0 + 4, CY0 + 50, f)
    return np.clip(img, 0, 255).astype(np.uint8)


def _clean_bg():
    g = PX.BG.copy()
    for y in range(18, 56):                                  # no fixed stars behind the title
        for par in (0, 1):
            vals, cnt = np.unique(g[y, par::2], axis=0, return_counts=True)
            base = vals[np.argmax(cnt)]
            g[y, par::2] = base
    return g


BG = _clean_bg()


# ---------------------------------------------------------------- crisp UI
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564


def status(f):
    v, g = shown(f), g_of(f)
    d = abs(v - N_OK)
    if f > F_RW and g > 0:
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "HOME!", MINT
    if d <= 3:
        return "SO CLOSE!", GOLD
    return ("TOO SHORT", "#9AD0FF") if v < N_OK else ("TOO TALL", "#FF7A5C")


def panel(c, f):
    v, g = shown(f), g_of(f)
    d = abs(v - N_OK)
    st, sc = status(f)
    ok = f == F_OK
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.75, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.95)); rrect(c, l, tp, r, b, 30, P(MINT if ok else "#5B4BB0", stroke=7 if ok else 4))
    ms = int(round(d * 1000 / FPS))
    if st == "REWIND":
        l1, l2 = "ONE MORE TRY?", "REWIND"
    elif ok:
        l1, l2 = "SEND THIS TO A FRIEND · BET THEY MISS", "HOME! 0 OFF · 0 ms"
    else:
        l1, l2 = f"{st} · {ms} ms {'EARLY' if v < N_OK else 'LATE'}", f"{d} MOON{'S' if d != 1 else ''} OFF"
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, fit_size(l1, TF_XB, 32, 540)), P(GOLD if ok else WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 70, 600)), P(sc), align="l")
    draw_text(c, "MOONS STACKED", r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r")
    draw_text(c, f"{v}", r - 36, tp + 120, font(TF_NUM, 82), P(sc if st != "REWIND" else "#C9CCE8"), align="r")
    x0, x1, y = l + 40, r - 40, tp + 154
    xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13),
                lin_grad(x0, 0, x1, 0, ["#4F8BFF", "#58B8FF", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"]))
    c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    if st != "REWIND":                                       # hidden while rewinding (never crosses EARTH backwards)
        mx = lerp(x0, x1, g / (2 * F_OK)) if g <= 2 * F_OK else x1
        if ok:
            c.drawCircle(mx, y, 34, P(MINT, 0.9, blur=10))
        c.drawCircle(mx, y, 25, P(WHITE)); c.drawCircle(mx, y, 25, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30)
    draw_text(c, "48", x0 - 4, b - 12, fs, P("#B9D6FF"), align="l")
    draw_text(c, "EARTH", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO TALL", x1 + 4, b - 12, fs, P("#FFB9A6"), align="r")


def minimap(c, f):
    """to scale: 1 Moon = 8 screen px; Moon at the bottom, Earth 108 Moons above"""
    g = g_of(f)
    n = N0 + g
    xm, yb = 116, 1200
    ye = yb - N_OK * 8
    rrect(c, xm - 34, ye - 64, xm + 34, yb + 56, 26, P("#0A0820", 0.55))
    c.drawLine(xm, ye, xm, yb, P("#5B4BB0", stroke=10))
    top = max(yb - n * 8, ye - 44)
    over = n > N_OK
    c.drawLine(xm, yb, xm, max(top, ye) if not over else top, P("#D7DAE8", stroke=18))
    if over:
        c.drawLine(xm, ye, xm, top, P("#FF4E4E", stroke=18))
    c.drawCircle(xm, yb + 14, 18, P("#D7DAE8")); c.drawCircle(xm, yb + 14, 18, P("#140F2E", stroke=4))
    ok = f == F_OK
    c.drawCircle(xm, ye - 24, 30 if ok else 24, P("#7EF0C8" if ok else "#3C7BFF", 0.55, blur=12))
    c.drawCircle(xm, ye - 24, 22, P("#3C8BFF")); c.drawCircle(xm - 5, ye - 28, 8, P("#4CD98A"))
    c.drawCircle(xm, ye - 24, 22, P("#140F2E", stroke=4))
    draw_text(c, "TO", xm, yb + 66 + 6, font(TF_XB, 20), P("#C9CCE8"), track=1)
    draw_text(c, "SCALE", xm, yb + 90 + 6, font(TF_XB, 20), P("#C9CCE8"), track=1)


def ui(c, f):
    g = g_of(f)
    ok = f == F_OK
    ft = font(TF_BLACK, fit_size("HOW MANY MOONS", TF_BLACK, 104, 980))
    shadow_text(c, "HOW MANY ", W / 2 - ft.measureText("MOONS") / 2, 222, ft, WHITE, 1)
    shadow_text(c, "MOONS", W / 2 + ft.measureText("HOW MANY ") / 2, 222, ft, GOLD, 1)
    shadow_text(c, "TO GET HOME?", W / 2, 330, ft, WHITE, 1)
    fail = F_TOP <= f <= F_RW
    if not fail and not ok:
        al = 1 - cl((g - 49) / 3) if f <= F_RW else 1.0      # fade out before Earth comes down over the text
        if al > 0:
            sub = "COSMO IS STUCK ON THE MOON"
            shadow_text(c, sub, W / 2, 396, font(TF_XB, fit_size(sub, TF_XB, 38, 720)), "#E4E6FA", al, track=2)
            rule = "PAUSE THE MOMENT IT TOUCHES EARTH"
            shadow_text(c, rule, W / 2, 450, font(TF_BLACK, fit_size(rule, TF_BLACK, 42, 740)), GOLD, al, track=1)
    if not ok:
        minimap(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 140, 1622, 25, P("#0A0820", 0.85))
        shadow_text(c, "108 MOONS! YOU GOT HIM HOME", W / 2 + 60, 404, font(TF_BLACK, fit_size("108 MOONS! YOU GOT HIM HOME", TF_BLACK, 52, 820)), MINT, 1)
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    panel(c, f)
    if fail:
        k = back_out(cl((f - F_TOP + 1) / 4))
        c.save(); c.translate(W / 2, 440); c.scale(k, k)
        rrect(c, -450, -100, 450, 100, 32, P("#0A0820", 0.94)); rrect(c, -450, -100, 450, 100, 32, P(GOLD, stroke=7))
        draw_text(c, "SEND THIS TO A FRIEND", 0, -14, font(TF_BLACK, 66), P(GOLD))
        l2 = "WHO'D OVERSTACK THE MOON"
        draw_text(c, l2, 0, 60, font(TF_BLACK, fit_size(l2, TF_BLACK, 58, 830)), P(WHITE))
        c.restore()
        k = back_out(cl((f - F_TOP + 1) / 5))
        c.save(); c.translate(560, 650); c.rotate(-4); c.scale(k, k)
        rrect(c, -400, -84, 400, 84, 24, P("#0A0820", 0.92)); rrect(c, -400, -84, 400, 84, 24, P("#FF7A5C", stroke=7))
        t1 = "TOO TALL · TOWER FELL"
        draw_text(c, t1, 0, -8, font(TF_BLACK, fit_size(t1, TF_BLACK, 62, 720)), P("#FF7A5C"))
        draw_text(c, "COMMENT YOUR GUESS + MOONS OFF", 0, 50, font(TF_BOLD, fit_size("COMMENT YOUR GUESS + MOONS OFF", TF_BOLD, 34, 720)), P(WHITE), track=1)
        c.restore()


def splat(c, f):
    g = g_of(f)
    if 88 <= g <= F_RW and f <= F_RW:
        k = back_out(cl((g - 87) / 4), 2.4)
        c.save(); c.translate((CX0 + 22) * S, (CY0 + 30) * S); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "SPLAT!", 0, 0, font(TF_BLACK, 96), "#FF7A5C", 1)
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    g = g_of(f)
    img = scene(f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if F_OK < g <= F_OK + 5:
        amp = 10 * (1 - (g - F_OK) / 6)
    elif 76 <= g <= 92 and f <= F_RW:
        amp = 4 + 6 * ((g - 76) % 4 == 0)
    elif g == 88:
        amp = 14
    sx_, sy_ = amp * (1 if f % 2 else -1), amp * 0.6 * (1 if f % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        c.scale(1.02, 1.02)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if f == F_OK:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#E8FFF4", 0.10))
    splat(c, f)
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(65.41, 98.0, 130.81, 196.0), gain=0.08)
    for g in range(0, F_OK):                                  # one pop per Moon, pitch climbs toward Earth
        A.beep(g / FPS, 420 + 9 * g, 0.025, g=0.06 if g % 2 else 0.045)
    A.whoosh(0.0, F_OK / FPS, g=0.12, lo=600, hi=3000)
    A.chime(F_OK / FPS, 1318.5, g=0.34, dec=0.32)            # 'ding' exactly at 108 Moons
    A.chime(F_OK / FPS, 1975.5, g=0.18, dec=0.5)
    A.chime(F_OK / FPS, 659.25, g=0.16, dec=0.6)
    for g in range(F_OK + 1, 76, 2):                          # over-stacking: creaks
        A.tick(g / FPS, g=0.10, f=900 - 10 * (g - F_OK))
    A.rumble(70 / FPS, F_RW / FPS, g=0.30, env=lambda u: np.sin(np.pi * np.minimum(1, u * 1.3)))
    for k in range(8):                                        # Moons crashing down
        A.thump((78 + 3 * k) / FPS, 0.20, 70 - 3 * k, dec=0.25)
    A.thump(88 / FPS, 0.36, 50, dec=0.4)                       # SPLAT on Cosmo
    A.sweep(F_RW / FPS, (N - 3) / FPS, 400, 2200, g=0.06, saw=True)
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
