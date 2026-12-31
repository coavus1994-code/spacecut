# How It Bites 4 sound: effects + music, all made here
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

import os
for q in (0,3,8): add(q,bubble(.8+.5*R.random()),.15,R.random()*1.2-.6,.2)
add(1,squeak(.8),.16,-.3,.2); add(7,smooch(.26),1.0,-.1,.18); add(12,pop(500,1900,.08),.7,-.1,.2); add(12,thud(.3,90,1.),.6,0,.15)
# seal and suck
add(30,whoosh(.2,500,2600,.8),.5,0,.15); add(37,thud(.4,70,1.1),1.0,0,.2); add(37,squish(.2),.7,0,.15); add(40,suck(.9),.72,-.2,.12); add(41,fade(stretch(1.0,10,38),.03,.05),.42,0,.1); add(48,heart(),.6,0,.2); add(62,heart(),.6,0,.2)
# teeth
add(86,whoosh(.12,900,5200,.85),.5,-.3,.1); add(89,crack(1.35),1.0,-.3,.15); add(89,thud(.35,76,1.2),1.0,-.2,.2); add(90,splat(.25,1100),.7,-.2,.12)
add(104,saw(1.75,6,13),1.0,.25,.12); add(104,fade(slidew(140,300,1.75),.05,.05),.22,0,.2); [add(110+6*i,splat(.18,900),.40,.2,.1) for i in range(8)]; add(118,rip(.25),.5,.3,.1); add(134,squish(.22),.6,.2,.1)
# the spin
add(161,whoosh(.2,400,3200,.7),.5,0,.15); add(162,saw(1.0,10,22),.8,0,.12); add(162,fade(slidew(170,520,1.0),.03,.04),.24,0,.2); [add(163+30*(1-(1-i/8.)**.6),whoosh(.12,500,2600,.5),.38,(-1)**i*.6,.1) for i in range(8)]
# nerve: tight string, then snap
add(193,fade(stretch(.5,24,70),.02,.01),.6,.2,.1); add(193,fade(sweep(240,1250,.5,1.5),.02,.004),.30,.2,.1); add(208,card(.10,2600,60),1.2,.1,.2); add(208,norm(np.sin(2*np.pi*np.cumsum(330*(1+.5*np.exp(-T(.8)*14)))/SR)*np.exp(-T(.8)*5)*np.sign(np.sin(2*np.pi*330*T(.8)))),.45,.1,.3); [add(208+i*2.6,zapz(.09),.42*.9**i,(-1)**i*.4,.15) for i in range(6)]; add(209,ouch(.34,640),.36,.2,.3); add(208,thud(.4,60,1.2),.9,0,.2); add(212,saw(.4,16,20),.6,0,.1)
# vein: rubber, then burst
add(225,saw(.5,14,20),.7,0,.1); add(226,fade(stretch(.46,12,46),.02,.01),.6,0,.1); add(240,pop(140,900,.14),1.4,0,.2); add(240,splat(.5,600),1.2,0,.2); add(240,thud(.6,48,1.5),1.2,0,.25); [add(242+1.5*i,bubble(.4+.5*R.random()),.30,R.random()-.5,.2) for i in range(9)]; add(242,fade(lp(nse(.5),900)*np.exp(-T(.5)*4),.01,.05)*3,.5,0,.2)
# muscle
add(256,saw(.95,18,30),1.1,0,.12); [add(257+2.6*i,rip(.12),.55,R.random()-.5,.1) for i in range(10)]; [add(259+4*i,crunch(),.45,R.random()-.5,.1) for i in range(6)]
add(284,fade(stretch(.42,30,100),.01,.01),.9,0,.1); add(284,fade(sweep(260,1600,.40,1.6),.01,.004),.34,0,.1)
# POP
add(296,cork(),1.6,0,.3); add(296,thud(1.2,38,1.6),1.4,0,.4); add(296.6,boom(1.3,40),.9,0,.3); add(297,splat(.5,700),1.0,.1,.2); add(299,ouch(.5,600),.42,.3,.3); [add(300+2*i,bubble(.45+.7*R.random()),.24,R.random()*1.4-.7,.2) for i in range(16)]; add(312,heart(),.7,0,.2); add(328,heart(),.7,0,.2)
add(339,whoosh(.25,1800,400,.3),.45,0,.2); add(341,fade(slidew(300,90,.9),.02,.2),.24,0,.4); add(346,heart(),.8,0,.25); add(362,heart(),.8,0,.25)
# hat
add(371,whoosh(.4,300,2400,.9),.4,0,.2); add(372,fade(slidew(1500,480,.36),.01,.02),.22,0,.2); add(383,thud(.3,96,1.2),1.0,0,.15); add(383,splat(.26,900),.75,0,.12); add(384,boing(190,.5),.34,0,.15); add(388,shimmer(.8,2200,8000,26,True),.18,0,.5); add(398,whoosh(.45,300,1500,.7),.35,.6,.2); add(408,squeak(.95),.26,.5,.15); [add(f,card(.03,2600,200),.4,p,.1) for f,p in ((422,-.3),(422.6,.4))]; add(424,bell(1318,.9,((1,1),(2.3,.5)),6),.32,0,.4); add(430,smooch(.28),.55,.4,.2)
# flood
add(452.0,fade(bp(nse(1.25),200,1700)*np.interp(T(1.25)/1.25,[0,.2,1],[.3,1,.7]),.03,.1),.55,0,.2); add(452.0,fade(sweep(110,330,1.2),.05,.05),.42,0,.2); [add(453.0+1.3*i,bubble(.35+.028*i),.30,R.random()-.5,.2) for i in range(26)]; add(458.0,heart(),.7,0,.2); add(474.0,heart(),.7,0,.2)
# platelets, then threads
[add(490.0+34*(i/30.)**.85,pop(260+14*i,560+26*i,.045),.40,R.random()*1.4-.7,.15) for i in range(30)]; [add(490.0+34*(i/12.)**.85,squish(.09),.35,R.random()-.5,.1) for i in range(12)]; [add(523.0+1.1*i,norm(np.sin(2*np.pi*(420+32*i)*T(.16))*np.exp(-T(.16)*26)),.20,(-1)**i*.5,.2) for i in range(20)]; add(544.0,thud(.3,110,.8),.9,0,.15); add(544.0,boing(150,.4),.4,0,.15)
# swelling
add(550.0,whoosh(.2,900,3000,.5),.35,0,.2); add(551.0,fade(stretch(1.25,8,34),.05,.05),.55,0,.15); add(551.0,fade(slidew(80,230,1.25),.05,.05),.34,0,.2); [add(552.0+8.4*i,heart(),.75,0,.2) for i in range(5)]; add(570.0,ouch(.4,420),.28,.2,.2)
# rebuilding
add(587.0,whoosh(.2,900,4000,.5),.35,0,.2); [add(590.0+1.5*i,pop(300+24*i,700+48*i,.045),.28,R.random()*1.2-.6,.15) for i in range(16)]; add(614.0,fade(sweep(180,560,1.2),.1,.1),.22,0,.3); [add(614.0+3*i,bell(523*2**([0,2,4,5,7,9,11,12,14,16,17,19][i]/12.),.35),.15,0,.35) for i in range(12)]; add(650.0,fade(slidew(420,1250,.7),.05,.05),.22,0,.3); add(670.0,bell(2093,1.),.42,.1,.5); add(670.0,bell(1568,1.),.32,0,.5)
add(664.0,fade(bp(nse(.9),260,5000)*np.exp(-T(.9)*4.5),.002,.1),.9,0,.3); add(664.0,thud(.5,66,1.),.85,0,.3); [add(678.0+1.7*i,bubble(.4+.8*R.random()),.22,R.random()*1.4-.7,.2) for i in range(14)]; add(698.0,giggle(.75),.18,-.6,.25); add(712.0,squeak(1.15),.18,-.4,.2)
# 112.5 bpm, 45 beats, first at frame 8
P.update(acc=21,sax=66,gtr=25,dbass=32,fdl=40)
CH=[('D2',['F3','A3','D4']),('A2',['G3','A3','C#4']),('D2',['F3','A3','D4']),('G2',['G3','Bb3','D4'])]
for B in range(45):
    f=8+B*16.; love=B<2 or B>=41; dark=2<=B<18; hang=18<=B<22; hat=22<=B<27; work=27<=B<33; sw=33<=B<36; fix=36<=B<41
    b,c=CH[(B//2)%4]
    if love: n('dbass',b if B%2==0 else N[b]+7,f,10,88); n('acc',c,f+8,4,58); n('gtr',c,f+4,4,50); [n('fdl',p,f+o,d,84) for p,o,d in ([(('D5'),0,6),(('F5'),6,2),(('E5'),8,8)],[(('C#5'),0,6),(('E5'),6,2),(('D5'),8,8)],[(('A4'),0,6),(('D5'),6,2),(('F5'),8,8)],[(('G5'),0,6),(('F5'),6,2),(('E5'),8,8)])[B%4]]
    if dark:
        r=(B-2)//2; k_=B-2; n('bass',N['D2']+(0,1,3,4,5,6,7,8)[r],f,14,96); n('trem',[N['D3']+r,N['Ab3']+r],f,16,54+4*k_); dr(36,f,92); [dr(42,f+j*4,40+3*k_) for j in range(4)]; [n('pizz',N['D4']+[0,1,6,1][j]+r,f+j*4,3,62+2*k_) for j in range(4)]
        if k_>=5: [n('tuba',N['D2']+r,f+j*8,5,86) for j in (0,1)]; dr(38,f+8,70+2*k_)
        if k_>=10: [dr(41,f+j*4,50+3*(k_-10)) for j in range(4)]; n('tpt',[N['D4']+r,N['Ab4']+r],f+8,5,70+2*k_)
    if hang: n('choir',[['D3','Ab3','D4'],['Eb3','A3','D4']][B%2],f,16,52); n('timp','D2',f,8,56); (n('cel',['D6','Ab5','F5','Eb5'][B-18],f,8,56))
    if hat:
        q=B-22; w=[('D2','A2'),('G2','D3'),('C3','G2'),('F2','C3'),('A1','E2')][q]; n('dbass',w[0],f,7,100); n('dbass',w[1],f+8,6,92); dr(51,f,62); dr(51,f+8,58); dr(51,f+13.3,46); dr(42,f+8,54)
        n('mute',[['F4','A4','C5'],['F4','B4'],['E4','Bb4'],['Eb4','A4'],['C#4','G4']][q],f+5.3,3,74); [n('sax',p,f+o,d,94) for p,o,d in [[],[('A4',0,5),('C5',5.3,3),('D5',8,7)],[('F5',0,5),('D5',5.3,3),('C5',8,6),('A4',13.3,3)],[('C5',0,8),('Bb4',8,4),('A4',13.3,3)],[('E5',0,3),('E5',8,7)]][q]]
    if work:
        r=B-27; n('bass',N['D2']+[0,0,3,3,5,7][r],f,8,94); n('bass',N['D2']+[0,0,3,3,5,7][r]+12,f+8,4,80); dr(36,f,96); dr(38,f+8,74); [dr(42,f+j*4,(56,34,48,36)[j]) for j in range(4)]; [n('mar',N['D4']+[0,3,7,10][j]+[0,0,3,3,5,7][r],f+j*4,3,66) for j in range(4)]; n('strings',[N['D3']+[0,0,3,3,5,7][r],N['A3']+[0,0,3,3,5,7][r]],f,16,56)
    if sw: r=B-33; n('trem',[N['D3']+r*2,N['Ab3']+r*2],f,16,64+10*r); n('bass',N['D2']+r*2,f,14,96); dr(36,f,90); dr(36,f+8,80); [dr(41,f+j*4,56+8*r) for j in range(4)]
    if fix:
        r=B-36; b2,c2=[('D2',['F#3','A3','D4']),('A2',['G3','A3','C#4']),('B2',['F#3','B3','D4']),('G2',['G3','B3','D4']),('A2',['G3','A3','E4'])][r]; n('dbass',b2,f,8,88); n('strings',c2,f,16,62); [n('harp',N[c2[j%3]]+12*(1+j//3),f+j*2.6,4,60) for j in range(6)]; dr(76,f,50); dr(42,f+4,40); dr(42,f+12,40)
n('hit',['D3','Ab3','D4'],88,6,112); n('hit',['D3','G3','Eb4'],208,6,122); n('hit',['D2','Ab2','D3'],240,8,122); n('timp','D2',240,12,120); n('hit',['D2','Ab2','D3','Eb3'],296,10,127); n('timp','D2',296,16,127); dr(49,296,108,40); n('hit',['F3','A3','C4'],383,4,96); n('mute',['Db4','G4'],424,5,100); n('timp','D2',552,10,112); n('glock',['D6','F#6','A6'],657,8,88); [dr(38,280+j*2,40+9*j) for j in range(8)]
M=np.zeros((L,2)); al=sorted(ev)
for g_ in (al[:12],al[12:]): render(g_,'out/mus.wav'); mus,_=sf.read('out/mus.wav'); q=min(L,len(mus)); M[:q]+=mus[:q]
M/=np.abs(M).max(); M*=.72
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.62/(1+1.6*e))[:,None]+o*.75; x=x*np.interp(np.arange(len(x))/SR*30,[0,28,34,286,300,340,372,452,552,588,664,720],[1.5,1.5,1.1,1,1,1.2,1.35,1.2,1.2,1.4,1.8,1.8])[:,None]

VO=[(2,'v00'),(46,'v01'),(103,'v02'),(170,'v03'),(206,'v04'),(236,'v05'),(258,'v06'),(297,'v07'),(376,'v08'),(404,'v09'),(453,'v10'),(489,'v11'),(552,'v12'),(589,'v13'),(672,'v14')]
from scipy.signal import resample_poly
vo=np.zeros(L)
for f,nme in VO:
    a,sr=sf.read(f'/home/claude/tts/{nme}.wav'); a=resample_poly(a,2,1); a=hp(a,90); a=np.tanh(a/np.abs(a).max()*2.2)/np.tanh(2.2); i=int(f*FR); m=min(len(a),L-i); vo[i:i+m]+=a[:m]
env_=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); duck=1/(1+7*np.clip(env_,0,.25))
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
for tag,x in (('mix',x),('mix_vo',x*duck[:,None]*.72+vo[:,None]*.50*np.abs(x).max())):
  g=1.
  for _ in range(7):
    y=np.tanh(x*g/.84)*.84; sf.write(f'out/{tag}.wav',y,SR,subtype='PCM_16'); I,p=meas(f'out/{tag}.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
  print(tag,'LUFS',I,'peak',p,'gain',round(g,2)); y=y[:len(y)//48000*48000]; r=np.sqrt((y.reshape(-1,48000,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
