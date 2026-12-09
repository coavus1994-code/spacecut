"""What would you weigh on the Sun?  A 70 kg astronaut hops world to world with a bathroom scale.
Scale readings = 70 kg x (local gravity / Earth's), NASA NSSDC fact sheets, equatorial values
(gas giants at the 1-bar cloud level, rotation included):
  Moon 0.166 -> 11.6 kg | Saturn 0.916 -> 64.1 kg | Jupiter 2.364 -> 165 kg | Sun 28.0 -> 1,960 kg
  Neutron star ~2x10^11 g (typical, Wikipedia / UIUC) -> ~14 billion tonnes (> 2,000 Great Pyramids at ~6 Mt).
Loop: the last stop is Earth again, same framing as frame 0, and the closing question hands over to the hook."""
import math, random, sys
import skia
from flatkit import *
from astro import draw_astro, blend, POSES

DUR = 15.0
FY = 1370                 # feet line (top of the scale's platform = world y 0) on screen
SA = 0.95                 # astronaut scale
SCALE_H = 48

# planet: name, radius (world px), weight value, unit, decimals, lb text, gravity text
WORLDS = [
    ("earth", 560, 70.0, "KG", 0, "≈ 154 LB", "GRAVITY  1× EARTH"),
    ("moon", 330, 11.6, "KG", 1, "≈ 26 LB", "GRAVITY  0.17× EARTH"),
    ("saturn", 820, 64.1, "KG", 1, "≈ 141 LB", "GRAVITY  0.92× EARTH"),
    ("jupiter", 900, 165.0, "KG", 0, "≈ 364 LB", "GRAVITY  2.4× EARTH"),
    ("sun", 1250, 1960.0, "KG", 0, "≈ 4,320 LB", "GRAVITY  28× EARTH"),
    ("neutron", 150, 1.4e10, "TONNES", 0, "A CITY-SIZED DEAD STAR", "GRAVITY  ~200 BILLION× EARTH"),
    ("earth", 560, 70.0, "KG", 0, "≈ 154 LB", "GRAVITY  1× EARTH"),
]
LEAPS = [(1.15, 1.7), (3.35, 3.9), (5.7, 6.25), (8.0, 8.55), (10.3, 10.85), (13.0, 13.55)]
GAP = 420
XS = [0.0]
for i in range(1, len(WORLDS)):
    XS.append(XS[-1] + WORLDS[i - 1][1] + WORLDS[i][1] + GAP)


def phase(t):
    """-> (index of current/last world, leap progress u in [0,1] or None)"""
    i = 0
    for k, (a, b) in enumerate(LEAPS):
        if t >= b:
            i = k + 1
        elif t >= a:
            return k, (t - a) / (b - a)
    return i, None


def cam_x(t):
    i, u = phase(t)
    if u is None:
        return XS[i]
    return lerp(XS[i], XS[i + 1], sss(u))


def p_of(t):
    i, u = phase(t)
    return i if u is None else i + sss(u)


def since_land(t):
    i, u = phase(t)
    if u is not None:
        return -1.0
    return t - (LEAPS[i - 1][1] if i > 0 else LEAPS[-1][1] - DUR)


# ---------------------------------------------------------------- weight readout
def kg_value(i):
    v = WORLDS[i][2]
    return v * 1000 if WORLDS[i][3] == "TONNES" else v


def readout(t):
    """-> display string, mantissa, decimals, unit, unit_change_time, rate"""
    i, u = phase(t)
    if u is None:
        name, r, v, unit, dec, lb, gr = WORLDS[i]
        s = f"{v:,.{dec}f}"
        return s, v, dec, unit, (LEAPS[i - 1][1] - 0.25 if i > 0 else -9), 0.0
    a, b = kg_value(i), kg_value(i + 1)
    e = ss(seg(u, 0.05, 1.0))
    kg = math.exp(lerp(math.log(a), math.log(b), e))
    unit = WORLDS[i][3] if u < 0.5 else WORLDS[i + 1][3]
    v = kg / 1000 if unit == "TONNES" else kg
    dec = 1 if (WORLDS[i][4] or WORLDS[i + 1][4]) and v < 100 else 0
    s = f"{v:,.{dec}f}"
    kg2 = math.exp(lerp(math.log(a), math.log(b), ss(seg(u + 1 / FPS / 0.55, 0.05, 1.0))))
    rate = abs(kg2 - kg) / (1000 if unit == "TONNES" else 1) * 3
    return s, v, dec, unit, LEAPS[i][0] + 0.275, rate


# ---------------------------------------------------------------- planets
def draw_planet(c, kind, x, y, r, t):
    if kind == "earth":
        _earth(c, x, y, r, spin=0.05 * (t if t > 7 else t + DUR))
    elif kind == "moon":
        draw_moon(c, x, y, r)
    elif kind == "saturn":
        _rings(c, x, y, r, back=True)
        c.drawCircle(x, y, r * 1.06, P("#F2D9A0", 0.14, blur=r * 0.06))
        c.drawCircle(x, y, r, P("#F1DCA4"))
        c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
        for (dy, hh, cc) in [(-0.62, 0.1, "#E2C78C"), (-0.38, 0.07, "#F8ECCB"), (-0.12, 0.12, "#DDBF85"),
                             (0.18, 0.06, "#F4E2B8"), (0.42, 0.1, "#C99A58")]:
            c.drawRect(skia.Rect.MakeLTRB(x - r, y + dy * r, x + r, y + (dy + hh) * r), P(cc))
        c.restore()
        planet_shadow(c, x, y, r, dx=-1, a=0.28)
        c.drawCircle(x, y, r - 3, P("#FFF1CC", 0.55, stroke=6))
        _rings(c, x, y, r, back=False)
    elif kind == "jupiter":
        c.drawCircle(x, y, r * 1.05, P("#F0C08A", 0.14, blur=r * 0.06))
        c.drawCircle(x, y, r, P("#E3B27A"))
        c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
        for (dy, hh, cc) in [(-1.0, 0.045, "#9C5B34"), (-0.955, 0.04, "#F5DDB8"), (-0.915, 0.05, "#B9784A"), (-0.865, 0.035, "#F2D2A6"), (-0.83, 0.05, "#C98E5C"), (-0.9, 0.0, "#C98E5C"), (-0.66, 0.1, "#F2D2A6"), (-0.44, 0.13, "#B9784A"),
                             (-0.2, 0.09, "#F5DDB8"), (0.02, 0.14, "#B9784A"), (0.3, 0.08, "#F2D2A6"), (0.5, 0.12, "#C98E5C")]:
            yy = y + dy * r
            pw = skia.Path(); pw.moveTo(x - r, yy)
            for k in range(0, 41):
                xx = x - r + k * r / 20
                pw.lineTo(xx, yy + 12 * math.sin(k * 0.9 + dy * 7 - t * 3.5))
            pw.lineTo(x + r, yy + hh * r); pw.lineTo(x - r, yy + hh * r); pw.close()
            c.drawPath(pw, P(cc))
        gx = x - r * 0.45 + (t - 6.0) * 70
        c.drawOval(skia.Rect.MakeLTRB(gx - r * 0.16, y - r * 0.92, gx + r * 0.16, y - r * 0.84), P("#C0503A"))
        c.drawOval(skia.Rect.MakeLTRB(gx - r * 0.11, y - r * 0.905, gx + r * 0.11, y - r * 0.855), P("#D9694F"))
        c.restore()
        planet_shadow(c, x, y, r, dx=-1, a=0.28)
        c.drawCircle(x, y, r - 3, P("#FFE2BC", 0.55, stroke=6))
    elif kind == "sun":
        c.drawCircle(x, y, r * 1.12, P("#FFB347", 0.35, blur=r * 0.1))
        c.drawCircle(x, y, r * 1.04, P("#FFD27A", 0.5, blur=r * 0.03))
        c.drawCircle(x, y, r, rad_grad(x, y - r * 0.3, r * 1.3, ["#FFE58A", "#FFC93C", "#FF9A3C"]))
        c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
        rd = random.Random(3)
        for k in range(130):     # convection cells: flat blobs that swell and shrink (boiling)
            a_ = rd.uniform(math.pi * 1.02, math.pi * 1.98)
            rr = r * rd.uniform(0.6, 0.995)
            gx, gy = x + rr * math.cos(a_), y + rr * math.sin(a_)
            ph = rd.uniform(0, 6.28)
            gr = rd.uniform(18, 40) * (0.55 + 0.45 * math.sin(t * 4.5 + ph))
            c.drawOval(skia.Rect.MakeLTRB(gx - gr * 1.3, gy - gr * 0.8, gx + gr * 1.3, gy + gr * 0.8),
                       P("#FFE9A8" if k % 3 else "#FF9F3A", 0.85 if k % 3 else 0.6))
        c.restore()
        for k in range(28):      # flame tongues licking up from the limb
            a_ = math.pi * 1.04 + k * math.pi * 0.92 / 27
            bx, by = x + r * math.cos(a_), y + r * math.sin(a_)
            hh = 26 + 30 * (0.5 + 0.5 * math.sin(t * 6 + k * 1.7))
            nx, ny = math.cos(a_), math.sin(a_)
            fl = skia.Path(); fl.moveTo(bx - ny * 22, by + nx * 22)
            fl.quadTo(bx + nx * hh * 0.6 + ny * 10 * math.sin(t * 5 + k), by + ny * hh * 0.6, bx + nx * hh, by + ny * hh)
            fl.quadTo(bx + nx * hh * 0.4, by + ny * hh * 0.4, bx + ny * 22, by - nx * 22); fl.close()
            c.drawPath(fl, P("#FFB347" if k % 2 else "#FF8A3C", 0.95))
    elif kind == "neutron":
        ang = 20 + t * 60          # the pulsar spins: beams sweep around
        c.save(); c.translate(x, y); c.rotate(ang)
        for d in (-1, 1):
            beam = skia.Path(); beam.moveTo(-r * 0.3, 0); beam.lineTo(-r * 1.0, d * 1600); beam.lineTo(r * 1.0, d * 1600)
            beam.lineTo(r * 0.3, 0); beam.close()
            c.drawPath(beam, P("#9FE8FF", 0.22))
        c.restore()
        for k, (rr, a) in enumerate([(2.2, 0.08), (1.7, 0.12), (1.3, 0.2)]):
            c.drawCircle(x, y, r * rr * (1 + 0.03 * math.sin(t * 8 + k)), P("#9FE8FF", a))
        c.drawCircle(x, y, r, P("#E6F7FF"))
        c.drawCircle(x, y, r * 0.62, P(WHITE))                       # white-hot core, no craters
        for k in range(3):                                             # magnetic field loops
            c.save(); c.translate(x, y); c.rotate(ang + 90)
            fr = r * (1.5 + 0.45 * k)
            c.drawOval(skia.Rect.MakeLTRB(-fr * 0.55, -fr, fr * 0.55, fr), P("#7FD8FF", 0.35 - 0.08 * k, stroke=4))
            c.restore()
        c.drawCircle(x, y, r - 2, P("#9FE8FF", 1, stroke=5))


def _earth(c, x, y, r, spin):
    c.drawCircle(x, y, r * 1.06, P("#3C8CFF", 0.22, blur=r * 0.05))
    c.drawCircle(x, y, r, P("#2D6FE8"))
    c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
    for (dx, dy, rx, ry, rot) in [(-0.35, -0.8, 0.3, 0.14, -12), (0.3, -0.86, 0.26, 0.1, 18), (0.9, -0.7, 0.2, 0.16, 0),
                                  (-0.95, -0.6, 0.22, 0.14, 10), (0.0, -0.45, 0.32, 0.18, 0), (-0.6, -0.25, 0.2, 0.2, 0)]:
        xx = ((dx + spin + 1.6) % 3.2) - 1.6
        c.save(); c.translate(x + xx * r, y + dy * r); c.rotate(rot)
        c.drawOval(skia.Rect.MakeLTRB(-rx * r, -ry * r, rx * r, ry * r), P("#3DBE6B"))
        c.drawOval(skia.Rect.MakeLTRB(-rx * r * 0.5, -ry * r * 0.6, rx * r * 0.1, ry * r * 0.1), P("#5AD083"))
        c.restore()
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.25)
    c.drawCircle(x, y, r - 3, P("#8FC4FF", 0.7, stroke=6))


def _rings(c, x, y, r, back):
    c.save(); c.translate(x, y); c.rotate(-14)
    c.clipRect(skia.Rect.MakeLTRB(-3 * r, -3 * r if back else 0, 3 * r, 0 if back else 3 * r))
    for (k, w, cc, a) in [(1.45, 0.12, "#E7D3A6", 0.85), (1.7, 0.08, "#C9B487", 0.8), (1.9, 0.05, "#E7D3A6", 0.65)]:
        c.drawOval(skia.Rect.MakeLTRB(-k * r, -k * r * 0.78, k * r, k * r * 0.78), P(cc, a, stroke=w * r))
    c.restore()


def draw_bathscale(c, x, t, reading, crush=0.0):
    """platform top at world y=0, centred on x"""
    h = SCALE_H * (1 - 0.55 * crush)
    w = 250 * (1 + 0.25 * crush)
    c.drawOval(skia.Rect.MakeLTRB(x - w * 0.62, h - 6, x + w * 0.62, h + 18), P("#141A44", 0.45))
    rrect(c, x - w / 2, 0, x + w / 2, h, 16 * (1 - 0.5 * crush), P("#F4F6FF"))
    rrect(c, x - w / 2, h * 0.55, x + w / 2, h, 10, P("#C9CFEA"))
    # display window on the front
    if crush > 0.5:
        for (a, b) in [((-90, 0), (-60, h * 0.8)), ((-60, h * 0.8), (-30, h * 0.3)), ((40, 0), (70, h))]:
            c.drawLine(x + a[0], a[1], x + b[0], b[1], P("#2A2F5E", 1, stroke=3))
    else:
        dw = 96
        rrect(c, x - dw / 2, 20, x + dw / 2, 44, 6, P("#1E2457"))
        draw_text(c, reading, x, 40, font(TF_BLACK, 20), P(MINT))


def neutron_crush(t, k):
    i, u = phase(t)
    if u is None and i == k:
        return cl(since_land(t) / 0.15)
    return 1.0 if (k < i or (k == i and u is not None)) else 0.0


def draw_err(c, x, t, a):
    """crushed scale's error tag, drawn in front of the astronaut"""
    if a <= 0:
        return
    c.save(); c.translate(x, -150); c.scale(lerp(0.4, 1.0, back_out(cl(a), 2)), lerp(0.4, 1.0, back_out(cl(a), 2)))
    blink = 0.65 + 0.35 * (math.sin(t * 18) > 0)
    rrect(c, -78, -30, 78, 30, 12, P("#1E2457", 0.92))
    rrect(c, -78, -30, 78, 30, 12, P(RED, blink, stroke=4))
    draw_text(c, "ERROR", 0, 12, font(TF_BLACK, 34), P(RED, blink), track=2)
    c.restore()


# ---------------------------------------------------------------- astronaut state
def stop_len(i):
    if i == 0 or i == len(WORLDS) - 1:
        return LEAPS[0][0] + DUR - LEAPS[-1][1]
    return LEAPS[i][0] - LEAPS[i - 1][1]


def body_state(t):
    """-> pose, squash, heat, hop (world px up), rot, jitter_x"""
    i, u = phase(t)
    pose_of = {"earth": ("stand", 0.0, 0.0), "moon": (blend("stand", "spread", 0.3), -0.04, 0.0),
               "saturn": ("stand", 0.0, 0.0), "jupiter": (blend("stand", "crouch", 0.45), 0.07, 0.0),
               "sun": (blend("stand", "crouch", 0.8), 0.15, 0.65), "neutron": ("land", 0.62, 0.0)}
    if u is None:
        kind = WORLDS[i][0]
        pz, sq, heat = pose_of[kind]
        sl = since_land(t)
        jit = 0.0
        hop = 0.0
        # per-world idle acting (functions of time-since-landing so the loop seam is continuous)
        if kind == "moon":      # slow low-gravity hops on the scale
            hop = 85 * abs(math.sin(math.pi * cl((sl - 0.25) / 0.8))) if sl > 0.25 else 0.0
            pz = blend("stand", "spread", 0.3 + 0.35 * cl(hop / 85))
        elif kind == "saturn":  # double take at the number: arms fly up, then settle
            pz = blend("stand", "spread", 0.75 * bell(sl, 0.35, 0.6, 1.1, 1.5))
        elif kind == "jupiter":  # knees shaking, sinking lower
            pz = blend("stand", "crouch", 0.3 + 0.55 * ss(cl(sl / 1.6)) + 0.12 * math.sin(sl * 9))
            sq += 0.07 * ss(cl(sl / 1.6))
            jit = 5 * math.sin(sl * 38)
        elif kind == "sun":     # trembling, sagging further under 28 g
            pz = blend("stand", "crouch", 0.6 + 0.4 * ss(cl(sl / 1.5)))
            sq += 0.04 + 0.12 * ss(cl(sl / 1.5)) + 0.025 * math.sin(sl * 11)
            jit = 6 * math.sin(sl * 41)
        elif kind == "neutron":
            jit = 2.5 * math.sin(sl * 70)
        elif kind == "earth" and i == 0:
            wv = dict(POSES["stand"]); wv["ra"] = 2.5; wv["rb"] = 0.55 + 0.45 * math.sin(sl * 16)
            pz = blend("stand", wv, bell(sl, 1.55, 1.75, 2.3, 2.5))
        elif kind == "earth" and i == len(WORLDS) - 1:   # back home: relieved stretch, then the opening stance
            pz = blend("stand", "spread", 0.8 * bell(sl, 0.35, 0.6, 0.95, 1.35))
        # landing impact then settle
        imp = math.sin(math.pi * cl(sl / 0.3)) * (0.12 if kind != "neutron" else 0.0)
        pose = blend("land", pz, ss(cl(sl / 0.35))) if sl < 0.35 and kind != "neutron" else pz
        if kind == "neutron":
            sq = 0.62 * back_out(cl(sl / 0.18), 1.4)
        # anticipation crouch before next leap
        nxt = LEAPS[i][0] if i < len(LEAPS) else LEAPS[0][0] + DUR
        pre = ss(seg(t, nxt - 0.22, nxt))
        if kind != "neutron":
            pose = blend(pose, "crouch", pre * 0.7)
        bob = 4 * math.sin(2 * math.pi * t / 1.5)
        return (pose, sq + imp - pre * 0.05, heat * ss(cl(sl / 0.4)), hop + bob * (kind in ("earth", "saturn")), 0.0, jit)
    # in the air
    k_from, k_to = WORLDS[i][0], WORLDS[i + 1][0]
    pose = blend("leap", "spread", ss(seg(u, 0.25, 0.6)))
    pose = blend(pose, "land", ss(seg(u, 0.7, 1.0)))
    sq0 = pose_of[k_from][1]
    sq = lerp(sq0, -0.06, ss(seg(u, 0.0, 0.2))) if u < 0.2 else lerp(-0.06, 0.0, seg(u, 0.2, 0.6))
    hop = 420 * math.sin(math.pi * u)
    rot = 18 * math.sin(math.pi * u)
    heat = pose_of[k_from][2] * (1 - seg(u, 0, 0.4))
    return pose, sq, heat, hop, rot, 0.0


ZS = {"earth": 1.36, "moon": 1.38, "saturn": 1.36, "jupiter": 1.38, "sun": 1.34, "neutron": 1.42}


def push(sl):
    return 0.3 * ss(cl(sl / 2.6))       # slow push-in while we read


LIFT = {"neutron": 190.0}     # frame some worlds higher so the planet clears the caption card


def lift(t):
    i, u = phase(t)
    if u is None:
        return LIFT.get(WORLDS[i][0], 0.0)
    return lerp(LIFT.get(WORLDS[i][0], 0.0), LIFT.get(WORLDS[i + 1][0], 0.0), ss(u))


def zoom(t):
    i, u = phase(t)
    if u is None:
        return ZS[WORLDS[i][0]] + push(since_land(t))
    za = ZS[WORLDS[i][0]] + push(stop_len(i))
    zb = ZS[WORLDS[i + 1][0]]
    return lerp(za, zb, ss(u)) - 0.72 * math.sin(math.pi * u) ** 1.3


STARS = Stars(seed=21)
HOOK = Hook("WHAT WOULD YOU", "WEIGH ON THE SUN?", y_big=560, dock_a=1.15, dock_b=1.45)


def sky_tint(t):
    p = p_of(t)
    tints = {"sun": ("#FF8A3C", 0.22), "neutron": ("#7FD8FF", 0.18), "jupiter": ("#E3B27A", 0.08),
             "saturn": ("#E9C98B", 0.07)}
    out = []
    for k, w in enumerate(WORLDS):
        wgt = cl(1 - abs(p - k))
        if w[0] in tints and wgt > 0:
            out.append((tints[w[0]][0], tints[w[0]][1] * wgt))
    return out


def draw_world(c, t):
    bg_gradient(c)
    for (cc, a) in sky_tint(t):
        c.drawRect(skia.Rect.MakeLTRB(0, 700, W, H), lin_grad(0, 700, 0, H, [(cc, 0.0), (cc, a)]))
    p = p_of(t)
    scroll = 19000.0 * p
    sp = (19000.0 * p_of(t + 1 / FPS) - scroll) * FPS
    STARS.draw(c, t, scroll=scroll, speed=min(16000, sp))
    camx = cam_x(t)
    z = zoom(t)
    pose, sq, heat, hop, rot, jit = body_state(t)
    i, u = phase(t)
    camy = -hop * 0.45 if u is not None else 0.0
    c.save()
    c.translate(W / 2 + 22 * math.sin(2 * math.pi * t / 5.0), FY - lift(t))
    c.rotate(1.6 * math.sin(2 * math.pi * t / 7.5))
    c.scale(z, z)
    c.translate(-camx, -camy)
    for k, w in enumerate(WORLDS):
        if abs(XS[k] - camx) > (w[1] + 1400 / z):
            continue
        hs = SCALE_H * (1 - 0.55 * neutron_crush(t, k)) if w[0] == "neutron" else SCALE_H
        draw_planet(c, w[0], XS[k], w[1] + hs, w[1], t)
        if w[0] == "neutron" and neutron_crush(t, k) > 0.5:   # impact cracks + dust where the scale bit in
            for (dx, L, ang) in [(-120, 70, 200), (-60, 50, 250), (70, 60, 300), (130, 80, 340)]:
                a_ = math.radians(ang)
                c.drawLine(XS[k] + dx, hs + 2, XS[k] + dx + L * math.cos(a_) * 0.6, hs + 2 - L * math.sin(a_) * 0.6,
                           P("#5A86C8", 0.9, stroke=4))
    for k, w in enumerate(WORLDS):
        if abs(XS[k] - camx) > 1600 / z:
            continue
        on = (u is None and k == i)
        crush = neutron_crush(t, k) if w[0] == "neutron" else 0.0
        reading = f"{w[2]:.{w[4]}f}" if on else "0.0"
        draw_bathscale(c, XS[k], t, reading, crush)
    # astronaut: feet on the scale (world y=0) unless hopping
    ax = camx
    fy = -hop
    if u is None:
        c.drawOval(skia.Rect.MakeLTRB(ax - 70, -8, ax + 70, 6), P("#20244A", 0.35))
    c.save()
    c.translate(ax + jit, fy)
    c.rotate(rot)
    c.scale(1 + sq * 0.75, 1 - sq)
    draw_astro(c, 0, -132 * SA, pose, scale=SA, heat=0.0,
               glow=("#FF8A3C", 0.26 * heat, 1) if heat > 0.01 else None)
    c.restore()
    if u is None and WORLDS[i][0] in ("jupiter", "sun") and since_land(t) > 0.35:   # strain marks
        sl = since_land(t)
        k_ = 1.0 if WORLDS[i][0] == "sun" else 0.75
        on = (int(sl * 9) % 2 == 0)
        for side in (-1, 1):
            for j, (dy, L) in enumerate(((-250, 34), (-205, 44), (-160, 34))):
                x0 = ax + side * (118 + (10 if on else 0) + j % 2 * 8)
                c.drawLine(x0, dy, x0 + side * L * k_, dy - 10 + j * 10, P(WHITE, 0.85, stroke=6))
    if WORLDS[i][0] == "neutron" and u is None:
        draw_err(c, ax, t, seg(since_land(t), 0.2, 0.45))
    # landing dust ring
    sl = since_land(t)
    if 0 <= sl < 0.6 and not (i == 0 and t < 0.5):
        uu = sl / 0.6
        kind = WORLDS[i][0]
        colr = {"earth": "#CFE6FF", "moon": "#C9CCD8", "saturn": "#F4E2B8", "jupiter": "#F2D2A6", "sun": "#FFE58A",
                "neutron": "#BFEFFF"}[kind]
        for k in range(12):
            a_ = math.pi * (k / 11)
            rr = 60 + 300 * eout(uu)
            c.drawCircle(ax + math.cos(a_) * rr, -abs(math.sin(a_)) * rr * 0.25 + 10, 16 * (1 - uu) + 4, P(colr, 0.7 * (1 - uu)))
    c.restore()
    # heat shimmer + embers on the Sun
    if heat > 0.05:
        for k in range(14):
            ex = W / 2 + ((k * 173) % 900) - 450
            ph = (t * 0.7 + k * 0.137) % 1.0
            c.drawCircle(ex + 20 * math.sin(t * 3 + k), FY + 60 - ph * 700, 7 * (1 - ph) + 2, P("#FFB347", 0.8 * heat * (1 - ph)))


def fade_end(t):
    return 1 - ss(seg(t, 14.6, 14.97))


def draw_hud(c, t):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 720), lin_grad(0, 0, 0, 720, [("#0B1030", 0.78), ("#0B1030", 0.5), ("#0B1030", 0.0)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1480, W, H), lin_grad(0, 1480, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.82), ("#0B1030", 0.94)]))
    ha = ss(seg(t, 1.35, 1.6)) * fade_end(t)
    if ha <= 0.004:
        return
    c.saveLayerAlpha(None, int(255 * ha))
    _hud(c, t)
    c.restore()


def _hud(c, t):
    s, v, dec, unit, uchange, rate = readout(t)
    i, u = phase(t)
    pop = 0.0
    sl = since_land(t)
    if 0 <= sl < 0.35 and t > 0.5:
        pop = math.sin(math.pi * sl / 0.35) * 0.14
    heavy = v > 1000 or unit == "TONNES"
    colr = GOLD if pop > 0.04 else (RED if unit == "TONNES" and u is None else WHITE)
    slot_number(c, s, v, dec, W / 2, 470, 200, color=colr, rolling=u is not None, rate=rate, scale=1 + pop,
                maxw=980 / (1 + pop) - 20)     # popped width never exceeds ~960 px
    unit_text(c, "KILOGRAMS" if unit == "KG" else "TONNES", W / 2, 540, t - uchange)
    k = i if u is None else (i if u < 0.5 else i + 1)
    a = 1.0 if u is None else abs(u - 0.5) * 2
    w = WORLDS[k]
    draw_text(c, w[5], W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9 * a), track=3)
    acc = {"earth": MINT, "moon": MINT, "saturn": MINT, "jupiter": GOLD, "sun": "#FF9A3C", "neutron": RED}[w[0]]
    pp = math.sin(math.pi * cl(sl / 0.3)) * 0.08 if sl >= 0 else 0.0
    c.saveLayerAlpha(None, int(255 * a))
    pill(c, w[6], W / 2, 640, accent=acc, pop=pp)
    c.restore()


CAPS = [
    (1.7, 3.3, "THE MOON", "1/6 of Earth's gravity. Easy slam dunks.", WHITE, "moon"),
    (3.9, 5.65, "SATURN (EQUATOR)", "95× Earth's mass. Wide + fast spin = you weigh LESS.", GOLD, None),
    (6.25, 7.95, "JUPITER", "2.4× Earth's gravity. Standing up is a workout.", WHITE, "jupiter"),
    (8.55, 10.25, "THE SUN", "28× Earth's gravity. As heavy as a car.", WHITE, "sun"),
    (10.85, 12.95, "A NEUTRON STAR", "You'd outweigh 2,000 Great Pyramids.", RED, "star"),
    (13.55, 15.0, "BACK HOME", "70 kg never felt so light.", MINT, "earth"),
]


def render(c, t):
    ev = [(LEAPS[k][1], A_, 0.3) for k, A_ in enumerate((3, 6, 10, 16, 34, 8))]
    sx, sy = shake_xy(t, ev + [(0.0, 5, 0.2)])
    c.save(); c.translate(sx, sy)
    draw_world(c, t)
    c.restore()
    T_N = LEAPS[4][1]
    if T_N - 0.03 <= t < T_N + 0.4:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#DDF6FF", 0.75 * (1 - seg(t, T_N, T_N + 0.4))))
    draw_hud(c, t)
    HOOK.draw(c, t, alpha=fade_end(t))
    for (t0, t1, *_r) in CAPS:       # dark plate behind captions for contrast on bright worlds
        if t0 <= t < t1:
            pa = ss(seg(t, t0, t0 + 0.18)) * (1 - seg(t, t1 - 0.15, t1) if t1 < 14.99 else 1.0) * fade_end(t)
            rrect(c, 50, 1592, W - 50, 1758, 30, P("#0B1030", 0.55 * pa))
    c.saveLayerAlpha(None, int(255 * fade_end(t)))
    caption(c, t, CAPS)
    c.restore()


def audio(path):
    A = Audio(DUR, seed=23)
    A.pad(freqs=(110, 164.81, 220, 277.18, 329.63, 493.88), gain=0.09)
    A.thump(0.0, 0.75)
    for k in range(1, 5):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    land_g = [0.25, 0.4, 0.5, 0.7, 1.0, 0.45]
    land_f = [70, 55, 48, 42, 34, 60]
    notes = [523.25, 587.33, 659.25, 698.46, 880.0, 783.99]
    for k, (a, b) in enumerate(LEAPS):
        A.thump(a - 0.02, 0.18, 90, dec=0.08)                     # push off
        A.whoosh(a, b + 0.05, g=0.2, lo=300, hi=2600)
        A.sweep(a, b, 300, 900 if k < 4 else 1400, g=0.035)
        tt = a + 0.05
        while tt < b - 0.05:                                     # counter ticks while rolling
            A.tick(tt, 0.05, 2300)
            tt += 0.045
        A.thump(b, land_g[k], land_f[k], dec=0.25 + 0.1 * (k == 4))
        A.chime(b + 0.02, notes[k], g=0.075, dec=0.6)
    A.sweep(1.6, 2.4, 400, 800, g=0.04)                          # moon bounce "boing"
    A.rumble(LEAPS[3][1], LEAPS[4][0], g=0.18, env=lambda u: 0.6 + 0.4 * np.sin(u * 9) ** 2)   # sun roar
    tn = LEAPS[4][1]
    A.rumble(tn, tn + 1.2, g=0.45, env=lambda u: (1 - u) ** 2)
    A.beep(tn + 0.15, 1800, 0.06, 0.06); A.beep(tn + 0.3, 1800, 0.06, 0.06)  # scale error beeps
    A.chime(LEAPS[5][1] + 0.1, 659.25, g=0.07, dec=1.0)
    A.chime(LEAPS[5][1] + 0.22, 783.99, g=0.06, dec=1.0)
    A.sweep(LEAPS[2][1] + 0.35, LEAPS[2][1] + 0.75, 500, 1200, g=0.04)   # saturn double take
    pk = np.max(np.abs(A.out))
    A.out = np.tanh(A.out / pk * 3.8)        # gentle saturation -> louder, no clipping
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
