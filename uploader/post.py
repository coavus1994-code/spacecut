"""The Space Cut daily auto-poster.

queue/<YYYY-MM-DD>/video.mp4 + meta.json  ->  Instagram Reel (official API)  +  YouTube Short (Buffer API)

meta.json:
{
  "ig_caption": "...",
  "ig_comment": "question to post as first comment (optional)",
  "thumb_offset_ms": 900,
  "yt_title": "... #shorts",
  "yt_description": "...",
  "ig_trial": "MANUAL",   # optional: publish as an Instagram trial reel (non-followers only). MANUAL | SS_PERFORMANCE
  "ig_time": "06:00",     # KST, optional. Both platforms go out together on the queue day
  "yt_time": "06:00"      # KST, optional (06:00 KST = 4 pm US-East the day before)
}

Env (GitHub Secrets): IG_TOKEN, BUFFER_KEY.  Optional: BUFFER_YT_CHANNEL.
Usage: python uploader/post.py [--date YYYY-MM-DD] [--only ig|yt] [--dry]
"""
import argparse, datetime as dt, json, os, sys, time
import requests

KST = dt.timezone(dt.timedelta(hours=9))
IG_USER_ID = os.environ.get('IG_USER_ID') or '17841471851486149'   # @thespacecut


def ig_api():
    # IGAA… tokens (Instagram login) -> graph.instagram.com ; EAA… tokens (Facebook/system user) -> graph.facebook.com
    tok = os.environ.get('IG_TOKEN', '')
    return 'https://graph.facebook.com/v25.0' if tok.startswith('EAA') else 'https://graph.instagram.com/v25.0'
RUPLOAD = 'https://rupload.facebook.com/ig-api-upload/v25.0'
BUFFER = 'https://api.buffer.com'
REPO = os.environ.get('GITHUB_REPOSITORY', 'coavus1994-code/spacecut')
BRANCH = os.environ.get('GITHUB_REF_NAME', 'main')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def log(*a):
    print('[post]', *a, flush=True)


# ---------------------------------------------------------------- Instagram
def ig(method, path, **kw):
    tok = os.environ['IG_TOKEN']
    r = requests.request(method, f'{ig_api()}/{path}', params={'access_token': tok, **kw.pop('params', {})}, timeout=60, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f'IG {path}: {r.status_code} {r.text[:500]}')
    return r.json()


def post_instagram(video, meta, dry=False):
    uid = IG_USER_ID
    me = ig('GET', uid, params={'fields': 'username'})
    log('IG account:', me.get('username'), uid)
    trial = {'trial_params': json.dumps({'graduation_strategy': meta['ig_trial']})} if meta.get('ig_trial') else {}
    if dry:
        if trial:                     # an unpublished container shows whether this account may post trial reels
            c = ig('POST', f'{uid}/media', data={'media_type': 'REELS', 'upload_type': 'resumable', 'caption': 'check', **trial})
            log('trial reel check OK, container', c.get('id'), '(not published)')
        return None
    size = os.path.getsize(video)
    c = ig('POST', f'{uid}/media', data={
        'media_type': 'REELS', 'upload_type': 'resumable', **({} if trial else {'share_to_feed': 'true'}),
        'caption': meta['ig_caption'], 'thumb_offset': str(meta.get('thumb_offset_ms', 900)), **trial,
    })
    cid = c['id']
    log('container', cid)
    with open(video, 'rb') as f:
        r = requests.post(f'{RUPLOAD}/{cid}', data=f, timeout=600, headers={
            'Authorization': f'OAuth {os.environ["IG_TOKEN"]}', 'offset': '0', 'file_size': str(size)})
    if r.status_code >= 400:
        raise RuntimeError(f'rupload {r.status_code} {r.text[:500]}')
    for _ in range(60):
        st = ig('GET', cid, params={'fields': 'status_code,status'})
        log('status', st.get('status_code'))
        if st.get('status_code') == 'FINISHED':
            break
        if st.get('status_code') in ('ERROR', 'EXPIRED'):
            raise RuntimeError(f'IG processing failed: {st}')
        time.sleep(10)
    else:
        raise RuntimeError('IG processing timeout')
    pub = ig('POST', f'{uid}/media_publish', data={'creation_id': cid})
    mid = pub['id']
    log('IG published', mid)
    if meta.get('ig_comment'):
        try:
            ig('POST', f'{mid}/comments', data={'message': meta['ig_comment']})
            log('IG comment posted')
        except Exception as e:
            log('IG comment failed (non-fatal):', e)
    return mid


# ---------------------------------------------------------------- Buffer / YouTube
def gql(query, variables=None):
    r = requests.post(BUFFER, json={'query': query, 'variables': variables or {}}, timeout=60,
                      headers={'Authorization': f'Bearer {os.environ["BUFFER_KEY"]}'})
    j = r.json()
    if r.status_code >= 400 or j.get('errors'):
        raise RuntimeError(f'Buffer: {r.status_code} {json.dumps(j)[:800]}')
    return j['data']


SPACECUT_YT = '6b0cfd9a8541f09ecbf00821'   # The Space Cut in Buffer. Pinned: the account may hold other YouTube channels too


def youtube_channel():
    return os.environ.get('BUFFER_YT_CHANNEL') or SPACECUT_YT


CREATE = '''mutation($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id dueAt } }
    ... on MutationError { message }
  }
}'''


def post_youtube(video_url, meta, due_utc, dry=False):
    ch = youtube_channel()
    log('Buffer YT channel', ch)
    base = {
        'channelId': ch,
        'text': meta['yt_description'],
        'schedulingType': 'automatic',
        'mode': 'customScheduled',
        'dueAt': due_utc.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
        'metadata': {'youtube': {'title': meta['yt_title'][:100], 'categoryId': '28', 'privacy': 'public'}},
    }
    # Buffer has documented two asset shapes; try the current one first.
    shapes = [[{'video': {'url': video_url}}], {'videos': [{'url': video_url}]}]
    if dry:
        log('dry YT input', json.dumps({**base, 'assets': shapes[0]})[:400])
        return None
    last = None
    for assets in shapes:
        try:
            res = gql(CREATE, {'input': {**base, 'assets': assets}})['createPost']
        except RuntimeError as e:
            last = e; log('shape failed, trying next:', str(e)[:200]); continue
        if 'message' in res:
            raise RuntimeError(f'Buffer createPost: {res["message"]}')
        log('Buffer post', res['post'])
        return res['post']['id']
    raise last


YT_GAP = dt.timedelta(hours=24, minutes=5)  # Buffer's YouTube limit acts as a rolling 24 h window


def last_yt_time(day):
    """Latest sent (or still scheduled) YouTube time among the previous queue days, from Buffer."""
    q = 'query($id: PostId!){ post(input:{id:$id}){ status dueAt sentAt } }'
    best = None
    for k in range(1, 4):
        p = os.path.join(ROOT, 'queue', (day - dt.timedelta(days=k)).isoformat(), 'done.json')
        if not os.path.exists(p):
            continue
        pid = str(json.load(open(p)).get('yt', ''))
        if len(pid) < 10 or pid.startswith('youtube:'):   # scheduled on YouTube itself, not through Buffer
            continue
        try:
            po = gql(q, {'id': pid})['post']
        except Exception as e:
            log('last_yt_time query failed (ignored):', str(e)[:200]); continue
        st = (po.get('status') or '').lower()
        t = po.get('sentAt') if st == 'sent' else (po.get('dueAt') if st in ('scheduled', 'sending', 'draft') else None)
        if t:
            t = dt.datetime.fromisoformat(t.replace('Z', '+00:00'))
            best = t if best is None or t > best else best
    return best


# ---------------------------------------------------------------- main
MAX_IG_WAIT_MIN = 240  # must stay below the workflow's timeout-minutes


def save_done(path, done, dry):
    if done and not dry:
        json.dump(done, open(path, 'w'), indent=1)


def kst_at(day, hhmm):
    h, m = map(int, hhmm.split(':'))
    return dt.datetime.combine(day, dt.time(h, m), KST)


def yt_due(day, hhmm):
    return kst_at(day, hhmm)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date')
    ap.add_argument('--only', choices=['ig', 'yt'])
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--now', action='store_true', help='do not wait for ig_time')
    a = ap.parse_args()
    now = dt.datetime.now(KST)
    day = dt.date.fromisoformat(a.date) if a.date else now.date()
    if not a.date and now.hour >= 19 and a.only != 'ig' and not a.dry:
        import subprocess
        subprocess.run([sys.executable, os.path.abspath(__file__), '--date', (day + dt.timedelta(days=1)).isoformat(), '--only', 'yt'])
    d = os.path.join(ROOT, 'queue', day.isoformat())
    mpath = os.path.join(d, 'meta.json')
    if not os.path.exists(mpath):
        log('nothing queued for', day); return
    meta = json.load(open(mpath, encoding='utf-8'))
    ig_file, yt_file = meta.get('ig_video', 'video.mp4'), meta.get('yt_video', 'video.mp4')
    video = os.path.join(d, ig_file)
    done_path = os.path.join(d, 'done.json')
    done = json.load(open(done_path)) if os.path.exists(done_path) else {}
    errors = []
    if a.dry:
        try:
            log('Buffer YouTube channel OK:', youtube_channel())
        except Exception as e:
            errors.append(f'Buffer check: {e}'); log(errors[-1])

    # YouTube goes out through YouTube's own schedule (exact time every day): a Claude task uploads the file at
    # about 17:17 KST the day before and writes {"yt": "youtube:<id>"} here. Buffer (free plan: 1 Short per rolling
    # 24 h, so its time drifts) is only the fallback, from 19:00 KST the day before on.
    hold = kst_at(day - dt.timedelta(days=1), '19:00') - dt.datetime.now(KST)
    if a.only != 'ig' and 'yt' not in done and hold > dt.timedelta(0) and not a.dry:
        log('YT: left to the direct YouTube schedule; the Buffer fallback opens at 19:00 KST the day before')
    elif a.only != 'ig' and 'yt' not in done:
        url = f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/queue/{day.isoformat()}/{yt_file}'
        due = yt_due(day, meta.get('yt_time', '06:00')).astimezone(dt.timezone.utc)
        try:
            prev = last_yt_time(day)
        except Exception as e:
            prev = None; log('last_yt_time failed (ignored):', e)
        if prev and due < prev + YT_GAP:
            log(f'YT pushed back to keep 24h after previous post ({prev.isoformat()})')
            due = prev + YT_GAP
        if due < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5):
            due = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=10)
        try:
            pid = post_youtube(url, meta, due, a.dry)
            if pid:
                done['yt'] = pid
                save_done(done_path, done, a.dry)  # save now so a timeout/cancel can't lose it
        except Exception as e:
            errors.append(f'YT: {e}'); log(errors[-1])

    if a.only != 'yt' and 'ig' not in done and not os.path.exists(video):
        log('IG: no Instagram video queued for', day, '(YouTube-only day), skipping')
    elif a.only != 'yt' and 'ig' not in done:
        target = kst_at(day, meta.get('ig_time', '06:00'))
        wait = (target - dt.datetime.now(KST)).total_seconds()
        if wait > MAX_IG_WAIT_MIN * 60 and not a.now and not a.dry:
            # GitHub cron can fire many hours late/early relative to IG time;
            # leave IG to one of the later scheduled runs instead of timing out.
            log(f'IG time is {wait/60:.0f} min away (> {MAX_IG_WAIT_MIN}); leaving IG to a later run')
        else:
            if wait > 0 and not a.now and not a.dry:
                log(f'waiting {wait/60:.1f} min for IG time'); time.sleep(wait)
            try:
                mid = post_instagram(video, meta, a.dry)
                if mid:
                    done['ig'] = mid
                    save_done(done_path, done, a.dry)
            except Exception as e:
                errors.append(f'IG: {e}'); log(errors[-1])
    if errors:
        sys.exit('\n'.join(errors))


if __name__ == '__main__':
    main()
