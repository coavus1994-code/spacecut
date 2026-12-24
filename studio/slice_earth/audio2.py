import numpy as np,json,cv2
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import tl
from tl import T,Tn,BT,LEAD,LEN
SR=44100;NOUT=tl.N;N=int(NOUT/30*SR); rng=np.random.default_rng(5)
R=dict(r1=(45,62,72,128,135),r2=(135,147,148,231,240),r3=(240,250,280,337,345),r4=(345,353,383,428,435),r5=(435,443,473,531,540),r6=(540,548,592,697,810)); BH0,BH1,POP=688,772,782
bus={k:np.zeros((N+SR*3,2)) for k in('sfx','mus','sub','tmp')}
def add(x,t,g=1.,pan=0.,b='sfx'):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    a=(pan+1)*np.pi/4; y=x if x.ndim==2 else np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2; j=min(len(y),len(bus[b])-i); bus[b][i:i+j]+=y[:j]*g
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(hi,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
ns=lambda d:rng.normal(size=int(d*SR)); tt=lambda d:np.arange(int(d*SR))/SR; ramp=lambda d:np.linspace(0,1,int(d*SR))
def sweep(d,f0,f1,q=.5):
    n=ns(d); u=np.linspace(0,1,len(n)); c=f0*(f1/f0)**u; o=np.zeros(len(n))
    for f in np.geomspace(min(f0,f1)*.7,max(f0,f1)*1.4,9): o+=bp(n,f*(1-q*.35),f*(1+q*.45))*np.exp(-(np.log2(c/f)/.45)**2)
    return o
def swish(d=.17,b=1.): t=ramp(d); return sweep(d,900*b,4200*b)*np.sin(np.pi*t**.7)**2*2.0
def shing(d=1.1,f=2300):
    t=tt(d); o=0
    for r,a,dc in((1,.6,.5),(1.52,.5,.42),(2.31,.42,.3),(3.17,.3,.22),(4.6,.22,.14),(5.9,.15,.10)): o=o+a*np.sin(2*np.pi*f*r*t+rng.random()*6)*np.exp(-t/dc/.55)
    return (o*np.minimum(1,t/.004)+hp(ns(d),5000)*np.exp(-t/.03)*.5)*.3
def crunch(d=.28,b=1.):
    t=tt(d); o=bp(ns(d),300*b,2600*b)*np.exp(-t/.05)*1.1+lp(ns(d),420)*np.exp(-t/.045)*2.2
    for _ in range(26): i=int(rng.random()**1.6*d*.8*SR); c=bp(ns(.012),900*b,6500)*np.exp(-tt(.012)/.0025); j=min(len(c),len(o)-i); o[i:i+j]+=c[:j]*rng.uniform(.4,1.6)
    return o*.6
def thunk(f=170,d=.3,hard=1.): t=tt(d); return np.sin(2*np.pi*f*t*(1+.35*np.exp(-t/.012)))*np.exp(-t/.07)*.9+np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.028)*.45+bp(ns(d),500,3500)*np.exp(-t/.007)*hard*.8
def boom(f=52,d=1.2): t=tt(d); return np.sin(2*np.pi*(f*t+1.9*(1-np.exp(-t/.05))))*np.exp(-t/.32)+lp(ns(d),160)*np.exp(-t/.12)*1.2
def squelch(d=.35): t=tt(d); return bp(ns(d),180,900)*np.sin(np.pi*np.minimum(1,t/d))**1.5*(.6+.4*np.sin(2*np.pi*(26*t+20*t*t)))*1.4
def whole(t,g=1.): add(boom(60,.7),t,.42*g,0,'sub'); add(shing(.7,3300),t,.10*g)
# hook: fast-forward of the pour
add(swish(.16),0,.5); add(shing(.8,2600),.02,.30); add(boom(55,.9),.07,.55,0,'sub'); d=.93; t=tt(d); add(bp(ns(d),1400,9000)*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.05),.07,.26); add(sweep(.45,400,5200)*ramp(.45)**2,.55,.55); whole(1.0)
# round 1
add(shing(1.5,1700),Tn('r1',4),.45,.5); d=1.05; t=tt(d); add(sweep(d,180,1500)[:len(t)]*(t/d)**2.4,Tn('r1',1),.55,.4); add(np.sin(2*np.pi*np.cumsum(60+70*(t/d)**2)/SR)*(t/d)**2*.5,Tn('r1',1),.5,0,'sub')
add(swish(.42,.55),Tn('r1',29.5),1.7,0); add(shing(1.6,2300),Tn('r1',35),.65,-.3); add(crunch(.5,.7),Tn('r1',35),1.25); add(boom(46,1.0),Tn('r1',35),.95,0,'sub'); add(squelch(.6),T(72),.55,.15)
_kc={}
def knock(f):
    q=int(np.log2(f/60)*6); c=_kc.setdefault(q,[])
    if len(c)<6: ff=60*2**(q/6)*rng.uniform(.96,1.04); d=min(.22,28/ff+.03); t=tt(d); c.append((np.sin(2*np.pi*ff*t)*np.exp(-t/(6/ff+.006))+.5*np.sin(2*np.pi*ff*2.4*t)*np.exp(-t/(2.4/ff+.003))+bp(ns(d),min(ff*2,9000),min(ff*7,18000))*np.exp(-t/.004)*.55)*.5)
    return c[rng.integers(len(c))]
def hits(k,lo,hi,dens,g,lim):
    a=R[k]; h=np.load(f'geo/hit_{k}.npy'); h=h/np.percentile(h[1:],97); n=a[3]-a[2]
    for f in range(1,min(n,len(h))):
        for _ in range(min(int(dens*min(h[f],1.3)),lim)): add(knock(np.exp(rng.uniform(np.log(lo),np.log(hi)))),T(a[2]+f+rng.random()),g*rng.uniform(.25,1.)*(.35+.65*min(h[f],1)),rng.uniform(-.7,.7),'tmp')
def rewind(k):
    a=R[k]; i0,i1=int(T(a[2])*SR),int(T(a[3])*SR); e4=T(a[4]-1)+1/30; d=int((e4-T(a[3]))*SR); x=bus['tmp'][i0:i1][::-1]; y=x[np.linspace(0,len(x)-1,d).astype(int)]*.55; u=np.linspace(0,1,d)[:,None]; w=np.resize(sweep(d/SR+.001,5200,700),d)[:,None]*np.sin(np.pi*u)*.45
    add(y*np.minimum(1,(1-u)*12)+w,T(a[3]),.9); whole(e4,.9); add(swish(.12,1.5)[::-1],e4-.12,.5)
for f,g,p in((85,1.0,.35),(96,.95,-.3),(112,.35,-.3)): add(thunk(95,.5,.7),T(f),g,p,'tmp'); add(boom(48,.8),T(f),.5*g,0,'sub')
rewind('r1')
# round 2: ten chops that keep getting closer
add(shing(.8,2100),Tn('r2',3),.3,.4); G2=np.r_[15,np.diff(BT['r2'])]
for i,b in enumerate(BT['r2']):
    t=Tn('r2',14+b); g=min(1.,(G2[i]/9)**.35); add(swish(np.clip(G2[i]/30*.8,.10,.26),.8+.07*i),t-np.clip(G2[i]/30*.5,.06,.17),1.0*g,.5-.1*i); add(crunch(.24,.8+.06*i),t,1.05*g,.5-.1*i); add(thunk(150*2**([0,2,4,5,7,9,11,12,14,16][i]/12),.26),t,.72,.5-.1*i); add(boom(62+3*i,.5),t,.45*g,0,'sub')
h=np.load('geo/hit_r2x.npy'); h=h/np.percentile(h[1:],97)
for f in range(3,len(h)):
    for _ in range(min(int(6*min(h[f],1.3)),8)): add(knock(np.exp(rng.uniform(np.log(110),np.log(420)))),Tn('r2',14+f+rng.random()),.38*rng.uniform(.25,1.)*(.35+.65*min(h[f],1)),rng.uniform(-.7,.7),'tmp')
R['r2x']=0
def rew2():
    i0,i1=int(Tn('r2',14)*SR),int(Tn('r2',141)*SR); d=int(9/30*SR); x=bus['tmp'][i0:i1][::-1]; y=x[np.linspace(0,len(x)-1,d).astype(int)]*.55; u=np.linspace(0,1,d)[:,None]; w=np.resize(sweep(.301,5200,700),d)[:,None]*np.sin(np.pi*u)*.45; e=Tn('r2',150); add(y*np.minimum(1,(1-u)*12)+w,Tn('r2',141),.9); whole(e,.9); add(swish(.12,1.5)[::-1],e-.12,.5)
rew2(); del R['r2x']
# flurries: one sound per cut, gaps shrink until the cuts melt into a buzz
gate=[]
for k in('r3','r4','r5','r6'):
    B=BT[k]; J=len(B); G=np.r_[B[1]-B[0],np.diff(B)]; vol=dict(r3=1.0,r4=.95,r5=.9,r6=.9)[k]
    add(shing(.7,2300),Tn(k,1),.25,-.4)
    for j,b in enumerate(B):
        t=Tn(k,LEAD[k]+b); g=G[j]; a=float(np.clip((g/6.)**.55,.13,1.))*vol; u=j/(J-1); pan=float(np.clip((.55 if j%2 else -.55)+rng.normal()*.2,-.8,.8)); d=float(np.clip(g/30*.85,.045,.24)); br=.75+.95*u
        add(swish(d,br*rng.uniform(.92,1.08)),t-d*.6,1.05*a,pan)
        if g>1.2 or j%2==0: add(crunch(float(np.clip(g/30*.9,.04,.24)),.85+1.0*u),t,.95*a,pan*.6)
        if g>1.5: add(thunk(140*2**(min(24,j*{'r3':1.2,'r4':.8,'r5':.7,'r6':.55}[k])/12),.20),t,.55*a,pan*.4); add(boom(58+20*u,.40),t,.50*a,0,'sub')
        elif j%3==0: add(thunk(420*2**(u),.08),t,.30*a,pan)
        if g>2.2 and j%2==0 or (g<=2.2 and rng.random()<.12): add(shing(.5,rng.uniform(1900,3800)),t,.30*max(a,.35),pan)
    d=(B[-1])/30+.05; t=tt(d); u=t/d; oc={'r3':1.,'r4':1.4,'r5':1.9,'r6':2.6}[k]; ris=sweep(d,260,7000)[:len(t)]*u**3*.55+np.sin(2*np.pi*np.cumsum(100*2**(u**1.5*oc))/SR)*u**2.5*.18; add(ris*np.minimum(1,(d-t)/.02),Tn(k,LEAD[k]),.85); gate.append((Tn(k,LEAD[k]+B[-1])+.05,Tn(k,LEN[k])))
drop=[]
for k in('r3','r4','r5','r6'): a=R[k]; drop.append((k,T(a[2])))
for k,t0 in drop: add(crunch(.55,.65),t0,1.15,0,'tmp'); add(boom(48,1.4),t0,1.0,0,'sub')
hits('r3',130,520,16,.42,26); add(squelch(.5),T(286),.35); rewind('r3')
hits('r4',330,1300,48,.26,75); rewind('r4')
# round 5: bullet time
d=T(531)-T(473); t=tt(d); u=t/d
add(sweep(.55,6500,260)*(1-ramp(.55))**.7,T(473),1.15); add(boom(40,1.8),T(473),.9,0,'sub')
pad=sum(np.sin(2*np.pi*f*t*(1-.02*u)+k)*a for k,(f,a) in enumerate(((73.4,.5),(110,.38),(146.8,.30),(220.5,.18),(293.9,.12)))); add(pad*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.1),T(473),.34)
for _ in range(420): f_=np.exp(rng.uniform(np.log(1800),np.log(7000))); q=tt(.18); add(np.sin(2*np.pi*f_*q)*np.exp(-q/.035)*.5,T(474)+rng.random()**1.3*d*.97,.055*rng.uniform(.3,1.),rng.uniform(-.9,.9),'tmp')
hum=bp(ns(d),120,700)*(.55+.45*np.sin(2*np.pi*2.0*t))*np.minimum(1,t/.4); add(hum,T(473),.35)
add(sweep(.42,240,6200)*ramp(.42)**2,T(527),.95); rewind('r5')
# round 6: sand
h=np.load('geo/hit_r6.npy'); h=np.convolve(h,np.ones(5)/5,'same'); h=np.r_[h[:63],h[78:]]; h=h/h.max(); n=BH1-592-15; e=np.interp(np.arange(int(n/30*SR))/SR*30,np.arange(len(h)),h,right=0)
for p in(-.6,.6): z=ns(n/30+.1)[:len(e)]; add((bp(z,2200,12000)*.8+bp(z,600,2200)*.35)*e**1.3,T(592),.62,p)
gr=np.zeros(len(e)); ix=rng.integers(0,len(e)-60,9000); ix=ix[rng.random(len(ix))<e[ix]]; gr[ix]=rng.normal(size=len(ix)); add(bp(gr,2500,14000)*3.2,T(592),.5)
# black hole
d=T(BH1)-T(BH0)+.05; t=tt(d); u=t/d; dr=np.sin(2*np.pi*np.cumsum(38+34*u**2)/SR)*.6+np.sin(2*np.pi*np.cumsum(57+80*u**2.4)/SR)*.3; add(dr*np.minimum(1,t/.4),T(BH0),.62,0,'sub')
sw=sweep(d,260,3600,.8)[:len(t)]*(u**1.5); ph=np.cumsum(1.2+9*u**2)/SR*2*np.pi; add(np.stack([sw*(.6+.4*np.sin(ph)),sw*(.6-.4*np.sin(ph))],1),T(BH0),1.05); add(shing(1.6,900)[::-1],T(BH0)-1.0,.3)
add(sweep(.33,5000,300)*(1-ramp(.33)),T(BH1),.45); add(boom(44,1.4),T(POP),1.1,0,'sub'); add(crunch(.25,.6),T(POP),.35)
for i,f in enumerate((1046.5,1318.5,1568,2093,2637)): t=tt(.9); add(np.sin(2*np.pi*f*t)*np.exp(-t/.22)*.22+np.sin(2*np.pi*f*2.01*t)*np.exp(-t/.1)*.08,T(POP)+.05+i*.05,.7,-.5+.25*i)
add(swish(.16)[::-1],NOUT/30-.16,.35)
# pulse
def kick(): t=tt(.3); return np.sin(2*np.pi*(46*t+5.5*(1-np.exp(-t/.022))))*np.exp(-t/.11)
def hat(d=.05): return hp(ns(d),7500)*np.exp(-tt(d)/.012)
root=dict(r1=36,r2=36,r3=39,r4=41,r5=43,r6=46)
for k,t0,t1 in(('r1',T(67)+.3,T(134)),('r2',Tn('r2',95),Tn('r2',141)),('r3',T(280),T(337)),('r4',T(383),T(428)),('r6',T(592),T(686))):
    for i in range(int((t1-t0)/.5)+1):
        q0=t0+i*.5
        if q0>t1-.1: break
        if i: add(kick(),q0,.45,0,'mus')
        add(hat(),q0+.25,.13,.2,'mus'); fq=440*2**((root[k]-69)/12); t=tt(.42); s_=np.tanh(2.2*np.sin(2*np.pi*fq*t)+.5*np.sin(4*np.pi*fq*t))*np.exp(-t/.16)*np.minimum(1,t/.006); add(lp(s_,520),q0+.25,.32,0,'mus')
bus['sfx']+=bus.pop('tmp')*1.15
ir=(rng.normal(size=(int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/SR/.20)[:,None]); ir=lp(hp(ir,250),6500); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(bus['sfx'][:,c],ir[:,c])[:len(bus['sfx'])] for c in(0,1)],1)
m=bus['sfx']+w*.16+bus['sub']*.85+bus['mus']*.80; tail=m[N:]; m=m[:N]; k=int(.6*SR); m[:k]+=tail[:k]*np.linspace(1,0,k)[:,None]*.6; m=hp(m,28)*.80
gt=np.ones(len(m))
for a_,b_ in gate:   # a breath of silence right before each collapse
    i,j=int(a_*SR),int(b_*SR); r_=int(.03*SR); gt[i:j]=.10; gt[i-r_:i]=np.linspace(1,.10,r_)
m*=gt[:,None]
def env(x,n): return cv2.dilate(np.abs(x).max(1).astype(np.float32)[:,None],np.ones((n,1)))[:,0]
def smooth(g,n): return np.convolve(np.pad(g,(n//2,n//2),'edge'),np.ones(n)/n,'valid')
e=env(m,441); m=m*smooth(np.where(e>.60,(.60+(e-.60)*.30)/np.maximum(e,1e-6),1.),441)[:,None]
m=np.clip(m*smooth(np.minimum(1,.80/np.maximum(env(m,265),1e-6)),265)[:,None],-.84,.84)
f=int(.004*SR); m[-f:]*=np.linspace(1,0,f)[:,None]; m[:f]*=np.linspace(0,1,f)[:,None]
wavfile.write('mix2.wav',SR,(m*32767).astype(np.int16)); print('ok',len(m)/SR,np.abs(m).max())
