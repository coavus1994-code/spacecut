import sys, math, re, subprocess, numpy as np, cv2, skia, path as P, jvo
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
SRC, OUT, CRF = sys.argv[1], sys.argv[2], sys.argv[3]; ONLY = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
_f = {}
def F_(w, z):
    if (w, z) not in _f: f = skia.Font(skia.Typeface.MakeFromFile(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf'), z); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); _f[(w, z)] = f
    return _f[(w, z)]
NUM = [("nineteen ninety five,", "1995"), ("sixty", "60"), ("fifty eight", "58")]
def words(i, t0, s):
    """word times: sentences, then clauses, are matched to the pauses in the recording; words share a clause by length"""
    import itertools
    sr, x = wavfile.read(f'v{i}.wav'); x = x / 32768.; n = len(x); k = int(.02 * sr); e = np.sqrt(np.convolve(x * x, np.ones(k) / k, 'same')); g = []; a = None
    for j in range(0, n, k // 2):
        q = e[j] < .012
        if q and a is None: a = j
        if not q and a is not None: g.append((a / sr, j / sr)); a = None
    def split(p, a, b, pat):
        ph = [q.strip() for q in re.split(pat, p) if q.strip()]; G = [z for z in g if z[0] > a + .1 and z[1] < b - .08]; m = len(ph)
        if m == 1: return [(p, a, b)]
        ln = np.array([len(q) for q in ph]) + 1.5; best = None
        for cb in itertools.combinations(G, m - 1):
            v = [a] + [w for z in cb for w in z] + [b]; d = np.array([v[2 * q + 1] - v[2 * q] for q in range(m)]); r = np.log(np.maximum(d, .02) / ln); sc = np.abs(r - r.mean()).max()
            if best is None or sc < best[0]: best = (sc, v)
        if best and best[0] < .75: return [(ph[q], best[1][2 * q], best[1][2 * q + 1]) for q in range(m)]
        c = np.concatenate([[0], np.cumsum(ln)]) / ln.sum() * (b - a) + a; return [(ph[q], c[q], c[q + 1]) for q in range(m)]
    o = []
    for p, a, b in [z for q, a, b in split(s, 0, n / sr, r'(?<=[.?])\s') for z in split(q, a, b, r'(?<=,)\s')]:
        for u, v in NUM: p = re.sub(u, v + '\x00' * (len(u) - len(v)), p) if u in p else p
        w = p.split(); l = [len(re.sub(r'[^\w\x00]', '', q)) + 1.7 for q in w]; c = np.concatenate([[0], np.cumsum(l)]) / sum(l) * (b - a) + a; o += [[t0 + c[m], t0 + c[m + 1], re.sub(r'[.,\x00]', '', w[m])] for m in range(len(w))]
    for m in range(len(o) - 1): o[m][1] = o[m + 1][0] if o[m + 1][0] - o[m][1] < .45 else o[m][1] + .1
    o[-1][1] += .35; return o
W = [w for i, (t0, s) in enumerate(jvo.T) for w in words(i, t0, s)]
if __name__ == '__main__' and '--words' in sys.argv: print(W); sys.exit()
def txt(c, s, x, y, f, a=1., col=(1, 1, 1), sh=.6, tr=0.):
    if a <= 0: return
    w = [f.measureText(ch) + tr for ch in s]; X = x - (sum(w) - tr) / 2
    for k in (1, 0):
        p = skia.Paint(AntiAlias=True, Color=skia.Color4f(*((0, 0, 0) if k else col), min(1, a * (sh if k else 1))).toColor())
        if k: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
        q = X
        for ch, b in zip(s, w): c.drawString(ch, q, y, f, p); q += b
# depth (km below 1 bar), kelvin, bar. Down to 150 km: Galileo probe / adiabat; deeper: n=1 polytrope for pressure, published interior temperatures (rounded)
TB = np.array([(-60, 110, .05), (-30, 125, .25), (0, 165, 1), (50, 265, 4.7), (100, 350, 11.5), (156, 426, 22), (400, 800, 250), (1000, 1600, 8000), (3000, 3000, 8.6e4), (6000, 4200, 4e5), (10000, 5600, 1.1e6), (15000, 7200, 2.7e6), (20000, 8600, 4.8e6), (30000, 11200, 1.18e7), (45000, 15000, 2.45e7), (60000, 18500, 3.55e7), (71000, 20300, 3.95e7)])
def phys(d): return np.interp(d, TB[:, 0], TB[:, 1]) - 273.15, math.exp(np.interp(d, TB[:, 0], np.log(TB[:, 2])))
def sig(x, n=2): k = 10 ** (math.floor(math.log10(abs(x) + 1e-9)) - n + 1); return round(x / k) * k
LAB = [(9.0, 14.2, "AMMONIA CLOUDS"), (16.0, 20.6, "WATER CLOUDS"), (22.0, 27.0, "GALILEO PROBE"), (28.9, 33.8, "LIQUID HYDROGEN"), (35.2, 41.2, "LIQUID METAL HYDROGEN"), (42.2, 45.3, "THE CORE")]
def ui(i, br):
    t = i / P.FPS; S = skia.Surface.MakeRaster(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = S.getCanvas(); c.clear(0); st = P.state(i); z = st['depth']; az = abs(z); lp = t >= P.LOOP
    dk = np.clip((br - .74) / .16, 0, 1) if 46.6 < t < P.LOOP else 0.; col = tuple(1 - dk * .92 for _ in range(3)); sh = .6 * (1 - dk)
    v = f"{round(az, -3):,.0f}" if az >= 10000 else f"{round(az, -2):,.0f}" if az >= 1000 else f"{round(az, -1):.0f}" if az >= 200 else f"{az:.0f}"
    f, fk = F_('Bold', 132), F_('SemiBold', 58); wv, wk = f.measureText(v), fk.measureText('km'); x0 = 540 - (wv + 18 + wk) / 2; h = 1. if not (46.9 < t < P.LOOP) else max(0., 1 - (t - 46.9) / .4)
    txt(c, "above the clouds" if z > 25 else "inside the clouds" if z > -60 and t < 21.3 else "below the clouds", 540, 1268, F_('Medium', 42), .85 * h, col, sh); txt(c, v, x0 + wv / 2, 1390, f, h, col, sh); txt(c, 'km', x0 + wv + 18 + wk / 2, 1390, fk, .9 * h, col, sh)
    a = float(np.clip((60 - z) / 12, 0, 1)) * h
    if a > 0:
        T, p = phys(-z); T = round(T) if abs(T) < 200 else round(T, -1) if T < 1000 else sig(T, 3) if T < 1e4 else sig(T, 3); ps = f"{p:.1f} bar" if p < 10 else f"{p:.0f} bar" if p < 100 else f"{sig(p):,.0f} bar" if p < 1e6 else f"{sig(p) / 1e6:.1f} million bar" if p < 1e7 else f"{sig(p) / 1e6:.0f} million bar"
        txt(c, f"{T:,.0f} °C     {ps}".replace('-', '−'), 540, 1466, F_('SemiBold', 48), a, tuple(np.array((1., .86, .62)) * (1 - dk) + np.array((.25, .10, 0)) * dk), sh)
    a = float(np.clip((2.55 - t) / .4, 0, 1)) if not lp else float(np.clip((t - P.LOOP - .1) / .3, 0, 1))
    txt(c, "What happens if you", 540, 330, F_('Medium', 62), a); txt(c, "FALL INTO JUPITER?", 540, 420, F_('Bold', 92), a, tr=.5)
    for a0, b0, s in LAB:
        a = float(np.clip((t - a0) / .35, 0, 1) * np.clip((b0 - t) / .35, 0, 1))
        if a > 0:
            txt(c, s, 540, 330, F_('SemiBold', 46), a, tr=5.)
            if s == "GALILEO PROBE": txt(c, "NASA, 1995", 540, 386, F_('Medium', 38), a * .85, tr=1.)
    a = float(np.clip((t - 45.5) / .3, 0, 1) * np.clip((47.75 - t) / .15, 0, 1)); txt(c, "Share this with the friend", 540, 330, F_('SemiBold', 60), a, col, sh); txt(c, "you'd drop in first", 540, 408, F_('SemiBold', 60), a, col, sh)
    for a0, b0, w in W:
        if a0 <= t < b0:
            k = min(1, (t - a0) / .07 + .35); fw = F_('Bold', 96); m = min(1., 900 / fw.measureText(w)); c.save(); c.translate(540, 1100); c.scale((.92 + .08 * k) * m, (.92 + .08 * k) * m); txt(c, w, 0, 0, fw, k, col, .75 * (1 - dk)); c.restore()
    return S.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); VG = (1.03 - .30 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1300) ** 2)).clip(.6, 1)[..., None]; LOW = (.28 * np.exp(-((yy - 1370) / 190) ** 2) + .16 * np.exp(-((yy - 1080) / 90) ** 2))[..., None]; rg = np.random.default_rng(1); GR = [cv2.resize(rg.normal(0, 1, (960, 540)).astype(np.float32), (1080, 1920))[..., None] * 1.5 for _ in range(6)]
SHK = [(0, .8), (5, 1.2), (8, 3), (13, 4.5), (15.2, 7), (16.5, 2.2), (21, 2.5), (27.2, 5), (27.4, 13), (28.2, 4), (34, 3), (41, 4), (45, 6), (47.4, 9), (47.7, 1), (50, .8)]
def frame(i):
    t = i / P.FPS; im = cv2.imread(f'{SRC}/{i:04d}.jpg'); q = np.interp(t, *zip(*SHK)); s = np.array([math.sin(i * 1.9) + math.sin(i * 3.3 + 1), math.cos(i * 2.3) + math.sin(i * 4.1)]) * q * .55; M = cv2.getRotationMatrix2D((540, 960), .02 * q * math.sin(i * 1.7), 1.022); M[:, 2] += s; im = cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sm = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); br = float(sm[290:375, 60:210].mean() / 255); hi = sm * np.clip((sm.max(2, keepdims=True) - 225) / 30, 0, 1); b = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 4) * .30 + cv2.GaussianBlur(hi, (0, 0), 20) * .22, (1080, 1920)); o = 255 - (255 - im.astype(np.float32)) * (1 - np.clip(b, 0, 255) / 255)
    w = np.clip((br - .8) / .15, 0, 1); o = o * (VG * (1 - w) + w) * (1 - LOW * (1 - w)) + GR[i % 6]
    if t >= P.LOOP: k = np.clip((t - P.LOOP) / .42, 0, 1); k = (1 - k) ** 2; o = o * (1 - k) + 255 * k
    u = ui(i, br); a = u[..., 3:].astype(np.float32) / 255; return np.clip(o * (1 - a) + u[..., :3], 0, 255).astype(np.uint8)
if ONLY:
    L_ = [cv2.resize(frame(i), None, fx=float(CRF), fy=float(CRF), interpolation=cv2.INTER_AREA) for i in ONLY]; c_ = int(sys.argv[5]) if len(sys.argv) > 5 else len(L_)
    while len(L_) % c_: L_.append(L_[0] * 0)
    cv2.imwrite(OUT, np.vstack([np.hstack(L_[k:k + c_]) for k in range(0, len(L_), c_)]))
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', CRF, '-maxrate', '13M', '-bufsize', '20M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', OUT], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(2) as ex:
        for k in range(0, P.NF, 8):
            for f in ex.map(frame, range(k, min(P.NF, k + 8))): p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print(P.NF, 'frames')
