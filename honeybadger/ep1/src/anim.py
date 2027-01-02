import cv2,numpy as np,subprocess,sys,math
W,H=1920,1080;SW,SH=2880,1620;S=SW/1344;FPS=24
R=lambda n:cv2.imread(n+'_u.png')
gw,gh=480,270
gx,gy=np.meshgrid((np.arange(gw)+.5)/gw*1344,(np.arange(gh)+.5)/gh*756)  # 그림 좌표(1344x756)
gx=gx.astype(np.float32);gy=gy.astype(np.float32)
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ell(cx,cy,rx,ry,soft=.35):
    d=np.sqrt(((gx-cx)/rx)**2+((gy-cy)/ry)**2);return 1-sm(d,1-soft,1+soft)
def grid(z,ax,ay,pan=(0,0)):
    """z배 확대, (ax,ay)=고정점(0~1)"""
    u=(gx/1344-ax)/z+ax+pan[0];v=(gy/756-ay)/z+ay+pan[1];return u*1344,v*756
def samp(f,u,v): return cv2.remap(f.astype(np.float32),(u/1344*gw-.5).astype(np.float32),(v/756*gh-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def draw(img,u,v,dx,dy):
    mu=cv2.resize(((u-samp(dx,u,v))*S-.5).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    mv=cv2.resize(((v-samp(dy,u,v))*S-.5).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    return cv2.remap(img,mu,mv,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ease(t): t=min(1,max(0,t));return t*t*(3-2*t)
def patch(base,var,cx,cy,rx,ry,soft=.18):
    Y,X=np.mgrid[0:SH,0:SW].astype(np.float32);d=np.sqrt(((X/S-cx)/rx)**2+((Y/S-cy)/ry)**2)
    m=(1-sm(d,1-soft,1+soft))[...,None];return np.clip(base*(1-m)+var*m,0,255).astype(np.uint8)
def morph(a,b,t):
    k=3;ga,gb=[cv2.cvtColor(cv2.resize(x,(SW//k,SH//k),interpolation=cv2.INTER_AREA),6) for x in (a,b)]
    D=cv2.DISOpticalFlow_create(2);f=cv2.resize(D.calc(ga,gb,None),(SW,SH))*k;g=cv2.resize(D.calc(gb,ga,None),(SW,SH))*k
    Y,X=np.mgrid[0:SH,0:SW].astype(np.float32)
    A=cv2.remap(a,X-f[...,0]*t,Y-f[...,1]*t,1);B=cv2.remap(b,X-g[...,0]*(1-t),Y-g[...,1]*(1-t),1)
    return cv2.addWeighted(A,1-t,B,t,0)
def motes(n,seed,col,size,spd,area=(0,0,1,1),blink=0):
    r=np.random.RandomState(seed);p=r.rand(n,8)
    def f(im,t):
        lay=np.zeros((H//2,W//2,3),np.float32)
        for q in p:
            x=area[0]+((q[0]+t*spd*(q[2]-.3))%1)*(area[2]-area[0]);y=area[1]+((q[1]-t*spd*.6*(q[3]+.2))%1)*(area[3]-area[1])
            x+=.006*math.sin(t*1.3+q[4]*9);y+=.006*math.cos(t*1.1+q[5]*9)
            a=(.35+.65*q[6]) * (1 if not blink else max(0,math.sin(t*(1.2+q[7])+q[4]*12))**2)
            cv2.circle(lay,(int(x*W/2*8),int(y*H/2*8)),int((size*(.5+q[7]))*8/2),tuple(float(c*a) for c in col),-1,cv2.LINE_AA,3)
        g=cv2.GaussianBlur(lay,(0,0),size*1.3);lay=cv2.resize(lay*.8+g*1.2,(W,H))
        return np.clip(im+lay,0,255).astype(np.uint8)
    return f
def grass(t,amp,regs):
    dx=np.zeros((gh,gw),np.float32)
    for m,y0,y1,ph in regs:
        h=np.clip((y1-gy)/(y1-y0),0,1)**1.4
        dx+=m*h*amp*(math.sin(t*1.9+ph)*.7+np.sin(t*3.1+gx*.02+ph)*.3+.35)
    return dx
def leaves(t,m,a): return m*a*np.sin(t*2.1+gx*.021+gy*.013),m*a*.6*np.sin(t*1.7+gx*.017-gy*.02)
def out(fn): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-r','24',fn],stdin=subprocess.PIPE)

# ---- 맛없는 꿀
def taste():
    b,e,c=R('taste'),R('taste_eye'),R('taste_chew')
    E=patch(b,e,735,255,125,62);C=patch(b,c,715,285,165,150)
    Eh=patch(b,morph(b,e,.5),735,255,125,62);Ch=patch(b,morph(b,c,.5),715,285,165,150)
    # 12장/초 타이밍표
    seq=[b,b]+[Ch,C,C,Ch,b]*2+[b,Ch,C,C,C,Ch,b,b]+[b]*3+[Ch,C,C,C,C,Ch]+[b]*9+[Eh]+[E]*12+[Eh]+[b]*40
    body=ell(600,560,330,290,.4);head=ell(700,270,215,190,.3);drip=ell(805,600,26,42,.5)
    bush=[(ell(140,560,200,170),420,756,0),(ell(1240,620,170,170),470,756,2)];lv=ell(70,60,200,90)+ell(1180,70,260,90)
    dust=motes(26,3,(70,150,210),2.2,.03)
    for i in range(120):
        t=i/FPS;k=i//2;tp=k/12
        u,v=grid(1+.055*ease(i/119),1,1)
        br=math.sin(tp*1.9-.6)
        sigh=ease((tp-3.05)/.5)-ease((tp-4.1)/.6)*.6   # 눈 감으며 한숨, 어깨가 내려감
        dx=grass(tp,4,bush);dy=-body*2.4*br*np.clip((700-gy)/400,0,1)
        dy=dy+(head*3.2+body*2.5)*sigh;lx,ly=leaves(tp,lv,2.2);dx=dx+lx;dy=dy+ly
        d=(tp*.33)%1;dy=dy+drip*np.clip((gy-565)/45,0,1)*16*ease(d)
        yield dust(draw(seq[k],u,v,dx,dy),t)
# ---- 기다림: 노을 -> 밤
def wait():
    a,n=R('wait'),R('night')
    body=ell(395,455,190,200,.35);head=ell(462,335,95,85,.35)
    gr=[(ell(90,640,170,190),430,790,0),(ell(1230,620,210,210),420,790,1.7),(ell(60,470,150,110),380,600,.8)]
    lv=(1-sm(gy,150,270))*(1-sm(abs(gx-640),120,190)*0)*sm(abs(gx-655),70,170)
    ff=motes(22,8,(90,230,200),3.2,.012,(.02,.45,.98,.95),1);dust=motes(24,5,(60,140,210),2.2,.03)
    X0=np.mgrid[0:H,0:W][1].astype(np.float32);hmask=ell(478,335,92,78,.3)
    N=168
    for i in range(N):
        t=i/FPS;k=i//2;tp=k/12
        m=ease((t-2.3)/2.2)
        u,v=grid(1+.06*ease(i/(N-1)),1,1)
        br=math.sin(tp*1.7)
        dx=grass(tp,4.5,gr);dy=-body*2.2*br*np.clip((600-gy)/300,0,1)
        dy=dy+head*(2.5*ease((t-4.6)/1.0))        # 밤이 되면 고개가 조금 더 떨어짐
        lx,ly=leaves(tp,lv.astype(np.float32),2.0);dx=dx+lx;dy=dy+ly
        hm=ease(np.clip(m*1.5-.17,0,1));hy=hmask*np.clip((gx-412)/100,0,1.15)*9.;hx=hmask*2.
        if m<=0: f=draw(a,u,v,dx,dy)
        elif m>=1: f=draw(n,u,v,dx,dy)
        else:
            fa=draw(a,u,v,dx+hx*hm,dy+hy*hm).astype(np.float32);fn_=draw(n,u,v,dx-hx*(1-hm),dy-hy*(1-hm)).astype(np.float32)
            q=np.clip((m*1.5-X0/W*.5),0,1)[...,None];q=q*q*(3-2*q);w=4*q*(1-q)
            f=np.clip((fa*(1-q)+fn_*q)*(1-w*.06)+w*np.array([8,0,16],np.float32),0,255).astype(np.uint8)
        if m<.6:f=dust(f,t)
        if m>.5:
            g=ff(f,t);f=cv2.addWeighted(f,1-ease((m-.5)*2),g,ease((m-.5)*2),0)
        if t>6.6: f=(f*(1-ease((t-6.6)/.38))).astype(np.uint8)
        yield f
# ---- 구덩이
def pit():
    a=R('pit16');cob=(ell(630,470,120,150,.3));bad=ell(735,165,75,62,.35)
    sh=(sm(gx,400+ (384-gy)*.12,520)*(1-sm(gx,800,900+(gy-384)*.1)))*sm(gy,60,260)*(1-sm(gy,520,700))
    lv=ell(560,70,90,70)+ell(850,60,90,70);dust=motes(60,14,(120,200,235),2.4,.045,(.28,.1,.72,.9));roots=ell(1040,140,60,150)+ell(300,150,60,160)
    N=84
    for i in range(N):
        t=i/FPS;k=i//2;tp=k/12
        u,v=grid(1.10-.10*ease(i/(N-1)),.97,.80)
        h=np.clip((600-gy)/230,0,1)**1.5
        up=ease((tp-1.0)/.5)                      # 오소리를 알아보고 고개를 더 든다
        dx=cob*h*(5*math.sin(tp*2.1)+4*up);dy=-cob*h*(9*up+1.5*math.sin(tp*1.8))
        pk=ease((tp-.35)/.25);dy=dy+bad*(13*(1-pk)-1.5*math.sin(tp*2.6));dx=dx+bad*2*math.sin(tp*1.3)
        lx,ly=leaves(tp,lv,2);dx=dx+lx+roots*1.5*np.sin(tp*1.2+gy*.02);dy=dy+ly
        f=draw(a,u,v,dx,dy).astype(np.float32)
        s=samp(sh*(.07+.05*np.sin(t*1.7+gx*.05)),u,v);f*=1+cv2.resize(s,(W,H))[...,None]
        f=dust(np.clip(f,0,255),t)
        if t<.3:f=(f*ease(t/.3)).astype(np.uint8)
        yield f
if __name__=='__main__':
    fn={'taste':taste,'wait':wait,'pit':pit}
    if sys.argv[1]=='still':
        pick={'taste':[8,30,90],'wait':[10,84,150],'pit':[6,60]};L=[]
        for k,ix in pick.items():
            for i,f in enumerate(fn[k]()):
                if i in ix:L.append(cv2.resize(f,(960,540),interpolation=3))
                if i>=max(ix):break
        L.append(np.zeros_like(L[0]));cv2.imwrite('st.jpg',np.vstack([np.hstack(L[j:j+3]) for j in (0,3,6)]))
    else:
        for k in sys.argv[1:]:
            p=out(f'c_{k}.tmp.mp4')
            for f in fn[k]():p.stdin.write(f.tobytes())
            p.stdin.close();assert p.wait()==0
            import os;os.replace(f'c_{k}.tmp.mp4',f'c_{k}.mp4');print(k,flush=True)
