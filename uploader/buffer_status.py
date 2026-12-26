"""Print the status of Buffer posts recorded in queue/*/done.json (yt ids). Read-only."""
import datetime as dt, json, os, glob, sys
import requests
sys.path.insert(0, os.path.dirname(__file__))
from post import gql, yt_due

ids = []
for p in sorted(glob.glob(os.path.join(os.path.dirname(__file__), '..', 'queue', '*', 'done.json')))[-6:]:
    d = json.load(open(p))
    if d.get('yt') and len(str(d['yt'])) > 10:
        ids.append((p.split('/')[-2], d['yt']))

QUERIES = [
    'query($id: PostId!){ post(input:{id:$id}){ id status dueAt sentAt error { message } externalLink } }',
    'query($id: PostId!){ post(input:{id:$id}){ id status dueAt sentAt externalLink } }',
    'query($id: PostId!){ post(input:{id:$id}){ id status dueAt } }',
]
for day, pid in ids:
    if str(pid).startswith('youtube:'):   # scheduled directly on YouTube: public yet?
        vid = pid.split(':', 1)[1]
        meta = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'queue', day, 'meta.json'), encoding='utf-8'))
        due = yt_due(dt.date.fromisoformat(day), meta.get('yt_time', '06:00'))
        code = requests.get('https://www.youtube.com/oembed', params={'url': f'https://www.youtube.com/watch?v={vid}', 'format': 'json'}, timeout=30).status_code
        st = 'sent' if code == 200 else 'scheduled' if dt.datetime.now(due.tzinfo) < due + dt.timedelta(minutes=10) else 'error'
        print(day, json.dumps({'id': vid, 'status': st, 'dueAt': due.isoformat(), 'via': 'YouTube schedule', 'http': code}), flush=True); continue
    for q in QUERIES:
        try:
            print(day, json.dumps(gql(q, {'id': pid})['post']), flush=True); break
        except Exception as e:
            print(day, 'query failed:', str(e)[:300], flush=True)
