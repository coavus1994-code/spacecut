"""How It Bites: take one finished episode (tgz of sources) into the repo, or refuse it.

tgz contents, hand-drawn pixel art kit (from episode 8 on): <NN-slug>/{film.py,sound.py,meta.json} plus any more .py files (studio/px/README.md)
              older C episodes: <NN-slug>/{scene.c,comp.py,sound.py,meta.json}
meta.json: {"title","text","muse":<0-10>,"frames":N,"sources":["https://..",..],"lessons":["..."]}  (C episodes also "rgb_sha": sha256 of v.rgb)
Usage: python uploader/hib_intake.py <file.tgz> [--check]     --check: test only, writes nothing in the repo
Renders the film here, checks it, gives it the next free 06:00 KST slot (1 day after the last one, at least 2 days from now so the PC task can schedule YouTube) and writes
howitbites/<NN-slug>/{<slug>.mp4,meta.json} and howitbites/studio/episodes/<NN-slug>/. Posting itself is post_hib.py.
"""
import datetime as dt, glob, hashlib, json, os, re, shutil, subprocess, sys, tarfile, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HB = os.path.join(ROOT, 'howitbites'); KST = dt.timezone(dt.timedelta(hours=9))
NEED = {'scene.c', 'comp.py', 'sound.py', 'meta.json'}; PX = {'film.py', 'sound.py', 'meta.json'}   # PX: may bring more .py files


def die(m): sys.exit('REFUSED: ' + m)


def slot(now):
    at = [dt.datetime.fromisoformat(json.load(open(p, encoding='utf-8'))['yt_at']) for p in glob.glob(os.path.join(HB, '[0-9]*', 'meta.json'))]
    d = max([(now + dt.timedelta(hours=3)).date() + dt.timedelta(days=2)] + [a.astimezone(KST).date() + dt.timedelta(days=1) for a in at])
    return dt.datetime(d.year, d.month, d.day, 6, tzinfo=KST)


def text_ok(m):
    t, x = m['title'], m['text']; tags = re.findall(r'#\w+', t + ' ' + x)
    if not 5 <= len(t) <= 80: die('title length')
    if len(x) > 900: die('text too long')
    if len(tags) > 5: die('more than 5 hashtags')
    if not re.search(r'\bshare\b', x, re.I): die('no share line in the text')
    if re.search(r'\b(send|screenshot)\b', t + ' ' + x, re.I): die('uses send/screenshot')
    if re.search(r'[\uac00-\ud7a3]', t + x): die('Korean in the English text')
    if re.search(r'https?://|@\w', t + x): die('link or mention in the text')
    if len(m.get('sources', [])) < 2: die('needs 2 fact sources')
    if float(m['muse']) < 8.5: die('Muse score under 8.5')


def main():
    check = '--check' in sys.argv; tmp = tempfile.mkdtemp()
    with tarfile.open(sys.argv[1]) as t:
        fs = [i for i in t.getmembers() if i.isfile()]; names = [i.name.removeprefix('./') for i in fs]; tops = {n.split('/')[0] for n in names}
        have_f = {n.split('/', 1)[1] for n in names if '/' in n}; px = PX <= have_f and all(f == 'meta.json' or re.fullmatch(r'[a-z][a-z0-9_]{0,30}\.py', f) for f in have_f) and 'px.py' not in have_f and len(have_f) <= 20
        if len(tops) != 1 or len(have_f) != len(fs) or not (px or have_f == NEED) or any(not (i.isfile() or i.isdir()) for i in t.getmembers()): die(f'unexpected files {names}')
        ep = tops.pop()
        if not re.fullmatch(r'\d\d-[a-z0-9-]{3,40}', ep): die('bad folder name')
        for i, n in zip(fs, names):
            if i.size > 400_000: die('file too big')
            b = t.extractfile(i).read(); os.makedirs(os.path.join(tmp, ep), exist_ok=True); open(os.path.join(tmp, n), 'wb').write(b)
            if re.search(rb'\b(socket|urllib|requests|http\.client|ftplib|smtplib|paramiko)\b', b) and not n.endswith('meta.json'): die(f'{n} uses the network')
    num = int(ep[:2]); have = sorted(int(os.path.basename(p)[:2]) for p in glob.glob(os.path.join(HB, '[0-9]*')))
    if num != have[-1] + 1 and not check: die(f'episode number must be {have[-1] + 1:02d}')
    m = json.load(open(os.path.join(tmp, ep, 'meta.json'), encoding='utf-8')); text_ok(m)
    st = os.path.join(tmp, 'studio'); shutil.copytree(os.path.join(HB, 'studio'), st); shutil.rmtree(os.path.join(st, 'episodes', ep), ignore_errors=True); shutil.copytree(os.path.join(tmp, ep), os.path.join(st, 'episodes', ep))
    mp4 = os.path.join(tmp, 'o.mp4'); w = os.path.join(tmp, 'w'); subprocess.run(['bash', os.path.join(st, 'build.sh'), ep, 'video', mp4], check=True, env={**{k: v for k, v in os.environ.items() if not re.search('KEY|TOKEN|SECRET', k)}, 'HIB_W': w})
    p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames,r_frame_rate:format=duration,size', '-of', 'json', mp4], capture_output=True, text=True).stdout)
    v = [s for s in p['streams'] if s['codec_type'] == 'video'][0]; n = int(v['nb_frames']); size = int(p['format']['size'])
    if (v['width'], v['height'], v['r_frame_rate']) != (1080, 1920, '30/1'): die('not 1080x1920 at 30 fps')
    if len(p['streams']) != 2: die('no sound')
    if n != int(m['frames']) or not 300 <= n <= 900: die(f'{n} frames, expected {m["frames"]} (300-900 allowed)')
    if size > 95_000_000: die('over 95 MB')
    l = subprocess.run(['ffmpeg', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', l)[-1]); peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', l)[-1])
    if not -17 <= lufs <= -12 or peak > -.5: die(f'loudness {lufs} LUFS, peak {peak}')
    same = None
    if not px:
        h = hashlib.sha256()
        with open(os.path.join(w, ep, 'v.rgb'), 'rb') as f:
            for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
        same = h.hexdigest() == m['rgb_sha']
    at = slot(dt.datetime.now(KST)).isoformat()
    sheet = os.path.join('/tmp', f'hib_{ep}.jpg'); subprocess.run(['bash', os.path.join(st, 'build.sh'), ep, 'peek', sheet, ','.join(str(int(i * (n - 1) / 23)) for i in range(24)), '8', '.5'], check=True, env={**os.environ, 'HIB_W': w})
    print(json.dumps({'episode': ep, 'frames': n, 'MB': round(size / 1e6, 1), 'lufs': lufs, 'same_picture_as_maker': same, 'slot': at, 'sheet': sheet, 'title': m['title']}, ensure_ascii=False))
    if check: return
    d = os.path.join(HB, ep); os.makedirs(d); shutil.copy(mp4, os.path.join(d, ep[3:] + '.mp4')); e = os.path.join(HB, 'studio', 'episodes', ep); os.makedirs(e)
    for x in have_f - {'meta.json'}: shutil.copy(os.path.join(tmp, ep, x), e)
    json.dump({'video': ep[3:] + '.mp4', 'yt_title': m['title'], 'yt_description': m['text'], 'ig_caption': m['text'], 'yt_at': at, 'ig_at': at, 'muse': m['muse'], 'sources': m['sources']}, open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    g = os.path.join(HB, 'GUIDE.md'); s = open(g, encoding='utf-8').read(); rows = list(re.finditer(r'^\| \d+ \|.*$', s, re.M)); s = s[:rows[-1].end()] + f'\n| {num} | {ep} | {at[:10]} 06:00 | {m["muse"]} |' + s[rows[-1].end():]
    for x in m.get('lessons', [])[:2]:
        x = re.sub(r'\s+', ' ', str(x))[:160]; k = s.index('\n## 사실과 안전'); s = s[:k].rstrip('\n') + f'\n- ({num}편) {x}\n' + s[k:]
    open(g, 'w', encoding='utf-8').write(s)


if __name__ == '__main__': main()
