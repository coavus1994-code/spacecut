"""Print the status of Buffer posts recorded in queue/*/done.json (yt ids). Read-only."""
import json, os, glob, sys
sys.path.insert(0, os.path.dirname(__file__))
from post import gql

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
    for q in QUERIES:
        try:
            print(day, json.dumps(gql(q, {'id': pid})['post']), flush=True); break
        except Exception as e:
            print(day, 'query failed:', str(e)[:300], flush=True)
