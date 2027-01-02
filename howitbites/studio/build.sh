#!/bin/bash
# build.sh <episode> video <out.mp4> [crf]          full render + sound + encode
# build.sh <episode> sheet <out.jpg> <f,f,f> <cols> <scale>   render the scene, then a contact sheet
# build.sh <episode> peek  <out.jpg> <f,f,f> <cols> <scale>   contact sheet of the last render (no new render)
# Same source gives the same picture everywhere (fixed seeds, fixed -march).
set -e
S="$(cd "$(dirname "$0")" && pwd)"; E="$S/episodes/$1"; W="${HIB_W:-/tmp/hib}/$1"; M="$2"; O="$(realpath -m "$3")"
[ -f "$E/scene.c" ] || [ -f "$E/film.py" ] || { echo "no episode $1"; exit 1; }
command -v fluidsynth >/dev/null && [ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || { (apt-get update -qq; apt-get install -y -qq fluidsynth fluid-soundfont-gm) >/dev/null 2>&1; }
python3 -c "import cv2,mido,soundfile,scipy,PIL" 2>/dev/null || pip install -q --break-system-packages numpy scipy pillow opencv-python-headless mido soundfile
if [ -f "$E/film.py" ]; then   # hand-drawn pixel art kit (from episode 7): studio/px + the episode's .py files
  python3 -c "import numba,cv2,mido,soundfile,scipy,PIL" 2>/dev/null || pip install -q --break-system-packages numba numpy scipy pillow opencv-python-headless mido soundfile
  mkdir -p "$W/out"; rm -f "$W"/*.py; cp "$S"/engine/sfx.py "$S"/engine/score.py "$W/"; cp -r "$S"/px/. "$W/"; cp "$E"/*.py "$W/"; cd "$W"
  for f in cc0/*.flac; do [ -f "${f%.flac}.wav" ] || ffmpeg -v error -y -i "$f" "${f%.flac}.wav"; done
  if [ "$M" = video ]; then python3 sound.py; python3 px.py all "$O" "${4:-17}"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -show_entries format=duration,size -of csv "$O"
  else python3 px.py "$M" "$O" "$4" "${5:-5}" "${6:-.4}"; fi
  exit 0
fi
mkdir -p "$W/out"; cp "$S"/engine/* "$W/"; cp "$E"/* "$W/"; cd "$W"
if [ "$M" != peek ]; then rm -f scene v.rgb v.gl; gcc -O3 -march=x86-64-v3 -ffast-math -w -o scene scene.c -lm; ./scene v.rgb $([ -n "$(grep -l "v.gl" comp.py)" ] && echo v.gl); fi
if [ "$M" = video ]; then python3 sound.py; T="$W/enc.mp4"; python3 comp.py v "$T" "$W/out/mix.wav" "${4:-19}"; mv "$T" "$O"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -show_entries format=duration,size -of csv "$O"
else python3 comp.py s "$O" "$4" "${5:-5}" "${6:-.7}"; fi
