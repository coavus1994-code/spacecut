# How It Bites 2 sound: effects + music, all made here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=704'); exec(s)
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
# the film was re-timed: K = (old frame, frame on screen); he hangs on early (56), the bone is seen while he hangs, 584-632 the healed finger
K=[(0,0),(16,24),(21,29),(42,56),(48,58),(48.01,115),(55,120),(64,136),(86,168),(86.01,200),(112,232),(125,258),(143.9,296),(144,56),(178,120),(178.01,168),(193.9,200),(194,312),(208,328),(216,356),(224,378),(232,396),(240,411),(248,424),(255.25,440),(272,472),(334,520),(382,560),(431.9,584),(432,632),(512,704)]
def W(f): return float(np.interp(f,[k[0] for k in K],[k[1] for k in K]))
raw=add
def add(f,*a,**k): raw(W(f),*a,**k)
def D_(a,b): return (W(b)-W(a))/30.
# close-up while he hangs: the finger creaks like rubber, he stares, he squints
raw(168,fade(stretch(1.05,9,34),.04,.04),.55,0,.15); raw(168,fade(growl(1.05,46),.05,.05),.40,-.2,.2); [raw(q,heart(),.7,0,.2) for q in (170,184,196)]; raw(178,card(.08,900,60),.5,-.3,.2); raw(178,pop(300,900,.07),.35,.3,.15); raw(188,squeak(.6),.24,.3,.2)
raw(296,fade(growl(.55,60),.03,.04),.42,-.2,.15); raw(297,fade(stretch(.5,20,55),.02,.02),.5,0,.12); raw(300,whoosh(.22,400,1500,.5),.4,.4,.1); raw(312,boing(150,.6),.55,.1,.25)
# the wink
raw(675,bell(2637,.7),.42,-.2,.5); raw(674,pop(900,2600,.05),.4,-.2,.2)
# the healed finger: a clean bell, sparkles, happy squeaks as it wiggles
raw(584,bell(1568,1.3),.42,0,.5); raw(584,bell(2093,1.3),.34,.1,.5); raw(584,pop(700,2600,.06),.45,0,.3); raw(586,shimmer(1.3,2200,9000,50,True),.16,.3,.5); [raw(587+9*i,bell(2349*2**(i*2/12.),.5),.15,.5*(-1)**i,.5) for i in range(4)]; [raw(590+8*i,squeak(1.3+.12*i),.20,(-1)**i*.3,.15) for i in range(4)]
# ---- the tease and the snap (frame 16)
[add(q,bubble(.8+.5*R.random()),.17,R.random()*1.2-.6,.2) for q in (0,3,7,10,12)]; add(5,squish(.12),.35,.2,.1); add(5,pop(420,900,.06),.30,.2,.1); add(13,squish(.12),.35,.2,.1); add(13,pop(380,820,.06),.30,.2,.1); add(9,fade(growl(.24,70),.03,.04),.22,-.2,.15)
add(16,crack(1.2),1.25,0,.15); add(16,thud(.6,52,1.5),1.3,0,.25); add(17,splat(.4),1.,.1,.15); add(16,whoosh(.2,700,3400,.5),.5,-.2,.1); add(18,ouch(.42,470),.50,.25,.2)
[add(19+i*2.4,splat(.10,1500),.18*.95**i,R.random()*1.4-.7,.12) for i in range(12)]; [add(20+i*4.2,squish(.18),.34*.92**i,(-1)**i*.5,.12) for i in range(7)]; add(18,fade(bp(nse(1.),500,3500)*np.exp(-T(1.)*3.2),.01,.1),.45,-.3,.2); add(20,growl(.85,58),.42,-.3,.2); add(40,whoosh(.32,200,1300,.9),.4,0,.15)
# ---- through skin to the bone: 48 + sim frame
add(54,thud(.8,46,1.5),1.1,0,.3); add(54,splat(.5,700),1.,0,.2); add(56,crunch(),.7,-.3,.1); add(59,crunch(),.7,.3,.1); add(55,rip(.32),.5,0,.12); add(64,clonk(.55),.45,0,.2); add(64,thud(.4,80,.9),.9,0,.2)
d_=96/30.; t_=T(d_); add(64,fade(norm(bp(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(t_/d_,[0,.6,1],[9,24,62]))/SR))*np.interp(t_/d_,[0,1],[.35,1]),200,1700)),.02,.01),.46,0,.12); add(64,fade(slidew(70,560,d_),.05,.01),.26,0,.2); add(64,fade(growl(d_,44),.05,.02),.26,-.1,.2)
[add(68+40*(i/14)**.5+0,card(.05,1300+130*i,150),.26+.04*i,.4*(-1)**i,.12) for i in range(15)]; f=62.
while f<111: add(f,heart(),.55,0,.2); f+=13 if f<84 else 9 if f<98 else 6
f=62.
while f<111: add(f,zapz(.06),.10+.10*(f-62)/50,.6,.15); f+=max(2.,8.-.13*(f-62))
# ---- it breaks (112), slow
add(112,crack(.6),1.5,0,.35); add(112,thud(1.3,34,1.7),1.5,0,.4); add(113,crack(1.3),.9,.3,.25); add(113,ouch(.55,560),.42,.2,.3); add(114,fade(slidew(300,45,1.1),.01,.1),.32,0,.3)
[add(115+i*1.9,card(.05,2200+1400*R.random(),200),.20*.95**i,R.random()*1.8-.9,.3) for i in range(16)]; [add(114+i*1.4,splat(.14,900+700*R.random()),.30*.9**i,R.random()*1.6-.8,.15) for i in range(9)]; add(125,whoosh(.4,300,2600,.4),.45,0,.2)
# ---- he won't let go (144-194), then he does
for i in range(9): add(145+i*5.6,whoosh(.22,260+50*i,1100+90*i,.5),.40,.6*(-1)**i,.12)
[add(146+i*6.2,growl(.26,62+4*(i%3)),.38,.3*(-1)**i,.15) for i in range(8)]; [add(149+i*9,ouch(.22,500+45*i),.26+.02*i,-.2*(-1)**i,.2) for i in range(5)]; [add(146+i*2.3,splat(.09,1500),.12,R.random()*1.6-.8,.12) for i in range(20)]; [add(147+i*3.1,squish(.12),.17,R.random()-.5,.1) for i in range(15)]
add(194,pop(150,1100,.2),1.,0,.2); add(194,rip(.2),.6,0,.12); add(195,whoosh(.45,1500,220,.4),.5,0,.2); add(195,ouch(.4,640),.40,.1,.25); add(203,thud(.7,48,1.2),.9,0,.3); add(203,fade(bp(nse(.9),350,4200)*np.exp(-T(.9)*4.5),.01,.1),.8,0,.25); [add(206+i*1.7,bubble(.6+.4*R.random()),.18,R.random()-.5,.2) for i in range(6)]
# ---- hours pass on the finger
add(208,whoosh(.3,300,1500,.8),.35,0,.2); add(209,fade(stretch(D_(209,255),11,40),.05,.05),.34,.1,.15); add(209,fade(slidew(70,210,D_(209,255)),.05,.05),.30,0,.2)
for q,f in enumerate((208,216,224,232,240,248)): add(f,heart(),.55+.09*q,0,.2); add(f,thud(.32,58,.9),.45+.09*q,0,.2)
[raw(q,heart(),.8,0,.2) for q in (434,450,463)]
[add(242+i*2.6,card(.04,900+80*i,120),.22+.03*i,-.3,.12) for i in range(5)]; add(254,rip(.22),.7,-.3,.12); add(255,pop(200,900,.12),.9,-.3,.15); add(256,splat(.3,1000),.7,-.2,.15); add(267,card(.05,2600,120),.35,-.7,.3)
# ---- repair: drill, six stitches on the beat, three months
add(272,fade(bp(nse(.8),160,900),.1,.2),.20,0,.2); [add(275+i*2.6,gl2(.8+.06*(i%4)),.24,R.random()-.5,.15) for i in range(12)]; add(282,whoosh(.25,400,2200,.8),.3,-.5,.2); add(288,drill(D_(288,316)),.62,-.2,.15); [add(289+i*2.6,card(.03,2600,160),.12,R.random()-.5,.1) for i in range(10)]; add(317,clonk(1.5),.6,.2,.4); add(317,bell(1568,.8),.25,0,.5)
for q in range(6): f=334+8*q; add(f-1,whoosh(.13,1800,5200,.6),.30,.5*(-1)**q,.12); add(f+2,squish(.10),.35,0,.1); add(f+5,fade(slidew(600+90*q,1500+120*q,.09),.01,.01),.22,0,.15); add(f+7,pop(700+110*q,1900+160*q,.05),.62,0,.2); add(f+7,bell([1174,1318,1568,1760,2093,2349][q],.35),.24,0,.35)
[add(388+i*.62,pop(420+9*i,900+16*i,.035),.17,R.random()*1.6-.8,.18) for i in range(52)]; add(408,drill(.45)[::-1],.28,.3,.15); add(421,clonk(1.9),.42,-.5,.4); [add(412+q,pop(900+120*q,2600,.04),.34,.3*(-1)**q,.2) for q in range(6)]
add(430,whoosh(.3,300,1800,.85),.3,0,.15)
[add(q,bubble(.8+.5*R.random()),.17,R.random()*1.2-.6,.2) for q in (436,443,452,466,474,481,488,494,499,503,506,509)]; add(458,growl(.4,52),.30,-.3,.2); add(466,bell(2637,.7),.18,.2,.5); add(478,fade(slidew(300,620,1.),.1,.1),.10,.4,.2)
# 112.5 bpm, 32 beats
R_=['D2','D2','F2','D2','G2','D2','Ab2','C2']
# 44 beats; the first is at frame 8, so bite 24, hang 56, bone 136, crack 232, drop 312, nail 440, stitches 520, healed 584, last scene 632 fall on beats
for B in range(44):
    f=8+B*16.; b=B
    if B==13: continue
    if 14<=B<18 or B==9: n('choir',[['D3','Ab3','D4'],['Eb3','A3','D4']][B%2],f,15,60); n('timp','D2',f,8,70+4*(B%4)); n('bass','D2',f,12,78); continue
    hang=3<=B<7 or B in (10,11,18,19); ins=20<=B<29; rep=29<=B<36; heal=36<=B<39; tune=B<3 or B>=39
    n('bass',R_[(b//2)%8] if b%2==0 else N[R_[(b//2)%8]]+12,f,8,86); dr(36,f,90) if b%2==0 or hang else 0; dr(38 if hang else 39 if B<3 else 37,f,70) if b%2 else 0; [dr(42,f+j*4,(48,26,40,32)[j]) for j in range(4)]
    if b%2==1: dr(41,f+4,58); dr(45,f+12,60)
    if hang: [n('tuba',R_[(b//2)%8] if j%2==0 else 'D3',f+j*8,5,92) for j in range(2)]; [n('mar',N['D5']+[0,3,6,5,3,0,-2,0][(b*4+j)%8],f+j*4,3,74) for j in range(4)]; n('tpt',N['D4']+[0,3,5,6][b%4],f+8,4,70); dr(36,f+8,80)
    if tune: n('pizz',N['D4']+[0,3,5,6,5,3,0,-2][b%8],f,4,66); n('mar',N['D4']+[7,6,5,3,0,3,5,6][b%8],f+8,4,60)
    if B in (7,8,12): k={7:0,8:1,12:3}[B]; n('trem',[N['D3']+k*2,N['Ab3']+k*2],f,16,64+11*k)
    if rep: k=B-29; [n('pizz',N['D4']+[0,7,12,7,0,5,12,5][(b*4+j)%8]+k-1,f+j*4,3,60) for j in range(4)]; n('strings',[N['D3']+k-1,N['A3']+k-1],f,16,42+3*k)
    if heal: j=[0,2,3][B-36]; [n('harp',N['D4']+[0,4,7,12,16,19,16,12][k]+[0,2,4,7][j],f+k*2,5,62) for k in range(8)]; n('strings',[['D3','A3','F#4'],['G3','D4','B4'],['A3','E4','C#4'],['D3','A3','F#4']][j],f,16,60)
n('choir',['D4','F#4','A4','D5'],584,30,78); n('hit',['D3','Eb3','A3'],24,6,116); n('timp','D2',136,8,120); n('hit',['D3','Eb3','A3'],136,6,100); n('hit',['D2','G#2','D3','Eb3'],232,10,127); n('timp','D2',232,14,127); n('glock',['D6','A6'],584,8,82); n('hit',['D3','A3','D4'],312,5,104); n('hit',['D3','G#3','D4'],440,6,112)
[n('trem',[N['D3']+q,N['G#3']+q],W(208+q*8),W(208+min(6,q+1)*8)-W(208+q*8)+(40 if q==5 else 0),60+7*q) for q in range(6)]; n('tuba','D2',328,20,86); n('tuba','C#2',396,60,92); n('glock',['D6','F#6'],675,6,74)
render([i for i in ev],'out/mus.wav'); mus,_=sf.read('out/mus.wav'); M=np.zeros((L,2)); q=min(L,len(mus)); M[:q]=mus[:q]; M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75; x=x*np.interp(np.arange(len(x))/SR*30,[0,474,488,568,584,628,640,704],[1,1,1.7,1.9,2.0,2.0,2.0,1.6])[:,None]
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(6):
    y=np.tanh(x*g/.84)*.84; sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/mix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
