"""grade + bloom + lensing + titles. python comp.py v <framesdir> a b out.raw | s <framesdir> out.jpg i1,i2,.. cols [scale]"""
import cv2,numpy as np,sys,os,math,json
from PIL import Image,ImageDraw,ImageFont
HERE='/home/claude/slice/'
W,H=1080,1920; FT=HERE+'fonts/lilita-one-latin-400-normal.ttf'; FB=HERE+'fonts/baloo-2-latin-800-normal.ttf'; END=810; HK=30; OFF=15; NOUT=795
R=dict(r1=(45,62,72,128,135),r2=(135,147,148,231,240),r3=(240,250,280,337,345),r4=(345,353,383,428,435),r5=(435,443,473,531,540),r6=(540,548,592,697,810)); BH0,BH1,POP=688,772,782
N=dict(r1=1,r2=10,r3=100,r4=1000,r5=10000,r6=1000000); PC=dict(r1='2 HALVES',r2='11 SLICES',r3='184 CHUNKS',r4='2,131 CUBES',r5='21,502 CRUMBS',r6='JUST DUST'); CH=['1','10','100','1K','10K','1M','?']
ss=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x))); lerp=lambda a,b,t:a+(b-a)*t
def rnd(f):
    for k,r in R.items():
        if r[0]<=f<r[4]: return k,r
    return 'r6',R['r6']
def src(i):
    """output frame -> rendered frame (the opening is a fast-forward of the last round)"""
    if i<2: return 808+i
    if i<HK: return int(round(595+(i-2)*1.95))
    return i+OFF
_f={}
def font(p,s):
    if (p,s) not in _f: _f[p,s]=ImageFont.truetype(p,s)
    return _f[p,s]
_t={}
def text(s,p,size,fill,sw=0,stroke=(0,0,0),grad=None):
    k=(s,p,size,fill,sw,stroke,grad)
    if k in _t: return _t[k]
    f=font(p,size); b=f.getbbox(s,stroke_width=sw); w,h=int(b[2]-b[0]),int(b[3]-b[1]); im=Image.new('RGBA',(w+4,h+4),(0,0,0,0)); d=ImageDraw.Draw(im); o=(2-b[0],2-b[1])
    if sw: d.text(o,s,font=f,fill=stroke,stroke_width=sw,stroke_fill=stroke)
    if grad:
        m=Image.new('L',im.size,0); ImageDraw.Draw(m).text(o,s,font=f,fill=255); g=np.linspace(0,1,h+4)[:,None,None]*(np.array(grad)-np.array(fill))+np.array(fill); im.paste(Image.fromarray(np.broadcast_to(g,(h+4,w+4,3)).astype(np.uint8)),(0,0),m)
    else: d.text(o,s,font=f,fill=fill)
    a=np.array(im)
    if len(_t)>400: _t.clear()
    _t[k]=a; return a
def paste(im,a,cx,cy,sc=1.,al=1.,rot=0.,shadow=.55):
    if al<=0 or sc<=.02: return
    if sc!=1. or rot:
        h,w=a.shape[:2]; D=int(math.hypot(w,h)*sc)+4 if rot else 0; nw,nh=(D,D) if rot else (max(1,int(w*sc)),max(1,int(h*sc))); M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); M[0,2]+=nw/2-w/2; M[1,2]+=nh/2-h/2
        pm=a.astype(np.float32); pm[...,:3]*=pm[...,3:]/255; pm=cv2.warpAffine(pm,M,(nw,nh),flags=cv2.INTER_LINEAR if sc>.6 else cv2.INTER_AREA); al_=pm[...,3:]/255; rgb=pm[...,:3]
    else: al_=a[...,3:].astype(np.float32)/255; rgb=a[...,:3].astype(np.float32)*al_
    h,w=rgb.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2))
    if shadow:
        P=24; s=cv2.copyMakeBorder(al_[...,0],P,P,P,P,cv2.BORDER_CONSTANT); s=cv2.GaussianBlur(s,(0,0),9)[...,None]*shadow*al; blend(im,np.zeros(s.shape[:2]+(3,),np.float32),s,x-P,y-P+8)
    blend(im,rgb*al,al_*al,x,y)
def blend(im,rgb,a,x,y):
    h,w=rgb.shape[:2]; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    s=im[y0:y1,x0:x1]; q=(slice(y0-y,y1-y),slice(x0-x,x1-x)); s[:]=np.clip(s*(1-a[q])+rgb[q],0,255).astype(np.uint8)
def rrect(w,h,r,fill,outline=None,ow=0):
    k=('r',w,h,r,fill,outline,ow)
    if k in _t: return _t[k]
    S=3; im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=fill,outline=outline,width=ow*S); a=np.array(im.resize((w,h),Image.LANCZOS)); _t[k]=a; return a
GOLD=(255,206,60);GREEN=(98,240,130);RED=(255,86,50)
def back(x,k=1.9): x=min(1,max(0,x)); return 1+(k+1)*(x-1)**3+k*(x-1)**2
def infinity(size,col):
    k=('inf',size,col)
    if k in _t: return _t[k]
    S=3; w,h=int(size*1.75),int(size*.95); im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im); t=np.linspace(0,2*np.pi,400); a=size*.72; x=a*np.cos(t)/(1+np.sin(t)**2); y=a*np.sin(t)*np.cos(t)/(1+np.sin(t)**2)*1.15; r=size*.115*S
    for X,Y in zip(x,y): X=(X+w/2)*S; Y=(Y+h/2)*S; d.ellipse((X-r,Y-r,X+r,Y+r),fill=col+(255,))
    a=np.array(im.resize((w,h),Image.LANCZOS)); _t[k]=a; return a
def chips(im,f,k):
    n=len(CH); cur=list(R).index(k); fin=f>=BH0; bw=[74,84,102,94,108,94,74]; g=16; tot=sum(bw)+g*(n-1); x=(W-tot)/2; y=182
    if fin: cur=6
    for i,(c,w) in enumerate(zip(CH,bw)):
        dt={0:64,1:182}.get(i,R[list(R)[min(i,5)]][2]); done=i<cur or (i==cur and i<6 and f>=dt); on=i==cur; pop=1.0
        if i<6 and on: d=f-dt; pop=1+.28*math.exp(-d/4)*(d>=0) if d>=0 else 1.
        if i==6 and on: pop=1+.10*math.sin(f*.9)
        fc=(24,30,66,190) if not done else (34,120,62,235); oc=(120,135,190,255)
        if on and not done: fc=(255,196,40,255); oc=(255,255,255,255)
        if done: oc=(130,255,165,255)
        if i==6 and on: fc=(235,60,30,255); oc=(255,220,190,255)
        paste(im,rrect(w,58,29,fc,oc,4),x+w/2,y,pop,1,0,.35); tc=(20,20,30) if (on and not done and i<6) else (255,255,255) if (done or on) else (165,178,222)
        paste(im,text(c,FT,38,tc),x+w/2,y,pop,1,0,0); x+=w+g
def titles(im,i,f):
    if i<HK or f>=786:
        t=i if i<HK else i-NOUT; a=ss((f-786)/5) if i>=HK else 1; bob=.012*math.sin(t*.42)
        paste(im,text('1 CUT',FT,150,(255,255,255),7,(10,12,34)),W/2,236,1+bob,a); s=1+.05*max(0,math.sin(t*.42+1))
        paste(im,text('VS',FT,62,(190,205,255),5,(10,12,34)),W/2,344,1,a); paste(im,text('1,000,000 CUTS',FT,126,GOLD,7,(60,14,4),(255,140,20)),W/2,436,s,a); return
    k,r=rnd(f); chips(im,f,k)
    if f>=BH0:
        u=f-BH0; e=back(u/9); sh=(1+4*ss((f-BH0-20)/50)); rg=np.random.default_rng(f); dx,dy=rg.normal(size=2)*sh*.7; al=1-ss((f-POP+2)/4)
        g=infinity(150,RED if f%8<4 or f<BH0+16 else (255,170,60)); c=text('CUTS',FT,140,(255,255,255),7,(60,8,4)); tot=g.shape[1]+34+c.shape[1]; x=(W-tot)/2
        paste(im,g,x+g.shape[1]/2+dx,316+dy,e,al); paste(im,c,x+g.shape[1]+34+c.shape[1]/2+dx,316+dy,e,al)
        paste(im,text('TOO MANY CUTS...',FB,50,(255,190,160),5,(20,6,10)),W/2,420,back((u-14)/8),al if u>14 else 0); return
    n=N[k]; done=f>=r[2]; up=12*ss((f-138)/9)*(1-ss((f-188)/17))
    if f<r[1]: v=0
    else: x=(f-r[1]+1)/(r[2]-r[1]); v=min(n,n if (done or k=='r1') else max(1,int(n**(.25+.75*x)*(.2+.8*x))))
    if k=='r2' and f<148: v=0
    if k=='r2' and f>=148: v=min(10,int((f-148)/3.75)+1); done=v>=10
    if k=='r1': done=f>=64
    dd=(182 if k=='r2' else 64 if k=='r1' else r[2]); s=f'{n:,} '+('CUT' if n==1 else 'CUTS'); sz=dict(r1=176,r2=176,r3=170,r4=156,r5=148,r6=134)[k]
    if done: p=1+(.07 if k=='r6' else .20)*math.exp(-(f-dd)/3.5); paste(im,text(s,FT,sz,GREEN,8,(4,38,22),(40,200,110)),W/2,310-up,p,1)
    else: paste(im,text(s,FT,sz,(255,255,255),8,(10,12,34)),W/2,310-up,back((f-r[0]+1)/8,1.6),1)
    if r[1]<=f and not done and k!='r1': paste(im,text(f'{v:,} / {n:,}',FB,52,GOLD,5,(24,14,4)),W/2,424-1.5*up,1,1)
    if done and f<=r[3]: paste(im,text('= '+PC[k],FB,56,(255,255,255),6,(10,12,34)),W/2,424-1.5*up,back((f-dd-5)/8) if f>dd+5 else 0,1)
    if f>r[3] and k!='r6': paste(im,text('<< REWIND',FB,54,(170,215,255),6,(10,12,34)),W/2,424,1,.95 if f%4<3 else .5)
def banner(im,y,sc,al=1.):
    paste(im,rrect(800,176,34,GOLD+(255,),(255,250,214,255),6),W/2,y,sc,al,0,.5); paste(im,text('SHARE THIS WITH A FRIEND',FT,50,(52,28,4)),W/2,y-38*sc,sc,al,0,0); paste(im,text('WHO NEVER STOPS AT ONE',FT,62,(196,30,24)),W/2,y+30*sc,sc,al,0,0)
def share(im,i,f):
    if i>=HK and f<675: return
    t=i if i<HK else i-NOUT; k=1. if i<HK else ss((f-784)/8); e=back((f-675)/9) if i>=HK and f<700 else 1.
    banner(im,lerp(1405,1428,k),lerp(1.,.84,k)*e*(1+.018*math.sin(t*.42)))
_vg=None
def vign():
    global _vg
    if _vg is None:
        y,x=np.mgrid[0:H:8,0:W:8]; r=np.hypot((x-W/2)/(W*.80),(y-H*.47)/(H*.66)); v=np.clip(1-.42*np.clip(r-.45,0,1)**1.6,0,1); top=.80+.20*np.clip((y-120)/520,0,1); _vg=cv2.resize((v*top).astype(np.float32),(W,H)); _vg=np.repeat((_vg*255).astype(np.uint8)[...,None],3,2)
    return _vg
BH=json.load(open(HERE+'geo/bh.json')) if os.path.exists(HERE+'geo/bh.json') else {}
def lens(im,f):
    if str(f) not in BH: return im
    cx,cy,rr=BH[str(f)]
    if rr<2: return im
    y,x=np.mgrid[0:H:4,0:W:4].astype(np.float32); dx,dy=x-cx,y-cy; r=np.hypot(dx,dy)+1e-3; x_=np.clip((r-rr*1.2)/(rr*3.2),0,1); rs=rr*1.2+rr*3.2*x_**1.28; k=np.where((r>rr*1.2)&(x_<1),rs/r,1).astype(np.float32)
    return cv2.remap(im,cv2.resize(cx+dx*k,(W,H)),cv2.resize(cy+dy*k,(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def grade(im,f):
    im=lens(im,f); s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); hot=cv2.subtract(s,(118,118,118,0)); b1=cv2.GaussianBlur(hot,(0,0),4); b2=cv2.GaussianBlur(hot,(0,0),20); g=cv2.resize(cv2.addWeighted(b1,.30,b2,.36,0),(W,H),interpolation=cv2.INTER_LINEAR); return cv2.multiply(cv2.add(im,g),vign(),scale=1/255.)
def flash(im,i,f):
    a=0; g=0
    if i==HK-1: g=1.2
    if HK<=i<HK+6: a=[.8,0,0,0,0,0][i-HK]; g=[0,1.1,.8,.5,.25,.1][i-HK]
    if i>=HK:
        for k,r in R.items():
            d=f-r[2]
            if k not in('r1','r2') and 0<=d<4: g=(.9 if k!='r6' else 1.2)*(1-d/4)
        if f in(63,64,65): g={63:.8,64:.6,65:.3}[f]
        if g>0: im=cv2.convertScaleAbs(im,alpha=1+g,beta=14*g)
        d=f-POP+3
        if 0<=d<12: a=[.35,.85,1.,.8,.5,.22,0,0,0,0,0,0][d]; g=max(g,[0,0,0,1.,1.,1.,.8,.55,.35,.2,.1,.04][d])
    if a>0: im=cv2.addWeighted(im,1-min(a,1)*.9,np.full_like(im,255),min(a,1)*.9,0)
    if HK<=i and POP-1<=f<POP+12: u=(f-POP+1)/13; c=BH.get(str(BH1-2),[540,850,60]); cv2.circle(im,(int(c[0]),int(c[1])),int(60+u*900),(255,int(236-60*u),int(200-120*u)),max(1,int(26*(1-u))),cv2.LINE_AA)
    return im
def load(d,f):
    for q in (f,f-1,f+1,f-2,f+2):
        for e in('jpg','png'):
            p=f'{d}/{q:04d}.{e}'
            if os.path.exists(p): return p,q==f
    raise FileNotFoundError(f)
MISS=set(); OUT=[i for i in range(NOUT) if not 640<=i<655]   # half a second of the settled heap is dropped
def frame(d,i,ov=True):
    f=src(i); p,ok=load(d,f)
    if not ok: MISS.add(f)
    im=np.ascontiguousarray(cv2.imread(p)[...,::-1])
    if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    k,r=rnd(f)
    if i>=HK and k!='r6' and r[3]<f<r[4]-1:   # rewind: echo of the neighbours plus a colour split
        q=[np.ascontiguousarray(cv2.imread(load(d,g)[0])[...,::-1]) for g in(f-1,f+1)]; q=[x if x.shape[0]==H else cv2.resize(x,(W,H)) for x in q]
        im=cv2.addWeighted(im,.62,cv2.addWeighted(q[0],.5,q[1],.5,0),.38,0); n=9; im=np.dstack([np.roll(im[...,0],-n,1),im[...,1],np.roll(im[...,2],n,1)]); im=np.ascontiguousarray(im)
    if 138<f<206 and i>=HK:   # make headroom for Cosmo on the knife
        dy=150*ss((f-138)/9)*(1-ss((f-188)/17)); im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    im=flash(grade(im,f),i,f)
    if ov: titles(im,i,f); share(im,i,f)
    return im
if __name__=='__main__':
    if sys.argv[1]=='s':
        sc=float(sys.argv[6]) if len(sys.argv)>6 else .3; ims=[cv2.resize(frame(sys.argv[2],int(x)),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for x in sys.argv[4].split(',')]; c=int(sys.argv[5])
        while len(ims)%c: ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(ims[j:j+c]) for j in range(0,len(ims),c)])[...,::-1],[1,92])
    else:
        o=open(sys.argv[5],'wb')
        for i in OUT[int(sys.argv[3]):int(sys.argv[4])]: o.write(frame(sys.argv[2],i).tobytes())
        if MISS: print('missing',sorted(MISS),file=sys.stderr)
