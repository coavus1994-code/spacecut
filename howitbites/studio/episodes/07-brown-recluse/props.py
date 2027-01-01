import numpy as np, cv2, pal
from art import *
HAIR=R('1c0e14','3a1c1c','5c2f24','84492f','ac6a3e','cf9052','ecb976','ffe2a8'); FANG=R('120a10','2a1016','4a1a1a','74281c','a8431f','dd7430','ffb060','fff0c8'); STEEL=R('141c2e','2a3a54','4a6280','7892ac','a8c0d2','d2e4ee','f0f8fc','ffffff')
CLOTH=R('123a5c','1e5a84','2f80ac','4fa6cc','7ecbe4','aee4f2','d8f5fb','ffffff'); BOT=R('2a1008','4a1c0c','742e10','a04816','cc6c20','ec9a3c','ffc870','fff0c0'); WHT=R('3c3c58','62648a','8e92b4','b8bcd4','dcdfea','f0f2f8','ffffff','ffffff'); CREAM=R('5a4438','8a6c54','b8987a','dcc29c','f2e0bc','fcf2d8','fffaf0','ffffff')
WATER=R('0c2e5e','14508c','1e78b8','34a2dc','66c8f0','a0e4fa','d4f6ff','ffffff'); LILAC=R('2c1458','4a2a86','6c48b4','8e6cd4','b094ec','cfbafa','e8dcff','ffffff'); LNUC=R('180a40','2a1466','42248c','5e3cae','7c5ccc','a084e4','ccb8f8','ffffff'); TEAL=R('06343c','0c5458','147a78','28a498','58ccb8','96e8d4','ccf8ec','ffffff'); TNUC=R('04202c','083640','105058','1c7074','389894','70c4b8','b0ecdc','ffffff'); GERM=R('12340c','1e5610','348018','58ac28','88d44a','b8f080','e0ffc0','ffffff')
def fang():
    """one spider jaw: hairy base and a curved hollow fang, tip to the right at (150,60)"""
    c=Cv(170,110); m=c.mask([(-14,18),(20,6),(58,12),(86,24),(96,38),(92,52),(76,58),(40,56),(-14,62)]); yy,xx=np.mgrid[0:110,0:170]
    l=c.form(m,24,bias=-.5); n=gaussian_filter(np.random.default_rng(3).normal(size=(110,170)),(.6,2.6)); l+=n/n.std()*.45; c.put(m,l,HAIR,2)
    rg=np.random.default_rng(5)
    for k in range(64): # bristles
        x=rg.uniform(-6,90); y=14+rg.uniform(0,44); 
        if not (0<=int(x)<170 and m[int(y),int(max(0,x))]): continue
        a=rg.normal(.25,.25); L=rg.uniform(6,13); c.line([(x,y),(x+L*.5*np.cos(a),y+L*.5*np.sin(a)-.5),(x+L*np.cos(a),y+L*np.sin(a))],.8,HAIR[rg.choice([1,1,5,6])])
    for k in range(20): x=rg.uniform(0,88); y0=8+x*.12+rg.uniform(-2,2) if k%2 else 57; L=rg.uniform(7,13); sg=-1 if k%2 else 1; mm=c.stroke([(x,y0),(x+L*.5,y0+sg*L*.5),(x+L,y0+sg*L*.7)],.9); c.c[mm]=HAIR[2]; c.a|=mm
    f=c.mask([(78,26),(98,24),(120,32),(138,45),(152,62),(150,64),(134,56),(114,50),(92,54),(80,50)]); l=c.form(f,11,bias=-.9,gain=1.25); c.put(f,l,FANG,2); c.line([(90,31),(108,33),(126,42),(138,51)],1.3,FANG[7],only=f); c.line([(92,49),(112,46),(132,54)],1.,FANG[5],only=f)
    j=c.ell(86,39,9,15,.1); c.put(j,c.form(j,9,bias=-.2),FANG,1); return c.spr()
def faucet():
    c=Cv(120,120); m=c.mask([(0,16),(34,14),(58,22),(72,40),(76,62),(58,66),(54,48),(44,38),(30,36),(0,38)]); c.put(m,c.form(m,11,gain=1.15),STEEL,2); c.line([(4,21),(32,20),(52,28),(64,44),(67,58)],2.,STEEL[7],only=m); c.line([(6,33),(30,32),(46,36)],1.4,STEEL[2],only=m)
    m=c.mask([(54,60),(79,57),(81,69),(57,73)],False); c.put(m,c.form(m,5),STEEL,2); m=c.mask([(14,2),(30,2),(30,15),(14,16)],False); c.put(m,c.form(m,7),STEEL,2); m=c.mask([(2,-6),(42,-6),(42,3),(2,3)],False); c.put(m,c.form(m,4,bias=.4),R('3a0a14','701424','a8202c','d83c38','f46a50','ff9c7c','ffd0b4','ffffff'),2); return c.spr()
def cloth():
    """folded cool cloth, right side is the face that touches the skin"""
    c=Cv(150,230); yy,xx=np.mgrid[0:230,0:150]; rg=np.random.default_rng(8)
    for i,(x0,x1,dy) in enumerate(((-10,58,0),(-10,82,6),(-10,104,2))[::-1]):
        m=c.mask([(x0,16+dy),(x1-16,12+dy),(x1-3,20+dy),(x1,60),(x1-3,110),(x1+1,160),(x1-3,204-dy),(x1-16,212-dy),(x0,208-dy)]); l=c.form(m,13,bias=-.1-i*.05); l+=((xx%3==0)&(yy%3==0))*.9-((xx%3==1)&(yy%3==1))*.7+np.sin(yy*.09+i*2)*.35; c.put(m,l,CLOTH,2)
        c.line([(x1-15,24+dy),(x1-13,70),(x1-16,120),(x1-13,170),(x1-16,200)],1.2,CLOTH[2],only=m)
    for y in (48,58,172,182): m=c.stroke([(-10,y),(44,y-2),(57,y)],3.2); m&=c.a; c.c[m]=R('0a2a4a','ffffff')[7 if y in(48,172) else 1]*.9
    return c.spr()
def bottle():
    c=Cv(110,170); m=c.mask([(20,58),(28,46),(40,40),(40,26),(66,26),(66,40),(78,46),(86,58),(87,150),(82,158),(24,158),(19,150)]); l=c.form(m,20,bias=-.5,gain=1.1); c.put(m,l,BOT,2); c.line([(28,62),(27,146)],3.,BOT[6],only=m); c.line([(79,64),(80,146)],1.6,BOT[5],only=m)
    b=c.mask([(20,76),(86,76),(86,136),(20,136)],False)&m; c.put(b,c.form(m,26,bias=.6),WHT,0); c.line([(20,76),(86,76)],1.2,INK,False,m); c.line([(20,136),(86,136)],1.2,INK,False,m); q=c.mask([(21,78),(86,78),(86,90),(21,90)],False)&m; c.c[q]=(206,46,60); q=c.mask([(21,128),(86,128),(86,134),(21,134)],False)&m; c.c[q]=(206,46,60)
    t=c.mask([(38,6),(68,6),(69,27),(37,27)],False); c.put(t,c.form(t,10,bias=.1),WHT,2); [c.line([(x,9),(x,25)],1.,WHT[2],False,t) for x in range(42,68,5)]; return c
def crust(h=118):
    """dry black scab, seen from the side"""
    c=Cv(50,150); rg=np.random.default_rng(12); y=np.linspace(14,14+h,15); xo=20-11*np.sqrt(np.clip(1-((y-14-h/2)/(h/2+3))**2,0,1))+rg.normal(0,1.5,15); xi=25+4*np.sqrt(np.clip(1-((y-14-h/2)/(h/2+2))**2,0,1))+rg.normal(0,1.1,15); m=c.mask(list(zip(xo,y))+list(zip(xi[::-1],y[::-1])),True,5); l=c.form(m,9,bias=-2.0,gain=1.15); n=gaussian_filter(rg.normal(size=(150,50)),1.5); l+=n/n.std()*.6; c.put(m,l,pal.CRUST,1,(6,3,6))
    for k in range(7): yy=22+k*15+rg.uniform(-4,4); x=rg.uniform(10,15); c.line([(x-6,yy),(x+3,yy+rg.uniform(-5,5)),(x+9,yy+rg.uniform(-6,6)),(x+16,yy+rg.uniform(-7,7))],1.2,pal.CRUST[0],False,m); c.line([(x-5,yy+1.6),(x+3,yy+3)],.9,pal.CRUST[6],False,m)
    for k in range(26): x,yy=rg.uniform(8,30),rg.uniform(18,130); i,j=int(yy),int(x); 
    return c.spr()
if __name__=='__main__':
    o=np.empty((330,560,3),np.float32); o[:]=(24,40,62); g=np.zeros((330,560),np.float32); paste(o,g,fang(),10,10); paste(o,g,faucet(),190,5); paste(o,g,cloth(),300,8); paste(o,g,bottle().spr(),425,10); paste(o,g,crust(),510,10)
    for i,(x,y) in enumerate(((50,170),(110,175),(170,170))): blob(o,g,x,y,22.,i*9.,i*2.1,LILAC,LNUC)
    blob(o,g,60,260,13.,0.,1.,TEAL,TNUC,3.,.10,.36,2.3,.62,.5); blob(o,g,150,260,7.,0.,1.,GERM,GERM,3.,.06,.3,1.6,.8,.5)
    cv2.imwrite('p.png',cv2.resize(np.clip(o,0,255).astype(np.uint8)[...,::-1],None,fx=3,fy=3,interpolation=0))
