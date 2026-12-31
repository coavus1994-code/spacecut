# go.sh out.jpg f,f,f cols scale : draw these frames without text
cd /home/claude/bot; gcc -O3 -march=native -ffast-math -w -o film film.c -lm 2>&1 | grep -E "error" | head; ./film /tmp/s2/b.rgb /tmp/s2/b.gl $2; python3 - "$@" <<'P'
import sys,numpy as np,cv2
ii=[int(x) for x in sys.argv[2].split(',')]; m=np.fromfile('/tmp/s2/b.rgb',np.uint8).reshape(-1,640,360,3); c=int(sys.argv[3]); s=float(sys.argv[4])
I=[cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST if s>=1 else cv2.INTER_AREA) for q in m]; [cv2.putText(q,str(i),(3,12),0,.4,(255,255,255),1) for q,i in zip(I,ii)]; I+=[I[0]*0]*((-len(I))%c)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,93])
P
