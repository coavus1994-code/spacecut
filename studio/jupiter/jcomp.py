import sys, math, subprocess, numpy as np, cv2, skia, path as P
from scipy.io import wavfile
SRC, OUT, CRF = sys.argv[1], sys.argv[2], sys.argv[3]; ONLY = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
F_ = lambda w, z: (lambda f: (f.setSubpixel(True), f.setEdging(skia.Font.Edging.kAntiAlias), f)[2])(skia.Font(skia.Typeface.MakeFromFile(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf'), z))
VO = [(.15, "You're falling into Jupiter."), (2.15, "There's no ground down there."), (4.25, "Just clouds."), (5.75, "Then, lightning."), (6.95, "And you never land.")]
W = []
for i, (t0, s) in enumerate(VO):
    sr, x = wavfile.read(f'v{i}.wav'); d = len(x) / sr; ws = s.split(); n = [len(w) + 1.6 + (1.5 if w[-1] == ',' else 0) for w in ws]; c = np.concatenate([[0], np.cumsum(n)]) / sum(n) * d; W += [(t0 + c[k], t0 + c[k + 1] + (.35 if k == len(ws) - 1 else 0), ws[k].strip('.,')) for k in range(len(ws))]
def txt(c, s, x, y, f, a=1., col=(1, 1, 1), sh=.6, tr=0.):
    w = [f.measureText(ch) + tr for ch in s]; X = x - (sum(w) - tr) / 2
    for k in (1, 0):
        p = skia.Paint(AntiAlias=True, Color=skia.Color4f(*((0, 0, 0) if k else col), a * (sh if k else 1)).toColor())
        if k: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
        q = X
        for ch, b in zip(s, w): c.drawString(ch, q, y, f, p); q += b
def phys(z): T = 165 - 2. * z if z < 0 else max(110., 165 - 1.1 * z); return T - 273.15, ((T / 165) ** 3.25 if z < 0 else math.exp(-z / 20.))
def ui(i):
    t = i / 30; S = skia.Surface.MakeRaster(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = S.getCanvas(); c.clear(0); z = P.alt(t); az = abs(z)
    v = f"{round(az, -3):,.0f}" if az >= 10000 else f"{round(az, -2):,.0f}" if az >= 1000 else f"{round(az, -1):.0f}" if az >= 200 else f"{az:.0f}"
    f = F_('Bold', 132); fk = F_('SemiBold', 58); wv = f.measureText(v); wk = fk.measureText('km'); x0 = 540 - (wv + 18 + wk) / 2
    txt(c, "above the clouds" if z > 25 else "inside the clouds" if z > -14 else "below the clouds", 540, 1268, F_('Medium', 42), .85); txt(c, v, x0 + wv / 2, 1390, f); txt(c, 'km', x0 + wv + 18 + wk / 2, 1390, fk, .9)
    a = np.clip((60 - z) / 12, 0, 1)
    if a > 0: T, p = phys(z); txt(c, f"{T:.0f} °C     {p:.1f} bar".replace('-', '−'), 540, 1466, F_('SemiBold', 48), float(a), (1., .86, .62))
    a = np.clip((1.75 - t) / .35, 0, 1)
    if a > 0: txt(c, "What happens if you", 540, 330, F_('Medium', 62), float(a)); txt(c, "FALL INTO JUPITER?", 540, 420, F_('Bold', 92), float(a), tr=.5)
    for a0, b0, w in W:
        if a0 <= t < b0: k = min(1, (t - a0) / .07 + .35); c.save(); c.translate(540, 1100); c.scale(.92 + .08 * k, .92 + .08 * k); txt(c, w, 0, 0, F_('Bold', 96), k, sh=.75); c.restore()
    return S.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); VG = (1.03 - .30 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1300) ** 2)).clip(.6, 1)[..., None]; LOW = (1 - .28 * np.exp(-((yy - 1370) / 190) ** 2))[..., None]; rg = np.random.default_rng(1); GR = [rg.normal(0, 1, (960, 540)).astype(np.float32) for _ in range(6)]
def frame(i):
    t = i / 30; im = cv2.imread(f'{SRC}/{i:04d}.jpg'); im = cv2.resize(im, (1080, 1920)) if im.shape[1] != 1080 else im
    k = float(P.ss(t, 3.3, 5.6)); s = np.array([math.sin(i * 1.9) + math.sin(i * 3.3 + 1), math.cos(i * 2.3) + math.sin(i * 4.1)]) * (1.2 + 5.5 * k * (1 - .6 * float(P.ss(t, 6.2, 7)))) * .6; M = cv2.getRotationMatrix2D((540, 960), .10 * k * math.sin(i * 1.7), 1.02); M[:, 2] += s; im = cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    q = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); hi = q * np.clip((q.max(2, keepdims=True) - 225) / 30, 0, 1); b = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 4) * .30 + cv2.GaussianBlur(hi, (0, 0), 20) * .22, (1080, 1920)); o = 255 - (255 - im.astype(np.float32)) * (1 - np.clip(b, 0, 255) / 255)
    o = o * VG * LOW + cv2.resize(GR[i % 6], (1080, 1920))[..., None] * 1.6; u = ui(i); a = u[..., 3:].astype(np.float32) / 255; return np.clip(o * (1 - a) + u[..., :3], 0, 255).astype(np.uint8)
if ONLY: cv2.imwrite(OUT, np.hstack([cv2.resize(frame(i), None, fx=float(CRF), fy=float(CRF), interpolation=cv2.INTER_AREA) for i in ONLY]))
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', CRF, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', OUT], stdin=subprocess.PIPE)
    for i in range(P.NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
