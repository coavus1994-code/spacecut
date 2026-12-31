# How It Bites 5 sound: effects + music, all made here
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=720'); exec(s)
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


import os; os.makedirs('out',exist_ok=True)
# ---- outside: tease, strike
for q in (0,4,9): add(q,bubble(.8+.5*R.random()),.16,R.random()*1.2-.6,.2)
add(2,growl(.34,70),.35,-.3,.2); add(8,whoosh(.16,500,4200,.92),.8,0,.15); add(12,crunch(),1.0,0,.12); add(12,thud(.5,62,1.2),1.1,0,.2); add(12,splat(.35,900),.8,.1,.2); add(15,ouch(.5,600),.50,.35,.25)
[add(20+i*4.5,bubble(.7+.08*i),.16,(-1)**i*.4,.2) for i in range(6)]
# ---- jaw one, then jaw two shoots up the throat
add(44,whoosh(.25,300,1500,.4),.35,0,.2); add(48,thud(.35,84,.9),.6,0,.15); [add(f,heart(),.62,0,.15) for f in (47,60)]; add(57,fade(stretch(.5,9,24),.03,.04),.45,.1,.1); add(58,growl(.5,48),.45,0,.3)
add(69,whoosh(.25,260,5200,.96),1.0,0,.12); add(76,crack(1.2),1.0,0,.2); add(76,boom(1.2,52),.7,0,.2); add(76,squish(.25),.7,0,.1); add(78,ouch(.4,760),.42,.3,.3)
for f in (92,106): add(f-2,whoosh(.14,300,1800,.8),.4,0,.1); add(f,gl2(.8),.8,0,.15); add(f,squish(.2),.7,0,.1); add(f,thud(.35,70,1),.8,0,.15)
# ---- rubber eel
add(117,fade(stretch(.82,12,46),.03,.03),.62,-.2,.12); add(117,fade(slidew(150,520,.82),.04,.03),.34,0,.2); add(143,boing(210,.65),.75,0,.15); add(145,thud(.35,78,1),.8,-.2,.15); add(147,squeak(.7),.28,.3,.2)
# ---- tooth through the skin, under the tendon
add(158,whoosh(.4,2400,400,.2),.3,0,.2); add(168,whoosh(.16,500,3600,.9),.5,.4,.1); add(172,splat(.3,1100),.9,.25,.12); add(172,crunch(),.7,.2,.1); add(172,thud(.35,80,1),.8,.1,.15); [add(f,heart(),.5,0,.15) for f in (180,190)]; add(187,squish(.3),.6,.1,.1); add(197,clonk(1.6),.28,.1,.3)
add(202,fade(stretch(1.05,8,30),.03,.05),.62,.2,.12); add(202,fade(slidew(90,250,1.05),.05,.05),.30,.2,.2); add(206,rip(.35),.4,.3,.1); add(222,squish(.25),.5,.2,.1)
# ---- the puppet
def pluck(p,d=.5): t_=T(d); return norm(sum(np.sin(2*np.pi*p*k*(1+.0012*k*k)*t_)*np.exp(-t_*(5+3*k))/k**.8 for k in range(1,9)))
add(236,whoosh(.25,400,1800,.5),.3,0,.2)
for f,p in ((250,98),(266,117)): add(f,pluck(p),.9,-.2,.2); add(f,fade(slidew(p*3,p*5,.16),.01,.03),.3,.2,.2); add(f+6,fade(slidew(p*5,p*3,.2),.01,.03),.2,.2,.2)
add(281,pluck(147,.8),1.0,-.2,.25); add(283,pop(420,1700,.09),.8,.3,.2); add(284,bell(1568,1.2),.42,.3,.5); add(284,bell(2093,1.2),.30,.3,.5); add(286,shimmer(.7,2400,8000,26),.16,.3,.6)
add(298,giggle(.62),.40,-.4,.2); add(316,giggle(.70),.36,-.4,.2); add(330,squeak(1.1),.16,.3,.2)
# ---- tighter, tighter, snap
add(340,pluck(82,.7),1.0,-.2,.2); add(341,squeak(.6),.3,.3,.2); add(340,fade(stretch(1.32,14,70),.03,.02),.70,.25,.12); add(340,fade(slidew(120,620,1.32),.06,.02),.42,.2,.2); add(340,growl(1.2,46),.34,.4,.2)
for i,f in enumerate((354,361,367,372,376)): add(f,pluck(520+90*i,.2),.5,.3,.15); add(f,card(.07,3200,120),.6,.3,.15)
add(380,crack(1.5),1.2,0,.25); add(380,pluck(62,1.4),1.1,0,.3); add(380,boom(1.8,44),.9,0,.25); add(380,sweep(3600,300,.22)*np.exp(-T(.22)*8),.5,.2,.3); add(381,splat(.4,900),.9,.2,.2); add(384,boing(120,.7),.5,-.1,.2)
[add(400+i*7,bubble(.6+.05*i),.16,.3,.2) for i in range(5)]; add(404,fade(slidew(420,150,1.0),.05,.08),.30,0,.25); add(404,fade(stretch(1.,22,9),.04,.06),.34,0,.15); add(430,squish(.25),.4,0,.1)
# ---- noodle
add(433,suck(.55),.95,.1,.12); add(450,pop(300,900,.07),.7,.1,.1); add(453,gulp(),1.0,0,.12); add(458,squeak(.75),.18,-.2,.2)
# ---- purple
add(464,whoosh(.3,1800,300,.2),.3,0,.2); add(466,fade(stretch(1.0,7,20),.04,.08),.50,0,.1); [add(f,heart(),.8,0,.15) for f in (470,482,494,506,518)]; add(475,fade(slidew(620,170,.40),.02,.05),.36,.3,.2); add(487,thud(.25,90,.8),.45,.3,.1)
add(498,fade(stretch(.3,20,34),.02,.04),.4,-.1,.1); add(506,squeak(.62),.22,.2,.2); add(510,pluck(70,.4),.4,.3,.2)
# ---- sewing
add(533,squish(.2),.45,0,.1); add(545,clonk(1.9),.30,0,.3); [add(546+i*3.4,whoosh(.09,1400,6000,.5),.45,.2*(-1)**i,.1) for i in range(7)]; [add(547+i*6,pluck(400+60*i,.16),.38,.2,.15) for i in range(4)]; add(562,fade(slidew(240,620,.62),.05,.08),.18,0,.4); add(568,fizz(.7,60),.24,0,.3); add(580,bell(1318,1.0),.34,.2,.6); add(580,shimmer(.7,2200,8000,28),.18,.2,.6)
# ---- it works again
add(596,whoosh(.3,400,2600,.4),.3,0,.2); add(604,pop(380,900,.06),.4,.1,.1); add(610,pop(500,1100,.06),.4,.1,.1); add(611,whoosh(.2,400,2600,.8),.4,0,.15); add(618,pop(420,1700,.09),.8,.2,.2); add(618,bell(1568,1.2),.42,.2,.5); add(618,bell(2093,1.2),.30,.2,.5); add(620,shimmer(.8,2400,8000,30),.18,0,.6)
# ---- again
add(660,whoosh(.35,1600,300,.3),.35,0,.2); [add(664+i*6,bubble(.6+.09*i),.18,(-1)**i*.5,.2) for i in range(9)]; add(674,growl(.45,60),.40,-.3,.25); add(676,whoosh(.7,250,1200,.7),.30,.3,.2)
# 112.5 bpm, 45 beats, first at frame 12 (the bite). A minor, a crooked surf bass
P.update(acc=21,gtr=26,dbass=32,btb=37,organ=17)
CH=[('A1',['A3','C4','E4']),('A1',['A3','C4','E4']),('F1',['A3','C4','F4']),('E1',['G#3','B3','E4'])]
for B_ in range(-1,44):
    f=12+B_*16.; b,c=CH[(B_//2)%4]; f0=max(0,f)
    throat=2<=B_<7; pull=7<=B_<9; cut=9<=B_<15; pup=15<=B_<21; tight=21<=B_<23; after=23<=B_<27; noodle=27<=B_<29; purple=29<=B_<33; sew=33<=B_<37; good=37<=B_<41; loop=B_<2 or B_>=41
    if loop: n('btb',b,f0,6,92); n('btb',N[b]+12,f+8,5,80); n('gtr',c,f+4,3,64); n('gtr',c,f+12,3,58); dr(36,f0,90); dr(38,f+8,66); [dr(42,f+j*4,40) for j in range(1,4)]
    if throat: k_=B_-2; [n('dbass',N['E1']+(j%2)+k_,f+j*8,6,96) for j in (0,1)]; n('trem',[N['E3']+k_,N['Bb3']+k_],f,15,58+9*k_); dr(41,f,70); dr(41,f+8,60+6*k_)
    if pull: n('trem',[N['E4']+3*(B_-7),N['A4']+3*(B_-7)],f,16,84); [dr(38,f+j*2,44+4*j+10*(B_-7)) for j in range(8)]
    if cut: k_=B_-9; n('bass',N['A1']+[0,1,3,4,6,7][k_],f,14,96); [n('pizz',N['A3']+[0,1,6,3][j]+[0,1,3,4,6,7][k_],f+j*4,3,66+3*k_) for j in range(4)]; dr(36,f,84); [dr(42,f+j*4,40+3*k_) for j in range(4)]; n('strings',[N['A2']+k_,N['Eb3']+k_],f,15,56+5*k_)
    if pup:
        k_=B_-15; w=[('A1','E2'),('E1','B1'),('A1','E2'),('D2','A1'),('E1','B1'),('A1','A1')][k_]; n('tuba',w[0],f,6,98); n('acc',[['A3','C4','E4'],['G#3','B3','D4'],['A3','C#4','E4'],['A3','D4','F4'],['G#3','B3','D4'],['A3','C#4','E4']][k_],f+8,4,76); n('tuba',w[1],f+8,5,70); dr(36,f,80); dr(42,f+8,60)
        [n('clar',p,f+o,d,88) for p,o,d in [[('E4',0,3),('F4',4,3),('E4',8,6)],[('D4',0,3),('E4',4,3),('D4',8,6)],[('C#5',0,5),('E5',8,6)],[('F5',0,3),('E5',5.3,3),('D5',10.6,4)],[('B4',0,3),('D5',5.3,3),('G#4',10.6,4)],[('A4',0,5),('A5',8,5)]][k_]]
    if tight: k_=B_-21; [n('trem',[N['E4']+k_*4+j,N['Bb4']+k_*4+j],f+j*4,4,80+4*j+12*k_) for j in range(4)]; [dr(41,f+j*2,54+4*j+16*k_) for j in range(8)]; n('dbass','E1',f,15,100)
    if after: n('choir',[['A3','Eb4','A4'],['G3','Db4','G4'],['F3','B3','F4'],['E3','G#3','E4']][B_-23],f,16,58); n('timp','A1',f,10,70); n('cel',['A5','Eb5','B4','G#4'][B_-23],f,10,64)
    if noodle: n('bsn',['A2','E2'][B_-27],f,7,90); n('bsn',['C3','A1'][B_-27],f+8,7,90); dr(76,f,60); dr(77,f+8,60)
    if purple: n('tuba',['A1','A1','F1','E1'][B_-29],f,14,92); n('strings',[['A3','C4','E4'],['A3','C4','F4'],['A3','C4','F4'],['G#3','D4','E4']][B_-29],f,15,66); n('oboe',['E5','C5','A4','G#4'][B_-29],f+4,11,74); dr(36,f,70)
    if sew: k_=B_-33; b2,c2=[('F2',['A3','C4','F4']),('G2',['B3','D4','G4']),('E2',['B3','E4','G4']),('E2',['B3','D4','G#4'])][k_]; n('dbass',b2,f,14,84); [n('harp',N[c2[j%3]]+12*(1+j//3),f+j*2.6,4,64) for j in range(6)]; n('strings',c2,f,15,54); dr(42,f+8,44)
    if good: k_=B_-37; b2,c2=[('A1',['A3','C#4','E4']),('D2',['A3','D4','F#4']),('E1',['G#3','B3','E4']),('A1',['A3','C#4','E4'])][k_]; n('btb',b2,f,7,92); n('acc',c2,f+8,5,74); n('gtr',c2,f+4,3,60); dr(36,f,86); dr(38,f+8,70); [dr(42,f+j*4,48) for j in range(4)]; [n('clar',p,f+o,d,86) for p,o,d in [[('C#5',0,5),('E5',8,6)],[('A5',0,5),('F#5',8,6)],[('E5',0,3),('D5',5.3,3),('B4',10.6,4)],[('A4',0,5),('A5',8,4)]][k_]]
n('hit',['A2','E3','Bb3'],12,8,116); n('hit',['E2','Bb2','E3','F3'],76,10,127); n('timp','E2',76,14,124); dr(49,76,110,40); n('hit',['A2','Eb3'],172,6,108); n('glock',['A5','C#6','E6'],284,10,92); n('hit',['A1','E2','Bb2','Eb3'],380,14,127); n('timp','A1',380,18,127); dr(49,380,120,50); dr(57,380,104,50); n('glock',['A5','C#6','E6'],618,10,92); n('hit',['A3','C#4','E4'],618,5,84)
M=np.zeros((L,2)); al=sorted(ev)
for g_ in (al[:12],al[12:]): render(g_,'out/mus.wav'); mus,_=sf.read('out/mus.wav'); q=min(L,len(mus)); M[:q]+=mus[:q]
M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75; x=x*np.interp(np.arange(len(x))/SR*30,[0,40,50,230,240,336,345,384,410,440,476,532,596,650,668,720],[1.3,1.2,1.1,1.1,1.3,1.3,1.,1.,1.4,1.4,1.3,1.5,1.4,1.4,2.3,2.6])[:,None]
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(7):
    y=np.tanh(x*g/.84)*.84; sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/mix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
