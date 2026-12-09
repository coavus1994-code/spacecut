"""Daily stats snapshot for The Space Cut -> stats/<YYYY-MM-DD>.json and stats/latest.json

YouTube: public RSS feed (views, likes) — no key needed.
YouTube Analytics (optional, needs YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN):
  per-video watch time, avg view %, retention curve, traffic sources, subs gained.
  Note: Analytics data lags ~1-3 days behind the RSS counts.
Instagram: official API (likes, comments, + reel insights when the token allows).
"""
import datetime as dt, json, os, re, xml.etree.ElementTree as ET
import requests

KST = dt.timezone(dt.timedelta(hours=9))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YT_CHANNEL = 'UCfTcsgpm_wo-op9tyklblYA'
IG_USER_ID = os.environ.get('IG_USER_ID') or '17841471851486149'


def youtube():
    r = requests.get(f'https://www.youtube.com/feeds/videos.xml?channel_id={YT_CHANNEL}', timeout=30)
    r.raise_for_status()
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015',
          'media': 'http://search.yahoo.com/mrss/'}
    root = ET.fromstring(r.content)
    out = []
    for e in root.findall('a:entry', ns):
        g = e.find('media:group', ns)
        comm = g.find('media:community', ns)
        st = comm.find('media:statistics', ns) if comm is not None else None
        rating = comm.find('media:starRating', ns) if comm is not None else None
        out.append({
            'id': e.find('yt:videoId', ns).text,
            'title': e.find('a:title', ns).text,
            'published': e.find('a:published', ns).text,
            'views': int(st.get('views')) if st is not None else None,
            'likes': int(rating.get('count')) if rating is not None else None,
        })
    return out


YT_SCOPES_NOTE = 'scopes: yt-analytics.readonly + youtube.readonly'
YT_VIDEO_METRICS = [
    'views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost',
    'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost',
]


def yt_token():
    r = requests.post('https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET'],
        'refresh_token': os.environ['YT_REFRESH_TOKEN'], 'grant_type': 'refresh_token'}, timeout=30)
    j = r.json()
    if 'access_token' not in j:
        raise RuntimeError(f'token refresh failed: {json.dumps(j)[:200]}')
    return j['access_token']


def yt_call(tok, url, **params):
    r = requests.get(url, params=params, headers={'Authorization': f'Bearer {tok}'}, timeout=30)
    j = r.json()
    if r.status_code >= 400:
        raise RuntimeError(json.dumps(j.get('error', j))[:300])
    return j


def yt_rows(j):
    cols = [c['name'] for c in j.get('columnHeaders', [])]
    return [dict(zip(cols, row)) for row in j.get('rows', []) or []]


def youtube_analytics(rss_videos):
    if not all(os.environ.get(k) for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')):
        return {'skipped': 'YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN secrets not set'}
    tok = yt_token()
    DATA = 'https://www.googleapis.com/youtube/v3'
    RPT = 'https://youtubeanalytics.googleapis.com/v2/reports'
    today = dt.datetime.now(KST).date().isoformat()
    out = {'end_date': today}

    try:
        ch = yt_call(tok, f'{DATA}/channels', part='statistics,snippet', mine='true')['items'][0]
        out['channel'] = {'id': ch['id'], 'title': ch['snippet']['title'], **{k: int(v) for k, v in ch['statistics'].items() if str(v).isdigit()}}
    except Exception as e:
        out['channel'] = {'error': str(e)}

    ids = [v['id'] for v in rss_videos] if isinstance(rss_videos, list) else []
    durations = {}
    if ids:
        try:
            for it in yt_call(tok, f'{DATA}/videos', part='contentDetails,statistics', id=','.join(ids[:50]))['items']:
                durations[it['id']] = it['contentDetails']['duration']
        except Exception as e:
            out['videos_error'] = str(e)

    per = {}
    for metrics in YT_VIDEO_METRICS:
        try:
            j = yt_call(tok, RPT, ids='channel==MINE', startDate='2020-01-01', endDate=today,
                        metrics=metrics, dimensions='video', sort='-views', maxResults=50)
            for row in yt_rows(j):
                per[row.pop('video')] = row
            out.pop('per_video_error', None)
            break
        except Exception as e:
            out['per_video_error'] = str(e)

    titles = {v['id']: v for v in rss_videos} if isinstance(rss_videos, list) else {}
    videos = []
    for vid in (ids or list(per)):
        item = {'id': vid, 'title': titles.get(vid, {}).get('title'), 'published': titles.get(vid, {}).get('published'),
                'duration': durations.get(vid), **per.get(vid, {})}
        try:
            j = yt_call(tok, RPT, ids='channel==MINE', startDate='2020-01-01', endDate=today, metrics='views',
                        dimensions='insightTrafficSourceType', filters=f'video=={vid}', sort='-views')
            item['traffic_sources'] = {r['insightTrafficSourceType']: r['views'] for r in yt_rows(j)}
        except Exception as e:
            item['traffic_sources_error'] = str(e)[:160]
        try:
            j = yt_call(tok, RPT, ids='channel==MINE', startDate='2020-01-01', endDate=today,
                        metrics='audienceWatchRatio,relativeRetentionPerformance',
                        dimensions='elapsedVideoTimeRatio', filters=f'video=={vid}')
            rows = yt_rows(j)
            # keep every 5th point (0.05 steps) to stay compact; ratio > 1 at the end = rewatches/loops
            item['retention'] = [[round(r['elapsedVideoTimeRatio'], 2), round(r['audienceWatchRatio'], 3),
                                  round(r.get('relativeRetentionPerformance') or 0, 3)] for r in rows[::5]]
        except Exception as e:
            item['retention_error'] = str(e)[:160]
        videos.append(item)
    out['videos'] = videos

    try:
        j = yt_call(tok, RPT, ids='channel==MINE', startDate='2020-01-01', endDate=today,
                    metrics='views,estimatedMinutesWatched,subscribersGained', dimensions='day', sort='day')
        out['daily'] = yt_rows(j)[-30:]
    except Exception as e:
        out['daily_error'] = str(e)
    return out


def ig_get(path, **params):
    tok = os.environ['IG_TOKEN']
    host = 'https://graph.facebook.com/v25.0' if tok.startswith('EAA') else 'https://graph.instagram.com/v25.0'
    r = requests.get(f'{host}/{path}', params={'access_token': tok, **params}, timeout=30)
    j = r.json()
    if r.status_code >= 400:
        raise RuntimeError(json.dumps(j)[:300])
    return j


def ig_token_info():
    tok = os.environ.get('IG_TOKEN', '')
    info = {'kind': 'facebook(EAA)' if tok.startswith('EAA') else 'instagram(IGAA)' if tok.startswith('IG') else 'unknown'}
    try:
        if tok.startswith('EAA'):
            perms = ig_get('me/permissions').get('data', [])
            info['granted'] = sorted(p['permission'] for p in perms if p.get('status') == 'granted')
    except Exception as e:
        info['error'] = str(e)[:160]
    return info


def instagram():
    acct = {}
    try:
        acct = ig_get(IG_USER_ID, fields='username,followers_count,media_count')
    except Exception as e:
        acct = {'error': str(e)}
    media = []
    try:
        lst = ig_get(f'{IG_USER_ID}/media', fields='id,caption,timestamp,like_count,comments_count,media_product_type,permalink', limit=25)
        for m in lst.get('data', []):
            item = {k: m.get(k) for k in ('id', 'timestamp', 'like_count', 'comments_count', 'media_product_type', 'permalink')}
            item['caption'] = (m.get('caption') or '').split('\n')[0][:90]
            for metrics in ('views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time',
                            'reach,saved,shares,total_interactions', 'reach'):
                try:
                    ins = ig_get(f'{m["id"]}/insights', metric=metrics)
                    for d in ins.get('data', []):
                        v = d.get('values', [{}])[0].get('value', d.get('total_value', {}).get('value'))
                        item[d['name']] = v
                    break
                except Exception as e:
                    item['insights_error'] = str(e)[:160]
            media.append(item)
    except Exception as e:
        media = [{'error': str(e)}]
    return {'account': acct, 'token': ig_token_info(), 'media': media}


def main():
    now = dt.datetime.now(KST)
    snap = {'taken_at': now.isoformat(timespec='minutes')}
    try:
        snap['youtube'] = youtube()
    except Exception as e:
        snap['youtube'] = {'error': str(e)}
    try:
        snap['youtube_analytics'] = youtube_analytics(snap['youtube'])
    except Exception as e:
        snap['youtube_analytics'] = {'error': str(e)}
    snap['instagram'] = instagram()
    os.makedirs(os.path.join(ROOT, 'stats'), exist_ok=True)
    for name in (now.date().isoformat(), 'latest'):
        json.dump(snap, open(os.path.join(ROOT, 'stats', f'{name}.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(snap, ensure_ascii=False)[:3000])


if __name__ == '__main__':
    main()
