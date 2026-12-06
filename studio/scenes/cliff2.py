"""v2 — Jump off Verona Rupes (Miranda), the tallest known cliff in the solar system.
Idealized: 20 km drop (NASA APOD estimate), uniform surface gravity 0.079 m/s^2, no air ->
711.6 s (~12 min) and 56 m/s (~200 km/h) at the bottom, matching NASA's figures.
Earth comparisons passed on the way down: jets cruise ~11 km, Everest 8,849 m, Grand Canyon ~1.8 km deep,
Burj Khalifa 828 m. Camera: wide establishing shot -> follow cam -> landing; rewind replays the story backwards."""
import math, random, sys
import skia
from flatkit import *
from astro import draw_astro, blend

DUR = 15.0
G, HEIGHT = 0.079, 20000.0
T_LAND = math.sqrt(2 * HEIGHT / G)


def t_at_alt(h):
    return math.sqrt(2 * (HEIGHT - h) / G)


S_JUMP = 1.4
KEYS = [(S_JUMP, 0.0), (3.2, 60.0), (5.3, 300.0), (6.9, t_at_alt(11000)), (8.1, t_at_alt(8849)), (9.5, t_at_alt(1800)),
        (10.6, T_LAND)]
KHOLD = 0.45
T_HIT = 10.6
RW_A, RW_B = 12.0, 14.45
PXM = 1.15
AX, AY = 600, 1120          # astronaut hip on screen while following


def story(t):
    if t < RW_A:
        return t
    if t < RW_B:
        return lerp(RW_A, RW_B - DUR, sss(seg(t, RW_A, RW_B)))
    return t - DUR


def simT(s):
    if s < KEYS[0][0]:
        return 0.0
    for k in range(1, len(KEYS)):
        a = KEYS[k - 1][0] + (KHOLD if k > 1 else 0.0)
        b, vb = KEYS[k]
        va = KEYS[k - 1][1]
        if s < a:
            return va
        if s < b:
            u = (s - a) / (b - a)
            e = (ein(u) * 0.55 + u * 0.45) if b == T_HIT else ss(u)
            return lerp(va, vb, e)
    return T_LAND


def fallen(T):
    return min(HEIGHT, 0.5 * G * T * T)


def vel(T):
    return G * min(T, T_LAND)


def camera(c, z, fx, fy):
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)


# ---------------------------------------------------------------- world (screen = world - cam)
STARS = Stars(seed=44)
HOOK = Hook("JUMP OFF THIS CLIFF.", "YOU FALL FOR 12 MINUTES.")
_rd = random.Random(17)
CRACKS = [(_rd.uniform(0, 1), _rd.uniform(80, 240), _rd.uniform(0, 2400)) for _ in range(16)]
LINES = [(_rd.uniform(680, W - 30), _rd.uniform(0, 2400), _rd.uniform(90, 280)) for _ in range(20)]
ROCKS = [(_rd.uniform(-600, 1700), _rd.uniform(10, 50), _rd.uniform(8, 26)) for _ in range(30)]
FLOOR_W = HEIGHT * PXM


def edge_x(yw):
    return 300 + 30 * math.sin(yw * 0.004) + 16 * math.sin(yw * 0.013 + 1.3) + 8 * math.sin(yw * 0.041)


def ledge_screen_y(cam):
    return AY + 140 - cam      # feet line of the standing astronaut is the cliff top


def draw_uranus(c, z, t, cam):
    x, r = 860, 125 * (0.75 + 0.25 * z)
    y = 880 - min(cam, 4200) * 0.13
    al = cl((y - 640) / 220)
    if al <= 0:
        return
    c.saveLayerAlpha(None, int(255 * al))
    _uranus(c, x, y, r, z)
    c.restore()


def _uranus(c, x, y, r, z):
    c.drawCircle(x, y, r * 1.2, P("#9FF0FF", 0.14, blur=30))
    c.drawCircle(x, y, r, P("#8FE3EE"))
    c.save(); pth = skia.Path(); pth.addCircle(x, y, r); c.clipPath(pth, doAntiAlias=True)
    for (dy, hh) in [(-0.5, 0.08), (-0.12, 0.06), (0.28, 0.07)]:
        c.drawRect(skia.Rect.MakeLTRB(x - r, y + dy * r, x + r, y + (dy + hh) * r), P("#B6F2F8", 0.6))
    c.restore()
    planet_shadow(c, x, y, r, dx=-1, a=0.3)
    c.save(); c.translate(x, y); c.rotate(-78)
    c.drawOval(skia.Rect.MakeLTRB(-r * 1.6, -r * 0.26, r * 1.6, r * 0.26), P("#DDF8FF", 0.55, stroke=4))
    c.restore()
    draw_text(c, "URANUS", x, y + r + 34, font(TF_XB, 20), P(WHITE, 0.5 * cl((1 - z) * 2.5)), track=3)


def draw_cliff(c, cam, t):
    top = ledge_screen_y(cam)
    y0 = max(-1600, top)
    bottom = top + FLOOR_W
    y1 = min(3200, bottom + 40)
    if y0 > 3200:
        return top
    # plateau on top of the cliff (seen in the wide shot)
    if top > -1600:
        pl = skia.Path(); pl.moveTo(-900, top); pl.lineTo(edge_x(0) + 140, top); pl.lineTo(edge_x(0) + 150, top + 26)
        pl.lineTo(-900, top + 26); pl.close()
        c.drawPath(pl, P("#B9C4E0"))
        for k in range(6):   # Miranda's chevron grooves on the plateau
            xx = -760 + k * 150
            c.drawLine(xx, top + 6, xx + 70, top + 4, P("#8E9BC0", 0.8, stroke=5))
    face = skia.Path(); face.moveTo(-900, y0)
    for y in range(int(y0), int(y1) + 20, 20):
        yw = y - top
        bump = 140 * (1 - cl(yw / 70)) if yw < 70 else 0
        face.lineTo(edge_x(yw) + bump, y)
    face.lineTo(-900, y1 + 20); face.close()
    c.drawPath(face, lin_grad(-200, 0, 420, 0, ["#3E4870", "#6E7CA4", "#A9B6D6"]))
    c.save(); c.clipPath(face, doAntiAlias=True)
    k0 = math.floor((y0 - top) / 160)
    for k in range(k0 - 1, k0 + int((y1 - y0) / 160) + 2):
        y = top + k * 160
        c.drawLine(-900, y, 420, y + 22, P("#56628C", 0.55, stroke=6))
    base = math.floor((y0 - top) / 2400) * 2400
    for rep in (0, 2400, 4800):
        for (fx, L, yw0) in CRACKS:
            y = top + base + rep + yw0
            if y0 - 300 < y < y1 + 50:
                x = 40 + fx * 220
                c.drawLine(x, y, x + 26, y + L * 0.5, P("#333C66", 0.7, stroke=5))
                c.drawLine(x + 26, y + L * 0.5, x + 8, y + L, P("#333C66", 0.7, stroke=4))
    c.restore()
    c.drawPath(face, P("#D6E2FF", 0.45, stroke=5))
    return top


def draw_floor(c, cam, t):
    y = ledge_screen_y(cam) + FLOOR_W
    if y > 3400:
        return y
    pth = skia.Path(); pth.moveTo(-900, 3400); pth.lineTo(-900, y - 20)
    for k in range(0, 60):
        x = -900 + k * 50
        pth.lineTo(x, y + 9 * math.sin(x * 0.02) - 7 * math.sin(x * 0.051))
    pth.lineTo(2000, y); pth.lineTo(2000, 3400); pth.close()
    c.drawPath(pth, lin_grad(0, y - 20, 0, y + 600, ["#A6B2D0", "#6E7AA0", "#4E5A82"]))
    for (x, dy, r) in ROCKS:
        c.drawOval(skia.Rect.MakeLTRB(x - r * 1.4, y + dy + 16, x + r * 1.4, y + dy + 16 + r * 0.8), P("#5E6A92", 0.8))
    c.drawPath(pth, P("#E0E8FF", 0.4, stroke=4))
    return y


def alt_y(cam, h):
    return ledge_screen_y(cam) + (HEIGHT - h) * PXM


def tag(c, text, x, y, accent, a=1.0, size=24, align="l"):
    f = font(TF_XB, size)
    tw = text_w(text, f, 2)
    l = x if align == "l" else x - tw - 32
    rrect(c, l, y - 22, l + tw + 32, y + 20, 20, P("#0B1030", 0.75 * a))
    rrect(c, l, y - 22, l + tw + 32, y + 20, 20, P(accent, 0.9 * a, stroke=3))
    draw_text(c, text, l + 16, y + 9, f, P(WHITE, a), align="l", track=2)


def draw_ruler(c, cam, s):
    a = cl((s - S_JUMP) / 0.4)
    if a <= 0:
        return
    x = W - 40
    # every 100 m minor, every 1 km major, labelled
    h_top = HEIGHT - (cam - 1600) / PXM / 1.0
    for hk in range(0, 201):
        h = hk * 100
        y = alt_y(cam, h)
        if -40 < y < H + 40:
            major = hk % 10 == 0
            c.drawLine(x, y, x - (34 if major else 14), y, P(WHITE, (0.7 if major else 0.35) * a, stroke=3 if major else 2))
            if major and 720 < y < 1560:
                draw_text(c, f"{hk // 10} KM", x - 44, y + 9, font(TF_XB, 24), P(WHITE, 0.75 * a), align="r", track=1)


def plane(c, x, y, sc, a):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    body = skia.Path(); body.moveTo(-90, -8); body.lineTo(80, -8); body.quadTo(104, 0, 80, 8); body.lineTo(-90, 8); body.close()
    p = P("#DDE6FF", a)
    c.drawPath(body, p)
    wing = skia.Path(); wing.moveTo(-10, 0); wing.lineTo(-40, 50); wing.lineTo(-20, 50); wing.lineTo(30, 0); wing.close()
    c.drawPath(wing, p)
    tail = skia.Path(); tail.moveTo(-90, -6); tail.lineTo(-104, -40); tail.lineTo(-88, -40); tail.lineTo(-66, -6); tail.close()
    c.drawPath(tail, p)
    c.restore()


def draw_landmarks(c, cam, s, t):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-2000, 730, 3000, 4000))
    _landmarks(c, cam, s, t)
    c.restore()


def _landmarks(c, cam, s, t):
    # jets cruise ~11 km
    y = alt_y(cam, 11000)
    if -200 < y < H + 200:
        x = 760 + ((t * 120) % 400) - 200
        plane(c, x, y, 1.0, 0.85)
        c.drawLine(x - 420, y, x - 110, y, P(WHITE, 0.25, stroke=3))
        tag(c, "JETS CRUISE HERE · 11 KM", W - 90, y + 80, "#7AB8FF", align="r", size=22)
    # Everest 8,849 m: ghost peak
    y = alt_y(cam, 8849)
    if -300 < y < H + 1500:
        pk = skia.Path(); pk.moveTo(860, y); pk.lineTo(860 - 520, y + 1100); pk.lineTo(860 + 520, y + 1100); pk.close()
        c.drawPath(pk, P("#C9D6FF", 0.12))
        snow = skia.Path(); snow.moveTo(860, y); snow.lineTo(780, y + 170); snow.lineTo(830, y + 140); snow.lineTo(870, y + 190)
        snow.lineTo(940, y + 170); snow.close()
        c.drawPath(snow, P(WHITE, 0.5))
        c.drawPath(pk, P(WHITE, 0.45, stroke=4))
        tag(c, "EVEREST · 8.8 KM", W - 90, y - 50, GOLD, align="r", size=22)
    # Grand Canyon depth ~1.8 km above the floor
    y = alt_y(cam, 1800)
    if -100 < y < H + 100:
        for k in range(14):
            c.drawLine(380 + k * 48, y, 380 + k * 48 + 26, y, P("#FF9F5A", 0.9, stroke=4))
        tag(c, "1 GRAND CANYON LEFT · 1.8 KM", W - 90, y - 44, "#FF9F5A", align="r", size=22)
    # Burj Khalifa 828 m
    y = alt_y(cam, 828)
    if -100 < y < H + 1100:
        x = 880
        tw = skia.Path(); tw.moveTo(x, y); tw.lineTo(x - 14, y + 200); tw.lineTo(x - 40, y + 420); tw.lineTo(x - 70, y + 960)
        tw.lineTo(x + 70, y + 960); tw.lineTo(x + 40, y + 420); tw.lineTo(x + 14, y + 200); tw.close()
        c.drawPath(tw, P("#C9D6FF", 0.25)); c.drawPath(tw, P(WHITE, 0.5, stroke=3))
        tag(c, "BURJ KHALIFA", x - 30, y - 34, MINT, align="r", size=22)


def photo_card(c, s, t):
    """selfie result pops up for a beat"""
    a = ss(seg(s, 4.62, 4.8)) * (1 - ss(seg(s, 5.25, 5.4)))
    if a <= 0:
        return
    c.save(); c.translate(250, 860); c.rotate(-8); sc = lerp(0.6, 1.0, back_out(seg(s, 4.62, 4.85)))
    c.scale(sc, sc)
    rrect(c, -130, -150, 130, 150, 12, P(WHITE, a))
    rrect(c, -112, -132, 112, 92, 6, P("#141A44", a))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-112, -132, 112, 92))
    c.drawRect(skia.Rect.MakeLTRB(-112, -132, -40, 92), P("#7D8BB0", a))
    c.drawCircle(70, -80, 30, P("#8FE3EE", a))
    c.drawCircle(20, 10, 46, P("#F4F6FF", a)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, -8, 50, 24), 14, 14), P("#1E2457", a))
    c.restore()
    draw_text(c, "3.6 km down lol", 0, 132, font(TF_XB, 22), P("#1E2457", a))
    c.restore()


def draw_world(c, s, t):
    T = simT(s)
    cam = fallen(T) * PXM
    # camera zoom: wide establishing -> follow; punch-in for the landing
    z = lerp(0.42, 1.0, ss(cl((s + 0.55) / 1.75)))
    z *= 1 + 0.18 * ss(seg(s, 10.0, T_HIT)) - 0.26 * ss(seg(s, T_HIT + 0.15, 11.4))
    fy = AY + 140 if s < S_JUMP else AY + 150
    bg_gradient(c)
    STARS.draw(c, t, scroll=t * 6, vscroll=-cam * 0.04)
    draw_uranus(c, z, t, cam)
    c.save()
    camera(c, z, AX, fy)
    top = draw_cliff(c, cam, t)
    if s < 0.9:   # 20 km dimension arrow on the wide shot
        a = cl(1 - (s + 0.1) / 1.0)
        x = 520
        c.drawLine(x, top + 30, x, top + 2400, P(GOLD, a, stroke=5))
        for d in (0,):
            c.drawLine(x - 20, top + 30, x + 20, top + 30, P(GOLD, a, stroke=5))
        ar = skia.Path(); ar.moveTo(x - 22, top + 2360); ar.lineTo(x + 22, top + 2360); ar.lineTo(x, top + 2410); ar.close()
        c.drawPath(ar, P(GOLD, a))
        tag(c, "20 KM DOWN", x + 40, top + 420, GOLD, a=a, size=72)
    draw_ruler(c, cam, s)
    draw_landmarks(c, cam, s, t)
    floor_y = draw_floor(c, cam, t)
    # speed lines
    T2 = simT(s + 1 / FPS)
    v_px = (fallen(T2) - fallen(T)) * PXM * FPS
    ka = cl((abs(v_px) - 400) / 3500)
    if ka > 0 and s < T_HIT:
        for (x, y0, L) in LINES:
            y = (y0 - cam * 1.4) % 2400 - 200
            c.drawLine(x, y, x, y - L * (0.6 + ka), P(WHITE, 0.25 * ka, stroke=4))
    # astronaut
    hop = ss(seg(s, 1.15, 1.6))
    ax = lerp(400, AX, hop) + 18 * math.sin(t * 1.3) * cl(s - 1.6)
    ay = AY - 70 * math.sin(math.pi * seg(s, 1.15, 1.7)) + 14 * math.sin(t * 2.1) * cl(s - 1.7)
    if s < 0.85:
        pose = "stand"
    elif s < 1.15:
        pose = blend("stand", "crouch", ss(seg(s, 0.85, 1.1)))
    elif s < 1.6:
        pose = blend("crouch", "leap", ss(seg(s, 1.15, 1.35)))
    else:
        pose = blend("leap", "spread", ss(seg(s, 1.6, 2.0)))
        if s > 2.0:
            pose = blend("spread", "leap", 0.12 + 0.14 * math.sin(t * 3.2))
    phone = 0.0
    if 3.55 < s < 5.35:
        u = ss(seg(s, 3.6, 3.9)) * (1 - ss(seg(s, 5.05, 5.35)))
        pose = blend(pose, "selfie", u)
        phone = u
    if s >= T_HIT - 0.15:
        pose = blend("spread", "land", ss(seg(s, T_HIT - 0.15, T_HIT)))
        ay = AY
    rot = 0.0 if s < 1.6 else 7 * math.sin(t * 1.4)
    sq = math.sin(math.pi * seg(s, T_HIT, T_HIT + 0.35)) * 0.12
    if s < 1.3 or s >= T_HIT:
        c.drawOval(skia.Rect.MakeLTRB(ax - 80, AY + 134, ax + 80, AY + 150), P("#20244A", 0.45))
    c.save(); c.translate(ax, AY + 140); c.scale(1 + sq, 1 - sq); c.translate(-ax, -(AY + 140))
    hands, _ = draw_astro(c, ax, ay, pose, scale=1.0, rot=rot, phone=phone)
    c.restore()
    if 4.55 <= s < 4.75:   # selfie flash
        hx, hy = hands[1]
        c.drawCircle(hx, hy - 20, 160, P(WHITE, 0.8 * (1 - seg(s, 4.55, 4.75)), blur=40))
    # landing dust: lingers in low gravity
    if s >= T_HIT:
        u = seg(s, T_HIT, T_HIT + 1.5)
        for k in range(18):
            ang = math.pi * (k / 17)
            rr = 50 + 420 * eout(u) * (0.55 + 0.45 * ((k * 37) % 7) / 7)
            dx, dy = math.cos(ang) * rr, -abs(math.sin(ang)) * rr * 0.4
            c.drawCircle(ax + dx, AY + 140 + dy, 34 + 40 * u, P("#C9D2EA", 0.6 * (1 - 0.35 * u)))
        c.drawOval(skia.Rect.MakeLTRB(ax - 200 - 60 * u, AY + 128, ax + 200 + 60 * u, AY + 164), P("#3E4870", 0.6 * cl(u * 4)))
    c.restore()
    if 4.55 <= s < 4.7:
        c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, 0.45 * (1 - seg(s, 4.55, 4.7))))
    photo_card(c, s, t)
    return T


def mmss(T):
    v = int(T)
    return f"{v // 60:02d}:{v % 60:02d}"


def draw_hud(c, t, s, T):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 720), lin_grad(0, 0, 0, 720, [("#0B1030", 0.75), ("#0B1030", 0.5), ("#0B1030", 0.0)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, W, H), lin_grad(0, 1520, 0, H, [("#0B1030", 0.0), ("#0B1030", 0.72), ("#0B1030", 0.88)]))
    pop = 0.0
    for (kt, _) in KEYS[1:]:
        if kt - 0.02 <= s < kt + 0.35 and t < RW_A:
            pop = math.sin(math.pi * seg(s, kt - 0.02, kt + 0.35)) * 0.12
    colr = GOLD if pop > 0.05 else WHITE
    slot_number(c, mmss(T), None, 0, W / 2, 470, 200, color=colr, rolling=False, scale=1 + pop)
    unit_text(c, "MIN : SEC  OF FALLING", W / 2, 540, 9.0)
    draw_text(c, f"{(HEIGHT - fallen(T)) / 1000:.1f} KM LEFT", W / 2, 586, font(TF_SEMI, 27), P(GOLD, 0.9), track=3)
    kmh = vel(T) * 3.6
    pill(c, f"SPEED  {round(kmh)} KM/H", W / 2, 640, accent=mix(MINT, RED, cl((kmh - 100) / 100)),
         glyph=lambda cc, x, y, a: icon(cc, "speed", x, y, s=0.42))


CAPS = [
    (1.0, 1.95, "VERONA RUPES, MIRANDA", "The tallest known cliff in the solar system.", WHITE, "moon"),
    (2.0, 3.6, "1 MINUTE IN", "Only 142 m. Gravity here is under 1% of Earth's.", WHITE, "clock"),
    (3.65, 5.7, "5 MINUTES IN", "3.6 km down. Plenty of time for a selfie.", WHITE, "clock"),
    (5.75, 7.3, "8 MINUTES IN", "Level with where jets fly on Earth.", WHITE, "speed"),
    (7.35, 8.5, "LEVEL WITH EVEREST", "And you're still falling.", WHITE, None),
    (8.55, 10.5, "11 MINUTES IN", "Just one Grand Canyon left. 193 km/h.", WHITE, "clock"),
    (10.65, 12.0, "LANDING: ~200 KM/H", "11:51 of falling. Race-car speed.", GOLD, "boom"),
    (12.05, 15.0, "WOULD YOU JUMP?", "Send this to someone who would.", MINT, None),
]


def render(c, t):
    s = story(t)
    sx, sy = shake_xy(t, [(0.0, 6, 0.25), (1.3, 6, 0.3), (9.9, 4, 0.7), (T_HIT, 28, 0.9)])
    c.save(); c.translate(sx, sy)
    T = draw_world(c, s, t)
    c.restore()
    if T_HIT - 0.04 <= t < 11.3:
        c.drawRect(skia.Rect.MakeWH(W, H), P(WHITE, seg(t, T_HIT - 0.04, T_HIT + 0.04) * (1 - seg(t, T_HIT + 0.08, 11.3)) * 0.8))
    if RW_A <= t < RW_B:
        k = math.sin(math.pi * seg(t, RW_A, RW_B))
        for j in range(16):
            y = (j * 137 + t * 1100) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 5), P(WHITE, 0.08 * k))
        c.drawRect(skia.Rect.MakeWH(W, H), P("#7EF0C8", 0.05 * k))
        draw_text(c, "◀◀  REWIND", 60, 772, font(TF_BLACK, 34), P(WHITE, 0.75 * k), align="l", track=2)
    draw_hud(c, t, s, T)
    HOOK.draw(c, t)
    caption(c, t, CAPS)


def audio(path):
    A = Audio(DUR, seed=11)
    A.pad(freqs=(110, 164.81, 220, 261.63, 329.63, 493.88), gain=0.09)
    A.thump(0.0, 0.75)
    for k in range(1, 6):
        A.thump(0.08 + (k - 1) * 0.07, 0.12, 90)
    A.thump(1.15, 0.3, 80, dec=0.1)                   # push off
    A.whoosh(1.2, 1.9, g=0.16, lo=400, hi=2500)
    t = 1.5
    while t < T_HIT:                                   # clock ticks while the timer runs
        if not any(kt <= t < kt + KHOLD for kt, _ in KEYS[1:-1]):
            A.tick(t, 0.06, 2400)
        t += 0.11
    for (kt, _) in KEYS[1:-1]:
        A.thump(kt, 0.3, 50)
        A.chime(kt, 659.25 if kt < 6 else 784, g=0.07, dec=0.6)
    A.beep(4.55, 2600, 0.03, 0.08); A.beep(4.6, 1800, 0.05, 0.06)    # camera shutter
    A.whoosh(6.4, 7.2, g=0.18, lo=200, hi=900)                        # jet flyby
    A.whoosh(8.7, T_HIT + 0.05, g=0.3, lo=200, hi=3200)
    A.rumble(9.6, T_HIT, g=0.25, env=lambda u: u ** 2)
    A.thump(T_HIT, 1.0, 40, dec=0.8)
    A.rumble(T_HIT, T_HIT + 1.5, g=0.45, env=lambda u: (1 - u) ** 2)
    A.sweep(RW_A, RW_B, 500, 2200, g=0.08, saw=True)
    A.chime(RW_B, 523.25, g=0.10, dec=1.0)
    A.chime(RW_B + 0.12, 659.25, g=0.07, dec=1.0)
    A.save(path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(render, DUR, sys.argv)
