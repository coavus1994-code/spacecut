#!/bin/bash
# build2.sh <out.mp4> <crf>
O=$1; C=${2:-19}; N=$(python -c "import tl;print(tl.N)"); M=$((N/2)); V="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
run(){ python comp2.py v $1 $2 /dev/stdout | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf "$V" -c:v libx264 -preset veryfast -crf $C -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 seg2_$3.tmp.mp4 && mv seg2_$3.tmp.mp4 seg2_$3.mp4; }
run 0 $M a & run $M $N b & wait
printf "file seg2_a.mp4\nfile seg2_b.mp4\n" > segs2.txt
ffmpeg -v error -y -f concat -safe 0 -i segs2.txt -i mix2.wav -map 0:v -map 1:a -c:v copy -af volume=-2.2dB -c:a aac -b:a 256k -movflags +faststart -shortest $O
