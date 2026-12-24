import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; N=int(30*SR); rng=np.random.default_rng(7)
mus=np.zeros((N,2)); fx=np.zeros((N,2))
def flt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def put(b,s,t,g=1.,pan=0.):
    i=int(t*SR); n=len(s); idx=(i+np.arange(n))%N   # wraps, so the loop is seamless
    np.add.at(b,(idx,0),s*g*np.sqrt((1-pan)/2)*1.2); np.add.at(b,(idx,1),s*g*np.sqrt((1+pan)/2)*1.2)
def T(d): return np.arange(int(d*SR))/SR
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def pulse(f,t,w=.25): 
    p=(f*t)%1; return np.where(p<w,1.,-1.)+(1-2*w)
def tri(f,t): return 4*np.abs((f*t)%1-.5)-1
def mid(n): return 440*2**((n-69)/12)
# ---------- music: 120 bpm, 15 bars, original
CH={'Am':(57,60,64),'F':(53,57,60),'C':(55,60,64),'G':(55,59,62),'E':(56,59,64),'Dm':(57,62,65)}
BARS=['Am','Am','F','G','Am','C','F','E','Am','F','C','G','F','G','Am']
LV=[.6,.8,1,1,1,1,.75,.75,1,.9,.9,1,1,1,.7]
for b,(c,l) in enumerate(zip(BARS,LV)):
    t0=b*2.; r=CH[c]; root=min(r)-12 if c!='C' else 48
    for s in range(8):       # bass
        t=T(.23); f=mid(root-12+(12 if s in(3,6) else 0)); x=flt(tri(f,t)+.35*pulse(f,t,.5),900)*env(t,.004,.12); put(mus,x,t0+s*.25,.30*l)
    ar=[r[0],r[1],r[2],r[1]+12,r[2],r[0]+12,r[2],r[1]]*2
    for s,n in enumerate(ar):
        t=T(.2); f=mid(n+12); x=pulse(f,t,.25 if b%2 else .125)*env(t,.002,.055); put(mus,flt(x,5200),t0+s*.125,.055*l,.45*np.sin(s*1.7))
    t=T(2.1); pad=sum(np.sin(2*np.pi*mid(n)*t*(1+d))for n in r for d in(-.002,.002)); put(mus,pad*np.minimum(1,t/.25)*np.minimum(1,(2.1-t)/.35),t0,.022)
    for q in range(4):
        t=T(.28); k=np.sin(2*np.pi*(46*t+16*(1-np.exp(-t*32))/1.))*np.exp(-t/.10); put(mus,k,t0+q*.5,.50*l)
        if q%2: t=T(.18); put(mus,flt(rng.normal(size=len(t)),(900,7000),'band')*np.exp(-t/.05),t0+q*.5,.16*l)
        t=T(.06); put(mus,flt(rng.normal(size=len(t)),7500,'high')*np.exp(-t/.014),t0+q*.5+.25,.13*l,.3)
MEL=[(16,76,.5),(16.5,79,.5),(17,81,1),(18,77,.5),(18.5,76,.5),(22,72,.5),(22.5,76,.5),(23,79,1),(24,81,.5),(24.5,79,.5),(25,77,.5),(25.5,76,.5),(26,74,.5),(26.5,79,.5),(27,83,.25),(27.25,84,.25),(27.5,88,.9),(0,69,.25),(.25,72,.25),(.5,76,.8)]
for t0,n,d in MEL:
    t=T(d+.15); f=mid(n)*(1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.2)); ph=np.cumsum(f)/SR; x=np.where(ph%1<.5,1.,-1.)*np.minimum(1,t/.006)*np.exp(-t/(d*.9)); put(mus,flt(x,3600),t0,.075)
# ---------- effects
def noise(d): return rng.normal(size=int(d*SR))
def whoosh(t0,d,g=.5,lo=300,hi=4000,up=True):
    x=noise(d); n=len(x); u=np.arange(n)/n; a=flt(x,(lo,hi),'band'); b=flt(x,(lo*.5,hi*.35),'band'); m=u if up else 1-u; put(fx,(a*m+b*(1-m))*np.sin(np.pi*u)**1.5,t0,g)
def boom(t0,g=1.,f=42,d=.55): t=T(d*4); put(fx,(np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*20))/2))*np.exp(-t/d)+.5*flt(noise(d*4),260)*np.exp(-t/(d*.6))),t0,g)
def clack(t0,g=.6,f=900): t=T(.25); put(fx,(np.sin(2*np.pi*f*t)*np.exp(-t/.02)+.6*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.05)+.8*noise(.25)*np.exp(-t/.006)),t0,g)
def bell(t0,f,g=.15,d=.6,pan=0): t=T(d*4); put(fx,(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.12)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.05))*np.exp(-t/d),t0,g,pan)
def tick(t0,f=1800,g=.16,pan=0): t=T(.05); put(fx,pulse(f,t,.5)*np.exp(-t/.012),t0,g,pan)
def drill(t0,d,g=.16,f0=70,f1=120):
    t=T(d); f=f0+(f1-f0)*t/d; ph=np.cumsum(f)/SR; x=(2*(ph%1)-1)*(.6+.4*np.sin(2*np.pi*ph/3))+.5*flt(noise(d),(700,3200),'band')*(.5+.5*np.sign(np.sin(2*np.pi*ph/2))); put(fx,flt(x,3800)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08),t0,g)
drill(29.2,1.3,.20,60,150)                                   # drill bites into the planet across the loop point
t=T(1.25); put(fx,flt(noise(1.25),(2500,9000),'band')*(t/1.25)**2,29.25,.22)   # sizzle builds
boom(.5,1.0,38,.6); whoosh(.5,.8,.5,250,5000); clack(.5,.5,500); clack(.62,.35,700); clack(.74,.3,820)
for tc in (3.0,8.0,12.5,15.5,18.0,22.0): whoosh(tc-.35,.6,.62,400,6000); boom(tc,.42,55,.16)
for tc in (3.0,8.0,12.5,18.0,22.0): clack(tc+.18,.22,640)
for tl in (3.5,4.5,5.25,6.05,8.7,9.5,12.9,14.2,15.7,15.9,16.3,18.5,20.5,20.7,22.9,23.12,23.34,23.56): tick(tl,1500,.13); tick(tl+.06,2250,.13)
whoosh(3.1,.6,.3,300,2500,False); boom(3.72,.55,60,.14); drill(3.72,4.2,.15,75,130)
for k in range(38): tick(3.75+rng.random()*4.1,300+700*rng.random(),.07,rng.random()*1.4-.7)     # gravel
boom(6.5,1.15,34,.85); x=flt(noise(2.6),420)*np.exp(-T(2.6)/1.1); put(fx,x,6.5,1.0); x=flt(noise(2.4),(900,5000),'band')*np.exp(-T(2.4)/.9); put(fx,x,6.5,.16)
for k in range(26):
    d=.10; t=T(d); f=240+500*rng.random(); put(fx,np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t/.03),5.9+k*.24+rng.random()*.1,.09,rng.random()*1.2-.6)     # magma and mantle bubbles
x=flt(noise(4.6),150)*np.sin(np.pi*T(4.6)/4.6); put(fx,x,8.0,.9)
t=T(3.1); am=.55+.45*np.sin(2*np.pi*3.2*t); put(fx,(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*110.7*t)+.3*pulse(55,t,.5))*am*np.sin(np.pi*t/3.1)**.6,12.45,.20)   # turbine of liquid iron
t=T(1.1); put(fx,np.sin(2*np.pi*(220*t+420*t*t))*np.sin(np.pi*t/1.1),13.5,.10); 
for k,f in enumerate((880,1174.7,1318.5,1760)): bell(13.5+k*.12,f,.07,.5,(-.6,.6,-.3,.3)[k])
t=T(2.6); put(fx,(np.sin(2*np.pi*146.8*t)+np.sin(2*np.pi*147.9*t)+.5*np.sin(2*np.pi*220.4*t))*np.sin(np.pi*t/2.6)**.7,15.45,.09)
for k in range(30): bell(15.6+rng.random()*2.2,1800+2600*rng.random(),.028,.12,-.7+.5*rng.random())
for k in range(4):                                             # pressure hammers on the beat
    boom(18.25+.5*k,.75,50,.14); bell(18.25+.5*k,392*(1+.06*k),.20,.35); clack(18.25+.5*k,.32,420)
whoosh(20.05,.7,.45,250,3000); boom(20.62,.45,65,.2); bell(20.7,659.3,.10,.8); bell(20.82,987.8,.08,.9)
for i in range(3): whoosh(22.02+.07*i,.7,.26,300,4200); clack(22.75+.08*i,.24,760-90*i)
for k,f in enumerate((783.99,987.8,1174.7,1568)): bell(23.75+k*.07,f,.09,.5)
whoosh(24.3,2.4,.12,200,1600)
for i,(tc,f) in enumerate(((27.0,520),(27.25,430),(27.5,330))): clack(tc,.65+.2*i,f); boom(tc,.6+.3*i,52-6*i,.2+.12*i)
for k,f in enumerate((1318.5,1568,1975.5,2637)): bell(27.62+k*.06,f,.07,.7,(-.5,.5,-.2,.2)[k])
whoosh(28.35,.85,.25,300,2800,False)
# duck music under the big hits
du=np.ones(N); 
for tc,d in ((.5,.5),(6.5,1.0),(27.0,.2),(27.25,.2),(27.5,.6),(3.0,.25),(8.0,.25),(12.5,.25),(15.5,.25),(18.0,.25),(22.0,.25)):
    i=(int(tc*SR)+np.arange(int(d*SR)))%N; du[i]=np.minimum(du[i],.40+.60*np.linspace(0,1,len(i))**.7)
mix=mus*du[:,None]*.92+fx*.80
ir=rng.normal(size=(int(1.5*SR),2))*np.exp(-np.arange(int(1.5*SR))/(.33*SR))[:,None]; ir=np.stack([flt(ir[:,i],(250,4200),'band') for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
h=np.zeros((N,2)); h[:len(ir)]=ir; wet=np.fft.irfft(np.fft.rfft(fx,axis=0)*np.fft.rfft(h,axis=0),n=N,axis=0); mix+=.20*wet
mix=np.stack([flt(np.r_[mix[-SR:,i],mix[:,i]],28,'high')[SR:] for i in(0,1)],1)
mix=np.tanh(mix*1.25/np.percentile(np.abs(mix),99.7)*.72); 
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
pk=np.abs(resample_poly(np.r_[mix[-4096:],mix,mix[:4096]],4,1,axis=0)).max(1)[4*4096:4*4096+4*N].reshape(N,4).max(1)   # true-peak limiter, -1.5 dBTP
g=np.minimum(1,.82*mix.std()/mix.std()/np.maximum(maximum_filter1d(pk,441,mode='wrap'),1e-6)*.99); g=gaussian_filter1d(g,60,mode='wrap'); mix=mix*g[:,None]
wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16)); print('rms dB',20*np.log10(np.sqrt((mix**2).mean())))
