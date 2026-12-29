import numpy as np,cv2,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H,NF=360,640,704; m=np.memmap('v.rgb',np.uint8,'r').reshape(NF,H,W,3); g=np.memmap('v.gl',np.uint8,'r').reshape(NF,H,W); FN='Silkscreen-Regular.ttf'
def word(s,sz,col):
    f=ImageFont.truetype(FN,sz); w=int(f.getlength(s))+12; q=Image.new('L',(w,sz+14),0); ImageDraw.Draw(q).text((6,4),s,font=f,fill=255); a=(np.array(q)>110).astype(np.uint8); ys=np.where(a.max(1))[0]; a=np.pad(a[ys[0]:ys[-1]+1],4); o=cv2.dilate(a,np.ones((3,3) if sz<24 else (5,5),np.uint8)); o=np.maximum(o,np.roll(o,2 if sz>=24 else 1,0)); r=np.zeros(a.shape+(4,),np.uint8); r[o>0]=(12,6,20,255); r[a>0]=(*col,255); return r
Y=(255,224,102); WH=(255,255,255); CY=(123,228,255); RD=(255,92,72); PK=(255,150,170)
H_=[344,359,372,384,394,401,408]
# (first frame, end, words, size, colour, y)
T=[(0,23,'A KISS?',40,PK,34),(26,44,'MWAH!',48,PK,34),(66,76,'NOT A KISS',40,WH,34),(78,94,'HE SPINS',40,WH,34),(122,152,'POP!',56,Y,34),(236,266,'NICE HAT',40,Y,34),(274,302,'HIS BROTHER',32,WH,34),(274,302,'WANTS ONE',40,Y,66),(304,344,'SHARE THIS WITH',24,WH,34),(304,344,"A FRIEND WHO'D",24,WH,62),(304,344,'SWIM AT NIGHT',32,Y,92)]+[(H_[k],H_[k+1],f'HOUR {k+1}',32,WH if k<3 else Y,34) for k in range(6)]+[(410,438,'REFILL',32,CY,34),(442,466,'SKIN PATCH',32,WH,34),(468,522,'16 STITCHES',32,CY,34),(526,574,'MONTHS LATER',32,WH,34),(604,656,"BROTHER'S TURN",32,Y,34)]
C=[(a,b,word(s,z,c),y) for a,b,s,z,c,y in T]
YY,XX=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.06-.30*(((XX-W/2)/(W*.62))**2+((YY-H*.47)/(H*.62))**2),.62,1.06)[...,None]
def fr(i,final=False):
    a=m[i].astype(np.float32); G=g[i].astype(np.float32)/255.; ins=44<=i<76 or 94<=i<154 
    L=a.max(2); src=a*(np.clip(G,0,1)[...,None]*1.0+np.clip((L-232)/23.,0,1)[...,None]*(.12 if ins or 408<=i<576 else .20)); s=cv2.resize(src,(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),2.2)*.75+cv2.GaussianBlur(s,(0,0),7)*.85+cv2.GaussianBlur(s,(0,0),20)*.55
    a=a*VIG; tall=274<=i<344
    if any(q[0]<=i<q[1] for q in T): a*=1-(.66 if tall else .58)*np.clip((1.25 if tall else 1.05)-np.abs(np.arange(H)-(76 if tall else 58))/(80. if tall else 62.),0,1)[:,None,None]**(1. if tall else .75)
    if final:
        a=cv2.resize(np.clip(a,0,255).astype(np.uint8),(W*3,H*3),interpolation=cv2.INTER_NEAREST).astype(np.float32); b=cv2.resize(b,(W*3,H*3),interpolation=cv2.INTER_LINEAR); k=3
    else: b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); k=1
    a=np.clip(255-(255-a)*(1-np.clip(b/255.,0,1)),0,255).astype(np.uint8)
    for s_,e,w,y in C:
        if s_<=i<e:
            t=i-s_; dy=(5,-3,0)[min(t,2)] if 0<t<3 or (t==0 and s_>0) else 0; q=w if k==1 else np.repeat(np.repeat(w,k,0),k,1); x=(W*k-q.shape[1])//2; y0=(y+dy)*k; z=a[y0:y0+q.shape[0],x:x+q.shape[1]]; M=q[...,3]>0; z[M]=q[...,:3][M]
    return a
if sys.argv[1]=='s':
    ii=[int(x) for x in sys.argv[3].split(',')]; c=int(sys.argv[4]); s=float(sys.argv[5]); I=[cv2.resize(fr(i),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST if s>=1 else cv2.INTER_AREA) for i in ii]; [cv2.putText(q,str(i),(3,12),0,.4,(255,255,255),1) for q,i in zip(I,ii)]; I+=[I[0]*0]*((-len(I))%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,92])
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',sys.argv[4],'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(fr(i,True).tobytes())
    p.stdin.close(); assert p.wait()==0
