# inside the skin: bite, damage, first aid, healing. Every function of i is in film frames (30 fps)
import numpy as np, cv2, numba as nb, pal
from props import *
from hud import *
from skin import draw,CW,CH,S0,Y0,Y,CMX,GCp,GVp
rg=np.random.default_rng(4); FG,FC,CL,BT,CRU=fang(),faucet(),cloth(),bottle(),crust()
bt=BT; 
def K(i,*p):
    if i<=p[0][0]: return p[0][1]
    for (a,u),(b,v) in zip(p[:-1],p[1:]):
        if i<b: q=(i-a)/(b-a); q=q*q*(3-2*q); return u+(v-u)*q
    return p[-1][1]
def Kl(i,*p): return float(np.interp(i,[q[0] for q in p],[q[1] for q in p]))
bell=lambda w,p=2.,c=0.: np.exp(-np.abs((Y-Y0-c)/w)**p)
dome=lambda w: np.sqrt(np.maximum(0,1-((Y-Y0)/w)**2))
# ---- background: dark air with a faint cobweb
def mkair():
    o=np.empty((CH,CW,3),np.float32); yy,xx=np.mgrid[0:CH,0:CW]; r=np.hypot(xx-60,yy-300)/330.; 
    for j in range(3): o[...,j]=np.array((16,26,48))[j]*(1-np.clip(r,0,1))+np.array((7,11,24))[j]*np.clip(r,0,1)
    o=np.floor(o/3)*3; m=np.zeros((CH,CW),np.uint8); c=(-10,120); A=np.linspace(-.9,1.5,11)
    for a in A: cv2.line(m,c,(int(c[0]+900*np.cos(a)),int(c[1]+900*np.sin(a))),1,1)
    for q in range(1,11):
        R=q*34.; P=[(c[0]+R*(1+.02*q)*np.cos(a),c[1]+R*np.sin(a)) for a in A]
        for a,b in zip(P[:-1],P[1:]): mid=((a[0]+b[0])/2*.93+c[0]*.07,(a[1]+b[1])/2*.93+c[1]*.07); s=spline([a,mid,b],6).astype(int); cv2.polylines(m,[s.reshape(-1,1,2)],False,1,1)
    o[m>0]+=np.array((10,20,30)); return o
from scipy.ndimage import gaussian_filter as _gf
_d=_gf(np.random.default_rng(9).normal(size=(CH,CW)),1.6); DIS=(_d-_d.min())/(_d.max()-_d.min())
AIRB=mkair(); DUST=rg.uniform(0,1,(46,4))
@nb.njit(cache=True)
def water(out,gl,P,rad,t,ramp,um,al):
    CH,CW=out.shape[:2]; n=len(P); S=0.
    for i in range(n-1):
        ax,ay=P[i]; dx=P[i+1,0]-ax; dy=P[i+1,1]-ay; L=np.sqrt(dx*dx+dy*dy)+1e-6; r=rad[i]+1.5
        for y in range(max(0,int(min(ay,ay+dy)-r-2)),min(CH,int(max(ay,ay+dy)+r+3))):
            for x in range(max(0,int(min(ax,ax+dx)-r-2)),min(CW,int(max(ax,ax+dx)+r+3))):
                if um[y,x]>=0: continue
                q=((x-ax)*dx+(y-ay)*dy)/(L*L)
                if q<-.02 or q>1.02: continue
                la=((x-ax)*dy-(y-ay)*dx)/L; s=S+q*L; rr=rad[i]+(rad[i+1]-rad[i])*q; rr*=1+.10*np.sin(s*.16-t*.75)+.07*np.sin(s*.41-t*1.3); f=la/rr
                if abs(f)>1: continue
                k=3.4+1.3*np.sin(s*.11-t*.9+f*2.2)*np.cos(f*3.1+np.sin(s*.05-t*.4)*2); e=(1-abs(f))*rr
                if e<1.3: k=1.6 if f<0 else 6.6
                elif e<2.6: k=6.2 if f>0 else 3.
                if np.sin(s*.33-t*2.1+f*7)>.93: k=7
                k=int(min(7,max(1,k+.5)))
                for j in range(3): out[y,x,j]=out[y,x,j]*(1-al)+ramp[k,j]*al
        S+=L
@nb.njit(cache=True)
def bubble(out,cx,cy,r,a=.30):
    CH,CW=out.shape[:2]
    for y in range(max(0,int(cy-r-1)),min(CH,int(cy+r+2))):
        for x in range(max(0,int(cx-r-1)),min(CW,int(cx+r+2))):
            d=np.hypot(x-cx,y-cy)
            if d>r+.3: continue
            nx=(x-cx)/r; ny=(y-cy)/r
            if d>r-1.1: c0,c1,c2,w=(244.,252.,255.,.95) if nx+ny<.2 else (120.,190.,232.,.9)
            elif (nx+.42)**2+(ny+.42)**2<.045: c0,c1,c2,w=255.,255.,255.,1.
            elif d>r*.72 and nx+ny>.7: c0,c1,c2,w=255.,214.,246.,.55
            else: c0,c1,c2,w=196.,236.,255.,a
            out[y,x,0]+=(c0-out[y,x,0])*w; out[y,x,1]+=(c1-out[y,x,1])*w; out[y,x,2]+=(c2-out[y,x,2])*w
def dots(out,gl,P,c,g=0.,um=None):
    for x,y,s in P:
        x=int(round(x));y=int(round(y)); s=int(s)
        if s>0 and 0<=x<CW-s and 0<=y<CH-s: out[y:y+s,x:x+s]=c; gl[y:y+s,x:x+s]=g
FR=rg.uniform(0,1,(60,6))
def spark(out,gl,x,y,r,c=(255,255,255)):
    for d in range(-int(r),int(r)+1):
        for a,b in ((d,0),(0,d)):
            X,Y_=int(x+a),int(y+b)
            if 0<=X<CW and 0<=Y_<CH: out[Y_,X]=c; gl[Y_,X]=1.
    if r>3: dots(out,gl,[(x-1,y-1,3)],c,1.)
def inner(i):
    """returns art canvas, glow, camera (cx,cy,zoom), hud"""
    out=AIRB.copy(); gl=np.zeros((CH,CW),np.float32); hud=Hud(); shx=shy=0.
    for a,b,c,d in DUST: x=(a*170+i*(.10+.2*c))%170; y=(b*CH+10*np.sin(i*.02+d*9))%CH; out[int(y),int(x)]=out[int(y),int(x)]+np.array((30,46,62))*(.5+.5*np.sin(i*.07+d*20))
    k=dict(t=i)
    press=K(i,(84,0),(95,1),(97,.35),(126,.3),(136,0)); pierce=K(i,(94,0),(97,1),(122,1),(133,0))
    sw=-26*press*bell(15,1.8)+Kl(i,(100,0),(128,7),(176,15),(262,15),(336,7),(400,6),(470,3),(560,0))*bell(78)
    k['inf']=Kl(i,(97,0),(104,.28),(128,.55),(176,.98),(262,.98),(330,.62),(400,.66),(520,.42),(700,.18),(730,0)); k['nr']=Kl(i,(112,0),(128,.30),(150,.80),(176,1.10)); k['nA']=Kl(i,(0,1),(440,1),(520,.35),(600,0))
    k['ven']=Kl(i,(96,0),(104,22),(112,40),(128,78),(150,100)); k['vA']=Kl(i,(96,1),(134,1),(160,0))
    k['cool']=K(i,(268,0),(290,1),(330,1),(348,0))
    bl=K(i,(146,0),(172,27),(392,25),(412,0)); b=bl*dome(33)*(1+.03*np.sin(i*.3))
    eat=K(i,(408,0),(462,1)); op=np.zeros(CH)
    if 404<=i<478: k['ev']=np.where(CMX>0,CMX-(CMX-9)*np.clip(eat*1.35-.35*np.abs(Y-Y0+18)/60.,0,1),999.) if eat<1 else np.full(CH,9.)
    bowl=27*dome(64)
    if i>=478: f=K(i,(510,0),(572,1)); op=np.minimum(CMX,CMX*(1-f)+bowl*f)
    if i>=510: k['fill']=1; k['vlen']=Kl(i,(512,38),(570,150),(600,240)); k['cp']=Kl(i,(576,0),(636,1.02))
    if i>=636: k['newA']=1; yf=K(i,(640,72),(690,-4)); op=np.minimum(op,bowl*np.clip((yf-np.abs(Y-Y0))/15.,0,1)**.6 if yf>-3 else 0*bowl)
    k['rem']=K(i,(700,0),(730,1.01)); k['scar']=Kl(i,(0,0),(700,0),(716,.9),(760,.5))
    k['sw']=sw; k['b']=b; k['op']=op; S,um=draw(out,gl,**k); sf=lambda y: S[int(min(CH-1,max(0,y)))]
    # --- the bite
    if 78<=i<138:
        tip=K(i,(80,S0-64),(90,S0-9),(94,S0-3),(97,S0+30),(122,S0+31),(134,S0-90)); q=i-97
        for sgn in (1,-1):
            s=FG.rot(-.06 if sgn>0 else .06,150,60,1.,sgn); paste(out,gl,s,tip+s.x0,Y0-sgn*13+s.y0)
        if 97<=i<124: # venom pumped through the fangs
            for sgn in (1,-1):
                for u in np.arange(0,1,.045):
                    if ((u*5-i*.22)%1)<.5: x=tip-66+66*u; y=Y0-sgn*(13+25*(1-u)**1.5-2); dots(out,gl,[(x,y,2)],(196,255,96),.9)
        if 97<=i<112:
            for a,b_,c,d,e,f in FR[:26]: x=tip-30-a*70*(q/15.+.15); y=Y0+(b_-.5)*(30+90*q/15.)+q*q*.10; dots(out,gl,[(x,y,1+int(c*2.6))],(220,40,50) if d<.55 else (196,255,96),.3)
    if 128<=i<392: # puncture marks
        for sgn in (1,-1):
            x=sf(Y0-sgn*13); 
            if i<150: dots(out,gl,[(x+u+ (b[Y0-13] if u>5 else 0),Y0-sgn*13-sgn*u*.05,2) for u in range(0,32,1)],(28,6,20))
    # --- wash
    if 172<=i<272:
        a=K(i,(174,0),(186,1),(256,1),(268,0)); fx=S0-94-70*(1-a); paste(out,gl,FC,fx,148); w=K(i,(184,0),(190,1),(254,1),(260,0)); fl=Kl(i,(186,0),(202,1))
        mx,my=fx+68,222; ys=np.arange(262,CH,6); sx=np.array([sf(y)-5 for y in ys]); path=np.array([(mx,my),(mx+1,my+12),(mx+5,my+24),(mx+15,my+35),(sf(260)-8,258)]+list(zip(sx,ys)),float); P=spline(path,5); n=max(2,int(len(P)*fl)); 
        if w>.05 and i>=186: r=np.full(n,8.5*w); r[:25]=7.2*w; r[max(0,n-8):]*=np.linspace(1,.5,len(r[max(0,n-8):])); water(out,gl,P[:n],r,i*1.,WATER,um,.90)
        for j_,(a_,b_,c,d,e,f) in enumerate(FR[:16]): # germs washed away
            y=232+a_*150; g0=193+b_*24; dy=max(0,i-g0); y+=dy*dy*.09; x=sf(y)-5-dy*.25; 
            if 176<=i<262 and y<CH-4: blob(out,gl,x,y,5.2*min(1,(i-175)/8.),i*1.5,c*9,GERM,GERM,3.,.10,.34,1.5,.8,1.4+np.sin(i*.2+c*9)*.3+dy*.1,1.2)
        for j_,(a_,b_,c,d,e,f) in enumerate(FR[16:52]): # soap
            t0=192+a_*54; u=(i-t0)/40.
            if 0<u<1 and i<264: y=236+b_*70+u*u*190; x=sf(y)-4-c*15-12*np.sin(u*3)*d; bubble(out,x,y,(2.5+e*6.5)*min(1,u*6),.34)
    # --- cool cloth
    if 258<=i<350:
        a=K(i,(260,0),(276,1.04),(280,1),(332,1),(346,0)); paste(out,gl,CL,sf(Y0)-CL.w+19-150*(1-a)+1.2*np.sin(i*.25)*(a>.99),Y0-CL.h/2,um==-1)
        for a_,b_,c,d,e,f in FR[:34]:
            u=((i-272)*(.012+.014*c)+a_)%1.; 
            if 274<i<336: x=S0+6+u*78; y=Y0+(b_-.5)*190+6*np.sin(u*6+d*9); z=1 if u>.5 else 2; dots(out,gl,[(x,y,z)],(190,240,255),.5*(1-u))
    # --- no peroxide
    if 338<=i<400:
        hit=max(0,i-366); ang=K(i,(340,-.2),(352,1.75)); x=K(i,(338,-70),(350,46))-hit*5.; y=222-8*hit+.95*hit*hit if hit else 222; s=BT.spr().rot(ang+hit*-.22,53,92,1.0); 
        if 352<=i<366: # a fizzing pour
            p=np.array([(x+66,y+14),(sf(262)-12,y+26),(sf(272)-4,272),(sf(300)-5,300),(sf(330)-5,330)],float); P=spline(p,6); n=max(3,int(len(P)*min(1,(i-351)/7.))); water(out,gl,P[:n],np.full(n,5.),i*1.,WHT,um,.95)
        if 355<=i<384:
            for a_,b_,c,d,e,f in FR[:30]: u=((i*.06+a_)%1); yy=262+b_*80; bubble(out,sf(yy)-3-u*16*c,yy-u*10,(1.5+3.4*d)*(1-u*.5)*min(1,(384-i)/8.),.8)
        paste(out,gl,s,x+s.x0,y+s.y0)
    # --- the scab, and the clean-up crew
    if 400<=i<512:
        u=K(i,(398,0),(414,1)); f=max(0,i-484); pk=K(i,(474,0),(484,1)); an=.16*pk+(.012*f*f*.6); y=Y0-75+.55*f*f; x=sf(Y0)-22-pk*5-f*1.5; s=CRU.rot(-an,24,118,1.) if (pk>0) else CRU; 
        if u<1: cl=DIS+.55*(np.abs(np.arange(CH)-Y0)[:,None]/62.)<u*1.6
        else: cl=None
        if pk>0: paste(out,gl,s,x+24+s.x0,y+118+s.y0)
        else: paste(out,gl,s,x+CRU.x0,y+CRU.y0,cl)
        if f>0: dots(out,gl,[(x+20+(a_-.5)*40-f*c*2,Y0+(b_-.5)*120+f*f*.4*(1+d)-f*3*e,1+int(e*2.5)) for a_,b_,c,d,e,f_ in FR[:30]],pal.CRUST[3])
    if 396<=i<496:
        for j_,(y0,ph,r) in enumerate(((268,0.,15),(300,2.1,18.5),(332,4.2,15.5),(283,1.,12),(318,3.1,12.5))):
            e=K(i,(398+j_*4,0),(414+j_*3,.25),(460,1)); lv=K(i,(470+j_*2,0),(490+j_*2,1));  c=CMX[int(y0)] or 40; x=sf(y0)+c+6-(c-22-j_%3*5)*e+44*(1-min(1,e*4))+3*np.sin(i*.13+ph)+lv*92; yy=y0+4*np.sin(i*.09+ph*2); m=1+.07*np.sin(i*.55+ph)*(0<e<1); blob(out,gl,x,yy,r*m,i*1.,ph*3,LILAC,LNUC); CP=(x,yy) if j_==1 else (CP if j_ else None)
            if .2<e<1: # crumbs of dead tissue get pulled in
                for a_,b_,c_,d,e_,f in FR[j_*8:j_*8+8]: u=((i*.05+a_)%1); q=-1.9+b_*3.8+3.14; R=r+18*(1-u); dots(out,gl,[(x+np.cos(q)*R,yy+np.sin(q)*R,1+int(2.2*(1-u)+c_))],pal.NEC[3+int(c_*3)])
    # --- builders lay collagen
    if 574<=i<650:
        for j_ in range(5):
            P,o=GCp[(int((i-574)/13)+j_*9+3)%len(GCp)]; v=((i-574)/13.)%1; Q,_=GCp[(int((i-574)/13)+1+j_*9+3)%len(GCp)]; a=P[len(P)//2]; c=Q[len(Q)//2]; p=a+(c-a)*(v*v*(3-2*v)); d=P[-1]-P[0]; an=np.arctan2(d[1],d[0]); en=K(i,(574,0),(584,1),(640,1),(649,0)); X_,Y_=sf(p[1])+p[0],p[1]; rr=7.6*max(.1,en)
            for s_ in (-1,1):
                for q_ in range(15,30): dots(out,gl,[(X_+s_*np.cos(an)*q_*en,Y_+s_*np.sin(an)*q_*en+1.6*np.sin(q_*.5+i*.2),2 if q_<23 else 1)],TEAL[5 if q_%3 else 3])
            blob(out,gl,X_,Y_,rr,i*1.,j_*2.,TEAL,TNUC,4.,.13,.46,2.1,.74,an,1.3)
    if 640<=i<700: # leading edge sparkles
        yf=K(i,(640,72),(690,-4)); 
        if yf>2: 
            for s_ in (-1,1): 
                y=Y0+s_*(yf-7); x=sf(y)+op[int(y)]; dots(out,gl,[(x+(a_-.5)*16,y+(b_-.5)*12,1) for a_,b_,*_ in FR[(i//2)%40:(i//2)%40+5]],(255,244,232),.9)
        if 689<=i<700: u=(i-689)/11.; spark(out,gl,S0-2,Y0,16*(1-u)*min(1,u*5+.4)); [spark(out,gl,S0-4+np.cos(a_)*u*40,Y0+np.sin(a_)*u*46,5*(1-u)) for a_ in np.arange(6)*1.047+.3]
    # ---- camera
    cam=[K(i,(78,120),(94,150),(97,158),(112,172),(128,176),(150,166),(176,168),(196,152),(262,150),(336,150),(388,156),(416,166),(462,168),(484,164),(512,160),(530,176),(572,178),(590,176),(636,172),(660,150),(694,150),(716,178),(740,182)),
         K(i,(78,300),(128,300),(150,296),(176,292),(190,292),(392,290),(416,298),(470,300),(484,304),(512,296),(530,300),(700,300),(740,300)),
         K(i,(78,1.9),(94,1.55),(97,2.05),(112,1.5),(128,1.22),(150,1.5),(174,1.12),(190,1.04),(262,1.06),(336,1.10),(392,1.14),(414,1.85),(458,1.75),(482,1.18),(506,1.22),(528,1.75),(570,1.62),(590,1.95),(634,1.8),(656,2.1),(690,1.75),(714,1.02),(740,1.0))]
    if 97<=i<106: a=(106-i)/9.; cam[0]+=a*5*np.sin(i*2.9); cam[1]+=a*6*np.sin(i*4.1+1)
    z=cam[2]; w2s=lambda x,y: (135+(x-cam[0])*z,240+(y-cam[1])*z)
    # ---- words
    sp=lambda u,y: w2s(sf(y)+u,y)
    if i<98: hud.tag('SLOW MOTION',i-80)
    elif i<134: hud.tag('SLOW MOTION',99)
    elif i<176: hud.tag('SEVERE BITE: HOURS TO DAYS',i-134)
    elif i<336: hud.tag('FIRST AID: START EARLY',i-176,CY)
    elif i<392: hud.tag('FIRST AID',99,CY)
    elif i<470: hud.tag('DAYS',i-392)
    elif i<700: hud.tag('WEEKS',i-470)
    else: hud.tag('MONTHS LATER',i-700)
    hud.label(['VENOM GOES IN'],135,78,i-100,127-i,sp(34,Y0),cols=[VG]); hud.label(['SKIN CELLS DIE'],135,78,i-130,154-i,sp(34,Y0-34)); hud.label(['BLOOD BLISTER'],110,78,i-154,178-i,sp(max(4,bl*.5),Y0))
    hud.label(['WASH IT','SOAP + WATER'],156,64,i-180,256-i,cols=[WH,CY]); hud.label(['COOL CLOTH','15 MIN EACH HOUR'],150,64,i-264,304-i,cols=[WH,CY]); hud.label(['RECLUSE BITE?','SEE A DOCTOR'],150,64,i-306,338-i,cols=[WH,YL])
    hud.label(['NO PEROXIDE','CAN SLOW HEALING'],150,64,i-342,392-i,cols=[WH,RD])
    if 360<=i<386:
        u=min(1,(i-359)/3.); m=np.zeros((H,W),np.uint8); cx,cy=w2s(70,232); r=30
        if u>0: cv2.line(m,(int(cx-r),int(cy-r)),(int(cx-r+2*r*min(1,u*2)),int(cy-r+2*r*min(1,u*2))),1,7)
        if u>.5: cv2.line(m,(int(cx+r),int(cy-r)),(int(cx+r-2*r*(u*2-1)),int(cy-r+2*r*(u*2-1))),1,7)
        if i<382 or i%2: hud.put(cv2.dilate(m,np.ones((5,5),np.uint8))>0,0,0,INK); hud.put(m>0,0,0,(238,48,58))
    hud.label(['CLEANUP CREW'],135,78,i-416,466-i,w2s(*CP) if 416<=i<466 else None,cols=[(206,184,255)]); hud.label(['SCAB FALLS OFF'],135,78,i-472,512-i)
    hud.label(['NEW BLOOD VESSELS'],135,78,i-522,574-i,sp(max(48,op[Y0-10]+14),Y0-10),cols=[(255,150,130)]); hud.label(['COLLAGEN FILLS IT'],135,78,i-584,636-i,sp(46,Y0-20),cols=[(255,226,176)]); hud.label(['NEW SKIN'],150,78,i-644,702-i,sp(10,Y0-48 if i<676 else Y0-30),cols=[(255,190,200)]); hud.label(['ALMOST LIKE NEW'],135,78,i-706,740-i,cols=[GR])
    return out,gl,cam,hud
