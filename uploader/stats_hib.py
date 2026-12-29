"""How It Bites daily numbers -> howitbites/stats/<date>.json and latest.json (YouTube public feed + Buffer post status)."""
import datetime as dt, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stats
stats.YT_CHANNEL = 'UCadEPrBVpo3P-ocgG_m-cyQ'
KST = dt.timezone(dt.timedelta(hours=9)); HB = os.path.join(stats.ROOT, 'howitbites'); out = {'taken_at': dt.datetime.now(KST).isoformat(timespec='minutes')}
try: out['youtube'] = stats.youtube()
except Exception as e: out['youtube_error'] = str(e)[:200]
if os.environ.get('BUFFER_KEY'):
    from post import gql
    out['posts'] = {}
    for p in sorted(glob.glob(os.path.join(HB, '[0-9]*', 'done.json')))[-6:]:
        r = out['posts'][os.path.basename(os.path.dirname(p))] = {}
        for k, i in json.load(open(p)).items():
            if str(i).startswith('youtube:'):   # scheduled in YouTube Studio, not through Buffer: public yet?
                import requests
                v = i.split(':', 1)[1]; due = dt.datetime.fromisoformat(json.load(open(os.path.join(os.path.dirname(p), 'meta.json'), encoding='utf-8'))['yt_at'])
                code = requests.get('https://www.youtube.com/oembed', params={'url': f'https://www.youtube.com/watch?v={v}', 'format': 'json'}, timeout=30).status_code
                r[k] = {'id': v, 'status': 'sent' if code == 200 else 'scheduled' if dt.datetime.now(KST) < due + dt.timedelta(minutes=10) else 'error', 'dueAt': due.isoformat(), 'via': 'YouTube Studio', 'http': code}; continue
            for q in ('id status dueAt sentAt externalLink error { message }', 'id status dueAt sentAt externalLink', 'id status dueAt'):
                try: r[k] = gql('query($id: PostId!){ post(input:{id:$id}){ %s } }' % q, {'id': i})['post']; break
                except Exception as e: r[k] = {'query_error': str(e)[:160]}
os.makedirs(os.path.join(HB, 'stats'), exist_ok=True)
for n in (dt.datetime.now(KST).strftime('%Y-%m-%d'), 'latest'): json.dump(out, open(os.path.join(HB, 'stats', n + '.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:3000])
