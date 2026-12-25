"""compositor. python film.py v <frames dir> a b out.mp4 | s <frames dir> out.jpg i1,i2.. cols scale"""
import sys,os,subprocess,json,glob,math
import cv2,numpy as np,numba as nb
from look import *
import bpy, mathutils
_g=dict(math=math,np=np,Vector=mathutils.Vector,Matrix=mathutils.Matrix,Euler=mathutils.Euler); exec(open('acting.py').read(),_g); exec(open('inside.py').read(),_g); INS=object.__new__(_g['Inside']); exec(open('room.py').read(),_g); exec(open('outside.py').read(),_g); OUT=object.__new__(_g['Outside']); ez,seg,bk,keys,nz1,CH=[_g[k] for k in('ez','seg','bk','keys','nz1','chase')]
V3=mathutils.Vector; D='fr/pv'; GOLD,CYAN,WHITE,RED=(255,196,58),(104,226,255),(255,255,255),(255,84,58)
def proj(f,p):
    c,L,ln=INS.view(f); c,L=V3(c),V3(L); w=(L-c).normalized(); r=w.cross(V3((0,0,1))).normalized(); u=r.cross(w); q=V3(p)-c; z=q.dot(w); s=ln/36*1920; return 540+q.dot(r)/z*s,960-q.dot(u)/z*s,s/z
# ------------------------------------------------ pictures
_ix={}
def idx(p):
    """frame -> list of files (several when the frame was drawn at several moments)"""
    k=(D,p)
    if k not in _ix:
        d={}
        for q in sorted(os.listdir(f'{D}/{p}')) if os.path.isdir(f'{D}/{p}') else []:
            if q[:4].isdigit(): d.setdefault(int(q[:4]),[]).append(q)
        _ix[k]=d
    return _ix[k]
def files(p,f):
    d=idx(p)
    if p=='oghost' and D.endswith('final') and (f not in d or f in (779,780,796)): return None      # lid shut, no ghost
    for k in (0,-1,1,-2,2,-3,3,-4,4,-5,5):
        if f+k in d: return [f'{D}/{p}/{q}' for q in d[f+k]]
def many(p,f): q=files(p,f); return bool(q) and 'of' in os.path.basename(q[0])
_lin=((np.arange(256)/255.)**2.2).astype(F)
def pic(p,f):
    q=files(p,f)
    if q is None: return np.zeros((H,W,3),F)
    if len(q)==1: return rd(q[0],(W,H))[...,:3].astype(F)
    if f in (104,116) and p=='om': q=q[len(q)//2:]      # take-off: only the moments after the pose changes
    return smear([rd(x,(W,H))[...,:3] for x in q])
_dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _gx,_gy=np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F))
def tween(a,b,k,ga=None,gb=None):
    """k pictures spaced evenly between two neighbouring moments, moved along the way things travel"""
    ga=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY) if ga is None else ga; gb=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY) if gb is None else gb; u=_dis.calc(ga,gb,None); v=_dis.calc(gb,ga,None); r=[]
    for i in range(1,k+1):
        t=i/(k+1.); A=cv2.remap(a,_gx-t*u[...,0],_gy-t*u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,_gx-(1-t)*v[...,0],_gy-(1-t)*v[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r.append((A,B,t))
    return r
def smear(I,k=3):
    s=np.zeros((H,W,I[0].shape[2]),F); n=0
    for i,a in enumerate(I):
        s+=_lin[a]; n+=1
        if i+1<len(I):
            for A,B,t in tween(a,I[i+1],k): s+=_lin[A]*(1-t)+_lin[B]*t; n+=1
    return ((s/n)**(1/2.2)*255).astype(F)
def rgba(p,f):
    q=files(p,f)
    if q is None: return None
    n=int(q[0].split('of')[-1][:-4]) if 'of' in os.path.basename(q[0]) else 1; L=[]
    for x in q:
        a=rd(x)
        if a.shape[2]==3: return None
        al=a[...,3:].astype(F)/255; L.append(np.concatenate([a[...,:3].astype(F)*al,al*255],-1))
    if n>1 and len(L)>1 and L[0].shape[1]==W:
        U=[x.astype(np.uint8) for x in L]; g=[np.maximum(x[...,:3].max(-1),x[...,3]//2) for x in U]; s=np.zeros_like(L[0]); m=0
        for i in range(len(L)):
            s+=L[i]; m+=1
            if i+1<len(L):
                for A,B,t in tween(U[i],U[i+1],3,g[i],g[i+1]): s+=A.astype(F)*(1-t)+B.astype(F)*t; m+=1
        pm=s/m*(len(L)/n)
    else: pm=sum(L)/n
    if pm.shape[1]!=W: pm=cv2.resize(pm,(W,H),interpolation=cv2.INTER_CUBIC)
    al=np.clip(pm[...,3:],0,255); rgb=np.where(al>1,pm[...,:3]/np.maximum(al/255,1e-3),0); return np.clip(np.concatenate([rgb,al],-1),0,255).astype(np.uint8)
def warp(im,z=1.,dx=0.,dy=0.,rot=0.,c=(540,960)):
    if z==1 and not dx and not dy and not rot: return im
    M=cv2.getRotationMatrix2D(c,rot,z); M[0,2]+=dx; M[1,2]+=dy; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def shift(a,dx,dy,edge=False): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if edge else cv2.BORDER_CONSTANT,borderValue=0)
def pan_blur(im,dx,dy,sh=.5,n=9):
    m=math.hypot(dx,dy)*sh
    if m<3: return im
    n=int(min(17,max(5,m/6))); k=np.zeros((int(m)+3,)*2,F); c=k.shape[0]/2.
    for q in np.linspace(-.5,.5,n*4): cv2.circle(k,(int(round(c+dx*sh*q)),int(round(c+dy*sh*q))),0,1.,-1)
    k/=k.sum(); return cv2.filter2D(im,-1,k,borderType=cv2.BORDER_REPLICATE)
def zoom_blur(im,x,y,r,sh=.5,n=9):
    """r = scale change per frame"""
    if abs(r-1)*W*sh<6: return im
    o=np.zeros_like(im)
    for q in np.linspace(-.5,.5,n): z=r**(q*sh); o+=cv2.warpAffine(im,np.float32([[z,0,x*(1-z)],[0,z,y*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def spin_blur(a,x,y,deg,sh=.5,n=11):
    """a = straight RGBA uint8, turned by deg per frame (clockwise) about x,y"""
    if a is None or abs(deg)*sh<1.2: return a
    pm=a.astype(F); pm[...,:3]*=pm[...,3:]/255; o=np.zeros_like(pm); n=int(min(23,max(7,abs(deg)*sh*1.1)))
    for q in np.linspace(-.5,.5,n): o+=cv2.warpAffine(pm,cv2.getRotationMatrix2D((x,y),-deg*sh*q,1.),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    o/=n; al=o[...,3:]; return np.clip(np.concatenate([np.where(al>1,o[...,:3]/np.maximum(al/255,1e-3),0),al],-1),0,255).astype(np.uint8)
YY,XX=np.mgrid[0:H,0:W].astype(F); VIG=np.clip(1-.42*np.clip((((XX-540)/760)**2+((YY-980)/1240)**2)-.35,0,None),.40,1)[...,None]
def spot(x,y,r,col,k): return np.exp(-(((XX-x)**2+(YY-y)**2)/(2*r*r)))[...,None]*(np.array(col,F)*k)
def smallspot(im,x,y,r,col,k):
    R=int(r*3.2); x0,x1,y0,y1=int(max(0,x-R)),int(min(W,x+R)),int(max(0,y-R)),int(min(H,y+R))
    if x1<=x0 or y1<=y0: return im
    g=np.exp(-(((XX[y0:y1,x0:x1]-x)**2+(YY[y0:y1,x0:x1]-y)**2)/(2*r*r)))[...,None]*(np.array(col,F)*k); im[y0:y1,x0:x1]=screen(im[y0:y1,x0:x1],g); return im
def ring(im,x,y,r,w,col,k):
    d=np.sqrt((XX-x)**2+(YY-y)**2); return screen(im,np.exp(-((d-r)/w)**2)[...,None]*(np.array(col,F)*k))
def line(im,pts,col,k,w=3,glow_=14):
    a=np.zeros((H//2,W//2),np.uint8); p=(np.array(pts)/2*8).astype(np.int32); cv2.polylines(a,[p.reshape(-1,1,2)],False,255,max(1,int(round(w/2.))),cv2.LINE_AA,3); a=cv2.resize(a,(W,H)).astype(F)/255; return screen(im,(a[...,None]*k+blur(a,glow_)[...,None]*k*2.2)*np.array(col,F))
_m=np.random.default_rng(3); MO=_m.random((90,6))
def motes(im,f,k=1.,cols=((255,214,150),(150,226,255)),n=60,split=True):
    for q in MO[:n]:
        t=f/30.; x=(q[0]*1.2-.1+.02*math.sin(t*(.6+q[2])+q[3]*6))*W; y=((q[1]-t*(.012+.03*q[4]))%1.05)*H; s=1.4+3.6*q[5]**3; b=(.35+.65*abs(math.sin(t*(1+q[2]*2)+q[3]*9)))*k*(.25+.6*q[5]); im=smallspot(im,x,y,s,cols[(0 if x<540 else 1) if split else 0],b)
    return im
# ------------------------------------------------ words
_f={}; _t={}
def font(p,s):
    if (p,s) not in _f: _f[p,s]=ImageFont.truetype(p,s)
    return _f[p,s]
def word(s,size,fill=WHITE,sw=None,stroke=(16,10,22),fnt=FT,grad=None,split=None):
    """split=(gold,cyan): left half / right half colours"""
    sw=max(6,int(size*.085)) if sw is None else sw; k=(s,size,fill,sw,stroke,fnt,grad,split)
    if k in _t: return _t[k]
    f=font(fnt,size); b=f.getbbox(s,stroke_width=sw); w,h=int(b[2]-b[0]),int(b[3]-b[1]); im=Image.new('RGBA',(w+6,h+6),(0,0,0,0)); d=ImageDraw.Draw(im); o=(3-b[0],3-b[1]); d.text(o,s,font=f,fill=stroke,stroke_width=sw,stroke_fill=stroke); m=Image.new('L',im.size,0); ImageDraw.Draw(m).text(o,s,font=f,fill=255); g=np.zeros((h+6,w+6,3)); yy=np.linspace(0,1,h+6)[:,None,None]
    if split: x=np.linspace(0,1,w+6)[None,:,None]; q=np.clip((x-.5)*w/22+.5,0,1); g=np.array(split[0])*(1-q)+np.array(split[1])*q+0*yy
    else: c=np.array(fill,float); g=c+(np.clip(c*1.0+34,0,255)-c)*(1-yy)*.9-c*.10*np.clip(yy-.5,0,1)*2+0*np.zeros((1,w+6,1))
    im.paste(Image.fromarray(np.clip(np.broadcast_to(g,(h+6,w+6,3)),0,255).astype(np.uint8)),(0,0),m); a=np.array(im); _t[k]=a; return a
def put(im,a,cx,cy,sc=1.,al=1.,rot=0.,shadow=.6,glowc=None):
    if al<=.01 or sc<=.03: return im
    pm=a.astype(F); pm[...,:3]*=pm[...,3:]/255
    if sc!=1. or rot:
        h,w=a.shape[:2]; Dg=int(math.hypot(w,h)*sc)+6 if rot else 0; nw,nh=(Dg,Dg) if rot else (max(1,int(w*sc+2)),max(1,int(h*sc+2))); M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); M[0,2]+=nw/2-w/2; M[1,2]+=nh/2-h/2; pm=cv2.warpAffine(pm,M,(nw,nh),flags=cv2.INTER_LINEAR if sc>.6 else cv2.INTER_AREA)
    P=34; pm=cv2.copyMakeBorder(pm,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0,0)); A=pm[...,3:]/255; h,w=pm.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return im
    q=(slice(y0-y,y1-y),slice(x0-x,x1-x)); s=im[y0:y1,x0:x1]
    if shadow: sh=cv2.GaussianBlur(np.roll(A[...,0],9,0),(0,0),10)[...,None]*shadow*al; s=s*(1-sh[q])
    if glowc is not None: s=screen(s,cv2.GaussianBlur(A[...,0],(0,0),13)[...,None][q]*np.array(glowc,F)*.75*al)
    im[y0:y1,x0:x1]=s*(1-A[q]*al)+pm[...,:3][q]*al; return im
def say(im,f,a,b,s,size,cy,fill=WHITE,cx=540,split=None,pop=True,out=4,shake=0.,rot=0.,glowc=None,maxw=1000,fnt=FT):
    if not a<=f<b: return im
    w=word(s,size,fill,split=split,fnt=fnt); k=min(1.,maxw/w.shape[1]); g=f-a; e=(.55+.45*back(min(1,(g+1)/6.),2.4)) if pop else 1.; al=min(1,(g+1)/2.5) if pop else 1.; al*=min(1.,(b-f)/float(out)) if out else 1.; j=(shake*nz1(f*1.7,1),shake*nz1(f*1.9,5)); return put(im,w,cx+j[0],cy+j[1],k*e,al,rot,glowc=glowc)
def rrect(w,h,r,fill,outline=None,ow=0):
    k=('r',w,h,r,fill,outline,ow)
    if k in _t: return _t[k]
    S=3; im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=fill,outline=outline,width=ow*S); a=np.array(im.resize((w,h),Image.LANCZOS)); _t[k]=a; return a
def grade(im,sat=1.10,con=1.0,cool=1.0):
    x=np.clip(im,0,255)/255; l=(x@np.array([.299,.587,.114],F))[...,None]; x=l+(x-l)*sat; s=x*x*(3-2*x); x=x*(1-.30*con)+s*.30*con; sh=np.clip(1-l*2.4,0,1); hi=np.clip(l*1.6-.6,0,1); x=x+sh*np.array([-.010,.002,.022],F)*cool+hi*np.array([.012,.004,-.012],F); return np.clip(x,0,1)*255
def finish(im,f,vig=1.,grain=2.2):
    im=im*(VIG if vig==1 else 1-(1-VIG)*vig); n=np.random.default_rng(f).normal(0,grain,(H//2,W//2)).astype(F); im=im+cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; return np.clip(im,0,255).astype(np.uint8)
# ------------------------------------------------ the living half and the ghost half
def ghost_over(bg,g,t,k=1.,**kw):
    if g is None: return bg
    pm,o,al=duo(g,t,**kw); return over(screen(bg,glow(al,CY,k1=.42,k2=.34)*k),pm*k,o*k)
def half(A,G,al,f,cx=540.,w=7.):
    """left half A, right half G, joined by a wavering seam of light"""
    t=f/30.; y=YY[:,0]; c=cx+10*np.sin(y/44+t*5)+6*np.sin(y/17-t*8.5)+3*np.sin(y/7.3+t*13); d=XX-c[:,None]; m=np.clip(d/w+.5,0,1)[...,None]; im=A*(1-m)+G*m; a=blur(al,5); s=np.exp(-(d/4.5)**2)*a; im=screen(im,s[...,None]*np.array([255,252,240],F)+np.exp(-(d/26)**2)[...,None]*a[...,None]*np.array([150,170,200],F)*.55); return im
def shot1(f):
    t=f/30.; A=pic('om',f)
    if 22<=f<84:
        g=rgba('oghost',f); B=pic('obg',f); al=(g[...,3].astype(F)/255) if g is not None else np.zeros((H,W),F); G=ghost_over(B,g,t); im=half(A,G,al,f)
    else: im=A
    im=bloom(im,196,k=(.26,.26)); fl=math.exp(-(f-20)/2.6)*(f>=20)+.8*math.exp(-(f-87)/1.6)*(f>=87); im=screen(im,np.array([255,236,200],F)*.55*fl) if fl>.02 else im; im=motes(im,f,.9)
    sh=10*math.exp(-(f-20)/3.)*(f>=20)+13*math.exp(-(f-87)/2.)*(f>=87)+sum(6*math.exp(-(f-q)/1.6)*(f>=q) for q in (5,13)); im=warp(im,1+.0012*sh,sh*nz1(f*2.1,2),sh*nz1(f*2.4,8)); im=finish(grade(im),f)
    im=im.astype(F); im=say(im,f,0,35,"DON'T OPEN",176,262,RED,shake=3,pop=False,out=3,glowc=(120,20,10)); im=say(im,f,0,35,'THIS BOX',150,430,WHITE,shake=3,pop=False,out=3)
    im=say(im,f,37,77,'THIS CAT IS',92,196); im=say(im,f,40,77,'ALIVE.',164,332,GOLD,cx=262,glowc=(150,90,10)); im=say(im,f,52,77,'AND DEAD.',128,336,CYAN,cx=770,glowc=(10,90,130),maxw=500)
    return end_you(im,f)
def end_you(im,f): im=say(im,f,79,112,'AT THE END,',92,142); return say(im,f,82,112,'YOU OPEN IT.',138,260,(255,226,120))
def shot2(f):
    im=pic('om',f); im=bloom(im,214,k=(.16,.16)); im=motes(im,f,.5,((255,240,205),)*2,40); g=f-116
    if 0<=g<16:   # dust kicked out by the landing
        for i in range(16): a=i*2.4; r=(60+i*9)*(1-math.exp(-g/4.)); im=smallspot(im,540+(330+r)*(1 if i%2 else -1)*(.75+.02*i),1395-18*math.sin(a)*g/6.-r*.10,16+g*1.5,(255,226,190),.34*(1-g/16.))
    sh=9*math.exp(-g/2.)*(g>=0); im=warp(im,1.,0,sh*math.cos(g*2.2)); im=finish(grade(im,1.06,.9),f,.8).astype(F)
    if 90<=f<96: im=im*(1-(96-f)/6.*.0)+0; 
    return end_you(im,f)
ATOM=(-.62,.45,4.62); DIAL=(.66,.475,3.47); TUBE=(-.01,.60,4.32); MAG=(.30,.52,2.75); FLSK=(-.02,.42,2.36); HAM=(-.02,.42,2.50)
def burst(im,x,y,g,col=(255,230,150),n=18,R0=60,R1=430):
    u=1-math.exp(-g/3.); k=math.exp(-g/4.)
    if k<.03: return im
    a=np.zeros((H//2,W//2),np.uint8)
    for i in range(n): th=i*2*math.pi/n+.21*(i%3); r0=(R0+(R1-R0)*u*.82)*(1+.12*(i%2)); r1=(R0+(R1-R0)*u)*(1+.18*(i%3)); p=(np.array([[x+r0*math.cos(th),y+r0*math.sin(th)],[x+r1*math.cos(th),y+r1*math.sin(th)]])/2*8).astype(np.int32); cv2.line(a,tuple(map(int,p[0])),tuple(map(int,p[1])),255,max(1,int(5*k+1)),cv2.LINE_AA,3)
    a=cv2.resize(a,(W,H)).astype(F)/255; return screen(im,(a+1.6*blur(a,10))[...,None]*np.array(col,F)*k)
def camblur(im,f,p='im'):
    q=.11 if many(p,f) else .5     # frames drawn at several moments only need the small gaps filled
    L=INS.view(f)[1]; p=(L[0],.8,L[2]); x0,y0,s0=proj(f-.5,p); x1,y1,s1=proj(f+.5,p); return zoom_blur(pan_blur(im,x1-x0,y1-y0,q),(x0+x1)/2,(y0+y1)/2,s1/s0,q)
def shot3(f):
    t=f/30.; im=camblur(pic('im',f),f); 
    if 292<=f<315: im=ghost_over(im,rgba('idead',f),t,k=ez((f-291)/6.))
    im=bloom(im,204,k=(.20,.20)); im=motes(im,f,.55,((255,226,180),)*2,46)
    if 222<=f<240:
        g=f-222; x,y,s=proj(f,ATOM); im=screen(im,spot(x,y,150+40*g,(255,240,205),1.15*math.exp(-g/2.2))); im=burst(im,x,y,g); 
        for k,w in ((0,1.),(3,.6)): r=(g-k)*44; im=ring(im,x,y,r,9,(255,236,180),.8*w*math.exp(-max(0,g-k)/4.)) if g>k else im
        if g<7:
            a=V3(ATOM); b=V3(TUBE); u0,u1=max(0,g/5.-.45),min(1,g/5.+.06); pts=[proj(f,a.lerp(b,u)+V3((0,0,.10*math.sin(u*math.pi))))[:2] for u in np.linspace(u0,u1,9)]; im=line(im,pts,(255,225,130),1.0,9)
        if g>=5: tx,ty,_=proj(f,TUBE); im=smallspot(im,tx,ty,34,(255,214,120),1.1*math.exp(-(g-5)/2.))
    if 228<=f<236: u=(f-228)/7.; W0=[V3(p)+V3((.66,.72,2.98)) for p in ((-.30,-.08,1.12),(-.12,-.10,1.10),(.02,-.12,1.12),(.10,-.10,1.0),(.12,-.2,.7),(.0,-.25,.55))]; j=u*5; i=min(4,int(j)); p=W0[i].lerp(W0[i+1],j-i); x,y,_=proj(f,p); im=smallspot(im,x,y,15,(255,240,190),1.2); im=smallspot(im,x,y,46,(255,190,90),.5)
    if 243<=f<249: x,y,_=proj(f,MAG); im=burst(im,x,y,(f-243)*1.4,(190,225,255),9,10,90)
    sh=0
    if f>=250 and f<315:
        g=f-250; x,y,_=proj(f,HAM); fl=math.exp(-g/2.4); im=screen(im,spot(x,y,240,(215,255,215),.95*fl)); im=burst(im,x,y,g*1.1,(215,255,220),22,60,620); sh=17*math.exp(-g/3.)
        w=min(1,g/6.)*(1-seg(f,280,292)); ab=1.8+7*math.exp(-g/4.)
        if w>0: im=np.dstack([shift(im[...,0],-ab*w,0,True),im[...,1],shift(im[...,2],ab*w,0,True)]); im=im*(1-.34*w*np.clip(((XX-540)/620)**2+((YY-960)/1050)**2-.35,0,1)[...,None])
    if 222<=f<230: sh=8*math.exp(-(f-222)/2.)
    if f<222: sh=2.2*ez(seg(f,196,221))
    im=warp(im,1+.0016*sh,sh*nz1(f*2.3,3),sh*nz1(f*2.7,6)); im=finish(grade(im),f).astype(F)
    if 222<=f<236: x,y,_=proj(f,ATOM); g=f-222; im=put(im,word('POP!',150,(255,214,70)),x+235,y-250,.4+.72*back(g/5.,2.6),1-ez((g-9)/4.),10+3*math.sin(g))
    im=say(im,f,140,183,'INSIDE THE BOX:',78,176); im=say(im,f,144,183,'1 RADIOACTIVE ATOM',118,290,(190,238,255)); im=say(im,f,186,220,'50% CHANCE',156,220,split=(GOLD,CYAN)); im=say(im,f,192,220,'IT DECAYS',112,356)
    im=say(im,f,226,314,'IF IT DOES…',104,206 if f<292 else int(206-22*ez((f-292)/5.)),out=0); im=say(im,f,296,315,'DEAD COSMO',142,322,CYAN,glowc=(10,90,130),out=0); return im
def shot3b(f):
    if f<325:   # the tape runs back
        g=f-315; one=lambda s: ghost_over(pic('im',s),rgba('idead',s),s/30.) if s>=292 else pic('im',s); s=int(round(313-g*9.6)); im=one(s)*.62+one(min(313,s+5))*.38
        im=grade(bloom(im,205)); q=np.random.default_rng(f); 
        for _ in range(7): y=int(q.random()*H); h=int(20+q.random()*110); im[y:y+h]=np.roll(im[y:y+h],int(q.normal()*46),1)
        im=np.dstack([shift(im[...,0],-13,0,True),im[...,1],shift(im[...,2],13,0,True)]); im*=(.80+.20*np.sin(YY*math.pi/2.5))[...,None]; b=int((g*330)%H); im[b:b+46]=np.clip(im[b:b+46]*1.5+34,0,255); im=finish(im,f,1.,9).astype(F)
        k=word('REWIND',92,WHITE); im=put(im,k,470,214,1.,1.); 
        for i in range(2): p=np.array([[760+i*62,172],[760+i*62,256],[700+i*62,214]],np.int32); cv2.fillPoly(im,[p],(255,255,255),cv2.LINE_AA)
        return im
    im=pic('im',f); im=bloom(im,206,k=(.20,.20)); im=motes(im,f,.55,((255,226,180),)*2,46); im=finish(grade(im),f).astype(F); im=say(im,f,325,345,"IF IT DOESN'T…",104,184,out=0); return say(im,f,331,345,'ALIVE COSMO',142,322,GOLD,glowc=(150,90,10),out=0)
def shot4(f):
    im=pic('om',f); im=bloom(im,200,k=(.24,.24)); im=motes(im,f,.7,n=50); sh=sum(7*math.exp(-(f-q)/1.6)*(f>=q) for q in (360,364,370,374)); im=warp(im,1.,sh*nz1(f*2.,1)*.5,sh*math.cos(f*2.3)); dk=ez(seg(f,382,389)); im=finish(grade(im),f).astype(F)*(1-dk); return say(im,f,360,388,'NOBODY IS LOOKING.',116,300,out=5)
# ------------------------------------------------ both
BEAT=[(404,ATOM,'ATOM: BOTH',148),(444,DIAL,'DETECTOR: BOTH',152),(470,HAM,'HAMMER: BOTH',160),(490,FLSK,'POISON: BOTH',168),(508,(-.02,-.1,1.5),'COSMO: BOTH!',186)]
def needle(im,f,a,col,k):
    x,y,s=proj(f,(DIAL[0],DIAL[1],DIAL[2]-.07)); th=math.radians(-52+104*a); L=.285*s; tip=(x+L*math.sin(th),y-L*math.cos(th)); return line(im,[(x-.05*s*math.sin(th),y+.05*s*math.cos(th)),tip],col,k,.020*s,12)
def atom2(im,f,k2):
    """orbits, probability cloud and the outgoing wave of the decayed half"""
    x,y,s=proj(f,ATOM); t=f/30.; g=f-404
    if y<-700: return im
    d=np.sqrt((XX-x)**2+(YY-y)**2)/s; th=np.arctan2(YY-y,XX-x)
    for i in range(3):
        a=np.linspace(0,2*np.pi,70); R=.235; p=t*(3.2+i*.6)+i*2.1; rot=i*math.pi/3; e=.34; X=R*np.cos(a); Yv=R*np.sin(a)*e; pts=np.stack([x+(X*math.cos(rot)-Yv*math.sin(rot))*s,y+(X*math.sin(rot)+Yv*math.cos(rot))*s],-1); im=line(im,pts,(150,220,255),.34,3,7); q=(R*math.cos(p),R*e*math.sin(p)); im=smallspot(im,x+(q[0]*math.cos(rot)-q[1]*math.sin(rot))*s,y+(q[0]*math.sin(rot)+q[1]*math.cos(rot))*s,.022*s,(225,245,255),1.3)
    if g>=0:
        r=min(3.2,.085*g); cl=np.exp(-((d-.17)/.10)**2)*(1+.4*np.sin(th*3+t*4))*.34; im=screen(im,cl[...,None]*np.array(GOLD,F)*(1-seg(f,436,452))); wv=np.clip(np.sin((d*9.5-t*13)*1.0),0,1)**3*np.exp(-d*.62)*(d<r)*np.clip((r-d)*4,0,1)*np.clip(d*7-.8,0,1); im=screen(im,wv[...,None]*np.array(CYAN,F)*.78*k2)
    return im
def shot5(f):
    t=f/30.; B=camblur(pic('ibg',f),f,'ibg'); A=rgba('ialive',f); G=rgba('idead',f); dim=.50+.30*(1-ez(seg(f,390,404))); im=B*dim; last=max([b[0] for b in BEAT if b[0]<=f] or [0]); g=f-last; hit=math.exp(-g/2.6) if last else 0.
    _,yh,_=proj(f,(0,.4,{0:9.,404:4.2,444:3.05,470:1.95,490:1.95,508:-.5}[last])); yr=yh if last else -200.   # how far down the split has travelled
    wob=(5+16*hit)*(1 if last else 0); swap=.5+.5*math.sin(t*9.)
    if A is not None:
        a=A.astype(F); al=a[...,3]/255; 
        if f>=506: q=np.clip((YY-560)/140,0,1); al=al*(.25+.75*q); a[...,3]=al*255
        m=np.clip((yr-YY)/60+.5,0,1); sx=-wob*(1+.4*math.sin(t*7)); al2=shift(al,sx,0); c=shift(a[...,:3]*al[...,None],sx,0); gold=al2*m; rim=np.clip(1-blur(al2,9),0,1)*al2*2.; k=.80+.20*swap; op=al2*np.where(m>.5,(.60+.22*swap) if f<508 else (.62+.36*swap),1.); im=screen(im,glow(gold,GO,k1=.42,k2=.30)); im=im*(1-op[...,None])+c*(op/np.maximum(al2,1e-3))[...,None]*(1.0*(1-m[...,None])*.75+m[...,None]*k*np.array([1.10,.98,.78],F)); im=screen(im,(rim*m)[...,None]*np.array(GOLD,F)*.8)
    if G is not None and last:
        gg=G.copy(); m=np.clip((yr-YY)/60+.5,0,1); gg[...,3]=(gg[...,3]*m).astype(np.uint8); gg=np.dstack([shift(gg[...,i],wob*(1+.4*math.sin(t*6.3+1)),0) for i in range(4)]); im=ghost_over(im,gg,t,k=(.74+.26*(1-swap)) if f<508 else (.40+.52*(1-swap)),shimmer=3.,op=.66)
    if f<452: im=atom2(im,f,1-.4*seg(f,436,450))
    if 436<=f<508 and last>=404:
        im=needle(im,f,.02+.02*nz1(t*9),GOLD if last>=444 else (60,40,30),.85 if last>=444 else .5)
        if last>=444: im=needle(im,f,1+.02*nz1(t*31),CYAN,.85)
    if last: x,y,_=proj(f,[b[1] for b in BEAT if b[0]==last][0]); im=screen(im,spot(x,y,260,(255,246,232),.75*hit)); im=ring(im,x,y,40+g*62,16,(255,240,215),.75*math.exp(-g/5.)); im=ring(im,x,y,20+g*48,12,CYAN,.6*math.exp(-g/6.))
    im=bloom(im,196,k=(.24,.24)); im=motes(im,f,.8,n=54); sh=9*hit; im=warp(im,1+.010*hit,sh*nz1(f*2.1,3),sh*nz1(f*2.6,7)); im=finish(grade(im,1.12),f).astype(F)*min(1,(f-388)/6.)
    im=say(im,f,392,404,'DID IT DECAY?',132,300,out=2)
    # one big word stays, only the question above it changes
    if last:
        im=put(im,word('BOTH!' if f>=508 else 'BOTH',222 if f>=508 else 206,split=(GOLD,CYAN)),540,362,(.5+.5*back((f-403)/5.,2.4))*(1+.17*math.exp(-g/3.)),1.,2.2*math.sin(g*1.3)*math.exp(-g/4.),glowc=(70,80,90))
        for (a,s,z),b in zip(((404,'UNTIL YOU LOOK…',104),(444,'DETECTOR?',112),(470,'HAMMER?',116),(490,'POISON?',120),(508,'COSMO?',126)),(444,470,490,508,540)):
            if a<=f<b: im=put(im,word(s,z,WHITE),540,206,.6+.4*back((f-a+1)/4.,2.6),1.)
    return im
@nb.njit(parallel=True,fastmath=True)
def swirl(h,w,cx,cy,R,ph,t,k,out,calm):
    for j in nb.prange(h):
        for i in range(w):
            x=(i-cx)/R; y=-(j-cy)/R; r=np.sqrt(x*x+y*y); a=np.arctan2(y,x)
            # rotate so that the living cat's lobe sits at (0,.5)
            q=ph+np.pi*.5; c=np.cos(q); s=np.sin(q); u=x*c-y*s; v=x*s+y*c
            g=1. if u<0 else 0.; e=min(1.,abs(u)*26)
            d1=np.sqrt(u*u+(v-.5)**2); d2=np.sqrt(u*u+(v+.5)**2)
            if d1<.5: g=1.; e=min(1.,(.5-d1)*26) if u>=0 else 1.
            if d2<.5: g=0.; e=min(1.,(.5-d2)*26) if u<0 else 1.
            sp=np.sin(a*3+np.log(r+.05)*7.5+ph*3)*.5+.5; sp2=np.sin(a*7-np.log(r+.04)*11+ph*2-t*3)*.5+.5; fil=.40+.42*sp*sp+.30*sp2*sp2*sp2
            disc=1/(1+np.exp((r-1.)*30)); g=g*disc+(1-disc)*(1/(1+np.exp(u*5.))); halo=np.exp(-max(0.,r-1.)*2.6)*.42*(.5+.5*sp); m=(disc*fil*(.62+.38*e)+(1-disc)*halo)*k; edge=np.exp(-((r-1.)*34)**2)*.8*k*(1-calm)
            if calm>0: wv=.5+.5*np.sin(np.sqrt((x+.42)**2+(y-.05)**2)*30-t*9)*np.sin(np.sqrt((x-.42)**2+(y-.05)**2)*30-t*9); m=m*(1-calm)+calm*k*np.exp(-r*r*.62)*(.30+.34*wv*wv); g=g*(1-calm)+calm/(1+np.exp(x*6.5))
            for z,(ga,cb) in enumerate(((255.,24.),(158.,150.),(34.,226.))): out[j,i,z]=min(255.,(g*ga+(1-g)*cb)*m+edge*235)
def shot6(f):
    t=f/30.; g=f-540; A=rgba('ialive',f); G=rgba('idead',f); keep=1-ez(seg(f,578,600)); im=pic('ibg',min(f,552))*.50*keep if keep>0 else np.zeros((H,W,3),F); x,y,s=proj(f,(0,-.10,1.45)); u=seg(g,46,134); ph=2*math.pi*2*CH(u); k=ez(seg(f,584,610)); calm=ez(seg(f,664,684)); near=ez(seg(f,686,709)); du=lambda q: 2*math.pi*2*CH(seg(q,46,134)); deg=math.degrees(du(g+.5)-du(g-.5)); A=spin_blur(A,x,y,deg,.26); G=spin_blur(G,x,y,deg,.26)
    if k>0:
        o=np.zeros((H//2,W//2,3),F); r=(.70+.16*ez(seg(g,46,58)))*2.05; swirl(H//2,W//2,x/2,y/2,r*s/2,ph,t,k*(.50+.10*math.sin(t*5)),o,calm); im=screen(im,cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)); im=motes(im,f*3 if calm<.5 else f,1.2*k,n=80)
    if near>0: im=screen(im,spot(540,y-.10*s,60+150*near,(255,250,236),.85*near**2))
    def dead(im):
        if G is None: return im
        im=im*(1-.45*(blur(G[...,3].astype(F)/255,8)*k)[...,None]); return ghost_over(im,G,t,shimmer=3.,op=.84,k=1.)
    def alive(im):
        if A is None: return im
        al=A[...,3].astype(F)/255; im=screen(im*(1-.25*al[...,None]*k),glow(al,GO,k1=.40,k2=.30)); rim=np.clip(1-blur(al,8),0,1)*al*1.9; im=im*(1-al[...,None])+A[...,:3].astype(F)*al[...,None]*np.array([1.06,1.0,.92],F); return screen(im,rim[...,None]*np.array(GOLD,F)*.62)
    ov=1-ez(seg(g,3,14))
    if ov>0: a=alive(im.copy()); b=dead(im.copy()); w=.5+.5*math.sin(t*9)*.6; j=shift; im=a*w+b*(1-w) if ov>=1 else (lambda full,mix: mix*ov+full*(1-ov))(dead(alive(im)),a*w+b*(1-w))
    else: im=dead(alive(im))
    if 709<=f: q=f-709; im=screen(im,spot(540,y-.10*s,120+170*q,(255,252,242),1.6)); im=ring(im,540,y-.10*s,q*150,40,(255,240,210),.9)
    im=bloom(im,200,k=(.26,.28)); sh=11*math.exp(-abs(f-576)/7.)*(573<=f<592); im=warp(im,1+.05*ein2(seg(f,690,709)),sh*nz1(f*2.7,1),sh*nz1(f*3.1,4)); im=finish(grade(im,1.10),f,.8).astype(F)
    if f>=709: w=ez(seg(f,709,716)); im=im*(1-w)+np.array([255,250,238],F)*w
    if 573<=f<590:
        for sx,q in ((-1,'AAAH!'),(1,'AAAH!')): im=put(im,word(q,120,GOLD if sx<0 else CYAN),540+sx*262,430+8*nz1(f*2.,sx),.5+.5*back((f-572)/4.,2.6),1-ez((f-585)/4.),-sx*9+3*nz1(f*3.,sx+2))
    im=say(im,f,602,668,'1 CAT.',150,224); return say(im,f,614,668,'2 REALITIES.',138,372,split=(GOLD,CYAN))
def ein2(x): return x*x
OPS=[(720,1),(758,0),(782,0),(798,1),(809,1),(816,0),(821,1)]
def answer(im,f,a,al,y=1156,size=190,pop=True):
    s,c,gc=('ALIVE!',GOLD,(150,90,10)) if al else ('DEAD!',CYAN,(10,90,130)); k=.5+.5*back((f-a+1)/5.,2.6) if pop else 1.; return put(im,word(s,size,c),540,y,k,1.,glowc=gc)
def tally(im,f):
    a=sum(1 for q,l in OPS if q<=f and l); d=sum(1 for q,l in OPS if q<=f and not l)
    for x,n,s,c in ((292,a,'ALIVE',GOLD),(690,d,'DEAD',CYAN)): im=put(im,rrect(372,118,34,(16,12,26,215),c+(255,),6),x,1392,1.,1.,shadow=.4); im=put(im,word(s,62,c,6),x-58,1392,1.,1.,shadow=0); im=put(im,word(str(n),88,WHITE,7),x+118,1392,1.,1.,shadow=0)
    return im
def shot7(f):
    t=f/30.; i=max(j for j,o in enumerate(OPS) if f>=o[0]); a,al=OPS[i]; im=pic('om',f) if al else pic('obg',f)
    if f==755:      # the glass touches the front for one frame: take that patch from the next one
        m=np.zeros((H,W),F); cv2.ellipse(m,(540,1090),(150,88),0,0,360,1.,-1); m[:1022]=0; m=blur(m,9)[...,None]; im=im*(1-m)+pic('om',756)*m
    if not al:
        q=rgba('oghost',f)
        if q is not None and f==778: q=q.copy(); q[850:,:,3]=0      # a paw would show through the closing lid
        im=ghost_over(im,q,t)
    if i>=3: im=im*(1-.17*math.exp(-(f-a)/2.2))      # quick cuts: same brightness, no flashing
    im=bloom(im,200,k=(.24,.24)); g=f-a; fl=math.exp(-g/(3. if i==0 else 1.5)); im=screen(im,np.array([255,244,222] if al else [214,244,255],F)*(.95 if i==0 else .30 if i<3 else .03)*fl); im=motes(im,f,.8,((255,214,150),)*2 if al else ((150,226,255),)*2); im=warp(im,1+.018*fl); im=finish(grade(im),f).astype(F)
    if i==0 and f<726: im=im+(np.array([255,250,238],F)-im)*(1-ez((f-719)/7.))
    im=say(im,f,722,757,'YOU LOOK…',104,196,out=3); im=say(im,f,732,757,'1 ANSWER.',150,330,out=3); im=say(im,f,760,824,'50 / 50',170,270,split=(GOLD,CYAN),out=0); cl=5 if i<2 else 3 if i==2 else 0; nx=(OPS+[(825,0)])[i+1][0]
    if f>=a+1 and f<nx-cl: im=answer(im,f,a+1,al)
    return tally(im,f)
_s8={}
def lum(x): x=np.clip(x,0,255)/255; return (np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722],F))
def shot8(f):
    """alternate frames: alive / ghost. Everything away from the cat is the same picture in both, and both cats are equally bright, so it shimmers instead of flashing"""
    t=f/30.; g=f-825; al=g%2==0; z=1+.045*ez(g/134.)
    if 'bg' not in _s8:
        _s8['bg']=pic('obg',826); a=np.zeros((H,W),F); cv2.ellipse(a,(540,770),(330,330),0,0,360,1.,-1); cv2.rectangle(a,(215,860),(890,1075),1.,-1); cv2.rectangle(a,(330,400),(750,700),1.,-1); _s8['m']=np.clip(blur(a,34),0,1)[...,None]
        fr=[q for q in (825,855,885,915,945)]; w=_s8['m'][...,0]; LA=np.mean([(lum(pic('om',q))*w).sum() for q in fr]); LG=[]
        for k in (.8,1.,1.25): LG.append(np.mean([(lum(ghost_over(_s8['bg'],rgba('oghost',q+1),t)*(k))*w).sum() for q in fr]))
        _s8['k']=float(np.clip(np.interp(LA,LG,(.8,1.,1.25)),.7,1.35)); print('ghost gain for the pause shot',round(_s8['k'],3),file=sys.stderr)
    B,M=_s8['bg'],_s8['m']; X=pic('om',f) if al else ghost_over(B,rgba('oghost',f),t,shimmer=1.2)*(1+(_s8['k']-1)*M); im=B+(X-B)*M
    im=bloom(im,204,k=(.20,.20)); im=motes(im,f,.7); im=warp(im,z,c=(540,1010)); im=finish(grade(im),f,grain=1.2).astype(F); im=answer(im,f,825,al,1130,190,False)
    im=say(im,f,826,960,'YOUR TURN!',80,140,(255,226,120),out=0); p=1+.035*math.sin(g*.42); im=put(im,word('PAUSE / HOLD',142,WHITE),540,248,p*min(1.,(g+1)/5.),1.); im=put(im,word('TO OPEN THE BOX',98,WHITE),540,366,min(1.,(g+1)/6.),1.)
    if f>=843:
        q=.5+.5*back((f-842)/7.,2.2); a=word('SHARE THIS WITH A FRIEND',80,(255,214,80),7); b=word('DID THEY GET THE SAME CAT?',76,WHITE,6); im=put(im,rrect(836,214,44,(20,14,34,236),(255,206,60,255),8),490,1356,q,1.); im=put(im,a,490,1312,q*760/a.shape[1],1.,shadow=0); im=put(im,b,490,1402,q*740/b.shape[1],1.,shadow=0)
    return im
def proj9(f,p):
    c,L,ln=OUT.cam9(f); w=(L-c).normalized(); r=w.cross(V3((0,0,1))).normalized(); u=r.cross(w); q=V3(p)-c; z=q.dot(w); s=ln/36*1920; return 540+q.dot(r)/z*s,960-q.dot(u)/z*s
def tilt_blur(im,f):
    """the camera looks up quickly: blur along the way the far wall moves"""
    if many('om',f): return im
    c,L,_=OUT.cam9(f); p=c+(L-c)*1.0; x0,y0=proj9(f-.5,p); x1,y1=proj9(f+.5,p); return pan_blur(im,x1-x0,y1-y0,.5)
def shot9(f):
    g=f-960; t=f/30.; im=pic('om',f); U=lambda q: math.exp(math.log(12.)*_g['pch'](q,[(0,0),(12,.018),(32,.120),(60,.150),(72,.27),(82,.62),(94,.86),(107,.965),(119,1.),(120,1.)])); im=zoom_blur(im,540,1000,U(g-.5)/U(g+.5)) if g>64 and not many('om',f) else tilt_blur(im,f) if g>1 else im; im=bloom(im,200,k=(.24,.24)); im=motes(im,f if f<1030 else f-1080,.9); sh=15*math.exp(-(f-964)/3.)*(f>=964)+20*math.exp(-(f-982)/5.)*(f>=982)+16*math.exp(-(f-1027)/3.)*(f>=1027)+sum(6*math.exp(-(f-q)/1.6)*(f>=q) for q in (1060.8,1068.8,1076.8)); im=warp(im,1+.0012*sh,sh*nz1(f*2.1,2),sh*nz1(f*2.4,8)); im=finish(grade(im),f).astype(F)
    im=say(im,f,988,1024,'WHO IS LOOKING',124,818,out=3); im=say(im,f,994,1024,'AT YOU?',196,986,split=(GOLD,CYAN),out=3); im=say(im,f,1068,1080,"DON'T OPEN",176,262,RED,shake=3,out=0,glowc=(120,20,10)); return say(im,f,1071,1080,'THIS BOX',150,430,WHITE,shake=3,out=0)
def compose(f):
    im=(shot1 if f<90 else shot2 if f<135 else shot3 if f<315 else shot3b if f<345 else shot4 if f<390 else shot5 if f<540 else shot6 if f<720 else shot7 if f<825 else shot8 if f<960 else shot9)(f); return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    D=sys.argv[2]
    if sys.argv[1]=='s':
        ii=[int(x) for x in sys.argv[4].split(',')]; c=int(sys.argv[5]); s=float(sys.argv[6]); ims=[cv2.resize(compose(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in ii]; ims+=[ims[0]*0]*((-len(ims))%c); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(ims[k:k+c]) for k in range(0,len(ims),c)])[...,::-1],[1,90])
    else:
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; crf=sys.argv[7] if len(sys.argv)>7 else '17'; tmp=out.replace('.mp4','.part.mp4')
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(30/st),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30','-video_track_timescale','30000',tmp],stdin=subprocess.PIPE)
        for f in range(a,b,st): p.stdin.write(compose(f).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(tmp,out)
