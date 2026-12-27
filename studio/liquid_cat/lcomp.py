"""python tcomp2.py thief|wait v dir out.mp4 [crf] | thief|wait s dir out.jpg i,j cols scale"""
import sys; A_=sys.argv; sys.argv=['x']; from film import *; sys.argv=A_
IB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; IX='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; MODE,OP,DD=A_[1:4]; GO=(255,205,92); RE=(255,86,78)
_w={}
def tx(s,size,col=WHITE,fnt=IB,sp=0.):
    k=(s,size,col,fnt,sp)
    if k in _w: return _w[k]
    f=ImageFont.truetype(fnt,size); xs=[]; x=0.
    for c in s: xs.append(x); x+=f.getlength(c)+sp*size
    m=Image.new('L',(int(x)+20,int(size*1.35)),0); d=ImageDraw.Draw(m)
    for c,q in zip(s,xs): d.text((10+q,size*.12),c,font=f,fill=255)
    a=np.array(m); ys=np.where(a.max(1)>0)[0]; a=a[ys[0]:ys[-1]+1]; o=np.zeros(a.shape+(4,),np.uint8); o[...,:3]=col; o[...,3]=a; _w[k]=o; return o
def lay(im,a,cx,cy,sc=1.,al=1.,rot=0.,sh=.95): return put(im,a,cx,cy,sc,al,rot,shadow=sh)
_ix={}
def pic2(f):
    if not _ix:
        for q in sorted(os.listdir(DD)):
            if q[:4].isdigit(): _ix.setdefault(int(q[:4]),[]).append(q)
    L=[cv2.imread(f'{DD}/{q}').astype(F) for q in _ix[f]]; a=L[0] if len(L)==1 else 255*(sum((x/255)**2.2 for x in L)/len(L))**(1/2.2)
    a=a[...,::-1]; return cv2.resize(a.astype(F),(W,H),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=W else a.astype(F)
def pill(im,l1,l2,cy,w=800,h=124,al=1.):
    k=('pill',l1,l2,w,h)
    if k not in _w:
        b=rrect(w,h,34,(10,14,34,190),(232,184,84,255),3); c=np.zeros((H,W,4),np.uint8); c[:h,:w]=b; q=c[...,:3].astype(F); t=np.zeros((H,W,3),F); m=np.zeros((H,W,1),F)
        for s,y,col in ((l1,h*.32,GO),(l2,h*.70,WHITE)): a=tx(s,38,col,IX,.01); x0,y0=int(w/2-a.shape[1]/2),int(y-a.shape[0]/2); A=a[...,3:].astype(F)/255; z=(slice(y0,y0+a.shape[0]),slice(x0,x0+a.shape[1])); q[z]=q[z]*(1-A)+a[...,:3]*A; c[z][...,3]=np.maximum(c[z][...,3],a[...,3]); 
        _w[k]=np.dstack([np.clip(q[:h,:w],0,255).astype(np.uint8),c[:h,:w,3]])
    return put(im,_w[k],500,cy,1.,al,shadow=.35)
# ---------------- 100% cat
g_={'P':lambda *a:'','math':math,'np':np}; src=open('liquid2.py').read(); i=src.index('ROUND=['); j=src.index('def acting('); exec(src[i:j],g_); ROUND,HIT,pct_,BREAK,NF=g_['ROUND'],g_['HIT'],g_['pct_'],g_['BREAK'],g_['NF_']; NAMES=dict(helm='EASY',beak='HARD',tiny='IMPOSSIBLE'); GOLD=np.array((255,196,64),F); WH_=(255,255,255); CEN=dict(helm=(540,810),beak=(540,810),tiny=(540,1010))
def zoomto(im,z,x,y): return im if z<=1.001 else cv2.warpAffine(im,np.float32([[z,0,x-z*x],[0,z,y-z*y]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def cat(f):
    k,a,b=next(r for r in ROUND if r[1]<=f<r[2]); l=f-a; h,n=HIT[k]; hit=h<=l<h+n; late=l-(h+n-1); p=pct_(k,l); im=pic2(f); im=bloom(im,205,k=(.16,.16))
    if k=='beak' and l in(BREAK-1,BREAK): im=im*.75+80.*(l==BREAK)
    if k=='tiny' and l>=71: u=(l-70)/4.; im=zoomto(im,1+2.6*u**1.8,540,1372); im=im*(1-.75*max(0,u-.5)*2*.6)
    im=motes(im,f,.35,((255,232,200),(255,240,215)),18,False); im=finish(grade(im,1.10,1.03),f,.9,1.5).astype(F); top=np.clip(1-YY/330.,0,1)[...,None]; im=im*(1-(.62 if not hit else 0)*top)
    if hit:
        c=CEN[k]; A=np.arctan2(YY-c[1],XX-c[0]); d=np.hypot((XX-c[0])*1.05,(YY-c[1])*.80); ray=np.clip((np.sin(A*16+.3)*3+.5),.42,1)*np.clip((d-400)/120,0,1)*.94; e=np.clip(1-np.minimum(np.minimum(XX,W-1-XX),np.minimum(YY,H-1-YY))/30.,0,1)*3; m=np.clip(ray+np.minimum(e,1),0,1)[...,None]; im=im*(1-m)+GOLD*m
    PU=(255,255,255); s_=max(0.,1-l/6.) if l<6 else 0.
    if k=='tiny' and l>=66: v=1-(l-65)/5.; v=max(0.,v)
    else: v=1.
    if v>0:
        im=lay(im,tx('PAUSE AT 100% CAT',94,PU if hit else WH_,IB,-.015),540,92,1.,v); t1=tx('SHARE THIS WITH A FRIEND ',34,PU if hit else GO,IX,.0); t2=tx("WHO'D SPILL THE CAT",34,PU if hit else WH_,IX,.0); w=t1.shape[1]+t2.shape[1]-6; x=540-w/2; im=lay(im,t1,x+t1.shape[1]/2,172,1.,v); im=lay(im,t2,x+w-t2.shape[1]/2,172,1.,v)
        nm=tx(NAMES[k],46 if k!='tiny' else 38,GO if k!='tiny' else RE,IB,.03); im=lay(im,nm,185,268,1+.25*s_,v*(not hit))
        for i in range(3): on=i<=('helm','beak','tiny').index(k); im=put(im,rrect(26,26,13,((GO if k!='tiny' else RE) if on else (150,96,70))+(255,)),185+(i-1)*38,322,1+.5*s_*(on),v*(not hit),shadow=.4)
    # the number
    big=f'{p:,}%'; col=PU if hit else WH_ if late<=0 else RE; sc=1.+(.16 if hit else 0.); A1=tx('CAT',74,WH_ if not hit else PU,IB,0.); A2=tx(big,176,col,IB,-.03); w=A1.shape[1]+22+A2.shape[1]*sc; x=540-w/2; y=1452; v2=1. if not(k=='tiny' and l>=70) else max(0.,1-(l-69)/3.)
    if v2>0:
        im=lay(im,A1,x+A1.shape[1]/2,y+38,1.,v2); im=lay(im,A2,x+w-A2.shape[1]*sc/2,y,sc,v2)
        ln='100% CAT  ·  0 ms OFF' if hit else f'{100-p}% OFF  ·  {round((h-l)*1000/30)} ms EARLY' if l<h else f'{p-100:,}% TOO MUCH CAT  ·  {round(late*1000/30)} ms LATE'; im=lay(im,tx(ln,46,(214,240,238) if not hit else PU,IX,.01),540,1592,1.,v2)
    if hit: im=lay(im,tx('PURR-FECT!',168,WH_,IB,-.03),540,318 if k!='tiny' else 440,1.,1.,-5,1.6)
    return np.clip(im,0,255).astype(np.uint8)
comp=cat
if OP=='s':
    ii=[int(x) for x in A_[5].split(',')]; c=int(A_[6]); s=float(A_[7]); I=[cv2.resize(comp(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in ii]; I+=[I[0]*0]*((-len(I))%c); cv2.imwrite(A_[4],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,90])
else:
    out=A_[4]; crf=A_[5] if len(A_)>5 else '19'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for f in range(NF): p.stdin.write(comp(f).tobytes())
    p.stdin.close(); assert p.wait()==0
