# sound for the tuna thief: sneaky pizzicato + cartoon effects, all made here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=640'); exec(s)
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
_add=add
def add(f,*k,**w): return _add(f+64 if f>=208 else f,*k,**w)
rattle(0,11,.55,1.); add(3,whoosh(.27,500,2600,.85),.55,.3,.1); add(11,thud(.5,64,1.2),1.,0,.2); add(11,splat(.35),.9,0,.15); add(11,crunch(),.5,0,.1)
[add(14+i*2.6,splat(.10,1500),.16*.95**i,R.random()*1.4-.7,.12) for i in range(11)]; add(22,heart(),.55,0,.15); add(33,heart(),.62,0,.15); add(34,whoosh(.36,200,1200,.9),.35,0,.15)
add(47,thud(.8,46,1.5),1.2,0,.3); add(47,splat(.5,700),1.,0,.2); add(48,crunch(),.75,-.3,.1); add(50,crunch(),.75,.3,.1); add(53,thud(.4,80,.8),.7,0,.2); [add(47+i*1.1,squish(.2),.5,(-1)**i*.4,.12) for i in range(6)]
for i,c in enumerate((58,78,98)): add(c,gl2(.62),.85,0,.15); add(c+2,squish(.34),.55,0,.12); add(c+3,fade(bp(nse(.5),1800,6500)*np.exp(-T(.5)*4),.02,.1),.30,0,.15); add(c,thud(.22,95,.6),.5,0,.1)
add(62,fade(fizz(2.2,90),.3,.1),.24,0,.1); add(124,squish(.5),.9,0,.15); add(127,pop(180,900,.16),.8,-.3,.2); add(129,pop(200,1000,.16),.8,.3,.2); add(125,whoosh(.4,300,2400,.8),.5,0,.15)
d_=2.6; t_=T(d_); add(127,fade(bp(nse(d_),350,2600)*(.72+.28*np.sin(2*np.pi*30*.62/6.283*t_))*np.exp(-t_*.9),.03,.3),.42,0,.12); [add(130+i*2.1,splat(.12,1100+500*R.random()),.17,R.random()*1.6-.8,.12) for i in range(34)]
add(140,fade(fizz(5.2,170)*np.linspace(.5,1,int(5.2*SR)),.3,.2),.34,0,.1); [add(f_,burp(.3),.12,R.random()-.5,.15) for f_ in (165,188,214)]
add(236,thud(1.,40,1.3),.95,0,.3); add(237,fade(bp(nse(1.),90,700)*np.exp(-T(1.)*3),.02,.2),.6,0,.2); [add(238+i*1.6,squish(.22),.4,R.random()-.5,.15) for i in range(9)]
add(300,bell(1046,.9),.30,0,.5); add(300,bell(1568,.9),.22,0,.5); add(298,whoosh(.6,400,4200,.85),.35,0,.3)
f=306.; i=0
while f<366: add(f,bell([1174,1318,1568,1760,2093,2349][int(R.random()*6)],.18),.10,R.random()*1.6-.8,.3); add(f,pop(900,2600,.03),.14,R.random()*1.4-.7,.2); f+=max(.9,2.6-.03*(f-306)); i+=1
[add(379+i*.8,card(.05,900+60*i,70),.16,R.random()*1.6-.8,.25) for i in range(28)]
[add(384+i*5,gl2(.9+.05*(i%4)),.24,R.random()-.5,.15) for i in range(12)]
for i in range(96): f=386+i*.80; add(f,pop(420+7*i,900+13*i,.035),.17,R.random()*1.6-.8,.18)
[add(440+i*1.8,pop(700+22*i,1500+40*i,.04),.24,.7*(-1)**i*(1-i/28.),.2) for i in range(28)]
add(492,bell(2093,1.2),.45,0,.5); add(492,bell(1568,1.2),.35,0,.5); add(492,pop(900,3000,.06),.6,0,.3); add(504,whoosh(.3,300,1800,.85),.35,0,.15)
rattle(510,576,.12,.55); add=_add; add(538,bell(2637,.7),.22,-.2,.5)
[add(a,fade(bp(nse(.34),3500,9000)*np.sin(np.pi*np.linspace(0,1,int(.34*SR))),.02,.05),.22,.4,.1) for a in (511,552)]
# the leg from outside: stretching skin, a pulse that hurts, blisters
def stretch(d,f0,f1): t_=T(d); u=t_/d; r=np.interp(u,[0,1],[f0,f1])*(1+.18*np.sin(2*np.pi*3.1*t_)); ph=np.cumsum(r)/SR; x=np.sign(np.sin(2*np.pi*ph))*np.exp(-(ph%1)*6); return norm(bp(x,260,1900)+.5*bp(nse(d),300,1200)*np.abs(x))
_add(208,whoosh(.3,300,1500,.8),.35,0,.2); _add(209,fade(stretch(2.05,11,34),.05,.05),.34,.1,.15); _add(209,fade(slidew(70,190,2.05),.05,.05),.30,0,.2)
for k,f in enumerate((208,221,234,247,260)): _add(f,heart(),.55+.10*k,0,.2); _add(f,thud(.32,58,.9),.45+.10*k,0,.2)
for k in range(11): _add(208+63*(.40+.045*k),pop(240+30*(k%4),760+60*k,.07),.42,.6*(-1)**k*.6,.2); _add(209+63*(.40+.045*k),squish(.14),.22,.3*(-1)**k,.1)
_add(271,whoosh(.25,1500,300,.7),.35,0,.15); _add(272,thud(.4,70,1.),.6,0,.2)
_add(275,fade(fizz(1.4,170),.1,.2),.30,0,.1)
# 112.5 bpm: 16 frames a beat, 40 beats
R_=['D2','D2','Eb2','D2','C2','D2','F#2','Eb2']
for B in range(40):
    f=B*16.; b=B if B<13 else max(13,B-4); dark=3<=b<19; heal=b>=24 and b<31; q=.75 if heal else 1.
    if 11<f<20: continue
    n('bass',R_[(b//2)%8] if b%2==0 else N[R_[(b//2)%8]]+12,f,8,84*q); dr(36,f,86*q) if b%2==0 else dr(39 if dark else 37,f,58*q); [dr(42,f+j*4,(50,28,40,28)[j]) for j in range(4)]
    if b%4==3: dr(41,f+8,62); dr(45,f+12,58)
    if not heal: n('pizz',N['D4']+[0,1,4,1,0,-2,1,0][b%8],f,4,64*q); n('pizz',N['D4']+[4,5,7,5,4,1,5,4][b%8],f+8,4,54*q)
    if dark: n('trem',[N['D3']+(b-3)//4,N['A3']+(b-3)//4],f,16,40+2.4*(b-3))
    if heal: j=b-24; [n('harp',N['D4']+[0,7,14,16,19,16,14,7][(k+2*j)%8]+(2 if j>4 else 0),f+k*2,5,58+2*j) for k in range(8)]; n('strings',[[N['D3'],N['A3'],N['F#4']],[N['G3'],N['D4'],N['B4']]][(j//2)%2],f,16,46+3*j)
n('choir',['D4','F#4','A4','D5'],553,22,76); n('hit',['D3','Eb3','A3'],11,6,110); n('timp','D2',47,10,120); n('hit',['D2','G#2','D3','Eb3'],47,8,120); n('hit',['C#3','G3'],300,7,104); n('timp','D2',300,8,112); n('glock',['D6','A6'],556,8,80)
[n('trem',[N['D3']+q,N['G#3']+q],208+q*10.6,11,60+7*q) for q in range(6)]; n('tuba','D2',208,14,86); n('tuba','C#2',240,30,92)
render([i for i in ev],'out/mus.wav'); mus,_=sf.read('out/mus.wav'); M=np.zeros((L,2)); q=min(L,len(mus)); M[:q]=mus[:q]; M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(6):
    y=np.tanh(x*g/.84)*.84; sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/mix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
