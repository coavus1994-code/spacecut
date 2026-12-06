"""Front-facing flat astronaut with blendable poses (stand / crouch / spread / selfie / land).
Same styling family as walk2's walker: white suit, lilac shading, navy visor with accent tint, backpack."""
import math
import skia
from flatkit import P, col, lerp, MINT, GOLD, RED, WHITE

SUIT, SHADE, PACK, BOOT, LINE = "#F4F6FF", "#C9CFEA", "#8C93C0", "#5A6390", "#2A2F5E"

# pose = dict of joint angles (radians). arms: a = shoulder angle from straight down (+ = outward), b = elbow bend
#                                        legs: a = hip angle from straight down (+ = outward), b = knee bend
POSES = {
    "stand":  dict(la=0.18, lb=0.25, ra=0.18, rb=0.25, lla=0.06, llb=0.0, rla=0.06, rlb=0.0, hy=0.0),
    "crouch": dict(la=-0.35, lb=0.7, ra=-0.35, rb=0.7, lla=0.55, llb=1.0, rla=0.55, rlb=1.0, hy=30.0),
    "leap":   dict(la=2.6, lb=0.2, ra=2.6, rb=0.2, lla=0.15, llb=0.5, rla=-0.05, rlb=1.2, hy=0.0),
    "spread": dict(la=2.0, lb=0.55, ra=2.0, rb=0.55, lla=0.55, llb=0.75, rla=0.55, rlb=0.75, hy=0.0),
    "selfie": dict(la=2.1, lb=0.25, ra=2.0, rb=1.2, lla=0.5, llb=0.7, rla=0.4, rlb=0.9, hy=0.0),
    "land":   dict(la=1.3, lb=0.5, ra=1.3, rb=0.5, lla=0.6, llb=1.1, rla=0.6, rlb=1.1, hy=36.0),
}


def blend(a, b, u):
    pa, pb = POSES[a] if isinstance(a, str) else a, POSES[b] if isinstance(b, str) else b
    return {k: lerp(pa[k], pb[k], u) for k in pa}


def _limb(c, x, y, a1, l1, bend, l2, paint, side):
    """side=-1 left (x grows negative), +1 right. a1 from straight down, outward positive."""
    kx, ky = x + side * l1 * math.sin(a1), y + l1 * math.cos(a1)
    a2 = a1 - bend * (1 if a1 < 1.6 else -1)
    fx, fy = kx + side * l2 * math.sin(a2), ky + l2 * math.cos(a2)
    pth = skia.Path(); pth.moveTo(x, y); pth.lineTo(kx, ky); pth.lineTo(fx, fy)
    c.drawPath(pth, paint)
    return fx, fy


def draw_astro(c, x, y, pose, scale=1.0, rot=0.0, accent=MINT, heat=0.0, phone=0.0, glow=None, t=0.0):
    """(x, y) = hip centre. pose: name or dict. heat 0..1 tints the suit orange. phone 0..1 shows a phone in right hand."""
    p = POSES[pose] if isinstance(pose, str) else pose
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(scale, scale)
    c.translate(0, p["hy"])
    bounds = skia.Rect.MakeLTRB(-260, -320, 260, 260)
    c.saveLayer(bounds)
    sh_y, hip_y = -86, 0
    def stroke(cl_, w):
        return P(cl_, 1, stroke=w)
    # back layer: backpack
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-58, sh_y - 22, 58, hip_y - 6), 26, 26), P(PACK))
    # legs
    feet = []
    for side, a, b in ((-1, p["lla"], p["llb"]), (1, p["rla"], p["rlb"])):
        hx = side * 22
        fx, fy = _limb(c, hx, hip_y + 4, a, 62, b, 58, stroke(SHADE, 38), side)
        _limb(c, hx, hip_y + 4, a, 62, b, 58, stroke(SUIT, 30), side)
        c.save(); c.translate(fx, fy); c.rotate(math.degrees(-side * a * 0.5))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-22, -8, 22, 18), 10, 10), P(BOOT))
        c.restore()
        feet.append((fx, fy))
    # torso
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-44, sh_y - 16, 44, hip_y + 12), 34, 34), P(SUIT))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-44, hip_y - 12, 44, hip_y + 2), 6, 6), P(SHADE))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-26, sh_y + 14, 26, sh_y + 52), 9, 9), P(SHADE))
    c.drawCircle(-12, sh_y + 28, 6, P(RED)); c.drawCircle(4, sh_y + 28, 6, P(accent))
    c.drawRect(skia.Rect.MakeLTRB(-16, sh_y + 40, 16, sh_y + 45), P(GOLD))
    # arms
    hands = []
    for side, a, b in ((-1, p["la"], p["lb"]), (1, p["ra"], p["rb"])):
        sx = side * 46
        hx, hy = _limb(c, sx, sh_y + 8, a, 50, b, 46, stroke(SHADE, 30), side)
        _limb(c, sx, sh_y + 8, a, 50, b, 46, stroke(SUIT, 23), side)
        c.drawCircle(hx, hy, 15, P(accent))
        hands.append((hx, hy))
    # helmet
    hx, hy = 0, sh_y - 46
    c.drawCircle(hx, hy, 52, P(SUIT))
    c.drawCircle(hx, hy, 51, P(SHADE, 1, stroke=4))
    vis = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 36, hy - 26, hx + 36, hy + 20), 22, 22)
    c.drawRRect(vis, P("#1E2457"))
    c.save(); c.clipRRect(vis, True)
    c.drawRect(skia.Rect.MakeLTRB(hx - 36, hy - 4, hx + 36, hy + 20), P(accent, 0.55))
    c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 24, hy - 19, hx - 6, hy - 9), 5, 5), P(WHITE, 0.85))
    c.drawCircle(hx + 52 * 0.0, hy - 52, 0, P(WHITE))
    # phone in right hand
    if phone > 0.01:
        px_, py_ = hands[1]
        c.save(); c.translate(px_, py_ - 6); c.rotate(-20); c.scale(phone, phone)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-15, -34, 15, 20), 6, 6), P("#20244A"))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-11, -29, 11, 14), 4, 4), P("#9FD8FF"))
        c.restore()
    # heat tint over suit pixels only
    if heat > 0.01:
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 200), skia.Point(0, -200)], [col("#FF5A2A", 0.85 * heat), col("#FFB060", 0.25 * heat)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    if glow:
        gc, ga, gdir = glow
        tint = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 240 * gdir), skia.Point(0, -60 * gdir)], [col(gc, ga), col(gc, 0.0)]))
        tint.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(bounds, tint)
    c.restore()   # layer
    c.restore()
    return hands, feet
