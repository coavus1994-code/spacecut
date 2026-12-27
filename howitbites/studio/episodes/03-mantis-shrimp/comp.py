import numpy as np,cv2,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H,NF=360,640,768; m=np.memmap('v.rgb',np.uint8,'r').reshape(NF,H,W,3); g=np.memmap('v.gl',np.uint8,'r').reshape(NF,H,W); FN='Silkscreen-Regular.ttf'
def word(s,sz,col):
    f=ImageFont.truetype(FN,sz); w=int(f.getlength(s))+12; q=Image.new('L',(w,sz+14),0); ImageDraw.Draw(q).text((6,4),s,font=f,fill=255); a=(np.array(q)>110).astype(np.uint8); ys=np.where(a.max(1))[0]; a=np.pad(a[ys[0]:ys[-1]+1],4); o=cv2.dilate(a,np.ones((3,3) if sz<24 else (5,5),np.uint8)); o=np.maximum(o,np.roll(o,2 if sz>=24 else 1,0)); r=np.zeros(a.shape+(4,),np.uint8); r[o>0]=(12,6,20,255); r[a>0]=(*col,255); return r
Y=(255,224,102); WH=(255,255,255); CY=(123,228,255); RD=(255,92,72)
H_=[272,282,291,299,306,312,320]
T=[(0,22,'ROUND 1',40,Y,24),(48,63,'SLOW-MO REPLAY',32,CY,36),(66,84,'HIT 1',40,WH,36),(96,112,'BUBBLE...',32,CY,40),(114,127,'HIT 2',48,Y,36),(128,150,'K.O.!',56,RD,34),(230,272,'SHARE THIS WITH',24,WH,34),(230,272,"A FRIEND WHO'D",24,WH,62),(230,272,'FIGHT THIS GUY',32,Y,92)]+[(H_[k],H_[k+1],f'HOUR {k+1}',32,WH if k<3 else Y,34) for k in range(6)]+[(321,336,'X-RAY',32,CY,34),(338,358,'BONE PUZZLE',32,WH,36),(360,382,'4 SCREWS',32,CY,36),(386,448,'6 MONTHS LATER',32,WH,36),(472,528,'ROUND 2',40,Y,24)]
# K: {old time, frame on screen}, the same table as in scene.c
K=[(0, 0), (24, 40), (28, 45), (48, 72), (64, 104), (68, 109), (81, 136), (112, 184), (120, 195), (144, 240), (158, 258), (176, 280), (192, 312), (196, 317), (212, 344), (228, 368), (272, 432), (320, 496), (331, 520), (336, 536), (358, 580), (382, 608), (424, 656), (448, 696), (528, 768)]
def WP(f): return float(np.interp(f,[k[0] for k in K],[k[1] for k in K]))
T=[(round(WP(a)),round(WP(b)),s,z,c,y) for a,b,s,z,c,y in T]
C=[(a,b,word(s,z,c),y) for a,b,s,z,c,y in T]
YY,XX=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.06-.30*(((XX-W/2)/(W*.62))**2+((YY-H*.47)/(H*.62))**2),.62,1.06)[...,None]
def fr(i,final=False):
    o=float(np.interp(i,[k[1] for k in K],[k[0] for k in K]))
    a=m[i].astype(np.float32); G=g[i].astype(np.float32)/255.; ext=o<48 or 176<=o<272 or o>=424
    L=a.max(2); src=a*(np.clip(G,0,1)[...,None]*1.0+np.clip((L-232)/23.,0,1)[...,None]*(.22 if ext else .12)); s=cv2.resize(src,(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),2.2)*.75+cv2.GaussianBlur(s,(0,0),7)*.85+cv2.GaussianBlur(s,(0,0),20)*.55
    a=a*VIG
    if 228<=o<272: a*=1-.66*np.clip(1.25-np.abs(np.arange(H)-76)/80.,0,1)[:,None,None]
    if 48<=o<176 or 336<=o<424: a*=1-.62*np.clip(1-np.abs(np.arange(H)-56)/62.,0,1)[:,None,None]**.7*(1 if any(q[0]<=i<q[1] for q in T) else .0)
    if final:
        a=cv2.resize(np.clip(a,0,255).astype(np.uint8),(W*3,H*3),interpolation=cv2.INTER_NEAREST).astype(np.float32); b=cv2.resize(b,(W*3,H*3),interpolation=cv2.INTER_LINEAR); k=3
    else: b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); k=1
    a=np.clip(255-(255-a)*(1-np.clip(b/255.,0,1)),0,255).astype(np.uint8)
    for s_,e,w,y in C:
        if s_<=i<e:
            t=i-s_; dy=(5,-3,0)[min(t,2)] if t<3 else 0; q=w if k==1 else np.repeat(np.repeat(w,k,0),k,1); x=(W*k-q.shape[1])//2; y0=(y+dy)*k; z=a[y0:y0+q.shape[0],x:x+q.shape[1]]; M=q[...,3]>0; z[M]=q[...,:3][M]
    return a
if sys.argv[1]=='s':
    ii=[int(x) for x in sys.argv[3].split(',')]; c=int(sys.argv[4]); s=float(sys.argv[5]); I=[cv2.resize(fr(i),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST if s>=1 else cv2.INTER_AREA) for i in ii]; [cv2.putText(q,str(i),(3,12),0,.4,(255,255,255),1) for q,i in zip(I,ii)]; I+=[I[0]*0]*((-len(I))%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,92])
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',sys.argv[4],'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(fr(i,True).tobytes())
    p.stdin.close(); assert p.wait()==0
