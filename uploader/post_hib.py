"""How It Bites: schedule one video on YouTube and Instagram through Buffer.

howitbites/<slug>/meta.json: {"video": "...mp4", "yt_title", "yt_description", "ig_caption", "yt_at", "ig_at"}  (times: ISO with +09:00)
Usage: python uploader/post_hib.py <slug> [--dry] [--only yt|ig]     --dry: checks channels and input fields, posts nothing
Writes howitbites/<slug>/done.json, so a second run posts nothing twice.
"""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post import gql, log, CREATE, REPO, BRANCH, ROOT
YT, IG = '6b2f7cee01be4a856c04943b', '6b2f7e1801be4a856c049d01'


def fields(t):
    r = gql('query($n: String!){ __type(name:$n){ inputFields { name type { name kind ofType { name kind ofType { name } } } } enumValues { name } } }', {'n': t})['__type']
    return r and ([f"{f['name']}:{f['type'].get('name') or (f['type'].get('ofType') or {}).get('name')}" for f in r['inputFields'] or []] or [e['name'] for e in r['enumValues'] or []])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('slug'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--only', choices=['yt', 'ig']); ap.add_argument('--move', action='store_true', help='move posts that are already scheduled to the times in meta.json'); a = ap.parse_args()
    d = os.path.join(ROOT, 'howitbites', a.slug)
    if a.dry:
        for i in (YT, IG):
            log('channel', gql('query($i: ChannelId!){ channel(input:{id:$i}){ id name service } }', {'i': i})['channel'])
        for t in ('CreatePostInput', 'PostInputMetaData', 'InstagramPostMetadataInput', 'YoutubePostMetadataInput', 'PostType', 'AssetInput', 'VideoAssetInput'):
            try: log(t, fields(t))
            except Exception as e: log(t, 'introspection failed', str(e)[:160])
        log('mutations', gql('{ __schema { mutationType { fields { name args { name type { name ofType { name } } } } } } }')['__schema']['mutationType']['fields'])
        for t in ('EditPostInput', 'DeletePostInput', 'UpdatePostInput'):
            try: log(t, fields(t))
            except Exception as e: log(t, str(e)[:120])
        return
    m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8')); p = os.path.join(d, 'done.json'); done = json.load(open(p)) if os.path.exists(p) else {}
    url = f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/howitbites/{a.slug}/{m["video"]}'
    for k, ch, text, meta in (('yt', YT, m['yt_description'], {'youtube': {'title': m['yt_title'][:100], 'categoryId': '28', 'privacy': 'public'}}),
                              ('ig', IG, m['ig_caption'], {'instagram': {'type': 'reel', 'shouldShareToFeed': True}})):
        if (k in done) != a.move or (a.only and a.only != k): continue
        if str(done.get(k, '')).startswith('youtube:'): log(k, 'scheduled in YouTube Studio, not in Buffer, left alone'); continue
        due = dt.datetime.fromisoformat(m[k + '_at']).astimezone(dt.timezone.utc)
        if due < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5): sys.exit(f'{k}: time has passed, nothing scheduled')
        if a.move:
            q = gql('query($id: PostId!){ post(input:{id:$id}){ status dueAt } }', {'id': done[k]})['post']
            if q['status'] != 'scheduled': log(k, 'not scheduled any more, left alone', q); continue
            if dt.datetime.fromisoformat(q['dueAt'].replace('Z', '+00:00')) == due: log(k, 'already at', q['dueAt']); continue
        base = {'id': done[k]} if a.move else {'channelId': ch}
        r = gql(CREATE.replace('CreatePostInput', 'EditPostInput').replace('createPost', 'editPost') if a.move else CREATE, {'input': {**base, 'text': text, 'schedulingType': 'automatic', 'mode': 'customScheduled', 'dueAt': due.strftime('%Y-%m-%dT%H:%M:%S.000Z'), 'metadata': meta, 'assets': [{'video': {'url': url}}]}})['editPost' if a.move else 'createPost']
        if 'message' in r: sys.exit(f'{k}: {r["message"]}')
        log(k, r['post'], gql('query($id: PostId!){ post(input:{id:$id}){ status dueAt text assets { __typename } metadata { __typename ... on InstagramPostMetadata { type shouldShareToFeed } } } }', {'id': r['post']['id']})['post'] if a.move else ''); done[k] = r['post']['id']; json.dump(done, open(p, 'w'), indent=1)


main()
