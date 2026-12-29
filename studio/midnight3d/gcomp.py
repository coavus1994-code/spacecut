"""composite: 3D frames + crisp UI.  python3 ncomp.py v <dir> out.mp4 crf | s <dir> out.jpg i,j,.. cols scale"""
import sys, os, glob, math, subprocess
sys.path[:0] = ['/home/claude/spacecut/studio', '/home/claude/spacecut/studio/scenes']
import numpy as np, cv2, skia
from flatkit import *
OKF, ENDF, RW = 60, 144, 22
N = ENDF + 1 + RW                      # 167 frames
LAND = 120                             # the Moon reaches the table
def src(i):
    """output frame -> rendered frame (rewind skips the winning frame)"""
    i %= N
    if i <= ENDF: return i
    q = (i - ENDF) / (RW + 1); g = int(round(ENDF * (1 - (q * q * (3 - 2 * q)))))
    return OKF - 3 if OKF - 3 < g <= OKF + 3 else g
def T_(f):
    if f<=OKF: return 0.
    n=f-OKF; a=42; k=.28; w=15; J=.105*min(1.,n)
    if n<=a: return J+n/30*k
    m=min(n-a,w); return J+a/30*k+(k*m+(1-k)*m*m/(2.*w)+max(0,n-a-w))/30
def load(d, f, blur=True):
    fs = sorted(glob.glob(f'{d}/{f:04d}_*of*.jpg')) or [f'{d}/{f:04d}.jpg']
    ims = [cv2.imread(x) for x in fs]
    if len(ims) == 1: im = ims[0]
    else:                               # average sub-frames in linear light
        im = (np.mean([(x.astype(np.float32) / 255) ** 2.2 for x in ims], 0) ** (1 / 2.2) * 255).astype(np.uint8)
    if im.shape[1] != 1080: im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4 if im.shape[1] < 1080 else cv2.INTER_AREA)
    return im
yy, xx = np.mgrid[0:1920:4, 0:1080:4].astype(np.float32); VG = np.clip(1.06 - .42 * (((xx - 540) / 900) ** 2 + ((yy - 900) / 1250) ** 2), .55, 1); TOP = 1 - .62 * np.clip(1 - (yy - 60) / 470, 0, 1) ** 1.1; VG = VG * TOP; BOT = 1 - .62 * np.clip((yy - 1225) / 80, 0, 1) * np.clip(1 - (yy - 1560) / 300, 0, 1); BOT = cv2.resize(BOT, (1080, 1920))[..., None]; VG = cv2.resize(VG, (1080, 1920))[..., None]
def grade(im, i, hit):
    q = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); lum = q.max(2, keepdims=True); hi = q * np.clip((lum - (214 if hit else 212)) / 60, 0, 1)
    b = cv2.GaussianBlur(hi, (0, 0), 5) * .42 + cv2.GaussianBlur(hi, (0, 0), 17) * .38 + cv2.GaussianBlur(hi, (0, 0), 46) * (.40 if hit else .25)
    b = cv2.resize(b, (1080, 1920), interpolation=cv2.INTER_LINEAR) * (np.array([.62, .92, 1.12], np.float32) if hit else 1.)
    o = 255 - (255 - im.astype(np.float32)) * (1 - np.clip(b, 0, 255) / 255)
    o = o * VG if not hit else o * (VG * .7 + .3)
    return np.clip(o * (BOT if hit else BOT), 0, 255).astype(np.uint8)
FLASH = {}
def tf(p, w=None):
    t = skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-%s.otf' % p); assert t; return t
SB, BD, MD = tf('SemiBold'), tf('Bold'), tf('Medium')
W_, GO, RE = "#FFFFFF", "#FFD98A", "#FF6A5C"
def stamp(f):
    ms = int(round((f - OKF) * 1000 / 30)); return ms, (f"11:59:{(60000 + ms) / 1000:05.2f}" if ms < 0 else ("12:00:00" if ms == 0 else f"12:00:{ms / 1000:05.2f}"))
def F_(t, z): q = skia.Font(t, z); q.setSubpixel(True); q.setEdging(skia.Font.Edging.kAntiAlias); return q
def txt(c, s, y, t, z, col, al=1., tr=0., x=540, fixed=0):
    """centred line; tr = letterspacing in px; fixed = advance for digits (so the clock never wobbles)"""
    f = F_(t, z); w = [(fixed if ch.isdigit() and fixed else f.measureText(ch)) + tr for ch in s]; X = x - (sum(w) - tr) / 2
    for sh in (1, 0):
        q = X
        for ch, a in zip(s, w):
            ox = (a - tr - f.measureText(ch)) / 2; p = skia.Paint(AntiAlias=True, Color=skia.Color4f(0, 0, 0, .55 * al).toColor() if sh else skia.ColorSetA(P(col).getColor(), int(255 * al)))
            if sh: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
            c.drawString(ch, q + ox, y, f, p); q += a
def ui(i):
    f = src(i); rw = i % N > ENDF; ok = f == OKF and not rw; late = f > OKF; S = skia.Surface.MakeRaster(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = S.getCanvas(); c.clear(0)
    ms, cs = stamp(f); col = GO if ok else W_ if rw or not late else RE; q = F_(BD, 150); adv = max(q.measureText(d) for d in '0123456789')
    txt(c, "Pause at exactly", 236, MD, 58, W_, .96, -.5); txt(c, "MIDNIGHT", 332, BD, 104, GO if ok else W_, 1, 2)
    if len(cs) > 8: txt(c, cs, 1378, BD, 150, W_ if ok else col, 1, -3, fixed=adv)
    else: txt(c, cs, 1384, BD, 172, W_, 1, -3, fixed=adv * 172 / 150)
    l = "0 ms off. Happy 2027!" if ok else "Rewinding…" if rw else f"{abs(ms):,} ms {'late' if late else 'early'}"
    txt(c, l, 1448, SB, 54, W_ if ok else col, .96, 0, fixed=(max(F_(SB, 54).measureText(d) for d in '0123456789')) if not ok else 0)
    end = f >= LAND + 2 and not rw
    a = ss(cl((f - LAND - 1) / 5)) if end else 1.; q = "You found 2027! Leave a comment" if ok else "Missed it? Try again" if rw or late and not end else "Share it so a friend can find 2027" if end else "Can you find the new 2027?"
    txt(c, q, 1512, SB, 48, GO if not ok else W_, a)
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
