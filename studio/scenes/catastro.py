"""The Space Cut mascot: grey tabby cat in a bubble-helmet space suit (flat-vector version of the pixel sprite in
pause_px.py: navy glass, white rim, red antenna ball, pink ears/cheeks, white muzzle, 3 forehead stripes, white suit
with a mint chest panel, striped tail, lilac boots).  Same call shape as astro.draw_astro, so scenes can swap it in.
(x, y) = hip centre.  Feet touch the ground at y + FOOT * scale in the stand pose."""
import math
import skia
from flatkit import P, col, lerp, rrect, MINT, GOLD, RED, WHITE
from astro import POSES, blend, _limb

SUIT, SHADE, BOOT, LINE = "#F4F6FF", "#A9B1D6", "#6E77A8", "#140F2E"
FUR, FUR_D, PINK, MUZZLE, GLASS, GLINT = "#C3C8D6", "#8C92A8", "#FF8FA3", "#F7F8FD", "#1E1F55", "#E3F4FF"
FOOT = 104
HEAD_Y, HEAD_R = -150, 86


def _tail(c, t, wag):
    pth = skia.Path()
    sw = 14 * math.sin(t * 3.2) * wag
    pth.moveTo(-30, -10)
    pth.cubicTo(-80, 0, -96 + sw, -40, -78 + sw, -78)
    c.drawPath(pth, P(LINE, 1, stroke=24))
    c.drawPath(pth, P(FUR, 1, stroke=16))
    # stripes + pale tip
    c.drawCircle(-78 + sw, -78, 8, P(MUZZLE))
    for u in (0.35, 0.62):
        x = (1 - u) ** 3 * -30 + 3 * (1 - u) ** 2 * u * -80 + 3 * (1 - u) * u * u * (-96 + sw) + u ** 3 * (-78 + sw)
        y = (1 - u) ** 3 * -10 + 3 * (1 - u) ** 2 * u * 0 + 3 * (1 - u) * u * u * -40 + u ** 3 * -78
        c.drawCircle(x, y, 6, P(FUR_D))


def _face(c, expr, t):
    hx, hy = 0, HEAD_Y + 14
    # ears
    for s in (-1, 1):
        ear = skia.Path(); ear.moveTo(s * 18, hy - 36); ear.lineTo(s * 46, hy - 78); ear.lineTo(s * 58, hy - 26); ear.close()
        c.drawPath(ear, P(FUR))
        inner = skia.Path(); inner.moveTo(s * 28, hy - 36); inner.lineTo(s * 45, hy - 64); inner.lineTo(s * 51, hy - 34); inner.close()
        c.drawPath(inner, P(PINK))
    # head
    c.drawOval(skia.Rect.MakeLTRB(hx - 64, hy - 50, hx + 64, hy + 44), P(FUR))
    for dx in (-14, 0, 14):                                     # tabby stripes
        rrect(c, dx - 4, hy - 44, dx + 4, hy - 26, 4, P(FUR_D))
    for s in (-1, 1):                                           # cheek stripes
        rrect(c, s * 64 - (8 if s > 0 else 0), hy - 4, s * 64 + (0 if s > 0 else 8), hy + 2, 3, P(FUR_D))
    c.drawOval(skia.Rect.MakeLTRB(hx - 26, hy + 6, hx + 26, hy + 36), P(MUZZLE))
    for s in (-1, 1):
        c.drawOval(skia.Rect.MakeLTRB(s * 40 - 11, hy + 6, s * 40 + 11, hy + 16), P(PINK, 0.85))
    nose = skia.Path(); nose.moveTo(-7, hy + 9); nose.lineTo(7, hy + 9); nose.lineTo(0, hy + 16); nose.close()
    c.drawPath(nose, P(PINK))
    blink = 1.0 if (t % 3.1) > 0.12 else 0.15
    if expr == "hero":                                          # ^ ^ happy
        for s in (-1, 1):
            p = skia.Path(); p.moveTo(s * 26 - 11, hy - 4); p.lineTo(s * 26, hy - 14); p.lineTo(s * 26 + 11, hy - 4)
            c.drawPath(p, P(LINE, 1, stroke=6))
        m = skia.Path(); m.moveTo(-12, hy + 20); m.quadTo(0, hy + 36, 12, hy + 20); m.close()
        c.drawPath(m, P(LINE)); c.drawCircle(0, hy + 28, 5, P(PINK))
    elif expr == "shock":
        for s in (-1, 1):
            c.drawCircle(s * 26, hy - 8, 14, P(WHITE)); c.drawCircle(s * 26, hy - 8, 14, P(LINE, 1, stroke=4))
            c.drawCircle(s * 26, hy - 8, 4.5, P(LINE))
        c.drawOval(skia.Rect.MakeLTRB(-8, hy + 18, 8, hy + 34), P(LINE))
    else:
        for s in (-1, 1):
            c.drawOval(skia.Rect.MakeLTRB(s * 26 - 11, hy - 8 - 12 * blink, s * 26 + 11, hy - 8 + 12 * blink), P(LINE))
            if blink > 0.5:
                c.drawCircle(s * 26 - 4, hy - 13, 4, P(WHITE))
        if expr == "worry":
            for s in (-1, 1):
                c.drawLine(s * 16, hy - 26, s * 36, hy - 32, P(FUR_D, 1, stroke=5))
            m = skia.Path(); m.moveTo(-9, hy + 28); m.quadTo(0, hy + 22, 9, hy + 28)
            c.drawPath(m, P(LINE, 1, stroke=4))
        else:                                                   # calm 'w' mouth
            m = skia.Path(); m.moveTo(-12, hy + 20); m.quadTo(-6, hy + 28, 0, hy + 20); m.quadTo(6, hy + 28, 12, hy + 20)
            c.drawPath(m, P(LINE, 1, stroke=4))


def draw_cat(c, x, y, pose, scale=1.0, rot=0.0, accent=MINT, heat=0.0, glow=None, t=0.0, expr="calm", wag=1.0):
    p = POSES[pose] if isinstance(pose, str) else pose
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(scale, scale)
    c.translate(0, p["hy"] * 0.75)
    bounds = skia.Rect.MakeLTRB(-260, -300, 260, 200)
    c.saveLayer(bounds)
    sh_y, hip_y = -74, 0
    _tail(c, t, wag)
    feet = []
    for side, a, b in ((-1, p["lla"], p["llb"]), (1, p["rla"], p["rlb"])):
        hx = side * 22
        fx, fy = _limb(c, hx, hip_y + 4, a, 44, b, 42, P(LINE, 1, stroke=40), side)
        _limb(c, hx, hip_y + 4, a, 44, b, 42, P(SUIT, 1, stroke=32), side)
        c.save(); c.translate(fx, fy); c.rotate(math.degrees(-side * a * 0.5))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-24, -10, 24, 18), 11, 11), P(LINE))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-21, -7, 21, 15), 9, 9), P(BOOT))
        c.restore()
        feet.append((fx, fy))
    # body
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-56, sh_y - 14, 56, hip_y + 16), 34, 34), P(LINE))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-52, sh_y - 10, 52, hip_y + 12), 30, 30), P(SUIT))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(30, sh_y, 52, hip_y + 8), 12, 12), P(SHADE, 0.7))
    rrect(c, -26, sh_y + 18, 26, sh_y + 50, 8, P(accent))
    rrect(c, -26, sh_y + 44, 26, sh_y + 50, 3, P("#2FB58A"))
    c.drawCircle(-10, sh_y + 32, 5, P(RED)); c.drawCircle(10, sh_y + 32, 5, P(LINE))
    # arms + mittens
    for side, a, b in ((-1, p["la"], p["lb"]), (1, p["ra"], p["rb"])):
        sx = side * 50
        hx, hy = _limb(c, sx, sh_y + 10, a, 38, b, 34, P(LINE, 1, stroke=32), side)
        _limb(c, sx, sh_y + 10, a, 38, b, 34, P(SUIT, 1, stroke=24), side)
        c.drawCircle(hx, hy, 16, P(LINE)); c.drawCircle(hx, hy, 12.5, P(MUZZLE))
    if heat > 0.01:              # suit heats up (head layer gets a lighter wash below)
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 160), skia.Point(0, -120)], [col("#FF5A2A", 0.8 * heat), col("#FFB060", 0.25 * heat)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    if glow:
        gc, ga, gdir = glow
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 200 * gdir), skia.Point(0, -100 * gdir)], [col(gc, ga), col(gc, 0.0)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    c.restore()
    # helmet: glass bubble with the cat inside
    c.saveLayer(bounds)
    hx, hy, R = 0, HEAD_Y, HEAD_R
    c.drawLine(hx + R * 0.55, hy - R * 0.8, hx + R * 0.72, hy - R * 1.22, P(SHADE, 1, stroke=6))      # antenna
    c.drawCircle(hx + R * 0.74, hy - R * 1.26, 11, P(LINE)); c.drawCircle(hx + R * 0.74, hy - R * 1.26, 8, P(RED))
    c.drawCircle(hx, hy, R + 7, P(LINE))
    c.drawCircle(hx, hy, R, P(GLASS))
    c.save()
    clip = skia.Path(); clip.addCircle(hx, hy, R - 2)
    c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(-R, hy + R * 0.62, R, hy + R), P(SUIT))         # suit collar inside the glass
    c.drawRect(skia.Rect.MakeLTRB(-R, hy + R * 0.56, R, hy + R * 0.66), P(SHADE))
    _face(c, expr, t)
    c.restore()
    # glass glints + rim
    c.drawArc(skia.Rect.MakeLTRB(hx - R + 12, hy - R + 12, hx + R - 12, hy + R - 12), 200, 55, False, P(GLINT, 0.75, stroke=7))
    c.drawArc(skia.Rect.MakeLTRB(hx - R + 26, hy - R + 26, hx + R - 26, hy + R - 26), 215, 22, False, P(GLINT, 0.6, stroke=5))
    c.drawArc(skia.Rect.MakeLTRB(hx - R + 12, hy - R + 12, hx + R - 12, hy + R - 12), 20, 25, False, P("#6F7FD6", 0.8, stroke=5))
    c.drawCircle(hx, hy, R + 1, P(SUIT, 1, stroke=8))
    if heat > 0.01:
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, -40), skia.Point(0, -260)], [col("#FF7A3C", 0.35 * heat), col("#FFB060", 0.1 * heat)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    if glow:
        gc, ga, gdir = glow
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 200 * gdir), skia.Point(0, -100 * gdir)], [col(gc, ga), col(gc, 0.0)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    c.restore()
    c.restore()
    return feet
