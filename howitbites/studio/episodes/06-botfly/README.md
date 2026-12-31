# 6편 말파리 (24.8초, 744프레임)
- 360x640 픽셀아트 3배. `film.c`(장면·시간표) + `core.h`(광선 엔진) + `hand.h`(손·팔) + `stage.h`(피부 블록·구멍·애벌레·모기·도구).
- 그리기: `gcc -O3 -march=native -ffast-math -w -o film film.c -lm && ./film v.rgb v.gl` (전체 약 10분). 몇 장만: `./film a.rgb a.gl 12,95.5,400` (이야기 시간 기준), 모음은 `go.sh`.
- 소리: `python3 sound6.py` → out/mix.wav. `../../engine` 의 sfx.py·score.py 를 같은 폴더에 두고, cc0/*.flac 을 wav 로 바꿔 둔다(전부 ESC-50 안의 CC0 원본).
- 합치기: `python3 comp6.py v out/final.mp4 out/mix.wav 19`, 확인용 모음: `python3 comp6.py s out.jpg 3,30,60 6 .8`.
- 이야기 시간은 `WA` 표로 빨라졌다 느려진다. 소리(`tm()`)와 글자(`tsrc()`)도 같은 표를 쓴다.
- 조심: 구멍을 파낸 뒤에 털을 더해야 털이 안 잘린다. 바깥 털은 구멍 밀림 전 좌표(q0)를 쓴다.
