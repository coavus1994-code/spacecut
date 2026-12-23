"""Pause challenge #13 — Pause When Snowball = Moon (size comparison + Christmas, 12/25).
Cosmo pushes a space snowball that grows 25 km in radius per frame (437 km -> ...). The real Moon floats on the right,
with two gold dashed lines touching its top and bottom. The ONE frame where the snowball radius is 1,737 km
(Moon mean radius 1,737.4 km, NASA) is frame 52 (1.73 s). Pause = Cosmo stops pushing. That frame: gold/violet rays,
the snowball gets a snowman face, a red ribbon and bow, the dashed lines turn thick solid gold, the Moon glows, Cosmo jumps.
Every other frame shows the score: "N OFF · N×33 ms · 25N KM EARLY/LATE".
Miss it -> the snowball keeps growing, drags Cosmo round and round (he is stuck to it), rolls over and swallows the Moon.
Then everything rewinds to frame 0 (last 3 frames = frame 0).
Real: mean radius Pluto 1,188 km, Moon 1,737 km, Mercury 2,440 km (NASA NSSDC). Fiction: snow does not roll up in space;
distances not to scale. All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa
from pause_crush import stamp, cosmo, new

R0, DR, R_OK = 437, 25, 1737       # snowball radius in km
F_OK = (R_OK - R0) // DR           # 52 -> 1.73 s
F_LOCK = 60                        # Cosmo gets stuck to the snowball and is dragged round
F_EAT = 84                         # snowball reaches over the Moon -> MOON GONE!
F_CARD = 66
F_RW = 95
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564

# ---------------------------------------------------------------- geometry (low-res px)
CY = 112.0                         # common centre line
MX, MR = 104.0, 26.0               # the real Moon (right)
KPX = MR / R_OK                    # px per km
SB_L = 21.0                        # snowball left edge before the miss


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


def rad_km(g):
    return R0 + DR * g


def ball(g):
    """snowball centre x, y and radius in low-res px"""
    r = min(rad_km(g) * KPX, 50.0)
    x = min(SB_L + r + min(30.0, 0.7 * max(0, g - F_OK)), 80.0)
    return x, CY, r


def roll(g):                       # rolling angle
    return 0.16 * g + 0.0012 * max(0, g - F_OK) ** 2


_r = random.Random(25)
CONF = [(_r.randrange(2, LW - 2), _r.randrange(52, 166), _r.choice('ympqr')) for _ in range(90)]
TW = [(_r.randrange(LW), _r.randrange(62, 166), _r.random()) for _ in range(16)]
STREAK = [(_r.uniform(0, LW), _r.randrange(64, 164), _r.uniform(0.7, 1.6), _r.randrange(2, 6)) for _ in range(22)]
SPOTS = [(_r.uniform(0.2, 0.85), _r.uniform(0, TAU), _r.choice(("#AFC0E6", "#8FA3D4", "#6B5A4A"))) for _ in range(14)]
PUFF = [(_r.uniform(0, 1), _r.uniform(-1, 1)) for _ in range(18)]
BG = PX.BG.astype(np.float32)
COS = {e: cosmo(e) for e in SPR}


def streaks(img, g, jack):
    """stars streaking left = we are rolling right through space"""
    if jack:
        return
    sp = 1.0 + 0.04 * g
    for (x0, y, v, ln) in STREAK:
        x = (x0 - g * v * sp) % (LW + 10) - 5
        for i in range(ln + int(sp)):
            xi = int(x + i)
            if 0 <= xi < LW:
                img[y, xi] = img[y, xi] * 0.4 + np.array([200, 210, 255]) * 0.6 * (1 - i / (ln + sp + 1))


def moon(img, g, jack):
    disk_px(img, MX, CY, MR + 1, C['k'])
    disk_px(img, MX, CY, MR, hexa("#FFE7A0") if jack else hexa("#C9CCE0"))
    for (dx, dy, r_) in ((-8, -7, 6.0), (9, 6, 4.6), (-6, 12, 3.2), (10, -12, 3.0), (2, 1, 2.2)):
        disk_px(img, MX + dx, CY + dy, r_, hexa("#E8C870") if jack else hexa("#9EA3C4"))


def guides(img, g, jack):
    """gold dashed lines on the Moon's top and bottom, running left over the snowball"""
    for yy in (CY - MR - 0.5, CY + MR + 0.5):
        y = int(round(yy))
        for x in range(4, int(MX)):
            if jack:
                img[y - 3:y + 4, x] = C['k']
                img[y - 2:y + 3, x] = C['Y']
                img[y - 1:y + 2, x] = hexa("#FFF3B0")
            elif (x // 3) % 2 == 0:
                img[y, x] = C['Y']


def snowball(img, g, jack):
    x, y, r = ball(g)
    d = np.hypot(_xx + 0.5 - x, _yy + 0.5 - y)
    img[d <= r + 1] = C['k']
    m = d <= r
    shade = np.clip(((_xx + 0.5 - x) * 0.45 + (_yy + 0.5 - y) * 0.85) / max(r, 1), -1, 1)
    base = np.array([244, 248, 255], np.float32)
    dark = np.array([170, 190, 232], np.float32)
    k = np.clip(shade * 0.8 + 0.1, 0, 1)[..., None]
    img[m] = (base * (1 - k) + dark * k)[m]
    hl = m & (np.hypot(_xx + 0.5 - (x - 0.38 * r), _yy + 0.5 - (y - 0.42 * r)) < 0.22 * r)
    img[hl] = 255
    a0 = roll(g)
    for (rr, a, colr) in SPOTS:                           # lumps and a twig rotate with the roll
        sx, sy = x + rr * r * math.cos(a + a0), y + rr * r * math.sin(a + a0)
        disk_px(img, sx, sy, max(0.7, 0.07 * r), hexa(colr))
    if jack:                                              # snowman face + red ribbon and bow
        for s in (-1, 1):
            disk_px(img, x + s * 0.32 * r, y - 0.22 * r, 0.11 * r, C['k'])
        for i in range(int(0.45 * r)):                    # carrot nose
            w = 0.09 * r * (1 - i / (0.45 * r))
            for j in range(-int(w), int(w) + 1):
                img[int(y + 0.02 * r + j), int(x + i)] = hexa("#FF8A3D")
        for i in range(7):                                # coal smile
            a = math.pi * (0.2 + 0.6 * i / 6)
            disk_px(img, x + 0.42 * r * math.cos(a), y + 0.12 * r + 0.30 * r * math.sin(a), 0.05 * r + 0.4, C['k'])
        band = m & (np.abs(_xx + 0.5 - x) < 0.10 * r)
        img[band] = hexa("#E8344A")
        img[band & (np.abs(_xx + 0.5 - x) < 0.03 * r)] = hexa("#FF8FA3")
        bx, by = x, y - r - 1
        for s in (-1, 1):
            for i in range(8):
                for j in range(-2 - i // 2, 3 + i // 2):
                    img[int(by + j * 0.7), int(bx + s * (i + 2))] = hexa("#E8344A") if abs(j) < 2 + i // 2 else C['k']
        disk_px(img, bx, by, 2.6, C['k']); disk_px(img, bx, by, 1.8, hexa("#FF8FA3"))
    if not jack and g < F_LOCK:                           # loose snow flakes sucked onto the front of the ball
        for (ph, dy) in PUFF[:10]:
            t = (ph + g * 0.13) % 1
            fx, fy = x + r + 2 + 14 * (1 - t), y + dy * r * 0.8 * (1 - t)
            if 0 <= fx < LW:
                img[int(fy), int(fx)] = 255
    if not jack and g < F_LOCK:                           # snow puffs kicked up behind the ball
        for (ph, dy) in PUFF:
            t = (ph + g * 0.11) % 1
            px_, py_ = x - r - 2 - 10 * t, y + r * 0.85 + dy * 3 - 4 * t
            if 0 <= px_ < LW and t < 0.8:
                img[int(py_), int(px_)] = img[int(py_), int(px_)] * 0.3 + 255 * 0.7


def cosmo_draw(img, g, jack):
    x, y, r = ball(g)
    SC = 0.6
    if jack:
        stamp(img, COS["hero"], x - r + 2, y - r - 10, sx=SC * 1.35, sy=SC * 1.35)
        return
    if g < F_OK + 1 or g < F_LOCK:
        expr = "calm" if g < 30 else ("worry" if g < F_OK - 6 else "shock")
        bob = abs(math.sin(g * 0.9)) * 1.6                   # running, pushing with both paws
        cx = x - r - 7.5 + (0.8 if g % 2 else 0)
        stamp(img, cosmo(expr, g, True), cx, y + min(0.3 * r, 5.0) - bob, rot=-0.18, sx=SC, sy=SC)
        return
    u = g - F_LOCK                                           # stuck to the snowball, dragged round
    a = math.pi * 0.9 + roll(g) - roll(F_LOCK)
    cx, cy = x + (r + 5) * math.cos(a), max(74.0, y + (r + 5) * math.sin(a))   # never under the share banner
    stamp(img, COS["shock"], cx, cy, rot=a + math.pi / 2, sx=SC, sy=SC)
    for k in range(3):
        t = ((u * 0.9 + k * 3) % 8) / 8
        sx, sy = cx + (6 + 10 * t) * math.cos(a + 0.8 + k), cy + (6 + 10 * t) * math.sin(a + 0.8 + k)
        if 0 <= sx < LW and 0 <= sy < LH:
            img[int(sy), int(sx)] = hexa("#7FD0FF")


def scene(g, f):
    jack = g == F_OK
    img = BG.copy()
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 5 == 0:
            img[y, x] = 255
    if jack:                                             # gold + violet rays
        x, y, r = ball(g)
        ang = np.arctan2(_yy + 0.5 - CY, _xx + 0.5 - LW / 2)
        w = np.floor((ang / TAU + 0.5) * 30).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - LW / 2, _yy + 0.5 - CY)
        img[w] = hexa("#5B2BC4"); img[~w] = hexa("#2A1466")
        img[w & (rr < 74)] = hexa("#FFB627")
        img[~w & (rr < 66)] = hexa("#7A2FE0")
    streaks(img, g, jack)
    moon(img, g, jack)
    guides(img, g, jack)
    snowball(img, g, jack)
    if jack:
        guides(img, g, jack)
    cosmo_draw(img, g, jack)
    if jack:
        for (x, y, ck) in CONF:
            bx, by, br = ball(g)
            if math.hypot(x - bx, y - by) > br + 10 and math.hypot(x - MX, y - CY) > MR + 6:
                img[y:y + 2, x:x + 2] = C[ck]
    if g > F_OK:                                         # it's getting out of hand: icy blue haze
        cold = cl((g - F_OK) / 60)
        img = img * (1 - 0.25 * cold) + np.array([150, 200, 255]) * 0.25 * cold
    return np.clip(img, 0, 255).astype(np.uint8)


def status(f):
    g = CFG["g_of"](f)
    d = abs(g - F_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "MOON!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


def display(c, f):
    g = CFG["g_of"](f)
    v = rad_km(g)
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
        l1, l2 = "0 OFF · 0 ms · 0 KM", "MOON-SIZED!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms · {d * DR:,} KM", f"{d} OFF"
    draw_text(c, l1, l + 36, tp + 40, font(TF_XB, 30), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 66 if ok else 60, 520)), P(GOLD if ok else sc), align="l")
    label = "PERFECT!" if ok else ("BIGGER THAN THE MOON" if g > F_OK else "SNOWBALL RADIUS")
    draw_text(c, label, r - 36, tp + 36, font(TF_XB, 26), P("#D3D8F5"), align="r")
    draw_text(c, f"{v:,} km", r - 36, tp + 122, font(TF_NUM, 64), P(sc), align="r")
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
    draw_text(c, f"{rad_km(CFG['gmin']):,} km", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "MOON 1,737", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "TOO BIG", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


LEG = (("PLUTO", 1188, "#D9B48F"), ("MOON", 1737, "#C9CCE0"), ("MERCURY", 2440, "#9C8F86"))


def legend(c, g):
    ok = g == F_OK
    rrect(c, 40, 340, 1040, 470, 24, P("#0A0820", 0.80 if not ok else 0.9))
    for i, (name, km, colr) in enumerate(LEG):
        x, y = 210 + i * 330, 392
        moon_ = name == "MOON"
        rr = 34 * km / 2440
        c.drawCircle(x - 70, y + 8, rr, P(GOLD if (moon_ and ok) else colr)); c.drawCircle(x - 70, y + 8, rr, P("#0A0820", stroke=4))
        draw_text(c, name, x + 40, y - 4, font(TF_BLACK if moon_ else TF_XB, 34 if moon_ else 30),
                  P((MINT if ok else GOLD) if moon_ else "#D3D8F5"), track=1)
        draw_text(c, f"{km:,} km", x + 40, y + 46, font(TF_XB, 28), P(WHITE if moon_ else "#B9BEDF"))


def title(c, f):
    t1, t2 = "PAUSE WHEN SNOWBALL = ", "MOON"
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
    l2 = "WHO'D SNOWBALL THE MOON"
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
        sub = "COMMENT YOUR OFF + ms" if fail else ("COSMO ROLLS A SPACE SNOWBALL" if g < 24 else "PAUSE WHEN IT'S MOON-SIZED")
        shadow_text(c, sub, W / 2, 312, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    else:
        shadow_text(c, "COSMO STOPPED PUSHING!", W / 2, 312, font(TF_XB, 46), MINT, 1, track=2)
    if not fail:
        legend(c, g)
    if g < F_EAT and not ok:
        shadow_text(c, "THE MOON", MX * S, (CY + MR) * S + 62, font(TF_BLACK, 36), GOLD if not ok else MINT, 1)
    if ok:
        c.save(); c.translate(W / 2, 1240); c.rotate(-4)
        rrect(c, -340, -78, 340, 78, 28, P("#0A0820", 0.92)); rrect(c, -340, -78, 340, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "MOON-SIZED!", 0, -2, font(TF_BLACK, 86), P(GOLD))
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
    if F_EAT <= g < F_EAT + 14 and not rw:
        pop(c, "MOON GONE!", W / 2 + 60, 1190, back_out(cl((g - F_EAT + 1) / 3), 2.4), "#FF9A3A", 110)
    if F_EAT + 16 <= g and (g - F_EAT - 16) % 30 < 14 and not rw:
        k = back_out(cl(((g - F_EAT - 16) % 30 + 1) / 3), 2.4)
        msg = ("BIGGER THAN MERCURY!", "IT WON'T STOP!", "HELP COSMO!")[((g - F_EAT - 16) // 30) % 3]
        pop(c, msg, W / 2 + 20, 1170, k, "#FFD27A", fit_size(msg, TF_BLACK, 96, 900), rot=-5)
    if F_LOCK <= g < F_LOCK + 12 and not rw:
        pop(c, "WHEEE!", 300, 1190, back_out(cl((g - F_LOCK + 1) / 3), 2.4), "#9AE6FF", 90, rot=8)

def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if g < F_OK:
        amp = 1 + 4 * (g / F_OK) ** 2
    elif F_OK < g < F_EAT:
        amp = 3 + 0.25 * (g - F_OK)
    elif F_EAT <= g <= F_EAT + 6:
        amp = 14 * (1 - (g - F_EAT) / 7)
    elif g > F_EAT + 6:
        amp = 4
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
    if g == F_EAT and not CFG["rewinding"](f):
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
            A.tick(t, g=0.10, f=900 + 14 * g)             # snow crunch, one per frame
        if not rw and g == F_OK:
            A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.06, 2637, g=0.10, dec=0.4)
            A.chime(t + 0.1, 3135.96, g=0.08, dec=0.5)    # sleigh-bell sparkle
        if not rw and F_OK < g < F_EAT:
            A.beep(t, 700 + 30 * (g - F_OK), 0.025, g=0.05)
        if not rw and g == F_EAT:
            A.thump(t, 0.8, 50, dec=0.40); A.whoosh(t, t + 0.8, g=0.22, lo=200, hi=2400)
        if not rw and g > F_EAT and (g - F_EAT) % 8 == 0:
            A.thump(t, 0.3, 60, dec=0.2)                  # rumbling roll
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


assert [f for f in range(N) if rad_km(g_of(f)) == R_OK] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
