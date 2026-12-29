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

## 12/30 자정 정지 챌린지에서 배운 것
- 2026-12-30 인스타는 사용자가 직접 올린다(자동 게시 제외). 인스타 파일럿 릴스는 API가 "팔로워 부족"으로 거절(@thespacecut 팔로워 1명, 기준 200명). 기준을 넘으면 meta.json 에 `"ig_trial": "MANUAL"` 을 넣으면 된다.
- 사용자가 싫어한 것: 장난감 같은 3D 코스모(우주복), 전구 간판, 점수판 상자, 보라·분홍 색감. 좋아한 것: 진짜 같은 달과 유리, 털 고양이(산타 모자), 트리·눈·꽃가루 같은 연말 분위기, 딱 한 프레임만 바뀌는 정답(2026→2027→박살).
- 화면 문구는 구간마다 하나씩: 찾았나요 → 다시 도전 → 공유 / 성공 프레임은 댓글.
- 소스: `studio/midnight3d/` (gx.py 장면, gl_geo.py 유리 파편, gcomp.py 글자, gsnd.py 소리).

## 우주 실사형(목성 낙하) 제작법
- `studio/jupiter/`: 구름·대기를 GLSL로 직접 계산(레이마칭)해 사용자 PC(RX 6600)의 백그라운드 블렌더 `gpu` 모듈로 돌린다. 풀 HD 16샘플이 프레임당 1~2초(8초 영상 약 4분).
- 순서: noise.py·swirl.py(무늬 데이터) → path.py(카메라) → mkuni.py → PC 작업 `jup_job` → jcomp.py(글자) + vo.py·jsnd.py(소리).
- 사용자가 원하는 기준 영상: 캐릭터 없이, 끊기지 않는 카메라 한 번, 실사 같은 우주, 적은 글자.
- 전체판(48.6초): `deep.glsl` 이 빛 아래 구간(탐사선 압괴 → 액체 수소 → 금속 수소 → 핵). 1,458프레임 렌더링 약 17분. 내레이션은 asr.py 로 받아쓰기 검사.
- 사용자 평가: 8초 시범판에 "오 지린다", 길이는 30초를 넘어도 된다고 함(2026-12-30).
