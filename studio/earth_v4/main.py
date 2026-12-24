import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from rd import *
FPS,DUR=30,30.0; NF=900; D='/home/claude/ev4/data/'
def cl(x,a=0.,b=1.): return a if x<a else b if x>b else x
def seg(t,a,b): return cl((t-a)/(b-a))
def ss(x): x=cl(x); return x*x*(3-2*x)
def ein(x): x=cl(x); return x*x*x
def eout(x): x=cl(x); return 1-(1-x)**3
def back(x,s=1.7): x=cl(x)-1; return x*x*((s+1)*x+s)+1
def lerp(a,b,u): return a+(b-a)*u
def hx(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def ry(p,a):
    c,s=math.cos(a),math.sin(a); x,y,z=p; return np.array([c*x+s*z,y,-s*x+c*z])
SHOT=[(0,'A'),(3.0,'B'),(8.0,'C'),(12.5,'D1'),(15.5,'D2'),(18.0,'E'),(22.0,'F'),(28.0,'G')]
def shot(t):
    k=SHOT[0]
    for s in SHOT:
        if t>=s[0]-1e-6: k=s
    return k
F_={}
def font(n,s):
    if (n,s) not in F_: F_[n,s]=ImageFont.truetype(D+n+'.ttf',s)
    return F_[n,s]
T30=('jersey-15-400',30); T20=('jersey-10-400',20); T8=('press-start-2p-400',8)
def tw(s,f): return int(round(font(*f).getlength(s)))
NAVY,INK,CREAM,MINT,CORAL,GOLD,CYAN=[hx(c) for c in ('#10143a','#070820','#fff4d6','#7ef0c8','#ec4a46','#ffc83d','#7fe7ff')]
class C:  # tiny canvas on the pixel grid
    def __init__(s,a): s.a=a; s.im=Image.fromarray(a); s.d=ImageDraw.Draw(s.im); s.d.fontmode='1'
    def text(s,x,y,t,f,c,sh=None):
        if sh is not None:
            for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(1,1),(-1,1),(0,2),(1,2)): s.d.text((x+dx,y+dy),t,font=font(*f),fill=sh)
        s.d.text((x,y),t,font=font(*f),fill=c)
    def box(s,l,t,r,b,fill,edge=None):
        s.d.rectangle((l+1,t,r-1,b),fill=edge or INK); s.d.rectangle((l,t+1,r,b-1),fill=edge or INK)
        s.d.rectangle((l+1,t+1,r-1,b-1),fill=fill)
    def spr(s,im,x,y): s.im.paste(Image.fromarray(im[...,:3]),(int(round(x)),int(round(y))),Image.fromarray(im[...,3]))
    def out(s): return np.array(s.im)
from spr import pod, cosmo
_pc={}
def podspr(e,ph,heat):
    k=(e,int(ph*8)%8,round(heat*4)/4)
    if k not in _pc: _pc[k]=pod(k[0],k[1]/8,k[2])
    return _pc[k]
# ------------------------------------------------------------------ cameras and scenes
W0=2*math.pi/DUR; SPIN0=-.30
def spinA(t): return SPIN0+W0*(t if t<15 else t-DUR)
SUN_A=(-.45,.62,.70)
def camA(t):
    if t<15: z=lerp(1.0,1.13,ss(seg(t,.4,2.1))); z*=math.exp(1.9*ein(seg(t,2.1,3.0)))
    else: z=1.0
    push=ein(seg(t,2.1,3.0)) if t<15 else 0
    return cam((0,.955*push,0),45,26,5.2,5.2*151*z,cx=180,cy=lerp(400,345,push))
OFF=(-.075,-.035,.0)
def piece_dir(c,s):
    d=.80*c['r']+.42*c['u']-.45*c['f']; d/=np.linalg.norm(d); return ry(d,-s)
def scA(t):
    c=camA(t); s=spinA(t); p={0:0,1:s,4:OFF[0],5:OFF[1],6:OFF[2],7:1,11:t if t<15 else t-DUR,12:.0016,13:20+t*30}
    if t<15:
        po=1.05*back(seg(t,.5,1.15),1.3)+.12*seg(t,1.1,2.1)+2.2*ein(seg(t,2.0,2.9)); st=.44*back(seg(t,.62,1.35),1.6)
    else: po=0; st=0
    run=lerp(0,2.6,ss(seg(t if t<15 else t-DUR,-.75,.46))); hot=1
    d=piece_dir(c,s); p.update({2:max(0,po),3:max(0,min(st,max(po,0)/2.05)),8:d[0],9:d[1],10:d[2],14:run if (t<.62 or t>29.2) else 0,15:1 if (t<.62 or t>29.2) else 0,20:180,21:400,22:330})
    return 0,c,p,SUN_A
def scB(t):
    u=t-3.0; z=lerp(262,216,ss(u/1.5)); ty=lerp(-.22,-.60,ss(u/1.6)); c=cam((lerp(.22,.13,ss(u/1.6)),ty,.45),lerp(-20,-11,u/5),lerp(17,13,u/5),6,6*z,cy=lerp(372,396,ss(u/1.6)))
    er=.22*ss(seg(u,.2,1))+.86*back(seg(u,3.5,3.85),2.0); 
    tip=lerp(.42,-.10,ss(seg(u,0,.7)))-1.62*seg(u,.7,4.9)
    return 1,c,{2:u+3,3:.45,4:.45,5:er,6:.80,7:.16,8:.615,9:tip+.12,10:ss(seg(u,.35,.8)),11:ss(seg(u,3.55,4.8)),12:.118,20:200,21:230,22:330},(-.5,.72,.52)
FI0=70; A_OFF=0.25
def scC(t):
    u=t-8.0; c=cam((0,0,0),lerp(-16,-7,u/4.5),lerp(14,8,u/4.5),5.2,5.2*lerp(440,472,u/4.5),cx=lerp(0,-14,u/4.5),cy=lerp(628,640,u/4.5))
    return 0,c,{0:1,1:0,4:.02,5:-.03,6:9,7:1.2,11:t,12:.0016,13:FI0+u*30,16:A_OFF,20:300,21:160,22:420},(-.35,.55,.75)
def scD1(t):
    u=t-12.5; c=cam((0,.02,0),lerp(17,3,u/3),lerp(16,9,u/3),5,5*lerp(186,160,ss(u/3)),cx=180,cy=352)
    return 2,c,{2:u*1.0+1,3:.10,13:200+u*30,20:180,21:340,22:360},(-.35,.6,.75)
def scD2(t):
    u=t-15.5; s=.35+u*.10; c=cam((0,0,0),45+20,20,6.5,6.5*lerp(96,82,ss(u/2.5)),cx=lerp(202,212,u/2.5),cy=344)
    return 0,c,{0:0,1:s,2:-1,4:OFF[0],5:OFF[1],6:OFF[2],7:1,11:t,12:.0016,13:260+u*30,20:210,21:338,22:300},None
def scE(t):
    u=t-18.0; m=ss(seg(u,2.0,2.7)); beat=(u*2)%1; sq=.10+.20*(1-math.exp(-beat*7))*0+.24*abs(math.sin(math.pi*beat))**.6
    R=lerp(94,80,m); cx=lerp(184,112,m); cy=lerp(356,424,m)
    c=cam((0,0,0),0,6,7,7*R,cx=cx,cy=cy)
    mx_=lerp(6.5,1.68,back(seg(u,2.0,2.75),1.1)); 
    p={1:u*.32,2:u,4:mx_ if u>1.95 else 99,5:2.02,6:-.35,7:1 if u<2.12 else 0,8:sq+1.6*ein(seg(u,1.75,2.1)),9:.85*ss(seg(u,1.9,2.5)),20:180,21:352,22:300}
    if u<.35: p[8]+=1.4*(1-eout(u/.35))
    return 3,c,p,(-.45,.62,.70)
EX=(.50,.96,1.42)
def exp_e(t):
    inn=[eout(seg(t,22.0+.06*i,22.75+.08*i)) for i in range(3)]
    cl_=[1-ein(seg(t,26.78+.25*i,27.0+.25*i)) for i in range(3)]
    return [EX[i]*c_+3.2*(1-a) if t<25 else EX[i]*c_ for i,(a,c_) in enumerate(zip(inn,cl_))]
def spinF(t): return spinA(t)-2*math.pi*(1-ss(seg(t,22.3,27.3)))
def scF(t):
    a=camA(29.); m=ss(seg(t,27.35,28.35)); z0=ss(seg(t,22.0,22.8))
    R=lerp(lerp(300,77,z0),151,m)
    c=cam((0,lerp(.0,0,m),0),45,lerp(lerp(10,25,z0),26,m),5.2 if m>0 else 5.2,5.2*R,cx=180,cy=lerp(322,400,m))
    e=exp_e(t); s=spinF(t)
    if t>=27.55: 
        n=scA(t)[2]; n[0]=0; return 0,c,n,SUN_A
    return 0,c,{0:2,1:s,4:e[0],5:e[1],6:e[2],7:1,11:t-DUR,12:.0016,13:20+t*30,20:180,21:lerp(300,400,m),22:330},SUN_A
def sun_d2(c): d=-1.0*c['r']+.25*c['u']-.45*c['f']; return tuple(d)
def scene(t):
    k=shot(t)[1]
    r={'A':scA,'B':scB,'C':scC,'D1':scD1,'D2':scD2,'E':scE,'F':scF,'G':scF if t<28.4 else scA}[k](t)
    if r[3] is None: r=(r[0],r[1],r[2],sun_d2(r[1]))
    return r
# ------------------------------------------------------------------ pixel post
def outline(rgb,ids,dep,sc):
    o=np.zeros(ids.shape,bool)
    for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)):
        nd=np.roll(dep,sh,ax); o|=(dep-nd>(.10 if sc!=1 else .05))&(dep<1e5)
    if sc in(0,2):
        for ax in (0,1):
            a=np.roll(ids,1,ax); o|=(ids!=a)&(ids>0)&(a>0)
    r=rgb.astype(np.float32); hi=np.roll(o,1,0)&~o&(dep<1e5); r[hi]=r[hi]*.72+np.array([255,244,214])*.28   # lit bevel under every dark line
    r[o]=rgb[o]*.16+np.array([8,7,26])*.8; return np.clip(r,0,255).astype(np.uint8)
def bloom(rgb,em,g=1.0):
    e=(rgb.astype(np.float32)*(em.astype(np.float32)/255)[...,None])
    k=1/(1+5*float((em>120).mean()))
    b=cv2.GaussianBlur(e,(0,0),3)*.34+cv2.GaussianBlur(e,(0,0),11)*.42
    b=np.floor(b*k*g/7+.5)*7
    return np.clip(rgb+b*(1-rgb/300.),0,255).astype(np.uint8)
_B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16-.5
BAYF=np.tile(_B,(GH//4,GW//4))
def glowdot(a,x,y,r,c,k=1.0):
    x0,x1,y0,y1=int(max(0,x-r)),int(min(GW,x+r+1)),int(max(0,y-r)),int(min(GH,y+r+1))
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.sqrt((xx+.5-x)**2+(yy+.5-y)**2)/r; g=np.clip(1-d,0,1)**2*k; g=np.floor(g*14+.5+BAYF[y0:y1,x0:x1]*.9)/14
    a[y0:y1,x0:x1]=np.clip(a[y0:y1,x0:x1]+g[...,None]*np.array(c),0,255)
def pline(a,pts,c,dep=None,w=1,dash=None):
    """pts: (x,y,z); hidden behind geometry when dep is given; dash=(on,period,phase)"""
    s=0
    for (x0,y0,z0),(x1,y1,z1) in zip(pts,pts[1:]):
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for i in range(n):
            u=i/n; x,y,z=int(x0+(x1-x0)*u),int(y0+(y1-y0)*u),z0+(z1-z0)*u; s+=1
            if dash and (s-dash[2])%dash[1]>=dash[0]: continue
            if 0<=x<GW-w and 0<=y<GH-w and (dep is None or z<dep[y,x]+.02): a[y:y+w,x:x+w]=c
def hsh(i,k=0): v=math.sin(i*127.1+k*311.7)*43758.5453; return v-math.floor(v)
def spark(a,x,y,n,seed,r,cols):
    for i in range(n):
        an=hsh(i,seed)*6.283; q=r*(.35+.65*hsh(i,seed+1)); X,Y=int(x+q*math.cos(an)),int(y+q*math.sin(an))
        if 0<=X<GW-1 and 0<=Y<GH-1: a[Y:Y+1+(i%3==0),X:X+1+(i%3==0)]=cols[i%len(cols)]
HOT=[hx('#fffce4'),hx('#ffcc48'),hx('#ff9e2c')]
UV=np.load(D+'uv.npy',mmap_mode='r')
def tracers():
    rs=np.random.RandomState(5); n=1500; P=np.zeros((150,n,2)); p=np.stack([rs.rand(n)*.32-.02,rs.rand(n)*.86+.07],1)
    H_,W_=UV.shape[1:3]
    for f in range(-20,150):
        uv=UV[FI0+max(f,0)]; i=(np.mod(p[:,0]+A_OFF,1)*W_).astype(int)%W_; j=np.clip(p[:,1]*H_,0,H_-1).astype(int); p=p+uv[j,i]*[1,1]; p[:,1]=np.clip(p[:,1],.02,.98)
        if f>=0: P[f]=p
    return P
_tr=None
def fx_world(a,k,t,c,dep,ids,em):
    """effects drawn into the pixel scene"""
    global _tr
    if k in('A','G') and (t<.7 or t>29.0):
        s=spinA(t); q=ry((OFF[0],.997,OFF[0]),s); x,y,z=proj(c,q); q0=(180+pod_off(t)[0],pod_off(t)[1]+93)
        on=1 if t<.55 or t>29.2 else 0
        if on:
            w=5 if t>.2 and t<15 else 3
            a[int(q0[1]):int(y),int(x)-w//2-1:int(x)+w//2+2]=hx('#ec4a46'); a[int(q0[1]):int(y),int(x)-w//2:int(x)+w//2+1]=hx('#ffc8a4'); a[int(q0[1]):int(y),int(x):int(x)+1]=255
            glowdot(a,x,y,26,(255,150,60),1.1); spark(a,x,y,16,int(t*30)%30*3,13,HOT)
    if k=='A' and .5<=t<1.1:
        u=(t-.5)/.6; x,y,z=proj(c,ry((.3,.35,.3),spinA(t))); glowdot(a,x,y,190,(255,170,70),1.1*(1-u)); spark(a,x,y,70,11,30+190*eout(u),HOT)
    if k=='B':
        u=t-3
        # derrick
        x,y,z=proj(c,(.80,hg(.8),.40)); x,y=int(x),int(y); h=34
        for j in range(h):
            w=int(round(8*(1-j/h)+1)); yy=y-j
            for X,co in ((x-w,CORAL),(x+w,hx('#a8243a'))): a[yy,X:X+1]=co
            if j%7==0: a[yy,x-w:x+w+1]=hx('#ff8468')
            q=j%7; a[yy,x-w+int((2*w)*q/7)]=hx('#a8243a')
        a[y-h-2:y-h+1,x-2:x+3]=GOLD
        # lava bombs
        if u>3.5:
            for i in range(26):
                ph=((u-3.5)*.9+hsh(i,3))%1.; 
                if u-3.5<ph/.9: continue
                vx=(hsh(i,1)-.5)*1.1; vy=1.5+.9*hsh(i,2); T=ph*1.15; q=(.32+vx*T,.38+vy*T-1.9*T*T,.40)
                if q[1]<.0: continue
                x,y,z=proj(c,q); x,y=int(x),int(y); n=2 if i%3 else 3
                if 0<=x<GW-3 and 0<=y<GH-3: a[y:y+n,x:x+n]=HOT[min(2,int(ph*3.4))]
            x,y,z=proj(c,(.32,.42,.4)); glowdot(a,x,y,70+8*math.sin(t*31),(255,120,40),.9)
    if k=='C':
        if _tr is None: _tr=tracers()
        f=int((t-8)*30); P=_tr[min(f,149)]; Q=_tr[max(0,min(f,149)-5)]
        for i in range(P.shape[1]):
            an=P[i,0]*2*math.pi; r=.5462+(.955-.5462)*P[i,1]; dv=np.hypot((P[i,0]-Q[i,0])*2*math.pi*r,(P[i,1]-Q[i,1])*.41)
            if dv<.007: continue
            x,y,z=proj(c,(r*math.cos(an),r*math.sin(an),-.03)); an2=Q[i,0]*2*math.pi; r2=.5462+(.955-.5462)*Q[i,1]; x2,y2,z2=proj(c,(r2*math.cos(an2),r2*math.sin(an2),-.03))
            if not(0<=x<GW-2 and 0<=y<GH-2) or ids[int(y),int(x)]!=2: continue
            up=P[i,1]>Q[i,1]; pline(a,[(x2,y2,0),(x,y,0)],hx('#ffcc48') if up else hx('#7896c8'),w=2); a[int(y)-1:int(y)+2,int(x)-1:int(x)+2]=(255,252,228) if up else hx('#dcfcff')
    if k=='C':
        f=FI0+int((t-8)*30); uv=UV[f][-4]; W_=uv.shape[0]
        for j in range(9):
            a0=.03+.03*j; v=float(np.mean(uv[np.arange(int((a0+A_OFF)*W_)-6,int((a0+A_OFF)*W_)+7)%W_,0])); 
            if abs(v)<2e-4: continue
            sg=1 if v>0 else -1; an=(a0+sg*(((t-8)*.9)%1)*.03)*2*math.pi
            for dq in range(10):
                for side in(-1,1):
                    aa=an-sg*(dq*.0034); rr=.978+side*dq*.0022; X,Y,_=proj(c,(rr*math.cos(aa),rr*math.sin(aa),.0)); X,Y=int(X),int(Y)
                    if 0<=X<GW-2 and 0<=Y<GH-2: a[Y:Y+3,X:X+3]=(255,255,255)
    if k=='D1':
        CA=(0.42,2.72,3.52,4.18,5.30,5.92,4.74); u=t-12.5
        for i in (0,1,2,5):
            R=.70; cx_,cz_=R*math.cos(CA[i]),R*math.sin(CA[i])*1.02; sg=-1 if i&1 else 1
            for lv in (-.30,.30):
                pts=[]
                for j in range(34):
                    th=sg*(2.5*(u*1.0+1)+j*.115)+lv; pts.append(proj(c,(cx_+.235*math.cos(th),lv,cz_+.235*math.sin(th))))
                pline(a,[(x-1,y-1,z) for x,y,z in pts],INK,dep,w=5); pline(a,pts,(255,255,255),dep,w=3)
                x,y,z=pts[-1]; x0,y0,_=pts[-4]; 
                if z<dep[int(cl(y,0,GH-1)),int(cl(x,0,GW-1))]+.02:
                    s_=1 if x>x0 else -1
                    for w_ in range(8):
                        X=int(x+s_*(5-w_)); 
                        for Y in range(int(y)-w_,int(y)+w_+1):
                            if 0<=X<GW and 0<=Y<GH: a[Y,X]=(255,255,255) if abs(Y-int(y))<w_ else INK
    if k in('D1','D2'):
        field(a,k,t,c,dep)
    if k=='D2': wind(a,t,c,dep)
def hg(x): return .06
def field(a,k,t,c,dep):
    if k=='D1': u=t-12.5; g=ss(seg(u,1.0,1.9)); Ls=(1.75,2.7); n=8; az=.2
    else: g=1; Ls=(1.5,2.15); n=8; az=math.atan2(c['r'][2],c['r'][0])+.24
    if g<=0: return
    for L_ in Ls:
        for i in range(n):
            ph=2*math.pi*i/n+az+(math.pi/n if L_>2 and k=='D1' else 0); pts=[]
            for j in range(71):
                if j/70>g: break
                th=.02+(math.pi-.04)*j/70; r=L_*math.sin(th)**2
                if r<(.45 if k=='D1' else .40): continue
                v=np.array([r*math.sin(th)*math.cos(ph),r*math.cos(th),r*math.sin(th)*math.sin(ph)])
                if k=='D2':
                    q=float(v@c['r']); v=v+c['r']*(-.28*q if q<0 else .22*q*q)
                pts.append(proj(c,v))
            if len(pts)>1:
                w=2; pline(a,[(x-1,y-1,z) for x,y,z in pts],hx('#0c2458'),dep,w=4 if k=='D1' else 3); pline(a,pts,hx('#369ee2'),dep,w=w); pline(a,pts,hx('#dcfcff'),dep,w=w,dash=(18,46,int(t*80)+i*11))
_wp=None
def wind(a,t,c,dep):
    global _wp
    u=t-15.5; cx,cy=c['cx'],c['cy']; R=c['fo']/c['pos'].dot(-c['f'])
    if _wp is None:
        _wp=[]; Rm=1.82
        for i in range(64):
            y=(i/63-.5)*8.6+.03; x=-4.2; path=[]
            for s in range(260):
                r2=x*x+y*y; r=max(math.sqrt(r2),1e-3); q=Rm*Rm/r2
                vx=1-q*(x*x-y*y)/r2; vy=-2*q*x*y/r2; vx=max(vx,.02); x+=vx*.045; y+=vy*.045
                path.append((x,y,math.hypot(vx,vy)))
            _wp.append(path)
    glowdot(a,-30,cy-20,210,(255,190,90),.95)
    for i,p in enumerate(_wp):
        for m in range(3):
            f=((u*1.35+hsh(i,1)+m/3)%1)*259; k=int(f); X,Y=cx+p[k][0]*R,cy-p[k][1]*R; k0=max(0,k-5); X0,Y0=cx+p[k0][0]*R,cy-p[k0][1]*R
            pline(a,[(X0,Y0,0),(X,Y,0)],hx('#ff9e2c'),w=2); 
            if 1<=X<GW-2 and 1<=Y<GH-2: a[int(Y)-1:int(Y)+2,int(X)-1:int(X)+2]=hx('#fffce4')
    # bow shock
    ov=a.astype(np.float32); pts=[]
    for j in range(-88,89):
        an=math.radians(j); r=1.72*(2/(1+math.cos(an)))**.60*R; pts.append((cx-r*math.cos(an),cy-r*math.sin(an),j))
    for x,y,j in pts:
        k_=math.cos(math.radians(j))
        for w in range(14):
            X,Y=int(x+w),int(y)
            if 0<=X<GW and 0<=Y<GH:
                q=(1-w/14)**2*(.35+.65*k_)*(.8+.2*math.sin(j*.35-t*16)); a[Y,X]=np.clip(a[Y,X]+np.array([60,190,255])*(math.floor(q*6+.5+BAYF[Y,X])/6),0,255)
    pline(a,pts,CYAN,None,w=2); pline(a,pts,(255,255,255),None,w=2,dash=(10,40,int(t*90)))
    # impact sparks on the nose
    for i in range(22):
        ph=(t*2.2+hsh(i,4))%1; an=math.radians((hsh(i,5)-.5)*110); r=1.72*(2/(1+math.cos(an)))**.60*R+ph*16; x,y=int(cx-r*math.cos(an)),int(cy-r*math.sin(an))
        if 0<=x<GW-2 and 0<=y<GH-2 and ph<.7: a[y:y+2,x:x+2]=HOT[int(ph*3.9)]
    # aurora: soft curtains around the pole
    for j in range(260):
        an=2*math.pi*j/260; q=np.array([math.cos(an)*.40,.915,math.sin(an)*.40]); h=.13+.05*math.sin(an*5+t*3)+.03*math.sin(an*11-t*5)
        x0,y0,z0=proj(c,q*1.005); x1,y1,z1=proj(c,q*(1.005+h)); n=max(2,int(y0-y1)+1)
        for s_ in range(n):
            u_=s_/n; x,y=int(x0+(x1-x0)*u_),int(y0+(y1-y0)*u_)
            if 0<=x<GW and 0<=y<GH and z0<dep[y,x]+.03:
                co=np.array(hx('#7ef0c8'))*(1-u_)+np.array(hx('#b060ff'))*u_; al=math.floor((1-u_)**.8*(.55+.35*math.sin(an*9+t*4))*5+.5+BAYF[y,x])/5; a[y,x]=np.clip(a[y,x]*(1-.8*max(0,al))+co*max(0,al),0,255)
# ------------------------------------------------------------------ pod
def pod_off(t):
    if t>15: u=eout(seg(t,28.3,29.2)); return (0,lerp(-120,150,u)+2*math.sin(t*2*math.pi)*u)
    return (0,150+2*math.sin(t*2*math.pi)-8*math.sin(math.pi*seg(t,.5,.9)))
def draw_pod(cv,k,t,c):
    ph=t*3; a=None
    if k in('A','G') or (k=='F' and t>28): 
        x,y=pod_off(t); e='hero' if .5<t<2.1 else 'calm'
        if t<15 and t>2.1: q=ein(seg(t,2.1,3.0)); x,y=x,y+104*q
        cv.spr(podspr(e,ph,.0),154+x,y)
    elif k=='B':
        u=t-3; tip=scB(t)[2][9]-.12; X,Y,Z=proj(c,(.615,tip,.45)); h=ss(seg(u,2.4,4.6)); e='shock' if 3.5<u<4.6 else 'worry' if u>2.4 else 'hero'
        j=(int(t*30)%2) if tip<.05 else 0; cv.spr(podspr(e,ph,h),X-26+j,Y-92)
    elif k=='C': u=t-8; cv.spr(podspr('worry' if u>1 else 'shock',ph*.6,.75),lerp(300,262,ss(u/4.5)),lerp(120,268,u/4.5)+3*math.sin(t*4))
    elif k=='D1': u=t-12.5; cv.spr(podspr('shock',ph,1),lerp(-60,10,eout(seg(u,.1,.9))),410+4*math.sin(t*5))
    elif k=='E':
        u=t-18
        if u<2.0: cv.spr(podspr('shock' if u<1 else 'worry',ph,1),24-100*ein(seg(u,1.6,2.0)),408+3*math.sin(t*5))
        else: cv.spr(podspr('hero',ph,.25),lerp(-60,38,back(seg(u,2.5,3.0),1.3)),176+4*math.sin(t*4))
# ------------------------------------------------------------------ HUD
TITLE={'A':(0,"WHAT'S INSIDE EARTH?","NOBODY HAS EVER SEEN IT"),'B':(1,"WHY DO VOLCANOES ERUPT?","A SINKING PLATE MELTS THE ROCK"),
 'C':(2,"WHAT MOVES THE GROUND?","SOLID ROCK THAT FLOWS"),'D1':(3,"WHAT SHIELDS EARTH?","LIQUID IRON MAKES A MAGNET"),'D2':(3,"WHAT SHIELDS EARTH?","IT DEFLECTS THE SOLAR WIND"),
 'E':(4,"WHY DOESN'T IT MELT?","PRESSURE KEEPS IRON SOLID"),'F':(0,"ALL TOGETHER",None),'G':(0,"WHAT'S INSIDE EARTH?","NOBODY HAS EVER SEEN IT")}
TT={'A':-9,'B':3.0,'C':8.0,'D1':12.5,'D2':12.5,'E':18.0,'F':22.0,'G':28.4}
KEYS=[(0,0,15,1),(3.4,0,15,1),(3.9,12,180,3.3e3),(7.9,120,1300,3.8e4),(8.2,200,1400,6e4),(12.3,2890,3700,1.34e6),(12.8,2900,4000,1.35e6),(15.4,5000,5000,3.2e6),(18.0,5150,5200,3.3e6),(19.2,6371,5400,3.6e6),(27.0,6371,5400,3.6e6),(28.2,0,15,1),(30,0,15,1)]
def meters(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if a[0]<=t<=b[0]: u=ss(seg(t,a[0],b[0])); return [lerp(a[i],b[i],u) for i in (1,2)]+[math.exp(lerp(math.log(a[3]),math.log(b[3]),u))]
    return KEYS[-1][1:]
def fmtp(p): return f"{p/1e6:.1f}M" if p>=1e6 else f"{int(p/1000)}K" if p>=1e4 else f"{int(p/100)*100:,}" if p>=1000 else f"{int(p)}"
LAY=[(1,.955,'#ae764c'),(.955,.5462,'#d2421a'),(.5462,.1917,'#ff9e2c'),(.1917,0,'#fff6c8')]
def hud(cv,t):
    k=shot(t)[1]; k='F' if (k=='G' and t<28.4) else k
    dep,tmp,prs=meters(t)
    for i,(lab,val,un) in enumerate((("DEPTH",f"{int(round(dep)):,}","KM"),("TEMP",f"{int(round(tmp/10 if tmp>100 else tmp))*(10 if tmp>100 else 1):,}","°C"),("PRESSURE",fmtp(prs),"ATM"))):
        x=8+i*116; cv.box(x,36,x+111,57,NAVY,hx('#2a3468')); cv.d.rectangle((x+2,38,x+3,55),fill=(MINT,CORAL,GOLD)[i])
        cv.text(x+7,43 if 1 else 0,lab[:5] if lab!='PRESSURE' else 'PRESS',('silkscreen-400',8),hx('#93a4d8'))
        s=val+(' ' if un!='°C' else '')+un; cv.text(x+108-tw(s,T20),36,s,T20,(MINT,hx('#ff8f6a'),GOLD)[i])
    n,s,sub=TITLE[k]; t0=TT[k]; u=back(seg(t,t0,t0+.28),2.4) if t0>=0 else 1
    w=tw(s,T30)+(34 if n else 0); l=180-w//2; dy=int(round((1-u)*-70)); y=64+dy
    cv.box(l-12,y,l+w+11,y+35,NAVY,INK); cv.d.rectangle((l-10,y+2,l+w+9,y+33),outline=MINT)
    for X in (l-10,l+w+7):
        for Y in (y+2,y+31): cv.d.rectangle((X,Y,X+2,Y+2),fill=CREAM)
    if n:
        cv.d.ellipse((l-4,y+4,l+23,y+31),fill=INK); cv.d.ellipse((l-3,y+5,l+22,y+30),fill=CORAL); cv.text(l+10-tw(str(n),T30)//2,y-1+1,str(n),T30,CREAM)
    cv.text(l+(34 if n else 0),y+1,s,T30,CREAM)
    if sub:
        t1=t0+.35 if k!='D2' else 15.5; u=1 if t0<0 else seg(t,t1,t1+.2)
        if u>0: 
            w=tw(sub,T20); l=180-w//2; c0=int(w*u/2)+9; cv.box(180-c0,103,180+c0,124,CORAL,INK)
            if u>=1: cv.text(l,103,sub,T20,CREAM)
    # depth ruler
    a=ss(seg(t,3.2,3.6))*(1-ss(seg(t,21.7,22.0)))
    if a>0 and k!='D2':
        x=int(lerp(-30,7,a)); y0,y1=176,520; cv.box(x-1,y0-2,x+9,y1+2,INK)
        for r0,r1,co in LAY: cv.d.rectangle((x+1,int(y1-(y1-y0)*r0),x+7,int(y1-(y1-y0)*r1)),fill=hx(co))
        for j in range(1,7): Y=int(y0+(y1-y0)*j*1000/6371); cv.d.line((x+5,Y,x+7,Y),fill=INK)
        Y=int(y0+(y1-y0)*dep/6371); cv.d.polygon([(x+9,Y),(x+15,Y-6),(x+15,Y+6)],fill=INK); cv.d.polygon([(x+10,Y),(x+14,Y-4),(x+14,Y+4)],fill=CORAL)
def label(cv,lines,ax,ay,x,y,t,t0,t1,col=CREAM,ink=INK,side=None):
    u=seg(t,t0,t0+.22); v=1-seg(t,t1-.15,t1)
    if u<=0 or v<=0: return
    w=max(tw(s,T20) for s in lines); h=18*len(lines)+2; x,y=int(x),int(y)
    bx=x+w+9 if ax>x+w/2 else x; by=y+h//2
    if ax<x or ax>x+w+9: pts=[(bx,by),(ax,ay)]
    else: by=y+h if ay>y else y; bx=int(cl(ax,x+6,x+w)); pts=[(bx,by),(ax,ay)]
    e=(lerp(pts[1][0],pts[0][0],min(1,u*2)),lerp(pts[1][1],pts[0][1],min(1,u*2)))
    cv.d.line((ax,ay,*e),fill=INK,width=4); cv.d.line((ax,ay,*e),fill=col,width=2)
    cv.d.rectangle((ax-3,ay-3,ax+3,ay+3),fill=INK); cv.d.rectangle((ax-2,ay-2,ax+2,ay+2),fill=col)
    if u>=.5:
        cv.box(x,y,x+w+9,y+h,col,INK)
        for i,s in enumerate(lines): cv.text(x+5,y-1+18*i,s,T20,ink)
def labels(cv,t,c,k):
    if k=='B':
        x,y,_=proj(c,(.80,.06-.12,.45)); label(cv,["DEEPEST HOLE","EVER: 12 KM"],x,y,252,152,t,3.5,4.6,GOLD)
        x,y,_=proj(c,(-.08,-.86,.45)); label(cv,["SINKING PLATE"],x,y,28,470,t,4.5,5.35)
        x,y,_=proj(c,(.27,-1.02,.45)); label(cv,["WATER LEAKS OUT"],x,y,28,514,t,5.25,6.15,hx('#7ad6f8'))
        x,y,_=proj(c,(.32,-.33,.45)); label(cv,["MAGMA RISES"],x,y,28,330,t,6.05,7.9,hx('#ffcc48'))
    if k=='C':
        for s,(an,z),xy,a0,b0,co in LC:
            r=.5462+.409*z; x,y,_=proj(c,(r*math.cos(an),r*math.sin(an),-.03)); label(cv,s,x,y,*xy,t,a0,b0,co)
        label2(cv,["~15 MILLION YEARS","PER SECOND"],t,8.5,12.4)
    if k=='D1':
        x,y,_=proj(c,(.70*math.cos(.42),-.25,.70*math.sin(.42))); label(cv,["SPINNING","LIQUID IRON"],x,y,196,486,t,12.9,14.15,hx('#ffcc48'))
        x,y,_=proj(c,(0,1.62,0)); label(cv,["MAGNETIC FIELD"],x+20,y+12,216,140,t,14.2,15.45,CYAN)
    if k=='D2':
        label(cv,["SOLAR WIND"],64,236,20,170,t,15.7,17.95,hx('#ffcc48')); R=c['fo']/6.5
        x,y,_=proj(c,(.0,1.08,0)); label(cv,["AURORA"],x+6,y-4,250,172,t,16.3,17.95,MINT)
        label(cv,["EARTH'S SHIELD"],c['cx']-1.93*R*.80,c['cy']+1.93*R*.72,30,486,t,15.9,17.95,CYAN)
    if k=='E':
        u=t-18
        label(cv,["SOLID IRON","AT 5,400°C"],c['cx']+40,c['cy']+30,214,470,t,18.5,19.95)
        if u>2.4:
            R=c['fo']/7; x,y,_=proj(c,(1.68,2.02,-.35)); label(cv,["THE MOON"],x+20,y-60,226,146,t,20.5,21.95,hx('#d6d8e2'))
            label(cv,["INNER CORE","70% AS WIDE"],c['cx']+30,c['cy']+48,170,494,t,20.7,21.95,GOLD)
    if k=='F':
        e=exp_e(t); el=25; s=['CRUST','MANTLE','OUTER CORE','INNER CORE']; d=[]
        P_=[((0,e[2]+.5,0),(-.80,0),(14,160)),((0,e[1]+.02,0),(.80,0),(268,232)),((0,e[0]-.02,0),(-.42,0),(8,284)),((0,0,0),(.12,0),(236,316))]
        for i,(q,off,xy) in enumerate(P_):
            x,y,_=proj(c,q); R=c['fo']/5.2; label(cv,[s[i]],int(x+off[0]*R),int(y),*xy,t,22.9+.22*i,26.75,(hx('#e8c884'),hx('#ff8468'),hx('#ffcc48'),CREAM)[i])
def label2(cv,lines,t,t0,t1):
    if not(t0<=t<t1): return
    w=max(tw(s,T20) for s in lines); x=26; y=478; cv.box(x,y,x+w+9,y+38,NAVY,INK)
    for i,s in enumerate(lines): cv.text(x+5,y-1+18*i,s,T20,GOLD if i==0 else CREAM)
LC=[(['HOT ROCK RISES'],(.36,.55),(150,540),8.7,12.4,hx('#ffcc48')),(['COLD PLATE SINKS'],(1.24,.62),(150,232),9.5,12.4,hx('#b8d8d8'))]
def share(cv,t):
    u=back(seg(t,23.75,24.05),2.2); v=1-seg(t,27.0,27.2)
    if t<23.75 or v<=0: return
    a,b="SHARE THIS WITH A FRIEND","WHO'D DIG TOO DEEP"; w=max(tw(a,T20),tw(b,T30))+22; y=int(lerp(660,466,u)); y=int(lerp(660,y,v)); l=180-w//2
    cv.box(l,y,l+w,y+52,GOLD,INK); cv.d.rectangle((l+2,y+2,l+w-2,y+50),outline=hx('#fff08c')); cv.text(180-tw(a,T20)//2,y,a,T20,INK); cv.text(180-tw(b,T30)//2,y+15,b,T30,hx('#a8243a'))
SH=[(.5,9),(6.5,9),(3.7,3),(8.05,4),(12.55,4),(18.05,5),(22.05,4),(27.0,5),(27.25,6),(27.5,10)]+[(18.25+.5*i,3) for i in range(4)]
IR=[(3.0,'#5e3438'),(8.0,'#d2421a'),(12.5,'#ff9e2c'),(15.5,'#7fe7ff'),(18.0,'#fff6c8'),(22.0,'#fff6c8')]
def iris(a,t):
    """the drill bores through to the next layer"""
    for tc,co in IR:
        d=int(round((t-tc)*30))
        if -4<=d<6:
            yy,xx=np.mgrid[0:GH,0:GW]; x,y=xx-180,yy-345; r=np.hypot(x,y); an=np.arctan2(y,x); w=1+.09*np.sign(np.sin(an*9+t*40)); base=np.array(hx(co),float)
            if d<0: R=((-d-1)/4)*330; m=r>R*w; 
            else: R=((d+1)/6)**1.3*430; m=r>R*w
            tw_=np.sin(an*9+np.log(r+4)*7-t*34 if d<0 else an*9+np.log(r+4)*7+t*34)>0
            tex=np.where(tw_[...,None],base,base*.80+np.array([10,6,20])*.2); tex=np.where((r<R*w+26)[...,None],base*.55+np.array([255,252,228])*.45,tex)
            a=np.where(m[...,None],tex,a).astype(np.uint8); ring=np.abs(r-R*w)<6
            if R>4: a[ring]=hx('#fffce4')
            if -2<=d<=1: 
                cv=C(a.copy()); cv.spr(podspr('hero',t*5,.75),154,300); a=cv.out()
    return a
def frame(i):
    t=i/FPS; k=shot(t)[1]; sc,c,p,sun=scene(t); kk='F' if k=='G' and t<28.4 else k
    rgb,ids,em,dep=render(sc,c,p,sun); a=outline(rgb,ids,dep,sc); a=bloom(a,em)
    fx_world(a,k,t,c,dep,ids,em)
    amp=max([0]+[A*(1-(t-t0)/.3) for t0,A in SH if t0<=t<t0+.3]); ox,oy=int(round(amp*math.sin(t*151))),int(round(amp*math.cos(t*173)))
    if ox or oy: a=cv2.warpAffine(a,np.float32([[1,0,ox],[0,1,oy]]),(GW,GH),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    if .5<=t<.6: a=np.clip(a+(255-a)*(.42*(1-(t-.5)/.1)),0,255).astype(np.uint8)
    cv=C(a); draw_pod(cv,k,t,c); labels(cv,t,c,kk if kk!='G' else 'G'); a=iris(cv.out(),t)
    cv=C(a); hud(cv,t); share(cv,t); return cv.out()
if __name__=='__main__':
    m=sys.argv[1]
    if m=='s':
        ts=[float(x) for x in sys.argv[3].split(',')]; ims=[frame(int(round(x*30))) for x in ts]
        n=int(sys.argv[4]) if len(sys.argv)>4 else 5
        rows=[np.concatenate(ims[j:j+n]+[np.zeros_like(ims[0])]*(n-len(ims[j:j+n])),1) for j in range(0,len(ims),n)]
        cv2.imwrite(sys.argv[2],np.concatenate(rows,0)[:,:,::-1])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); f=open(sys.argv[4],'wb')
        for i in range(a,b): f.write(frame(i).tobytes())
