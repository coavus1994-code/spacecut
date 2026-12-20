"""Pause challenge #10 — Cosmo runs Saturn a bath (density + pause). Pause = Cosmo shuts the tap.
Saturn's mean density is 0.687 g/cm3, less than water (1.000), so a solid ball of that density floats once 68.7 % of
its volume is under water. For a sphere that is a water depth of x = 0.627 of its height (x^2 (3 - 2x) = 0.687),
shown rounded to 63 %. The water rises 1 % of Saturn's height per frame (11 % -> ...), so the float is ONE frame
(1.73 s). Every other frame shows your score: "N% OFF · N×33 ms EARLY/LATE".
Miss it -> the tub overflows at 71 %, the bathroom floods, the screen goes dark blue, Saturn bobs up to the ceiling and
Cosmo floats off with his helmet full of water and a fish swimming in it; then everything rewinds to frame 0.
Simplified: the giant tub and the rubber duck are fiction; Saturn is treated as a solid ball with its mean density
(the real planet is gas and liquid and would not keep its shape), the rings' weight is ignored.
All state is a function of the frame number (deterministic, fixed seeds)."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, disk_px, LW, LH, S, _xx, _yy
from pause_goldi import hexa
from pause_crush import stamp, cosmo, new

V0, V_OK, V_RIM = 11, 63, 71      # water depth in % of Saturn's height
F_OK = V_OK - V0                  # 52 -> 1.73 s, the one frame where Saturn floats
F_SPILL = V_RIM - V0              # 60 -> the tub overflows
F_CARD = 66                       # fail card + share banner
F_RW = 95                         # rewind starts (YouTube)
N = 110
DUR = (N + 0.5) / FPS
TAU = 2 * math.pi
FLOAT_X = 0.6274                  # depth fraction at which a 0.687 g/cm3 sphere floats

# ---------------------------------------------------------------- geometry (low-res px)
R = 22.0                          # Saturn's radius
D = 2 * R
TX0, TX1, TB = 26, 121, 158       # tub inner left/right, inner bottom
RIM_Y = TB - V_RIM / 100 * D      # 131
SX, SY = 73.0, TB - R             # Saturn resting centre
FLOOR = 163
ROOM_TOP = 96                     # how high the flood climbs (stays under the share banner)
SC = 0.66
CX, CY = 11.0, FLOOR - 8 - 25 * 0.66   # Cosmo on his stool
SPOUT = (TX0 + 9, 121)
PX0, PX1, PY0, PY1 = 62, 1018, 1346, 1564      # bottom instrument panel (same as the breakout videos)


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


def tub_level_y(g):
    """water surface in the tub (low-res y, float)"""
    return TB - min(val(g), V_RIM) / 100 * D


def room_level_y(g):
    """flood water surface in the room, None before the spill"""
    if g < F_SPILL:
        return None
    u = g - F_SPILL
    y = FLOOR + 3 - 2.4 * u
    if y >= ROOM_TOP:
        return y
    u0 = (FLOOR + 3 - ROOM_TOP) / 2.4                     # then it keeps creeping up slowly (long IG cut)
    return max(ROOM_TOP - 16, ROOM_TOP - 0.12 * (u - u0))


def surface_y(g):
    t = tub_level_y(g)
    r = room_level_y(g)
    return t if r is None else min(t, r)


def saturn_c(g):
    """Saturn's centre: rests on the tub floor until the float frame, then rides the water up"""
    if g < F_OK:
        wob = (1 if g % 2 else -1) * (0.6 if g >= 40 else 0)
        return SX + wob, SY
    if g == F_OK:
        return SX, SY - 9                                  # the pop up out of the water
    fy = surface_y(g) + FLOAT_X * D - R
    cy = min(SY, fy) + 0.8 * math.sin(g * 0.5)
    cx = SX + (6 * math.sin((g - 75) * 0.07) if g > 75 else 0)
    return cx, max(cy, ROOM_TOP + 6)


# ---------------------------------------------------------------- sprites / deterministic randomness
_r = random.Random(22)
CONF = [(_r.randrange(2, LW - 2), _r.randrange(52, 166), _r.choice('ympqr')) for _ in range(90)]
TW = [(_r.randrange(LW), _r.randrange(48, 120), _r.random()) for _ in range(14)]
BUB = [(_r.uniform(4, LW - 4), _r.uniform(0, 1), _r.uniform(0.5, 1.4)) for _ in range(26)]
SPL = [(_r.uniform(-1, 1), _r.uniform(0.6, 1.3)) for _ in range(22)]
BG = PX.BG.astype(np.float32)

SAT_BANDS = [hexa(h) for h in ("#B8894A", "#D9AE62", "#E8C77A", "#F6E2AE")]
RING_C = [hexa(h) for h in ("#8E7346", "#C9AC72", "#E8D3A0")]
WATER = hexa("#3FA9F5")
DUCK = ["..yy...",
        ".yyky..",
        ".yyyyoo",
        "yyyyyy.",
        "yyyyyy.",
        ".yyyy.."]


def duck_spr():
    rgb, m = new(len(DUCK), len(DUCK[0]))
    pal = {'y': hexa("#FFE066"), 'k': hexa("#140F2E"), 'o': hexa("#FF8A3D")}
    for y, row in enumerate(DUCK):
        for x, ch in enumerate(row):
            if ch in pal:
                rgb[y, x] = pal[ch]; m[y, x] = True
    return rgb, m


DUCK_S = duck_spr()


def fishbowl(g, nfish=1):
    """Cosmo's helmet full of water with fish swimming in it"""
    grid = SPR["shock"].copy()
    grid[grid == 'G'] = 'Q'
    rgb, m = new(*grid.shape)
    for k, colr in C.items():
        rgb[grid == k] = colr
    m[:] = grid != '.'
    for i in range(nfish):
        fx = 19 + (8 - i) * math.sin(g * 0.32 + i * 2.1)
        fy = 6 + 2 * i % 6 + 1.5 * math.sin(g * 0.5 + i)
        d = 1 if math.cos(g * 0.32 + i * 2.1) > 0 else -1
        x, y = int(fx), int(fy)
        for (dx, dy, colr) in ((0, 0, "#FF8A3D"), (d, 0, "#FF8A3D"), (-d, 0, "#FFB27A"), (-2 * d, -1, "#FF4E4E"),
                               (-2 * d, 1, "#FF4E4E"), (d, -1, "#140F2E")):
            if 0 <= y + dy < grid.shape[0] and 0 <= x + dx < grid.shape[1] and m[y + dy, x + dx]:
                rgb[y + dy, x + dx] = hexa(colr)
    for k in range(3):                                    # bubbles inside the helmet
        bx, by = 12 + 7 * k, int(14 - ((g * 0.6 + k * 4) % 12))
        if m[by, bx]:
            rgb[by, bx] = hexa("#E3F4FF")
    return rgb, m


COS = {e: cosmo(e) for e in SPR}


# ---------------------------------------------------------------- drawing
def saturn(img, cx, cy, jack, front):
    """front=False draws the back half of the rings + the planet, front=True the front half of the rings"""
    dx, dy = _xx + 0.5 - cx, _yy + 0.5 - cy
    tilt = -0.18
    u = dx * math.cos(tilt) + dy * math.sin(tilt)
    v = -dx * math.sin(tilt) + dy * math.cos(tilt)
    re = np.hypot(u, v / 0.30)
    ring = (re >= 1.30 * R) & (re <= 2.1 * R) & ~((re > 1.78 * R) & (re < 1.86 * R))
    side = (v > 0) if front else (v <= 0)
    rc = np.where(re < 1.55 * R, 0, np.where(re < 1.78 * R, 2, 1))
    for q in range(3):
        colr = RING_C[q] if not jack else lerp(RING_C[q], hexa("#FFE7A0"), 0.5)
        img[ring & side & (rc == q)] = colr
    if front:
        return
    d2 = (dx / R) ** 2 + (dy / R) ** 2
    inn = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    b = (dx / R) * -0.45 + (dy / R) * -0.5 + nz * 0.74
    band = np.where(b > 0.82, 3, np.where(b > 0.45, 2, np.where(b > 0.08, 1, 0)))
    lat = dy / R
    stripes = (np.sin(lat * 11 + 0.6) > 0.55)
    for q in range(4):
        m = inn & (band == q)
        img[m] = SAT_BANDS[q]
        img[m & stripes] = SAT_BANDS[max(0, q - 1)] * 0.95
    rr = np.sqrt(d2)
    img[(rr > 1) & (rr <= 1 + 1.2 / R)] = C['k']
    # ring shadow across the planet
    img[inn & (np.abs(v - 0.5) < 1.0) & (re > 1.32 * R)] = SAT_BANDS[0] * 0.8


def tub(img, jack):
    wall = hexa("#F4F6FF"); shade = hexa("#A9B1D6"); edge = C['k']
    x0, x1, yb = TX0 - 3, TX1 + 3, TB + 3
    ry = int(round(RIM_Y))
    img[ry - 1:yb + 1, x0 - 1:TX0 + 1] = edge; img[ry:yb, x0:TX0] = wall; img[ry:yb, TX0 - 1] = shade
    img[ry - 1:yb + 1, TX1 - 1:x1 + 1] = edge; img[ry:yb, TX1:x1] = wall; img[ry:yb, x1 - 1] = shade
    img[TB - 1:yb + 1, x0 - 1:x1 + 1] = edge; img[TB:yb, x0:x1] = wall; img[yb - 1, x0:x1] = shade
    img[ry - 2:ry, x0 - 2:TX0 + 2] = wall; img[ry - 2:ry, TX1 - 2:x1 + 2] = wall           # rolled rims
    if jack:
        img[ry - 2:ry, x0 - 2:TX0 + 2] = C['Y']; img[ry - 2:ry, TX1 - 2:x1 + 2] = C['Y']
    for fx in (x0 + 4, x1 - 6):                                                               # claw feet
        img[yb:yb + 4, fx:fx + 3] = edge; img[yb:yb + 3, fx + 1:fx + 2] = hexa("#FFB627")


def faucet(img, g, running, jack):
    pipe = hexa("#C3C8D6"); dark = C['k']
    img[SPOUT[1] - 5:int(RIM_Y) - 1, TX0 - 4:TX0] = dark; img[SPOUT[1] - 4:int(RIM_Y) - 1, TX0 - 3:TX0 - 1] = pipe
    img[SPOUT[1] - 5:SPOUT[1] - 1, TX0 - 4:SPOUT[0] + 2] = dark; img[SPOUT[1] - 4:SPOUT[1] - 2, TX0 - 3:SPOUT[0] + 1] = pipe
    img[SPOUT[1] - 2:SPOUT[1] + 1, SPOUT[0] - 1:SPOUT[0] + 2] = dark
    # handle wheel on top, spokes turn while it runs
    hx, hy = TX0 - 2, SPOUT[1] - 8
    disk_px(img, hx + 0.5, hy + 0.5, 3.6, dark)
    disk_px(img, hx + 0.5, hy + 0.5, 2.6, C['Y'] if jack else C['r'])
    a = (g * 0.7) if running else 0.0
    for k in range(2):
        ca, sa = math.cos(a + k * math.pi / 2), math.sin(a + k * math.pi / 2)
        for t in (-2, -1, 0, 1, 2):
            img[int(round(hy + t * sa)), int(round(hx + t * ca))] = hexa("#FFF6C8")
    img[hy + 3:SPOUT[1] - 4, hx:hx + 1] = dark


def stream(img, g, yw, jack):
    x = SPOUT[0]
    y0 = SPOUT[1] + 1
    y1 = int(yw)
    if y1 <= y0:
        return
    for y in range(y0, y1):
        c1 = C['Y'] if jack else (hexa("#9AE6FF") if (y + 2 * g) % 4 < 2 else hexa("#4CC3FF"))
        img[y, x - 1:x + 1] = c1
        img[y, x - 2] = C['k'] if not jack else C['Y']
        img[y, x + 1] = C['k'] if not jack else C['Y']
    for k in range(3):                                    # splash where it hits
        sx = x + (k - 1) * 3 + (g % 2)
        if 0 <= y1 - 1 < LH:
            img[y1 - 1 - (k % 2), sx] = hexa("#E3F4FF")


def floor(img, dk=0.0):
    for x in range(0, LW, 6):
        img[FLOOR:168, x:x + 3] = hexa("#3A3D86")
        img[FLOOR:168, x + 3:x + 6] = hexa("#2A2C6E")
    img[FLOOR, :] = C['k']
    # Cosmo's stool
    sx0, sx1, sy = 1, 20, int(round(CY + 25 * SC))
    img[sy:sy + 2, sx0:sx1] = C['k']; img[sy:sy + 1, sx0 + 1:sx1 - 1] = hexa("#FF8FA3")
    img[sy + 2:FLOOR, sx0 + 2:sx0 + 4] = C['k']; img[sy + 2:FLOOR, sx1 - 4:sx1 - 2] = C['k']


# ---------------------------------------------------------------- the frame
def scene(g, f):
    v = val(g)
    jack = g == F_OK
    late = g > F_OK
    spilled = g >= F_SPILL
    img = BG.copy()
    for (x, y, ph) in TW:
        if (g // 3 + int(ph * 7)) % 5 == 0:
            img[y, x] = 255
    scx, scy = saturn_c(g)
    if jack:                                              # gold + violet rays fill the sky
        ang = np.arctan2(_yy + 0.5 - scy, _xx + 0.5 - scx)
        w = np.floor((ang / TAU + 0.5) * 28).astype(int) % 2 == 0
        rr = np.hypot(_xx + 0.5 - scx, _yy + 0.5 - scy)
        sky = _yy < FLOOR
        img[w & sky] = hexa("#5B2BC4"); img[~w & sky] = hexa("#2A1466")
        img[w & sky & (rr < 62)] = hexa("#FFB627")
        img[~w & sky & (rr < 54)] = hexa("#7A2FE0")
    floor(img)
    saturn(img, scx, scy, jack, front=False)
    tub(img, jack)
    saturn(img, scx, scy, jack, front=True)
    faucet(img, g, True, jack)
    yw = surface_y(g)
    stream(img, g, min(yw, TB), jack)
    if jack:
        stamp(img, DUCK_S, scx + 1.5 * R, scy - 6, sx=3.2, sy=3.2)          # rubber duck rides the rings
        for (a_, w) in SPL:                                            # splash crown
            x = scx + a_ * (R + 6)
            y = yw - 4 - 10 * w * (1 - abs(a_) ** 2)
            if 0 <= x < LW and 0 <= y < LH:
                img[int(y):int(y) + 2, int(x):int(x) + 2] = hexa("#E3F4FF")
                img[int(y) + 2:int(y) + 3, int(x):int(x) + 2] = hexa("#4CC3FF")
    elif late and v <= V_RIM + 2:                                       # ring lifts above the rim: creak drops
        pass
    # Cosmo
    ch = 50 * SC
    if jack:
        stamp(img, COS["hero"], CX + 2, CY - 16, sx=SC, sy=SC)
        for (x, y, ck) in CONF:
            if math.hypot(x - scx, y - scy) > 2.3 * R and y > 50:
                img[y:y + 2, x:x + 2] = C[ck]
    elif not late:
        expr = "calm" if g < 24 else ("worry" if g < 42 else "shock")
        hop = (g % 6 < 3) * 1 if g > 0 else 0
        stamp(img, cosmo(expr, g, g >= 42), CX, CY - hop, sx=SC, sy=SC)
    elif not spilled:                                     # frozen in horror, shaking
        stamp(img, COS["shock"], CX + (1 if g % 2 else -1), CY, sx=SC, sy=SC)
    else:
        u = g - F_SPILL
        ry = room_level_y(g)
        q = cl(u / 16)
        x = lerp(CX, 24 + 13 * math.sin(u * 0.09), ss(q))
        y = max(min(CY, ry - 6), 94) + 2 * math.sin(u * 0.4)      # stays below the share banner
        rot = 0.35 * math.sin(u * 0.21) * q
        nfish = 1 + min(4, max(0, (u - 40) // 24)) if u >= 8 else 0
        spr = fishbowl(g, nfish) if u >= 8 else COS["shock"]
        stamp(img, spr, x, y, rot=rot, sx=SC, sy=SC)
        for k in range(3):                                # bubbles out of the helmet
            by = y - 16 - ((u * 0.8 + k * 5) % 15)
            if ry < y - 10 and by > ry:
                img[int(by), int(x + 5 + k)] = hexa("#E3F4FF")
    # flood darkening (scene pixels only; water tint is added in hi-res)
    if spilled:
        u = g - F_SPILL
        dk = 0.10 + 0.32 * cl(u / 40) + 0.18 * cl((u - 40) / 110)
        img = img * (1 - dk) + hexa("#05030F") * dk
        for (bx, ph, sp) in BUB:                          # rising bubbles in the flood
            ry = room_level_y(g)
            by = FLOOR - ((u * sp * 1.6 + ph * 100) % max(1.0, FLOOR - ry))
            if by > ry + 1:
                img[int(by), int(bx)] = hexa("#BFEFFF")
    return np.clip(img, 0, 255).astype(np.uint8)


def water(big, g, jack):
    """water is drawn at full resolution so it can rise 1 % (3 px) per frame"""
    s = S
    ty = surface_y(g)
    yt, yb = int(round(ty * s)), TB * s
    x0, x1 = TX0 * s, TX1 * s
    col = hexa("#FFC23A") if jack else WATER
    a = 0.55 if jack else 0.45
    ry0 = room_level_y(g)
    if yt < yb and (ry0 is None or ry0 > RIM_Y):        # once the room is flooded above the rim it is one body of water
        reg = big[yt:yb, x0:x1].astype(np.float32)
        big[yt:yb, x0:x1] = (reg * (1 - a) + col * a).astype(np.uint8)
        top = hexa("#FFF6C8") if jack else hexa("#BFEFFF")
        big[yt:yt + 6, x0:x1] = top
    if jack:                                              # thick golden waterline at 63 %
        big[yt - 14:yt - 8, x0 - 40:x1 + 40] = hexa("#140F2E")
        big[yt - 8:yt + 10, x0 - 40:x1 + 40] = hexa("#FFB627")
        big[yt - 4:yt + 4, x0 - 40:x1 + 40] = hexa("#FFF6C8")
        big[yt + 10:yt + 16, x0 - 40:x1 + 40] = hexa("#140F2E")
    ry = room_level_y(g)
    if ry is not None:
        u = g - F_SPILL
        yr = int(round(ry * s))
        yf = 168 * s
        if yr < yf:
            reg = big[yr:yf].astype(np.float32)
            a2 = 0.40 + 0.15 * cl(u / 40)
            big[yr:yf] = (reg * (1 - a2) + hexa("#2E7BD6") * a2).astype(np.uint8)
            xs = np.arange(W)
            wav = (np.round(np.sin(xs / 40.0 + g * 0.5) * 1.0) * s).astype(int)
            for k in range(-1, 2):
                m = (wav == k * s)
                big[yr + k * s:yr + k * s + 6, m] = hexa("#BFEFFF")
        if u < 18:                                        # waterfalls over both rims
            rim = int(RIM_Y * s)
            bot = min(yr, FLOOR * s)
            for (xa, xb) in (((TX0 - 6) * s, (TX0 - 3) * s), ((TX1 + 3) * s, (TX1 + 6) * s)):
                if bot > rim:
                    reg = big[rim:bot, xa:xb].astype(np.float32)
                    big[rim:bot, xa:xb] = (reg * 0.3 + hexa("#7FD0FF") * 0.7).astype(np.uint8)


# ---------------------------------------------------------------- crisp UI
def status(f):
    g = CFG["g_of"](f)
    d = abs(val(g) - V_OK)
    if CFG["rewinding"](f):
        return "REWIND", "#C9CCE8"
    if d == 0:
        return "FLOATS!", MINT
    if g > F_OK:
        return "LATE", "#FF7AE0"
    return "EARLY", (GOLD if d <= 3 else "#FFB27A")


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
        l1, l2 = "0% OFF · 0 ms", "FLOATS!"
    else:
        l1, l2 = f"TOO {st} · {int(round(d * 1000 / FPS))} ms", f"{d}% OFF"
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, 32), P(WHITE, 0.95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 80 if ok else 64, 520)), P(GOLD if ok else sc), align="l")
    label = "FLOODING!" if g >= F_SPILL else ("SATURN FLOATS!" if ok else "WATER DEPTH")
    draw_text(c, label, r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r")
    draw_text(c, f"{v}%", r - 36, tp + 120, font(TF_NUM, 76), P(sc), align="r")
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
    draw_text(c, f"{val(CFG['gmin'])}%", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l")
    draw_text(c, "FLOATS", xc, b - 12, font(TF_BLACK, 30), P(MINT))
    draw_text(c, "FLOOD", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")


def legend(c, g):
    ok = g == F_OK
    if ok:
        rrect(c, 30, 392, 1050, 560, 24, P("#0A0820", 0.88))
    fn, fv = font(TF_BLACK, 40), font(TF_BOLD, 30)
    for i, (name, dens, colr) in enumerate((("WATER", "1.000 g/cm³", "#4CC3FF"), ("SATURN", "0.687 g/cm³", "#E8C77A"))):
        x = 110 if i == 0 else 600
        y = 448
        c.drawCircle(x - 32, y - 10, 12, P(colr))
        draw_text(c, name, x - 8, y, fn, P(WHITE), align="l", track=1)
        draw_text(c, dens, x - 8 + fn.measureText(name) + 12, y, fv, P("#C9CCE8"), align="l")
    l2 = "FLOATS WHEN THE WATER IS 63% OF ITS HEIGHT" + (" ✓" if ok else "")
    draw_text(c, l2, W / 2, 516, font(TF_XB, fit_size(l2, TF_XB, 34, 960)), P(MINT if ok else GOLD), track=1)


def title(c, f):
    t1, t2 = "PAUSE WHEN SATURN ", "FLOATS"
    f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 84, 990))
    w1, w2 = f2.measureText(t1), f2.measureText(t2)
    x = W / 2 - (w1 + w2) / 2
    shadow_text(c, t1, x + w1 / 2, 240, f2, WHITE, 1)
    shadow_text(c, t2, x + w1 + w2 / 2, 240, f2, "#E8C77A", 1)


def share_banner(c, k):
    c.save(); c.translate(W / 2, 486); c.scale(k, k)
    rrect(c, -450, -106, 450, 106, 32, P("#0A0820", 0.95)); rrect(c, -450, -106, 450, 106, 32, P(GOLD, stroke=7))
    l1 = "SHARE THIS WITH A FRIEND"
    draw_text(c, l1, 0, -16, font(TF_BLACK, fit_size(l1, TF_BLACK, 66, 840)), P(GOLD))
    l2 = "WHO'D FLOOD THE BATHROOM"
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
        sub = "COMMENT YOUR % OFF + ms" if fail else "COSMO IS RUNNING SATURN A BATH"
        shadow_text(c, sub, W / 2, 300, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 1, track=2)
    if not fail:
        legend(c, g)
    if ok:
        c.save(); c.translate(W / 2, 1238); c.rotate(-4)
        rrect(c, -330, -78, 330, 78, 28, P("#0A0820", 0.92)); rrect(c, -330, -78, 330, 78, 28, P(GOLD, stroke=7))
        draw_text(c, "FLOATS!", 0, -2, font(TF_BLACK, 96), P(GOLD))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, l2, 0, 50, font(TF_BLACK, fit_size(l2, TF_BLACK, 30, 620)), P(WHITE))
        c.restore()
    display(c, f)
    if ok:
        rrect(c, W / 2 - 140, 1576, W / 2 + 150, 1622, 25, P("#0A0820", 0.85))
    shadow_text(c, "@thespacecut", W / 2, 1606, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)
    if fail:
        share_banner(c, min(back_out(cl((fN - card + 1) / 4)), cl((CFG["N"] - 3 - fN) / 3) if CFG["ig"] else 1.0))
    if F_SPILL <= g < F_SPILL + 10 and not CFG["rewinding"](f):
        k = back_out(cl((g - F_SPILL + 1) / 3), 2.4)
        c.save(); c.translate(W / 2, 1000); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "SPLOOSH!", 0, 50, font(TF_BLACK, 150), "#9AE6FF", 1)
        c.restore()
    u = g - F_SPILL
    if u >= 40 and (u - 40) % 24 < 10 and not CFG["rewinding"](f):   # long IG cut: another fish -> BLUB!
        k = back_out(cl(((u - 40) % 24 + 1) / 3), 2.4)
        c.save(); c.translate(330 + 40 * (((u - 40) // 24) % 3), 820); c.rotate(-10); c.scale(k, k)
        shadow_text(c, "BLUB!", 0, 30, font(TF_BLACK, 90), "#9AE6FF", 1)
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % CFG["N"]
    g = CFG["g_of"](f)
    img = scene(g, f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    water(big, g, g == F_OK)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_OK:
        amp = 1 + 4 * (g / F_OK) ** 2
    elif F_OK < g < F_SPILL:
        amp = 4 + 2 * (g - F_OK)
    elif F_SPILL <= g <= F_SPILL + 8:
        amp = 20 * (1 - (g - F_SPILL) / 9)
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
    if g == F_SPILL and not CFG["rewinding"](f):
        c.drawRect(skia.Rect.MakeWH(W, H), P("#BFEFFF", 0.35))
    ui(c, f)


def audio_events(A, gf, n):
    """sound keyed to scene frames: gf(i) = scene frame g of video frame i"""
    prev = None
    for i in range(n):
        g = gf(i)
        t = i / FPS
        rw = prev is not None and g < prev
        if not rw and g < F_OK and g % 3 == 0:            # glug: bubbly blip, pitch climbs as the tub fills
            A.sweep(t, t + 0.06, 260 + 9 * g, 520 + 12 * g, g=0.07)
        if not rw and g == F_OK:
            A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.06, 2637, g=0.10, dec=0.4)
            A.whoosh(t, t + 0.25, g=0.14, lo=900, hi=5000)                 # splash
        if not rw and F_OK < g < F_SPILL:
            A.beep(t, 700 + 50 * (g - F_OK), 0.025, g=0.05)                # rising alarm
        if not rw and g == F_SPILL:
            A.thump(t, 0.85, 50, dec=0.40)
            A.whoosh(t, t + 1.0, g=0.30, lo=150, hi=1800)                  # the wave
        if not rw and g > F_SPILL + 8 and (g - F_SPILL) % 9 == 0:          # blub (bubbles / fish)
            A.sweep(t, t + 0.08, 180, 420, g=0.10)
        prev = g


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.07)
    # running tap: soft band-passed noise while the scene moves forward
    m = A.t < (F_RW + 1) / FPS
    A.out[m] += A.bp(A.rng.normal(0, 1, m.sum()), 500, 2500) * 0.05
    audio_events(A, lambda i: g_of(i), N)
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


assert [f for f in range(N) if val(g_of(f)) == V_OK] == [F_OK]
assert abs(FLOAT_X ** 2 * (3 - 2 * FLOAT_X) - 0.687) < 1e-3 and round(FLOAT_X * 100) == V_OK

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
