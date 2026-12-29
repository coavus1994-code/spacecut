"""composite: 3D frames + crisp UI.  python3 ncomp.py v <dir> out.mp4 crf | s <dir> out.jpg i,j,.. cols scale"""
import sys, os, glob, math, subprocess
sys.path[:0] = ['/home/claude/spacecut/studio', '/home/claude/spacecut/studio/scenes']
import numpy as np, cv2, skia
from flatkit import *
import pause_midnight as PM
OKF, ENDF, RW = 60, 150, 22
N = ENDF + 1 + RW                      # 173 frames
CARD = 113
def src(i):
    """output frame -> rendered frame (rewind skips the winning frame)"""
    i %= N
    if i <= ENDF: return i
    q = (i - ENDF) / (RW + 1); g = int(round(ENDF * (1 - (q * q * (3 - 2 * q)))))
    return OKF - 3 if OKF - 3 < g <= OKF + 3 else g
def T_(f):
    if f <= OKF: return 0.
    n = f - OKF; a = 26; k = .34
    if n <= a: return n / 30 * k
    m = min(n - a, 14); return a / 30 * k + (k * m + (1 - k) * m * m / 28. + max(0, n - a - 14)) / 30
def load(d, f, blur=True):
    fs = sorted(glob.glob(f'{d}/{f:04d}_*of*.jpg')) or [f'{d}/{f:04d}.jpg']
    ims = [cv2.imread(x) for x in fs]
    if len(ims) == 1: im = ims[0]
    else:                               # average sub-frames in linear light
        im = (np.mean([(x.astype(np.float32) / 255) ** 2.2 for x in ims], 0) ** (1 / 2.2) * 255).astype(np.uint8)
    if im.shape[1] != 1080: im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4 if im.shape[1] < 1080 else cv2.INTER_AREA)
    return im
yy, xx = np.mgrid[0:1920:4, 0:1080:4].astype(np.float32); VG = np.clip(1.06 - .42 * (((xx - 540) / 900) ** 2 + ((yy - 900) / 1250) ** 2), .55, 1); VG = cv2.resize(VG, (1080, 1920))[..., None]
def grade(im, i, hit):
    q = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); lum = q.max(2, keepdims=True); hi = q * np.clip((lum - (185 if hit else 212)) / 60, 0, 1)
    b = cv2.GaussianBlur(hi, (0, 0), 5) * .42 + cv2.GaussianBlur(hi, (0, 0), 17) * .38 + cv2.GaussianBlur(hi, (0, 0), 46) * (.50 if hit else .25)
    b = cv2.resize(b, (1080, 1920), interpolation=cv2.INTER_LINEAR) * (np.array([.62, .92, 1.12], np.float32) if hit else 1.)
    o = 255 - (255 - im.astype(np.float32)) * (1 - np.clip(b, 0, 255) / 255)
    o = o * VG if not hit else o * (VG * .4 + .6)
    return np.clip(o, 0, 255).astype(np.uint8)
FLASH = {61: .10}
def clock(f):
    ms = int(round((f - OKF) * 1000 / 30))
    return f"11:59:{(60000 + ms) / 1000:05.2f}" if ms < 0 else ("12:00:00" if ms == 0 else f"12:00:{ms / 1000:05.2f}")
def panel(c, f, rw):
    ok = f == OKF and not rw; l, r, tp, b = 62, 1018, 1346, 1564; ms = int(round(abs(f - OKF) * 1000 / 30)); late = f > OKF
    sc = "#C9CCE8" if rw else MINT if ok else "#FF7AE0" if late else (GOLD if OKF - f <= 3 else "#FFB27A")
    if ok: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l - 16, tp - 16, r + 16, b + 16), 42, 42), P(GOLD, .8, blur=26))
    rrect(c, l, tp, r, b, 30, P("#0A0820", .90)); rrect(c, l, tp, r, b, 30, P(GOLD if ok else "#8E7BFF", .95 if ok else .55, stroke=7 if ok else 3))
    l1, l2 = ("ONE MORE TRY?", "REWIND") if rw else ("0 ms OFF", "MIDNIGHT!") if ok else (("STUCK IN 2026" if T_(f) > 1.86 else "TOO LATE"), f"{ms} ms LATE") if late else ("TOO EARLY", f"{ms} ms EARLY")
    draw_text(c, l1, l + 36, tp + 44, font(TF_XB, 32), P(WHITE, .95), align="l", track=1)
    draw_text(c, l2, l + 36, tp + 116, font(TF_BLACK, fit_size(l2, TF_BLACK, 74 if ok else 60, 424)), P(GOLD if ok else sc), align="l")
    draw_text(c, "HAPPY 2027!" if ok else "CLOCK", r - 36, tp + 38, font(TF_XB, 28), P("#D3D8F5"), align="r"); draw_text(c, clock(f), r - 36, tp + 118, font(TF_NUM, 72), P(sc), align="r")
    x0, x1, y = l + 40, r - 40, tp + 154; xc = (x0 + x1) / 2
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 13, x1, y + 13), 13, 13), lin_grad(x0, 0, x1, 0, ["#FF4E4E", "#FF8A4A", "#FFD27A", "#7EF0C8", "#FFD27A", "#FF8A4A", "#FF4E4E"])); c.drawLine(xc, y - 44, xc, y + 19, P(WHITE, stroke=7))
    if not rw:
        mx = lerp(x0, xc, f / OKF) if f <= OKF else lerp(xc, x1, cl((f - OKF) / (ENDF - OKF)))
        if ok: c.drawCircle(mx, y, 34, P(MINT, .9, blur=10))
        c.drawCircle(mx, y, 26, P(WHITE)); c.drawCircle(mx, y, 26, P(MINT if ok else "#0A0820", stroke=7))
    fs = font(TF_XB, 30); draw_text(c, "11:59:58", x0 - 4, b - 12, fs, P("#D3D8F5"), align="l"); draw_text(c, "MIDNIGHT", xc, b - 12, font(TF_BLACK, 30), P(MINT)); draw_text(c, "TOO LATE", x1 + 4, b - 12, fs, P("#D3D8F5"), align="r")
def halo(c, s, x, y, f, col, track=0):
    w = f.measureText(s); draw_text(c, s, x, y, f, P("#05030F", .85, blur=16), track=track); draw_text(c, s, x, y + 3, f, P("#05030F", .9, stroke=9), track=track); draw_text(c, s, x, y, f, P(col), track=track)
def title(c):
    t1, t2 = "PAUSE AT EXACTLY ", "MIDNIGHT"; f2 = font(TF_BLACK, fit_size(t1 + t2, TF_BLACK, 84, 990)); w1, w2 = f2.measureText(t1), f2.measureText(t2); x = 540 - (w1 + w2) / 2
    halo(c, t1, x + w1 / 2, 214, f2, WHITE); halo(c, t2, x + w1 + w2 / 2, 214, f2, GOLD)
def ui(i):
    f = src(i); rw = i % N > ENDF; ok = f == OKF and not rw; S = skia.Surface.MakeRaster(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = S.getCanvas(); c.clear(0)
    title(c); fail = not rw and f >= CARD
    if ok: halo(c, "SHARE THIS WITH A FRIEND · BET THEY MISS", 540, 280, font(TF_XB, 40), WHITE, 1)
    else: sub = "COMMENT YOUR ms" if fail else "COSMO IS DROPPING THE REAL MOON"; halo(c, sub, 540, 280, font(TF_XB, fit_size(sub, TF_XB, 46, 900)), GOLD, 2)
    panel(c, f, rw)
    halo(c, "@thespacecut", 540, 1612, font(TF_BOLD, 30), "#EDEFFF", 1)
    if fail:
        k = .90 * back_out(cl((f - CARD + 1) / 5)); c.save(); c.translate(540, 408); c.scale(k, k); rrect(c, -450, -100, 450, 100, 32, P("#0A0820", .90)); rrect(c, -450, -100, 450, 100, 32, P(GOLD, stroke=7))
        a, b = "SHARE THIS WITH A FRIEND", "WHO'D MISS MIDNIGHT"; draw_text(c, a, 0, -14, font(TF_BLACK, fit_size(a, TF_BLACK, 66, 840)), P(GOLD)); draw_text(c, b, 0, 62, font(TF_BLACK, fit_size(b, TF_BLACK, 62, 830)), P(WHITE)); c.restore()
    return S.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
_g = {}
def frame(d, i):
    f = src(i); rw = i % N > ENDF; hit = f == OKF and not rw
    if (d, f) not in _g:
        if len(_g) > 200: _g.clear()
        _g[(d, f)] = grade(load(d, f), i, hit)
    im = _g[(d, f)]
    if rw:                               # rewinding: slight streak + cool tint
        im = cv2.addWeighted(im, .8, cv2.blur(im, (1, 61)), .2, 0); im = np.clip(im * np.array([1.08, 1., .92]), 0, 255).astype(np.uint8)
    if f in FLASH and not rw: im = cv2.addWeighted(im, 1 - FLASH[f], np.full_like(im, 255), FLASH[f], 0)
    u = ui(i); a = u[..., 3:].astype(np.uint16); return ((im.astype(np.uint16) * (255 - a) + 127) // 255 + u[..., :3]).clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    m, d, out = sys.argv[1:4]
    if m == 's':
        I = [int(x) for x in sys.argv[4].split(',')]; col = int(sys.argv[5]); sc = float(sys.argv[6]); L = [cv2.resize(frame(d, i), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for i in I]
        while len(L) % col: L.append(np.zeros_like(L[0]))
        cv2.imwrite(out, np.vstack([np.hstack(L[k:k + col]) for k in range(0, len(L), col)]), [1, 93])
    else:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', sys.argv[4], '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(frame(d, i).tobytes())
        p.stdin.close(); p.wait(); print(N, 'frames')
