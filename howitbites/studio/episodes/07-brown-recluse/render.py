# render.py <first> <last> <out.mp4> : one scene file
import sys,subprocess,os
from film import frame
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t=o[:-4]+'.part.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',t],stdin=subprocess.PIPE)
for i in range(a,b): p.stdin.write(frame(i).tobytes())
p.stdin.close(); assert p.wait()==0; os.rename(t,o)
