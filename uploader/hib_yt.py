"""How It Bites: YouTube goes out through YouTube Studio's own schedule (PC Chrome), not through Buffer.

python3 uploader/hib_yt.py pending                      list episodes without a YouTube schedule (JSON lines; title, text, time, js)
python3 uploader/hib_yt.py record <slug> <id> <time>    write done.json {"yt": "youtube:<id>"} and yt_at (time: 2027-01-02T06:00:00+09:00)
"""
import datetime as dt, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HB = os.path.join(ROOT, 'howitbites'); KST = dt.timezone(dt.timedelta(hours=9))
RAW = 'https://raw.githubusercontent.com/coavus1994-code/spacecut/main/howitbites'


def load(p): return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def save(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def episodes():
    for p in sorted(glob.glob(os.path.join(HB, '[0-9]*', 'meta.json'))):
        d = os.path.dirname(p); yield os.path.basename(d), load(p), load(os.path.join(d, 'done.json'))


def pending():
    now = dt.datetime.now(KST); eps = list(episodes()); taken = {dt.datetime.fromisoformat(m['yt_at']).astimezone(KST).date() for s, m, d in eps if d.get('yt')}
    for s, m, d in eps:
        if d.get('yt'): continue
        at = dt.datetime.fromisoformat(m['yt_at']).astimezone(KST); late = at < now + dt.timedelta(hours=1)
        while at < now + dt.timedelta(hours=1) or (late and at.date() in taken): at += dt.timedelta(days=1)
        taken.add(at.date()); f = m['video']
        up = ("await (async()=>{const b=await (await fetch(%s)).blob();const i=document.querySelector('ytcp-uploads-dialog input[type=file]')||document.querySelector('input[type=file]');"
              "if(!i)return 'no input';const d=new DataTransfer();d.items.add(new File([b],%s,{type:'video/mp4'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}));return b.size+' set'})()") % (json.dumps(f'{RAW}/{s}/{f}'), json.dumps(f))
        tx = ("(()=>{const B=[...document.querySelectorAll('ytcp-uploads-dialog #textbox')];const put=(e,t)=>{e.focus();const s=getSelection(),r=document.createRange();r.selectNodeContents(e);s.removeAllRanges();s.addRange(r);"
              "document.execCommand('insertText',false,t)};put(B[0],%s);put(B[1],%s);return B.map(e=>e.innerText).join(' | ')})()") % (json.dumps(m['yt_title']), json.dumps(m['yt_description']))
        print(json.dumps({'slug': s, 'title': m['yt_title'], 'text': m['yt_description'], 'at': at.isoformat(), 'moved': late, 'bytes': os.path.getsize(os.path.join(HB, s, f)) if os.path.exists(os.path.join(HB, s, f)) else None, 'js_upload': up, 'js_text': tx}, ensure_ascii=False))


def record(slug, vid, at):
    if not re.fullmatch(r'\d\d-[a-z0-9-]{3,40}', slug) or not os.path.isdir(os.path.join(HB, slug)): sys.exit('REFUSED: unknown episode')
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid): sys.exit('REFUSED: not a YouTube id')
    t = dt.datetime.fromisoformat(at)
    if t.tzinfo is None or t.astimezone(KST).strftime('%H:%M') != '06:00': sys.exit('REFUSED: time must be 06:00 KST with a zone')
    dp, mp = os.path.join(HB, slug, 'done.json'), os.path.join(HB, slug, 'meta.json'); d, m = load(dp), load(mp)
    if d.get('yt'): sys.exit(f'already recorded: {d["yt"]}')
    if any(o.get('yt') == 'youtube:' + vid for _, _, o in episodes()): sys.exit('REFUSED: id belongs to another episode')
    d['yt'] = 'youtube:' + vid; m['yt_at'] = t.astimezone(KST).isoformat(); save(dp, d); save(mp, m); print('recorded', slug, d['yt'], m['yt_at'])


if __name__ == '__main__':
    if sys.argv[1:] == ['pending']: pending()
    elif len(sys.argv) == 5 and sys.argv[1] == 'record': record(*sys.argv[2:])
    else: sys.exit(__doc__)
