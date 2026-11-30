# The Space Cut — auto-poster

`queue/<YYYY-MM-DD>/video.mp4` + `meta.json` → posted daily by GitHub Actions:
- 20:00 KST Instagram Reel (official Instagram API)
- 21:00 KST YouTube Short (via Buffer API)

Secrets: `IG_TOKEN`, `BUFFER_KEY`. Manual run: Actions → daily-post → Run workflow.
