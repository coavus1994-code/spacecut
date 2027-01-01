import numpy as np, cv2
from cast import *
from hud import *
from cam import shoot
from inner import K,Kl,dots,spark,FR
import inner as _in
PORCH=porch(); BX,BY=62,200
def sprite(fn,w=OW,h=OH): c=Cv(w,h); fn(c); return c.spr()
B_back=sprite(lambda c:boot(c,aff(1.,0.,BX,BY),'back')); B_front=sprite(lambda c:boot(c,aff(1.,0.,BX,BY),'front'))
B_up=sprite(lambda c:boot(c,aff(.80,0.,150+95*.8,212+90*.8,-1.,-1.))); HAND=sprite(lambda c:hand(c,118,176,1.))
_fc={}
LEGA=sprite(lambda c:foot(c,aff(1.0,.95,150,370),sc=1.),560,620)
def legspr(key,fn):
    if key not in _fc: _fc[key]=sprite(fn)
    return _fc[key]
def dpaste(o,g,c,x,y,w=300,h=520): # dots() works on the skin canvas size, so draw directly here
    pass
def dd(o,g,P,c,gl=0.):
    for x,y,s in P:
        x=int(round(x));y=int(round(y));s=int(s)
        if s>0 and 0<=x<OW-s and 0<=y<OH-s: o[y:y+s,x:x+s]=c; g[y:y+s,x:x+s]=gl
def shade(o,cx,cy,rx,ry,a=.45): yy,xx=np.mgrid[0:OH,0:OW]; m=((xx-cx)/rx)**2+((yy-cy)/ry)**2<1; o[m]=o[m]*(1-a)+np.array((22,20,52))*a
def fly(o,g,i,x,y,c): # butterfly
    w=int(round(3.4+2.6*np.sin(i*.55))); x=int(x);y=int(y); d=tuple(q*.72 for q in c)
    for s in (-1,1):
        for k in range(w+1):
            xx=x+s*(1+k); h=1+min(k,3)
            if 3<xx<OW-3: o[y-h-2:y+1,xx]=c if k<w else INK; o[y+1:y+1+max(1,h-1),xx]=d if k<w-1 else INK
    o[y-2:y+4,x]=INK
def putspi(o,g,s,x,y,clip=None): paste(o,g,s,x-115+s.x0,y-95+s.y0,clip)
def puff(o,g,x,y,u,n=12,c=(214,222,236)):
    for k in range(n): a_,b_,c_,d,e,f=FR[k+7]; s=(-1)**k; dd(o,g,[(x+s*(10+u*46*(.4+a_)),y-u*14*b_-2,max(0,int(5*(1-u)*(0.5+c_))))],c)
def base(i):
    o=PORCH.copy(); g=np.zeros((OH,OW),np.float32); fly(o,g,i,222+26*np.sin(i*.0701*.5)+9*np.sin(i*.21),206+14*np.sin(i*.14),(255,196,84)); return o,g
def comic(im,k): L=cv2.GaussianBlur(im.astype(np.float32).mean(2),(0,0),2.); o=np.zeros_like(im); A=(((226,26,40),(24,4,16),(255,250,240)),((255,214,60),(206,16,36),(255,255,255)))[k]; o[:]=A[0]; o[L<74]=A[1]; o[L>172]=A[2]; return o
def peek(i): # spider in the boot at the loop point; i may be negative
    return dict(y=BY-14+1.2*np.sin(i*.35),look=(.25,-.9))
def outer(i):
    hud=Hud()
    if i<32 or i>=800:
        o,g=base(i if i<400 else i-896); j=i if i<400 else i-896 # j<0: coming round to the start
        front=True; shade(o,BX+98,BY+198,118,9) if i<32 or i>=864 else None
        if i<32 or i>=864: paste(o,g,B_back,B_back.x0,B_back.y0)
        if i<32:
            p=peek(j); duck=K(i,(11,0),(20,46)); m='calm' if i<7 else 'shock'; clip=np.zeros((OH,OW),bool); clip[:BY+18]=True; putspi(o,g,spider(.84,p['look'],m,i,(1,1+.10*(7<=i<11)),'grip'),BX+52,p['y']+duck-3*(7<=i<11),clip)
        if j>-14 and j<32:
            y=K(j,(-14,-150),(0,-74),(9,-52),(31,34)); an=.95+.05*np.sin(j*.2); paste(o,g,LEGA,LEGA.x0+BX+10-150,LEGA.y0+120+y-370)
        if i<32: paste(o,g,B_front,B_front.x0,B_front.y0)
        if i>=864: # spider climbs back in
            u=K(i,(868,0),(880,1)); v=Kl(i,(879,0),(889,1)); w=K(i,(889,0),(896,1)); x0,y0=214,392
            if i<880: putspi(o,g,spider(.62,(-.6,-.2),'smug' if i>868 else 'angry',i,(1,1),'run' if i>867 else 'stand'),x0-(x0-222)*u,y0); paste(o,g,B_front,B_front.x0,B_front.y0); putspi(o,g,spider(.62,(-.6,-.2),'smug',i,(1,1),'run' if i>867 else 'stand'),x0+10*u,y0)
            elif i<889: x=224+(BX+52-224)*v; y=392+(BY-26-392)*v-90*np.sin(v*np.pi)*.55; paste(o,g,B_front,B_front.x0,B_front.y0); putspi(o,g,spider(.66,(-.3,-.3),'smug',i,(1,1),'flail'),x,y)
            else: p=peek(j); q=BY-26+(p['y']-BY+26+18*np.sin(w*np.pi))*min(1,w*1.0) ; clip=np.zeros((OH,OW),bool); clip[:BY+18]=True; putspi(o,g,spider(.84,p['look'],'calm',j,(1,1),'grip'),BX+52,q,clip)
            if i>=889:
                if j>-14: y=K(j,(-14,-150),(0,-74)); paste(o,g,LEGA,LEGA.x0+BX+10-150,LEGA.y0+120+y-370)
                paste(o,g,B_front,B_front.x0,B_front.y0)
            elif j>-14: y=K(j,(-14,-150),(0,-74)); paste(o,g,LEGA,LEGA.x0+BX+10-150,LEGA.y0+120+y-370)
            hx=K(i,(864,0),(868,0),(878,-170)); s=HAND; paste(o,g,s,s.x0+hx-34,s.y0+62)
            if i<876: puff(o,g,BX+95,BY+196,(i-864)/12.,18)
        elif i>=800:
            hx=K(i,(800,-150),(807,0),(846,0),(853,-10)); hy=K(i,(800,-60),(807,0),(845,0),(852,-330)); sh=np.sin((i-806)*2*np.pi/8.)*(806<=i<838)*K(i,(806,0),(809,1),(830,1),(838,0)); dy=7*sh
            if i<852: shade(o,186,398,40+6*sh,5,.3); b=B_up.rot(.11*sh,118,176); paste(o,g,b,118+b.x0+hx,176+b.y0+hy+dy); h=HAND.rot(.05*sh,60,176); paste(o,g,h,60+h.x0+hx,176+h.y0+hy+dy)
            else: y=K(i,(852,-330),(863,0)); [paste(o,g,q,q.x0,q.y0+y) for q in (B_back,B_front)]; paste(o,g,HAND,HAND.x0-34,HAND.y0+62+y)
            if 816<=i: # out falls the spider
                f=min(16,i-816); y=296+(392-296)*(f/16.)**2; x=186+28*f/16.; 
                if i<832: putspi(o,g,spider(.62,(0,.3),'shock',i,(1,1.08),'flail'),x,y)
                else:
                    q=i-832; sq=(1+.35*np.exp(-q*.35)*np.cos(q*.9),1-.35*np.exp(-q*.35)*np.cos(q*.9)); m='dizzy' if i<848 else 'angry'; shade(o,214,412,34,5,.35); lk=(np.cos(i*.7)*.8,np.sin(i*.7)*.8) if m=='dizzy' else (0,-.1); putspi(o,g,spider(.62,lk,m,i,sq,'stand'),214,392+12*(1-sq[1]))
                    if i<844: puff(o,g,214,412,q/12.,10)
                    if i<848: [dd(o,g,[(214+24*np.cos(i*.3+k*2.1)-1,352+6*np.sin(i*.3+k*2.1),3)],(255,232,110),.9) for k in range(3)]
            if 806<=i<838: [dd(o,g,[(184+(a_-.5)*40,290+((i*.05+b_)%1)*110,1+int(c*2))],(232,214,180)) for a_,b_,c,*_ in FR[:12]] # grit
        if i<32: cam=[K(i,(0,150),(32,138)),K(i,(0,260),(32,262)),K(i,(0,1.),(32,1.13))]
        else: cam=[K(i,(800,160),(806,150),(896,150)),K(i,(800,250),(806,260),(896,260)),K(i,(800,1.16),(808,1.),(830,1.),(834,1.03),(846,1.0),(896,1.))]; cam[1]+=3*np.sin(i*2.6)*max(0,1-abs(i-833)/5.) + 4*np.sin(i*2.6)*max(0,1-abs(i-865)/5.)
        if i<32: hud.title('HOW BAD IS A',135,40,20); hud.title('BROWN RECLUSE',135,58,30,YL); hud.title('SPIDER BITE?',135,84,30,YL)
        elif i<848: 
            if i>=803: k=min(1,(i-802)/3.); hud.title('SHAKE YOUR SHOES!',135,46+int(6*(1-k)),30 if False else 30,YL)
        elif i<892: k=min(1,(i-847)/3.); hud.title('SHARE THIS WITH A FRIEND',135,42+int(6*(1-k)),20); hud.title('WHO NEVER CHECKS',135,62+int(6*(1-k)),30,YL)
        return shoot(o,g,cam,hud,.30 if i==800 else 0,vig=.7)
    if i<80: # cut-away boot
        o=INSIDE.copy(); g=np.zeros((OH,OW),np.float32); land=K(i,(32,0),(46,1)); y=-190*(1-land)**1.3-(3*np.sin((i-46)*.9)*np.exp(-(i-46)*.35) if i>46 else 0); pin=K(i,(43,0),(47,1)); hx=-10*pin; L=legspr('B',lambda c:foot(c,aff(2.55,0.,160,330),sc=2.55,ink=2,jean=False)) if False else HEEL
        mood='shock' if i<54 else 'angry'; bite=K(i,(61,0),(64,1)); rot=-1.25*bite; lk=(.2,-1) if i<46 else ((.3,-.4) if i<54 else (0,0) if i<60 else (.9,.1)); sq=(1-.34*pin+.10*(i>=54),1+.16*pin-.05*(i>=54)); s=spider(1.34,lk,mood,i,sq,'stand' if i<45 else 'pinned',fang=K(i,(56,0),(61,1)),w=230,h=190)
        x=110-9*pin+14*bite; yy_=352-4*pin-(2.*np.sin(i*2.3) if 54<=i<62 else 0)
        if bite>0: s2=s.rot(rot,115,95); paste(o,g,s2,x+s2.x0,yy_+s2.y0)
        else: paste(o,g,s,x-115+s.x0,yy_-95+s.y0)
        paste(o,g,L,L.x0+hx+4*(1-bite)*0,L.y0+y)
        if bite>0: s2=s.rot(rot,115,95); paste(o,g,s2,x+s2.x0,yy_+s2.y0)
        if 46<=i<58: puff(o,g,190,404,(i-46)/12.,14,(232,206,168))
        z=K(i,(32,1.0),(46,1.03),(54,1.12),(62,1.16)); cx=K(i,(32,150),(54,142),(62,140)); cy=K(i,(32,262),(54,300),(62,312)); 
        if i>=66: u=((i-66)/14.)**2.2; z=1.16*(7.5/1.16)**u; cx=140+(150-140)*min(1,u*4); cy=312+(352-312)*min(1,u*4)
        if 46<=i<52: cy+=5*np.sin(i*2.7)*(52-i)/6.
        if 64<=i<72: cx+=4*np.sin(i*3.1)
        im=shoot(o,g,[cx,cy,z],hud,.35*max(0,(i-76)/4.),vig=1.)
        if i in(64,65): im=comic(im,i-64)
        return im
    # months later: the same heel, healed
    o,g=base(i); t=K(i,(756,0),(760,1),(764,0),(772,0),(776,1),(780,0),(788,0),(792,1),(796,0)); s=1.5; shade(o,150,433,128,9); a=-.10*t; P0=np.array((84,44.)); O=np.array((82,360.)); pv=O+P0*s; c,q=np.cos(-a),np.sin(-a); off=pv-np.array((P0[0]*s*np.cos(-a)-P0[1]*s*np.sin(-a),P0[0]*s*np.sin(-a)+P0[1]*s*np.cos(-a))); M=aff(s,-a*-1,*(pv-aff(s,-a*-1)([P0])[0])); L=legspr(('C',round(a,3)),lambda c_:foot(c_,M,sc=s,scar=1)); paste(o,g,L,L.x0,L.y0); u=min(1,(i-736)/16.); u=1-(1-u)**3; sc=M([(-23,17)])[0]
    z=7.0*(1./7.0)**u if u<1 else 1.; w=(1/z-1/7.)/(1-1/7.); cam=[sc[0]+(150-sc[0])*w,sc[1]+(262-sc[1])*w,z]
    hud.tag('MONTHS LATER',99,GR); hud.label(['SMALL SCAR'],96,268,i-752,800-i,(135+(sc[0]-cam[0])*z,240+(sc[1]-cam[1])*z),cols=[WH])
    return shoot(o,g,cam,hud,.30*max(0,1-(i-736)/5.),vig=.7)
def inside():
    """the boot with its wall cut open: leather, foam, lining, insole"""
    c=Cv(OW,OH); yy,xx=np.mgrid[0:OH,0:OW]; o=np.zeros((OH,OW,3),np.float32); G=R('100a18','1a1224','261a32','362642','4c3654','66486a','8a6886','b890ac'); l=5.2-yy/130.-np.abs(xx-190)/150.+noise(OH,OW,2,2,3)*.12+((xx+yy)%2)*.25; l+=1.3*np.clip(1-np.abs(xx-150-(yy-60)*.25)/(46+yy*.16),0,1)*(1-yy/430.); o[:]=G[np.clip(l,0,7).astype(int)]
    for x0,y in ((96,120),(96,210),(96,300)): cv2.line(o,(x0,y),(OW,y+34),G[1].tolist(),1)
    wob=lambda y,a:a*np.sin(y*.013+1.); Y=np.arange(-10,OH+20,30)
    def band(x0,x1,ramp,bias,nz,sd,ink=1): m=c.mask([(x0+wob(y,5)+14*np.exp(-((y-330)/110.)**2),y) for y in Y]+[(x1+wob(y,5)+16*np.exp(-((y-330)/110.)**2)*-1+22*np.exp(-((y-330)/110.)**2),y) for y in Y[::-1]],True,6); ll=c.form(m,(x1-x0)*.5,bias=bias)+nz; c.put(m,ll,ramp,ink); return m
    m=band(-30,22,LEA,-.2,noise(OH,OW,3,3,4)*.4,1,2); [c.line([(21+wob(y,5)+14*np.exp(-((y-330)/110.)**2)-5,y),(21+wob(y+6,5)+14*np.exp(-((y-330)/110.)**2)-5,y+6)],2.,WELT[5],False,m) for y in range(0,OH,12)]
    f=band(24,46,FOAM,-.1,noise(OH,OW,1,1,5)*.5,2,1); rg=np.random.default_rng(3)
    for _ in range(150): y=rg.uniform(0,OH); x=rg.uniform(24,62); q=c.ell(x,y,rg.uniform(1,2.6),rg.uniform(1,2.4))&f; c.c[q]=FOAM[1]
    band(48,58,PAD,.2,(yy%6<2)*-.9,3,1)
    # insole + midsole + outsole
    for y0,y1,ramp,nz,ink in ((404,420,PAD,((xx+yy*2)%9<2)*-.9,2),(421,446,FOAM,noise(OH,OW,1,1,6)*.5,1),(447,462,WELT,(xx%12<2)*-1.6,1),(463,540,SOLE,noise(OH,OW,2,3,7)*.3,2)): m=c.mask([(-10,y0+2),(60,y0),(OW+10,y0),(OW+10,y1),(-10,y1)],False); c.put(m,c.form(m,(y1-y0)*.5)+nz,ramp,ink)
    o[c.a]=c.c[c.a]; return o
INSIDE=inside(); HEEL=sprite(lambda c:foot(c,aff(2.55,0.,226,288),sc=2.55,ink=2,jean=False))
