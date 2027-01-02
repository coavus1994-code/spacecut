import cv2,numpy as np,subprocess,sys,math,os,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1920,1080;SW,SH=2880,1620;S=SW/1344;FPS=24;F='/home/claude/hb/f/';T='/home/claude/hb/t/'
gw,gh=480,270
gx,gy=np.meshgrid((np.arange(gw)+.5)/gw*1344,(np.arange(gh)+.5)/gh*756);gx=gx.astype(np.float32);gy=gy.astype(np.float32)
REF={**{k:'H01' for k in 'H11 H12 H13 H14 H15 H17 H21 H22 H23 H26 H27 H28 H33 H34'.split()},'H24':'H03','H18':'H02','H25':'H05','H86':'H04','H91':'H54'}
def gray(k): return cv2.cvtColor(cv2.imread(F+k+'.png'),6)
@functools.lru_cache(None)
def align(k):
    """k를 기준 그림에 맞추는 변환(가로세로 배율+이동), 1344 좌표"""
    r=REF.get(k)
    if not r:return None
    a,b=gray(r),gray(k);o=cv2.SIFT_create(4000);ka,da=o.detectAndCompute(a,None);kb,db=o.detectAndCompute(b,None)
    m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.7*y.distance]
    p=np.float32([ka[x.queryIdx].pt for x in m]);q=np.float32([kb[x.trainIdx].pt for x in m])
    ok=np.hypot(*(p-q).T)<14;p,q=p[ok],q[ok];M,inl=cv2.estimateAffine2D(p,q,ransacReprojThreshold=1.0,maxIters=5000)
    e=np.abs((p@M[:,:2].T+M[:,2])-q)[inl[:,0]>0].mean();print('맞춤',k,len(p),int(inl.sum()),round(float(e),2),np.round(M,3).tolist(),flush=True)
    return M
@functools.lru_cache(16)
def I(k):
    p=(T if not k.startswith('H') else F)+k+'_u.png';im=cv2.imread(p);assert im is not None,k
    M=align(k) if k.startswith('H') else None
    if M is not None:
        N=M.copy();N[:,2]*=S;im=cv2.warpAffine(im,N,(SW,SH),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return im
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ease(t): t=min(1,max(0,t));return t*t*(3-2*t)
def eo(t): t=min(1,max(0,t));return 1-(1-t)**3
def ell(cx,cy,rx,ry,soft=.35):
    d=np.sqrt(((gx-cx)/rx)**2+((gy-cy)/ry)**2);return (1-sm(d,1-soft,1+soft)).astype(np.float32)
Z=np.zeros((gh,gw),np.float32)
def cam(z=1,ax=.9,ay=.83,px=0,py=0): return (gx/1344-ax)/z+ax+px/1920/z,(gy/756-ay)/z+ay+py/1080/z
def samp(f,u,v): return cv2.remap(f.astype(np.float32),(u/1344*gw-.5).astype(np.float32),(v/756*gh-.5).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
def draw(img,c,dx=Z,dy=Z):
    u,v=c[0]*1344,c[1]*756
    mu=cv2.resize(((u-samp(dx,u,v))*S-.5).astype(np.float32),(W,H),interpolation=1);mv=cv2.resize(((v-samp(dy,u,v))*S-.5).astype(np.float32),(W,H),interpolation=1)
    return cv2.remap(img,mu,mv,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
rng=np.random.RandomState(7);RS=rng.rand(4000)
def shake(t,t0,a,tau=.16):
    if t<t0:return 0,0
    k=int((t-t0)*24);e=a*math.exp(-(t-t0)/tau);return e*(1 if k%2 else -1),e*(RS[k%999]*2-1)
def grass(t,amp=4): # 아래 구석 풀
    m=ell(70,660,190,180)+ell(1260,620,190,200);h=np.clip((800-gy)/360,0,1)**1.4
    return m*h*amp*(math.sin(t*1.9)*.7+np.sin(t*3.1+gx*.02)*.3+.3)
LV=((1-sm(gy,150,260))*sm(abs(gx-655),70,170)).astype(np.float32)
def leaves(t,a=2,m=None):
    m=LV if m is None else m;return m*a*np.sin(t*2.1+gx*.021+gy*.013),m*a*.6*np.sin(t*1.7+gx*.017-gy*.02)
def env(t,g=4,l=2): dx,dy=leaves(t,l);return dx+grass(t,g),dy
def breathe(E,t,a=2.2,sp=1.8,y0=600): return -E*a*math.sin(t*sp)*np.clip((y0-gy)/300,0,1)
def sway(E,t,a,y0,y1,sp=2.1,ph=0): return E*a*np.clip((y0-gy)/(y0-y1),0,1)**1.5*math.sin(t*sp+ph)
def stretch(E,cx,y0,s): return -E*(gx-cx)*s*.45,E*(gy-y0)*s    # 위로 늘리기(+)
# ---------- 층 떼기
@functools.lru_cache(8)
def layer(top,bg,box,thr=26,grow=5,feather=2.2,keep=1):
    """top 그림에서 bg와 다른 부분을 떼어 낸다. box=(x0,y0,x1,y1) 1344좌표"""
    x0,y0,x1,y1=[int(v*S) for v in box];a=I(top)[y0:y1,x0:x1];b=I(bg)[y0:y1,x0:x1]
    d=cv2.GaussianBlur(cv2.absdiff(a,b).max(2),(0,0),2.5);m=(d>thr).astype(np.uint8)
    K=lambda n:cv2.getStructuringElement(2,(n,n));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,K(25));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,K(7))
    n,l,st,_=cv2.connectedComponentsWithStats(m);o=np.argsort(-st[1:,4])[:keep]+1;m=np.isin(l,o).astype(np.uint8)
    c,_=cv2.findContours(m,0,2);m=cv2.drawContours(m,c,-1,1,-1);m=cv2.dilate(m,K(grow));al=cv2.GaussianBlur(m.astype(np.float32),(0,0),feather)
    clean=I(top).copy();M=cv2.GaussianBlur(cv2.dilate(m,K(21)).astype(np.float32),(0,0),6)[...,None]
    M=np.zeros_like(al);M[24:-24 if y1<SH else None,24:-24 if x1<SW else None]=1;M=cv2.GaussianBlur(M,(0,0),9)[...,None];clean[y0:y1,x0:x1]=(a*(1-M)+b*M).astype(np.uint8);ys,xs=np.nonzero(m)
    return a.copy(),al,(x0,y0),((xs.mean()+x0)/S,(ys.mean()+y0)/S),clean
def paste(base,L,dx=0,dy=0,sc=1,rot=0,sy=1,op=1,dark=1):
    a,al,(x0,y0),(cx,cy),_=L;c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));cxl,cyl=cx*S-x0,cy*S-y0
    A=np.array([[c*sc,-s*sc*sy],[s*sc,c*sc*sy]]);hh,ww=al.shape;cor=(A@(np.array([[0,ww,0,ww],[0,0,hh,hh]])-np.array([[cxl],[cyl]])))
    tx,ty=(cx+dx)*S,(cy+dy)*S;X0=max(0,int(tx+cor[0].min())-2);Y0=max(0,int(ty+cor[1].min())-2);X1=min(SW,int(tx+cor[0].max())+3);Y1=min(SH,int(ty+cor[1].max())+3)
    if X1-X0<3 or Y1-Y0<3:return base
    M=np.hstack([A,(np.array([[tx-X0],[ty-Y0]])-A@np.array([[cxl],[cyl]]))]).astype(np.float32);sz=(X1-X0,Y1-Y0)
    fl=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR
    p=cv2.warpAffine(a,M,sz,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(al,M,sz,flags=1)[...,None]*op
    o=base.copy();o[Y0:Y1,X0:X1]=(o[Y0:Y1,X0:X1]*(1-m)+p*dark*m).astype(np.uint8);return o
# ---------- 덧그림
def add(im,lay): return np.clip(im+lay,0,255).astype(np.uint8)
def motes(n,seed,col,size,spd,area=(0,0,1,1),blink=0):
    p=np.random.RandomState(seed).rand(n,8)
    def f(im,t,op=1):
        lay=np.zeros((H//2,W//2,3),np.float32)
        for q in p:
            x=area[0]+((q[0]+t*spd*(q[2]-.3))%1)*(area[2]-area[0])+.006*math.sin(t*1.3+q[4]*9);y=area[1]+((q[1]-t*spd*.6*(q[3]+.2))%1)*(area[3]-area[1])+.006*math.cos(t*1.1+q[5]*9)
            a=(.35+.65*q[6])*op*(1 if not blink else max(0,math.sin(t*(1.2+q[7])+q[4]*12))**2)
            cv2.circle(lay,(int(x*W*4),int(y*H*4)),int(size*(.5+q[7])*4),tuple(float(c*a) for c in col),-1,cv2.LINE_AA,3)
        return add(im,cv2.resize(lay*.8+cv2.GaussianBlur(lay,(0,0),size*1.3)*1.2,(W,H)))
    return f
DUST=motes(24,5,(60,140,210),2.2,.03);FF=motes(20,8,(90,230,200),3.2,.012,(.02,.5,.98,.95),1);NDUST=motes(40,14,(180,150,110),2.0,.035,(.28,.1,.72,.9))
RP=np.random.RandomState(3).rand(420,4)
def rain(im,t,n=260,sl=.16,col=(235,215,190),op=.5,L=.075,v=2.3):
    lay=np.zeros((H//2,W//2),np.uint8)
    for q in RP[:n]:
        d=.5+q[2];y=((q[1]+t*v*d)%1.25)-.15;x=((q[0]-t*v*d*sl)%1.2)-.1;l=L*d
        cv2.line(lay,(int(x*W/2*8),int(y*H/2*8)),(int((x-l*sl*H/W*1.6)*W/2*8),int((y+l)*H/2*8)),int(120+110*q[3]),1 if d<1.1 else 2,cv2.LINE_AA,3)
    l=cv2.resize(lay,(W,H))[...,None].astype(np.float32)/255*op;return (im*(1-l)+np.array(col,np.float32)*l).astype(np.uint8)
def splash(im,t,area,n=36,op=.7):
    lay=np.zeros((H//2,W//2),np.uint8)
    for i in range(n):
        k=int(t*6+i*.37);ph=(t*6+i*.37)-k;r=RS[(k*7+i*13)%3999],RS[(k*11+i*17+5)%3999];x=(area[0]+r[0]*(area[2]-area[0]))*W/2;y=(area[1]+r[1]*(area[3]-area[1]))*H/2
        cv2.ellipse(lay,(int(x),int(y)),(int(2+ph*13),int(1+ph*4)),0,0,360,int(220*(1-ph)),1,cv2.LINE_AA)
    l=cv2.resize(lay,(W,H))[...,None].astype(np.float32)/255*op;return (im*(1-l)+np.array((255,235,215),np.float32)*l).astype(np.uint8)
def burst(im,x,y,seed,r0=90,r1=330,n=16,op=.9,w=7):
    o=im.copy();r=np.random.RandomState(seed)
    for i in range(n):
        a=i/n*6.283+r.rand()*.25;p0,p1=r0*(.8+.5*r.rand()),r1*(.7+.5*r.rand());d=np.array([math.cos(a),math.sin(a)*.8]);nn=np.array([-d[1],d[0]])*w*(.5+r.rand());c=np.array([x,y])
        cv2.fillPoly(o,[np.int32([c+d*p0-nn,c+d*p0+nn,c+d*p1])],(235,250,255),cv2.LINE_AA)
    return cv2.addWeighted(im,1-op,o,op,0)
def puff(im,x,y,age,n=7,r=34,seed=1,col=(150,195,225),spread=90,up=30):
    if age<0 or age>1:return im
    o=im.copy();q=np.random.RandomState(seed).rand(n,4)
    for i in range(n):
        a=i/n*6.283;px=x+math.cos(a)*spread*eo(age)*(.6+.6*q[i,0]);py=y+math.sin(a)*spread*.35*eo(age)-up*age*(.5+q[i,1]);rr=int(r*(.6+.6*q[i,2])*(1-age*.55))
        cv2.circle(o,(int(px),int(py)),rr+3,(70,105,140),-1,cv2.LINE_AA);cv2.circle(o,(int(px),int(py)),rr,col,-1,cv2.LINE_AA)
    return cv2.addWeighted(im,min(1,age*age),o,1-min(1,age*age),0)
def mblur(im,ang,L):
    k=np.zeros((L,L),np.float32);c=L//2;cv2.line(k,(int(c-math.cos(ang)*c),int(c-math.sin(ang)*c)),(int(c+math.cos(ang)*c),int(c+math.sin(ang)*c)),1,1);return cv2.filter2D(im,-1,k/k.sum())
def flash(im,a,col=(255,250,240)): return (im*(1-a)+np.array(col,np.float32)*a).astype(np.uint8)
def fade(im,a): return (im*max(0,min(1,a))).astype(np.uint8)
FNT='/home/claude/hb/brush.ttf'
@functools.lru_cache(64)
def textim(s,size,seed):
    f=ImageFont.truetype(FNT,size);r=np.random.RandomState(seed);w=int(f.getlength(s))+160;h=int(size*2);m=Image.new('L',(w,h),0);d=ImageDraw.Draw(m);x=80
    for ch in s:
        d.text((x+r.uniform(-1.3,1.3),size*.4+r.uniform(-2.2,2.2)),ch,font=f,fill=255);x+=f.getlength(ch)
    a=np.array(m).astype(np.float32)/255;o=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(2,(13,13))),(0,0),1.2);return a,o
def text(im,s,t,t0,t1,y=.12,size=104,x=.5,pop=0):
    op=ease((t-t0)/.35)*ease((t1-t)/.3)
    if op<=0:return im
    a,o=textim(s,size,int(t*5)%3);sc=1
    if pop:sc=1+.35*(1-eo((t-t0)/.22))
    if sc!=1:a,o=[cv2.resize(v,None,fx=sc,fy=sc) for v in (a,o)]
    h,w=a.shape;X,Y=int(x*W-w/2),int(y*H-h/2);X,Y=max(0,X),max(0,Y);R=im[Y:Y+h,X:X+w].astype(np.float32);a,o=a[:R.shape[0],:R.shape[1],None],o[:R.shape[0],:R.shape[1],None]
    R=R*(1-o*.85*op)+np.array([20,30,52])*o*.85*op;R=R*(1-a*op)+np.array([214,240,255])*a*op;im=im.copy();im[Y:Y+h,X:X+w]=R.astype(np.uint8);return im
def blend(a,b,f): return cv2.addWeighted(a,1-f,b,f,0)
@functools.lru_cache(4)
def graded(k,a,b):
    """a 배경의 색을 b 배경의 색으로 (낮은 주파수만)"""
    def lo(x): v=I(x)[:,int(SW*.62):int(SW*.98)].astype(np.float32).mean(1);return cv2.GaussianBlur(v[:,None,:],(1,0) if 0 else (1,301),60)[:,0]+4
    g=(lo(b)/lo(a))**.5;return np.clip(I(k)*np.clip(g,.6,1.8)[:,None,:],0,255).astype(np.uint8)
@functools.lru_cache(2)
def rainy(k):
    x=I(k).astype(np.float32);g=x.mean(2,keepdims=True);x=(x*.45+g*.55)*np.array([.86,.74,.66]);x*=(1-.25*(1-sm(np.arange(SH)/SH,.0,.55)))[:,None,None];return np.clip(x,0,255).astype(np.uint8)
# ================= 컷 =================
def seqk(k,tab):
    """tab=[(시작 틱,그림)]"""
    r=tab[0][1]
    for s,n in tab:
        if k>=s:r=n
    return r
def C01(N=84):
    A,B=graded('H02','H04','H28'),graded('H18','H04','H28');cb=ell(805,430,80,200,.3);bd=ell(545,400,170,260,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;y=16<=k<31;im=B if y else A
        dx,dy=env(tp);h=np.clip((gy-245)/330,0,1)**1.3;dx=dx+cb*h*17*math.sin(tp*3.4)
        s=.012*math.sin(tp*2)+(.035*ease((k-15)/3)*ease((31-k)/3));a,b=stretch(bd,545,610,s);yield DUST(draw(im,cam(1.26+.06*ease(i/N),.78,.60),dx+a,dy+b),t)
def C02(N=66):
    L=layer('H23','H28',(960,120,1344,500),24);cl=L[4]
    for i in range(N):
        t=i/24;k=i//2;tp=k/12
        if k<7:
            sx,sy=shake(t,0,16,.2);dx,dy=env(tp);f=draw(I('H22'),cam(1.10,.85,.8,sx,sy),dx,dy)
            if i<3:f=mblur(f,-.5,61-i*14)
        else:
            q=(tp-7/12)/1.15;dx,dy=env(tp);im=cl
            if q<1:
                e=q**.8;X=560+(1150-560)*e;Y=330-330*math.sin(min(1,e)*1.75)*.72-30*e;sc=1.55*(1-e)**1.1+.05
                im=paste(cl,L,X-L[3][0],Y-L[3][1],sc,-900*q)
            bd=ell(415,420,170,230,.3);a,b=stretch(bd,415,600,.012*math.sin(tp*9)*(q>.55));sx,sy=shake(t,7/12,12,.14)
            f=draw(im,cam(1.0,.9,.83,sx,sy),dx+a,dy+b)
            if 1<=q<1.28:
                g=1-abs((q-1.14)/.14);x,y=int(1150/1344*W),int((330-330*math.sin(1.75)*.72-30)/756*H);o=np.zeros((H,W,3),np.float32);r=int(70*g)
                cv2.line(o,(x-r,y),(x+r,y),(200,240,255),3,cv2.LINE_AA);cv2.line(o,(x,y-r),(x,y+r),(200,240,255),3,cv2.LINE_AA);cv2.circle(o,(x,y),int(9*g)+1,(255,255,255),-1,cv2.LINE_AA);f=add(f,o*.6+cv2.GaussianBlur(o,(0,0),9)*1.6)
            for j,tt in enumerate((1.75,2.05)): f=puff(f,545,620,(t-tt)/.35,4,13,j,spread=34,up=26)
        yield DUST(f,t)
def C03(N=100):
    A=I('H01');cb=ell(900,400,120,190,.3);bd=ell(415,420,170,230,.3)
    for i in range(N):
        t=i/24;tp=i//2/12;dx,dy=env(tp);dx=dx+sway(cb,tp,8,560,300,2.3);b1,b2=stretch(bd,415,600,.016*abs(math.sin(tp*3.3)))
        yield text(DUST(draw(A,cam(1+.05*ease(i/N),.9,.83),dx+b1,dy+b2),t),'Every day, they fought.',t,.35,3.9,.135)
def C04(N=84):
    cb=ell(720,350,140,90,.4)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n=seqk(k,[(0,'H01'),(5,'H11'),(9,'H12'),(25,'H13')]);dx,dy=env(tp);sx=sy=0
        if n=='H01':bd=ell(900,400,120,190,.3);a,b=stretch(bd,900,600,-.05*ease(k/4));dx,dy=dx+a,dy+b
        if n=='H12':sx,sy=shake(t,9/12,18,.12);dx=dx+cb*3*math.sin(k*2.6);dy=dy+cb*2*math.cos(k*3.1)
        if n=='H13':sx,sy=shake(t,25/12,34,.16)
        f=draw(I(n),cam(1.06 if n!='H13' else 1.03,.88,.8,sx,sy),dx,dy)
        if 10<=i<=12:f=mblur(f,0,71-18*(i-10))
        if 18<=i<22:f=burst(f,1010,470,i//2,70,230,13,.85,6)
        if 50<=i<55:f=burst(f,1160,800,i//2,80,420,18,.9,9)
        f=puff(f,1160,830,(t-2.1)/.6,9,40,4,spread=230,up=30);yield DUST(f,t)
def C05(N=66,nm=('H14','H15')):
    E=ell(690,430,420,270,.3)
    for i in range(N):
        t=i/24;k=i//2;n=nm[(k//3)%2];r=RS[(k*3)%900:(k*3)%900+3];s=.03*math.sin(k*2.1);a,b=stretch(E,690,620,s);dx,dy=env(k/12)
        f=draw(I(n),cam(1.07,.85,.8,(r[0]-.5)*26,(r[1]-.5)*20),dx+a+E*(r[2]-.5)*14,dy+b)
        if k%4==0:f=burst(f,W*(.33+.35*r[0]),H*(.36+.2*r[1]),k,60,200,9,.85,8)
        yield f
def C06(N=104):
    L=layer('H17','H28',(1060,20,1290,300),24);cl=L[4]
    b0=ell(672,470,80,85,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=leaves(tp,1.2)
        if k<19:
            hop=abs(math.sin(k*1.2))*5*(k>4);f=draw(I('H21'),cam(1.10+.10*ease(i/38),.84,.84),dx,dy-b0*hop)
            if i<4:f=flash(f,.5-.12*i)
        else:
            q=(tp-19/12)/1.5;e=q*q*.55+q*.45;X=690+(1330-690)*e;Y=470-470*e-30*math.sin(q*9);im=cl
            if q<1.15:im=paste(cl,L,X-L[3][0],Y-L[3][1],1.25-.25*min(1,q),-6*math.sin(q*7),1 if k%2 else .72)
            hd=ell(470,330,170,130,.4);f=draw(im,cam(1.0,.9,.83),dx,dy-hd*5*ease(q*1.3))
        yield DUST(f,t)
def C07(N=104):
    bd=ell(560,420,230,240,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n=seqk(k,[(0,'H03'),(19,'H24'),(33,'H03')]);dx,dy=env(tp);a,b=stretch(bd,600,620,.014*math.sin(tp*2.2)+(.05*math.exp(-(tp-33/12)/.15) if k>=33 else 0)-(.03*math.exp(-tp/.12)))
        sx,sy=shake(t,33/12,8,.1);yield DUST(draw(I(n),cam(1.12+.05*ease(i/N),.82,.74,sx,sy),dx+a,dy+b),t)
def C08(N=84):
    A=layer('H04','H86',(195,370,370,480),20);B0=layer('H04','H86',(1020,380,1180,505),20)
    cl=A[4].copy();y0,y1,x0,x1=[int(v*S) for v in (380,505,1020,1180)];cl[y0:y1,x0:x1]=B0[4][y0:y1,x0:x1]
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=env(tp);im=paste(cl,A,-34*tp/3.5*1.6,-abs(math.sin(k*1.1))*2.5,1-.06*tp);im=paste(im,B0,26*tp/3.5*1.4,-9*tp/3.5+1.2*math.sin(k*1.3),1-.07*tp)
        f=draw(im,cam(1+.03*ease(i/N),.5+.4,.83),dx,dy).astype(np.float32);d=ease(t/3.5);f*=1-np.array([.10,.30,.34])*d*.8;yield DUST(np.clip(f,0,255),t)
def C09a(N=44):
    im=rainy('H12');cb=ell(720,350,140,90,.4)
    for i in range(N):
        t=i/24;k=i//2;dx,dy=env(k/12,7,3);f=draw(im,cam(1.10,.86,.8),dx+cb*3*math.sin(k*2.6),dy+cb*2*math.cos(k*3.1));yield text(splash(rain(f,t,300,.22,op=.55),t,(.05,.68,.95,.9),40),'Every.',t,0,9,.14,150,pop=1)
def C09b(N=44):
    bd=ell(430,330,190,210,.3);q=np.random.RandomState(9).rand(26,5)
    for i in range(N):
        t=i/24;k=i//2;sx,sy=(RS[k]-.5)*10,(RS[k+50]-.5)*6;f=draw(I('H26'),cam(1.10,.86,.8,sx,sy),grass(k/12,16)+LV*5*np.sin(k*.9+gx*.02)+bd*3*math.sin(k*2.2),Z)
        for p in q:
            x=((p[0]+t*(.9+p[2]))%1.1)*W;y=(p[1]*.9+.05*math.sin(t*6+p[3]*9))*H;cv2.ellipse(f,(int(x),int(y)),(int(9+8*p[4]),int(4+4*p[4])),(t*500+p[3]*360)%360,0,360,(40,110,190),-1,cv2.LINE_AA)
        yield text(f,'Single.',t,0,9,.14,150,pop=1)
def C09c(N=60):
    bd=ell(430,540,290,130,.35);cb=ell(900,590,230,80,.4)
    for i in range(N):
        t=i/24;tp=i//2/12;dx=2.2*np.sin(gy*.07+t*6)*(1-sm(gy,380,560));br=math.sin(tp*6.5);f=draw(I('H27'),cam(1.10,.86,.84),dx,-bd*3.4*br*np.clip((640-gy)/150,0,1)-cb*2*math.sin(tp*6.5+1)*np.clip((660-gy)/100,0,1))
        f=np.clip(f*1.05+np.array([0,8,14]),0,255).astype(np.uint8);yield text(f,'Day.',t,0,9,.14,150,pop=1)
def C10(N=100):
    arm=ell(700,370,120,90,.4);hd=ell(840,240,180,150,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;s=10<=k<24;n='H05' if k<24 else 'H25';dx,dy=Z,Z
        if s:dy=arm*9*math.sin(k*1.9);dx=arm*3*math.cos(k*1.9)
        if k>=24:dy=-hd*4*abs(math.sin((tp-2)*5.2))*math.exp(-(tp-2)*1.0)
        f=draw(I(n),cam(1.06+.07*ease(i/N),.86,.80),dx,dy+breathe(hd,tp,1.5))
        if s:f=puff(f,960,690,((t*3)%1),4,8,k//4,(120,160,215),40,-30)
        yield f
# ---- 2막
def C11(N=84):
    bd=ell(415,420,170,230,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=env(tp);h=abs(math.sin(tp*4.2))*(tp<2.3);a,b=stretch(bd,415,600,.02*math.sin(tp*8.4+1.5)*(tp<2.3));yield DUST(draw(I('H28'),cam(1+.04*ease(i/N),.9,.83),dx+a,dy+b-bd*9*h),t)
def C12(N=92):
    for i in range(N):
        t=i/24;tp=i//2/12;dx,dy=env(tp,6,2.4);f=draw(I('H28'),cam(1.5+.05*ease(i/N),1,.72),dx,dy);x=((t*.33-.05))*W;y=H*(.72+.05*math.sin(t*4));
        for j in range(2):cv2.ellipse(f,(int(x-170*j),int(y-60*j+30*math.sin(t*3+j))),(15,7),t*300+j*80,0,360,(45,120,185),-1,cv2.LINE_AA)
        yield text(DUST(f,t),"Then one day, the cobra didn't come.",t,.5,3.6,.13,100)
def C13(N=72):
    for i in range(N):
        t=i/24;k=i//2;n=seqk(k,[(0,'H31'),(10,'H32'),(19,'H31'),(26,'H32')]);dx,dy=env(k/12);hd=ell(700,300,260,220,.35);yield DUST(draw(I(n),cam(1.04,.86,.8),dx,dy+breathe(hd,k/12,2)),t)
def C14(N=96):
    for i in range(N):
        t=i/24;k=i//2;p=(k//6)%2;u=(k%6)/6;n='H34' if p else 'H33';c=(660,420) if p else (430,380);E=ell(c[0],c[1],190,270,.3);hop=math.sin(u*math.pi)*26;a,b=stretch(E,c[0],c[1]+200,.05*math.cos(u*6.28));dx,dy=env(k/12)
        f=draw(I(n),cam(1.05,.86,.8),dx+a,dy+b-E*hop);f=puff(f,c[0]*W/1344,(c[1]+205)*H/756,(u*6/12-.02)/.4 if k>5 else -1,5,16,k//6,spread=70);yield DUST(f,t)
def C15(N=84):
    ck=ell(700,330,170,110,.4);hd=ell(690,270,210,190,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=Z,Z
        if k<9:n='H35';dy=hd*(-6*ease(k/5)+16*ease((k-5)/3))
        else:n='H36';c=math.sin((k-9)*1.05);dx=ck*(gx-690)*.035*c;dy=ck*(gy-330)*-.05*c+hd*2*c
        lx,ly=leaves(tp,2,ell(70,60,200,90)+ell(1180,70,260,90));yield DUST(draw(I(n),cam(1.0,.9,.83),dx+lx+grass(tp,4),dy+ly),t)
def C17(N=92):
    half=ell(790,565,95,70,.35);arm=ell(690,520,110,70,.5);bd=ell(480,400,260,190,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=env(tp)
        if k<24:q=ease((k-3)/13);dx=dx-(half*46+arm*34)*(1-q);f=draw(I('H37'),cam(1.04,.88,.83),dx,dy+breathe(bd,tp,2))
        else:f=draw(I('H38'),cam(1.04,.88,.83),dx,dy+breathe(ell(395,455,190,200),tp,2.4))
        yield DUST(f,t)
HEAD=(1.,2.)
def C18(N=150):
    a,n=I('H38'),I('H39');body=ell(395,455,190,200,.35);hmask=ell(478,335,92,78,.3);X0=np.mgrid[0:H,0:W][1].astype(np.float32);hx=hmask*HEAD[0];hy=hmask*np.clip((gx-412)/100,0,1.15)*HEAD[1]
    for i in range(N):
        t=i/24;tp=i//2/12;m=ease((t-1.7)/2.2);c=cam(1+.05*ease(i/N),.95,.9);dx,dy=env(tp);dy=dy+breathe(body,tp,2.4,1.7);hm=ease(np.clip(m*1.5-.17,0,1))
        if m<=0:f=draw(a,c,dx,dy)
        elif m>=1:f=draw(n,c,dx,dy)
        else:
            A=draw(a,c,dx+hx*hm,dy+hy*hm).astype(np.float32);B=draw(n,c,dx-hx*(1-hm),dy-hy*(1-hm)).astype(np.float32);q=np.clip(m*1.5-X0/W*.5,0,1)[...,None];q=q*q*(3-2*q);w=4*q*(1-q);f=np.clip((A*(1-q)+B*q)*(1-w*.06)+w*np.array([8,0,16],np.float32),0,255).astype(np.uint8)
        if m<.6:f=DUST(f,t)
        if m>.5:f=FF(f,t,ease((m-.5)*2))
        yield f
def C19(N=72):
    for i in range(N):
        t=i/24;tp=i//2/12;f=draw(I('H39'),cam(1.9+.1*ease(i/N),.99,.92),grass(tp,5),Z);q=ease(t/1.9);x=W*(.05+.43*q)+30*math.sin(t*5)*(1-q);y=H*(.28+.20*q)-50*math.sin(t*3.3)*(1-q);o=np.zeros((H//2,W//2,3),np.float32);g=.55+.45*math.sin(t*4)
        cv2.circle(o,(int(x/2),int(y/2)),5,(120*g,255*g,225*g),-1,cv2.LINE_AA);yield FF(add(f,cv2.resize(o+cv2.GaussianBlur(o,(0,0),14)*7,(W,H))),t,.6)
def C20(N=112):
    L=layer('H42','H39',(930,370,1130,520),16);cl=L[4]
    for i in range(N):
        t=i/24;k=i//2;tp=k/12
        if k<20:E=ell(420,440,170,230,.3);s=-.09*math.exp(-tp/.10)+.01*math.sin(tp*2);a,b=stretch(E,420,600,s);f=draw(I('H41'),cam(1.03,.9,.85),a+grass(tp),b)
        else:q=(tp-20/12)/3.0;im=paste(cl,L,-60+190*q,10-26*q-abs(math.sin(k*1.15))*3.2,1.12-.42*q,1.5*math.sin(k*1.15));f=draw(im,cam(1.03+.05*ease(q),.95,.8),grass(tp),Z)
        yield FF(f,t)
# ---- 3막
def C21(N=108):
    E=ell(480,420,330,200,.35)
    for i in range(N):
        t=i/24;k=i//2;n='H44' if (k//5)%2 else 'H43';u=(k%5)/5;yield FF(draw(I(n),cam(1.2,.5+.47*ease(i/N),.85),E*(u-.5)*9+grass(k/12),-E*3.5*math.sin(u*math.pi)),t,.7)
def C22(N=84):
    E=ell(330,440,200,150,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;h=max(0,math.sin(min(1,tp/.32)*math.pi))*24;yield draw(I('H45'),cam(1+.24*ease((t-.7)/2.6),.88,.78),grass(tp),-E*h+breathe(E,tp,2,5,560))
def C23(N=72):
    hd=ell(760,330,330,270,.35);ear=ell(590,270,90,110,.4)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n='H46' if k<14 else 'H47';a=b=Z;z=1.04
        if k>=14:s=.09*math.exp(-(tp-14/12)/.09)*math.cos((tp-14/12)*30);a,b=stretch(ear,590,370,s);z=1.04+.07*eo((tp-14/12)/.25)
        yield draw(I(n),cam(z,.88,.82),a,b+breathe(hd,tp,1.6))
SHAFT=((sm(gx,400+(384-gy)*.12,520)*(1-sm(gx,800,900+(gy-384)*.1)))*sm(gy,60,260)*(1-sm(gy,520,700))).astype(np.float32)
def pitlight(f,t,c): s=samp(SHAFT*(.06+.05*np.sin(t*1.7+gx*.05)),c[0]*1344,c[1]*756);return np.clip(f*(1+cv2.resize(s,(W,H))[...,None]),0,255)
def C24(N=156):
    co=ell(630,620,220,70,.35);cb=ell(645,500,90,140,.3);bd=ell(700,160,70,50,.4)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;c=cam(1.12-.12*ease((t-1.8)/4),.9,.84)
        if k<28:f=draw(I('H48'),c,Z,-co*3*math.sin(tp*1.7)*np.clip((680-gy)/90,0,1))
        else:
            q=tp-28/12;dx=sway(cb,tp,6,610,400,2.0);dy=bd*(22*(1-ease(q/.3)));A=draw(I('H49'),c,dx,dy);f=A if k>=31 else blend(draw(I('H48'),c),A,(k-27)/4)
        yield NDUST(pitlight(f,t,c),t)
def C25(N=100):
    hd=ell(620,300,190,220,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n='H51' if k<25 else 'H52';dx=hd*3*math.sin(tp*1.8);dy=breathe(hd,tp,2);c=cam(1.05+.05*ease(i/N),.86,.82)
        if 25<=k<27:dx=dx-hd*14*(27-k)/2
        f=draw(I(n),c,dx,dy)
        if k<25 and 8<k:
            q=(tp-.75)/1.1;x,y=(628+14*q)*W/1344,(178+95*q*q)*H/756;u=((x/W)-c[0][0,0])/(c[0][0,-1]-c[0][0,0])*W;v=((y/H)-c[1][0,0])/(c[1][-1,0]-c[1][0,0])*H
            if q<1:cv2.circle(f,(int(u),int(v)),7,(245,225,200),-1,cv2.LINE_AA);cv2.circle(f,(int(u)-2,int(v)-2),3,(255,255,255),-1,cv2.LINE_AA)
        yield NDUST(f,t)
def C26(N=76):
    hd=ell(700,480,150,110,.35)
    for i in range(N):
        t=i/24;tp=i//2/12;yield draw(I('H53'),cam(1.18+.10*ease(i/N),.74,.80),leaves(tp,2)[0],breathe(hd,tp,2,1.6,560))
def C27(N=100):
    arm=ell(700,395,75,55,.45);cb=ell(820,490,110,140,.3);bd=ell(440,330,260,110,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;p=max(0,math.sin(tp*3.3))**.6;j=math.sin(k*2.7)*p;a,b=stretch(cb,820,620,.10*p);dx=arm*(8*p+1.5*j)+a+cb*1.5*j;dy=arm*(13*p+1.5*j)+b+bd*2*j*.5;yield draw(I('H54'),cam(1.08+.10*ease(i/N),.78,.72),dx+grass(tp,3),dy)
def wat(t): return ell(640,650,620,110,.35)*(3*np.sin(gy*.22+t*5)+2*np.sin(gx*.05-t*3))
def C28(N=120):
    cb=ell(650,480,90,140,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;q=ease((t-.9)/.8);c=cam(1+.10*ease(i/N),.88,.84);B=draw(I('H55'),c,wat(tp)+sway(cb,tp,5,610,400,2.4),ell(640,650,620,110)*1.5*np.sin(gx*.04+t*4));f=B
        if q<1:f=blend(draw(I('H49'),c,sway(ell(645,500,90,140,.3),tp,5,610,400,2.4)),B,q)
        f=rain(f,t,int(60+220*q),.10,op=.45*(.35+.65*q));f=splash(f,t,(.2,.80,.85,.97),int(8+34*q));yield flash(f,.35*math.exp(-(t-2.9)/.10),(255,225,190)) if t>2.9 else f
def C29(N=96):
    arm=ell(745,440,70,80,.45);cb=ell(850,480,110,130,.3);hd=ell(700,345,90,70,.4)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;g=max(0,math.sin(tp*4.6))**2;f=draw(I('H91'),cam(1.14+.12*ease(i/N),.76,.66),arm*3*g+grass(tp,5)+sway(cb,tp,3,600,400),arm*12*g-hd*5*g);yield rain(f,t,280,.16,op=.45)
def C30(N=104):
    hd=ell(620,300,200,230,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n='H57' if k<29 else 'H58'
        if n=='H57':c=cam(1.05+.05*ease(k/29),.86,.82);dx,dy=hd*2*math.sin(tp*1.4),hd*5*ease((tp-1.5)/.6)
        else:q=tp-29/12;sx,sy=shake(t,29/12,10,.12);c=cam(1.10+.10*eo(q/.3)+.06*q,.80,.70,sx,sy);a,b=stretch(hd,620,520,.05*math.exp(-q/.12));dx,dy=a,b
        f=rain(draw(I(n),c,dx,dy),t,240,.10,op=.45);yield f
def C31(N=40):
    for i in range(N):
        t=i/24;k=i//2;sx,sy=shake(t,0,30,.18);j=math.sin(k*2.5);arm=ell(760,370,110,110,.4);f=draw(I('H59'),cam(1.30,.72,.55,sx,sy),arm*2*j,arm*2.5*j);f=rain(f,t,280,.16,op=.45)
        if i<5:f=burst(f,1065,600,i//2,80,330,16,.9,8)
        if i<3:f=flash(f,.5-.17*i)
        yield f
def C32(N=124):
    cb=ell(740,480,160,190,.35);bd=ell(470,290,260,130,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12
        if k<6:f=draw(I('H59'),cam(1.10,.8,.72,(RS[k]-.5)*8,(RS[k+9]-.5)*8),Z,-bd*4*ease(k/5))
        elif k<29:
            q=(k-6)/23;j=math.sin(k*2.6);f=draw(I('H61'),cam(1.06+.07*q,.8,.7,(RS[k]-.5)*(6+14*q),(RS[k+9]-.5)*(6+12*q)),cb*2.5*j+grass(tp,5),-cb*10*abs(math.sin(k*.55))*np.clip((700-gy)/250,0,1)-bd*5*abs(math.sin(k*.55)))
        else:
            q=tp-29/12;sx,sy=shake(t,29/12,40,.22);fl=ell(830,360,300,300,.35);f=draw(I('H62'),cam(1.0+.05*ease(q/2.6),.85,.6,sx,sy),fl*6*math.sin(q*2.1)+grass(tp,7),-fl*(-26*math.exp(-q/.25)+5*math.sin(q*1.7)))
            bolt=[0,.05,.34,.40,1.15,1.2];f=np.clip(f*(1+.22*(any(0<=q-b<.05 for b in bolt))),0,255).astype(np.uint8)
        f=rain(f,t if k<29 else 29/12+(tp-29/12)*.45+(i%2)/48,300,.18,op=.5)
        a=0
        if i in (57,58,59):a=(.82,.74,.45)[i-57]
        if i in (60,66,67):a=(.25,.45,.2)[[60,66,67].index(i)]
        yield flash(f,a,(255,248,235)) if a else f
def C33(N=100):
    bd=ell(560,470,350,130,.35);co=ell(1000,470,330,120,.35)
    for i in range(N):
        t=i/24;tp=i//2/12;r=1-ease((t-1.6)/2.2);f=draw(I('H92'),cam(1.14-.06*ease(i/N),.72,.72),grass(tp,3),-bd*5*abs(math.sin(tp*3.0))*np.clip((600-gy)/140,0,1)-co*3*abs(math.sin(tp*3.0+1))*np.clip((600-gy)/120,0,1))
        yield splash(rain(f,t,int(20+230*r),.16,op=.45*max(.15,r)),t,(.05,.6,.95,.97),int(4+28*r),.6*max(.2,r))
def C34(N=88):
    bd=ell(560,470,350,130,.35);co=ell(1000,470,330,120,.35)
    for i in range(N):
        t=i/24;tp=i//2/12;c=cam(1.08+.06*ease(i/N),.72,.72);d=(grass(tp,3),-bd*3.5*math.sin(tp*1.9)*np.clip((600-gy)/140,0,1)-co*2.5*math.sin(tp*1.9+.8)*np.clip((600-gy)/120,0,1));f=draw(I('H93'),c,*d)
        if i<8:f=blend(draw(I('H92'),c,*d),f,(i+1)/9)
        yield FF(f,t,ease((t-1)/1.5))
def C35(N=130):
    q=np.random.RandomState(5).rand(40,4)
    for i in range(N):
        t=i/24;tp=i//2/12;c=cam(1.20-.20*ease(i/N),.88,.84);f=draw(I('H65'),c,grass(tp,3),Z);o=np.zeros((H,W,3),np.float32)
        for a in q:
            x,y=a[0]*.72*W,a[1]*.36*H;g=max(0,math.sin(t*(1.5+2*a[2])+a[3]*9))**3;cv2.circle(o,(int(x),int(y)),2,(255*g,245*g,220*g),-1,cv2.LINE_AA)
        if 2.3<t<3.2:
            p=(t-2.3)/.9;x,y=W*(.10+.34*p),H*(.06+.20*p)
            for j in range(24):cv2.line(o,(int(x-j*9),int(y-j*5.3)),(int(x-j*9-9),int(y-j*5.3-5.3)),tuple(float(v*(1-j/24)*math.sin(p*math.pi)) for v in (255,245,225)),3,cv2.LINE_AA)
        f=FF(add(f,o+cv2.GaussianBlur(o,(0,0),5)*1.5),t,.8);yield fade(f,(N-i)/12)
# ---- 4막
def C36(N=90):
    b,co=ell(460,450,190,210,.35),ell(900,420,110,170,.3)
    for i in range(N):
        t=i/24;tp=i//2/12;dx,dy=env(tp);f=DUST(draw(I('H71'),cam(1+.04*ease(i/N),.9,.83),dx+sway(co,tp,5,560,330),dy+breathe(b,tp,2.3)),t);yield fade(f,(i+1)/14)
def C37(N=80):
    co=ell(790,540,190,90,.4);b=ell(460,450,190,210,.35)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;dx,dy=env(tp);c=cam(1.06,.88,.84)
        if k<7:f=draw(I('H71'),c,dx,dy)
        else:q=eo((k-7)/12);n=.5*math.sin(max(0,k-20)*.9)*6*(k>20)*math.exp(-max(0,k-20)/8);f=draw(I('H72'),c,dx+co*(44*(1-q)+n),dy+breathe(b,tp,2.3))
        yield DUST(f,t)
def C38(N=100):
    ck=ell(690,330,150,90,.4);hd=ell(690,270,210,190,.3);co=ell(995,480,90,130,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;c=math.sin(k*1.0);ey=motes;f=draw(I('H74'),cam(1+.06*ease(i/N),.86,.80),ck*(gx-690)*.02*c+sway(co,tp,5,600,400)+grass(tp,4),hd*2.4*c+ck*(gy-330)*-.035*c);yield DUST(f,t)
def C39(N=130):
    b,co=ell(480,470,170,210,.35),ell(820,440,90,180,.3);ray=np.clip(1-np.hypot((gx-690),(gy-310))/620,0,1)**1.6
    for i in range(N):
        t=i/24;tp=i//2/12;c=cam(1.12-.12*ease(i/N),.88,.84);f=draw(I('H73'),c,grass(tp,4)+sway(co,tp,6,600,330,1.7)+sway(b,tp,3,640,280,1.7,.6),breathe(b,tp,2.2)).astype(np.float32);f+=cv2.resize(samp(ray*(20+5*math.sin(t*1.3)),c[0]*1344,c[1]*756),(W,H))[...,None]*np.array([.45,.9,1.15]);yield DUST(np.clip(f,0,255),t)
def C40(N=88):
    b,co=ell(460,450,190,210,.35),ell(900,420,110,170,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;n='H81' if k<25 else 'H82';dx,dy=env(tp) if k<25 else (Z,Z);f=draw(I(n),cam(1.05+.05*ease(i/50),.84,.80),dx,dy+(breathe(b,tp,2) if k<25 else 0));yield DUST(f,t) if k<25 else f
def C41(N=34):
    for i in range(N):
        t=i/24;sx,sy=(RS[i//2]-.5)*3,(RS[i//2+7]-.5)*3;f=draw(I('H82'),cam(1.30+.05*t,.74,.66,sx,sy));yield f
def C42(N=30):
    for i in range(N):
        t=i/24;k=i//2;q=eo(t/.35);b,co=ell(450,430,220,220,.3),ell(960,420,220,200,.3);f=draw(I('H83'),cam(1.04+.05*t,.86,.8,*shake(t,0,14,.2)),-b*60*(1-q)+b*12*t+co*60*(1-q)-co*12*t,Z)
        if i<4:f=mblur(f,0,61-i*13)
        yield f
def C43(N=100):
    L=layer('H84','H99',(935,440,1215,660),38);cl=L[4];E=ell(660,470,330,220,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;r=RS[(k*3)%900:(k*3)%900+3];st=(k//2)*2;u=(k%5)/5;X=-70+250*(tp/3.9)**1.15;im=paste(cl,L,X,-26*math.sin(u*math.pi),1,-5*math.sin(u*6.28));a,b=stretch(E,660,620,.035*math.sin(st*2.1));f=draw(im,cam(1.03,.9,.84,(r[0]-.5)*12,(r[1]-.5)*9),a+E*(RS[st+30]-.5)*16,b)
        if k%5==0:f=burst(f,W*(.35+.25*r[0]),H*(.5+.2*r[1]),k,50,170,8,.85,7)
        yield f
def C44(N=130):
    E=ell(890,338,60,26,.5)
    for i in range(N):
        t=i/24;k=i//2;f=draw(I('H85'),cam(1.34-.34*ease(i/N),.80,.42),E*(RS[k]-.5)*9+E*(gx-890)*.10*math.sin(k*2.1),E*(gy-345)*.2*math.sin(k*1.7));yield DUST(f,t,.7)
def C45(N=116):
    E=ell(675,560,180,130,.3)
    for i in range(N):
        t=i/24;k=i//2;tp=k/12;w=0
        for t0,a in ((1.5,7),(2.7,11)):
            if tp>=t0:w+=a*math.exp(-(tp-t0)/.35)*math.sin((tp-t0)*22)
        dx,dy=env(tp);f=draw(I('H86'),cam(1+.16*ease(i/N),.82,.82),dx+E*np.clip((640-gy)/180,0,1)*w,dy);f=f*np.array([1.0,.93,.90]);yield fade(DUST(np.clip(f,0,255),t),min(1,(N-i)/14))
def C46(N=72):
    b=np.zeros((H,W,3),np.uint8);b[:]=(18,20,24)
    for i in range(N):t=i/24;yield fade(text(b,'Tomorrow, again.',t,.25,2.8,.5,140),(N-i)/8)
ORDER='C01 C02 C03 C04 C05 C06 C07 C08 C09a C09b C09c C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 C25 C26 C27 C28 C29 C30 C31 C32 C33 C34 C35 C36 C37 C38 C39 C40 C41 C42 C43 C44 C45 C46'.split()
G=globals()
def length(c): return 120 if c=='C16' else G[c].__defaults__[0]
def out(fn): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-r','24',fn],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
if __name__=='__main__':
    os.makedirs('/home/claude/hb/c',exist_ok=True);m=sys.argv[1]
    if m=='len':
        t=0
        for c in ORDER:print(c,round(t,3));t+=length(c)/24
        print('합계',t)
    elif m=='still': # still C01:10,40 ...
        L=[]
        for a in sys.argv[3:]:
            c,ix=a.split(':');ix=[int(v) for v in ix.split(',')]
            for i,f in enumerate(G[c]()):
                if i in ix:f=cv2.resize(np.asarray(f,np.uint8),(640,360),interpolation=3);cv2.putText(f,f'{c} {i}',(6,350),0,.7,(0,0,0),4);cv2.putText(f,f'{c} {i}',(6,350),0,.7,(0,255,255),1);L.append(f)
                if i>=max(ix):break
        while len(L)%4:L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[j:j+4]) for j in range(0,len(L),4)]))
    else:
        for c in sys.argv[2:]:
            p=out(f'/home/claude/hb/c/{c}.tmp.mp4');n=0
            for f in G[c]():p.stdin.write(np.asarray(f,np.uint8).tobytes());n+=1
            p.stdin.close();assert p.wait()==0 and n==length(c);os.replace(f'/home/claude/hb/c/{c}.tmp.mp4',f'/home/claude/hb/c/{c}.mp4');print(c,n,flush=True)
