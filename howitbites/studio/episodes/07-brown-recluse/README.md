# 7편 갈색은둔거미 (29.9초, 896프레임)
- 손그림 느낌 픽셀아트 엔진(파이썬 + numba + opencv). 그림은 1080 화면에서 4px 가 1칸이고, 카메라가 그 위를 부드럽게 확대한다.
- `tissue.py` 건강한 피부 단면, `skin.py` 물림·괴사·회복 상태, `props.py` 도구와 세포, `cast.py` 현관·장화·발·손·거미, `inner.py` 몸속 장면과 시간표, `outer.py` 바깥 장면, `hud.py` 글자, `cam.py` 카메라와 빛.
- 준비: `pip install numba opencv-python-headless soundfile mido`, `fonts/` 에 Jersey10·Silkscreen(OFL), `cc0/*.flac` 은 wav 로 바꾸고 `../../engine` 의 sfx.py·score.py 를 같은 폴더에 둔다.
- 몇 장만 보기: `python3 film.py out.jpg 0,97,440 4 .4`. 전체: `bash all.sh`(약 1분 30초). 소리: `python3 sound7.py` → out/mix.wav.
- 사용자가 준 비율: 다치는 장면 2, 낫는 장면 8.
