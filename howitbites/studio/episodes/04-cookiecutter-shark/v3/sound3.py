# cookiecutter shark, no narration: big effects. real CC0 recordings (ESC-50, CC0 clips only) layered on the synthesised ones
import re,subprocess,sys
src=open('sound.py').read(); a=src.index('\nn_=int(1.*SR)'); exec(src[:a])          # old effects -> dry/wet, music -> M
from scipy.signal import resample_poly
from fractions import Fraction
D0,W0=dry.copy(),wet.copy(); dry[:]=0; wet[:]=0
W_='/tmp/esc/w/'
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
# --- under water bed (only in the water shots)
sea=smp('5-208810-A-11',1.0,4.9,.55,60,900,1.2,.2,.4)
for f0,f1,g in ((0,34,.16),(158,194,.14),(338,454,.13),(662,720,.16)): n__=int((f1-f0)*FR); add(f0,fade(np.resize(sea,n__),.10,.12),g,0,.05)
# --- kiss, seal, suck
big(6,smooch(.30),1.15,-.1,.15); hit(12,.75,70,260,.3); big(12,smp('1-87565-A-29',.76,1.02,1.5,150,6000),.75,0,.15)
add(33,whoosh(.16,600,3800,.9),.6,0,.1); hit(37,1.1,54,170,.45); big(37,smp('2-122763-A-29',.08,.42,.95,90,5000,3.),1.0,0,.12)
add(41,ev_(smp('2-122763-B-29',1.45,2.4,.80,120,4200,2.6),[(0,.4),(.5,1),(1,.8)]),.95,-.15,.1); add(44,ev_(smp('1-51805-A-33',2.2,3.35,.62,140,3200,2.),[(0,.3),(.7,1),(1,.2)]),.45,.2,.12)
# --- teeth go in
add(82,whoosh(.23,900,6200,.93),.85,-.3,.1); hit(89,1.25,50,210,.5,-.1); snap(89,.95,-.2); big(89,smp('2-144031-A-34',.28,.62,.55,200,9000,3.),.75,-.2,.15); big(89.6,crack(1.1),1.0,-.2,.15); add(91,smp('1-87565-A-29',2.0,2.26,.8,120,3500),.6,0,.1)
# --- the saw: real hand saw, stroke after stroke, faster and faster
st=[(.10,.40),(.60,.90),(1.0,1.30),(1.6,1.95),(2.1,2.4)]; f=104.
for i in range(12):
    u=i/11.; a_,b_=st[i%5]; r_=.92+.40*u; x=smp('1-9886-A-49',a_,b_,r_,180,7500,2.6,.006,.05); add(f,x,1.0+.45*u,(-1)**i*.22+.1,.10); add(f+1,splat(.16,800),.34+.2*u,.15,.08); f+=6.6-3.4*u
# --- the whole shark spins: saw plus engine
eng=smp('2-68391-A-41',2.7,4.3,1.25,140,9000,2.2,.05,.06); add(161,ev_(eng[:int(1.06*SR)],[(0,.2),(.2,.8),(.8,1),(1,.5)]),.62,0,.10)
f=162.
while f<191: add(f,smp('1-9887-A-49',.20,.42,1.45,250,12000,2.5,.004,.03),.72,.3*np.sin(f*1.3),.08); f+=3.1
[add(162+4.3*i,whoosh(.17,500,3600,.55),.60,(-1)**i*.75,.08) for i in range(7)]
# --- nerve: pulled, then SNAP and sparks
add(192,ev_(smp('1-51805-A-33',.85,1.45,1.25,250,7000,2.6),[(0,.15),(.8,.9),(1,1)]),.75,.1,.12); hit(208,1.7,60,260,.45); snap(208,1.9); snap(208.7,.8,.3)
[big(208.6+1.7*i,zapz(.11),.80*.90**i,(-1)**i*.55,.15) for i in range(9)]; big(209,norm(np.sin(2*np.pi*np.cumsum(392*(1+.7*np.exp(-T(.9)*16)))/SR)*np.exp(-T(.9)*4.5)),.42,.1,.35)
# --- vein: rubber, then it bursts
add(225,ev_(smp('1-51805-B-33',.5,1.2,.72,130,4500,2.4),[(0,.2),(.85,1),(1,.9)]),.75,0,.1); hit(240,1.9,46,160,.6); snap(240,.7); big(240,smp('3-164592-A-15',0,.38,.85,120,12000,3.2),1.10,0,.2); add(241,ev_(smp('2-74977-A-18',1.7,2.7,1.15,150,9000,2.),[(0,1),(.25,.75),(1,0)]),.70,0,.12)
# --- muscle: engine + saw + fibres going one after the other, louder and louder
eng2=smp('2-68391-A-41',2.75,4.35,1.05,120,9500,2.6,.02,.01); add(255,ev_(eng2[:int(1.28*SR)],[(0,.7),(.5,1.1),(1,1.7)]),1.35,0,.06)
f=256.
while f<292: u=(f-256)/36.; add(f,smp('1-9887-A-49',.20,.42,1.15+.35*u,220,12000,2.8,.003,.03),1.25+.9*u,.35*np.sin(f),.06); f+=3.4-1.2*u
[add(257+2.2*i,rip(.13),1.1+.05*i,R.random()*1.2-.6,.08) for i in range(16)]; [snap(259+3.1*i,.42+.03*i,R.random()-.5) for i in range(11)]
add(284,fade(sweep(200,2100,.36,1.8),.01,.003),.42,0,.05)
# --- two frames of nothing, then POP
gate=(293.4,296.)
hit(296,2.6,42,150,.9,0,.35); hit(296.25,1.7,60,320,.5,0,.3); snap(296,1.3); big(296,cork(),2.0,0,.3); big(296,smp('3-147342-A-34',0,.30,.62,150,12000,3.2),1.0,0,.25); big(296,ev_(smp('5-156999-A-19',1.12,2.7,.85,45,2600,3.),[(0,1),(.25,.8),(1,0)]),.95,0,.25); big(297,smp('3-164592-A-15',0,.38,.62,100,9000,3.2),1.05,.1,.2)
[add(300+2.1*i,bubble(.45+.7*R.random()),.42,R.random()*1.4-.7,.2) for i in range(18)]; [big(q,heart(),1.1,0,.18) for q in (312,328,346,362)]; [hit(q,.55,56,170,.28) for q in (312,328,346,362,458,474)]
# --- the hat
add(370,whoosh(.42,300,3000,.95),.7,0,.15); add(371,fade(slidew(1700,420,.40),.01,.02),.34,0,.15); hit(383,1.25,66,200,.4); big(383,smp('3-164592-A-15',0,.25,1.15,200,9000,3.),.75,0,.12); big(384,boing(200,.6),.60,0,.15); add(388,shimmer(.8,2200,8000,30,True),.30,0,.5)
add(397,whoosh(.45,300,2000,.75),.60,.6,.15); add(408,squeak(.95),.42,.5,.15); [add(q,card(.04,2400,150),.75,p,.1) for q,p in ((422,-.3),(423,.4))]; big(424,bell(1318,.9,((1,1),(2.3,.5)),6),.5,0,.4); big(429,smooch(.30),1.1,.4,.15); hit(434,.5,80,300,.25,.3)
# --- the hole floods: real water
fl=smp('1-51170-A-18',.55,2.1,1.1,110,9000,2.); add(451,ev_(fl[:int(1.28*SR)],[(0,.3),(.15,1),(.7,.9),(1,.35)]),1.35,0,.12); add(455,smp('2-122763-B-29',1.4,2.4,1.1,120,3500,2.4),.60,-.3,.12); [big(q,heart(),.9,0,.18) for q in (458,474)]
# --- platelets click in, threads zip across
[add(490+34*(i/30.)**.85,pop(300+16*i,760+34*i,.06),.95,R.random()*1.5-.75,.12) for i in range(30)]; [add(491+34*(i/14.)**.85,smp('1-87565-A-29',.78,.96,1.4+.05*i,200,5000),.42,R.random()-.5,.08) for i in range(14)]
[add(521+1.7*i,whoosh(.09,1500,7000,.7),.42,(-1)**i*.6,.1) for i in range(13)]; hit(544,1.1,80,240,.35); big(544,boing(150,.45),.6,0,.12)
# --- swelling: every heartbeat pumps it bigger
hit(550,.8,60,180,.35); add(551,ev_(smp('1-51805-B-33',.5,1.4,.60,110,3500,2.6),[(0,.4),(.6,1),(1,.7)]),.72,0,.12); [(big(552+8.4*i,heart(),1.35+.08*i,0,.18),hit(552+8.4*i,.75+.10*i,56,150+14*i,.3)) for i in range(4)]
# --- growing back
[add(589+1.6*i,pop(320+30*i,900+70*i,.06),.85,R.random()*1.3-.65,.12) for i in range(17)]; [add(592+4.2*i,smp('1-87565-A-29',.78,1.0,1.1+.06*i,180,5000),.40,(-1)**i*.4,.08) for i in range(7)]
[add(614+3*i,bell(523*2**([0,2,4,5,7,9,11,12,14,16,17,19][i]/12.),.4),.30,0,.35) for i in range(12)]; add(646,whoosh(.45,500,5200,.9),.55,0,.2); hit(659,.8,90,330,.3); big(659,bell(2093,1.),.55,.1,.5); add(660,shimmer(.6,2600,9000,26,True),.26,0,.5)
# --- splash, back in the water, here comes the brother
hit(664,1.5,52,170,.5); big(664,smp('3-164592-A-15',0,.38,.75,110,11000,3.),1.7,0,.2); [add(670+2.1*i,bubble(.4+.8*R.random()),.36,R.random()*1.4-.7,.2) for i in range(16)]; add(690,whoosh(.6,300,2200,.8),.42,-.6,.15); add(698,giggle(.75),.34,-.6,.2); add(711,squeak(1.15),.34,-.4,.15)
# ================= mix
def rvb(o_,w_):
    n_=int(1.*SR); t=np.arange(n_)/SR; q=np.random.default_rng(5); ir=np.stack([lp(q.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(w_[:,c],ir[:,c])[:len(w_)] for c in (0,1)],-1); o=o_+rv*.8; o[:len(o)-L]+=o[L:]; return o[:L]
old,bed,imp=rvb(D0,W0)*.26,rvb(dry,wet)*.36,rvb(Id,Iw)*.80
def envl(x,look,rel):
    e=np.abs(x).max(1); h=int(.004*SR); q=e[:len(e)//h*h].reshape(-1,h).max(1); n=int(look/.004); q=np.array([q[a:a+n+1].max() for a in range(len(q))]); o=np.zeros_like(q); v=0.; c=np.exp(-.004/rel)
    for a in range(len(q)): v=max(q[a],v*c); o[a]=v
    return np.interp(np.arange(len(e)),np.arange(len(o))*h+h/2,o)
t=np.arange(L)/FR; g=np.ones(L); g[(t>gate[0])&(t<gate[1])]=0; g=np.convolve(g,np.ones(240)/240,'same'); g[t>=gate[1]]=1
eb=envl(imp,.07,.10); low=old+bed; low=np.tanh(low*1.6)/1.6*1.15; low=low/(1+3.0*np.clip(eb-.10,0,1))[:,None]; imp=np.tanh(imp*1.15)/1.15
fx=(low+imp)*g[:,None]; e=envl(fx,.02,.16)
mus_=M*(.60/(1+1.5*e))[:,None]*g[:,None]*np.interp(t,[0,28,34,286,300,340,372,452,552,588,664,720],[1.4,1.4,1.1,1.0,.9,1.15,1.3,1.1,1.1,1.3,1.5,1.5])[:,None]
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1]),float(re.findall(r'LRA:\s+(-?[\d.]+) LU',r)[-1])
x=fx+mus_; G_=1.
def limit(x,c):                                                   # look-ahead limiter on the 4x oversampled peak, so nothing clips after AAC either
    up=np.abs(resample_poly(x,4,1,axis=0)).max(1)[:4*len(x)].reshape(-1,4).max(1); g=np.minimum(1,c/np.maximum(up,1e-6)); n=int(.003*SR)
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    g=minimum_filter1d(g,2*n+1); g=uniform_filter1d(g,n); return x*g[:,None]
for _ in range(10):
    y=limit(np.tanh(x*G_/1.3)*1.3,.72); sf.write('out/big.wav',y,SR,subtype='PCM_16'); I,p,lra=meas('out/big.wav')
    if abs(I+13.2)<.2: break
    G_*=10**((-13.2-I)/20)
print('LUFS',I,'peak',p,'LRA',lra,'gain',round(G_,2))
np.savez('/tmp/s2/stems.npz',fx=fx.astype(np.float32),mu=mus_.astype(np.float32),y=y.astype(np.float32))
