# How It Bites 3 sound: effects + music, all made here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=768'); exec(s)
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
# everything after the second blast waits 32 frames while the bone hangs in the air
# and the whole film is stretched by the table K (old time -> frame on screen)
K=[(0, 0), (24, 40), (28, 45), (48, 72), (64, 104), (68, 109), (81, 136), (112, 184), (120, 195), (144, 240), (158, 258), (176, 280), (192, 312), (196, 317), (212, 344), (228, 368), (272, 432), (320, 496), (331, 520), (336, 536), (358, 580), (382, 608), (424, 656), (448, 696), (528, 768)]
def W(f): return float(np.interp(f,[k[0] for k in K],[k[1] for k in K]))
raw=add
def add_(f,*a,**k): raw(W(f),*a,**k)
def add(f,*a,**k): add_(f+32*(f>=125),*a,**k)
add_(118,fade(slidew(210,38,1.8),.02,.2),.42,0,.4); add_(118,fade(lp(nse(1.8),260),.1,.2)*5,.34,0,.4); [add_(f,heart(),.8,0,.25) for f in (126,137)]; add_(127,thud(.6,44,1.4),1.1,0,.3); add_(127,bell(196,1.3,((1,1),(1.5,.6),(2.4,.4)),3.),.5,0,.5)
[add_(120+i*1.9,card(.05,2000+1800*R.random(),190),.30*.97**i,R.random()*1.6-.8,.4) for i in range(14)]; [add_(122+i*2.7,bell(1900+1500*R.random(),.3,((1,1),(2.3,.4)),14),.13,R.random()*1.6-.8,.5) for i in range(9)]
# ---- round one: the bell, two pokes, the punch (24)
def ring(f,g=.5,n_=1): [add(f+i*4,bell(1245,1.1,((1,1),(1.52,.7),(2.41,.55),(3.9,.3),(5.3,.2)),4.5),g,.1,.35) for i in range(n_)]
def shatter(): return norm(np.concatenate([glass(1.4,90),np.zeros(int(.2*SR))])[:int(1.5*SR)]+.6*np.pad(crack(1.3),(0,int(1.5*SR)))[:int(1.5*SR)])
ring(0,.46,2); [add(q,bubble(.8+.5*R.random()),.15,R.random()*1.2-.6,.2) for q in (1,4,9,12,15,20)]
for q in (6,17): add(q,squeak(1.1+.02*q),.26,.2,.15); add(q,squish(.12),.40,.2,.1)
add(18,fade(sweep(180,1500,.30,2.2),.02,.01),.22,-.2,.1); add(21,whoosh(.14,900,5200,.85),.55,-.1,.1)
add(24,crack(1.1),1.35,0,.2); add(24,thud(.7,46,1.6),1.4,0,.3); add(24,fade(bp(nse(.5),900,9000)*np.exp(-T(.5)*11),.001,.05),.7,0,.2); add(25,splat(.4),.8,.1,.15); add(26,ouch(.42,500),.50,.25,.2)
[add(27+i*1.7,bubble(.5+.7*R.random()),.22,R.random()*1.4-.7,.2) for i in range(12)]; add(27,fade(slidew(420,90,.6),.01,.1),.25,0,.3)
# ---- slow motion
add(44,whoosh(.35,2600,160,.15),.55,0,.3); add(48,fade(slidew(300,52,1.),.02,.1),.40,0,.3); add(50,heart(),.75,0,.2); add(58,heart(),.75,0,.2); add(48,fade(lp(nse(1.05),320),.05,.02)*np.interp(T(1.05)/1.05,[0,1],[.2,1])*6,.40,-.5,.2)
add(64,thud(1.2,36,1.6),1.5,0,.4); add(64,crack(.65),1.1,0,.3); add(65,splat(.5,600),.8,0,.2); add(66,fade(slidew(170,48,1.),.01,.1),.45,0,.3)
[add(66+i*2.1,card(.05,1500+900*R.random(),160),.34*.94**i,R.random()-.3,.2) for i in range(12)]; [add(69+5*i,bell([523,440,370][i],.6),.12,0,.6) for i in range(3)]
# the bubble: a hush, then the second blast at 112
add(81,fade(sweep(140,520,1.5,1.4),.05,.05),.26,-.4,.4); [add(82+i*1.6,bubble(.45+.035*i),.24,-.5+.03*i,.25) for i in range(15)]; add(92,pop(500,900,.09),.4,0,.3); add(98,pop(500,820,.09),.32,0,.3)
add(104,fade(norm(sweep(300,5200,.27,2.)+.5*hp(nse(.27),3000))*np.interp(T(.27)/.27,[0,1],[.05,1])**2,.01,.003),.60,-.2,.1)
add(112,crack(.55),1.6,0,.35); add(112,thud(1.4,31,1.8),1.6,0,.4); add(112,boom(1.4,38),1.1,0,.3); add(113,crack(1.35),1.,.3,.25); add(113,ouch(.55,600),.42,.2,.3); add(113,splat(.5,900),.7,.2,.2)
[add(115+i*1.8,card(.05,2200+1400*R.random(),200),.24*.95**i,R.random()*1.8-.9,.3) for i in range(16)]; add_(147,whoosh(.36,300,3600,.9),.75,.3,.2); add(125,splat(.3,700),1.1,0,.15); add(125,thud(.3,95,1.3),.9,0,.15); add(132,fade(squeak(.42),.02,.05),.34,0,.15); add(137,fade(squeak(.36),.02,.05),.26,0,.15)
# ---- he goes for the glass
[add(144+i*2,bubble(.8+.5*R.random()),.16,R.random()*1.2-.6,.2) for i in range(3)]; add(147,whoosh(.12,700,4200,.85),.5,-.2,.1)
add(150,thud(.4,70,1.4),1.1,-.1,.2); add(150,glass(.7,30,2400,9000),.62,-.1,.25); [add(152+i*1.1,card(.03,4200+1800*R.random(),260),.30*.92**i,R.random()-.5,.2) for i in range(8)]
add(157,whoosh(.12,700,4600,.85),.55,.2,.1); add(160,thud(.9,42,1.6),1.4,0,.3); add(160,shatter(),1.15,0,.3); add(161,glass(1.5,80,1500,8000),.75,.3,.3); add(162,fade(bp(nse(1.5),250,4200)*np.exp(-T(1.5)*1.9),.05,.2),.85,0,.25)
[add(163+i*1.5,bubble(.4+.8*R.random()),.22,R.random()*1.6-.8,.2) for i in range(18)]; add(168,fade(slidew(900,1500,.25),.01,.03),.16,-.4,.15); add(173,squeak(.7),.30,.3,.15); add(180,thud(.3,70,.9),.6,0,.15)
for q,f in enumerate((178,184,189,193,196)): add(f-3,whoosh(.11,500,3800,.85),.50,.4*(-1)**q,.1); add(f,thud(.28,86-3*q,1.5),.95,.2*(-1)**q,.12); add(f,card(.08,1500,60),.45,0,.1)
ring(198,.40,1); [(add(f,thud(.16,120,1.2),.55,0,.12),add(f,pop(300,700,.05),.35,0,.1)) for f in (203,208,213)]; [add(f,squeak(1.35),.17,.4,.15) for f in (219,225,230)]; add(214,whoosh(.4,1500,400,.4),.25,.6,.2); add(227,glass(.6,20,2600,9000),.45,.6,.3); add(235,whoosh(.1,600,3600,.85),.35,.2,.1)
# ---- hours
H=(240,250,259,267,274,280)
for q,f in enumerate(H): add(f,heart(),.60+.09*q,0,.2); add(f,thud(.32,58,.9),.50+.09*q,0,.2); add(f,bell(880*2**(q/12.),.18,((1,1),(2.7,.4)),18),.20,.5,.2)
add(241,fade(stretch(2.05,11,46),.05,.05),.40,.1,.15); add(241,fade(slidew(70,230,2.1),.05,.05),.30,0,.2)
[add(242+k*1.4,card(.018,3400,320),.16,.6,.05) for k in range(32)]; [add(256+i*1.2,squeak(.55+.05*i),.16+.015*i,-.1,.1) for i in range(6)]
add(263,pop(180,1200,.13),1.1,.1,.2); add(263,rip(.14),.6,.1,.1); add(264,whoosh(.4,1600,300,.4),.5,.5,.2); [add(268+2.4*q,pop(240+30*(q%4),760+60*q,.07),.34,.6*(-1)**q*.6,.2) for q in range(8)]
# ---- x-ray, puzzle, plate, screws, months. G: frame of a moment in the repair
G=lambda t: 304+(t*22/36. if t<36 else 22+(t-36)*24/34. if t<70 else 46+(t-70)*42/50.)
add(287,bell(1760,.5,((1,1),(2,.3)),8),.35,0,.3); add(288,fade(sweep(300,1400,.8),.02,.05),.22,0,.3); add(288,fade(norm(np.sign(np.sin(2*np.pi*120*T(.8)))*.5+np.sin(2*np.pi*240*T(.8))),.02,.05),.12,0,.2); add(300,bell(2349,.4,((1,1),(2,.3)),9),.30,0,.3)
for i in range(11): f=G(1+27*(i/10.)**.62+5); add(f,card(.05,2600+140*i,170),.55,(-1)**i*.3,.15); add(f,pop(420+70*i,900+120*i,.05),.42,(-1)**i*.3,.15); add(f,bell(523*2**([0,2,4,5,7,9,11,12,14,16,19][i]/12.),.3),.15,0,.3)
add(320,whoosh(.2,500,2600,.8),.4,.5,.15); add(326,clonk(1.1),.8,.2,.35); add(326,thud(.3,80,.8),.6,.1,.15)
for k,(s_,d_) in enumerate(((41,8),(50,7),(57,6),(63,5))): a_=G(s_); b_=G(s_+d_); add(a_,drill((W(b_+32)-W(a_+32))/30.+.03),.62+.03*k,.3,.12); add(b_,clonk(1.2+.18*k),.75,.2,.35); add(b_,thud(.2,90,.8),.5,0,.1)
[add(352+i*.62,pop(420+9*i,900+16*i,.035),.17,R.random()*1.6-.8,.18) for i in range(40)]; add(364,fade(slidew(420,1500,1.3),.05,.05),.20,.4,.3); add(364,shimmer(1.4,2200,9000,50,True),.16,.3,.5)
add(392,whoosh(.2,900,4000,.5),.35,0,.2); add(392,pop(700,2400,.06),.5,0,.3); add(401,bell(2093,1.2),.50,.1,.5); add(401,bell(1568,1.2),.38,0,.5); [add(f,squeak(1.5+.1*i),.14,(-1)**i*.3,.15) for i,f in enumerate((395,400,406,411))]; add(412,whoosh(.3,300,1800,.85),.35,0,.15)
# ---- round two
add(418,splat(.25,1200),.25,.4,.2); [add(q,bubble(.8+.5*R.random()),.16,R.random()*1.2-.6,.2) for q in (420,428,437,448,458,467,476,484,491)]; ring(440,.40,2); add(456,fade(growl(.4,64),.03,.05),.24,-.4,.2); add(472,fade(slidew(260,520,.7),.1,.1),.14,.3,.2)
# 112.5 bpm, 48 beats; the first beat is at frame 8, so the punches (40, 104, 184, 312) fall on beats
R_=['D2','D2','F2','D2','G2','D2','Ab2','C2']
for B in range(48):
    f=8+B*16.; slow=4<=B<10 or 12<=B<17; fight=19<=B<27; sw=27<=B<33; rep=33<=B<38; heal=38<=B<43; run=B<4 or B>=43
    if B in (10,18): continue
    if B==11: n('choir',['D3','Eb3','A3'],f,40,78); continue
    if slow or B==17: n('choir',[['D3','A3','D4'],['D3','Ab3','D4'],['Eb3','A3','D4'],['C3','G3','C4']][B%4],f,15,60); n('bass','D2',f,12,80); n('timp','D2',f+8,6,50+4*(B%4)); continue
    n('bass',R_[(B//2)%8] if B%2==0 else N[R_[(B//2)%8]]+12,f,8,88); dr(36,f,92) if B%2==0 or fight else 0; dr(38 if fight or run else 37,f,74) if B%2 else 0; [dr(42,f+j*4,(48,26,40,32)[j]) for j in range(0,4,1 if fight or run else 2)]
    if B%2==1: dr(41,f+4,58); dr(45,f+12,60)
    if fight or B in (0,2,3) or B>=44: [n('tuba',R_[(B//2)%8] if j%2==0 else 'D3',f+j*8,5,92) for j in range(2)]; [n('tpt',N['D4']+x,f+o,4,82) for x,o in (((0,0),(0,4),(3,8),(5,12)) if B%2==0 else ((6,0),(5,6),(3,10)))]; dr(36,f+8,84)
    if B in (1,43): [n('pizz',N['D4']+[0,3,5,6][j],f+j*4,3,62) for j in range(4)]
    if sw: n('trem',[N['D3']+B-27,N['Ab3']+B-27],f,16,58+5*(B-27)); n('mar',N['D4']+[0,1,3,1][B%4],f+8,4,60)
    if rep: [n('pizz',N['D4']+[0,7,12,7,0,5,12,5][(B*4+j)%8]+(B-33),f+j*4,3,62) for j in range(4)]; n('strings',[N['D3']+(B-33),N['A3']+(B-33)],f,16,46)
    if heal: j=[0,1,2,3,3][B-38]; [n('harp',N['D4']+[0,4,7,12,16,19,16,12][k]+[0,2,4,7][j],f+k*2,5,62) for k in range(8)]; n('strings',[['D3','A3','F#4'],['G3','D4','B4'],['A3','E4','C#4'],['D3','A3','F#4']][j],f,16,60)
n('pizz',['D4','F4'],0,4,60); n('hit',['D3','Eb3','A3'],40,6,120); n('timp','D2',40,8,118); n('timp','D2',104,12,124); n('hit',['D2','G#2','D3','Eb3'],184,10,127); n('timp','D2',184,14,127); n('hit',['D3','G#3','D4'],312,6,118); n('timp','D2',312,10,120); n('glock',['D6','A6'],W(433),8,82); n('hit',['D3','A3','D4'],368,5,108); n('tuba','D2',432,14,86); n('tuba','C#2',W(296),40,90)
render([i for i in ev],'out/mus.wav'); mus,_=sf.read('out/mus.wav'); M=np.zeros((L,2)); q=min(L,len(mus)); M[:q]=mus[:q]; M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75; x=x*np.interp(np.arange(len(x))/SR*30,[0,W(316),W(338),W(442),W(454),768],[1,1,1.5,1.7,1.9,1.7])[:,None]
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(6):
    y=np.tanh(x*g/.84)*.84; sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/mix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
