# How It Bites 4 sound: effects + music, all made here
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

def smooch(d=.34): t_=T(d); a=norm(bp(nse(d),1400,5200))*np.interp(t_/d,[0,.62,.66,1],[.10,.45,0,0]); f=np.interp(t_/d,[0,.6,1],[620,1900,2100]); b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.interp(t_/d,[0,.3,.62,.66,1],[0,.35,.7,0,0]); c=np.zeros(len(t_)); p=pop(700,2600,.09); i=int(.64*d*SR); c[i:i+len(p)]+=p[:len(c)-i]*1.6; return norm(a+b+c)
def cork(): 
    x=np.zeros(int(.5*SR)); p=pop(180,1500,.11); x[:len(p)]+=p*1.6; q=thud(.45,64,1.1); x[:len(q)]+=q; s=splat(.35,800); x[200:200+len(s)]+=s[:len(x)-200]*.6; return norm(x)
def saw(d,r0,r1): t_=T(d); u=t_/d; ph=np.cumsum(np.interp(u,[0,1],[r0,r1]))/SR; k=ph%1; return norm(bp(nse(d),700,5200)*(np.abs(2*k-1)**1.5)*(.7+.3*np.sign(k-.5))+.35*bp(nse(d),180,600)*np.abs(2*k-1))
def suck(d=.6): t_=T(d); u=t_/d; f=np.interp(u,[0,.7,1],[180,640,900])*(1+.05*np.sin(2*np.pi*21*t_)); return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*.6+bp(nse(d),400,2600)*(.5+.5*np.sin(2*np.pi*24*t_)))*np.interp(u,[0,.15,.9,1],[0,.7,1,0])
def giggle(p=1.): return np.concatenate([squeak(p*q)[:int(.10*SR)]*g for q,g in ((1.,1),(1.12,.9),(1.0,.8),(1.2,.7))])
for q in (0,3,9,15): add(q,bubble(.8+.5*R.random()),.15,R.random()*1.2-.6,.2)
# --- the kiss (24)
add(2,squeak(.8),.16,-.3,.2); add(15,fade(sweep(500,980,.25),.02,.03),.14,-.2,.2); add(18.2,smooch(.30),.95,-.1,.18); add(24,pop(500,1900,.08),.7,-.1,.2); [add(26+i*2.4,bell([1568,1760,2093,2349,2637][i],.6,((1,1),(2,.3)),7),.15,-.3+.15*i,.5) for i in range(5)]
# --- inside: suction, teeth (64)
add(43,whoosh(.2,500,2600,.8),.5,0,.15); add(46,suck(.56),.62,-.4,.12); add(47,fade(stretch(.55,12,40),.03,.03),.35,-.2,.1); add(50,heart(),.6,0,.2); add(59,heart(),.6,0,.2)
add(64,crack(1.2),1.15,-.2,.2); add(64,thud(.5,58,1.4),1.2,0,.25); add(64,splat(.35,900),.8,-.1,.15); add(66,ouch(.36,540),.40,.3,.2); add(69,growl(.24,82),.36,-.5,.1)
# --- the spin, outside and inside: a saw that speeds up
add(75,whoosh(.2,400,3200,.7),.5,0,.15); add(76,saw(.62,9,17),.85,0,.12); add(76,fade(slidew(180,420,.62),.03,.04),.22,0,.2); [add(77+3.6*i,whoosh(.12,500,2400,.5),.32,(-1)**i*.6,.1) for i in range(5)]
add(94,saw(.76,15,30),1.0,0,.12); add(94,fade(slidew(300,820,.76),.02,.03),.22,0,.2); add(94,fade(growl(.7,70),.03,.05),.30,-.5,.1); [add(95+2.2*i,splat(.16,1000),.32,R.random()-.5,.1) for i in range(9)]
add(114,fade(stretch(.22,30,95),.01,.01),.8,0,.1); add(114,fade(sweep(300,1500,.20,1.6),.01,.004),.30,0,.1)
# --- POP (120)
add(120,cork(),1.5,-.1,.3); add(120,thud(1.1,40,1.5),1.3,0,.35); add(120.6,boom(1.1,42),.8,0,.3); add(121,splat(.45,700),.9,.1,.2); add(123,ouch(.5,620),.42,.3,.3); [add(124+2.2*i,bubble(.45+.7*R.random()),.22,R.random()*1.4-.7,.2) for i in range(12)]
for k in range(5): add(126+6*k,splat(.16,1300),.30*.88**k,.3,.12)
add(153,whoosh(.25,1800,400,.3),.4,0,.2); add(156,fade(slidew(300,90,.8),.02,.2),.25,0,.4); [add(158+3.2*i,bubble(.5+.6*R.random()),.18,R.random()*.8-.8,.2) for i in range(14)]; add(168,heart(),.7,0,.25); add(184,heart(),.7,0,.25); add(170,bell(1245,1.4,((1,1),(1.5,.6),(2.4,.4)),3.),.16,0,.6)
# --- the hat: up, round and round, on (232)
add(207,pop(300,1200,.08),.6,-.1,.2); add(208,fade(slidew(420,1500,.42),.01,.03),.24,-.2,.2); [add(209+4.6*i,whoosh(.12,500,2600,.5),.36,(-1)**i*.4,.1) for i in range(5)]; add(222,fade(slidew(1500,480,.33),.01,.02),.20,0,.2)
add(232,thud(.3,96,1.2),1.0,0,.15); add(232,splat(.26,900),.75,0,.12); add(233,boing(190,.5),.34,0,.15); add(236,shimmer(.9,2200,8000,30,True),.20,0,.5); add(243,giggle(.8),.24,-.1,.2)
add(262,whoosh(.45,300,1500,.7),.35,.6,.2); add(270,squeak(.9),.26,.5,.15); add(281,squeak(1.25),.24,.5,.15); [add(f,card(.03,2600,200),.4,p,.1) for f,p in ((296,-.3),(296.6,.4))]; add(296,bell(1318,.9,((1,1),(2.3,.5)),6),.35,0,.4)
add(299,pop(900,500,.04),.35,-.3,.1); add(300,pop(1000,560,.04),.35,.4,.1); add(309,smooch(.32),.62,.4,.2); add(322,squeak(.9),.2,-.3,.15); add(334,giggle(.8),.18,.3,.2); [add(313+4*i,bell([1760,2093,2349][i],.5,((1,1),(2,.3)),8),.14,.4,.4) for i in range(3)]
# --- hours: faster and faster
H=(344,359,372,384,394,401)
for q,f in enumerate(H): add(f,heart(),.62+.08*q,0,.2); add(f,thud(.32,58,.9),.5+.09*q,0,.2); add(f,bell(880*2**(q/12.),.18,((1,1),(2.7,.4)),18),.22,.5,.2)
add(345,fade(stretch(2.05,10,44),.05,.05),.42,.1,.15); add(345,fade(slidew(70,220,2.05),.05,.05),.30,0,.2); [add(345+f,squeak(.5+.05*i),.15+.02*i,.1,.12) for i,f in enumerate((15,28,40,50,57))]
# --- refill: pops that climb
add(407,whoosh(.2,900,4000,.5),.35,0,.2); [add(411+i*.75,pop(320+22*i,720+44*i,.04),.24,R.random()*1.2-.6,.15) for i in range(34)]; [add(411+3.3*i,bell(523*2**([0,2,4,5,7,9,11,12][i]/12.),.3),.14,0,.3) for i in range(8)]
# --- patch (press 456) and stitches
add(440,clonk(1.6),.35,.5,.2); add(441,fade(slidew(900,420,.45),.02,.03),.16,.3,.2); add(456,thud(.22,120,1.1),.9,0,.12); add(456,squish(.18),.7,0,.1); add(459,clonk(1.9),.30,.4,.2)
ST=[440+26+46*(k/16.)**.8 for k in range(16)]
for k,f in enumerate(ST): add(f,card(.05,2800,170),.55,(-1)**k*.35,.1); add(f+.5,rip(.05),.30,(-1)**k*.35,.1); add(f+.8,pop(520+45*k,1000+80*k,.045),.36,(-1)**k*.3,.15)
add(515,bell(2093,1.),.42,.1,.5); add(515,bell(1568,1.),.32,0,.5)
# --- months later, and off he goes
add(523,whoosh(.2,900,4000,.5),.35,0,.2); add(528,fade(bp(nse(1.7),300,1600)*np.interp(T(1.7)/1.7,[0,.3,.6,.8,1],[.2,1,.4,1,0]),.1,.2),.16,0,.3); [add(f,norm(squeak(p)),.12,.5,.4) for f,p in ((531,1.5),(537,1.35),(556,1.5))]; [add(f,thud(.1,170,.7),.28,.1,.1) for f in (532,536,540,545,549,553)]
add(565,boing(230,.35),.36,0,.15); add(568,fade(slidew(300,1100,.28),.01,.03),.22,0,.2); add(577,fade(bp(nse(.9),260,5000)*np.exp(-T(.9)*4.5),.002,.1),.95,0,.3); add(577,thud(.5,66,1.),.9,0,.3); [add(580+1.7*i,bubble(.4+.8*R.random()),.24,R.random()*1.4-.7,.2) for i in range(16)]
[add(q,bubble(.8+.5*R.random()),.15,R.random()*1.2-.6,.2) for q in (612,622,633,645,657,668,678,689,697)]; add(622,giggle(.75),.16,-.6,.25); add(650,squeak(1.15),.20,-.5,.2); add(690,fade(sweep(420,760,.3),.03,.04),.12,-.3,.2)
# 112.5 bpm, 44 beats, first beat at frame 8: teeth 64, pop 120, hat 232, look 296, hour one 328, press 456
P.update(acc=21,sax=66,gtr=25,dbass=32,fdl=40)
CH=[('D2',['F3','A3','D4']),('A2',['G3','A3','C#4']),('D2',['F3','A3','D4']),('G2',['G3','Bb3','D4'])]
for B in range(44):
    f=8+B*16.; love=B<2 or B>=36; dark=2<=B<7; hang=7<=B<13; hat=13<=B<21; sw=21<=B<25; fix=25<=B<32; day=32<=B<36
    b,c=CH[(B//2)%4]
    if love: n('dbass',b if B%2==0 else N[b]+7,f,10,88); [n('acc',c,f+o,4,58) for o in (8,)]; n('gtr',c,f+4,4,50); dr(37,f+8,46); [n('fdl',p,f+o,d,84) for p,o,d in ([(('D5'),0,6),(('F5'),6,2),(('E5'),8,8)],[(('C#5'),0,6),(('E5'),6,2),(('D5'),8,8)],[(('A4'),0,6),(('D5'),6,2),(('F5'),8,8)],[(('G5'),0,6),(('F5'),6,2),(('E5'),8,8)])[B%4]]
    if dark:
        r=B-2; n('bass',N['D2']+(0,1,3,4,6)[r],f,14,96); n('trem',[N['D3']+r,N['Ab3']+r],f,16,62+7*r); dr(36,f,96); [dr(42,f+j*4,44+6*r) for j in range(4)]
        [n('pizz',N['D4']+[0,1,6,1][j]+r,f+j*4,3,66+5*r) for j in range(4)]
        if r>=2: [n('tuba',N['D2']+(r-2)*2,f+j*8,5,88) for j in (0,1)]; [dr(38,f+j*4,50+10*j) for j in range(4)]
    if hang and B>7: n('choir',[['D3','Ab3','D4'],['Eb3','A3','D4']][B%2],f,16,54); n('timp','D2',f,8,56); (n('cel',['D6','Ab5','F5','Eb5','D5'][B-8],f,8,56) if B<13 else 0)
    if hat:
        w=[('D2','A2'),('G2','D3'),('C3','G2'),('F2','C3'),('Bb1','F2'),('E2','B1'),('A1','E2'),('D2','A2')][B-13]; n('dbass',w[0],f,7,100); n('dbass',w[1],f+8,6,92); dr(51,f,62); dr(51,f+8,58); dr(51,f+13.3,46); dr(42,f+8,54)
        if B>=14: n('mute',[['F4','A4','C5'],['F4','B4'],['E4','Bb4'],['Eb4','A4'],['D4','Ab4'],['C#4','G4'],['C#4','G4'],['F4','A4']][B-13],f+5.3,3,74)
        [n('sax',p,f+o,d,94) for p,o,d in [[],[('A4',0,5),('C5',5.3,3),('D5',8,7)],[('F5',0,5),('D5',5.3,3),('C5',8,6),('A4',13.3,3)],[('C5',0,8),('Bb4',8,4),('A4',13.3,3)],[('F4',0,5),('Ab4',5.3,3),('D5',8,7)],[],[('E5',0,3),('E5',8,7)],[('D5',0,5),('F5',5.3,3),('D5',8,7)]][B-13]]
    if sw:
        r=B-20; n('trem',[N['D3']+r,N['Ab3']+r],f,16,56+8*r); n('bass',N['D2']+r,f,14,90); [n('mar',N['D4']+[0,1,3,1][j]+r,f+j*4,3,56+5*r) for j in range(4)]; dr(36,f,84)
    if fix:
        r=B-25; b2,c2=[('D2',['F#3','A3','D4']),('A2',['G3','A3','C#4']),('B2',['F#3','B3','D4']),('G2',['G3','B3','D4']),('D2',['F#3','A3','D4']),('E2',['G3','B3','E4']),('A2',['G3','A3','C#4'])][r]; n('dbass',b2,f,8,88); n('dbass',N[b2]+7 if N[b2]<44 else N[b2]-5,f+8,6,76); [n('pizz',N[c2[j%3]]+(12 if j%2 else 0),f+j*4,3,66) for j in range(4)]; dr(76,f,54); dr(77,f+8,48); dr(42,f+4,40); dr(42,f+12,40)
        if r%2==0: n('clar',c2[2],f,7,70); n('clar',c2[1],f+8,6,64)
    if day:
        r=B-32; c2=[['D3','A3','F#4'],['G3','D4','B4'],['A3','E4','C#4'],['Bb3','D4','G4']][r]; n('strings',c2,f,16,64); [n('harp',N['D4']+[0,4,7,12,16,12,7,4][k]+[0,5,7,8][r],f+k*2,4,60) for k in range(8)]; n('dbass',c2[0],f,12,74)
n('hit',['D3','Ab3','D4'],64,6,118); n('timp','D2',64,10,120); n('hit',['D2','Ab2','D3','Eb3'],120,10,127); n('timp','D2',120,16,127); dr(49,120,104,40); n('hit',['F3','A3','C4'],232,4,96); dr(49,232,80,30); n('mute',['Db4','G4'],296,5,104); n('timp','D2',344,12,112); n('timp','D2',456,6,96); n('glock',['D6','F#6','A6'],515,8,88); n('harp',['D5','F#5','A5','D6'],576,6,70); [dr(38,216+j*2,36+7*j) for j in range(8)]
M=np.zeros((L,2)); al=sorted(ev)
for g_ in (al[:12],al[12:]): render(g_,'out/mus.wav'); mus,_=sf.read('out/mus.wav'); q=min(L,len(mus)); M[:q]+=mus[:q]
M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75; x=x*np.interp(np.arange(len(x))/SR*30,[0,116,128,200,214,400,412,576,590,704],[1.7,1,1,1.4,1.5,1.4,1.7,2.0,2.4,2.2])[:,None]
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(6):
    y=np.tanh(x*g/.84)*.84; sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/mix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
