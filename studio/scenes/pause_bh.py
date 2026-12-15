"""Pause challenge #4 — pause at the EDGE of a black hole (0 m to the event horizon) and save Cosmo.
Cosmo drifts in on a tether from the ship (off-screen, upper left). Distance counts 1000 m -> 0 m, accelerating,
~56 m per frame at the end, so 0 m is ONE frame (jackpot: tether locks, YOU SAVED COSMO!).
Miss it -> tether snaps, Cosmo is stretched like spaghetti and vanishes into the horizon,
then the tether lowers a fresh Cosmo back to the start (story loop: "try again").
Game rule (stated in captions): in reality nothing that crosses the event horizon comes back, and near a small
black hole the stretching starts before the edge. Same pixel kit + Cosmo as pause_px."""
import math, random, sys
import numpy as np
import skia
from flatkit import *
import pause_px as PX
from pause_px import C, SPR, blit, disk_px, LW, LH, S, _xx, _yy

F_H = 33                      # jackpot frame: exactly 0 m
F_GONE = 60                   # Cosmo fully swallowed
F_NEW = 61                    # fresh Cosmo starts being lowered in
N = 84
DUR = (N + 0.5) / FPS        # +0.5 frame so int(DUR*FPS) == N (float safety)
TAU = 2 * math.pi
LOOPS = 2                     # delivered file = 2 loops (5.6 s)
D0 = 1000.0                   # metres at frame 0

BX, BY, BR = 82, 134, 22      # black hole centre / horizon radius (low-res px)
TILT = math.radians(-11)
CA, SA = math.cos(TILT), math.sin(TILT)
P0 = np.array([0.0, 52.0])    # sprite top-left at frame 0
FOOT = np.array([19.0, 48.5]) # under the boots (centre, bottom outline)
CONTACT = np.array([BX + 0.5, BY - BR - 1.6])               # boots' outline sits ON the mint edge line
P1 = CONTACT - FOOT                           # boots stand exactly on the edge line at the jackpot
BACK = np.array([12.0, 35.0]) # tether clip on Cosmo's suit
T0 = np.array([-3.0, 57.0])   # tether comes from the ship, off the left edge


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


ORANGE, EMBER, HOLE = hexa("#FF8A3D"), hexa("#C2410C"), hexa("#020206")


def prog(f):
    u = f / F_H
    return 0.3 * u + 0.7 * max(u, 0.0) ** 2.2        # linear before frame 0 (C1 join)


M_PER_PX = D0 / float(np.hypot(*(P1 - P0)))         # game scale: ~20 m per low-res pixel


def pulls(f):
    """spaghetti timing after the jackpot: boot dives in first, head follows"""
    u = cl((f - F_H) / (F_GONE - F_H))
    L = float(np.hypot(BX - CONTACT[0], BY - CONTACT[1]))
    return u, (L + 4) * cl(u * 1.5) ** 0.7, (L + 4 + 50.0) * ein(u) ** 1.25   # boots drop in right away


def dist_m(f):
    """distance from Cosmo's boot to the event horizon; exactly 0 only on F_H; None = no Cosmo on screen"""
    if f <= F_H:
        return int(round(D0 * (1 - prog(f))))
    if f < F_GONE:
        u, fp, hp = pulls(f)                                     # depth of the body's middle past the edge
        return -int(round((fp + hp) / 2 * M_PER_PX + 5 * (f - F_H)))
    if f < F_SEEN:
        return None
    return min(1000, int(round(D0 * (1 - prog(f - N)))))


def cosmo_pos(f):
    if f < F_NEW:
        return P0 + (P1 - P0) * prog(f)
    # lowered in from the upper left; Hermite that lands on frame 0 with frame 0's velocity
    u = (f - F_NEW) / (N - F_NEW)
    a = np.array([-34.0, 44.0])
    v1 = (P1 - P0) * (0.3 / F_H) * (N - F_NEW)
    h00, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * a + h01 * P0 + h11 * v1


F_SEEN = next(f for f in range(F_NEW, N) if cosmo_pos(f)[0] > -30)   # fresh Cosmo visible again
assert [f for f in range(N) if dist_m(f) == 0] == [F_H]


# ---------------------------------------------------------------- static layers
_r = random.Random(44)
DUST = [(_r.uniform(0, TAU), _r.choice((1, 2)), _r.random(), _r.choice('sqw')) for _ in range(26)]
TW = [(_r.randrange(2, LW - 2), _r.choice([_r.randrange(3, 28), _r.randrange(206, 237), _r.randrange(56, 160)]),
       _r.randrange(1, 4), _r.random()) for _ in range(34)]
TW = [w for w in TW if not (66 <= w[0] <= 120 and 88 <= w[1] <= 104)]   # keep clear of the horizon label                 # twinkles, also in the empty top/bottom
CONF = [(_r.randrange(LW), _r.randrange(54, 165), _r.choice('ympqr')) for _ in range(70)]
dx, dy = _xx + 0.5 - BX, _yy + 0.5 - BY
RX_, RY_ = dx * CA + dy * SA, -dx * SA + dy * CA          # disk frame
ELL = np.hypot(RX_, RY_ / 0.21)                          # elliptical radius of the flat disk
PHI_D = np.arctan2(RY_ / 0.21, RX_)
RAD = np.hypot(dx, dy)
ANG = np.arctan2(dy, dx)


def disk_layer(img, f, front):
    m = (ELL > BR + 5) & (ELL < 51) & ((RY_ >= 0) if front else (RY_ < 0))
    stripe = np.sin(PHI_D * 5 + ELL * 0.35 - TAU * 3 * f / N) > 0.45
    for lo, hi, colr in ((BR + 5, 30, C['w']), (30, 34, C['y']), (34, 41, C['Y']), (41, 46, ORANGE), (46, 51, EMBER)):
        mm = m & (ELL >= lo) & (ELL < hi)
        img[mm] = colr
        if hi > 36:
            img[mm & stripe] = C['y'] if hi <= 44 else C['Y']
    # dither the outer edge
    img[m & (ELL > 49) & (((_xx + _yy) % 2) == 0)] = img[0, 0]


def lens_ring(img, f):
    """the back of the disk, bent over (and under) the shadow by gravity"""
    top = dy < 0
    outer = np.where(top, BR + 10, BR + 5)
    m = (RAD > BR + 1.5) & (RAD < outer)
    stripe = np.sin(ANG * 6 + RAD * 0.6 + TAU * 3 * f / N) > 0.5
    img[m] = C['Y']
    img[m & (RAD < BR + 4)] = C['y']
    img[m & stripe & (RAD >= BR + 4)] = ORANGE
    img[m & (RAD > outer - 1.5) & (((_xx + _yy) % 2) == 0)] = EMBER
    img[(RAD > BR) & (RAD <= BR + 1.5)] = C['w']            # photon ring


def put(img, x, y, colr):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < LW and 0 <= y < LH:
        img[y, x] = colr


def line_px(img, a, b, colr, w=1, sag=0.0, upto=1.0):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 2
    for k in range(int(n * upto) + 1):
        u = k / n
        x = lerp(a[0], b[0], u)
        y = lerp(a[1], b[1], u) + sag * 4 * u * (1 - u)
        put(img, x, y, colr)
        if w > 1:
            put(img, x, y + 1, colr)


def warp_blit(img, spr, anchor_w, anchor_l, A, tint=0.0):
    """draw sprite with linear map A (local->world) so that local point anchor_l lands on world anchor_w"""
    Ai = np.linalg.inv(A)
    qx, qy = _xx + 0.5 - anchor_w[0], _yy + 0.5 - anchor_w[1]
    lx = Ai[0, 0] * qx + Ai[0, 1] * qy + anchor_l[0]
    ly = Ai[1, 0] * qx + Ai[1, 1] * qy + anchor_l[1]
    ix, iy = np.floor(lx).astype(int), np.floor(ly).astype(int)
    ok = (ix >= 0) & (ix < spr.shape[1]) & (iy >= 0) & (iy < spr.shape[0])
    keys = np.full(ix.shape, '.', dtype='<U1')
    keys[ok] = spr[iy[ok], ix[ok]]
    for k, colr in C.items():
        m = keys == k
        if tint > 0 and k in 'wsoc':
            colr = (colr.astype(np.float32) * (1 - tint) + np.array([255, 90, 70]) * tint).astype(np.uint8)
        img[m] = colr


def rot(a):
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def kick(spr, f):
    """flailing legs + tail flick (pixel edits on a copy)"""
    g = spr.copy()
    ph = (f // 3) % 2
    legs = g[43:49, 12:19].copy() if ph else g[43:49, 20:27].copy()
    if ph:
        g[43:49, 12:19] = '.'; g[42:48, 11:18][legs[:6, :7] != '.'] = legs[:6, :7][legs[:6, :7] != '.']
    else:
        g[43:49, 20:27] = '.'; g[42:48, 21:28][legs[:6, :7] != '.'] = legs[:6, :7][legs[:6, :7] != '.']
    return g


def sprite_affine(img, spr, f):
    """draw Cosmo stretched toward the hole (spaghetti) — inverse nearest-neighbour map"""
    u, foot_pull, head_pull = pulls(f)
    foot = cosmo_pos(F_H) + FOOT
    v = np.array([BX, BY]) - foot
    v /= np.linalg.norm(v)
    nrm = np.array([-v[1], v[0]])
    HL = 50.0                                   # boot-to-antenna length along the pull
    sx = max(0.05, (HL + foot_pull - head_pull) / HL)
    sy = max(0.2, 1 - 0.8 * cl(u * 1.6) ** 0.8)
    R_ = np.column_stack([v, nrm])              # columns: pull axis, cross axis
    A = R_ @ np.diag([sx, sy]) @ R_.T
    warp_blit(img, spr, foot + v * foot_pull, FOOT, A, tint=0.35 * u if u > 0.35 else 0.0)


def scene(f):
    t = f / FPS
    img = PX.BG.copy()
    for (x, y, per, ph) in TW:                  # twinkles, periodic in N
        if math.sin(TAU * per * f / N + ph * TAU) > 0.55:
            img[y, x] = (255, 255, 255)
            for (ax, ay) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= y + ay < LH and 0 <= x + ax < LW:
                    img[y + ay, x + ax] = (150, 156, 215)
    # infalling dust: spirals in, periodic in N
    for (a0, sz, ph, ck) in DUST:
        q = (ph + 2 * f / N) % 1.0
        r = BR + 2 + 44 * (1 - q) ** 1.5
        a = a0 + 2.4 * q
        x, y = BX + r * math.cos(a), BY + r * math.sin(a) * 0.55
        put(img, x, y, C[ck])
        if sz == 2:
            put(img, x - math.sin(a) * 1.2, y + math.cos(a) * 0.6, C[ck])
    disk_layer(img, f, front=False)
    lens_ring(img, f)
    img[RAD <= BR] = HOLE
    disk_layer(img, f, front=True)
    ring = (RAD > BR - 0.4) & (RAD <= BR + 2.4) & (dy < 4)       # the EDGE line the boots must touch
    img[ring & (RAD > BR + 1.4)] = C['M']                        # dark-mint outer rim for contrast on the glow
    img[ring & (RAD <= BR + 1.4)] = C['m']                                           # dashed EDGE line (top half, in front of the glow)
    jack = f == F_H
    # ---- Cosmo + tether
    if f <= F_H or f >= F_NEW:
        pos = cosmo_pos(f)
        clip = pos + BACK
        if jack:
            line_px(img, T0, clip, C['m'], w=2)
            line_px(img, T0 + np.array([0, -1]), clip + np.array([0, -1]), C['M'])
        else:
            slack = 7 * (1 - prog(f)) if f <= F_H else 7
            line_px(img, T0, clip, C['s'], sag=slack)
        if jack:
            spr = SPR["hero"]
        elif F_H - 7 < f < F_H:
            spr = SPR["shock"]
        elif F_NEW <= f < 76:
            spr = SPR["calm"]
        else:
            spr = SPR["worry"]
        if jack:
            blit(img, spr, int(round(pos[0])), int(round(pos[1])))
        else:
            near = cl(f / F_H) if f <= F_H else 0.0
            ang = math.radians(4 + 3 * near) * math.sin(TAU * 4 * f / N)       # wobble grows near the edge
            warp_blit(img, kick(spr, f), pos + np.array([18.0, 25.0]), np.array([18.0, 25.0]), rot(ang))
        if jack:
            for (x, y, ck) in CONF:
                in_cosmo = P1[0] - 1 <= x <= P1[0] + 37 and P1[1] - 1 <= y <= P1[1] + 50
                if not in_cosmo and RAD[y, x] > BR + 11:
                    img[y:y + 2, x:x + 1] = C[ck]
            for (sx_, sy_) in [(P1[0] - 4, P1[1] + 6), (P1[0] + 40, P1[1] + 2), (P1[0] + 38, P1[1] + 30)]:
                img[int(sy_), int(sx_) - 2:int(sx_) + 3] = C['y']; img[int(sy_) - 2:int(sy_) + 3, int(sx_)] = C['y']
    else:
        u = (f - F_H) / FPS
        # snapped tether: the ship's end recoils and swings back
        snap = cosmo_pos(F_H) + BACK
        rec = eout(cl(u / 0.5))
        end = snap + (T0 + np.array([10, 18]) - snap) * rec
        line_px(img, T0, end, C['s'], sag=4 + 3 * math.sin(u * 14) * (1 - rec))
        if u < 0.25:
            for k in range(6):
                a = k * TAU / 6
                put(img, snap[0] + math.cos(a) * (2 + 10 * u), snap[1] + math.sin(a) * (2 + 10 * u), C['y'])
        if f < F_GONE:
            sprite_affine(img, SPR["shock"], f)
            img[RAD <= BR] = HOLE                     # whatever crosses the horizon is gone
            disk_layer(img, f, front=True)
        # little flash on the photon ring when he's gone
        if F_GONE - 2 <= f < F_GONE + 4:
            k = 1 - (f - (F_GONE - 2)) / 6
            m = (RAD > BR) & (RAD <= BR + 1.5 + 2 * k)
            img[m] = C['w']
    return img


# ---------------------------------------------------------------- crisp UI
def status(f):
    d = dist_m(f)
    if d is None:
        return "GONE...", RED
    if d == 0:
        return "PERFECT!", MINT
    if 0 < d <= 120:
        return "SO CLOSE!", GOLD
    if f >= F_NEW and d is not None and d >= 1000 and f > F_H:
        return "TRY AGAIN!", GOLD
    return ("TOO EARLY", RED) if d > 0 else ("TOO LATE", RED)


def ui(c, f):
    d = dist_m(f)
    st, sc = status(f)
    perfect = d == 0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, 250, W - 40, 400), 36, 36), P("#0A0820", 0.42))
    shadow_text(c, "PAUSE AT THE BLACK HOLE'S EDGE!", W / 2, 318,
                font(TF_BLACK, fit_size("PAUSE AT THE BLACK HOLE'S EDGE!", TF_BLACK, 74, 980)), WHITE, 1)
    shadow_text(c, "Stop at exactly 0 m to save Cosmo!", W / 2, 376, font(TF_BOLD, 42), GOLD, 1)
    # in-scene label for the horizon
    la = 1 - cl((f - 18) / 6) if f < 40 else cl((f - 70) / 6)      # label leaves before Cosmo gets close
    if la > 0:
        lx, ly = 930, 760
        draw_text(c, "EVENT HORIZON", lx, ly, font(TF_BOLD, 36), P(MINT, la), align="r", track=2)
        draw_text(c, "cross it = no way back", lx, ly + 42, font(TF_SEMI, 32), P("#D4D8F2", la), align="r")
        c.drawLine(lx - 60, ly + 58, (BX + BR * 0.72) * S, (BY - BR * 0.72) * S - 6, P(MINT, 0.8 * la, stroke=3))
    l, tp, r, b = 90, 1330, 920, 1560
    if perfect:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(MINT, 0.6, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.9))
    rrect(c, l, tp, r, b, 30, P(MINT if perfect else "#43308A", stroke=5 if perfect else 4))
    draw_text(c, "DISTANCE TO THE EDGE", l + 40, tp + 52, font(TF_SEMI, 30), P("#9AA0C8"), align="l", track=3)
    draw_text(c, st, l + 40, tp + 124, font(TF_BLACK, fit_size(st, TF_BLACK, 64, 440)), P(sc), align="l")
    num = "— m" if d is None else (f"{d:,} m").replace("-", "−")
    draw_text(c, num, r - 40, tp + 126, font(TF_NUM, fit_size(num, TF_NUM, 80, 330)), P(sc), align="r")
    bx0, bx1, by = l + 40, r - 40, tp + 170
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, bx1, by + 11), 11, 11),
                lin_grad(bx0, 0, bx1, 0, ["#FF4E4E", "#FF4E4E", "#FFD27A", "#7EF0C8"]))
    X = lambda q: lerp(bx0, bx1, cl(q))
    q = 1.0 if d is None else 1 - d / D0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by - 11, X(q), by + 11), 11, 11), P(WHITE, 0.25))
    draw_text(c, "1,000 m", bx0, by + 48, font(TF_SEMI, 30), P("#B8BEE0"), align="l")
    draw_text(c, "0 m EDGE", bx1, by + 48, font(TF_SEMI, 30), P(MINT), align="r")
    if d is not None:
        mx = X(q) if d >= 0 else bx1
        c.drawCircle(mx, by, 21, P(RED if d < 0 else WHITE)); c.drawCircle(mx, by, 21, P("#0A0820", stroke=6))
    if not perfect:
        draw_text(c, "@thespacecut", (l + r) / 2, 1612, font(TF_SEMI, 28), P("#B8BEE0"), track=1)
    if perfect:   # jackpot banner (one frame)
        bl, bt, br_, bb = 110, 1580, 930, 1730           # empty bottom band: above IG UI, left of the buttons
        rrect(c, bl, bt, br_, bb, 32, P("#0A0820", 0.88))
        rrect(c, bl, bt, br_, bb, 32, P(GOLD, stroke=6))
        cx_ = (bl + br_) / 2
        f1 = font(TF_BLACK, fit_size("YOU SAVED COSMO!", TF_BLACK, 92, 740))
        draw_text(c, "YOU SAVED COSMO!", cx_, 1670, f1, P("#05071A", 0.7, blur=8))
        draw_text(c, "YOU SAVED COSMO!", cx_, 1664, f1, P(GOLD))
        draw_text(c, "Screenshot this & comment \"0 m\"", cx_, 1712, font(TF_BOLD, 34), P(WHITE))


def cam(f):
    if f <= F_H:
        z = 1 + 0.06 * ss(cl((f - 18) / (F_H - 18)))
    else:
        z = 1 + 0.06 * (1 - ss(cl((f - F_GONE) / 14)))
    sx_ = sy_ = 0.0
    if F_H < f <= F_H + 5:
        k = (F_H + 6 - f) / 5
        sx_, sy_ = 11 * k * (1 if f % 2 else -1), 7 * k * (-1 if f % 3 else 1)
    return z, sx_, sy_


def render(c, t):
    f = int(round(t * FPS)) % N
    img = scene(f)
    big = np.repeat(np.repeat(img, S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    z, sx_, sy_ = cam(f)
    fx, fy = BX * S - 60, BY * S - 140                 # zoom focus: between Cosmo and the hole
    c.save()
    c.translate(fx + sx_, fy + sy_); c.scale(z, z); c.translate(-fx, -fy)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0,
                skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    if F_H < f < F_H + 4:
        c.drawRect(skia.Rect.MakeWH(W, H), P(RED, 0.22 * (1 - (f - F_H - 1) / 3)))
    ui(c, f)


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81, 220), gain=0.10)
    for f in range(1, F_H):                                     # tick every 100 m
        if dist_m(f) // 100 != dist_m(f - 1) // 100:
            A.tick(f / FPS, g=0.10 + 0.14 * f / F_H, f=1600 + 1400 * f / F_H)
    A.sweep(0.0, F_H / FPS + 0.02, 140, 620, g=0.08)            # pull gets stronger
    A.whoosh(0.0, F_H / FPS + 0.05, g=0.18, lo=200, hi=2600)
    t0 = F_H / FPS
    A.chime(t0, 1318.5, g=0.24, dec=0.30)                       # 'ding' exactly on 0 m
    A.chime(t0, 659.25, g=0.12, dec=0.7)
    A.thump(t0 + 3 / FPS, 0.20, 170, dec=0.07)                  # tether snap (after the ding, quieter)
    A.sweep(t0 + 0.1, F_GONE / FPS, 700, 90, g=0.09, saw=True)   # stretchy 'nooo' slide
    A.thump(F_GONE / FPS, 0.32, 48, dec=0.3)
    A.thump(F_GONE / FPS, 0.18, 120, dec=0.1)
    A.whoosh(F_NEW / FPS, DUR, g=0.08, lo=300, hi=1200)
    from scipy.io import wavfile
    n = int(round(N / FPS * 44100))                            # exactly one loop (2.8 s), no end fade
    o = A.out[:n] / np.max(np.abs(A.out[:n]))
    o = np.tanh(2.2 * o) / np.tanh(2.2)                         # gentle soft limiter -> louder, peaks tamed
    o = o / np.max(np.abs(o)) * 0.60                            # ~-14 LUFS integrated
    o = np.tile(o, LOOPS)                                       # the delivered file plays the loop LOOPS times
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, (LOOPS * N + 0.5) / FPS, sys.argv)     # video = LOOPS loops; render() wraps f % N
