cd /home/claude/w; printf "file '%s'\n" 1.mp4 2.mp4 3.mp4 4.mp4 > seg/l.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/l.txt -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart out/ep7.part.mp4 && mv out/ep7.part.mp4 out/ep7.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=duration,size -of csv out/ep7.mp4
