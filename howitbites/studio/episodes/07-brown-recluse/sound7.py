# How It Bites 7 sound. Effects are synthesised here or come from CC0 clips of ESC-50; music is written here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=896'); exec(s)
sc=open('score.py').read().split('\n'); i0=next(i for i,l in enumerate(sc) if l.startswith('def dr')); exec('\n'.join(sc[:i0+1])); k=next(i for i,l in enumerate(sc) if l.startswith('def render')); m=next(i for i,l in enumerate(sc) if l.startswith('if __name__')); exec('\n'.join(sc[k:m]))
import soundfile as sf
# --- effects
def squeak(p=1.): t=T(.26); f=np.interp(t,[0,.05,.11,.26],[900,1750,1500,820])*p; ph=2*np.pi*np.cumsum(f)/SR; return norm(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph)+.10*nse(.26))*np.interp(t,[0,.008,.12,.26],[0,1,.7,0])
def boing(f0=170,d=.6): t=T(d); f=f0*(1+.55*np.sin(2*np.pi*11*t)*np.exp(-t*3)); ph=2*np.pi*np.cumsum(f)/SR; return norm(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*5)
def gulp(): t=T(.24); return norm(np.concatenate([sweep(520,120,.15,.7)*np.exp(-T(.15)*5),sweep(110,330,.09)*np.exp(-T(.09)*12)]))
def burp(d=.52): t=T(d); f0=np.interp(t/d,[0,.2,.7,1],[92,118,84,58])*(1+.10*lp(nse(d),40)/.03*.05); ph=np.cumsum(f0)/SR; pul=((ph%1)<.28).astype(float)-.28; x=pul*(1+.7*lp(nse(d),90)*8); o=bp(x,260,620)*1.3+bp(x,800,1350)*.9+.35*bp(x,1900,2700)+.4*lp(x,220); return norm(np.tanh(norm(o)*2.4))*np.interp(t/d,[0,.05,.8,1],[0,1,.8,0])
def rasp(d=.38): t=T(d); return norm(bp(nse(d),500,3400)*(.5+.5*np.sign(np.sin(2*np.pi*34*t)))+.5*bp(nse(d),120,420))*np.interp(t/d,[0,.08,.85,1],[0,1,.8,0])
def clonk(p=1.): return norm(bell(620*p,.35,((1,1),(2.31,.6),(3.9,.4),(5.7,.2)),12.)+.5*card(.1,1500,60)[:1] if 0 else bell(620*p,.35,((1,1),(2.31,.6),(3.9,.4),(5.7,.2)),12.))

# HOW IT BITES sound: whine, saws, gulps, bursts, nerves
def whine(f0,f1,pts,g0,g1,pan0,pan1):
    d=(f1-f0)/30.; t_=T(d); u=t_/d; f=np.interp(u,[p[0] for p in pts],[p[1] for p in pts])*(1+.012*np.sin(2*np.pi*9*t_)+.006*np.sin(2*np.pi*23*t_)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*k)*a for k,a in ((1,1),(2,.55),(3,.42),(4,.2),(5,.16),(7,.08))); x=norm(x)*np.interp(u,[0,1],[g0,g1]); x=fade(x,.01,.03); p=np.interp(u,[0,1],[pan0,pan1]); add(f0,np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],-1)*1.2,.5,0,.12)
def rasp2(d=.10,b=2600): t_=T(d); return norm(bp(nse(d),b*.6,b*1.8)*(.35+.65*(np.sin(2*np.pi*62*t_)>0)))*np.interp(t_/d,[0,.15,.8,1],[0,1,.7,0])
def squish(d=.16): t_=T(d); return norm(bp(nse(d),240,1500)*np.abs(np.sin(2*np.pi*(14+60*t_)*t_))+.6*sweep(260,120,d))*np.exp(-t_*12)
def zap(d=.10): t_=T(d); return norm(np.sign(np.sin(2*np.pi*np.cumsum(900+700*np.sign(np.sin(2*np.pi*95*t_)))/SR))*.5+hp(nse(d),3000))*np.exp(-t_*22)
def gl2(p=1.): t_=T(.13); return norm(np.concatenate([sweep(420*p,150*p,.08)*np.exp(-T(.08)*8),sweep(140*p,300*p,.05)*np.exp(-T(.05)*16)]))

def rattle(f0,f1,g0,g1,pan=.5):
    d=(f1-f0)/30.; t_=T(d); u=t_/d; r=42+4*np.sin(2*np.pi*1.3*t_); ph=np.cumsum(r)/SR; en=np.exp(-((ph%1))*7.); x=bp(nse(d),3200,9500)*en+.35*bp(nse(d),1500,3000)*en; add(f0,fade(norm(x)*np.interp(u,[0,1],[g0,g1]),.01,.03),.5,pan,.12)
def splat(d=.3,b=900): t_=T(d); return norm(bp(nse(d),b*.4,b*2.6)*np.exp(-t_*16)+.7*sweep(300,90,d)*np.exp(-t_*20)+.5*bp(nse(d),2500,6000)*np.exp(-t_*40))
def crunch():
    x=np.zeros(int(.16*SR))
    for k in range(9): c=card(.03,1400+900*R.random(),200); i=int(k*.011*SR); x[i:i+len(c)]+=c*(1-.08*k)
    return norm(x)
def fizz(d,dens): 
    n_=int(d*SR); x=np.zeros(n_); 
    for _ in range(int(d*dens)): i=int(R.random()*(n_-900)); f_=900+4200*R.random(); q=np.arange(700)/SR; x[i:i+700]+=np.sin(2*np.pi*f_*q)*np.exp(-q*190)*(.3+.7*R.random())
    return norm(x+.10*bp(nse(d),2500,8000)*np.abs(x).max())
def bubble(p=1.): t_=T(.09); return np.sin(2*np.pi*np.cumsum(np.interp(t_,[0,.09],[260*p,900*p]))/SR)*np.exp(-t_*32)
def drill(d): t_=T(d); u=t_/d; f=np.interp(u,[0,.12,.85,1],[90,310,340,150]); ph=np.cumsum(f)/SR; x=((ph%1)*2-1)+.6*(((ph*2.01)%1)*2-1); return norm(bp(x,700,4200)+.5*bp(nse(d),2500,7000)*(.6+.4*np.sin(2*np.pi*ph)))*np.interp(u,[0,.04,.94,1],[0,1,1,0])
def crack(p=1.): 
    x=np.zeros(int(.5*SR))
    for k in range(16): c=card(.035,900+2600*R.random(),260*p); i=int((k*.006+.05*R.random()**2)*SR); x[i:i+len(c)]+=c*(1-.05*k)
    q=thud(.45,58,1.4); x[:len(q)]+=q[:len(x)]*1.1; return norm(x)
def stretch(d,f0,f1): t_=T(d); u=t_/d; r=np.interp(u,[0,1],[f0,f1])*(1+.18*np.sin(2*np.pi*3.1*t_)); ph=np.cumsum(r)/SR; x=np.sign(np.sin(2*np.pi*ph))*np.exp(-(ph%1)*6); return norm(bp(x,260,1900)+.5*bp(nse(d),300,1200)*np.abs(x))
def growl(d,f0): t_=T(d); u=t_/d; f=f0*(1+.10*np.sin(2*np.pi*7*t_)+.25*u); ph=np.cumsum(f)/SR; x=((ph%1)<.35).astype(float)-.35; o=bp(x,140,520)*1.2+bp(x,600,1200)*.7+.3*bp(nse(d),300,1600)*(.5+.5*np.sin(2*np.pi*28*t_)); return norm(np.tanh(norm(o)*2.2))*np.interp(u,[0,.10,.75,1],[0,1,.85,0])
def ouch(d=.34,f0=520): t_=T(d); u=t_/d; f=np.interp(u,[0,.15,.5,1],[f0*.7,f0*1.35,f0*1.2,f0*.8])*(1+.03*np.sin(2*np.pi*26*t_)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*q)/q for q in range(1,9)); return norm(bp(x,700,1300)+.7*bp(x,1100,2600)+.2*x)*np.interp(u,[0,.06,.7,1],[0,1,.8,0])
def zapz(d=.10): t_=T(d); return norm(np.sign(np.sin(2*np.pi*np.cumsum(1100+800*np.sign(np.sin(2*np.pi*95*t_)))/SR))*.5+hp(nse(d),3500))*np.exp(-t_*20)
def rip(d=.30): t_=T(d); u=t_/d; return norm(bp(nse(d),900,6000)*(.4+.6*(np.sin(2*np.pi*np.cumsum(np.interp(u,[0,1],[30,110]))/SR)>0)))*np.interp(u,[0,.1,.8,1],[0,1,.9,0])

def smooch(d=.34): t_=T(d); a=norm(bp(nse(d),1400,5200))*np.interp(t_/d,[0,.62,.66,1],[.10,.45,0,0]); f=np.interp(t_/d,[0,.6,1],[620,1900,2100]); b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.interp(t_/d,[0,.3,.62,.66,1],[0,.35,.7,0,0]); c=np.zeros(len(t_)); p=pop(700,2600,.09); i=int(.64*d*SR); c[i:i+len(p)]+=p[:len(c)-i]*1.6; return norm(a+b+c)
def cork(): 
    x=np.zeros(int(.5*SR)); p=pop(180,1500,.11); x[:len(p)]+=p*1.6; q=thud(.45,64,1.1); x[:len(q)]+=q; s=splat(.35,800); x[200:200+len(s)]+=s[:len(x)-200]*.6; return norm(x)
def saw(d,r0,r1): t_=T(d); u=t_/d; ph=np.cumsum(np.interp(u,[0,1],[r0,r1]))/SR; k=ph%1; return norm(bp(nse(d),700,5200)*(np.abs(2*k-1)**1.5)*(.7+.3*np.sign(k-.5))+.35*bp(nse(d),180,600)*np.abs(2*k-1))
def suck(d=.6): t_=T(d); u=t_/d; f=np.interp(u,[0,.7,1],[180,640,900])*(1+.05*np.sin(2*np.pi*21*t_)); return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*.6+bp(nse(d),400,2600)*(.5+.5*np.sin(2*np.pi*24*t_)))*np.interp(u,[0,.15,.9,1],[0,.7,1,0])
def giggle(p=1.): return np.concatenate([squeak(p*q)[:int(.10*SR)]*g for q,g in ((1.,1),(1.12,.9),(1.0,.8),(1.2,.7))])

from scipy.signal import resample_poly
from fractions import Fraction
from scipy.signal import fftconvolve
W_='cc0/'
Id=np.zeros_like(dry); Iw=np.zeros_like(wet)
def big(f,x,g=.5,pan=0.,rev=.15):
    global dry,wet
    a_,b_=dry,wet; dry,wet=Id,Iw; add(f,x,g,pan,rev); dry,wet=a_,b_
def smp(n,t0,t1,rate=1.,lo=60,hi=16000,drive=1.6,a=.004,b=.04):
    x,sr=sf.read(W_+n+'.wav'); x=x if x.ndim==1 else x.mean(1); x=x[int(t0*sr):int(t1*sr)]; fr_=Fraction(SR/(sr*rate)).limit_denominator(120); x=resample_poly(x,fr_.numerator,fr_.denominator); x=bp(x,lo,hi); x=norm(x); return fade(np.tanh(x*drive)/np.tanh(drive),a,b)
def ev_(x,pts): return x*np.interp(np.linspace(0,1,len(x)),[p[0] for p in pts],[p[1] for p in pts])
def hit(f,g=1.,sub=52,kn=190,d=.5,pan=0.,rev=.22):
    """impact that still reads on a phone speaker: sub + driven knock (200-900 Hz) + click"""
    t=T(d); s=np.sin(2*np.pi*(sub*t+50*(1-np.exp(-t*22))/22))*np.exp(-t*7); k=np.sin(2*np.pi*(kn*t+kn*1.6*(1-np.exp(-t*45))/45))*np.exp(-t*17); k=np.tanh(k*3.2)*np.exp(-t*9); c=bp(nse(d),900,6500)*np.exp(-t*95); big(f,norm(s*1.0+k*1.0+c*.7),g,pan,rev)
def snap(f,g=1.,pan=0.): t=T(.16); x=hp(nse(.16),1400)*np.exp(-t*70)+.8*bp(nse(.16),500,2200)*np.exp(-t*45); big(f,norm(np.tanh(norm(x)*3)*np.exp(-t*18)),g,pan,.3)

import os
_WA=np.array([[0,0],[896,896]],float); tm=lambda f: float(np.interp(f,_WA[:,1],_WA[:,0]))
_add,_big=add,big
def add(f,x,g=.5,pan=0.,rev=.15): _add(tm(f),x,g,pan,rev)
def _imp(f,x,g=.5,pan=0.,rev=.15):
    global dry,wet
    a_,b_=dry,wet; dry,wet=Id,Iw; _add(tm(f),x,g,pan,rev); dry,wet=a_,b_
big=_imp

BG=lambda f0,f1,name,t0,rate,g,lo=120,hi=9000,a=.25,b=.35: add(f0,fade(np.resize(smp(name,t0,t0+min(3.4,(f1-f0)/30*rate),rate,lo,hi,1.2,.1,.1),int((f1-f0)*FR)),a,b),g,0,.05)
GR=(262,286,307,325,340,353,364,373,382)
def buzz(f0,f1,g0,g1,p0,p1,fr=(560,590)):                      # a mosquito: thin, close to the ear, real fly wing noise under it
    d=(f1-f0)/30.; t=T(d); u=t/d; f=np.interp(u,[0,1],fr)*(1+.02*np.sin(2*np.pi*7.3*t)+.012*np.sin(2*np.pi*17*t)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*k)*a for k,a in ((1,1),(2,.7),(3,.45),(4,.32),(5,.2),(6,.12))); fl=np.resize(smp('4-143118-B-7',2.6,3.9,1.9,400,9000,2.),len(x)); x=norm(x)*.75+fl*.55; x=fade(x,.03,.05)*np.interp(u,[0,1],[g0,g1]); p=np.interp(u,[0,1],[p0,p1]); big(f0,np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],-1)*1.2,.8,0,.06)
def peek(f,g=.9,p=1.): big(f,pop(260*p,980*p,.10),g,0,.15); big(f+.5,boing(230*p,.42),g*.62,0,.12)
def tiny(p=1.,d=.16): t=T(d); f=np.interp(t/d,[0,.3,1],[1150,1900,1300])*p; ph=2*np.pi*np.cumsum(f)/SR; return norm(np.sin(ph)+.35*np.sin(2*ph))*np.interp(t/d,[0,.1,.6,1],[0,1,.6,0])
gate=(tm(62.6),tm(63.8))
W=lambda t0,t1,rate=1.,g=2.2: smp('1-51433-A-17',t0,t1,rate,200,11000,g)
# --- 1 porch: a foot, a boot, somebody home
BG(0,33,'4-187769-A-14',.3,1.,.46,120,9000,.02,.1); add(2,smp('1-51805-A-33',.85,1.35,.8,160,5000,1.8),.34,.1,.2); peek(1,.75,1.1); big(8,tiny(1.25,.20),.55,0,.1); add(9,whoosh(.42,300,2200,.7),.6,0,.1); big(14,boing(260,.3),.45,0,.1); [add(15+3*i,squish(.12),.42,0,.08) for i in range(4)]; add(26,whoosh(.25,400,4200,.9),.8,0,.2)
# --- 2 inside: here it comes
hum(32,62,73.4,.14); add(32,boom(.9,48),.5); big(33,tiny(1.0,.16),.5,-.2,.1); add(34,fade(slidew(1500,420,.40),.02,.03),.34,.2,.2); hit(46,1.5,50,170,.5); big(46,squish(.28),1.0,-.2,.1); big(46.5,tiny(1.7,.14),.6,-.3,.1); big(47,splat(.2,700),.6,-.2,.1); [big(49+2.2*i,boing(300+40*i,.14),.22,-.2,.05) for i in range(3)]
big(54,growl(.34,150),.75,-.2,.08); big(58,bell(2900,.5,((1,1),(1.47,.6),(2.09,.5)),9.),.5,-.2,.3); big(60,card(.03,3800,140),.8,-.2,.1)
hit(64,2.4,44,160,.8,0,.35); snap(64,1.7); big(64,crunch(),1.3,0,.12); big(64,smp('3-147342-A-34',0,.30,.62,150,12000,3.2),.9,0,.2); big(65,ouch(.42,560),.8,.2,.15); add(66,whoosh(.52,200,5200,.92),1.0,0,.2); add(68,fade(sweep(90,900,.40,1.6),.02,.02),.4)
# --- 3 slow motion in the skin
add(80,boom(1.6,40),.8,0,.4); hum(80,134,65.4,.13); add(84,fade(stretch(.40,16,60),.03,.01),.7,0,.1); hit(97,1.9,46,150,.7,0,.35); big(97,splat(.3,800),1.2,0,.15); big(97.5,crunch(),.9,0,.1); big(98,zap(),.5,.4,.2)
[(big(101+4.4*i,gl2(1.1-.05*i),.85,-.3+.1*i,.12),add(101+4.4*i,fizz(.14,90),.35,0,.1)) for i in range(6)]; [big(q,zapz(),.34,.5,.2) for q in (106,117)]; big(122,suck(.34),.8,-.3,.12)
# --- 4 cells die, the blister fills
add(112,fizz(2.0,70),.34,0,.15); q=130.
while q<174: u=(q-130)/44.; big(q,pop(900-500*u,300-150*u,.05),.34+.25*u,R.random()-.5,.1); add(q,crunch(),.20+.2*u,R.random()-.5,.06); q+=3.4-1.9*u
add(146,fade(stretch(.85,14,52),.05,.02),.7,-.3,.1); add(146,fade(sweep(90,230,.85),.1,.1),.3); [add(q,heart(),.9,0,.1) for q in (138,154,170)]
# --- 5 wash
big(176,bell(1046,.9),.5,0,.4); big(178,bell(1568,1.),.5,.1,.4); add(176,clonk(1.3),.35,-.5,.1); add(183,smp('1-51805-A-33',.85,1.05,1.9,400,8000,2.),.4,-.5,.1)
for a_ in range(186,256,16): add(a_,fade(W(.75,1.45),.05,.14),1.05 if a_<240 else .9,-.3,.1)
[add(190+3.0*i,bubble(.5+.8*R.random()),.40,-.5+.5*R.random(),.15) for i in range(21)]; [big(200+5.2*i,ev_(tiny(1.5-.05*i,.18)[::-1],[(0,.3),(.5,1),(1,0)]),.30,-.4,.15) for i in range(8)]; add(252,smp('3-164592-A-15',0,.38,1.,100,9000,2.),.6,-.3,.3)
# --- 6 cool cloth
add(259,whoosh(.55,250,1900,.8),.75,-.5,.15); hit(276,.55,88,210,.22,-.3); big(276,squish(.22),.6,-.3,.1); add(278,shimmer(1.5,2600,8500,46,True),.32,.2,.7); [add(282+8*i,smp('2-131943-A-38',.27+.3*(i%2),.38+.3*(i%2),1.,500,9000,2.),.62,.3,.08) for i in range(7)]; big(306,bell(880,1.),.50,.1,.4); big(309,bell(1174,1.1),.50,.1,.4)
# --- 7 no peroxide
add(338,whoosh(.4,300,2400,.8),.7,-.5,.1); add(352,W(.9,1.35,1.3),.7,-.4,.1); add(354,fizz(1.0,260),.75,-.4,.1)
for q,p in ((359.5,1.),(361,.94)): hit(q,1.0,80,200,.24,-.2); 
_t=T(.42); big(360,fade((np.sign(np.sin(2*np.pi*138*_t))+.6*np.sign(np.sin(2*np.pi*146*_t))),.004,.04),.34,0,.05); big(366,clonk(1.2),.7,-.4,.2); hit(366,.8,90,260,.2,-.4); add(367,fade(slidew(500,1500,.5),.02,.1),.26,-.5,.3); add(392,whoosh(.4,2200,400,.2),.4,0,.2)
# --- 8 the crew eats
add(394,fade(sweep(140,420,.6,1.2),.05,.05),.3); big(400,crunch(),.5,-.3,.1)
q=408.; i_=0
while q<464: big(q,crunch(),.62,R.random()*.5-.1,.08); big(q+1.6,(gulp() if i_%3==2 else squish(.10)),.50,R.random()*.5-.1,.08); [big(q+.5,tiny(.62+.10*(i_%5),.12),.26,.2,.1)]; q+=5.2; i_+=1
big(464,burp(.34),.55,.2,.12)
# --- 9 scab off
add(472,smp('1-51805-A-33',.85,1.25,.9,160,6000,2.2),.9,-.2,.1); add(474,fade(stretch(.36,18,70),.02,.01),.7,-.2,.1); big(484,rip(.30),.95,-.2,.12); snap(484,1.1,-.2); add(486,fade(slidew(900,240,.5),.01,.05),.26,-.3,.2); add(486,whoosh(.5,1600,300,.3),.5,-.3,.15); hit(500,.75,70,210,.26,-.4); add(500,smp('3-164592-A-15',0,.2,.7,100,6000,2.),.3,-.4,.2)
# --- 10 vessels
add(512,fade(stretch(1.5,10,44),.2,.2),.45,.2,.1); [(big(514+7*i,pop(300+50*i,760+110*i,.07),.60,.2*(-1)**i,.15),add(514+7*i,bell(523*2**([0,2,4,7,9,12,14,16,19][i]/12.),.6),.45,.2*(-1)**i,.4)) for i in range(9)]; [add(q,heart(),1.0,.1,.1) for q in (528,544,560,576)]
# --- 11 collagen
[(add(578+4.3*i,whoosh(.15,900,4200,.6),.55,(-1)**i*.3,.1),big(580+4.3*i,smp('1-45641-A-27',.5,.62,1.3,200,6000,1.6),.38,(-1)**i*.3,.08),add(580+4.3*i,bell(392*2**([0,4,7,12,7,4,2,5,9,14,9,5,4,7][i]/12.),.4),.34,(-1)**i*.3,.3)) for i in range(14)]
# --- 12 new skin
for i in range(18): big(641+2.7*i,pop(360+36*i,900+90*i,.055),.52,(-1)**i*.35,.1)
big(690,bell(2093,1.4),.75,0,.6); big(690,bell(1568,1.2),.5,0,.5); add(688,shimmer(1.0,2600,9500,44,True),.42,0,.7); hit(690,.5,90,260,.2)
add(700,shimmer(1.1,1800,7000,40,True),.34,0,.6); add(722,whoosh(.52,300,4600,.9),.9,0,.2)
# --- 13 months later
BG(736,800,'4-187769-A-14',1.6,1.,.46,120,9000,.1,.1); big(752,bell(1318,.9),.4,0,.4); [(hit(q,.55,92,230,.2),add(q-8,smp('1-51805-A-33',.85,1.05,1.3,200,6000,1.6),.25,0,.1)) for q in (764,780,796)]
# --- 14 shake your shoes
BG(800,896,'4-187769-A-14',.9,1.,.40,120,9000,.05,.02); add(799,whoosh(.28,400,3600,.7),.9,-.4,.15)
for i in range(8): add(806+4*i,whoosh(.13,500,2600,.5),.60,(-1)**i*.3,.08); big(807+4*i,smp('2-131943-A-38',.27,.36,.8,200,7000,2.4),.55,(-1)**i*.3,.08); add(806+4*i,card(.06,700,60),.55,(-1)**i*.3,.1)
big(816,cork(),.8,.2,.15); add(817,fade(slidew(1700,380,.5),.01,.02),.42,.2,.2); big(818,tiny(1.4,.3),.5,.2,.1); hit(832,1.35,56,180,.45,.2,.25); big(832,splat(.22,900),.9,.2,.12); big(833,boing(210,.45),.6,.2,.1); [big(836+3.4*i,tiny(2.0+.2*(i%2),.08),.22,.2,.3) for i in range(4)]
big(848,growl(.38,170),.7,.2,.1); add(852,whoosh(.36,300,1800,.85),.6,0,.1); hit(863,1.25,58,170,.4); add(863,card(.14,800,26),.6,0,.15); add(869,whoosh(.3,1800,400,.3),.4,-.5,.1)
[add(867.5+1.5*i,card(.03,2600,110),.40,.5-.03*i,.06) for i in range(9)]; big(880,boing(300,.34),.7,.2,.1); add(880,fade(slidew(520,1500,.28),.01,.03),.24,.1,.1); peek(889,.85,1.15); add(884,whoosh(.4,300,1500,.8),.4,.1,.1)
# ================= music: 56 beats of 16 frames (112.5 bpm). dark D minor while it hurts, F major once it heals
P.update(sq=80,saw=81,sbass=38,ep=4,pad=89,pluck=45,kal=108,gtr=28,lead=80,mar=12); PAN.update(sq=72,saw=58,sbass=64,ep=52,pad=64,kal=84,gtr=46)
bt=16.; 
def arp(c,f,k,v,ins='kal',st=4.,up=0): [n(ins,N[c[j%len(c)]]+12*(j//len(c))+up,f+j*st,st*.95,v-(j%2)*10) for j in range(k)]
for B in range(56):
    f=B*bt; h=bt/2; q=bt/4
    if B<2: n('sbass',['D2','A2'][B],f,7,92); n('sbass','D2',f+h,5,76); arp(['D5','F5','A5','F5'],f,4,66,'sq'); dr(42,f+h,50); dr(36,f,86)
    elif B<4: n('sbass',N['D2']+(B-2),f,14,96); n('pad',[N['D4']+(B-2),N['G#4']+(B-2)],f,16,60); [dr(42,f+j*q,40+8*j) for j in range(4)]; arp(['D5','G#5'],f,4,60+10*(B-2),'sq')
    elif B<11: # the bite, half time
        r=B-4; c=[['D4','F4','A4'],['D4','F4','A4'],['C#4','E4','Bb4'],['C#4','E4','Bb4'],['C4','F#4','A4'],['C4','F#4','A4'],['Bb3','E4','G4']][r]; b=['D2','D2','C#2','C#2','C2','C2','A#1'][r]; n('sbass',b,f,15,100); n('sbass',b,f+h+q,3,76); n('pad',c,f,16,70); arp([N_ for N_ in c],f,4,54,'sq'); dr(36,f,104); (dr(38,f,88) if r%2 else 0); [dr(42,f+j*h,38) for j in range(2)]
    elif 11<=B<46: # healing groove
        r=B-11; lv=min(1.,r/26.); pr=[('F2',['A4','C5','F5']),('C2',['G4','C5','E5']),('D2',['A4','D5','F5']),('A#1',['F4','Bb4','D5'])]; b,c=pr[(r//2)%4]
        if B in (21,22,23): b,c=('G2',['Bb4','D5','G5']) if B==21 else ('C#2',['Bb4','C#5','E5'])       # the bottle
        n('sbass',b,f,6,94); n('sbass',b,f+h,3,72); n('sbass',N[b]+12,f+h+q,3,76); n('ep',c,f,13,50+10*lv); dr(36,f,96); dr(42,f+q,34); dr(42,f+h,46); dr(42,f+h+q,34)
        if B%2: dr(38,f,84); 
        if r>=5 and not 21<=B<=23: arp(c,f,4,50+14*lv,'kal',4.,12)
        if B>=32: arp([c[2],c[1],c[0],c[1]],f,4,44+14*lv,'sq'); dr(36,f+h+q,60); n('pad',c,f,16,52)
        ML={13:('C5',0,4,'F5',1,4,'A5',2,7),15:('G5',0,4,'E5',1,4,'C5',2,7),17:('D5',0,4,'F5',1,4,'A5',2,6),19:('Bb5',0,4,'A5',1,4,'F5',2,7),25:('A5',0,4,'C6',1.5,4,'A5',3,4),27:('G5',0,4,'E5',1.5,4,'G5',3,4),29:('F5',0,4,'D5',1.5,4,'F5',3,4),33:('A5',0,5,'C6',2,7),35:('G5',0,5,'C6',2,7),37:('A5',0,5,'D6',2,7),39:('Bb5',0,5,'D6',2,7),41:('C6',0,5,'F6',2,7),43:('E6',0,4,'C6',1,4,'G5',2,7)}.get(B)
        if ML:
            for a_ in range(0,len(ML),3): n('lead',ML[a_],f+ML[a_+1]*q,ML[a_+2],62+10*lv); n('vib',ML[a_],f+ML[a_+1]*q,ML[a_+2],60)
        if B==31: [dr(38,f+j*2,44+6*j) for j in range(8)]
        if B==32 or B==43: dr(49,f,70,30)
    elif B<50: # months later, easy
        b,c=[('F2',['A4','C5','F5']),('A#1',['Bb4','D5','F5']),('C2',['G4','C5','E5']),('F2',['A4','C5','F5'])][B-46]; n('sbass',b,f,10,82); n('ep',c,f,14,56); arp(c,f,4,56,'kal',4.,12); dr(42,f+h,36); dr(37,f+h,40) 
    else: # shoes
        b,c=[('F2',['A4','C5','F5']),('F2',['A4','C5','F5']),('A#1',['Bb4','D5','F5']),('G2',['Bb4','D5','G5']),('A2',['A4','C#5','E5']),('A2',['G4','A4','C#5'])][B-50]; n('sbass',b,f,6,94); n('sbass',N[b]+12,f+h,4,76); n('gtr',c,f+h,3,64); arp(c,f,4,58,'sq'); dr(36,f,96); (dr(38,f,86) if B%2 else 0); [dr(42,f+j*q,36+6*(j%2)) for j in range(4)]; dr(70,f+q,50); dr(70,f+3*q,50)
n('hit',['D3','Ab3'],64,8,120); dr(49,64,110,40); n('glock',['F6','A6','C7'],690,12,80); n('kal',['C6','F6'],176,8,80)
M=np.zeros((L,2)); al=sorted(ev)
for g_ in (al[:11],al[11:]):
    if g_: render(g_,'out/mus.wav'); mus,_=sf.read('out/mus.wav'); q=min(L,len(mus)); M[:q]+=mus[:q]
M/=np.abs(M).max(); M*=.72

# ================= mix
def rvb(o_,w_):
    n_=int(1.*SR); t=np.arange(n_)/SR; q=np.random.default_rng(5); ir=np.stack([lp(q.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(w_[:,c],ir[:,c])[:len(w_)] for c in (0,1)],-1); o=o_+rv*.8; o[:len(o)-L]+=o[L:]; return o[:L]
def envl(x,look,rel):
    e=np.abs(x).max(1); h=int(.004*SR); q=e[:len(e)//h*h].reshape(-1,h).max(1); n=int(look/.004); q=np.array([q[a:a+n+1].max() for a in range(len(q))]); o=np.zeros_like(q); v=0.; c=np.exp(-.004/rel)
    for a in range(len(q)): v=max(q[a],v*c); o[a]=v
    return np.interp(np.arange(len(e)),np.arange(len(o))*h+h/2,o)
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1]),float(re.findall(r'LRA:\s+(-?[\d.]+) LU',r)[-1])
def limit(x,c):                                                   # look-ahead limiter on the 4x oversampled peak, so nothing clips after AAC either
    up=np.abs(resample_poly(x,4,1,axis=0)).max(1)[:4*len(x)].reshape(-1,4).max(1); g=np.minimum(1,c/np.maximum(up,1e-6)); n=int(.003*SR)
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    g=minimum_filter1d(g,2*n+1); g=uniform_filter1d(g,n); return x*g[:,None]


bed,imp=rvb(dry,wet)*.40,rvb(Id,Iw)*.80
t=np.arange(L)/FR; g=np.ones(L); g[(t>gate[0])&(t<gate[1])]=0; g=np.convolve(g,np.ones(240)/240,'same'); g[t>=gate[1]]=1
eb=envl(imp,.05,.10); low=np.tanh(bed*1.6)/1.6*1.15; low=low/(1+2.4*np.clip(eb-.12,0,1))[:,None]; imp=np.tanh(imp*1.15)/1.15
fx=(low+imp)*g[:,None]; e=envl(fx,.02,.18)
mus_=M*(.80/(1+1.5*e))[:,None]*g[:,None]*np.interp(t,[0,30,60,170,180,330,400,500,600,690,736,800,896],[1.5,1.5,1.2,1.2,1.35,1.35,1.4,1.4,1.45,1.45,1.5,1.4,1.4])[:,None]
x=fx+mus_; G_=1.
for _ in range(10):
    y=limit(np.tanh(x*G_/1.3)*1.3,.66); sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p,lra=meas('out/mix.wav')
    if abs(I+13.4)<.2: break
    G_*=10**((-13.4-I)/20)
print('LUFS',I,'peak',p,'LRA',lra,'gain',round(G_,2)); np.savez('out/stems.npz',fx=fx.astype(np.float32),mu=mus_.astype(np.float32))

