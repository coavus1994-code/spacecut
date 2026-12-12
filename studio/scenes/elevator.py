"""How long to ride an ELEVATOR to SPACE?  The mascot cat rides a space-elevator car up the cable at 21 m/s
(Guinness: fastest lift, Guangzhou CTF Finance Centre, 1,260 m/min) to geostationary orbit (35,786 km).
Idealized: constant 21 m/s the whole way, no stops.  Apparent weight = gravity minus the cable's rotation."""
import math, random, sys
import skia
import flatkit
from flatkit import *
from astro import POSES, blend
from catastro import draw_cat

DUR = 16.0
V = 0.021                 # km per second
GM, RE, OM = 3.986004e14, 6.371e6, 7.2921e-5
T_KARMAN, T_ISS, T_GEO = 100 / V, 400 / V, 35786 / V

# screen-time -> ride-time keys (counter rolls between them, holds 0.45 s at each)
KEYS = [(0.9, 0.0), (2.3, 0.828 / V), (3.9, 8.849 / V), (5.9, T_KARMAN), (8.0, T_ISS), (11.9, T_GEO)]
KHOLD = 0.45
T_SPACE, T_ISSK, T_TOP = 5.9, 8.0, 11.9
T_BTN = 13.1              # cat presses "G"
DN_A, DN_B = 13.35, 15.4  # the ride back down (counter keeps going: round trip), lands where the video starts
END_A = 15.68             # HUD / header / caption fade so the last frame matches the first
CAB_X, CAB_Y = 540, 1360  # cabin floor line on screen
CAB_S = 1.25
K = 430.0                 # px per ln(altitude) unit


def tau(t):
    if t < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b, vb = KEYS[k]
        va = KEYS[k - 1][1]
        if t < a:
            return va
        if t < b:
            u = (t - a) / (b - a)
            if k == len(KEYS) - 1:          # the long cruise: roll in log space so days visibly pile up
                return math.exp(lerp(math.log(va), math.log(vb), ss(u)))
            if k == 1:
                return vb * (0.35 * u * u + 0.65 * ss(u))
            return math.exp(lerp(math.log(va), math.log(vb), ss(u)))
    return T_GEO


def alt(t):
    if t < DN_A:
        return tau(t) * V
    if t < DN_B:       # descend smoothly in log-altitude so every layer flashes past on the way down
        u = seg(t, DN_A, DN_B)
        e = 0.5 * sss(u) + 0.5 * u
        return max(0.0, math.exp(lerp(L(35786), L(0), e)) - 0.03)
    return 0.0


def clock(t):
    """ride time shown on the counter: keeps counting on the way down (round trip)"""
    if t < DN_A:
        return tau(t)
    return T_GEO + (T_ROUND - T_GEO) * (1 - alt(t) / 35786)


T_ROUND = 39.4 * 86400 + 30      # shown as 39.4 DAYS (true 2 x 19.72 = 39.44)


def L(a):
    return math.log(a + 0.03)


def weight_pct(a):
    g = lambda r: GM / r ** 2 - OM * OM * r
    return max(0.0, 100 * g(RE + a * 1e3) / g(RE))


def fmt_time(sec):
    if sec < 120:
        return f"{int(sec)}", "SECONDS", sec, 0
    if sec < 7200:
        m = sec / 60
        return f"{int(m)}", "MINUTES", m, 0
    if sec < 48 * 3600:
        h = sec / 3600
        return f"{h:.1f}", "HOURS", h, 1
    d = sec / 86400
    return f"{d:.1f}", "DAYS", d, 1


def fmt_alt(a):
    if a < 1:
        return f"{a * 1000:,.0f} M"
    if a < 10:
        return f"{a:.1f} KM"
    return f"{a:,.0f} KM"


def unit_age(t):
    u0 = fmt_time(clock(t))[1]
    for k in range(1, 25):
        tt = t - k / 120
        if tt < 0:
            return 9.0
        if fmt_time(clock(tt))[1] != u0:
            return (k - 0.5) / 120
    return 9.0


def scr_speed(t):
    """how fast the world scrolls past (px/s), for streaks and shake"""
    a0, a1 = alt(t), alt(t + 1 / FPS)
    return abs(L(a1) - L(a0)) * K * FPS


# ---------------------------------------------------------------- world
STARS = Stars(seed=33)
class BigHook(Hook):
    """flatkit Hook with line-2 spacing based on the bigger line + a backing plate while big"""
    def draw(self, c, t, alpha=1.0):
        dock = sss(seg(t, self.da, self.db))
        plate = (1 - ss(seg(t, self.da, self.da + 0.12))) * alpha
        if plate > 0.01:
            rrect(c, 40, self.y_big - 110, W - 40, self.y_big + self.f2 * 1.12 + 40, 40, P("#0B1030", 0.55 * plate))
        words = [(1, w) for w in self.l1.split(" ")] + [(2, w) for w in self.l2.split(" ")]
        times = [-0.16] + [i * 0.08 for i in range(len(words) - 1)]
        widx = 0
        for line, fbig, fsm, yb, ys, colr in [(1, self.f1, self.s1, self.y_big, 108, WHITE),
                                              (2, self.f2, self.s2, self.y_big + self.f2 * 1.12, 156, MINT)]:
            ws = [w for (ln, w) in words if ln == line]
            size = lerp(fbig, fsm, dock)
            y = lerp(yb, ys, dock)
            f = font(TF_BLACK, size)
            x = W / 2 - text_w(" ".join(ws), f) / 2
            sp = f.measureText(" ")
            for w in ws:
                u = seg(t, times[widx], times[widx] + 0.16)
                widx += 1
                ww = f.measureText(w)
                if u > 0:
                    sc = lerp(1.7, 1.0, back_out(u, 1.2)) if dock == 0 else 1.0
                    a = cl(u * 2) * alpha
                    c.save(); c.translate(x + ww / 2, y - size * 0.35); c.scale(sc, sc)
                    c.drawString(w, -ww / 2, size * 0.35 + 5, f, P("#05071A", 0.6 * a, blur=8))
                    c.drawString(w, -ww / 2, size * 0.35, f, P(colr, a))
                    c.restore()
                x += ww + sp


HOOK = BigHook("ELEVATOR TO SPACE.", "HOW LONG?", y_big=300, dock_a=0.74, dock_b=1.05)
_r = random.Random(12)
CLOUDS = [(_r.choice((-1, 1)) * _r.uniform(240, 470), _r.uniform(0.25, 6.5), _r.uniform(0.7, 1.3)) for _ in range(16)]
STREAKS = [(_r.uniform(40, 1040), _r.uniform(0, 1), _r.uniform(0.5, 1.0)) for _ in range(26)]


def sky_cols(a):
    u1 = cl((L(a) - L(1.0)) / (L(15) - L(1.0)))
    u2 = cl((L(a) - L(15)) / (L(70) - L(15)))
    top = mix(mix("#2C5AD6", "#1C2A86", u1), "#0B1030", u2)
    bot = mix(mix("#79AEFF", "#3D63D0", u1), "#1D1446", u2)
    return top, bot


def y_of(a, t):
    """screen y of altitude a, with the cabin floor at the camera altitude"""
    return CAB_Y + K * (L(alt(t)) - L(a))


GROUND_OFF = 98            # ground line sits under the car's bottom clamp, not at the floor line


def draw_ground(c, t):
    yg = y_of(0, t) + GROUND_OFF
    if yg > H + 300:
        return
    # far hills
    pth = skia.Path(); pth.moveTo(-10, yg + 10)
    for k in range(0, 23):
        x = k * 50
        pth.lineTo(x, yg - 40 - 30 * math.sin(k * 1.3) - 18 * math.sin(k * 0.6))
    pth.lineTo(W + 10, yg + 10); pth.lineTo(W + 10, H + 400); pth.lineTo(-10, H + 400); pth.close()
    c.drawPath(pth, P("#3B4FB8"))
    # ground
    c.drawRect(skia.Rect.MakeLTRB(-10, yg + 2, W + 10, H + 400), lin_grad(0, yg, 0, yg + 500, ["#2E3C99", "#1D1446"]))
    c.drawLine(-10, yg + 2, W + 10, yg + 2, P("#6F86E8", 0.8, stroke=4))
    # ground station: a squat arch the cable comes out of
    rrect(c, CAB_X - 250, yg - 30, CAB_X + 250, yg + 24, 14, P("#22296B"))
    rrect(c, CAB_X - 250, yg - 30, CAB_X + 250, yg - 18, 6, P("#4C5AB8"))
    for s in (-1, 1):
        for k in range(3):
            c.drawCircle(CAB_X + s * (150 + k * 34), yg - 3, 6, P(GOLD if (int(t * 4) + k) % 2 else "#6A5A3A"))
    # dock pad the car sits on + contact shadow
    c.drawOval(skia.Rect.MakeLTRB(CAB_X - 230, yg - 22, CAB_X + 230, yg + 22), P("#05071A", 0.5, blur=6))
    rrect(c, CAB_X - 190, yg - 26, CAB_X + 190, yg + 10, 12, P("#141A44"))
    rrect(c, CAB_X - 182, yg - 20, CAB_X + 182, yg - 8, 6, P(GOLD))
    for k in range(7):
        c.drawLine(CAB_X - 170 + k * 56, yg - 8, CAB_X - 150 + k * 56, yg + 6, P("#141A44", 1, stroke=6))
    # foreground: plaza with a path to the station, flat trees, a sign that says where this goes
    pl = skia.Path(); pl.moveTo(CAB_X - 150, yg + 24); pl.lineTo(CAB_X + 150, yg + 24); pl.lineTo(CAB_X + 330, yg + 420); pl.lineTo(CAB_X - 330, yg + 420); pl.close()
    c.drawPath(pl, P("#3A3F95"))
    for k in range(6):
        yy = yg + 60 + k * 62
        c.drawLine(CAB_X - 12, yy, CAB_X + 12, yy + 0, P(GOLD, 0.7, stroke=8))
    for (tx, ty, ts) in ((95, 150, 1.1), (210, 250, 1.3), (1000, 210, 1.15), (850, 320, 1.4), (60, 330, 1.5)):
        y0 = yg + ty
        c.drawOval(skia.Rect.MakeLTRB(tx - 46 * ts, y0 - 8, tx + 46 * ts, y0 + 10), P("#14195A", 0.6))
        rrect(c, tx - 7 * ts, y0 - 50 * ts, tx + 7 * ts, y0, 4, P("#5A3E7A"))
        c.drawCircle(tx, y0 - 78 * ts, 42 * ts, P("#2FB58A")); c.drawCircle(tx - 12 * ts, y0 - 90 * ts, 24 * ts, P("#5FD9A8"))
    sx, sy = 955, yg + 120
    c.drawLine(sx, sy, sx, sy - 120, P("#8C93C0", 1, stroke=8))
    rrect(c, sx - 92, sy - 210, sx + 92, sy - 110, 16, P("#141A44")); rrect(c, sx - 86, sy - 204, sx + 86, sy - 116, 12, P(GOLD))
    draw_text(c, "▲ ORBIT", sx, sy - 168, font(TF_BLACK, 34), P("#141A44"))
    draw_text(c, "35,786 km", sx, sy - 130, font(TF_XB, 26), P("#141A44"))
    # tiny city on the left horizon
    rnd = random.Random(5)
    for k in range(12):
        x = 30 + k * 32; h = rnd.uniform(30, 90)
        rrect(c, x, yg - h, x + 26, yg + 4, 3, P("#26307A"))


def draw_burj(c, t):
    """Burj Khalifa-ish stepped spire, base on the ground, tip at 828 m (log-mapped)"""
    yb, ytop = y_of(0, t), y_of(0.828, t)
    if ytop > H + 50:
        return
    x = 140
    steps = [(0.0, 72), (0.18, 60), (0.34, 48), (0.5, 38), (0.64, 28), (0.76, 18), (0.86, 10), (0.94, 5)]
    for k, (h0, w) in enumerate(steps):
        h1 = steps[k + 1][0] if k + 1 < len(steps) else 1.0
        a0, a1 = 0.828 * h0, 0.828 * h1
        y0, y1 = y_of(a0, t), y_of(a1, t)
        if k == 0:
            y0 += GROUND_OFF
        if y1 > H + 20 or y0 < -50:
            continue
        rrect(c, x - w, y1, x + w, y0 + 2, 4, P("#C9D2F2"))
        c.drawRect(skia.Rect.MakeLTRB(x + w * 0.25, y1, x + w, y0 + 2), P("#93A0D6"))
        for j in range(int((y0 - y1) / 46)):
            yy = y1 + 20 + j * 46
            c.drawLine(x - w * 0.6, yy, x + w * 0.1, yy, P("#7FB2FF", 0.55, stroke=4))
    c.drawLine(x, ytop + 120, x, ytop, P("#C9D2F2", 1, stroke=5))
    c.drawCircle(x, ytop, 7, P(RED))
    tag(c, "BURJ KHALIFA\n828 m", x, ytop - 40)


def tag(c, s, x, y, align="c", colr=WHITE, a=1.0):
    """1-2 line label box centred on x; fades out near the HUD and caption zones"""
    a *= cl((y - 690) / 60) * cl((1470 - y) / 60)
    if a <= 0.01:
        return
    lines = s.split("\n")
    f1, f2 = font(TF_XB, 28), font(TF_SEMI, 25)
    w = max(text_w(lines[0], f1, 2), text_w(lines[-1], f2, 1)) + 32
    h = 44 if len(lines) == 1 else 78
    rrect(c, x - w / 2, y - 30, x + w / 2, y - 30 + h, 20, P("#0B1030", 0.62 * a))
    draw_text(c, lines[0], x, y + 2, f1, P(colr, a), track=2)
    if len(lines) > 1:
        draw_text(c, lines[1], x, y + 36, f2, P(WHITE, 0.9 * a), track=1)


def draw_everest(c, t):
    ytop = y_of(8.849, t)
    if ytop > H + 50 or ytop < -900:
        return
    pk = 930
    pth = skia.Path(); pth.moveTo(pk, ytop)
    pts = []
    for k in range(1, 30):
        a = 8.849 * (1 - k / 29)
        y = y_of(a, t)
        hw = 60 + 520 * (k / 29) ** 0.8
        pts.append((y, hw))
        if y > H + 200:
            break
    for (y, hw) in pts:
        pth.lineTo(pk + hw * 0.7, y)
    for (y, hw) in reversed(pts):
        pth.lineTo(pk - hw, y)
    pth.close()
    c.drawPath(pth, P("#5866B8"))
    # lit face + snow cap
    face = skia.Path(); face.moveTo(pk, ytop)
    for (y, hw) in pts:
        face.lineTo(pk + hw * 0.7, y)
    for (y, hw) in reversed(pts):
        face.lineTo(pk + hw * 0.05, y)
    face.close()
    c.drawPath(face, P("#7180D0"))
    # snow cap: follows the slopes down ~220 px, zig-zag lower edge
    cap = skia.Path(); cap.moveTo(pk, ytop)
    def hw_at(dy):
        for (y, hw) in pts:
            if y - ytop >= dy:
                return hw
        return pts[-1][1]
    d = 220
    cap.lineTo(pk + hw_at(d) * 0.7, ytop + d)
    for j, f in enumerate((0.45, 0.2, -0.05, -0.3, -0.6)):
        cap.lineTo(pk + hw_at(d) * f * (1 if f > 0 else 1.4), ytop + d + (-50 if j % 2 == 0 else 0))
    cap.lineTo(pk - hw_at(d), ytop + d)
    cap.close()
    c.drawPath(cap, P("#F4F6FF"))
    if ytop < 1470:
        c.drawLine(pk, ytop, pk, ytop - 46, P("#F4F6FF", 1, stroke=4))
    tri = skia.Path(); tri.moveTo(pk, ytop - 46); tri.lineTo(pk + 30, ytop - 38); tri.lineTo(pk, ytop - 30); tri.close()
    if ytop < 1470:
        c.drawPath(tri, P(RED))
    tag(c, "EVEREST\n8,849 m", pk, ytop - 110)


def draw_cloud(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for (dx, dy, r) in ((-60, 8, 36), (-18, -10, 50), (34, 0, 42), (72, 12, 28)):
        c.drawCircle(dx, dy + 6, r, P("#B9C9F4", a))
    for (dx, dy, r) in ((-60, 4, 34), (-18, -14, 48), (34, -4, 40), (72, 8, 26)):
        c.drawCircle(dx, dy, r, P("#F4F6FF", a))
    c.drawRect(skia.Rect.MakeLTRB(-96, 8, 100, 40), P("#F4F6FF", a))
    c.restore()


def draw_plane(c, t):
    y = y_of(12.5, t)
    if not (-80 < y < H + 80) or not (4.2 < t < 5.8):
        return
    x = lerp(W + 140, -460, seg(t, 4.2, 5.8))
    c.save(); c.translate(x, y)
    c.drawLine(80, 0, 420, 0, P(WHITE, 0.35, stroke=6))            # contrail
    rrect(c, -70, -11, 70, 11, 11, P("#F4F6FF"))
    wing = skia.Path(); wing.moveTo(-6, 0); wing.lineTo(28, 30); wing.lineTo(42, 30); wing.lineTo(22, 0); wing.close()
    c.drawPath(wing, P("#C9D2F2"))
    fin = skia.Path(); fin.moveTo(48, -8); fin.lineTo(70, -34); fin.lineTo(76, -34); fin.lineTo(70, -6); fin.close()
    c.drawPath(fin, P(RED))
    for k in range(5):
        c.drawCircle(-44 + k * 14, -3, 3, P("#3558C8"))
    c.restore()


def draw_karman(c, t):
    y = y_of(100, t)
    if not (-40 < y < H + 40):
        return
    flash = bell(t, T_SPACE - 0.05, T_SPACE + 0.05, T_SPACE + 0.3, T_SPACE + 0.9)
    for k in range(0, 28):
        x0 = k * 40 + (t * 60) % 40 - 20
        c.drawLine(x0, y, x0 + 22, y, P(MINT, 0.9 * cl((y - 700) / 40), stroke=5 + 4 * flash))
    tag(c, "SPACE\n100 km", 130, y - 92, colr=MINT)


def draw_iss(c, t):
    if not (T_ISSK - 0.6 < t < T_ISSK + 1.3):
        return
    y = min(y_of(400, t) - 70, 1330)
    x = lerp(W + 380, -380, seg(t, T_ISSK - 0.5, T_ISSK + 1.2))
    c.save(); c.translate(x, y); c.scale(1.25, 1.25); c.rotate(-4)
    for s in (-1, 1):
        for k in range(2):
            px = s * (90 + k * 78)
            rrect(c, px - 30, -60, px + 30, -8, 4, P(GOLD))
            rrect(c, px - 30, 8, px + 30, 60, 4, P(GOLD))
            for j in range(3):
                c.drawLine(px - 30 + j * 20 + 10, -60, px - 30 + j * 20 + 10, 60, P("#C8962E", 0.8, stroke=3))
    c.drawLine(-210, 0, 210, 0, P("#C9CCD8", 1, stroke=10))
    rrect(c, -50, -16, 50, 16, 14, P("#E8ECFF")); rrect(c, -16, -36, 16, 36, 12, P("#C9CCD8"))
    for k in range(8):
        c.drawLine(230 + k * 50, -30 + k * 9, 300 + k * 50, -30 + k * 9, P(WHITE, 0.45 - k * 0.05, stroke=4))
    c.restore()
    if abs(x - CAB_X) > 380 and 130 < x < 950:
        tag(c, "ISS  400 km", x, y + 120, colr=GOLD)


SATS = [(900, 220, 0.8, ""), (2000, 880, 0.9, ""), (8000, 170, 0.9, ""), (20200, 945, 1.1, "GPS\n20,200 km")]


def draw_sats(c, t):
    for (a, x, s, lab) in SATS:
        y = y_of(a, t)
        if not (-120 < y < H + 120):
            continue
        fa = cl((y - 700) / 80) * cl((1520 - y) / 80)
        if fa <= 0.01:
            continue
        c.saveLayerAlpha(None, int(255 * fa))
        c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-12 + 6 * math.sin(t * 1.5 + a))
        for sd in (-1, 1):
            rrect(c, sd * 34 - 22, -12, sd * 34 + 22, 12, 3, P("#3E66D8"))
            c.drawLine(sd * 12, 0, sd * 14, 0, P("#C9CCD8", 1, stroke=4))
            for j in (-1, 0, 1):
                c.drawLine(sd * 34 + j * 14, -12, sd * 34 + j * 14, 12, P("#7FA2FF", 0.7, stroke=2))
        rrect(c, -13, -16, 13, 16, 4, P(GOLD)); c.drawLine(0, 16, 0, 28, P("#C9CCD8", 1, stroke=3))
        c.drawCircle(0, 30, 5, P("#E8ECFF"))
        c.restore()
        c.restore()
        if lab:
            tag(c, lab, x, y + 90, colr=MINT)


def earth_view(c, t):
    a = alt(t)
    vis = cl((L(a) - L(35)) / (L(160) - L(35)))
    if vis <= 0:
        return
    la = L(a)
    pts = [(L(60), 13000), (L(100), 9000), (L(400), 3200), (L(2000), 1150), (L(10000), 480), (L(35786), 215)]
    r = pts[-1][1]
    for (l0, r0), (l1, r1) in zip(pts, pts[1:]):
        if la <= l1:
            u = cl((la - l0) / (l1 - l0)); r = math.exp(lerp(math.log(r0), math.log(r1), u)); break
    hi = ss(cl((la - L(400)) / (L(35786) - L(400))))
    top = lerp(H + 60, 1480, ss(vis)) - 150 * hi
    cx, cy = CAB_X, top + r
    c.drawCircle(cx, cy, r * 1.035 + 18, P("#4F8BFF", 0.35, blur=24))
    draw_earth(c, cx, cy, r, spin=t * 0.04, night=0.0)
    planet_shadow(c, cx, cy, r, dx=1, a=0.28)


def draw_cable(c, t, yfloor):
    yb = y_of(0, t) - 20
    a = alt(t)
    if a > 30:
        yb = 2400
        if a > 60:
            # ends on Earth's surface (earth_view top)
            yb = H + 60
    ye = min(yb, H + 400)
    c.saveLayer(skia.Rect.MakeLTRB(CAB_X - 20, -20, CAB_X + 20, H + 20), None)
    c.drawLine(CAB_X, -20, CAB_X, ye, P("#141A44", 1, stroke=16))
    c.drawLine(CAB_X - 3, -20, CAB_X - 3, ye, P("#8C93C0", 1, stroke=4))
    # moving tread marks along the cable (cabin climbs, marks slide down)
    off = (L(a) * K) % 70
    for k in range(-1, 30):
        y = k * 70 + off
        if y < ye:
            c.drawLine(CAB_X - 7, y, CAB_X + 7, y, P("#3A4290", 1, stroke=4))
    # mask: keep the cable out of the HUD (y<690) and the caption band (y>1560)
    m = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 600), skia.Point(0, 1600)],
        [col("#000000", 0.0), col("#000000", 1.0), col("#000000", 1.0), col("#000000", 0.0)], [0.0, 0.1, 0.94, 1.0]))
    m.setBlendMode(skia.BlendMode.kDstIn)
    c.drawRect(skia.Rect.MakeLTRB(CAB_X - 20, -20, CAB_X + 20, H + 20), m)
    c.restore()


# ---------------------------------------------------------------- cabin + cat
def cat_state(t):
    """pose, expression, float offset, rotation"""
    press = bell(t, 0.0, 0.0, 0.25, 0.65) + bell(t, T_BTN - 0.3, T_BTN, T_BTN + 0.3, T_BTN + 0.7) + bell(t, DN_B + 0.15, 15.85, 16.1, 16.2)
    fl = ss(seg(t, T_TOP, T_TOP + 0.9)) * (1 - ss(seg(t, DN_A - 0.2, DN_A + 0.3)))
    if fl > 0.01 and press < 0.5:
        pose = blend("stand", "spread", fl)
    else:
        pose = blend("stand", "selfie", min(1, press))
    if T_SPACE - 0.05 < t < T_SPACE + 0.9:
        expr = "hero"
    elif T_SPACE + 0.9 <= t < T_ISSK - 0.4:
        expr = "worry"
    elif T_ISSK - 0.4 <= t < T_ISSK + 1.0:
        expr = "shock"
    elif T_ISSK + 1.0 <= t < T_TOP:
        expr = "worry"
    elif T_TOP <= t < T_BTN - 0.2:
        expr = "hero"
    elif DN_A <= t < DN_B - 0.6:
        expr = "shock"
    else:
        expr = "calm"
    lift = fl * (46 + 12 * math.sin((t - T_TOP) * 3.0))
    rot = fl * 10 * math.sin((t - T_TOP) * 1.6)
    # launch squash: pressed into the floor
    squash = 0.06 * bell(t, 0.85, 0.95, 1.15, 1.6)
    return pose, expr, lift, rot, squash


def draw_cabin(c, t, scale=CAB_S):
    c.save()
    c.translate(CAB_X, CAB_Y)
    c.scale(scale, scale)
    w, h = 210, 470
    top = -h + 30
    # shadow cast on the cable behind
    rrect(c, -w - 10, top - 20, w + 10, 60, 70, P("#05071A", 0.35, blur=18))
    # climber clamps on the cable (top + bottom) with spinning wheels
    rot = L(alt(t)) * K * 0.8
    for yy in (top - 40, 52):
        rrect(c, -58, yy - 24, 58, yy + 24, 14, P("#2A2F5E"))
        for s in (-1, 1):
            c.save(); c.translate(s * 30, yy); c.rotate(rot * s)
            c.drawCircle(0, 0, 17, P("#8C93C0")); c.drawLine(-14, 0, 14, 0, P("#2A2F5E", 1, stroke=5))
            c.drawLine(0, -14, 0, 14, P("#2A2F5E", 1, stroke=5))
            c.restore()
        rrect(c, -58, yy - 24, 58, yy - 14, 6, P(GOLD))
    # body
    rrect(c, -w - 8, top - 8, w + 8, 38, 64, P("#141A44"))
    rrect(c, -w, top, w, 30, 58, P("#E8ECFF"))
    rrect(c, w - 58, top + 10, w - 8, 20, 30, P("#C3C9EA"))
    # window + interior
    wl, wt, wr, wb = -w + 34, top + 40, w - 34, -10
    rrect(c, wl - 6, wt - 6, wr + 6, wb + 6, 44, P("#141A44"))
    win = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(wl, wt, wr, wb), 40, 40)
    c.save()
    c.clipRRect(win, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(wl, wt, wr, wb), lin_grad(0, wt, 0, wb, ["#2A2C6E", "#1E1F55"]))
    c.drawRect(skia.Rect.MakeLTRB(wl, wb - 34, wr, wb), P("#3A3C80"))                      # floor
    # button panel on the right wall
    rrect(c, wr - 56, wt + 120, wr - 14, wt + 240, 10, P("#141A44"))
    lit_up = not (T_BTN - 0.3 < t < DN_B)
    c.drawCircle(wr - 35, wt + 150, 11, P(MINT if lit_up else "#3A4290"))
    c.drawCircle(wr - 35, wt + 205, 11, P(GOLD if not lit_up else "#3A4290"))
    draw_text(c, "▲", wr - 35, wt + 156, font(TF_BLACK, 14), P("#141A44"))
    draw_text(c, "G", wr - 35, wt + 211, font(TF_BLACK, 15), P("#141A44"))
    pose, expr, lift, rr, squash = cat_state(t)
    # floor shadow shrinks as she floats
    sa = 0.45 * (1 - cl(lift / 80))
    c.drawOval(skia.Rect.MakeLTRB(-70 + lift * 0.3, wb - 40, 70 - lift * 0.3, wb - 24), P("#05071A", sa))
    c.save()
    c.translate(-22, wb - 34 - lift)
    c.scale(1 + squash, 1 - squash)
    draw_cat(c, 0, -104 * 0.8, pose, scale=0.8, rot=rr, t=t, expr=expr, wag=1.0)
    c.restore()
    # glass glints
    c.drawLine(wl + 30, wt + 60, wl + 90, wt + 10, P(WHITE, 0.18, stroke=16))
    c.drawLine(wl + 30, wt + 110, wl + 140, wt + 10, P(WHITE, 0.10, stroke=10))
    c.restore()
    # trim, lights
    blink = 0.4 + 0.6 * (math.sin(t * 9) > 0)
    c.drawCircle(-w + 26, top + 18, 7, P(RED, blink)); c.drawCircle(w - 26, top + 18, 7, P(MINT, 1.3 - blink))
    rrect(c, -80, 6, 80, 18, 6, P(MINT))
    c.restore()


def speed_streaks(c, t):
    v = scr_speed(t)
    k = cl((v - 150) / 1500)
    if k <= 0:
        return
    Lk = 60 + 360 * k
    for (x, ph, s) in STREAKS:
        if abs(x - CAB_X) < 250:
            continue
        y = ((ph * (H + 400) + t * (900 + 1400 * k) * s) % (H + 400)) - 200
        c.drawLine(x, y, x, y + Lk * s, P(WHITE, 0.32 * k * s, stroke=4))


def draw_world(c, t):
    a = alt(t)
    top, bot = sky_cols(a)
    bg_gradient(c, top, bot)
    sa = cl((L(a) - L(25)) / (L(90) - L(25)))
    if sa > 0:
        STARS.draw(c, t, scroll=t * 8, alpha=sa, vscroll=-L(a) * K * 0.25)
    earth_view(c, t)
    # clouds 0.25 - 6.5 km
    for (dx, ca, s) in CLOUDS:
        y = y_of(ca, t)
        if -120 < y < H + 120:
            draw_cloud(c, CAB_X + dx, y, s, a=0.92 * cl((y - 640) / 120))
    draw_ground(c, t)
    draw_burj(c, t)
    draw_everest(c, t)
    draw_plane(c, t)
    draw_karman(c, t)
    draw_sats(c, t)
    draw_cable(c, t, CAB_Y)
    speed_streaks(c, t)


# ---------------------------------------------------------------- icons used in captions
_base_icon = flatkit.icon


def my_icon(c, kind, cx, cy, s=1.0, a=1.0, t=0.0):
    if kind not in ("tower", "mountain", "iss", "button", "float", "cablecar"):
        return _base_icon(c, kind, cx, cy, s, a, t)
    c.save(); c.translate(cx, cy); c.scale(s, s)
    if kind == "tower":
        for (y0, hw) in ((30, 16), (8, 12), (-12, 8), (-28, 4)):
            c.drawRect(skia.Rect.MakeLTRB(-hw, y0 - 20, hw, y0), P("#C9D2F2", a))
        c.drawLine(0, -48, 0, -34, P("#C9D2F2", a, stroke=3)); c.drawCircle(0, -48, 4, P(RED, a))
    elif kind == "mountain":
        p = skia.Path(); p.moveTo(-34, 26); p.lineTo(0, -30); p.lineTo(34, 26); p.close()
        c.drawPath(p, P("#7180D0", a))
        q = skia.Path(); q.moveTo(0, -30); q.lineTo(13, -9); q.lineTo(-13, -9); q.close()
        c.drawPath(q, P(WHITE, a))
    elif kind == "iss":
        for s_ in (-1, 1):
            rrect(c, s_ * 30 - 9, -22, s_ * 30 + 9, 22, 3, P(GOLD, a))
        c.drawLine(-38, 0, 38, 0, P("#C9CCD8", a, stroke=5)); c.drawCircle(0, 0, 9, P("#E8ECFF", a))
    elif kind == "button":
        c.drawCircle(0, 0, 28, P("#141A44", a)); c.drawCircle(0, 0, 20, P(GOLD, a))
        draw_text(c, "G", 0, 9, font(TF_BLACK, 26), P("#141A44", a))
    elif kind == "float":
        c.drawCircle(0, -4, 22, P("#C3C8D6", a)); c.drawCircle(0, -4, 22, P(WHITE, a, stroke=4))
        for k in range(3):
            c.drawLine(-18 + k * 18, 26, -18 + k * 18, 36, P(MINT, a, stroke=4))
    elif kind == "cablecar":
        c.drawLine(0, -40, 0, 40, P("#8C93C0", a, stroke=5)); rrect(c, -24, -26, 24, 26, 10, P("#E8ECFF", a))
        rrect(c, -16, -17, 16, 14, 6, P("#1E1F55", a)); rrect(c, -10, 18, 10, 22, 2, P(MINT, a))
        tri = skia.Path(); tri.moveTo(0, -12); tri.lineTo(9, 4); tri.lineTo(-9, 4); tri.close(); c.drawPath(tri, P(MINT, a))
    c.restore()


flatkit.icon = my_icon

CAPS = [
    (1.1, 2.3, "WORLD'S FASTEST ELEVATOR", "21 m/s. Nonstop. Idealized.", WHITE, "cablecar"),
    (2.35, 3.85, "TALLEST BUILDING: 39 SEC", "Burj Khalifa, 828 m. Too easy.", WHITE, "tower"),
    (3.9, 5.85, "MOUNT EVEREST: 7 MIN", "Every mountain on Earth is now below you.", WHITE, "mountain"),
    (5.9, 7.45, "SPACE! 1 HR 19 MIN", "...but you still weigh 97%. No floating.", MINT, "earth"),
    (7.5, 9.2, "THE ISS ZOOMS PAST", "It does 28,000 km/h. You: 76 km/h.", GOLD, "iss"),
    (9.25, 11.85, "STILL. GOING. UP.", "No stops. Days pass. Bring snacks.", WHITE, "clock"),
    (11.9, 13.3, "19.7 DAYS: WEIGHTLESS!", "35,786 km up. You're in orbit.", GOLD, "float"),
    (13.35, 15.12, "GOING DOWN?", "Another 19.7 days. Round trip: 39.4 days.", MINT, "button"),
]


def draw_hud(c, t):
    if t < 0.95 or t >= 15.95:
        return
    fade = 1 - seg(t, END_A, 15.93)
    if fade < 1:
        c.saveLayerAlpha(None, int(255 * fade))
    _hud(c, t)
    if fade < 1:
        c.restore()


def _hud(c, t):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 730), lin_grad(0, 0, 0, 730, [("#0B1030", 0.8), ("#0B1030", 0.62), ("#0B1030", 0.0)]))
    sec = clock(t)
    s, unit, m, dec = fmt_time(sec)
    holding = any(kt <= t < kt + KHOLD for kt, _ in KEYS[1:-1]) or (T_TOP <= t < DN_A) or t < KEYS[0][0] or t >= DN_B
    s2, u2, m2, _ = fmt_time(clock(t + 1 / FPS))
    rate = abs(m2 - m) if u2 == unit else 0.0
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    for kt in (DN_B,):
        if kt - 0.02 <= t < kt + 0.35:
            pop = math.sin(math.pi * seg(t, kt - 0.02, kt + 0.35)) * 0.12
    colr = GOLD if pop > 0.05 or (T_TOP <= t < DN_A) or t >= DN_B else WHITE
    # odometer can't add a digit mid-roll (9.9 -> 10.0 would flash "0.0"): show the plain value for that frame
    cur = f"{math.floor(m * 10 ** dec + 1e-9) / 10 ** dec:.{dec}f}"
    roll = not holding and len(cur) == len(s2) and u2 == unit
    slot_number(c, s, m, dec, W / 2, 470, 190, color=colr, rolling=roll, rate=rate, scale=1 + pop)
    unit_text(c, unit, W / 2, 540, unit_age(t))
    lab = ("RIDING DOWN · ROUND TRIP" if DN_A <= t < DN_B else "ROUND TRIP. HOME!" if t >= DN_B
           else "ARRIVED: GEOSTATIONARY ORBIT" if t >= T_TOP else "RIDING UP AT 21 m/s")
    draw_text(c, lab, W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    a = alt(t)
    wp = weight_pct(a)
    pill(c, "ALTITUDE  " + fmt_alt(a), W / 2 - 215, 645, accent=MINT,
         glyph=lambda cc, x, y, ac: (cc.drawLine(x, y + 9, x, y - 9, P(ac, 1, stroke=4)),
                                    cc.drawLine(x - 7, y - 2, x, y - 9, P(ac, 1, stroke=4)),
                                    cc.drawLine(x + 7, y - 2, x, y - 9, P(ac, 1, stroke=4))))
    wpop = 0.1 * bell(t, T_SPACE, T_SPACE + 0.1, T_SPACE + 0.3, T_SPACE + 0.6) + 0.12 * bell(t, T_TOP, T_TOP + 0.1, T_TOP + 0.4, T_TOP + 0.8)
    pill(c, f"YOUR WEIGHT  {wp:.0f}%", W / 2 + 225, 645, accent=mix(GOLD, MINT, cl(1 - wp / 100) * 1.0) if wp < 50 else GOLD, pop=wpop,
         glyph=lambda cc, x, y, ac: (rrect(cc, x - 10, y - 4, x + 10, y + 10, 4, P(ac)), cc.drawCircle(x, y - 7, 5, P(ac, 1, stroke=3))))


def render(c, t):
    v = scr_speed(t)
    jit = min(5.0, v / 500)
    sx, sy = shake_xy(t, [(0.9, 14, 0.5), (T_SPACE, 10, 0.5), (T_ISSK, 6, 0.6), (DN_B, 16, 0.45)])
    sx += jit * math.sin(t * 83); sy += jit * math.cos(t * 71)
    zoom = 1 - 0.22 * ss(seg(t, 9.0, 12.1)) * (1 - ss(seg(t, DN_A, DN_A + 0.9)))
    zoom += 0.06 * ss(seg(t, 12.1, DN_A)) * (1 - ss(seg(t, DN_A, DN_A + 0.6)))
    zoom += 0.035 * ss(seg(t, 0.0, 0.9)) * (1 - seg(t, 0.9, 1.1))
    for kt in (2.3, 3.9, T_SPACE, T_ISSK, DN_B):
        zoom += 0.05 * bell(t, kt - 0.05, kt + 0.08, kt + 0.25, kt + 0.7)
    c.save()
    c.translate(sx, sy)
    draw_world(c, t)
    c.save()
    c.translate(CAB_X, 860); c.scale(zoom, zoom); c.translate(-CAB_X, -860)
    lq = 0.05 * bell(t, DN_B - 0.02, DN_B + 0.04, DN_B + 0.1, DN_B + 0.4)
    if lq > 0:
        yb = CAB_Y + GROUND_OFF
        c.translate(0, yb); c.scale(1 + lq * 0.5, 1 - lq); c.translate(0, -yb)
    draw_cabin(c, t)
    c.restore()
    if DN_B <= t < DN_B + 0.6:      # dust puffs on touchdown
        u = seg(t, DN_B, DN_B + 0.6)
        yb = CAB_Y + GROUND_OFF - 10
        for k in range(6):
            sd = -1 if k % 2 else 1
            x = CAB_X + sd * (200 + 150 * eout(u) * (1 + k // 2 * 0.4))
            c.drawCircle(x, yb - 10 * k // 2 - 30 * u, 26 + 30 * u, P("#C9D2F2", 0.55 * (1 - u)))
    draw_iss(c, t)
    c.restore()
    # flashes: entering space, arriving at the top, landing back home
    for (T0, colr, amax) in ((T_SPACE, "#E9FFF6", 0.55), (T_TOP, "#FFF3D6", 0.4), (DN_B, "#FFFFFF", 0.35)):
        u = bell(t, T0 - 0.04, T0, T0 + 0.04, T0 + 0.35)
        if u > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P(colr, amax * u))
    if DN_A <= t < DN_B:
        k = math.sin(math.pi * seg(t, DN_A, DN_B))
        for j in range(18):
            x = (j * 61) % W
            y = (j * 157 - t * 3000) % H
            c.drawLine(x, y, x, y + 260, P(WHITE, 0.35 * k, stroke=5))
    cs = (1 - seg(t, END_A, 15.93)) if t >= 1.0 else seg(t, 0.8, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(0, 1530, W, H), lin_grad(0, 1530, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.75 * cs), ("#0B1030", 0.9 * cs)]))
    draw_hud(c, t)
    HOOK.draw(c, t, alpha=1 - seg(t, END_A, 15.93))
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR, seed=11)
    A.pad(freqs=(110, 164.81, 220, 277.18, 329.63, 440), gain=0.09)
    A.thump(0.0, 0.7)
    for k in range(1, 6):
        A.thump(0.07 + (k - 1) * 0.07, 0.12, 90)
    A.chime(0.0, 1046.5, g=0.06, dec=0.5)                 # "ding"
    A.chime(0.12, 784, g=0.05, dec=0.6)
    A.thump(0.9, 0.6, 45, dec=0.5)                        # launch
    A.rumble(0.9, 2.4, g=0.3, env=lambda u: (1 - u) ** 1.5)
    A.sweep(0.9, 11.9, 70, 150, g=0.05, saw=True)        # motor hum
    for (kt, _) in KEYS[1:-1]:
        A.thump(kt, 0.3, 55)
        A.chime(kt, 659.25 if kt < 5 else 880, g=0.06, dec=0.5)
    for tt in (1.5, 2.9, 4.4):
        A.whoosh(tt - 0.3, tt + 0.3, g=0.12)
    A.whoosh(4.4, 5.5, g=0.09, lo=600, hi=2500)          # plane
    A.chime(T_SPACE, 1318.5, g=0.08, dec=1.2); A.chime(T_SPACE + 0.08, 987.8, g=0.06, dec=1.2)
    A.whoosh(T_ISSK - 0.3, T_ISSK + 1.2, g=0.25, lo=200, hi=3500)
    t = 9.9                                               # day ticks speeding up
    while t < 11.8:
        A.tick(t, 0.1)
        t += lerp(0.3, 0.11, (t - 9.9) / 1.9)
    A.chime(T_TOP, 523.25, g=0.09, dec=1.4); A.chime(T_TOP + 0.1, 659.25, g=0.08, dec=1.4); A.chime(T_TOP + 0.2, 783.99, g=0.08, dec=1.6)
    A.beep(T_BTN, 880, 0.07, 0.08); A.beep(T_BTN + 0.1, 660, 0.07, 0.07)
    A.sweep(DN_A, DN_B, 1800, 300, g=0.06, saw=True)
    t = DN_A + 0.2                                         # counter ticks on the way down
    while t < DN_B - 0.1:
        A.tick(t, 0.07, 1800)
        t += 0.14
    A.whoosh(DN_A, DN_B, g=0.28, lo=150, hi=3000)
    A.thump(DN_B, 0.7, 45, dec=0.35)
    A.chime(DN_B + 0.05, 1046.5, g=0.06, dec=0.4)
    raw = path + ".raw.wav"
    A.save(raw)
    # match the channel's loudness (~-14 LUFS like earlier uploads), keep true peak under -1.5 dB
    import subprocess, os
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=4,loudnorm=I=-14.5:TP=-1.2:LRA=9", "-ar", "44100", path], check=True)
    os.remove(raw)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
