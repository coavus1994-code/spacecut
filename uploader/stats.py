"""Daily stats snapshot for The Space Cut -> stats/<YYYY-MM-DD>.json and stats/latest.json

YouTube: public RSS feed (views, likes) — no key needed.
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


def ig_get(path, **params):
    tok = os.environ['IG_TOKEN']
    host = 'https://graph.facebook.com/v25.0' if tok.startswith('EAA') else 'https://graph.instagram.com/v25.0'
    r = requests.get(f'{host}/{path}', params={'access_token': tok, **params}, timeout=30)
    j = r.json()
    if r.status_code >= 400:
        raise RuntimeError(json.dumps(j)[:300])
    return j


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
    return {'account': acct, 'media': media}


def main():
    now = dt.datetime.now(KST)
    snap = {'taken_at': now.isoformat(timespec='minutes')}
    try:
        snap['youtube'] = youtube()
    except Exception as e:
        snap['youtube'] = {'error': str(e)}
    snap['instagram'] = instagram()
    os.makedirs(os.path.join(ROOT, 'stats'), exist_ok=True)
    for name in (now.date().isoformat(), 'latest'):
        json.dump(snap, open(os.path.join(ROOT, 'stats', f'{name}.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(snap, ensure_ascii=False)[:3000])


if __name__ == '__main__':
    main()
