"""Pause challenge, FAST tempo test — same subject as the 15 C hit, but one chance EVERY second.
One object, one motion: a needle swings over Earth like a metronome, 60 C <-> -30 C, 3 C per frame.
The needle crosses 15 C at 0.5 s and then every 1.000 s (8 chances in 8 s), always at the top centre, always ONE frame.
No fail cut-scene, no rewind, no banner. Triangle wave -> the 8 s loop has no seam.
Fact: 15 C is roughly Earth's average surface temperature. Fiction: Earth heating and freezing within a second."""
import math, sys
import numpy as np
import skia
from flatkit import *
import pause_half as PH
from pause_half import LW, LH, S, TAU, _xx, _yy, DITH, BG, C, hexa, disc
from pause_split import cat_big
from pause_uranus import ground

N, HALF, STEP, T_OK = 240, 30, 3, 15
DUR = (N + 0.5) / FPS
EX, EY, ER = 90, 154, 50
CX, CY = 36, 222
SWING = 72                                                # needle swing, degrees each side
RG = 402                                                  # gauge radius (output px)

_X, _Y = (_xx - EX) / ER, (_yy - EY) / ER
_D2 = _X ** 2 + _Y ** 2
_IN = _D2 <= 1
_RR = np.hypot(_X, _Y)
_NZ = np.sqrt(np.clip(1 - _D2, 0, 1))
_LAT, _LON = np.arcsin(np.clip(_Y, -1, 1)), np.arctan2(_X, _NZ)
_B = np.clip(0.14 + 0.92 * (_X * -0.42 + _Y * -0.5 + _NZ * 0.74), 0, 0.999)
_Q = np.clip((_B * 5 + DITH * 0.9).astype(int), 0, 4)
HOT = ([hexa(h) for h in ("#4A0A14", "#8E1A18", "#D63F1C", "#FF7A2A", "#FFC45A")],
       [hexa(h) for h in ("#22080F", "#4A1216", "#7A2418", "#A93E20", "#D96A30")])
WARM = ([hexa(h) for h in ("#33202A", "#6B4438", "#A8744A", "#D3A063", "#F2D292")],
        [hexa(h) for h in ("#2E1C1C", "#5E3A28", "#8F6038", "#BC8A50", "#E4BC7C")])
COLD = ([hexa(h) for h in ("#16265C", "#2A4A8E", "#4C7ABE", "#86B2E2", "#C4E2FA")],
        [hexa(h) for h in ("#25325C", "#485E90", "#7C96C0", "#B2CAE6", "#E6F4FF")])
ICEP = [hexa(h) for h in ("#4C6AA8", "#8FB4E4", "#C4DEFA", "#EAF6FF", "#FFFFFF")]


def phase(f):
    """i = 0..30 inside one sweep, s = direction (+1 hot->cold, -1 cold->hot)"""
    f %= N
    return f % HALF, 1 if (f // HALF) % 2 == 0 else -1


def dev(f):
    i, s = phase(f)
    return s * (15 - i)                                   # +15 hottest ... 0 = jackpot ... -15 coldest


def temp(f):
    return T_OK + STEP * dev(f)


OKS = [f for f in range(N) if dev(f) == 0]
assert OKS == [15 + 30 * k for k in range(8)] and temp(0) == 60 and temp(N) == temp(0)


def earth(img, f):
    d = dev(f)
    lon = _LON + math.radians(12)
    j = np.clip(((_LAT / math.pi + 0.5) * PH.LAND.shape[0]).astype(int), 0, PH.LAND.shape[0] - 1)
    k = ((lon / TAU + 0.5) * PH.LAND.shape[1]).astype(int) % PH.LAND.shape[1]
    land, dry = PH.LAND[j, k], PH.DRY[j, k]
    cn = np.sin(lon * 3.3 + _LAT * 6 + 2) + 0.7 * np.sin(lon * 8.1 - 1.7 * _LAT)
    if d == 0:
        oc, la = PH.OC, PH.LA
    elif d > 0:
        u = cl((d - 1) / 9)
        oc = [lerp(a, b, u) for a, b in zip(WARM[0], HOT[0])]; la = [lerp(a, b, u) for a, b in zip(WARM[1], HOT[1])]
    else:
        oc, la = COLD
    for q in range(5):
        m = _IN & (_Q == q)
        img[m & ~land] = oc[q]; img[m & land] = la[q]
        if d == 0:
            img[m & land & dry] = PH.DR[q]
            img[m & (np.abs(_LAT + 0.06 * np.sin(lon * 9)) > 1.2)] = ICEP[q]
            img[m & (cn > 1.36)] = PH.CLD[q]
        if d < 0:                                         # ice closes in from both poles
            lim = lerp(1.05, -0.1, cl((-d - 1) / 13))
            img[m & (np.abs(_LAT) + 0.10 * np.sin(lon * 6 + 1) + 0.07 * np.sin(lon * 13) > lim)] = ICEP[q]
    if d > 4:                                             # glowing cracks
        cr = np.abs(np.sin(lon * 6.3 + 2.2 * np.sin(_LAT * 5)) * np.cos(_LAT * 6.1 + 1.6 * np.sin(lon * 4))) < 0.09 * cl((d - 4) / 9)
        img[_IN & land & cr] = hexa("#FFD25A")
    px = 1 / ER
    img[(_RR > 1) & (_RR <= 1 + 1.5 * px)] = C['k']
    if d == 0:
        img[(_RR > 1) & (_RR <= 1 + 3 * px)] = hexa("#FFFFFF")
    else:
        k = abs(d) / 15
        g = hexa("#FF7A2E") if d > 0 else hexa("#9ADCFF")
        img[(_RR > 1 + 1.5 * px) & (_RR <= 1 + (2 + 5 * k) * px) & (DITH > 0.25 - 0.5 * k)] = g


def scene(f):
    d = dev(f)
    img = BG.copy()
    if d == 0:
        an = np.arctan2(_Y, _X)
        w = np.floor((an / TAU + 0.5) * 24 + 0.5).astype(int) % 2 == 0
        img[w] = hexa("#14685A"); img[~w] = hexa("#0D4048")
        lim = 2.2 + DITH * 0.5
        img[w & (_RR < lim)] = hexa("#23997A"); img[~w & (_RR < lim - 0.3)] = hexa("#157262")
    else:
        a = 0.34 * abs(d) / 15
        img = img * (1 - a) + (hexa("#8A1E1E") if d > 0 else hexa("#1E66AA")) * a
    earth(img, f)
    if d == 0:
        cat_big(img, CX, CY - 5, 50, f, True, bibbed=False)
    elif d > 0:
        cat_big(img, CX, CY, 50, f, False, force="worry", look=1.4, bibbed=False)
        for k in range(3):                                # sweat
            q = (f / 15 + k / 3) % 1
            disc(img, CX + (31 + 7 * q) * (1 if k % 2 else -1), CY - 14 + 7 * k + 14 * q * q, 1.6, 2.4, C['q'])
    else:                                                 # shiver
        cat_big(img, CX + (1 if f % 2 and d < -3 else 0), CY, 50, f, False, force="worry", look=1.4, bibbed=False)
        fr = np.hypot(_xx - CX, _yy - CY)
        img[(fr <= 30) & (fr > 30 - 7 * cl(-d / 12) + 3 * np.sin(np.arctan2(_yy - CY, _xx - CX) * 9))] = hexa("#EAF6FF")
    ground(img, False)
    return np.clip(img, 0, 255).astype(np.uint8)


def pol(deg, r):
    a = math.radians(deg - 90)
    return EX * S + r * math.cos(a), EY * S + r * math.sin(a)


def gauge(c, f):
    d = dev(f); ok = d == 0
    box = skia.Rect.MakeLTRB(EX * S - RG, EY * S - RG, EX * S + RG, EY * S + RG)
    c.drawArc(box, -90 - SWING, 2 * SWING, False, P("#0A0820", 0.95, stroke=50))
    cols = ["#FF4E4E", "#FF6A4A", "#FF8F4E", "#FFC06A", "#8FD8FF", "#62B8FF", "#4F93FF", "#4F6BFF"]
    st = 2 * SWING / 8
    for k, h in enumerate(cols):
        p = P(h, stroke=30, cap=False)
        c.drawArc(box, -90 - SWING + k * st, st + 0.3, False, p)
    c.drawArc(box, -92.2, 4.4, False, P("#0A0820", stroke=50, cap=False))
    c.drawArc(box, -91.5, 3.0, False, P(MINT, stroke=58, cap=False))
    a = -d / 15 * SWING
    if ok:
        c.drawCircle(*pol(0, RG), 62, P(GOLD, 0.9, blur=22))
    x0, y0 = pol(a, RG - 62); x1, y1 = pol(a, RG + 30)
    c.drawLine(x0, y0, x1, y1, P("#0A0820", stroke=32)); c.drawLine(x0, y0, x1, y1, P(GOLD if ok else WHITE, stroke=18))


def ui(c, f):
    d = dev(f); ok = d == 0; v = temp(f)
    shadow_text(c, "STOP EARTH AT", W / 2, 206, font(TF_BLACK, 92), WHITE, 1)
    shadow_text(c, "EXACTLY 15°C", W / 2, 318, font(TF_BLACK, 122), MINT, 1)
    shadow_text(c, "1 CHANCE EVERY SECOND", W / 2, 384, font(TF_BLACK, 46), GOLD, 1, track=1)
    gauge(c, f)
    l, r, t, b = 424, 1026, 1262, 1496
    hc = MINT if ok else ("#FF8A5C" if d > 0 else "#7FD0FF")
    if ok:
        rrect(c, l - 8, t - 8, r + 8, b + 8, 42, P(MINT, 0.8, blur=22))
    rrect(c, l, t, r, b, 36, P("#0A0820", 0.95)); rrect(c, l, t, r, b, 36, P(hc, stroke=8))
    cx = (l + r) / 2
    if ok:
        draw_text(c, "PERFECT!", cx, t + 128, font(TF_BLACK, 104), P(MINT))
        draw_text(c, "15°C · 0 ms OFF", cx, t + 196, font(TF_BLACK, 48), P(WHITE))
    else:
        draw_text(c, f"{abs(v - T_OK)}° OFF", cx, t + 128, font(TF_BLACK, 124), P(hc))
        s = f"{v}°C · TOO {'HOT' if d > 0 else 'COLD'} · {round(abs(d) * 1000 / FPS)} ms".replace("-", "−")
        draw_text(c, s, cx, t + 196, font(TF_BLACK, fit_size(s, TF_BLACK, 42, r - l - 50)), P(WHITE))
    shadow_text(c, "@thespacecut", cx, 1612, font(TF_BOLD, 30), "#EDEFFF", 0.85, track=1)


def render(c, t):
    f = int(round(t * FPS)) % N
    big = np.repeat(np.repeat(scene(f), S, 0), S, 1)
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = big; rgba[..., 3] = 255
    c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 0, skia.SamplingOptions(skia.FilterMode.kNearest))
    ui(c, f)


def audio(path):
    """metronome: soft tick-tick-tick, then the DING exactly on every 15 C frame, so the thumb can learn the beat"""
    from scipy.io import wavfile
    sr = 44100; L = int(N / FPS * sr)
    A = Audio(2 * N / FPS)                                # rendered twice, second pass kept: tails wrap round the loop
    for k in range(16):
        tm = 0.5 + k
        if tm >= 2 * N / FPS: break
        for q, g in ((0.75, .10), (0.5, .14), (0.25, .20)):
            A.tick(tm - q if tm - q > 0 else 0, g=g, f=1500 + 300 * (1 - q)); A.thump(max(0, tm - q), g * 1.3, 110, dec=0.05)
        A.thump(tm, 0.5, 62, dec=0.16)
        A.chime(tm, 1318.5 if k % 2 == 0 else 1568, g=0.26, dec=0.16)
        A.sweep(max(0, tm - 0.5), tm, 220, 440, g=0.035); A.sweep(tm, tm + 0.5, 440, 220, g=0.035)
    o = A.out[L:2 * L]
    o = o / np.max(np.abs(o)); o = np.tanh(1.8 * o) / np.tanh(1.8) * 0.62
    wavfile.write(path, sr, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    audio(sys.argv[2]) if sys.argv[1] == "audio" else run(render, DUR, sys.argv)
