# the outside: porch, boot, bare foot, hand, spider. All drawn from scratch with points
import numpy as np, cv2, pal
from art import *
from scipy.ndimage import gaussian_filter
OW,OH=300,520
_Cv=Cv
class Cv(_Cv):
    def form(s,m,r,flat=.0,bias=0.,gain=1.,ld=LD,sig=None): return _Cv.form(s,m,r,flat,bias-.72,gain*1.06,ld,sig)
SKIN=R('5a2430','8c3c38','b85e48','dc8460','f4a87e','fdc8a0','ffe0c4','fff4e6'); LEA=R('260f0c','4a1e10','743416','a2521e','cc782c','e8a04c','f8cc84','fff0cc'); SOLE=R('14101c','26202e','3c3444','564c5c','766a78','9c909a','c4bac0','ece6ea'); WELT=R('3a2014','6a4020','9a6a34','c89a54','e8c684','f8e2b0','fff4d8','ffffff')
LACE=R('3c0614','780e20','b41c2c','e03a38','f86c54','ffa284','ffd2bc','ffffff'); PAD=R('0c1c30','14304a','1e4a66','2e6a84','4a90a4','78b8c2','b0dce0','e4f8f8'); JEAN=R('10183c','1a2a5c','28427e','3a5ea0','587fc0','84a6dc','b8cef0','e8f2ff'); FOAM=R('6a4a3a','947056','bc9674','dcba94','f0d6b4','fbebd2','fffaf0','ffffff')
TAN=R('240e0c','442014','6c361c','985428','c27c3c','e0a65c','f4cf90','fff0c8'); BRIS=np.array((58,26,18),np.float32)
def aff(s=1.,an=0.,x=0.,y=0.,fx=1.,fy=1.): c,q=np.cos(an),np.sin(an); return lambda P: (np.array(P,float)*(s*fx,s*fy))@np.array([[c,q],[-q,c]])+(x,y)
def noise(h,w,sy,sx,seed): n=gaussian_filter(np.random.default_rng(seed).normal(size=(h,w)),(sy,sx)); return n/n.std()
def porch():
    rg=np.random.default_rng(31); o=np.zeros((OH,OW,3),np.float32); yy,xx=np.mgrid[0:OH,0:OW]
    sky=np.array([(38,140,182),(60,164,196),(92,188,206),(132,208,214),(176,226,220),(214,240,226)],np.float32); k=np.clip(yy/46.+.22*np.sin(xx*.021+.5)+.10*np.sin(xx*.07+yy*.05),0,5).astype(int); o[:]=sky[k]
    def cloud(cx,cy,s):
        m=np.zeros((OH,OW),bool); lo=np.zeros((OH,OW),bool)
        for dx,dy,r in ((-30,4,11),(-16,-4,16),(2,-9,19),(20,-2,15),(34,5,10),(-44,8,6),(46,9,6)): m|=((xx-cx-dx*s)**2+((yy-cy-dy*s)*1.25)**2<(r*s)**2); lo|=((xx-cx-dx*s-3*s)**2+((yy-cy-dy*s-5*s)*1.25)**2<(r*s*.86)**2)
        m&=yy<cy+10*s; o[m]=(250,254,250); o[m&lo]=(214,236,240); o[m&(yy>cy+5*s)]=(170,210,224)
    cloud(70,92,1.); cloud(232,58,1.25); cloud(250,150,.7); cloud(14,170,.8)
    for base,amp,c1,c2,c3,sd in ((214,20,(98,160,172),(124,184,186),(80,140,158),1),(238,15,(62,122,136),(86,148,150),(46,100,122),2)):
        r=np.random.default_rng(sd); ln=base-amp*np.abs(np.sin(np.arange(OW)*.014+sd*1.7))-amp*.4*np.sin(np.arange(OW)*.045+sd); m=yy>ln[None]; o[m]=c1
        for _ in range(420): x=r.uniform(0,OW); y=ln[int(min(OW-1,x))]+r.uniform(1,46); L=r.uniform(4,12); c=c2 if r.random()<.5 else c3; cv2.line(o,(int(x),int(y)),(int(x-L*.7),int(y+L*.55)),c,1) if y<300 else None
    for row,(by,c) in enumerate((((268),('1c4e54','2a6a66','3f8a78')),((288),('123a40','1c5450','2c7460')))): # pines
        C=R(*c); r=np.random.default_rng(40+row); x=-10.
        while x<OW+20:
            h=r.uniform(44,84)-row*8; w=h*.30
            for j in range(7):
                ty=by-h+j*h/7.; ww=w*(j+1)/7.
                for s in range(int(h/7.)+4): a=ww*(.45+.55*s/(h/7.+4)); y=int(ty+s); x0=int(x-a+r.uniform(-1.5,1.5)); x1=int(x+a+r.uniform(-1.5,1.5)); o[max(0,y):y+1,max(0,x0):max(0,x1)]=C[1]; o[max(0,y):y+1,max(0,x0):max(0,int(x-a*.25))]=C[5] if s<h/7.*.6 else C[3]
            x+=r.uniform(15,26)
    lawn=R('3c6e34','5c9440','80b650','a8d468','d2ec94'); m=yy>284+2*np.sin(xx*.05); o[m]=lawn[3]
    for _ in range(1500): x=rg.uniform(0,OW); y=rg.uniform(284,346); L=rg.uniform(3,8); cv2.line(o,(int(x),int(y)),(int(x+rg.uniform(-2,3)),int(y-L)),lawn[rg.choice([1,2,4,5,6])].tolist(),1)
    for _ in range(40): x,y=int(rg.uniform(0,OW)),int(rg.uniform(292,334)); o[y:y+2,x:x+2]=[(255,240,150),(255,255,255),(255,170,190)][rg.integers(3)]
    # railing
    c=Cv(OW,OH); WD=R('5c5470','8a84a0','b4b0c4','d8d4dc','f2eee8','fffaf0','ffffff','ffffff')
    for x in range(-6,OW+10,31): m=c.mask([(x,262),(x+9,262),(x+9,346),(x,346)],False); c.put(m,c.form(m,4.5,bias=-.4),WD,1,(58,50,84))
    for y0,y1 in ((250,263),(330,341)): m=c.mask([(-5,y0),(OW+5,y0),(OW+5,y1),(-5,y1)],False); l=c.form(m,5,bias=-.1)+noise(OH,OW,.5,9,3)*.35; c.put(m,l,WD,1,(58,50,84))
    o[c.a]=c.c[c.a]
    # floor boards, running toward us
    F=R('2c3048','3e4664','525e80','6c7c9c','8c9cb6','b0becf','d6e0e8','f4f8fa'); y0=346; m=yy>=y0; d=np.maximum(.01,(yy-y0+26.)/26.); u=(xx-150)/d; b=np.floor(u/17.+.5); f=(u/17.+.5)%1; r=np.random.default_rng(6).normal(0,.55,400); n=noise(OH,OW,7,.6,9); lv=3.6+r[(b.astype(int)+200)%400]+n*.5-.5*np.clip((yy-y0)/180.,0,1)+(yy-y0<9)*-1.2; e=np.minimum(f,1-f)*17*d; lv[e<.75]=0; lv[(e>=.75)&(e<1.9)&(f<.5)]+=1.3; k=np.clip(np.round(lv),0,7).astype(int); o[m]=F[k[m]]
    for _ in range(26): # nail heads and knots
        b_=rg.integers(-6,7); y=rg.uniform(y0+8,OH-4); d_=(y-y0+26)/26.; x=150+(b_*17+rg.choice([-5,5]))*d_; z=max(1,int(d_*.35)); 
        if 2<x<OW-4: o[int(y):int(y)+z,int(x):int(x)+z+1]=F[0]
    return o
def boot(c,M,part='all'):
    """side view, toe to the right. M maps drawing points to the canvas. part: back (inside of the opening) / front / all"""
    P=lambda q: M(q); h,w=c.h,c.w; yy,xx=np.mgrid[0:h,0:w]; sc=np.linalg.norm(M([(1,0)])-M([(0,0)]))
    if part in('all','back'):
        m=c.mask(P([(6,8),(20,-4),(50,-8),(82,-6),(98,2),(94,14),(60,20),(20,18)])); c.put(m,c.form(m,10*sc,bias=-2.2),PAD,2); m=c.mask(P([(14,8),(30,1),(54,-2),(80,0),(90,5),(84,12),(56,16),(24,15)])); c.put(m,np.full((h,w),1.),R('0a0810','140e1a','1c1422'),0)
    if part in('all','front'):
        # tongue
        m=c.mask(P([(76,0),(92,-16),(108,-18),(110,-4),(106,20),(116,60),(96,70),(84,30)])); c.put(m,c.form(m,9*sc,bias=-.4),PAD,2)
        up=c.mask(P([(4,8),(20,14),(56,18),(88,12),(99,8),(100,30),(104,58),(112,80),(128,98),(150,112),(172,124),(188,138),(193,154),(190,166),(150,168),(60,168),(4,168),(-2,150),(2,120),(5,90),(1,50)])); n=noise(h,w,2.2*sc,2.2*sc,4)*.28+noise(h,w,.7,.7,5)*.16; l=c.form(up,30*sc,bias=-.45,gain=1.12)+n; c.put(up,l,LEA,2)
        # panels: heel counter, toe cap, eyelet stay
        for pts,b in (([(-6,172),(-4,128),(4,112),(26,116),(40,132),(46,172)],-.55),([(146,172),(146,140),(156,120),(168,116),(200,132),(200,172)],.1),([(84,8),(104,4),(106,58),(114,80),(132,98),(150,110),(140,122),(118,112),(98,92),(88,60)],-.2)):
            m=c.mask(P(pts))&up; c.put(m,l+b+.15,LEA,0); ed=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0; c.c[ed&m]=LEA[1]; e2=cv2.erode(m.astype(np.uint8),np.ones((5,5),np.uint8))>0; e3=e2&~(cv2.erode(m.astype(np.uint8),np.ones((7,7),np.uint8))>0); e3&=((xx+yy)%4<2)&(cv2.erode(up.astype(np.uint8),np.ones((5,5),np.uint8))>0); c.c[e3]=WELT[4]
        for p_,w_ in (([(30,96),(52,104),(78,98)],1.6),([(34,104),(54,113),(80,108)],1.2),([(118,120),(134,134),(140,150)],1.4),([(8,60),(26,66),(40,64)],1.1)): c.line(P(p_),w_*sc,LEA[1],True,up); q=np.array(p_)+(0,2.4); c.line(P(q),1.1*sc,LEA[6],True,up)
        for p_ in ([(160,128),(176,136),(183,148)],[(12,24),(10,48),(13,70)]): c.line(P(p_),2.0*sc,LEA[7],True,up)
        # padded collar
        m=c.mask(P([(0,6),(8,4),(24,13),(56,17),(86,11),(100,3),(104,10),(100,20),(82,27),(54,31),(22,28),(2,20)])); l=c.form(m,8*sc,bias=-.1); c.put(m,l,PAD,2)
        for x in (26,52,78): c.line(P([(x,15),(x+1,22),(x-1,30)]),1.2*sc,PAD[1],True,m)
        # laces
        ey=[(92,30),(94,44),(97,58),(103,72),(113,85),(126,96)]
        for i,(x,y) in enumerate(ey): x2,y2=x+14-i*.4,y-6+i*.3; m=c.stroke(P([(x,y),(x+7,y-5),(x2,y2)]),4.2*sc); c.put(m,c.form(m,2.4*sc),LACE,1); m=c.ell(*P([(x,y)])[0],2.6*sc,2.6*sc); c.put(m,np.full((h,w),5.),WELT,1)
        for q in ([(104,24),(122,14),(132,24),(120,34),(106,28)],[(104,24),(92,8),(78,16),(84,30),(102,28)]): m=c.stroke(P(q),3.2*sc); c.put(m,c.form(m,2*sc),LACE,1)
        for q in ([(104,26),(116,44),(114,62)],[(104,26),(98,48),(104,60)]): m=c.stroke(P(q),3.*sc); c.put(m,c.form(m,2*sc),LACE,1)
        m=c.ell(*P([(104,25)])[0],5*sc,4.4*sc); c.put(m,c.form(m,4*sc),LACE,1)
        # pull loop
        m=c.stroke(P([(4,24),(-7,12),(-3,-4),(7,8)]),4.*sc); c.put(m,c.form(m,2.4*sc),LACE,1)
        # welt and sole
        m=c.mask(P([(-8,164),(60,166),(150,166),(194,162),(199,170),(198,176),(-9,176)]),False); c.put(m,c.form(m,5*sc,bias=.1),WELT,2); [c.line(P([(x,167),(x+1,173)]),1.3*sc,WELT[1],False,m) for x in range(-4,194,7)]
        m=c.mask(P([(-9,175),(198,175),(196,186),(186,194),(128,194),(120,187),(70,187),(64,196),(-8,196)]),False); c.put(m,c.form(m,9*sc,bias=-.3),SOLE,2)
        for x in list(range(-2,62,12))+list(range(132,186,11)): q=c.mask(P([(x,189),(x+5,189),(x+5,199),(x,199)]),False); c.c[q]=0; c.a[q]=False; e=c.mask(P([(x-1,186),(x+6,186),(x+6,189),(x-1,189)]),False)&c.a; c.c[e]=INK
    return c
FOOT=[(20,-120),(19,-80),(17,-44),(21,-20),(40,-4),(62,8),(82,16),(97,20),(108,25),(113,33),(108,40),(96,41),(84,43),(74,42),(56,33),(36,33),(18,41),(0,46),(-16,44),(-26,35),(-28,22),(-24,6),(-17,-16),(-18,-46),(-28,-84),(-36,-120)]
def foot(c,M,toes=0.,sc=1.,scar=0.,ink=2,jean=True):
    P=lambda q:M(q); h,w=c.h,c.w; 
    for k,(x,y,r) in enumerate(((101,27,8.5),(97,25,8.))[::-1]): # second toe peeking out behind
        m=c.mask(P([(80,16),(96,14),(106,18),(110,25),(104,30),(86,30)])); c.put(m,c.form(m,7*sc,bias=-1.1),SKIN,ink)
    f=c.mask(P(FOOT)); l=c.form(f,27*sc,bias=.05,gain=1.02); Q=lambda x,y,rx,ry,a,an=0.: a*np.exp(-(((X-x)*np.cos(an)+(Y_-y)*np.sin(an))/rx)**2-((-(X-x)*np.sin(an)+(Y_-y)*np.cos(an))/ry)**2)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); O=M([(0,0)])[0]; A=np.array([M([(1,0)])[0]-O,M([(0,1)])[0]-O]).T; I=np.linalg.inv(A); X=I[0,0]*(xx-O[0])+I[0,1]*(yy-O[1]); Y_=I[1,0]*(xx-O[0])+I[1,1]*(yy-O[1])
    l+=Q(2,2,9,8,1.15)-Q(6,12,12,5,.9)-Q(54,34,22,8,1.5)+Q(40,6,26,5,.7,.5)-Q(-12,-4,4,26,1.0,-.15)+Q(-20,26,7,12,.6)+Q(82,34,10,8,.5)-Q(-14,-70,6,40,.5)+noise(h,w,1.1,1.1,7)*.10
    c.put(f,l,SKIN,ink,dith=.25)
    c.line(P([(83,39),(88,34),(89,27),(86,20)]),1.3*sc,SKIN[2],True,f); c.line(P([(-13,-34),(-12,-14),(-17,4)]),1.2*sc,SKIN[2],True,f); c.line(P([(60,18),(44,10),(28,4)]),1.*sc,SKIN[6],True,f); c.line(P([(-22,30),(-16,38),(-4,41)]),1.*sc,SKIN[2],True,f)
    m=c.mask(P([(98,21),(106,23),(111,28),(109,31),(101,28)])); c.put(m,c.form(m,3*sc,bias=1.2),R('b8646c','e89a94','f8c0b4','ffdcd2','fff0ea'),1,SKIN[2]); m=c.mask(P([(107,25),(111,28),(110,30),(106,27)]))&m; c.c[m]=(255,255,250)
    if scar: m=c.ell(*P([(-23,17)])[0],4.6*sc,6.4*sc,.1)&f; c.put(m,c.form(m,4*sc,bias=.7),R('b8606c','dc8c8c','f4b4ac','ffd0c6','ffe6de'),0); [c.line(P([(-26+k*2.4,13+k),(-24+k*2.2,21)]),.8*sc,(226,138,134),False,m) for k in range(3)]
    if jean: # rolled cuff
        m=c.mask(P([(-50,-330),(40,-330),(33,-96),(-43,-96)]),False); l=c.form(m,20*sc,bias=-.4)+noise(h,w,.6,4,12)*.3; c.put(m,l,JEAN,ink); m=c.mask(P([(-46,-104),(0,-100),(36,-105),(38,-84),(0,-78),(-47,-83)])); l=c.form(m,9*sc,bias=.5)+noise(h,w,3,.5,13)*.3; c.put(m,l,JEAN,ink); c.line(P([(-43,-88),(0,-83),(34,-89)]),1.1*sc,(238,178,92),True,m)
    return f
def spider(s=1.,look=(0,0),mood='calm',t=0.,sq=(1.,1.),legs='grip',fang=0.,blink=0.,w=230,h=190):
    """our brown recluse: violin on its back, three pairs of eyes. returns sprite; (115,95) is the middle of the head"""
    c=Cv(w,h); cx,cy=w/2,h/2; B=lambda P:np.array(P,float)*(s*sq[0],s*sq[1])+(cx,cy); wob=lambda k:np.sin(t*.45+k*1.3)
    L={'grip':lambda k,sd:[(sd*12,-4+k*4),(sd*(26+k*5),-26+k*7+wob(k)),(sd*(34+k*9),-4+k*6),(sd*(31+k*8),17+k*4)],
       'stand':lambda k,sd:[(sd*12,0+k*2),(sd*(22+k*12),-22-k*5+2*wob(k)),(sd*(32+k*16),4-k*3),(sd*(34+k*19),32-k*4)],
       'run':lambda k,sd:[(sd*12,0+k*2),(sd*(22+k*12),-22-k*5+5*np.sin(t*1.3+k*1.9+sd)),(sd*(32+k*15)+5*np.cos(t*1.3+k*1.9+sd),3-k*3),(sd*(34+k*18)+8*np.cos(t*1.3+k*1.9+sd),32-k*4+5*min(0,np.sin(t*1.3+k*1.9+sd)))],
       'flail':lambda k,sd:[(sd*12,0+k*3),(sd*(28+k*6),-24+k*13+6*np.sin(t*1.1+k*2)),(sd*(44+k*5),-22+k*18+10*np.sin(t*1.1+k*2+1)),(sd*(54+k*3),-34+k*24+15*np.sin(t*1.1+k*2+2))],
       'pinned':lambda k,sd:[(sd*10,-8+k*6),(sd*(20+k*3),-34+k*17+2*wob(k)),(sd*(34+k*2),-44+k*25+3*wob(k+1)),(sd*(42),-58+k*33+4*wob(k+2))]}[legs]
    def leg(k,sd,dark):
        p=np.array(L(k,sd),float); q=np.vstack([p[:1],(p[0]+p[1])/2+(0,-3),p[1:2],(p[1]+p[2])/2,p[2:3],(p[2]+p[3])/2,p[3:]]); m=c.stroke(B(q),[5.6*s,5.4*s,4.2*s,4.*s,3.*s,2.4*s,1.5*s]); c.put(m,c.form(m,2.6*s,bias=-.5-dark),TAN,2 if s>.8 else 1); j=c.ell(*B([p[1]])[0],3.*s,3.*s); c.put(j,c.form(j,3*s,bias=-.8-dark),TAN,0)
    for sd in (-1,1): [leg(k,sd,.8) for k in (3,2)]
    ab=c.mask(B([(-25,-28),(-18,-50),(0,-59),(18,-50),(25,-28),(17,-8),(0,-3),(-17,-8)])); l=c.form(ab,22*s,bias=-.6)+noise(h,w,2.2*s,.55,3)*.55; c.put(ab,l,TAN,2); [c.line(B([(-9+a,-46+b),(0,-43+b),(9-a,-46+b)]),1.6*s,TAN[1],True,ab) for a,b in ((0,0),(1,7),(3,14))]
    for sd in (-1,1): [leg(k,sd,0.) for k in (1,0)]
    hd=c.mask(B([(-21,3),(-21,-12),(-13,-25),(0,-29),(13,-25),(21,-12),(21,3),(13,15),(0,19),(-13,15)])); l=c.form(hd,17*s,bias=.05)+noise(h,w,1.4,.6,8)*.28; c.put(hd,l,TAN,2)
    for ex,ey,rx,ry in ((-3.6,-14.5,3.6,3.2),(3.6,-14.5,3.6,3.2),(-2.8,-19,2.9,2.4),(2.8,-19,2.9,2.4)): c.c[c.ell(*B([(ex,ey)])[0],rx*s,ry*s)&hd]=TAN[0]
    c.line(B([(0,-15),(0,-29)]),2.3*s,TAN[0],False,hd)
    # jaws
    for sd in (-1,1):
        m=c.mask(B([(sd*1,9),(sd*9,8),(sd*11,16),(sd*8,24+fang*4),(sd*2,23+fang*4)])); c.put(m,c.form(m,6*s,bias=-.4),TAN,2 if s>.8 else 1)
        if fang>0: m=c.stroke(B([(sd*7,23+fang*3),(sd*8,28+fang*8),(sd*4,31+fang*14)]),[4*s,3*s,1.2*s]); c.put(m,c.form(m,2*s,bias=1.),R('4a1016','a02c20','f06c30','ffc070','ffffff'),1)
    # eyes: a big front pair, two small side pairs
    big=1.18 if mood in('shock','pain') else 1.
    for sd in (-1,1):
        for ex,ey,r in ((16.5,-9,3.6),(19.,-1.5,3.)): m=c.ell(*B([(sd*ex,ey)])[0],r*s,r*s); c.put(m,np.full((h,w),7.),WHTE,1); q=c.ell(*(B([(sd*ex,ey)])[0]+np.array(look)*1.1*s),r*.5*s,r*.5*s)&m; c.c[q]=INK
        e=B([(sd*8.2,-4)])[0]; R_=7.8*s*big; m=c.ell(e[0],e[1],R_*.98,R_*1.05); c.put(m,c.form(m,R_,bias=2.2),WHTE,2 if s>.8 else 1); pr=.30 if mood in('shock','pain') else .47; q=c.ell(e[0]+look[0]*3.1*s,e[1]+look[1]*3.1*s,R_*pr,R_*(pr+.05))&m; c.c[q]=INK; g=c.ell(e[0]+look[0]*3.1*s-R_*.18,e[1]+look[1]*3.1*s-R_*.2,max(.8,R_*.15),max(.8,R_*.15))&m; c.c[g]=(255,255,255)
        lid={'calm':.16,'angry':.40,'smug':.44,'shock':0.,'pain':0.,'dizzy':.2}[mood]; lid=max(lid,blink)
        if lid>0: yy,xx=np.mgrid[0:h,0:w]; tilt={'angry':.55,'smug':.05,'calm':-.06}.get(mood,0.); lm=m&((yy-(e[1]-R_*1.05+2*R_*1.05*lid)-(-sd)*(xx-e[0])*tilt)<0); c.put(lm,np.full((h,w),4.4),TAN,0); ed=lm&~(np.roll(lm,-1,0)); c.c[ed]=INK
    if mood=='angry': [c.line(B([(sd*2.5,-9.5),(sd*9,-14.5),(sd*16,-16)]),3.*s,TAN[0],True) for sd in (-1,1)]
    return c.spr()
WHTE=R('7c6a8c','aaa0bc','d0cadc','eeeaf4','fffdff','ffffff','ffffff','ffffff')
def hand(c,x,y,s=1.):
    """a fist holding the boot from the left: sleeve, back of the hand, four fingers wrapped round the front"""
    B=aff(s,0.,x,y); h,w=c.h,c.w; PL=R('2c0c20','5c1428','962434','cc4440','ec7858','fcb088','ffe0c8','ffffff')
    m=c.mask(B([(-150,-34),(-92,-30),(-60,-24),(-58,24),(-92,32),(-150,38)])); yy,xx=np.mgrid[0:h,0:w]; l=c.form(m,24*s,bias=-.4); l-=(((xx-x)/s)%22<8)*1.1; l-=(((yy-y)/s+60)%20<7)*.9; c.put(m,l,PL,2); m=c.mask(B([(-66,-27),(-52,-26),(-50,26),(-66,28)])); c.put(m,c.form(m,8*s,bias=.5),PL,2)
    m=c.mask(B([(-56,-20),(-36,-24),(-10,-32),(10,-30),(18,-6),(14,24),(-8,30),(-34,22),(-56,20)])); c.put(m,c.form(m,19*s,bias=-.05),SKIN,2)
    for k,(yy_,L_) in enumerate(((-24,34),(-8,39),(8,37),(23,30))): m=c.mask(B([(-6,yy_-8),(12,yy_-9),(L_-4,yy_-7),(L_+2,yy_),(L_-4,yy_+7),(12,yy_+8),(-6,yy_+8)])); l=c.form(m,8.5*s,bias=.1); c.put(m,l,SKIN,1,SKIN[0]); c.line(B([(13,yy_-5),(15,yy_),(13,yy_+5)]),1.1*s,SKIN[2],True,m); n=c.mask(B([(L_-9,yy_-4),(L_-1,yy_-3),(L_,yy_+2),(L_-9,yy_+3)]))&m; c.put(n,np.full((h,w),5.5),R('b8646c','f0aca4','ffd8ce','fff0ea'),0)
    m=c.mask(B([(-30,-18),(-12,-36),(6,-46),(18,-44),(16,-34),(2,-26),(-12,-14)])); c.put(m,c.form(m,8*s,bias=.15),SKIN,1,SKIN[0])
if __name__=='__main__':
    o=porch(); g=np.zeros((OH,OW),np.float32); c=Cv(OW,OH); M=aff(1.,0.,52,246); boot(c,M); s=c.spr(); paste(o,g,s,s.x0,s.y0); c=Cv(OW,OH); foot(c,aff(1.05,.95,108,120)); s=c.spr(); paste(o,g,s,s.x0,s.y0)
    o2=porch(); 
    for k,(m,l,f,q) in enumerate((('calm','stand',0,(1,1)),('shock','pinned',0,(.7,1.15)),('angry','stand',1,(1,1)),('dizzy','flail',0,(1,1)))): s=spider(1.2 if k<3 else .6,(.3,-.6) if k==0 else (.6,0),m,k*3.,q,l,f); paste(o2,g,s,10+(k%2)*145,60+(k//2)*150)
    c=Cv(OW,OH); hand(c,170,420,1.); s=c.spr(); paste(o2,g,s,s.x0,s.y0)
    cv2.imwrite('o.png',cv2.resize(np.clip(np.hstack([o,o2]),0,255).astype(np.uint8)[...,::-1],None,fx=3,fy=3,interpolation=0))
