# The Space Cut 스튜디오

쇼츠 제작 도구입니다. 장면 스크립트 하나로 영상(1080×1920, 30fps, 15초)과 사운드를 만들고 검수 시트까지 뽑아 줍니다.

## 빠른 사용법

```bash
pip install -r studio/requirements.txt      # + ffmpeg

python studio/make.py moonfall --stills 0.5,4,9.3   # 렌더 전 검수: 원하는 순간만 still로 확인
python studio/make.py moonfall                      # 최종: 오디오 + 영상 + 합치기 + 검수 시트
```

결과는 `studio/out/`에 저장되며 git에는 올라가지 않습니다.
- `<scene>.mp4`: 업로드할 영상
- `<scene>_sheet.png`: 0.5초 간격 콘택트 시트 (글자 겹침이나 잘림 확인용)
- `<scene>_loop.png`: 마지막 프레임(왼쪽)과 첫 프레임(오른쪽) 비교 (루프 확인용)

## 구성

| 파일 | 역할 |
|---|---|
| `flatkit.py` | 공용 키트: 팔레트, 이징, 폰트·텍스트, 별 배경, 2줄 훅(단어별 등장 후 헤더로 도킹), 슬롯머신 카운터(오도미터 방식), 단위 플립, 알약형 배지(pill), 자막+아이콘, 행성(달·지구), 병렬 렌더 드라이버, 사운드 도구(패드·쿵·종·휘익·되감기 등) |
| `scenes/moonfall.py` | What if the Moon fell to Earth? (12/5 YT) |
| `scenes/voyager.py` | You send "HI" to Voyager 1 (12/6 YT) |
| `scenes/nospin.py` | What if Earth stopped spinning? (12/7 YT) |
| `scenes/jupiter2.py` | What if you jumped into Jupiter? (12/8 YT). 장면 6개 + 단면도 YOU 핀, story-time 되감기 |
| `scenes/cliff2.py` | Tallest cliff in the solar system, Miranda (12/9 YT). 넓은 오프닝 → 추적 카메라, 고도 눈금, 지구 비교물 |
| `scenes/weigh.py` | What would you weigh on the Sun? (12/10 YT). 체중계 들고 행성 점프(지구→달→토성→목성→태양→중성자별→지구), 착지 후 행성별 연기, 되감기 없는 펀치라인 루프 |
| `scenes/speed.py` | How fast are you moving right now? (12/11 YT). 지구 위 우주인 → 공전 → 은하 → 은하군 4단 줌아웃(로그 줌 연결), 속도 카운터 + '재생 후 이동 거리' 타이머, 워프 후 처음 구도로 돌아오는 펀치라인 루프(되감기 없음) |
| `scenes/pause_eclipse.py` | Pause at TOTAL ECLIPSE (12/15 YT·IG). 정지 챌린지 #3: 달=태양 같은 크기, 100.0%는 단 1프레임(코로나·홍염), 일식 안경 쓴 Cosmo, 달은 오른쪽→왼쪽, 2.2초 루프×2 |
| `scenes/pause_goldi.py` | Pause at Exactly 15°C (12/19 YT·IG). 정지 챌린지 #6 v4(Muse 40/40): 떠돌이 행성이 지구를 태양에서 끌고 가고, 멈추는 순간 Cosmo가 닻을 쏨. 75°C→-28°C 프레임당 1°C, 15°C는 60프레임 단 1장(오로라·꽃·금색 닻 체인·점프), 매 프레임 "N° OFF · N×33 ms EARLY/LATE" 점수, 늦으면 얼음 큐브+어둠으로 끌려감 |
| `scenes/pause_crush.py` | Pause at Exactly 9 mm (12/20 YT·IG). 정지 챌린지 #7 + 크기 비교: Cosmo의 유압 프레스가 지구를 69 mm→9 mm(슈바르츠실트 반지름 8.87 mm)로 프레임당 1 mm씩 짓누르고, 같은 축척의 야구공·골프공·구슬이 선반에 등장. 9 mm는 60프레임 단 1장(블랙홀 탄생+금색 봉인), 늦으면 블랙홀이 실험실과 Cosmo를 삼키고 BURP하며 장화만 뱉음. 매 프레임 "N mm OFF · N×33 ms EARLY/LATE", 하단 중앙 게이지 바(정중앙 = 성공 프레임) |
| `scenes/quiz_moons.py` | How Many Moons to Get Home? (12/20 YT·IG). 퀴즈+정지 #8(포맷 피로 실험: 제목이 'PAUSE AT EXACTLY'가 아닌 퀴즈 질문): 달에 고립된 Cosmo가 달 복사기로 달을 프레임당 1개씩 쌓아(48→151) 지구로 가는 탑을 만듦. 108개(평균 거리 표면~표면 376,291 km ÷ 3,474.8 km = 108.3)는 60프레임 단 1장(금색 탑·지구 초록빛+오로라·Cosmo 점프). 같은 축척(지구 = 달 3.67개) + 왼쪽 축척 미니맵. 매 프레임 "N MOONS OFF · N×33 ms EARLY/LATE", 게이지 중앙 라벨은 정답 대신 EARTH, 늦으면 탑이 지구를 밀어내고 무너져 SPLAT으로 Cosmo가 깔림(꼬리만) |
| `scenes/pause_pump.py` + `scenes/pause_pump_ig.py` | Pause When Earth = Jupiter (12/21 YT·IG). 정지 챌린지 #9 + 크기 비교(9 mm의 반대 = 팽창): Cosmo가 자전거 펌프로 지구를 부풀려 반지름 18,000→70,000 km(프레임당 1,000 km), 같은 축척 고리(해왕성·토성·목성, NASA 평균 반지름)와 실제 지구 6,371 km 기준점. 70,000 km(목성 69,911 km 반올림)는 단 1장(52f, 금색 목성 고리·반투명 목성 띠+대적점·오로라·금색 호스·Cosmo 점프). 매 프레임 "N,000 km OFF · N×33 ms", 늦으면 POP → 조각·풀린 풍선 Cosmo·지구 껍질 모자. `_ig`는 인스타 전용 7.5초판(34,000 km 시작, 36f 성공, 미니 지구 반복 POP, 게이지 비대칭 축) |
| `scenes/pause_bath.py` + `scenes/pause_bath_ig.py` | Pause When Saturn Floats (12/22 YT·IG). 정지 챌린지 #10 + 밀도: Cosmo가 거대 욕조에 토성(평균 밀도 0.687 g/cm³, NASA NSSDC) 목욕물을 받음. 물 깊이 = 토성 높이의 11%→ 프레임당 1%(고해상도로 그려 3px씩 상승), 구가 68.7% 잠기는 깊이 62.7% → 63%는 단 1장(52f: 금/보라 방사광·금색 물·굵은 금색 수면선·토성 점프+물보라·고리 위 고무 오리·Cosmo 점프). 매 프레임 "N% OFF · N×33 ms", 늦으면 71%에서 넘쳐 SPLOOSH → 욕실 홍수·어두워짐·토성 둥둥·Cosmo 헬멧 어항(물고기 늘어남·BLUB!). `_ig`는 인스타 전용 7.5초판(27% 시작, 36f 성공, 1.4초 되감기) |
| `scenes/pause_light.py` + `scenes/pause_light_ig.py` | Can You Outpause Light? (12/23 YT·IG). 질문형 제목 + 정지 #11(실시간 광속, 크리스마스): 산타 모자 Cosmo가 달의 트리로 레이저를 쏘고 빛이 실제 속도로 날아감. 1프레임 = 9,993 km ≈ 10,000 km, 지구~달 표면 사이 376,292 km(NASA NSSDC)는 1.255초 → 발사 후 38번째 프레임(52f, 1.27초)이 단 1장의 MOON LIT!(금색 달+전구 줄+트리 별+방사광+불꽃). 매 프레임 "N0,000 km OFF · N FRAMES · N×33 ms", 위쪽 실제 축척 띠(APOLLO 11: 3 DAYS / LIGHT: 1.3 SEC). 늦으면 달이 치즈로 녹아 마을과 Cosmo를 덮음(FONDUE!). `_ig`는 인스타 전용 7.5초판(발사 순간 시작, 38f 성공, 쥐들이 달을 갉아먹음 NOM!) |
| `scenes/pause_tilt.py` + `scenes/pause_tilt_ig.py` | Pause When Earth Tilts 23° (12/24 YT·IG). 정지 #12 + 행성 기울기 비교(크리스마스 이브): 라운드 시작에 소행성이 지구를 들이받아(BONK!·섬광·분화구) 75°로 눕히고, 달 위 Cosmo가 큰 윈치 크랭크를 돌려 밧줄(노란 당김 화살표)로 북극을 당겨 일으킴. 부제가 KNOCKED OVER → WINCHES IT BACK으로 바뀜. 프레임당 1°, 23°(실제 23.44°, NASA NSSDC)는 단 1장(52f: 보라/금 방사광·북반구 흰 눈·리스+금색 리본·굵은 금색 축과 밧줄·눈사람 1.5배·Cosmo 점프·WINTER SAVED). 위쪽 비교 줄 JUPITER 3°/EARTH 23°/MARS 25°/URANUS 98°, 23° 금색 점선 목표선. 매 프레임 "N° OFF · N×33 ms", 늦으면 크랭크가 Cosmo를 돌리고(WHEEE!) 0°에서 NO SEASONS!, 반대로 넘어가 '−N° · WRONG WAY · TOWARD SUN'·SUMMER CHRISTMAS?!·눈사람 웅덩이·하늘 주황. `_ig`는 인스타 전용 7.5초판(59° 시작, 36f 성공, 지구가 옆으로 누울 때까지 계속 넘어감) |
| `scenes/pause_snow.py` + `scenes/pause_snow_ig.py` | Pause When Snowball = Moon (12/25 YT·IG). 정지 #13 + 크기 비교(크리스마스): Cosmo가 우주 눈덩이를 밀어 반지름 437 km→(프레임당 25 km), 오른쪽 실제 달 위·아래 금색 점선. 1,737 km(달 평균 반지름, NASA NSSDC)는 단 1장(52f: 보라/금 방사광·눈사람 얼굴·빨간 리본·굵은 금색 선·금빛 달·Cosmo 점프·MOON-SIZED!). 위 비교 줄 PLUTO 1,188/MOON 1,737/MERCURY 2,440 km. 매 프레임 "N OFF · N×33 ms · 25N KM", 늦으면 Cosmo가 공에 붙어 끌려가고(WHEEE!, 배너 아래에서만) 공이 달을 삼킴(MOON GONE!)·BIGGER THAN MERCURY!, 배너 'WHO'D SNOWBALL THE MOON'. 인스타판 837 km 시작·36f 성공·7.5초. Muse 40/40·IG 9/10 |
| `scenes/pause_roche.py` + `scenes/pause_roche_ig.py` | Pause Before the Moon Breaks (12/29 YT·IG, 12/26에서 옮김). 정지 #14 + 로슈 한계: 지구 위 Cosmo가 낚싯대+빨간 릴(크랭크 회전)로 달을 끌어당김(노란 당김 화살표), 지구 중심 금색 점선 원 = BREAK LINE. 지구–달 중심 거리 70,000 km→프레임당 1,000 km, 달이 커지고 조석으로 길쭉해짐. 18,000 km(유체 로슈 한계 근사, 강체 약 9,500 km)는 단 1장(52f: 보라/금 방사광·금빛 웃는 달·굵은 금색 줄과 원·Cosmo 점프·색종이·MOON SAVED!). 위 정보 줄 TODAY 384,400/BREAK LINE ≈18,000/EARTH RADIUS 6,371 km. 매 프레임 "N OFF · N×33 ms · N,000 KM", 늦으면 균열→58f SHATTERED!·파편이 원을 따라 고리(EARTH GOT RINGS!)·낚싯대 부러짐·14프레임마다 달 바위가 헬멧에 BONK, 배너 'WHO'D SHATTER THE MOON'. `_ig`는 인스타 전용 7.5초(54,000 km 시작, 36f 성공). |
| `scenes/pause_uranus.py` | What Does Uranus Smell Like? (1/2 YT·IG 동일 4.4초, 132프레임). 정지 '비밀 1프레임' #1: 화면에 물건 하나(천왕성) + 움직임 하나(줄어드는 테두리), 딱 맞는 1프레임에만 답(ROTTEN EGGS). 3번 도전(48·92·126f), 갈수록 빠름. 픽셀 180×320×6. 제목·캡션에 답을 쓰지 않는다 |
| `scenes/pause_split.py`, `scenes/pause_half.py` | 초안만(게시 안 함). 지구 50:50 나눠 먹기 / 블랙홀이 지구 먹기. cat_big(큰 Cosmo 표정)·지구 단면 코드 재사용용 |
| `scenes/astro.py` | 정면 우주인 + 포즈 블렌딩(stand/crouch/leap/spread/selfie/land) |
| `scenes/walk2.py` | How long to WALK to the edge of the universe? (12/4 YT). 미니맵, 세대 교대, 카메라 줌 포함 |
| `scenes/walk.py` | walk2의 기반(타임라인·도로·천체). 단독 사용하지 않음 |
| `scenes/walk2_audio.py` | walk2 전용 사운드 |
| `earth_v4/` | What's Inside Earth? (12/27). 자체 C 레이마처(er.c) 360×640 → 3배 확대 3D 픽셀아트. `prep.py`로 텍스처 준비, `build.sh`로 전체 렌더, `ig.py`가 인스타 9.5초판 |
| `slice_earth/` | 1 Cut vs 1,000,000 Cuts (12/28 YT·IG 동일 37.4초). Blender Cycles 3D. `beats.py` 가속 칼질 박자 → `simr2.py`(10컷 물리) → `scene.py`+`anim.py`+`anim2.py` 연출 → `pcsup.py`/`pcworker.py`로 PC GPU 렌더(멈추면 자동 재시작) → `tl.py`+`comp2.py` 자막·보정, `audio2.py` 소리, `build2.sh` 조립. 텍스처·조각 데이터는 저장소에 없음 |
| `schrodinger_cat/` | This Cat Is Alive AND Dead (12/26 YT·IG 동일 36초). Blender Cycles 3D 코스모(털·유리 헬멧·유령 버전). `sdf.py`·`cosmo_geo.py`·`body_geo.py`·`tex.py`로 모델 준비 → `outside.py`·`inside.py`·`shots.py`를 PC GPU 렌더 대기열(`sup.py`/`render.py`)로 → `film.py` 자막·유령·블러 합성 → `score.py`·`sfx.py`·`mix.py` 소리. `flash.py`는 번쩍임 점검. 모델·텍스처 데이터는 저장소에 없음 |
| `liquid_cat/` | Pause at Exactly 100% Cat (12/31 유튜브 전용 9.0초, 270프레임). 정지 챌린지를 Blender Cycles 3D로. 헬멧·비커·작은 컵 세 단계(100% 구간 4/2/1프레임). `liquid.py`(그릇·액체 고양이·수도꼭지·배경) + `liquid2.py`(단계·연기·유리 파편·`cat_job`) → PC GPU 270장 → `lcomp.py`(글자·금색 성공 화면) + `lsnd.py`(소리) |
| `scenes/pause_sun.py`, `scenes/pause_sun_ig.py` | What Color Is the Sun, REALLY? (1/3). 1프레임 비밀 2편: 푸른 필터 렌즈가 태양을 가로지르고, 정확히 맞는 1프레임에만 태양이 하얗게(IT'S WHITE!). 시도 3번, 매 프레임 `N OFF · N×33 ms EARLY/LATE`. 유튜브 5.8초(173f), 인스타 7.5초(224f, `SUN_IG=1`, 공유 배너 2.7초부터 끝까지) |

## 새 영상 만들기

1. `scenes/moonfall.py`를 복사해서 `scenes/<새이름>.py`로 만듭니다. 가장 단순한 구조의 예시입니다.
2. 다음 항목만 바꿉니다.
   - `KEYS`: (도착 시각, 값) 목록. 카운터가 이 지점들 사이를 굴러가고, 각 지점에서 잠깐 멈춥니다.
   - `fmt_*()`: 값을 화면 숫자와 단위로 바꾸는 함수
   - `draw_scene()`: 메인 장면 (y≈700~1550)
   - `CAPS`: 자막 목록 `(시작, 끝, 제목, 부제, 색, 아이콘)`. 쓸 수 있는 아이콘은 `flatkit.icon()`에 있습니다.
   - `audio()`: 효과음 타이밍
3. `--stills`로 가장 복잡한 순간 6~10장을 확인한 다음 최종 렌더합니다.
4. `queue/<날짜>/`에 `yt_XX.mp4`/`ig_XX.mp4`와 `meta.json`(`yt_video`, `ig_video` 키)을 넣습니다. 인스타는 유튜브보다 하루 늦게 같은 영상을 올리는 패턴입니다.

## 규칙 (채널 스타일)

- 레이아웃: 헤더 y≈108/156, 카운터 기준선 y=470, 단위 540, 설명 586, pill 640, 메인 장면 700~1550, 자막 1660/1724 (인스타 하단 UI 피하기)
- 팔레트: 남색 그라데이션 #0B1030→#1D1446, 민트 #7EF0C8, 골드 #FFD27A, 빨강 #FF4E4E
- 첫 프레임부터 움직임이 있어야 하고, 마지막 0.8초는 첫 장면 구도로 돌아와 루프되게 만듭니다.
- 모든 상태는 시간 t의 함수로 계산합니다. 병렬 렌더(2프로세스)를 쓰기 때문에, 이전 프레임의 상태에 의존하면 안 됩니다.
- 숫자는 계산하거나 검증한 값만 쓰고, 단순화한 가정은 캡션에 밝힙니다.

## 인스타 영상 용량 한도 (2027-01-01)
- 인스타 API 는 영상 비트레이트 25Mbps 까지만 받는다. 넘으면 `rupload 400 ProcessingFailedError` 로 실패하고, 같은 파일로는 몇 번을 다시 해도 실패한다(1/1 Wait for It, 28.4Mbps).
- 큐에 넣기 전에 `ffprobe -v error -select_streams v -show_entries stream=bit_rate -of csv=p=0 파일` 로 재고, 20,000,000 을 넘으면 이렇게 다시 만든다: `ffmpeg -i in.mp4 -c:v libx264 -preset medium -b:v 17M -maxrate 20M -bufsize 20M -profile:v high -pix_fmt yuv420p -c:a aac -b:a 128k -ar 48000 -movflags +faststart out.mp4`
