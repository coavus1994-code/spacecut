cd /home/claude/ev4
python main.py v 0 450 p0.raw 2>/dev/null & python main.py v 450 900 p1.raw 2>/dev/null & wait
cat p0.raw p1.raw | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 360x640 -r 30 -i - -i mix.wav -vf "scale=1080:1920:flags=neighbor+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset veryfast -crf 19 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -af volume=-2.2dB -c:a aac -b:a 224k -movflags +faststart -shortest out_tmp.mp4 && mv out_tmp.mp4 earth_v4.mp4
rm -f p0.raw p1.raw; ls -la earth_v4.mp4; ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,duration -of csv=p=0 earth_v4.mp4
ffmpeg -v error -y -i earth_v4.mp4 -vf "select='not(mod(n,15))',scale=180:-1:flags=area,tile=12x5" -frames:v 1 -vsync 0 sheet.png
