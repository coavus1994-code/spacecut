"""The Space Cut flat-vector kit: palette, easing, text, HUD (hook / slot counter / pill / captions + icons),
starfield, and a parallel render driver.  Scenes import this and supply render(t)."""
import math, random, sys, subprocess
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter/"
TF_BLACK = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-Black.otf")
TF_XB = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-ExtraBold.otf")
TF_BOLD = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-Bold.otf")
TF_SEMI = skia.Typeface.MakeFromFile(FONT_DIR + "Inter-SemiBold.otf")
TF_NUM = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf")
MINT, GOLD, RED, WHITE, NAVY = "#7EF0C8", "#FFD27A", "#FF4E4E", "#FFFFFF", "#0B1030"


# ---------------------------------------------------------------- basics
def col(h, a=1.0):
    h = h.lstrip("#")
    return skia.ColorSetARGB(max(0, min(255, int(a * 255))), int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(h1, h2, u):
    a = [int(h1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{int(round(x + (y - x) * cl(u))):02X}" for x, y in zip(a, b))


def P(h=WHITE, a=1.0, stroke=0, cap=True, blur=0):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ss(x):
    x = cl(x); return x * x * (3 - 2 * x)


def sss(x):
    x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10)


def ein(x):
    x = cl(x); return x * x * x


def eout(x):
    x = cl(x); return 1 - (1 - x) ** 3


def back_out(x, s=1.7):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, u):
    return a + (b - a) * u


def seg(t, a, b):
    return cl((t - a) / (b - a)) if b != a else float(t >= a)


def bell(t, a, b, c, d):
    """0 before a, ramps to 1 by b, holds, back to 0 from c to d"""
    return ss(seg(t, a, b)) * (1 - ss(seg(t, c, d)))


def rrect(c, l, t, r, b, rad, paint):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t, r, b), rad, rad), paint)


def lin_grad(x0, y0, x1, y1, cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [skia.Point(x0, y0), skia.Point(x1, y1)], [col(*cc) if isinstance(cc, tuple) else col(cc) for cc in cols]))


def rad_grad(x, y, r, cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        skia.Point(x, y), r, [col(*cc) if isinstance(cc, tuple) else col(cc) for cc in cols]))


# ---------------------------------------------------------------- text
_FC = {}


def font(tf, size):
    k = (id(tf), round(size, 2))
    if k not in _FC:
        f = skia.Font(tf, size)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        _FC[k] = f
    return _FC[k]


def text_w(s, f, track=0.0):
    return f.measureText(s) + track * max(0, len(s) - 1)


def draw_text(c, s, x, y, f, paint, align="c", track=0.0):
    w = text_w(s, f, track)
    if align == "c":
        x -= w / 2
    elif align == "r":
        x -= w
    if track == 0:
        c.drawString(s, x, y, f, paint)
    else:
        for ch in s:
            c.drawString(ch, x, y, f, paint)
            x += f.measureText(ch) + track


def fit_size(s, tf, size, maxw, track=0.0):
    while size > 10 and text_w(s, font(tf, size), track) > maxw:
        size -= 1
    return size


def shadow_text(c, s, x, y, f, h, a, align="c", track=0.0):
    draw_text(c, s, x, y + 4, f, P("#05071A", 0.55 * a, blur=6), align=align, track=track)
    draw_text(c, s, x, y, f, P(h, a), align=align, track=track)


# ---------------------------------------------------------------- background stars
class Stars:
    def __init__(self, seed=7, ymax=H, layers=((0.04, 120, 1.4, 0.45), (0.12, 70, 2.2, 0.65), (0.35, 34, 3.2, 0.9))):
        r = random.Random(seed)
        self.layers = [(f, rad, a, [(r.uniform(0, W + 60), r.uniform(0, ymax), r.uniform(0.5, 1.0), r.uniform(0, 6.28))
                                    for _ in range(n)]) for (f, n, rad, a) in layers]

    def draw(self, c, t, scroll=0.0, speed=0.0, alpha=1.0, vscroll=0.0):
        for f_, rad, a, stars in self.layers:
            streak = abs(speed) * f_ / FPS * 1.4
            for (x0, y0, s, ph) in stars:
                x = (x0 - scroll * f_) % (W + 60) - 30
                y = (y0 - vscroll * f_) % H
                al = a * s * (0.75 + 0.25 * math.sin(t * 3 + ph)) * alpha
                r = rad * s
                if streak > r * 1.5:
                    d = 1 if speed > 0 else -1
                    c.drawLine(x, y, x + d * streak, y, P(WHITE, al * 0.8, stroke=r * 1.4))
                else:
                    c.drawCircle(x, y, r, P(WHITE, al))


def bg_gradient(c, top="#0B1030", bot="#1D1446"):
    c.drawRect(skia.Rect.MakeWH(W, H), lin_grad(0, 0, 0, H, [top, bot]))


# ---------------------------------------------------------------- hook (2 lines slam, then dock to header)
class Hook:
    def __init__(self, line1, line2, y_big=780, dock_a=0.62, dock_b=1.0):
        self.l1, self.l2 = line1, line2
        self.f1 = fit_size(line1, TF_BLACK, 104, 960)
        self.f2 = fit_size(line2, TF_BLACK, 104, 960)
        self.s1, self.s2 = 40, fit_size(line2, TF_BLACK, 40, 900)
        self.y_big, self.da, self.db = y_big, dock_a, dock_b

    def draw(self, c, t, alpha=1.0):
        dock = sss(seg(t, self.da, self.db))
        words = [(1, w) for w in self.l1.split(" ")] + [(2, w) for w in self.l2.split(" ")]
        times = [-0.16] + [i * 0.07 for i in range(len(words) - 1)]
        widx = 0
        for line, fbig, fsm, yb, ys, colr in [(1, self.f1, self.s1, self.y_big, 108, WHITE),
                                              (2, self.f2, self.s2, self.y_big + self.f1 * 0.98, 156, MINT)]:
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
                    c.save()
                    c.translate(x + ww / 2, y - size * 0.35)
                    c.scale(sc, sc)
                    if dock < 1:
                        c.drawString(w, -ww / 2, size * 0.35 + 5, f, P("#05071A", 0.6 * a, blur=8))
                    c.drawString(w, -ww / 2, size * 0.35, f, P(colr, a))
                    c.restore()
                x += ww + sp


# ---------------------------------------------------------------- slot-roll number
def slot_number(c, s, m, dec, cx, baseline, size, color=WHITE, rolling=False, rate=0.0, scale=1.0, maxw=980):
    """s: display string, m: continuous mantissa, dec: decimals shown. Rolling digits when moving."""
    if rolling and m is not None and m >= 0:
        v = math.floor(m * 10 ** dec + 1e-9) / 10 ** dec
        s = f"{v:,.{dec}f}" if "," in s else f"{v:.{dec}f}"
    def layout(sz):
        ff = font(TF_NUM, sz)
        dw = max(ff.measureText(str(k)) for k in range(10))
        return sum(dw if ch.isdigit() else ff.measureText(ch) for ch in s), ff, dw
    tw, f, dig_w = layout(size)
    while tw > maxw:
        size -= 4
        tw, f, dig_w = layout(size)
    cap_h = size * 0.87
    c.save()
    c.translate(cx, baseline - size * 0.36)
    c.scale(scale, scale)
    base = size * 0.36
    int_digits = sum(1 for ch in s.split(".")[0] if ch.isdigit())
    x = -tw / 2
    k_int = 0
    after_dot = False
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-tw / 2 - 30, base - cap_h - 14, tw / 2 + 30, base + 14), skia.ClipOp.kIntersect, True)
    for ch in s:
        if not ch.isdigit():
            if ch == ".":
                after_dot = True
            c.drawString(ch, x, base + 6, f, P("#05071A", 0.6, blur=10))
            c.drawString(ch, x, base, f, P(color))
            x += f.measureText(ch)
            continue
        place = 10 ** -1 if after_dot else 10 ** (int_digits - 1 - k_int)
        if not after_dot:
            k_int += 1
        d = int(ch)
        frac = 0.0
        if rolling and m is not None:
            # odometer: a digit only turns while the digits below it wrap from 9 to 0
            low = 10.0 ** -dec
            xf = (m / place) % 1.0
            step = low / place
            frac = xf if step >= 1 else cl((xf - (1 - step)) / step)
        dr = rate / place
        blur = min(7.0, dr * 2.5) if rolling and dr > 0.5 else 0
        off = frac * (cap_h + 30)
        pm = P(color, 0.9 if blur else 1.0, blur=blur)
        cx_ = x + (dig_w - f.measureText(ch)) / 2
        c.drawString(ch, cx_, base + 6 - off, f, P("#05071A", 0.6, blur=10))
        c.drawString(ch, cx_, base - off, f, pm)
        if frac > 0.02:
            nd = str((d + 1) % 10)
            c.drawString(nd, x + (dig_w - f.measureText(nd)) / 2, base - off + cap_h + 30, f, pm)
        x += dig_w
    c.restore()
    c.restore()


def unit_text(c, unit, cx, y, age=9.0, color=MINT):
    flip = eout(cl(age / 0.16)) if age < 0.16 else 1.0
    fu = font(TF_BOLD, 40 if len(unit) < 14 else 36)
    c.save()
    c.translate(cx, y - 14)
    c.scale(1.0, max(0.02, flip))
    draw_text(c, unit, 0, 14, fu, P(GOLD if age < 0.3 else color), track=6)
    c.restore()


def pill(c, text, cx, cy, accent=MINT, pop=0.0, glyph=None, size=25):
    fg = font(TF_XB, size)
    gw = text_w(text, fg, 2)
    pad_l = 52 if glyph else 26
    c.save()
    c.translate(cx, cy)
    c.scale(1 + pop, 1 + pop)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-gw / 2 - pad_l, -24, gw / 2 + 24, 22), 23, 23)
    c.drawRRect(rr, P("#0B1030", 0.55))
    c.drawRRect(rr, P(accent, 0.9, stroke=3))
    if glyph:
        glyph(c, -gw / 2 - 28, -1, accent)
    draw_text(c, text, (12 - 14) if glyph else -1, 9, fg, P(WHITE), track=2)
    c.restore()


# ---------------------------------------------------------------- icons
def icon(c, kind, cx, cy, s=1.0, a=1.0, t=0.0):
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    if kind == "moon":
        c.drawCircle(0, 0, 28, P("#C9CCD8", a))
        c.drawCircle(-8, -6, 7, P("#A2A6B6", a)); c.drawCircle(9, 8, 5, P("#A2A6B6", a))
    elif kind == "clock":
        c.drawCircle(0, 0, 28, P("#F4F6FF", a)); c.drawCircle(0, 0, 28, P("#5A6390", a, stroke=4))
        c.drawLine(0, 0, 0, -18, P("#1E2457", a, stroke=4)); c.drawLine(0, 0, 13, 6, P(RED, a, stroke=4))
    elif kind == "wave":
        pth = skia.Path(); pth.moveTo(-36, 20)
        pth.cubicTo(-30, -26, 0, -30, 10, -6); pth.cubicTo(2, -14, -10, -6, -6, 4); pth.cubicTo(6, 16, 26, 10, 36, 20); pth.close()
        c.drawPath(pth, P("#4FA3FF", a)); c.drawLine(-36, 22, 36, 22, P("#2D6FE8", a, stroke=4))
    elif kind == "crack":
        c.drawCircle(0, 0, 28, P("#C9CCD8", a))
        pth = skia.Path(); pth.moveTo(-6, -28); pth.lineTo(4, -8); pth.lineTo(-6, 4); pth.lineTo(6, 28)
        c.drawPath(pth, P("#1E2457", a, stroke=4))
    elif kind == "boom":
        pth = skia.Path()
        for k in range(16):
            rr = 34 if k % 2 == 0 else 16
            ang = k * math.pi / 8
            (pth.moveTo if k == 0 else pth.lineTo)(rr * math.cos(ang), rr * math.sin(ang))
        pth.close(); c.drawPath(pth, P("#FF9A3C", a))
        c.drawCircle(0, 0, 12, P(GOLD, a))
    elif kind == "away":
        c.drawCircle(-14, 6, 16, P("#4C8DFF", a)); c.drawCircle(22, -8, 10, P("#C9CCD8", a))
        pth = skia.Path(); pth.moveTo(4, -2); pth.lineTo(16, -20); pth.lineTo(18, -6); pth.close()
        c.drawLine(2, 4, 14, -12, P(MINT, a, stroke=4))
    elif kind == "wave_hand":
        c.drawCircle(0, 0, 28, P(GOLD, a))
        draw_text(c, "hi", 0, 9, font(TF_BLACK, 26), P("#1E2457", a))
    elif kind == "signal":
        for k, rr in enumerate((12, 22, 32)):
            c.drawArc(skia.Rect.MakeLTRB(-rr - 14, -rr, rr - 14, rr), -50, 100, False, P(MINT, a * (1 - k * 0.2), stroke=5))
        c.drawCircle(-14, 0, 6, P(MINT, a))
    elif kind == "mars":
        c.drawCircle(0, 0, 26, P("#D9643A", a)); c.drawCircle(-8, -6, 6, P("#B04A28", a)); c.drawCircle(9, 9, 4, P("#B04A28", a))
    elif kind == "jupiter":
        c.drawCircle(0, 0, 28, P("#E3B27A", a))
        for yy, hh in ((-12, 5), (0, 6), (11, 4)):
            c.drawRect(skia.Rect.MakeLTRB(-27, yy - hh / 2, 27, yy + hh / 2), P("#B9784A", a))
        c.drawOval(skia.Rect.MakeLTRB(4, 3, 16, 9), P("#C0503A", a))
    elif kind == "probe":
        c.drawCircle(-4, -2, 16, P("#E8ECFF", a)); c.drawCircle(-4, -2, 11, P("#9AA3D6", a))
        c.drawLine(8, 4, 32, 16, P("#E8ECFF", a, stroke=4)); c.drawLine(-14, 10, -30, 26, P("#E8ECFF", a, stroke=3))
        c.drawRect(skia.Rect.MakeLTRB(-8, 12, 6, 22), P(GOLD, a))
    elif kind == "star":
        c.drawCircle(0, 0, 24, P("#FF7A45", a, blur=8)); c.drawCircle(0, 0, 18, P("#FF8F5A", a))
    elif kind == "battery":
        rrect(c, -30, -16, 24, 16, 5, P("#F4F6FF", a, stroke=4)); c.drawRect(skia.Rect.MakeLTRB(25, -6, 31, 6), P("#F4F6FF", a))
        c.drawRect(skia.Rect.MakeLTRB(-25, -11, -14, 11), P(RED, a))
    elif kind == "earth":
        c.drawCircle(0, 0, 28, P("#2D6FE8", a))
        c.drawOval(skia.Rect.MakeLTRB(-20, -16, 0, 2), P("#3DBE6B", a)); c.drawOval(skia.Rect.MakeLTRB(2, 0, 20, 18), P("#3DBE6B", a))
    elif kind == "stop":
        pth = skia.Path()
        for k in range(8):
            ang = math.pi / 8 + k * math.pi / 4
            (pth.moveTo if k == 0 else pth.lineTo)(30 * math.cos(ang), 30 * math.sin(ang))
        pth.close(); c.drawPath(pth, P(RED, a))
        rrect(c, -16, -4, 16, 4, 2, P(WHITE, a))
    elif kind == "speed":
        for k in range(3):
            c.drawLine(-34, -14 + k * 14, -6, -14 + k * 14, P(WHITE, 0.6 * a, stroke=4))
        c.drawCircle(14, 0, 16, P(MINT, a))
    elif kind == "wind":
        for k, (yy, L) in enumerate(((-14, 50), (0, 62), (14, 40))):
            pth = skia.Path(); pth.moveTo(-32, yy); pth.lineTo(-32 + L - 10, yy)
            pth.quadTo(-32 + L + 4, yy - 2, -32 + L - 2, yy - 10)
            c.drawPath(pth, P("#CFE6FF", a, stroke=5))
    elif kind == "sun":
        for k in range(8):
            ang = k * math.pi / 4
            c.drawLine(22 * math.cos(ang), 22 * math.sin(ang), 32 * math.cos(ang), 32 * math.sin(ang), P(GOLD, a, stroke=5))
        c.drawCircle(0, 0, 17, P("#FFC93C", a))
    elif kind == "sunset":
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-40, -40, 40, 8))
        c.drawCircle(0, 8, 22, P("#FF9A3C", a)); c.restore()
        c.drawLine(-34, 10, 34, 10, P("#FFD27A", a, stroke=4))
        for k in (-1, 0, 1):
            c.drawLine(k * 18, -22, k * 24, -32, P("#FF9A3C", a, stroke=4))
    elif kind == "moonnight":
        c.drawCircle(0, 0, 26, P("#E8ECFF", a)); c.drawCircle(10, -8, 24, P("#1E2457", a))
    elif kind == "continent":
        c.drawOval(skia.Rect.MakeLTRB(-34, -16, 34, 16), P("#3DBE6B", a))
        c.drawCircle(0, -26, 8, P("#4FA3FF", a)); c.drawCircle(0, 26, 8, P("#4FA3FF", a))
    elif kind == "neptune":
        c.drawCircle(0, 0, 28, P("#3E66D8", a)); c.drawRect(skia.Rect.MakeLTRB(-27, -4, 27, 6), P("#5A86F0", a))
        c.drawOval(skia.Rect.MakeLTRB(2, -2, 14, 5), P("#1E2E86", a))
    elif kind == "venus":
        c.drawCircle(0, 0, 28, P("#E9C886", a))
        for yy, hh, cc in ((-13, 6, "#F6E2B0"), (-1, 7, "#D4A762"), (11, 5, "#F6E2B0")):
            c.drawRect(skia.Rect.MakeLTRB(-26, yy - hh / 2, 26, yy + hh / 2), P(cc, a))
        c.drawCircle(0, 0, 27, P("#FFF1D0", 0.8 * a, stroke=3))
    elif kind == "drop":
        pth = skia.Path(); pth.moveTo(0, -30); pth.cubicTo(14, -10, 22, 2, 22, 10)
        pth.cubicTo(22, 24, 12, 30, 0, 30); pth.cubicTo(-12, 30, -22, 24, -22, 10); pth.cubicTo(-22, 2, -14, -10, 0, -30); pth.close()
        c.drawPath(pth, P("#D8F04A", a)); c.drawCircle(-8, 12, 5, P(WHITE, 0.7 * a))
    elif kind == "thermo":
        rrect(c, -9, -30, 9, 14, 9, P("#F4F6FF", a)); c.drawCircle(0, 18, 14, P(RED, a))
        c.drawRect(skia.Rect.MakeLTRB(-4, -18, 4, 14), P(RED, a))
    elif kind == "lander":
        c.drawOval(skia.Rect.MakeLTRB(-30, 14, 30, 26), P("#8C93C0", a)); c.drawCircle(0, 0, 17, P("#C9CCD8", a))
        rrect(c, -22, -26, 22, -18, 4, P("#E8ECFF", a)); c.drawLine(0, -18, 0, -14, P("#E8ECFF", a, stroke=4))
    elif kind == "slow":
        c.drawCircle(0, 0, 28, P("#F4F6FF", a, stroke=4)); c.drawLine(0, 0, 0, -18, P(GOLD, a, stroke=4))
        c.drawLine(0, 0, -12, 8, P(GOLD, a, stroke=4))
    c.restore()


def caption(c, t, caps, y_title=1660, y_sub=1724):
    """caps: list of (t0, t1, title|None, sub, title_color, icon_kind|None)"""
    for (t0, t1, title, sub, tc, ic) in caps:
        if not (t0 <= t < t1):
            continue
        a_in = eout(seg(t, t0, t0 + 0.18))
        a_out = 1 - seg(t, t1 - 0.15, t1) if t1 < 14.99 else 1.0
        a = a_in * a_out
        dy = (1 - a_in) * 30
        ipop = max(0.01, back_out(seg(t, t0 + 0.05, t0 + 0.35), 2.2))
        if title:
            size = fit_size(title, TF_BLACK, 64, 980 - (96 if ic else 0))
            f = font(TF_BLACK, size)
            tw = text_w(title, f)
            total = (94 if ic else 0) + tw
            x0 = W / 2 - total / 2
            if ic:
                icon(c, ic, x0 + 36, y_title - size * 0.36 + dy, s=ipop, a=a, t=t)
            shadow_text(c, title, x0 + (94 if ic else 0) + tw / 2, y_title + dy, f, tc, a)
            if sub:
                fs = font(TF_SEMI, fit_size(sub, TF_SEMI, 38, 980))
                shadow_text(c, sub, W / 2, y_sub + dy, fs, "#D6D8F5", a)
        else:
            f = font(TF_XB, fit_size(sub, TF_XB, 58, 980 - (96 if ic else 0)))
            tw = text_w(sub, f)
            total = (94 if ic else 0) + tw
            x0 = W / 2 - total / 2
            if ic:
                icon(c, ic, x0 + 36, 1680 + dy, s=ipop, a=a, t=t)
            shadow_text(c, sub, x0 + (94 if ic else 0) + tw / 2, 1700 + dy, f, tc, a)


def shake_xy(t, events):
    """events: list of (t0, amp, dur)"""
    amp = 0.0
    for T, A, d in events:
        if T <= t < T + d:
            amp += A * (1 - (t - T) / d)
    return (amp * math.sin(t * 91), amp * math.cos(t * 77)) if amp else (0, 0)


# ---------------------------------------------------------------- planets
def planet_shadow(c, x, y, r, dx=-1, a=0.3):
    c.save()
    pth = skia.Path(); pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    c.drawCircle(x - dx * r * 0.55, y + r * 0.1, r * 1.02, P(NAVY, a))
    c.restore()


def draw_moon(c, x, y, r, crack=0.0, glow=0.12):
    c.drawCircle(x, y, r * 1.18, P("#DDE1F0", glow, blur=max(2, r * 0.15)))
    c.drawCircle(x, y, r, P("#C9CCD8"))
    for (dx, dy, rr) in [(-0.3, -0.3, 0.2), (0.25, 0.1, 0.27), (-0.2, 0.42, 0.13), (0.4, -0.45, 0.1), (-0.55, 0.1, 0.09),
                         (0.05, -0.6, 0.08), (0.6, 0.35, 0.07)]:
        c.drawCircle(x + dx * r, y + dy * r, rr * r, P("#A2A6B6"))
        c.drawCircle(x + dx * r + rr * r * 0.18, y + dy * r + rr * r * 0.18, rr * r * 0.75, P("#B3B7C6"))
    if crack > 0:
        rnd = random.Random(4)
        for k in range(7):
            ang = rnd.uniform(0, 2 * math.pi)
            pth = skia.Path()
            px, py = x + math.cos(ang) * r * 0.1, y + math.sin(ang) * r * 0.1
            pth.moveTo(px, py)
            L = r * crack
            for j in range(5):
                ang += rnd.uniform(-0.6, 0.6)
                px += math.cos(ang) * L / 5
                py += math.sin(ang) * L / 5
                pth.lineTo(px, py)
            c.drawPath(pth, P("#FF9A4A", 0.55 * crack, stroke=max(3, r * 0.018), blur=max(2, r * 0.008)))
            c.drawPath(pth, P("#3A2E5C", 0.9, stroke=max(2, min(9, r * 0.006))))
    planet_shadow(c, x, y, r, dx=-1, a=0.32)
    c.drawCircle(x, y, r - max(1, r * 0.015), P(WHITE, 0.35, stroke=max(2, r * 0.03)))


def draw_earth(c, x, y, r, spin=0.0, night=0.25):
    c.drawCircle(x, y, r * 1.12, P("#3C8CFF", 0.18, blur=r * 0.12))
    c.drawCircle(x, y, r, P("#2D6FE8"))
    c.save()
    pth = skia.Path(); pth.addCircle(x, y, r)
    c.clipPath(pth, doAntiAlias=True)
    conts = [(-0.35, -0.35, 0.38, 0.26, -20), (0.25, -0.1, 0.3, 0.42, 25), (-0.15, 0.45, 0.32, 0.2, 10),
             (0.55, 0.5, 0.2, 0.15, 0), (-0.7, 0.15, 0.18, 0.3, 0)]
    for (dx, dy, rx, ry, rot) in conts:
        xx = ((dx + spin + 1.6) % 3.2) - 1.6
        if abs(xx) > 1.45:
            continue
        sq = math.sqrt(max(0.05, 1 - min(1, abs(xx)) ** 2))  # foreshorten near the limb
        c.save(); c.translate(x + xx * r, y + dy * r); c.rotate(rot)
        c.drawOval(skia.Rect.MakeLTRB(-rx * r * sq, -ry * r, rx * r * sq, ry * r), P("#3DBE6B"))
        c.restore()
    for (dx, dy, L) in [(-0.2, -0.62, 0.35), (0.3, 0.25, 0.25), (-0.5, 0.7, 0.3)]:
        xx = ((dx + spin * 1.3 + 1) % 2.6) - 1.3
        c.drawLine(x + xx * r, y + dy * r, x + (xx + L) * r, y + dy * r, P(WHITE, 0.55, stroke=r * 0.05))
    c.drawCircle(x + r * 0.5, y + r * 0.05, r * 1.0, P(NAVY, night))
    c.restore()
    c.drawCircle(x, y, r - 3, P("#8FC4FF", 0.6, stroke=5))


# ---------------------------------------------------------------- driver
def run(render, dur, argv):
    N = int(dur * FPS)

    def frame(i):
        surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
        render(surf.getCanvas(), i / FPS)
        return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)

    mode = argv[1]
    if mode == "stills":
        from PIL import Image
        times = [float(x) for x in argv[3].split(",")]
        ims = [Image.fromarray(frame(min(N - 1, int(round(tt * FPS))))[:, :, :3]) for tt in times]
        cols = min(5, len(ims)); rows = (len(ims) + cols - 1) // cols
        sw, sh = W // 3, H // 3
        sheet = Image.new("RGB", (cols * sw, rows * sh), "black")
        for k, im in enumerate(ims):
            sheet.paste(im.resize((sw, sh)), ((k % cols) * sw, (k // cols) * sh))
        sheet.save(argv[2])
    elif mode == "frame":
        from PIL import Image
        Image.fromarray(frame(int(argv[2]))[:, :, :3]).save(argv[3])
    elif mode == "video":
        from multiprocessing import Pool
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", argv[2]]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        global _FRAME
        _FRAME = frame
        with Pool(2) as pool:
            for arr in pool.imap(_call_frame, range(N), chunksize=3):
                ff.stdin.write(arr.tobytes())
        ff.stdin.close(); ff.wait()


_FRAME = None


def _call_frame(i):
    return _FRAME(i)


# ---------------------------------------------------------------- audio helpers
SR = 44100


class Audio:
    def __init__(self, dur, seed=5):
        from scipy.signal import butter, sosfilt
        self.butter, self.sosfilt = butter, sosfilt
        self.n = int(dur * SR)
        self.t = np.arange(self.n) / SR
        self.out = np.zeros(self.n)
        self.rng = np.random.default_rng(seed)

    def lp(self, x, f):
        return self.sosfilt(self.butter(2, f, "low", fs=SR, output="sos"), x)

    def bp(self, x, lo, hi):
        return self.sosfilt(self.butter(2, [lo, hi], "band", fs=SR, output="sos"), x)

    def pad(self, freqs=(110, 164.81, 220, 261.63, 329.63, 493.88), gain=0.10):
        t = self.t
        p = np.zeros(self.n)
        for k, f in enumerate(freqs):
            a = [1, 0.7, 0.6, 0.45, 0.35, 0.18][k % 6]
            p += a * np.sin(2 * np.pi * f * t + self.rng.uniform(0, 6)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t + f))
        p = self.lp(p, 1200)
        self.out += p / np.max(np.abs(p)) * gain

    def thump(self, t0, g, f0=60, dec=0.28):
        t = self.t; m = t >= t0; tt = t[m] - t0
        s = np.sin(2 * np.pi * (f0 * tt + 30 * (1 - np.exp(-tt * 25)) / 25 * 4)) * np.exp(-tt / dec)
        click = self.lp(self.rng.normal(0, 1, m.sum()) * np.exp(-tt / 0.012), 3000)
        self.out[m] += s * g + click * g * 0.25

    def chime(self, t0, f, g=0.11, dec=0.9):
        t = self.t; m = t >= t0; tt = t[m] - t0
        self.out[m] += (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.15 * np.sin(2 * np.pi * f * 3 * tt)) * np.exp(-tt / dec) * g

    def tick(self, t0, g=0.12, f=2200):
        t = self.t; m = (t >= t0) & (t < t0 + 0.05); tt = t[m] - t0
        self.out[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008) * g

    def whoosh(self, a, b, g=0.16, lo=300, hi=2000):
        t = self.t; m = (t >= a) & (t <= b); u = (t[m] - a) / (b - a)
        self.out[m] += self.bp(self.rng.normal(0, 1, m.sum()), lo, hi) * np.sin(np.pi * u) ** 2 * g

    def rumble(self, a, b, g=0.25, env=None):
        t = self.t; m = (t >= a) & (t <= b); u = (t[m] - a) / (b - a)
        e = env(u) if env else u ** 2
        self.out[m] += self.lp(self.rng.normal(0, 1, m.sum()), 120) * e * g * 3

    def sweep(self, a, b, f0, f1, g=0.08, saw=False):
        t = self.t; m = (t >= a) & (t < b); u = (t[m] - a) / (b - a)
        ph = np.cumsum(f0 + (f1 - f0) * u) / SR
        s = (2 * (ph % 1) - 1) if saw else np.sin(2 * np.pi * ph)
        if saw:
            s = self.lp(s, 2500)
        self.out[m] += s * np.sin(np.pi * u) * g

    def beep(self, t0, f=1000, dur=0.08, g=0.08):
        t = self.t; m = (t >= t0) & (t < t0 + dur); tt = t[m] - t0
        self.out[m] += np.sin(2 * np.pi * f * tt) * np.minimum(1, (dur - tt) / 0.01) * np.minimum(1, tt / 0.005) * g

    def save(self, path):
        from scipy.io import wavfile
        fade = int(0.02 * SR)
        self.out[-fade:] *= np.linspace(1, 0.3, fade)
        o = self.out / np.max(np.abs(self.out)) * 0.89
        wavfile.write(path, SR, (o * 32767).astype(np.int16))


def mux(silent, wav, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
