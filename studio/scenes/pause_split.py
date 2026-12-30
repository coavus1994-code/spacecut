"""Pause challenge #15b — Cosmo and a black hole share Earth for dinner. Pause = cut. Cut it EXACTLY 50/50 or he eats everything.
Every frame is a finished cut with its own result: Cosmo's share grows 1 % of Earth's volume per frame (5 % -> 50 % at frame 45 =
1.5 s), both faces react live to their share. Miss it -> the knife slips, the black hole gets a crumb, rages and swallows the table.
Fiction: the diners. Volume shares and core sizes are real."""
import math, sys
import numpy as np
import skia
from flatkit import *
import pause_half as PH
from pause_half import (LW, LH, S, TAU, _xx, _yy, DITH, BG, C, hexa, cut_of, ramp, LAND, DRY, ICE, OC, LA, DR, CLD, disc, stamp, spr, hole, CONF, STREAK)

F_OK, F_SLIP, F_RAGE, F_EAT, F_GONE, F_CARD, F_BURP, F_RW, N = 45, 55, 59, 67, 74, 74, 86, 101, 114
DUR = (N + 0.5) / FPS
SLIP = [68, 82, 92, 96]
EX, EY, ER = 90, 163, 41
CAT, HOL = (33, 106), (147, 106)
MNT, PNK = "#7EF0C8", "#FF7AE0"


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
    """Cosmo's share in %"""
    return 5 + g if g < F_SLIP else SLIP[min(3, g - F_SLIP)]


CUT = {v: cut_of(v) for v in range(1, 100)}
CUT[50] = 0.0


# ---------------------------------------------------------------- Earth cake: two pieces with glowing insides
def piece(img, side, x0, cx, cy, r, fa, gold=False):
    dx, dy = (_xx - cx) / r, (_yy - cy) / r
    d2 = dx * dx + dy * dy
    fu = (dx - x0) / fa
    face = fu * fu + dy * dy <= max(0.0, 1 - x0 * x0)
    body = (d2 <= 1) & ((dx <= x0) if side < 0 else (dx >= x0)) & ~face
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(dy, -1, 1)); lon = np.arctan2(dx, nz) + math.radians(14)
    j = np.clip(((lat / math.pi + 0.5) * 360).astype(int), 0, 359); i = ((lon / TAU + 0.5) * 720).astype(int) % 720
    b = np.clip(0.14 + 0.95 * (dx * -0.40 + dy * -0.55 + nz * 0.72), 0, 0.999)
    ramp(img, body, b, OC); ramp(img, body & LAND[j, i], b, LA); ramp(img, body & DRY[j, i], b, DR)
    cn = np.sin(lon * 3.3 + lat * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * lat) + 0.4 * np.sin(lon * 13 + lat * 9)
    ramp(img, body & ((cn > 1.4) | ICE[j, i] | (np.abs(lat) > 1.30)), np.clip(b + 0.15, 0, 0.999), CLD)
    rad = np.sqrt(x0 * x0 + fu * fu + dy * dy) - 0.03 * DITH
    for t, h in ((9, "#8A2A1E"), (0.90, "#B93A22"), (0.78, "#D9532A"), (0.66, "#F07A2E"), (0.555, "#FFA531"), (0.44, "#FFC542"),
                 (0.32, "#FFE066"), (0.20, "#FFF6C4"), (0.11, "#FFFFFF")):
        img[face & (rad < t)] = hexa(h)
    whole = body | face
    p = np.pad(whole, 1)
    edge = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~whole
    img[edge] = C['Y'] if gold else C['k']


def draw_earth(img, g, v, cx=EX, cy=EY, r=ER, gap=None):
    ok = g == F_OK
    x0 = CUT[v]
    gap = gap if gap is not None else (15 if ok else 7)
    fa = 0.34 if ok else 0.17
    piece(img, -1, x0, cx - gap, cy, r, fa, ok)
    piece(img, 1, x0, cx + gap, cy, r, fa, ok)
    return cx + x0 * r


# ---------------------------------------------------------------- the diners
def line(img, x0, y0, x1, y1, th, colr):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy + 1e-6
    u = np.clip(((_xx - x0) * dx + (_yy - y0) * dy) / L2, 0, 1)
    img[np.hypot(_xx - x0 - u * dx, _yy - y0 - u * dy) <= th / 2] = colr


def arc(img, cx, cy, r, th, a0, a1, colr):
    an = np.arctan2(_yy - cy, _xx - cx)
    img[(np.abs(np.hypot(_xx - cx, _yy - cy) - r) <= th / 2) & (an >= a0) & (an <= a1)] = colr


def tri(img, p, colr):
    (ax, ay), (bx, by), (cx_, cy_) = p
    d1 = (_xx - bx) * (ay - by) - (ax - bx) * (_yy - by)
    d2 = (_xx - cx_) * (by - cy_) - (bx - cx_) * (_yy - cy_)
    d3 = (_xx - ax) * (cy_ - ay) - (cx_ - ax) * (_yy - ay)
    img[~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))] = colr


def bib(img, x, y, w):
    for th, h in ((1.6, "#140F2E"), (0, "#FFFFFF")):
        tri(img, ((x - w - th, y - th), (x + w + th, y - th), (x, y + w * 1.25 + th)), hexa(h))
    m = np.zeros((LH, LW, 3)); tri(m, ((x - w, y), (x + w, y), (x, y + w * 1.25)), 1.0)
    q = (m[..., 0] > 0) & (((_xx - x + 60).astype(int) // 3 + (_yy - y + 60).astype(int) // 3) % 2 == 0)
    img[q] = hexa("#FF4E5E")


def fork(img, x, y, flip=1):
    for th, h in ((2, "#140F2E"), (0, "#DDE3F7")):
        line(img, x, y, x, y + 26, 2.4 + th, hexa(h))
        for k in (-3, 0, 3):
            line(img, x + k, y - 9, x + k, y - 1, 1.6 + th, hexa(h))
        line(img, x - 3, y - 1, x + 3, y - 1, 2.2 + th, hexa(h))


def cat_big(img, x, y, own, g, ok, force=None, look=1.0, bibbed=True):
    """own = Cosmo's share: sobbing when tiny, smug when huge"""
    d = own - 50
    mood = "joy" if ok else ("cry" if d < -22 else "worry" if d < 0 else "smug" if d < 12 else "greed")
    mood = force or mood
    if mood == "cry":
        x += 1 if g % 2 else -1
    k = C['k']
    disc(img, x, y + 44, 25.5, 24, k); disc(img, x, y + 44, 24, 22.5, C['w']); disc(img, x + 9, y + 48, 14, 18, C['s']); disc(img, x + 4, y + 46, 16, 18, C['w'])
    R = 30
    disc(img, x, y, R + 1.6, R + 1.6, k); disc(img, x, y, R, R, C['w']); disc(img, x + 1, y + 1, R - 0.6, R - 0.6, C['s']); disc(img, x - 0.6, y - 0.6, R - 1, R - 1, C['w'])
    disc(img, x, y, R - 3, R - 3, C['G'])
    fur, dk = (C['o'], C['d']) if mood != 'sick' else (hexa('#9BE07A'), hexa('#5FA84E'))
    fy = y + 5
    for s_ in (-1, 1):                                    # ears
        dr = 5 if mood in ("cry", "worry") else 0
        tri(img, ((x + s_ * 7, fy - 13), (x + s_ * 19, fy - 6), (x + s_ * (18 + dr * 0.6), fy - 23 + dr)), k)
        tri(img, ((x + s_ * 8, fy - 12), (x + s_ * 18, fy - 7), (x + s_ * (17 + dr * 0.6), fy - 20.5 + dr)), fur)
        tri(img, ((x + s_ * 11, fy - 12), (x + s_ * 16, fy - 9), (x + s_ * (15.6 + dr * 0.6), fy - 17 + dr)), C['p'])
    disc(img, x, fy, 21.5, 17.5, k); disc(img, x, fy, 20.4, 16.4, fur)
    for t in (-5, 0, 5):
        line(img, x + t, fy - 15, x + t * 0.8, fy - 10, 1.8, dk)
    for s_ in (-1, 1):
        line(img, x + s_ * 19, fy + 1, x + s_ * 15, fy + 2, 1.6, dk); line(img, x + s_ * 18, fy + 5, x + s_ * 15, fy + 5, 1.6, dk)
    disc(img, x, fy + 9, 9.5, 6, C['c']); disc(img, x, fy + 5.6, 2, 1.4, C['p'])
    W_, K_ = hexa("#FFFFFF"), hexa("#140F2E")
    for s_ in (-1, 1):
        ex, ey = x + s_ * 9.2, fy - 1.5
        if mood == "joy":
            arc(img, ex, ey + 3, 5, 2.2, -math.pi, 0, K_)
            continue
        if mood == "sick":
            line(img, ex - 4.5, ey - 4.5, ex + 4.5, ey + 4.5, 2.6, K_); line(img, ex - 4.5, ey + 4.5, ex + 4.5, ey - 4.5, 2.6, K_)
            continue
        ry = {"cry": 7.4, "worry": 7, "smug": 6, "greed": 7.4, "sniff": 7.2}[mood]
        disc(img, ex, ey, 6.6, ry + 0.8, K_); disc(img, ex, ey, 5.6, ry, W_)
        px_ = ex + (2.0 if mood != "greed" else 1.2) * look
        disc(img, px_, ey + (1.5 if mood == "cry" else -2 if mood == "sniff" else 1), 3.4, 4.2, K_)
        disc(img, px_ - 1.2, ey - 1, 1.3, 1.6, W_)
        if mood == "cry":
            disc(img, px_ + 1, ey + 3, 1, 1, W_)
        if mood in ("cry", "worry"):
            line(img, ex - s_ * 4.5, ey - ry - 4, ex + s_ * 4.5, ey - ry - 0.5, 2.0, dk * 0.7)
        if mood in ("smug",):
            m = (np.hypot((_xx - ex) / 6.8, (_yy - ey) / (ry + 1)) <= 1) & (_yy < ey - 1)
            img[m] = fur; line(img, ex - 6, ey - 1, ex + 6, ey - 1, 1.8, K_)
        if mood == "cry":                                 # tear streams
            for q in range(4):
                yy = ey + 7 + ((q * 5 + g * 2) % 20)
                line(img, ex + s_ * 4, ey + 6, ex + s_ * 5, ey + 18, 3.0, C['Q'])
                disc(img, ex + s_ * 5, yy, 1.4, 2, C['q'])
    if mood == "cry":
        disc(img, x, fy + 12, 5.5, 3.6 + (g % 4 < 2), K_); disc(img, x, fy + 14, 3.4, 1.7, C['p'])
    elif mood == "sick":
        disc(img, x, fy + 12, 6, 4.4, K_); disc(img, x + 1, fy + 15, 3.4, 4.6, hexa("#D65A86"))
    elif mood == "sniff":
        line(img, x - 2, fy + 11, x + 2, fy + 11, 1.6, K_); disc(img, x, fy + 5.2 - (g % 8 < 4), 2.8, 2.0, C['p'])
    elif mood == "worry":
        arc(img, x, fy + 14, 4, 1.8, -math.pi, 0, K_)
    elif mood == "joy":
        disc(img, x, fy + 10, 6, 5, K_); disc(img, x, fy + 12.5, 4, 2.4, C['p'])
        for s_ in (-1, 1):
            disc(img, x + s_ * 15, fy + 6, 3, 2, C['p'])
    elif mood == "smug":
        arc(img, x + 1, fy + 7, 5, 1.8, 0.1, math.pi - 0.6, K_)
    else:
        disc(img, x, fy + 11, 6.5, 4.5, K_); disc(img, x, fy + 13, 4, 2.2, C['p']); line(img, x + 6, fy + 13, x + 6, fy + 19 + g % 3, 2, C['q'])
    arc(img, x, y, R - 6, 2.0, -2.9, -2.1, C['g']); disc(img, x + 15, y - 15, 1.5, 1.5, C['g'])
    line(img, x + 17, y - 26, x + 19, y - 33, 2, C['s']); disc(img, x + 19.5, y - 34.5, 2.6, 2.6, k); disc(img, x + 19.5, y - 34.5, 1.8, 1.8, C['r'])
    if bibbed:
        bib(img, x, y + 31, 12)


def hole_big(img, x, y, own, g, ok, rage=0.0, r=28):
    """own = the black hole's share: grins when big, furious when small"""
    d = own - 50
    mood = "joy" if ok else ("grin" if d > 14 else "suspect" if d > 0 else "mad" if d > -12 else "rage")
    if mood in ("mad", "rage"):
        a = 1 if mood == "mad" else 2
        x += a if g % 2 else -a
    X, Y = _xx - x, _yy - y
    rr, an = np.hypot(X, Y), np.arctan2(Y, X)
    hot = mood in ("mad", "rage")
    wob = (0.8 if not hot else 2.2) * np.sin(an * 7 + g * 0.9)
    tw = np.sin(an * 2 - g * 0.5) + DITH
    c1, c2, c3, c4 = ("#C8371F", "#8E1F5E", "#FF8A2E", "#FFF1B8") if not hot else ("#FF2E2E", "#C2102E", "#FF6A2E", "#FFE27A")
    m = rr < r + 6 + wob
    img[m & (tw > -0.2)] = hexa(c1); img[m & (tw <= -0.2)] = hexa(c2)
    img[rr < r + 4 + wob * 0.5] = hexa(c3); img[rr < r + 2] = hexa(c4)
    img[rr < r + 0.5] = hexa("#05030C") if not hot else hexa("#1C0308")
    img[(rr < r) & (rr > r * 0.72) & (X + Y > 0) & (DITH > 0.2)] = hexa("#24104A") if not hot else hexa("#4A0A14")
    W_, K_ = hexa("#FFFFFF"), hexa("#05030C")
    mx, my = x, y + 10
    for s_ in (-1, 1):
        ex, ey = x + s_ * 9.5, y - 8
        if mood == "joy":
            arc(img, ex, ey + 3, 6, 2.4, -math.pi, 0, hexa("#FFE27A")); continue
        ew = {"grin": 8, "suspect": 7.4, "mad": 7.8, "rage": 8.6}[mood]
        disc(img, ex, ey, ew + 1.4, ew + 1.4, hexa("#FF8A2E") if not hot else hexa("#FF2E2E")); disc(img, ex, ey, ew, ew, W_)
        pr = {"grin": 4.2, "suspect": 3.2, "mad": 2.6, "rage": 1.8}[mood]
        px_ = ex - (2.6 if mood != "rage" else 1.5)
        disc(img, px_, ey + 2, pr, pr, K_)
        if mood == "grin":
            disc(img, px_ - 1, ey + 0.4, 1.4, 1.4, W_)
        if mood in ("suspect", "mad", "rage"):
            sl, off = {"suspect": (0.0, -2.0), "mad": (0.5, -2.2), "rage": (0.75, -2.5)}[mood]
            yy = ey + off - s_ * sl * (_xx - ex)
            img[(np.hypot(_xx - ex, _yy - ey) <= ew + 1.6) & (_yy < yy)] = hexa("#05030C") if not hot else hexa("#1C0308")
            img[(np.abs(_yy - yy) < 1.4) & (np.abs(_xx - ex) < ew + 1.5)] = hexa("#FF8A2E") if not hot else hexa("#FF3B2E")
    if mood in ("joy",):
        disc(img, mx, my, 9, 7, hexa("#FFE27A")); disc(img, mx, my, 7.6, 5.6, hexa("#7A1238")); img[(np.hypot((_xx - mx) / 9, (_yy - my) / 7) <= 1) & (_yy < my - 2)] = hexa("#05030C")
        for s_ in (-1, 1):
            disc(img, x + s_ * 18, y + 4, 3.4, 2.2, hexa("#E0508A"))
    elif mood == "suspect":
        line(img, mx - 7, my + 1, mx + 7, my - 1, 2.2, hexa("#FFE27A"))
    else:
        mw, mh = {"grin": (17, 7.5 + (g % 6 < 3)), "mad": (14, 5), "rage": (17, 9 + g % 2)}[mood]
        flat = my - 3.5 if mood == "grin" else my - mh
        area = (np.hypot((_xx - mx) / mw, (_yy - my + (3.5 if mood == "grin" else 0)) / (mh + (3.5 if mood == "grin" else 0))) <= 1) & (_yy >= flat)
        p = np.pad(area, 1)
        big = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        img[big] = hexa("#FFB03B") if not hot else hexa("#FF6A2E"); img[area] = hexa("#5A0F2E")
        n = 7 if mood != "rage" else 6
        for t in range(n):
            tx = mx - mw + (t + 0.5) * 2 * mw / n; hw = mw / n
            col_ = np.abs(_xx - tx) < 1e9
            top = np.where(area, _yy, 1e9).min(0)[int(np.clip(tx, 0, LW - 1))]; bot = np.where(area, _yy, -1).max(0)[int(np.clip(tx, 0, LW - 1))]
            L = min(6.0, (bot - top) * (0.5 if hot else 0.62))
            img[area & (np.abs(_xx - tx) < hw * (1 - (_yy - top) / max(L, 1))) & (_yy < top + L)] = W_
            if hot:
                img[area & (np.abs(_xx - tx) < hw * (1 - (bot - _yy) / max(L, 1))) & (_yy > bot - L)] = W_
        if mood == "grin":                                # tongue + drool
            disc(img, mx - 3, my + 4.5, 6, 2.6, hexa("#FF6FA0"))
            line(img, mx - 11, my + 2, mx - 11, my + 9 + (g * 2) % 9, 2.6, C['q'])
    if mood == "rage":                                    # steam + vein
        for s_ in (-1, 1):
            for q in range(3):
                t = ((g + q * 3) % 9) / 9
                disc(img, x + s_ * (r + 2 + 12 * t), y - 18 - 13 * t, 2 + 3 * t, 2 + 3 * t, hexa("#FFD9D0") if q % 2 else hexa("#FF9A8A"))
        for a_ in (0.4, 1.9, 3.5, 5.0):
            line(img, x + 15 + 1.5 * math.cos(a_), y - 21 + 1.5 * math.sin(a_), x + 15 + 5 * math.cos(a_), y - 21 + 5 * math.sin(a_), 2, hexa("#FF3B2E"))
    bib(img, x, y + 27, 12)


def table(img):
    ty = 197
    m = _yy >= ty
    ch = (((_xx.astype(int)) // 10 + ((_yy - ty).astype(int)) // 7) % 2 == 0)
    img[m & ch] = hexa("#E8455A"); img[m & ~ch] = hexa("#FFE9E0")
    sh = np.clip((_yy - ty - 12) / 95, 0, 1) + DITH * 0.12
    for t, k_ in ((0.12, 0.78), (0.30, 0.58), (0.5, 0.42), (0.7, 0.3)):
        q = m & (sh > t)
        img[q] = np.where(ch[q][:, None], hexa("#E8455A"), hexa("#FFE9E0")) * k_ + hexa("#150F39") * (1 - k_)
    img[(_yy >= ty - 1.5) & (_yy < ty)] = C['k']
    disc(img, EX, 205, 59, 8.6, C['k']); disc(img, EX, 204.4, 57.6, 7.4, hexa("#FFFFFF")); disc(img, EX, 205, 46, 5, hexa("#C9D3F0"))


def knife(img, x, tip):
    k = C['k']
    top = tip - 58
    m = (np.abs(_xx - x) < 8.6) & (_yy > top + 20) & (_yy < tip + 1.5 - np.clip(_xx - x + 7, 0, 99) * 0.9 + 12)
    img[m] = k
    m = (np.abs(_xx - x) < 7) & (_yy > top + 21) & (_yy < tip - np.clip(_xx - x + 7, 0, 99) * 0.9 + 11)
    img[m] = hexa("#C6D2EE"); img[m & (_xx < x - 2)] = hexa("#FFFFFF"); img[m & (_xx > x + 4)] = hexa("#8C9BC8")
    m = (np.abs(_xx - x) < 5.6) & (_yy > top - 1.5) & (_yy < top + 21); img[m] = k
    m = (np.abs(_xx - x) < 4.2) & (_yy > top) & (_yy < top + 20); img[m] = hexa("#B4472E"); img[m & (_xx < x - 1.5)] = hexa("#E8754A")
    for q in (5, 13):
        disc(img, x, top + q, 1.4, 1.4, hexa("#FFE066"))


# ---------------------------------------------------------------- the frame
def scene(g, f):
    img = BG.copy()
    v = val(g)
    ok = g == F_OK
    if ok:
        an, rr = np.arctan2(_yy - EY, _xx - EX), np.hypot(_xx - EX, _yy - EY)
        w = np.floor((an / TAU + 0.5) * 32).astype(int) % 2 == 0
        img[w] = hexa("#6A32DB"); img[~w] = hexa("#3A1A8C")
        lim = 110 + DITH * 26
        img[w & (rr < lim)] = hexa("#FFB627"); img[~w & (rr < lim - 16)] = hexa("#FF7A3D"); img[w & (rr < lim - 34)] = hexa("#FFE27A")
    if g < F_EAT:
        rage = g >= F_RAGE
        cat_big(img, CAT[0], CAT[1], v, g, ok)
        table_done = False
        hole_big(img, HOL[0] - (0 if not rage else 1.2 * (g - F_RAGE)), HOL[1], 100 - v, g, ok, r=28 + (0.7 * (g - F_RAGE) if rage else 0))
        table(img)
        fork(img, 8, 168); fork(img, 172, 168)
        bob = 4 * abs(math.sin(math.pi * g / 6)) if g and g < F_SLIP else 0
        xk = EX + CUT[v] * ER
        if ok:
            draw_earth(img, g, v)
            for (x, y, ck, s_) in CONF:
                if y < 200 and math.hypot(x - CAT[0], y - CAT[1]) > 34 and math.hypot(x - HOL[0], y - HOL[1]) > 36 and math.hypot(x - EX, y - EY) > 58:
                    img[y:y + s_, x:x + s_ - 1] = C[ck]
            for (hx, hy) in ((90, 92), (76, 104), (104, 104)):   # hearts: everybody is happy
                disc(img, hx - 2.6, hy, 3.4, 3.4, hexa("#FF4E7A")); disc(img, hx + 2.6, hy, 3.4, 3.4, hexa("#FF4E7A")); tri(img, ((hx - 6, hy + 1), (hx + 6, hy + 1), (hx, hy + 8)), hexa("#FF4E7A"))
        else:
            draw_earth(img, g, v)
            top = EY - ER * math.sqrt(max(0.0, 1 - CUT[v] ** 2))
            knife(img, xk, top + 9 - bob)
            if g % 6 == 0 or g % 6 == 1:                  # sparks where the blade lands
                for q in range(6):
                    a = -math.pi * (q + 0.5) / 6
                    L = 5 + 5 * (g % 6)
                    line(img, xk + L * math.cos(a) * 1.4, top + 4 + L * math.sin(a), xk + (L + 4) * math.cos(a) * 1.4, top + 4 + (L + 4) * math.sin(a), 1.8, C['y'])
    else:
        u = g - F_EAT
        q = cl(u / (F_GONE - F_EAT))
        e = ss(q)
        hx, hy = lerp(HOL[0] - 9, 92, e), lerp(HOL[1], 146, e)
        r = lerp(34, 50, e) + (4 * math.exp(-(g - F_GONE) / 4) * math.sin((g - F_GONE) * 1.2) if g >= F_GONE else 0)
        gone = g >= F_GONE

        def inside(im):
            if gone:
                a = 0.12 * (g - F_GONE)
                disc(im, hx + 2, hy + 38 + math.sin(a), 6, 6, hexa("#1F5FDB")); disc(im, hx, hy + 36 + math.sin(a), 2.6, 2.6, hexa("#4FC766"))
                stamp(im, spr("blank" if g < F_BURP else "scream"), hx + 21 + 2 * math.sin(a), hy + 20, rot=0.25 * math.sin(a), sx=0.75, sy=0.75)
        table(img)
        mood, o = ("gulp", 1.3) if not gone else (("burp", 0.75 + 0.2 * math.sin(g * 2.4)) if F_BURP <= g < F_BURP + 8 else ("full", 0))
        mx, my = hole(img, g, hx, hy, r, mood, o, look=(-0.8, 0.4), inside=inside)
        if not gone:                                      # Earth, the knife and Cosmo are inhaled
            k_ = q ** 1.5
            if k_ < 0.8:
                draw_earth(img, g, v, lerp(EX, mx, k_), lerp(EY, my, k_), ER * (1 - 0.95 * k_), gap=7 * (1 - k_))
            stamp(img, spr("scream", g, True), lerp(CAT[0], mx, q ** 1.8), lerp(CAT[1], my, q ** 1.8), rot=-1.4 * q, sx=1.7 * (1 - 0.8 * q), sy=1.7 * (1 - 0.6 * q))
        if gone:
            bib(img, hx, hy + r - 4, 12)
        if F_BURP <= g < F_BURP + 12:
            w_ = g - F_BURP
            for k_ in range(9):
                d = 6 + (3.2 + 0.7 * (k_ % 4)) * w_
                a = math.pi + (k_ - 4) * 0.13
                sz = (2.4 + (k_ % 3)) * (1 + 0.10 * w_) * (1 if w_ < 8 else 1 - (w_ - 8) / 4)
                if sz > 0.8:
                    disc(img, mx - 10 + d * math.cos(a), my + d * math.sin(a), sz + 1, sz + 1, hexa("#2A7A4A"))
                    disc(img, mx - 10 + d * math.cos(a), my + d * math.sin(a), sz, sz, hexa("#A5EC7E") if k_ % 2 else hexa("#D8F7A8"))
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- crisp UI
PX0, PX1, PY0, PY1 = 62, 1018, 1376, 1560


def panel(c, f):
    g = g_of(f); v = val(g); ok = g == F_OK; rw = rewinding(f)
    d = abs(v - 50); early = g < F_OK
    sc = GOLD if ok or d <= 3 else ("#FFB27A" if early else PNK)
    l, r, tp, b = PX0, PX1, PY0, PY1
    if ok:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, 0.8, blur=24))
    rrect(c, l, tp, r, b, 30, P("#0A0820", 0.96)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#5B4BB0", stroke=8 if ok else 4))
    l1 = "REWIND" if rw else ("PERFECT CUT!" if ok else f"{d}% UNFAIR")
    l2 = "ONE MORE TRY?" if rw else ("0% OFF · 0 ms" if ok else f"{int(round(abs(g - F_OK) * 1000 / FPS))} ms {'EARLY' if early else 'LATE'}")
    draw_text(c, l1, l + 36, tp + 88, font(TF_BLACK, 76), P("#C9CCE8" if rw else sc), align="l")
    draw_text(c, l2, r - 36, tp + 84, font(TF_XB, 40), P(WHITE), align="r")
    x0, x1, y = l + 36, r - 36, tp + 138
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 19, x1, y + 19), 19, 19)
    c.drawRRect(rr, P("#2A2350"))
    if not rw and g < F_GONE:
        c.save(); c.clipRRect(rr, skia.ClipOp.kIntersect, True)
        xe = lerp(x0, x1, v / 100)
        c.drawRect(skia.Rect.MakeLTRB(x0, y - 19, xe, y + 19), P(MNT)); c.drawRect(skia.Rect.MakeLTRB(xe, y - 19, x1, y + 19), P(PNK))
        c.drawRect(skia.Rect.MakeLTRB(xe - 5, y - 19, xe + 5, y + 19), P(WHITE)); c.restore()
    c.drawLine((x0 + x1) / 2, y - 30, (x0 + x1) / 2, y + 30, P(GOLD, stroke=9))


def ui(c, f):
    g = g_of(f); v = val(g); ok = g == F_OK; rw = rewinding(f)
    parts = [("PAUSE TO CUT IT ", WHITE), ("50/50", GOLD)]
    f2 = font(TF_BLACK, fit_size("".join(p for p, _ in parts), TF_BLACK, 110, 970))
    x = W / 2 - sum(f2.measureText(p) for p, _ in parts) / 2
    for p, h in parts:
        w = f2.measureText(p); shadow_text(c, p, x + w / 2, 206, f2, h, 1); x += w
    s2 = "BOTH HAPPY!" if ok else "OR HE EATS EVERYTHING"
    shadow_text(c, s2, W / 2, 288, font(TF_BLACK, 62), MNT if ok else PNK, 1)
    if g < F_EAT and not rw:
        for (cx, val_, h) in ((CAT[0] * 6, v, MNT), (HOL[0] * 6, 100 - v, PNK)):
            big = 1 + 0.35 * abs(val_ - 50) / 50 * (1 if val_ > 50 else -0.6)
            shadow_text(c, f"{val_}%", cx, 404, font(TF_BLACK, 96 * big), GOLD if ok else h, 1)
    if ok:
        c.save(); c.translate(W / 2, 1290); c.rotate(-3)
        rrect(c, -420, -70, 420, 70, 26, P("#0A0820", 0.95)); rrect(c, -420, -70, 420, 70, 26, P(GOLD, stroke=8))
        l2 = "SHARE THIS WITH A FRIEND · BET THEY MISS"
        draw_text(c, "PERFECT 50/50", 0, 6, font(TF_BLACK, 74), P(GOLD)); draw_text(c, l2, 0, 48, font(TF_BLACK, fit_size(l2, TF_BLACK, 32, 760)), P(WHITE))
        c.restore()
    panel(c, f)
    shadow_text(c, "@thespacecut", W / 2, 1610, font(TF_BOLD, 30), "#EDEFFF", 0.9, track=1)
    if not rw and F_SLIP <= g < F_EAT:
        k = back_out(cl((g - F_SLIP + 1) / 3), 2.4)
        c.save(); c.translate(500, 560); c.rotate(-8); c.scale(k, k)
        shadow_text(c, "OOPS", 0, 40, font(TF_BLACK, 120), "#FFE066", 1); c.restore()
    if not rw and F_BURP <= g < F_BURP + 12:
        k = back_out(cl((g - F_BURP + 1) / 3), 2.4)
        c.save(); c.translate(215, 1190); c.rotate(-10); c.scale(k, k)
        shadow_text(c, "BURP", 0, 40, font(TF_BLACK, 130), "#A5EC7E", 1); c.restore()
    if not rw and g >= F_CARD:
        k = back_out(cl((g - F_CARD + 1) / 4))
        c.save(); c.translate(W / 2, 420); c.scale(k, k)
        rrect(c, -480, -100, 480, 100, 32, P("#0A0820", 0.96)); rrect(c, -480, -100, 480, 100, 32, P(GOLD, stroke=7))
        a_, b_ = "SHARE THIS WITH THE FRIEND", "WHO TAKES THE BIGGER HALF"
        draw_text(c, a_, 0, -14, font(TF_BLACK, fit_size(a_, TF_BLACK, 66, 890)), P(GOLD)); draw_text(c, b_, 0, 60, font(TF_BLACK, fit_size(b_, TF_BLACK, 66, 890)), P(WHITE))
        c.restore()


def render(c, t):
    f = int(round(t * FPS)) % N
    g = g_of(f)
    big = np.repeat(np.repeat(scene(g, f), S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    amp = 0.0
    if 0 < g < F_SLIP and g != F_OK:
        amp = 7 if g % 6 == 0 else 3 if g % 6 == 1 else 0
    elif F_SLIP <= g < F_RAGE:
        amp = 14
    elif F_RAGE <= g < F_EAT:
        amp = 5 + 2 * (g - F_RAGE)
    elif F_EAT <= g < F_GONE + 4:
        amp = 20 * (1 - (g - F_EAT) / 11)
    elif F_BURP <= g < F_BURP + 8:
        amp = 9
    if rewinding(f):
        amp = 0
    sx_, sy_ = amp * (1 if g % 2 else -1), amp * 0.6 * (1 if g % 3 else -1)
    c.save(); c.translate(W / 2 + sx_, H / 2 + sy_)
    if amp:
        c.scale(1.03, 1.03)
    c.translate(-W / 2, -H / 2)
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0, skia.SamplingOptions(skia.FilterMode.kNearest))
    c.restore()
    ui(c, f)


def audio(path):
    from scipy.io import wavfile
    A = Audio(DUR)
    A.pad(freqs=(110, 164.81, 220, 277.18), gain=0.05)
    rng = np.random.default_rng(3)
    for g in range(0, F_SLIP, 6):                         # knife chops on the plate: tock + metal ring, pitch climbs
        t = g / FPS
        A.thump(t, 0.5, 150, dec=0.06); A.chime(t, 1900 + 22 * g, g=0.07, dec=0.12); A.tick(t, g=0.2, f=1800)
    for g in range(F_OK - 9, F_OK, 3):
        A.beep(g / FPS, 880, 0.04, g=0.07)
    t = F_OK / FPS
    A.chime(t, 1318.5, g=0.36, dec=0.35); A.chime(t, 1661.2, g=0.2, dec=0.4); A.chime(t, 1975.5, g=0.18, dec=0.45); A.chime(t + 0.05, 2637, g=0.10, dec=0.4)
    t = F_SLIP / FPS
    A.sweep(t, t + 0.12, 2200, 500, g=0.2); A.thump(t + 0.12, 0.6, 120, dec=0.1)
    a, b = F_RAGE / FPS, F_EAT / FPS                      # growl rising into the gulp
    m = (A.t >= a) & (A.t < b); u = (A.t[m] - a) / (b - a)
    ph = np.cumsum((60 + 70 * u) * (1 + 0.2 * np.sin(2 * np.pi * 31 * A.t[m]))) / 44100
    A.out[m] += A.lp(2 * (ph % 1) - 1, 900) * (0.25 + 0.75 * u) * 0.8
    A.sweep(b, b + 0.24, 700, 80, g=0.36); A.thump(F_GONE / FPS, 0.95, 46, dec=0.4)
    a, b = F_BURP / FPS, (F_BURP + 11) / FPS
    m = (A.t >= a) & (A.t < b); u = (A.t[m] - a) / (b - a)
    ph = np.cumsum((118 - 46 * u) * (1 + 0.16 * np.sin(2 * np.pi * 27 * A.t[m]))) / 44100
    A.out[m] += A.lp(2 * (ph % 1) - 1, 1100) * np.sin(np.pi * u) ** 0.5 * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 23 * A.t[m]))) * 0.85
    A.sweep((F_RW + 1) / FPS, DUR, 300, 1900, g=0.09, saw=True)
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o)); o = np.tanh(2.0 * o) / np.tanh(2.0) * 0.62
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


assert [f for f in range(N) if val(g_of(f)) == 50] == [F_OK]

if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
