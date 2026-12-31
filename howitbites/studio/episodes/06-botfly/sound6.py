# How It Bites 6 sound: big effects on their own bus, real CC0 recordings (ESC-50, clips marked CC0) layered with synthesis, music underneath
# How It Bites 4 sound: effects + music, all made here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=744'); exec(s)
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
_WA=np.array([[0,0],[48,48],[130,150],[242,262],[346,382],[744,780]],float); tm=lambda f: float(np.interp(f,_WA[:,1],_WA[:,0]))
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
# --- 1 the arm in the jungle: something looks out of the skin
BG(0,262,'4-187769-A-14',.3,1.,.34); BG(0,262,'3-155766-A-13',.2,1.,.26)
peek(1,1.05); add(4,squish(.20),.7,.1,.1); big(14,tiny(.9),.42,.2,.1); big(20,gulp(),.7,.1,.12); peek(27,.9,1.1); big(31,tiny(1.15),.40,-.2,.1); add(30,whoosh(.45,300,3200,.75),.85,0,.2)
# --- 2 mosquito lands, stabs, drinks
buzz(34,53,.55,.95,.7,-.1); big(52,card(.03,2600,120),.5,-.1,.1); hit(57,.45,110,330,.16,-.2); big(57,smp('1-87565-A-29',2.0,2.16,1.6,300,7000),.55,-.2,.1); add(60,fade(stretch(.35,60,20),.02,.05),.35,-.2,.1)
[big(68+7.2*i,smp('1-87565-A-29',.78,1.0,1.25-.05*i,140,4200),.62+.05*i,-.05,.1) for i in range(5)]; add(76,shimmer(.5,2400,7000,14,True),.22,.4,.4)
# --- 3 body heat opens an egg
add(104,fade(sweep(160,620,.9,1.3),.1,.1),.36,.2,.3); add(104,shimmer(.8,1800,6500,26,True),.24,.2,.5); big(116,pop(520,1500,.06),.85,.35,.15); big(118,card(.05,3000,90),.6,.35,.1); [big(121+4.5*i,tiny(1.1+.12*i,.12),.38,.35,.1) for i in range(3)]; big(139,pop(900,420,.05),.8,.3,.1); hit(139,.35,120,420,.10,.3)
buzz(141,163,.95,.35,0,.85,(590,760)); add(144,whoosh(.5,400,2600,.35),.55,.4,.15)
# --- 4 crawls over and squeezes in
[(big(162+4.8*i,squish(.10),.50,.3-.05*i,.06),big(163.5+4.8*i,tiny(.8+.06*i,.09),.30,.3-.05*i,.06)) for i in range(5)]
add(185,fade(stretch(.5,14,40),.02,.05),.60,0,.1); big(192,splat(.16,1300),.7,0,.1); [big(194+3.6*i,tiny(1.0+.10*(i&1),.10),.46,(-1)**i*.25,.08) for i in range(4)]; big(211,smp('3-133977-A-29',0,.30,1.15,120,5000,2.4),1.15,0,.12); peek(214,.55,.8)
# --- 5 digging down
[add(217+3.1*i,crunch(),.55,R.random()*.5-.25,.08) for i in range(11)]; [add(218+3.1*i,rip(.09),.30,R.random()*.5-.25,.08) for i in range(10)]; add(222,whoosh(1.0,240,1500,.6),.55,0,.25); add(222,fade(lp(nse(1.2),220)*3,.2,.3),.5,0,.2)
# --- 6 eight weeks, eight growth spurts
BG(262,382,'3-155766-A-13',.2,1.,.20)
for i,(a_,b_) in enumerate(zip(GR[:-1],GR[1:])):
    k=i/7.; hit(a_,.62+.62*k,64-2*i,170-6*i,.34+.12*k); big(a_,fade(stretch(.22+.10*k,18+3*i,60+6*i),.004,.05),.62+.20*k,0,.12); big(a_+.4,splat(.22+.06*k,900-50*i),.42+.30*k,0,.12); add(a_+1,fade(sweep(110*1.10**i,190*1.10**i,.22),.01,.08),.42,0,.2)
    q=a_+4
    while q<b_-1.5: add(q,crunch(),.36+.22*k,R.random()*.5-.25,.06); q+=3.6-1.2*k
    q=a_
    while q<b_: add(q,smp('2-131943-A-38',.27+.3*(int(q)%2),.27+.3*(int(q)%2)+.09,1.1,500,9000,2.),.62,.45,.06); q+=7.5-4.2*k
hum(300,382,73.4,.16); [add(q,heart(),.8,0,.1) for q in (340,353,364,373)]
# --- 7 peekaboo
BG(382,458,'4-187769-A-14',1.0,1.,.34); peek(386,1.15); add(386,squish(.2),.7,0,.1); [big(q,tiny(p,.13),.44,s*.3,.08) for q,p,s in ((394,1.0,1),(403,1.2,-1),(411,1.05,1),(417,1.3,-1))]
add(408,whoosh(.42,300,1500,.85),.5,.6,.1); big(420.5,gulp(),.95,0,.1); hit(423,.85,84,240,.25,.2); big(423,squish(.22),.9,.15,.1); add(432,fade(slidew(420,250,.3),.02,.05),.25,.5,.15); peek(442,1.2,1.12); big(448,tiny(1.25),.44,-.2,.1); big(453,tiny(1.45),.44,.2,.1)
# --- 8 jelly: no air
add(460,whoosh(.25,300,1600,.8),.4,-.6,.1); add(465,ev_(smp('1-45641-A-27',.5,1.1,.7,120,3000,1.6),[(0,.4),(.5,1),(1,.4)]) if os.path.exists('cc0/1-45641-A-27.wav') else fade(squish(.5),.02,.1),.7,-.2,.1); [big(467+4*i,squish(.20),.72,-.4+.2*i,.1) for i in range(5)]
[big(478+4.4*i,bubble(.5+.10*i),.75,(-1)**i*.3,.15) for i in range(7)]; [big(484+3.0*i,tiny(.70+.09*i,.11),.30+.03*i,(-1)**i*.3,.12) for i in range(9)]; [add(484+5.2*i,heart(),.95+.06*i,0,.1) for i in range(5)]; add(484,fade(stretch(.85,16,64),.05,.02),.7,0,.1)
# --- 9 the small cut
big(511,bell(2700,.9,((1,1),(1.47,.6),(2.09,.5),(3.4,.3)),5.),.42,-.3,.35); add(512,whoosh(.22,1200,7000,.8),.55,-.3,.15); hit(520,.4,90,360,.14); big(522,ev_(rip(.30),[(0,.3),(.5,1),(1,.5)]),.85,0,.1); big(524,squish(.25),.7,.1,.1); add(533,whoosh(.25,2600,600,.3),.4,-.3,.1)
# --- 10 tweezers. pull. pop pop pop pop
big(558,card(.03,4200,160),.9,0,.1); big(558.3,bell(3100,.25,((1,1),(1.6,.7)),18.),.55,0,.15); big(559,squish(.15),.6,0,.1)
PP=(568,578,587,594)
for i,q in enumerate(PP): add(q-8,ev_(smp('1-51805-A-33',.85,1.2,1.0+.12*i,220,6500,2.6),[(0,.2),(.9,1),(1,.7)]),.80+.08*i,0,.12); add(q-8,fade(stretch(.26,24+8*i,70+14*i),.01,.004),.60,0,.1); snap(q,1.05+.12*i,(-1)**i*.3); hit(q,.80+.12*i,70-3*i,230-10*i,.26); big(q,pop(240+60*i,900+160*i,.08),.75,0,.15); big(q+1,tiny(.9+.12*i,.12),.42,0,.1)
add(588,fade(sweep(240,2300,.33,1.8),.01,.002),.42,0,.05); [add(584+1.2*i,card(.03,900,120),.25+.045*i,0,.05) for i in range(12)]
gate=(tm(597.6),tm(600.))
hit(600,2.6,42,150,.9,0,.35); hit(600.25,1.7,60,320,.5,0,.3); snap(600,1.9); big(600,cork(),2.0,0,.3); big(600,smp('3-147342-A-34',0,.30,.62,150,12000,3.2),1.0,0,.25); big(600,ev_(smp('5-156999-A-19',1.12,2.7,.85,45,2600,3.),[(0,1),(.25,.8),(1,0)]),.95,0,.25); big(601,smp('3-164592-A-15',0,.38,.62,100,9000,3.2),1.1,.1,.2); big(601,rip(.35),.8,0,.15)
[add(604+2.1*i,bubble(.45+.7*R.random()),.42,R.random()*1.4-.7,.2) for i in range(10)]; [big(607+4.0*i,tiny(1.0+.14*((i*3)%4),.13),.50,(-1)**i*.35,.12) for i in range(7)]; [add(606+4.0*i,squish(.12),.45,(-1)**i*.35,.08) for i in range(7)]
# --- 11 rinse
add(634,whoosh(.25,300,2000,.8),.5,0,.1); big(642,ev_(smp('1-51433-A-17',.8,1.55,1.05,200,11000,2.4),[(0,.5),(.2,1),(.8,1),(1,.3)]),1.25,0,.12); add(643,ev_(smp('1-51170-A-18',.55,1.2,1.2,130,8000,2.),[(0,.4),(.5,1),(1,.3)]),.8,0,.12); [add(642+2.4*i,bubble(.55+.05*i),.42,R.random()-.5,.15) for i in range(9)]; big(662,suck(.36),.75,0,.12)
# --- 12 grows back
for i in range(14): add(674+2.4*i,pop(320+34*i,900+80*i,.06),.55,R.random()*1.2-.6,.12)
[add(676+3.2*i,bell(523*2**([0,2,4,7,9,12,14,16,19,21,24,26][i]/12.),.5),.42,(-1)**i*.3,.4) for i in range(12)]; [add(673+3.6*i,smp('2-131943-A-38',.27+.3*(i%2),.36+.3*(i%2),1.2,500,9000,2.),.50,.45,.06) for i in range(12)]; big(712,bell(2093,1.),.50,.1,.5); add(711,shimmer(.6,2600,9000,24,True),.30,0,.5); add(714,whoosh(.4,300,3000,.7),.6,0,.2)
# --- 13 a clean arm... and that noise again
BG(716,780,'4-187769-A-14',1.6,1.,.42,120,9000,.3,.05); BG(760,780,'3-155766-A-13',1.2,1.,.26,120,9000,.3,.02); buzz(724,747,.30,1.0,.9,.0,(610,580)); big(746.5,card(.03,2600,120),.6,0,.1); hit(752,.95,52,150,.6,0,.35); big(752,smp('1-87565-A-29',2.0,2.16,1.6,300,7000),.6,0,.1); buzz(761,775,.8,.2,0,-.9,(590,720)); add(763,fade(stretch(.5,16,60),.02,.03),.85,0,.1); add(764,fade(sweep(120,420,.45,1.4),.02,.03),.45,0,.2); big(776,squish(.12),.6,0,.1)
# ================= music: 48 beats of 16.25 frames
P.update(acc=21,gtr=25,dbass=32,fdl=40,koto=107,kal=108,wood=115,taiko=116)
bt=15.5
CH=[('D2',['F4','A4','D5']),('A2',['G4','A4','C#5']),('D2',['F4','A4','D5']),('G2',['G4','Bb4','D5'])]
for B in range(48):
    f=B*bt; b,c=CH[(B//2)%4]; h=bt/2; q4=bt/4
    if B<2 or 44<=B: n('dbass',b if B%2==0 else N[b]+7,f,8,88); [n('mar',p,f+o*q4,3,v_) for p,o,v_ in ((c[0],0,74),(c[2],1,62),(c[1],2,70),(c[2],3,60))]; dr(76,f+h,54); dr(42,f+q4*3,40)
    if 2<=B<16:                                                                      # sneaking
        r=(B-2)%8; n('dbass',N[b]+(0 if B%2==0 else 7),f,7,94); [n('pizz',N['D4']+[0,3,7,6,0,3,8,7][(r+j*2)%8],f+j*h,3,66) for j in range(2)]; n('bsn',N['D3']+[0,3,5,6,7,6,3,1][r],f+h,5,72); dr(76,f,52); dr(77,f+h,44); dr(42,f+q4*3,36); dr(42,f+q4,30)
        if B>=10: n('trem',[N['D4']+(B-10),N['Ab4']+(B-10)],f,15,34+5*(B-10))
    if 16<=B<24:                                                                     # growing
        r=B-16; n('trem',[N['D3']+r,N['Ab3']+r],f,16,52+6*r); n('tuba',N['D2']+r,f,7,90); n('tuba',N['D2']+r,f+h,6,82); [dr(41 if j%2 else 45,f+j*q4,46+5*r) for j in range(4)]; dr(36,f,92); [n('mar',N['D4']+r+[0,3,6,3][j],f+j*q4,3,58+4*r) for j in range(4)]
    if 24<=B<28: n('tuba',b,f,5,92); n('acc',c,f+h,4,60); [n('clar',p,f+o*q4,d,84) for p,o,d in [[('A4',0,4),('D5',2,3)],[('F5',0,3),('E5',1,3),('C#5',2,6)],[('D5',0,4),('F5',2,3)],[('A5',0,3),('G5',1,3),('E5',2,6)]][B-24]]; dr(76,f,56); dr(77,f+h,48)
    if 28<=B<37:                                                                     # hold your breath
        r=B-28; n('trem',[N['D3']+r,N['Eb4']+r],f,16,46+6*r); n('timp',N['D2'],f,8,60+5*r); [dr(42,f+j*q4,34+4*r) for j in range(4)]; n('bass',N['D2']+r//2,f,14,84)
        if r>=5: [dr(38,f+j*q4/2,34+7*(r-5)+2*j) for j in range(8)]
    if 37<=B<39: n('brass',[['D4','F#4','A4'],['G4','B4','D5']][B-37],f,9,92); n('dbass',['D2','G2'][B-37],f,9,92); dr(49,f,70,30); dr(38,f+h,70)
    if 39<=B<44: r=B-39; b2,c2=[('D2',['F#4','A4','D5']),('A2',['E4','A4','C#5']),('B2',['F#4','B4','D5']),('G2',['G4','B4','D5']),('A2',['G4','C#5','E5'])][r]; n('dbass',b2,f,9,84); n('strings',c2,f,16,58); [n('harp',N[c2[j%3]]+12*(j//3),f+j*bt/6,4,62) for j in range(6)]; dr(42,f+h,34)
n('hit',['D2','Ab2','D3','Eb3'],tm(600),10,127); n('timp','D2',tm(600),16,127); dr(49,tm(600),100,40); n('mute',['Db4','G4'],tm(423),5,100); n('hit',['D3','Ab3','D4'],tm(752),8,112); n('bsn','Ab2',tm(752),12,100); n('glock',['D6','F#6','A6'],tm(712),8,84)
M=np.zeros((L,2)); al=sorted(ev)
for g_ in (al[:12],al[12:]):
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
mus_=M*(.80/(1+1.5*e))[:,None]*g[:,None]*np.interp(t,[tm(q) for q in (0,30,40,250,262,382,390,560,600,610,634,720,780)],[1.4,1.4,1.1,1.1,1.2,1.2,1.35,1.1,1.0,1.2,1.3,1.4,1.4])[:,None]
x=fx+mus_; G_=1.
for _ in range(10):
    y=limit(np.tanh(x*G_/1.3)*1.3,.66); sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p,lra=meas('out/mix.wav')
    if abs(I+13.4)<.2: break
    G_*=10**((-13.4-I)/20)
print('LUFS',I,'peak',p,'LRA',lra,'gain',round(G_,2)); np.savez('/tmp/s2/stems6.npz',fx=fx.astype(np.float32),mu=mus_.astype(np.float32),y=y.astype(np.float32))

