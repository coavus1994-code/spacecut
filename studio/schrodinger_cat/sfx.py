# all sound effects, synthesised here (no samples). Frames at 30 fps, 48 kHz stereo
import numpy as np, sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,lfilter
SR=48000; FR=SR/30.; NF=1080; L=int(NF*FR); R=np.random.default_rng(11)
dry=np.zeros((L+SR*3,2)); wet=np.zeros((L+SR*3,2))
def T(d): return np.arange(int(d*SR))/SR
def nse(d): return R.normal(size=int(d*SR))
def bp(x,a,b,o=2): return sosfilt(butter(o,[max(20,a),min(b,SR*.48)],'bandpass',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'lowpass',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'highpass',fs=SR,output='sos'),x)
def env(n,a=.003,r=.1): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def fade(x,a=.004,b=.02): n=len(x); w=np.ones(n); i=int(a*SR); j=int(b*SR); w[:i]=np.linspace(0,1,i); w[n-j:]*=np.linspace(1,0,j); return x*w
def add(f,x,g=.5,pan=0.,rev=.15):
    x=np.asarray(x); i=int(f*FR); 
    if x.ndim==1: l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4); x=np.stack([x*l,x*r],-1)*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(dry)-i); dry[i:i+n]+=x[:n]*g; wet[i:i+n]+=x[:n]*g*rev
def sweep(f0,f1,d,curve=1.): t=T(d); u=(t/d)**curve; f=f0*(f1/f0)**u; return np.sin(2*np.pi*np.cumsum(f)/SR)
def norm(x): return x/(np.abs(x).max()+1e-9)
# ---- building blocks
def thud(d=.35,f=78,slap=.5): t=T(d); return norm(np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*30))/30*2.2))*np.exp(-t*13)+slap*bp(nse(d),160,1500)*np.exp(-t*42)*.9)
def card(d=.12,b=900,k=60): t=T(d); return norm(bp(nse(d),b*.35,b*3.2)*np.exp(-t*k)+.6*bp(nse(d),120,420)*np.exp(-t*34))
def whoosh(d,a=300,b=2600,peak=.6): t=T(d)/d; e=np.where(t<peak,(t/peak)**2,((1-t)/(1-peak))**1.4); x=nse(d); o=np.zeros_like(x); m=14; 
def whoosh(d,a=300,b=2600,peak=.6):
    n=int(d*SR); u=np.arange(n)/n; e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.5); x=nse(d); lo=bp(x,a*.5,a*1.8); mi=bp(x,(a*b)**.5*.6,(a*b)**.5*1.7); hi=bp(x,b*.6,b*1.6); w=np.clip(e,0,1); return norm((lo*(1-w)+mi*(1-np.abs(2*w-1))+hi*w*.8)*e)
def pop(f0=420,f1=1100,d=.07): t=T(d); return sweep(f0,f1,d,.7)*np.exp(-t*34)*np.minimum(1,t/.002)
def bell(fr,d=1.2,p=((1,1),(2.76,.5),(5.4,.25),(8.9,.12)),dec=4.): t=T(d); return norm(sum(a*np.sin(2*np.pi*fr*k*t)*np.exp(-t*dec*k**.55) for k,a in p))*np.minimum(1,t/.001)
def shimmer(d,lo=2200,hi=9000,n=60,rise=False):
    o=np.zeros(int(d*SR)+SR//2)
    for i in range(n): u=R.random(); s=int(u*d*SR); fr=lo*(hi/lo)**((u if rise else R.random())*.8+.2*R.random()); b=bell(fr,.35,((1,1),(2.0,.3)),14)*(.3+.7*R.random()); o[s:s+len(b)]+=b[:len(o)-s]
    return norm(o)
def boom(d=1.6,f=46): t=T(d); return norm(np.sin(2*np.pi*(f*t+60*(1-np.exp(-t*16))/16))*np.exp(-t*2.6)+.22*lp(nse(d),240)*np.exp(-t*4))
def glass(d=1.3,n=46,lo=1800,hi=9000): 
    o=bp(nse(d),2200,14000)*np.exp(-T(d)*26)*1.1
    for i in range(n): s=int(R.random()**2.2*d*.6*SR); b=bell(lo*(hi/lo)**R.random(),.5,((1,1),(1.51,.6),(2.43,.4)),18+20*R.random())*(.25+.75*R.random()); m=min(len(b),len(o)-s); o[s:s+m]+=b[:m]*.5
    return norm(o)
def voice(d,f0,F,rough=0.,breath=.05,seed=1):
    """cat voice: harmonics shaped by moving formants. f0,F: lists of (u,value); F = list of 4 tracks"""
    n=int(d*SR); u=np.arange(n)/n; ip=lambda p: np.interp(u,[q[0] for q in p],[q[1] for q in p]); r=np.random.default_rng(seed); jit=lfilter([.0008],[1,-.9992],r.normal(size=n))*3.2; f=ip(f0)*(1+.012*np.sin(2*np.pi*6.2*np.arange(n)/SR)*u+jit*.02); ph=2*np.pi*np.cumsum(f)/SR; Fs=[ip(p) for p in F]; Q=(7,9,10,10); A=(1.,.75,.42,.25); o=np.zeros(n)
    g=lambda fr: sum(a/np.sqrt((1-(fr/c)**2)**2+(fr/(q*c))**2)/q*3 for a,c,q in zip(A,Fs,Q))
    for k in range(1,26):
        fr=f*k; 
        if fr.min()>11000: break
        o+=np.sin(ph*k+r.random()*6.28)*k**-1.0*g(fr)*(fr<12000)
    if rough: o*=1+rough*np.sign(np.sin(2*np.pi*np.cumsum(f*.5)/SR))*.5+rough*.4*np.sin(2*np.pi*72*np.arange(n)/SR)
    x=nse(d)[:n]; o=norm(o)+breath*(bp(x,Fs[1].mean()*.7,Fs[1].mean()*1.5)+.5*bp(x,3000,7000)); return norm(o)
def shape(x,pts): n=len(x); return x*np.interp(np.arange(n)/n,[p[0] for p in pts],[p[1] for p in pts])
def mew(p=1.,d=.34): return shape(voice(d,[(0,640*p),(.3,930*p),(.7,820*p),(1,560*p)],[[(0,420),(.35,980),(.8,820),(1,480)],[(0,2300),(.35,1850),(1,1150)],[(0,3100),(1,2800)],[(0,4300),(1,4100)]]),[(0,0),(.10,.7),(.35,1),(.75,.7),(1,0)])
def yawn(d=1.05): return shape(voice(d,[(0,430),(.22,640),(.5,560),(.85,390),(1,330)],[[(0,400),(.3,1050),(.65,980),(1,420)],[(0,2100),(.3,1700),(.7,1350),(1,900)],[(0,3000),(1,2600)],[(0,4200),(1,4000)]],breath=.16,seed=5),[(0,0),(.12,.6),(.35,1),(.7,.7),(1,0)])
def scream(p=1.,d=.62,seed=3): return shape(voice(d,[(0,760*p),(.12,1180*p),(.6,1240*p),(1,900*p)],[[(0,700),(.15,1350),(1,1150)],[(0,2000),(.2,2150),(1,1800)],[(0,3300),(1,3200)],[(0,4600),(1,4500)]],rough=.55,breath=.12,seed=seed),[(0,0),(.05,1),(.7,.9),(1,0)])
def purr(d,f=26.): t=T(d); e=(.5+.5*np.sin(2*np.pi*f*t))**3; return norm(bp(nse(d),90,900)*e)*(.75+.25*np.sin(2*np.pi*1.1*t))
def woo(d,a=520,b=760): t=T(d); f=np.interp(t/d,[0,.4,1],[a,b,a*.86])*(1+.018*np.sin(2*np.pi*5.6*t)); ph=2*np.pi*np.cumsum(f)/SR; return shape(np.sin(ph)+.22*np.sin(2*ph)+.10*np.sin(3*ph),[(0,0),(.2,1),(.75,.8),(1,0)])
def slidew(a,b,d): t=T(d); f=a*(b/a)**(t/d)*(1+.01*np.sin(2*np.pi*7*t)); ph=2*np.pi*np.cumsum(f)/SR; return fade(np.sin(ph)+.12*np.sin(2*ph)+.05*bp(nse(d),1500,5000),.01,.03)
def geiger(): return bp(nse(.012),1800,9000)*np.exp(-T(.012)*420)
def heart(): return norm(np.concatenate([thud(.2,54,.05)[:int(.13*SR)],thud(.25,48,.05)*.8]))
def rattle(f0,f1,amp=.3,rate=11.):
    f=f0
    while f<f1: add(f,card(.09,600+900*R.random(),70),amp*(.5+.6*R.random()),R.random()*.8-.4,.10); f+=30./rate*(.6+.8*R.random())
def hum(f0,f1,base=110,g=.10,rise=True):
    d=(f1-f0)/30.; t=T(d); u=t/d; o=sum(np.sin(2*np.pi*base*k*t+R.random()*6)*a*(1+.4*np.sin(2*np.pi*(.7+k*.31)*t)) for k,a in ((1,1),(1.5,.6),(2,.7),(2.52,.35),(3,.35),(4,.2))); o=norm(o)*(u**1.5 if rise else 1-u*.3); add(f0,fade(o,.05,.06),g,0,.5)
# ================================================================== events
rattle(0,19,.42,14); add(4.8,thud(.32,84),.62,0,.12); add(12.8,thud(.32,80),.62,0,.12); hum(0,20,98,.10); add(9,whoosh(.42,300,4200,.92),.34,0,.2)
add(20,thud(.5,62,.9),.8,0,.2); add(20,card(.25,1400,16),.55,0,.25); add(20,shimmer(1.6,1800,8000,70),.20,0,.6); hum(20,86,146,.075,False)
add(23,pop(300,760),.40,-.4,.2); add(27,pop(420,1250),.36,.4,.6); add(27,bell(2350,.7),.10,.45,.8); add(31,whoosh(.34,300,1800,.5),.22); add(40,mew(1.0,.30),.36,-.3,.18); add(52,woo(.42,700,980),.17,.45,.8)
add(77,whoosh(.26,1800,400,.3),.30); add(84,whoosh(.12,500,3000,.8),.25); add(87,thud(.55,60,1.1),.95,0,.22); add(87,card(.22,1200,18),.5,0,.2)
add(90,shimmer(1.0,2400,9500,46,True),.17,0,.7); add(92,mew(1.18,.24),.34,-.35,.15); [add(97+i*1.8,card(.05,2200,90),.10,-.3,.05) for i in range(4)]
add(104,slidew(480,1500,.27),.20,-.15,.2); add(112,slidew(1500,520,.14),.16,0,.2); add(116,thud(.42,70,1.0),.80,0,.18); add(116,card(.3,800,14),.45,0,.15); [add(118+i*2.2,card(.07,900,60),.20-.03*i,.2*(-1)**i,.1) for i in range(5)]
add(123,pop(420,1300,.09),.34,0,.15); add(125,purr(.40),.30,0,.05); add(126,mew(1.3,.22),.26,.05,.15)
add(135,whoosh(.35,2200,500,.25),.16)
f=158.
while f<221: u=(f-158)/63.; add(f,geiger(),.16+.12*u,.3*R.random()-.1,.10); f+=30./(3+26*u**2)*(.3+1.4*R.random())
add(163,whoosh(.45,300,1500,.6),.14); add(222,pop(600,2600,.12),.65,-.15,.3); add(222,bell(1760,1.6),.34,-.15,.7); add(222,boom(.7,70),.40); add(222,sweep(3800,900,.17)*np.exp(-T(.17)*9),.20,.1,.4)
f=226.
while f<242: add(f,geiger(),.30,.3,.08); f+=.42+.8*R.random()
for i in range(5): t=T(.10); add(229+i*4,fade(np.sign(np.sin(2*np.pi*(760 if i%2==0 else 610)*t))*.5+np.sin(2*np.pi*(760 if i%2==0 else 610)*t),.004,.02),.085,.4,.12)
add(243,card(.06,2600,80),.50,.2,.1); add(243,bell(420,.25,((1,1),(2.3,.6)),22),.22,.2,.1); add(243,whoosh(.25,260,2400,.94),.42,.1,.1)
add(250,glass(1.5,64),.72,0,.35); add(250,thud(.6,56,.7),.95,0,.2); add(250,boom(2.0,40),.62); t=T(1.0); add(250,np.sin(2*np.pi*np.cumsum(230*np.exp(-t*2.6)+34)/SR)*np.exp(-t*1.7),.34,0,.3)
g=glass(3.2,90,700,3400); add(252,shape(np.interp(np.arange(int(1.5*SR))*.62,np.arange(len(g)),g),[(0,.0),(.08,1),(1,0)]),.26,0,.6)
d=1.55; h=bp(nse(d),1500,8000)+.6*bp(nse(d),300,1200); add(254,shape(norm(h),[(0,0),(.3,.7),(.55,1),(1,0)]),.22,0,.35); [add(x,heart(),.46,0,.05) for x in (262,273,284)]
add(289,whoosh(.5,2600,350,.12),.30,0,.4); add(292,shimmer(1.1,1500,6000,40),.16,.1,.8); add(294,woo(.52,470,700),.20,.05,.9); add(304,woo(.34,640,520),.15,.1,.8)
d=.36; x=nse(d); t=T(d); rw=norm(bp(x,600,5000)*(.5+.5*np.sin(2*np.pi*np.cumsum(18+90*t/d)/SR))+.7*sweep(300,2600,d)*np.sign(np.sin(2*np.pi*31*t))); add(314.5,fade(rw,.005,.03),.34,0,.05); add(325,card(.05,2400,90),.3)
add(326,yawn(.95),.40,.05,.14); add(342,pop(500,1200,.06),.18,.1,.2)
for f,p in ((360,-.4),(364,.4),(370,0),(374,0)): add(f-3,whoosh(.12,400,2200,.85),.18,p); add(f,thud(.4,82-(f-360)*1.3,1.0),.60+(f==374)*.3,p*.6,.16); add(f,card(.16,1100,24),.36,p,.12)
add(350,mew(1.05,.26),.24,.2,.15); add(376,card(.03,3800,150),.42,.3,.1); hum(376,391,98,.20); rattle(379,390,.30,13); add(379,whoosh(.42,200,3600,.93),.52,0,.2)
hum(390,508,73.4,.13)
for i,f in enumerate((404,444,470,490,508)): add(f-5,whoosh(.18,500,3000,.93),.20+.03*i,0,.2); add(f,boom(1.1,58-3*i),.46+.09*i); add(f,shimmer(.7,1700+300*i,7000,34),.16+.02*i,.35,.8); add(f,bell(740,.8),.14,-.35,.5); add(f,bell(698,.9),.14,.35,.8)
add(390,whoosh(.5,2600,240,.10),.30,0,.3)
f=409.
while f<440: add(f,geiger(),.14,0,.2); f+=1.2+2.4*R.random()
add(470,whoosh(.22,300,1800,.5),.26); add(490,glass(.8,30),.30,.2,.5); add(508,mew(.92,.4),.30,-.35,.2); add(508,woo(.6,560,820),.18,.4,.9)
add(545,slidew(420,1150,.33),.13,-.4,.2); add(545,slidew(430,1010,.35),.13,.4,.6); add(556,card(.02,4000,200),.18); [add(x,pop(700,900,.035),.16,p,.2) for x,p in ((560,-.4),(562.5,.4),(565,-.4))]
d=.24; t=T(d); sc=norm(bp(nse(d),500,4200)*np.abs(np.sin(2*np.pi*9*t))+.8*np.sin(2*np.pi*np.cumsum(500+900*np.sin(2*np.pi*8.5*t))/SR)*.6); add(566,fade(sc,.003,.02),.30,0,.05)
add(573.5,scream(1.0,.52,3),.52,-.45,.15); add(573.8,scream(1.12,.56,9),.34,.45,.9); add(573.5,card(.2,1500,20),.3)
ph=0; 
_a={'math':__import__('math')}; exec(open('acting.py').read(),_a)
for k in range(1,5): 
    # a whoosh for each half turn of the chase
    lo,hi=0.,1.
    for _ in range(30):
        m=(lo+hi)/2; lo,hi=(m,hi) if 2*_a['chase'](m)<k/2. else (lo,m)
    lo=min(lo,.97)
    add(586+88*lo-2,whoosh(.20,350,2200+900*np.sin(lo*np.pi),.5),.24+.10*np.sin(lo*np.pi),(-1)**k*.7,.2)
[add(x,mew(p,.2),.24,-.45,.2) for x,p in ((637,1.25),(646,1.4),(655,1.3))]; [add(x,woo(.22,760,1040),.15,.45,.7) for x in (641.5,650.5)]
add(664,whoosh(.7,2600,300,.08),.26,0,.4); [add(x,heart(),.44,0,.05) for x in (686,698)]; hum(690,709,293.7,.05)
add(701,whoosh(.28,400,5000,.96),.34,0,.3); add(709,boom(2.0,44),.85); add(709,shimmer(1.6,1500,9500,110),.34,0,.8); add(709,bell(1174,2.0),.24,0,.8); add(709,whoosh(.42,5200,700,.05),.40,0,.5)
OP=((720,1),(758,0),(782,0),(798,1),(809,1),(816,0),(821,1)); 
for i,(f,al) in enumerate(OP):
    nx=(OP+((825,0),))[i+1][0]; add(f,card(.18,1300,22),.42,0,.2); add(f,thud(.3,74,.6),.55); add(f,whoosh(.2,500,3200,.3),.24); add(f+1,pop(420,1300),.24)
    if nx-f>14: add(f+3,(mew(1.12,.32) if al else woo(.45,560,860)),.34 if al else .22,-.1 if al else .1,.15 if al else .9)
    if i<3: add(nx-2,thud(.25,84,.8),.40)
add(799,yawn(.36),.22)
for j in range(18): add(825+j*7.5,card(.03,3000,140),.10,(-1)**j*.5,.1)
[add(x,mew(p,.2),.20,-.2,.15) for x,p in ((846,1.2),(906,1.3))]; [add(x,woo(.3,760,980),.12,.3,.8) for x in (853,913)]
add(843,shimmer(.8,2400,8000,30,True),.14,0,.6)
add(964,thud(.7,52,1.2),1.0,0,.35); add(964,card(.25,1000,14),.5,0,.25); add(966,whoosh(1.0,180,900,.5),.34,0,.3); hum(964,1026,55,.16)
d=.75; t=T(d); cr=norm(bp(nse(d),300,2600)*(np.sin(2*np.pi*np.cumsum(38+60*(t/d)**2)/SR)>.55)); add(978,fade(cr,.05,.1),.26,0,.7); add(982,boom(2.2,36),.85,0,.3); add(982,card(.5,500,7),.5,0,.6); add(990,purr(1.05,17),.42,0,.5); [add(x,heart(),.30,0,.2) for x in (994,1008)]
add(1004,pop(260,180,.09),.16,0,.4); add(1021,whoosh(.2,400,1500,.8),.3,0,.4); add(1027,thud(.8,46,1.1),1.0,0,.5); add(1028,whoosh(.62,240,4200,.55),.60,0,.25); add(1038,pop(180,520,.16),.34,0,.3)
rattle(1046,1080,.38,13); [add(x,thud(.3,82),.52+.02*i,0,.12) for i,x in enumerate((1060.8,1068.8,1076.8))]; hum(1050,1080,98,.10)
# ---- room
n=int(1.9*SR); t=np.arange(n)/SR; ir=np.stack([lp(R.normal(size=n)*np.exp(-t*3.4),6800) for _ in (0,1)],-1); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); out=dry+rv*.9
# tails past the end wrap to the start so the loop has no hole
out[:len(out)-L]+=out[L:]*1.0; out=out[:L]
import soundfile as sf; sf.write('out/sfx.wav',out,SR,subtype='FLOAT'); print('sfx',out.shape,'peak',np.abs(out).max().round(2),'rms',np.sqrt((out**2).mean()).round(3))
