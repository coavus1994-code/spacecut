set -e
cd /home/claude/w
( python3 render.py 0 80 seg/1.mp4; python3 render.py 80 392 seg/2.mp4 ) & a=$!
( python3 render.py 392 736 seg/3.mp4; python3 render.py 736 896 seg/4.mp4 ) & b=$!
wait $a; wait $b
bash mux.sh
