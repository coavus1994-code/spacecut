import numpy as np,cv2,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
m=np.memmap('v.rgb',np.uint8,'r').reshape(-1,480,270,3); NF=len(m); FN='Silkscreen-Regular.ttf'
def word(s,sz,col):
    f=ImageFont.truetype(FN,sz); w=int(f.getlength(s))+8; g=Image.new('L',(w,sz+10),0); ImageDraw.Draw(g).text((4,3),s,font=f,fill=255); a=(np.array(g)>110).astype(np.uint8); ys=np.where(a.max(1))[0]; a=np.pad(a[ys[0]:ys[-1]+1],3); o=cv2.dilate(a,np.ones((3,3),np.uint8)); o=np.maximum(o,np.roll(o,1,0)); r=np.zeros(a.shape+(4,),np.uint8); r[o>0]=(12,6,20,255); r[a>0]=(*col,255); return r
Y=(255,224,102); WH=(255,255,255); CY=(123,228,255); RD=(255,110,80)
# (start,end,text,size,colour,y)
T=[(150,208,'>> 1 HOUR LATER',16,WH,34)]+[(208+k*11,219+k*11 if k<5 else 272,f'HOUR {k+1}',24,WH if k<3 else Y,38) for k in range(6)]+[(272,362,'>> 6 HOURS LATER',16,WH,34),(364,430,'ANTIVENOM',24,CY,38),(442,494,'>> 1 WEEK',16,WH,38),(494,570,'>> 3 MONTHS',16,WH,38),(588,640,'SHARE THIS',24,Y,34),(588,640,'WITH A HIKER',16,WH,58)]
C=[(a,b,word(s.replace('>>','\u25b6') if 0 else s,z,c),y) for a,b,s,z,c,y in T]
def fr(i):
    a=m[i].copy()
    for s,e,w,y in C:
        if s<=i<e:
            t=i-s; dy=(4,-2,0)[min(t,2)] if t<3 else 0; x=(270-w.shape[1])//2; z=a[y+dy:y+dy+w.shape[0],x:x+w.shape[1]]; k=w[...,3]>0; z[k]=w[...,:3][k]
    return a
if sys.argv[1]=='s':
    ii=[int(x) for x in sys.argv[3].split(',')]; c=int(sys.argv[4]); s=float(sys.argv[5]); I=[cv2.resize(fr(i),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST if s>=1 else cv2.INTER_AREA) for i in ii]; I+=[I[0]*0]*((-len(I))%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,92])
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','270x480','-r','30','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',sys.argv[4],'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(fr(i).tobytes())
    p.stdin.close(); assert p.wait()==0
