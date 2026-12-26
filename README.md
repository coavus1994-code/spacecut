# The Space Cut — auto-poster

`queue/<YYYY-MM-DD>/video.mp4` + `meta.json` → posted daily by GitHub Actions:
- 06:00 KST on the queue day: Instagram Reel (official Instagram API) and YouTube Short together (4 pm US-East)
- YouTube uses its own schedule: the file is uploaded about 17:17 KST the day before. Buffer is the fallback after 19:00 KST

Secrets: `IG_TOKEN`, `BUFFER_KEY`. Manual run: Actions → daily-post → Run workflow.

## YouTube Analytics (optional)
`uploader/stats.py` also pulls per-video watch time, avg view %, retention curve, traffic sources and subs gained
into `stats/*.json` → `youtube_analytics` when these repo secrets exist:
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` (scopes: `yt-analytics.readonly`, `youtube.readonly`).
Without them it records `{"skipped": ...}` and the rest of the snapshot is unchanged. Analytics data lags ~1–3 days.
