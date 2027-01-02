import sys,os;sys.path.insert(0,'/home/claude/hb')
import numpy as np,film
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;ST={};t=0
for c in film.ORDER:ST[c]=t;t+=film.length(c)/24
D=t+.4;N=int(SR*D);r=np.random.RandomState(4);T=np.arange(N)/SR
FX=np.zeros((N,2));MU=np.zeros((N,2));AM=np.zeros((N,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x);hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def put(B,x,t,g=1,p=0):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:N-i];a=(p+1)*np.pi/4;B[i:i+len(x),0]+=x*g*np.cos(a)*1.3;B[i:i+len(x),1]+=x*g*np.sin(a)*1.3
q=lambda d:np.arange(int(d*SR))/SR
def ev(n,a,d):t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
M=lambda m:440*2**((m-69)/12)
# --- 효과음
def hit(d=.28,f0=170,f1=55,dust=.5):t=q(d);f=f1+(f0-f1)*np.exp(-t/.03);return np.sin(2*np.pi*np.cumsum(f)/SR)*ev(len(t),.002,.07)*1.2+bp(r.randn(len(t)),500,3500)*ev(len(t),.001,.02)*dust
def boom(d=.9):t=q(d);f=42+110*np.exp(-t/.05);return np.sin(2*np.pi*np.cumsum(f)/SR)*ev(len(t),.003,.22)*1.3+lp(r.randn(len(t)),900)*ev(len(t),.002,.09)*1.6
def whoosh(d=.35,a=400,b=2600):
    n=int(d*SR);x=r.randn(n);o=np.zeros(n);k=8
    for i in range(k):w=np.maximum(0,1-abs(np.linspace(0,k-1,n)-i));f=a*(b/a)**(i/(k-1));o+=bp(x,f*.7,f*1.4)*w
    return o*np.hanning(n)**1.3*1.6
def hiss(d=.7,g=1):n=int(d*SR);return bp(r.randn(n),3200,9500)*np.hanning(n)**.6*(.8+.2*np.sin(2*np.pi*31*q(d)[:n]))*g
def voice(f,d,A=((600,1),(1000,.6),(2300,.2)),br=.15,vib=5):
    """f: 음높이 목록. 짧은 짐승 목소리"""
    n=int(d*SR);t=np.arange(n)/SR;ff=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(f)),f)*(1+.02*np.sin(2*np.pi*vib*t)+.012*lp(r.randn(n),40)*6)
    ph=np.cumsum(ff)/SR;s=2*(ph%1)-1+.35*(2*((ph*.5)%1)-1);s+=r.randn(n)*br*2;o=sum(bp(s,a*.8,a*1.25)*g for a,g in A);return o*np.hanning(n)**.5
def chew():
    n=int(.12*SR);k=np.zeros(n)
    for _ in range(7):j=r.randint(0,n-900);k[j:j+700]+=np.sin(2*np.pi*r.uniform(500,1300)*np.arange(700)/SR)*np.hanning(700)*r.uniform(.2,.8)
    return bp(r.randn(n),350,1500)*ev(n,.012,.03)*1.5+k*.35
def chirp(f=3000,d=.09,s=900):t=q(d);return np.sin(2*np.pi*(f*t+s*t*t/d*.5))*np.hanning(len(t))
def pop(f=500,d=.09):t=q(d);return np.sin(2*np.pi*(f*t+f*5*t*t))*ev(len(t),.003,.03)
def boing(f=170,d=.5):t=q(d);return np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t/.15)*np.sin(2*np.pi*13*t)))/SR)*ev(len(t),.004,.16)
def ting(f=2600,d=1.2):t=q(d);return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t/(.35/h))/h for h in (1,1.5,2.76))*np.minimum(1,t/.002)
def scratch(d=.1):n=int(d*SR);return bp(r.randn(n),1800,6500)*np.hanning(n)*(.5+.5*np.sign(np.sin(2*np.pi*95*q(d)[:n])))
def step(g=1):n=int(.07*SR);return (lp(r.randn(n),500)*ev(n,.003,.02)*2+bp(r.randn(n),1500,5000)*ev(n,.004,.018)*.3)*g
def thunder(d=3.2):n=int(d*SR);t=q(d);x=lp(r.randn(n),170)*3*np.exp(-t/.9)*(1+.7*lp(r.randn(n),7)*8);x+=bp(r.randn(n),300,5000)*ev(n,.002,.06)*1.1;return x
def sigh(d=1.1,f=(190,120)):n=int(d*SR);e=np.hanning(n)**.7*np.linspace(1,.35,n);return bp(r.randn(n),300,1400)*e+.1*np.sin(2*np.pi*np.cumsum(np.linspace(*f,n))/SR)*e
def at(c,t):return ST[c]+t
def F(c,t,x,g=1,p=0):put(FX,x,at(c,t),g,p)
# 1막
F('C01',0.02,ting(1900,.5),.05);[F('C01',x,hiss(.5),.05,.3) for x in (.1,.95)];F('C01',1.3,voice((210,330,300,190,140),1.25,((520,1),(900,.8),(2400,.2)),.25),.55,-.2);F('C01',2.7,chew(),.25)
F('C02',0,whoosh(.45,300,3200),.55,.2);F('C02',.02,hit(),.45);F('C02',.56,whoosh(.9,2600,600),.35,.5);F('C02',.58,voice((620,1100,1500,1900),.85,((1300,1),(2600,.7)),.3,11),.28,.5);F('C02',1.72,ting(3100),.22,.7);[F('C02',x,hit(.12,420,260,1),.22,-.2) for x in (1.75,2.05)]
F('C03',.05,hiss(.9),.09,.4);F('C03',1.7,voice((95,110,90),.5,((380,1),(800,.5)),.4),.45,-.4);F('C03',2.6,hiss(.6),.07,.4)
F('C04',.38,whoosh(.25,500,3500),.5,.3);F('C04',.40,hiss(.35),.16,.3);F('C04',.74,hit(.22,300,120,.9),.75);[F('C04',.95+.17*i,voice((300,260),.12,((900,1),(1800,.6)),.5),.10,.3) for i in range(6)];F('C04',1.95,whoosh(.16,500,2500),.5);F('C04',2.08,boom(.6),.75);F('C04',2.1,hit(),.6);F('C04',2.3,boing(260,.7),.20,.3);F('C04',2.35,voice((230,300,180),.8,((520,1),(900,.8)),.25),.30,-.3)
for i in range(9):F('C05',.02+.29*i+r.rand()*.05,hit(.2,r.randint(160,330),r.randint(60,120),.9),.5+.2*r.rand(),r.uniform(-.5,.5));F('C05',.1+.29*i,whoosh(.16,600,2800),.25,r.uniform(-.6,.6))
for i in range(4):F('C05',.25+.62*i,voice((r.randint(130,420),r.randint(200,500)),.2,((700,1),(1500,.6)),.5),.3,r.uniform(-.5,.5));F('C05',.5+.6*i,hiss(.2),.15,r.uniform(-.5,.5))
[F('C06',x,chirp(f,.08,s),.16,.15) for x,f,s in ((.35,3400,700),(.48,3800,-500),(.95,3300,900),(1.06,3900,300),(1.18,3500,800))];[F('C06',1.6+.083*2*i,whoosh(.1,700,1700),.16*(1-.06*i),.1+.08*i) for i in range(10)];[F('C06',1.75+i*.33,chirp(3600+200*i,.1,900),.13,.2+.15*i) for i in range(4)];F('C06',2.6,voice((240,320),.35,((560,1),(1000,.7)),.3),.3,-.4);F('C06',2.75,hiss(.35),.07,0)
F('C07',.06,voice((130,100),.28,((420,1),(900,.4)),.7),.5,-.3);F('C07',1.55,pop(420),.16);F('C07',2.72,voice((170,110),.3,((420,1),(900,.4)),.8),.55,-.2);F('C07',2.75,hiss(.35),.13,.35)
[F('C08',.2+.27*i,step(),.16,-.5) for i in range(12)]
F('C09a',0,boom(.5),.35);F('C09b',0,boom(.5),.35);F('C09c',0,boom(.5),.35);put(AM,lp(hp(r.randn(int(44/24*SR)),700),7000)*np.hanning(int(44/24*SR))**.15,at('C09a',0),.05);put(AM,whoosh(1.9,300,1100),at('C09b',0),.5);[F('C09c',.3+.97*i/2,voice((150,130),.25,((700,1),(1300,.5)),1.6),.28,-.3) for i in range(5)]
[F('C10',.84+.165*i,scratch(.13),.25,-.1) for i in range(7)];F('C10',2.05,ting(2100,.6),.12);F('C10',2.15,voice((150,190,170),.5,((480,1),(950,.5)),.2),.4,.2)
# 2막
[F('C11',.37+.75*i,step(1.5),.3,-.3) for i in range(3)];F('C11',2.5,voice((170,230),.3,((560,1),(1000,.6)),.3),.35,-.3)
F('C12',1.0,chirp(2500,.2,-500),.03,.6)
[F('C13',x,pop(f,.07),.22,p) for x,f,p in ((.03,380,-.3),(.84,460,.3),(1.6,380,-.3),(2.18,460,.3))]
for i in range(8):F('C14',.5*i,pop(330+40*(i%2)),.14);F('C14',.5*i+.47,step(1.7),.34,-.2+.3*(i%2))
F('C14',.05,voice((300,520,480,600),.55,((700,1),(1200,.8),(2500,.2)),.2),.4,-.2);F('C14',2.05,voice((420,560,500),.5,((700,1),(1200,.8)),.2),.35,-.1)
F('C15',.1,voice((260,380),.45,((620,1),(1100,.8)),.3),.35);F('C15',.66,chew(),1.0);[F('C15',.85+.25*i,chew(),.55) for i in range(10)];F('C15',1.5,voice((210,250,230),.6,((380,1),(800,.3)),.1),.3)
[F('C16',t,chew(),g*.9) for t,g in ((.20,.5),(.42,.8),(.62,.5),(.83,.7),(1.17,.4),(1.42,.6),(1.95,.3),(2.33,.45))];F('C16',3.1,sigh(),.9)
F('C17',.3,scratch(.9)*.0+bp(r.randn(int(.9*SR)),300,1500)*np.hanning(int(.9*SR)),.16,.1);F('C18',.5,sigh(.9),.45);F('C19',1.9,ting(3400,.8),.035,.1)
F('C20',0,whoosh(.25,250,900),.3,-.2);F('C20',.05,voice((140,170),.3,((450,1),(900,.5)),.3),.35,-.2);[F('C20',1.75+.24*i,step(1.3),.25*(1-.06*i),.2+.05*i) for i in range(12)]
# 3막
for i in range(11):F('C21',.1+.41*i,step(1.5),.26,-.2+.04*i);
[F('C21',.5+1.0*i,bp(r.randn(int(.12*SR)),600,2500)*np.hanning(int(.12*SR)),.16,0) for i in range(4)];[F('C21',.68+1.0*i,bp(r.randn(int(.1*SR)),600,2500)*np.hanning(int(.1*SR)),.12,0) for i in range(4)]
F('C22',.02,pop(300,.12),.25,-.4);F('C22',.05,voice((260,210),.2,((700,1),(1200,.5)),.4),.3,-.4);F('C22',1.0,lp(r.randn(int(2.2*SR)),110)*np.hanning(int(2.2*SR))*3,.28)
F('C23',.75,hiss(.9),.045,.5);F('C23',1.17,boing(420,.25),.18,-.1);F('C23',1.19,ting(1500,.4),.10)
[F('C24',x,sigh(.9,(260,200)),.25,0) for x in (.3,1.3)];F('C24',2.3,hit(.15,300,150,.8),.2,.2);[F('C24',2.45+.13*i,hit(.07,900,500,1.5),.05,.3) for i in range(6)];F('C24',2.75,hiss(.6),.06,0)
F('C25',.5,voice((700,900,820),.45,((1100,1),(2300,.6)),.4,7),.13,0);F('C25',2.1,whoosh(.15,500,1500),.25);F('C25',2.2,hiss(.45),.12,.1);F('C25',1.95,pop(900,.05),.10)
F('C26',1.0,voice((120,95),.7,((380,1),(800,.4)),.5),.45)
for i in range(4):F('C27',.25+.95*i,voice((150,190,175),.45,((420,1),(950,.6)),.5),.42,-.3);F('C27',.35+.95*i,hiss(.35),.06,.3)
F('C28',2.9,thunder(3),.20,.5);F('C28',1.6,voice((760,640),.3,((1100,1),(2300,.6)),.4,9),.10)
F('C29',.55,voice((190,260,170),.4,((620,1),(1100,.8),(2500,.2)),.3),.6,-.3);F('C29',1.9,voice((200,290,180),.45,((620,1),(1100,.8),(2500,.2)),.3),.65,-.3);[F('C29',x,hit(.08,500,300,1),.2,0) for x in (.35,1.03,1.7,2.4,3.1)]
F('C30',1.3,sigh(.7,(300,240)),.2);F('C30',2.42,whoosh(.3,500,3500),.45);F('C30',2.44,hiss(.8),.28)
F('C31',0,hit(.3,260,70,1),.95);F('C31',.02,boom(.6),.6);F('C31',.2,voice((180,300,240),.9,((620,1),(1100,.9),(2500,.3)),.45),.6,-.2)
for i,x in enumerate((.3,.75,1.2,1.65,2.05)):F('C32',x,voice((130+12*i,190+14*i,160),.42,((430,1),(950,.7),(2400,.2)),.5),.5+.05*i,-.3);F('C32',x+.1,bp(r.randn(int(.3*SR)),150,900)*np.hanning(int(.3*SR)),.3,.1)
F('C32',2.33,thunder(3.6),.62,.1);F('C32',2.36,boom(1.2),.7);F('C32',2.42,whoosh(1.0,300,2600),.55,.3);F('C32',2.45,voice((240,420,380,300),1.3,((680,1),(1200,.9),(2600,.3)),.4),.6,-.2);F('C32',2.8,bp(r.randn(int(1.1*SR)),500,6000)*ev(int(1.1*SR),.05,.28),.22,.2)
F('C33',.0,hit(.4,130,50,1.2),.75);F('C33',.10,hit(.35,150,60,1.2),.5,.3);[F('C33',.35+1.05*i,voice((160,135),.5,((680,1),(1250,.5)),1.8),.24*(1-.1*i),-.3) for i in range(4)]
F('C34',.9,sigh(1.3),.5,-.1);F('C35',2.35,ting(2400,1.6),.05,-.5)
# 4막
F('C36',1.2,chirp(2700,.12,600),.05,-.6);F('C36',1.4,chirp(3000,.12,-500),.05,-.6);F('C36',2.6,chirp(2500,.14,700),.04,.6)
F('C37',.6,bp(r.randn(int(.8*SR)),300,1600)*np.hanning(int(.8*SR)),.25,.2);F('C37',1.5,hiss(.3),.05,.3)
[F('C38',.05+.26*i,chew(),.5) for i in range(15)];F('C38',.9,voice((230,330,310,360),.9,((420,1),(900,.5)),.1),.35)
F('C39',2.0,sigh(1.0),.28,-.2);F('C40',1.0,chew(),.3);F('C40',2.08,pop(300,.06),.3,-.3);F('C40',2.16,pop(360,.06),.3,.3)
F('C42',0,whoosh(.4,400,3600),.7);F('C42',.05,voice((260,420,380),.6,((700,1),(1300,.8)),.4),.55,-.3);F('C42',.05,hiss(.6),.25,.3);F('C42',1.15,hit(),.8)
for i in range(13):F('C43',.02+.29*i+r.rand()*.05,hit(.2,r.randint(160,330),r.randint(60,120),.9),.38+.15*r.rand(),r.uniform(-.5,.3))
[F('C43',.5+.62*i,voice((r.randint(130,420),r.randint(200,500)),.2,((700,1),(1500,.6)),.5),.2,r.uniform(-.5,.3)) for i in range(5)];[F('C43',.2+.415*i,chirp(3500+150*(i%3),.06,700),.12,.3+.04*i) for i in range(9)]
for i in range(16):F('C44',.05+.3*i,lp(hit(.18,r.randint(160,330),80,.9),900),.16*(1-.05*i),.2)
F('C45',1.5,hit(.1,700,500,.8),.2,0);F('C45',2.7,hit(.12,600,420,.8),.28,0);F('C45',2.75,bp(r.randn(int(.18*SR)),2500,7000)*ev(int(.18*SR),.002,.03),.2);F('C45',3.5,chirp(2100,.22,1100),.12)
# --- 바탕 소리
def span(a,b,f=.4):x0=ST[a];x1=ST[b]+film.length(b)/24;return np.clip((T-x0)/f+.5,0,1)*np.clip((x1-T)/f+.5,0,1)
def nz(a,b,s):x=bp(np.random.RandomState(s).randn(N),a,b);return x/x.std()
W1,W2=nz(180,900,1),nz(180,900,2);day=span('C01','C18');out_=1-.0
for c,(w,ph) in enumerate(((W1,0),(W2,.8))):AM[:,c]+=w*(.007*(1+.5*np.sin(T*.9+ph))*np.maximum(day,span('C36','C45')) + .014*span('C12','C13') + .006*span('C18','C23')+.004*span('C33','C35'))
cr=bp(np.sin(2*np.pi*4300*T)*(np.sin(2*np.pi*33*T)>0)*((T*1.55%1)<.42),3500,5200);ng=np.clip((T-ST['C18']-3)/2,0,1)*(1-np.clip((T-ST['C28']-.5)/1.2,0,1))*.9+np.clip((T-ST['C34']-.6)/2,0,1)*np.clip((ST['C36']-T)/.4,0,1)
AM[:,0]+=cr*.016*ng;AM[:,1]+=np.roll(cr,9000)*.013*ng
rn=np.clip((T-ST['C28']-.5)/1.3,0,1)*(1-np.clip((T-ST['C33']-1.4)/2.6,0,1)*.93)*(T<ST['C34']+.4)
AM[:,0]+=lp(nz(600,9000,5),6500)*.045*rn+nz(90,300,7)*.008*rn;AM[:,1]+=lp(nz(600,9000,6),6500)*.045*rn+nz(90,300,8)*.008*rn
pit=span('C24','C26',.2)+span('C30','C30',.2);AM+=(nz(50,140,9)*.010*pit)[:,None]
def bird(t,p,s):[put(AM,chirp(2300+300*r.rand()+200*i,.1,r.choice([-700,800])),t+.14*i,.035*s,p) for i in range(r.randint(2,5))]
for c in ('C01','C03','C07','C08','C11','C12','C13','C17','C36','C37','C39','C44'):bird(at(c,.4+r.rand()),r.uniform(-.8,.8),1);bird(at(c,2.2+r.rand()),r.uniform(-.8,.8),.7)
# --- 음악
def kal(f,d=1.0):t=q(2.2);return (np.sin(2*np.pi*f*t)*np.exp(-t/d)+.35*np.sin(4*np.pi*f*t)*np.exp(-t/.35)+.16*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.07)+bp(r.randn(len(t)),1500,5000)*np.exp(-t/.006)*.25)*np.minimum(1,t/.002)
def mar(f):t=q(.8);return (np.sin(2*np.pi*f*t)*np.exp(-t/.22)+.3*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/.05)+bp(r.randn(len(t)),800,3000)*np.exp(-t/.004)*.3)*np.minimum(1,t/.0015)
def pizz(f,d=.55):
    n=int(d*SR);p=int(SR/f);b=lp(r.randn(p),4200);b=b/abs(b).max();y=np.zeros(n);y[:p]=b
    for i in range(p,n,p):
        m=min(p,n-i);z=y[i-p:i-p+m];zz=np.concatenate([[y[i-p-1] if i-p>0 else 0],z[:-1]]);y[i:i+m]=.985*(.5*z+.5*zz)
    return y*np.exp(-np.arange(n)/SR/.25)
def bass(f):t=q(.5);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t/.1))*np.exp(-t/.2)*np.minimum(1,t/.004)
def pno(f):t=q(3);return sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-t*(.9+.7*h))/h**1.4 for h in range(1,7))*np.minimum(1,t/.003)
def shk(g=1):n=int(.06*SR);return hp(r.randn(n),5000)*np.hanning(n)*g
def drum(f=95):t=q(.3);return np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t/.02)))/SR)*np.exp(-t/.08)+lp(r.randn(len(t)),1500)*np.exp(-t/.008)*.5
def wood():t=q(.08);return (np.sin(2*np.pi*1150*t)+.5*np.sin(2*np.pi*1900*t))*np.exp(-t/.014)
def m(x,t,g,p=0):put(MU,x,t,g,p)
def pad(ms,a,b,g,f=.8,br=6):
    i0,i1=max(0,int((a-f/2)*SR)),min(N,int((b+f/2)*SR));t=T[i0:i1];x=np.zeros((i1-i0,2))
    for n in ms:
        for c in (0,1):
            for det in (-.06,.05,.11):
                ff=M(n+det*(1 if c else -1));ph=r.rand()*6;x[:,c]+=sum(np.sin(2*np.pi*ff*h*t+ph*h)/h**1.6 for h in range(1,br+1))
    e=np.clip((t-a+f/2)/f,0,1)*np.clip((b+f/2-t)/f,0,1);MU[i0:i1]+=x*(e*e*(3-2*e))[:,None]*g
A1=[67,0,64,67,69,0,67,0,64,0,62,64,60,0,0,0];A2=[64,0,62,64,67,0,69,0,72,0,69,67,64,0,62,0];A3=[67,0,64,67,69,0,72,0,76,0,74,72,69,0,71,0];CH=[(48,64,67),(43,62,67),(45,64,69),(41,65,69)]
def playful(t0,t1,st=.214,g=1,inst=mar,tr=0,drums=1,seq=(A1,A2,A1,A3)):
    i=0;t=t0
    while t<t1-.02:
        b=(i//16)%len(seq);n=seq[b][i%16];ch=CH[(i//8)%4]
        if n:m(inst(M(n+tr)),t,.20*g,-.15);m(pizz(M(n+12+tr)),t,.07*g,.25)
        if i%4==0:m(bass(M(ch[0]+tr)),t,.30*g)
        if i%4==2:[m(pizz(M(c+tr)),t,.13*g,.35) for c in ch[1:]]
        if drums:
            m(shk(),t,(.10 if i%2 else .05)*g,.4)
            if i%8==0:m(drum(),t,.35*g)
            if i%8 in(4,7):m(drum(150),t,.20*g,-.3)
            if i%16==14:m(wood(),t,.15*g,.3)
        t+=st;i+=1
    return t
# 1막: C01은 낮게, C02에서 터지고, 새가 오면 뚝 끊김
m(kal(M(60)),at('C01',.0),.2);[m(pizz(M(n)),at('C01',x),.16) for x,n in ((.6,48),(1.0,55),(2.55,48),(2.95,55))]
playful(ST['C02'],ST['C06']-.02,(ST['C06']-ST['C02'])/64)
[m(pizz(M(n)),at('C06',x),.18) for x,n in ((.45,72),(.75,71),(1.05,70))];[m(mar(M(n)),at('C06',1.62+.14*i),.15,.1*i/2) for i,n in enumerate((72,74,76,79,81,84,86,88))];m(pizz(M(48)),at('C06',3.3),.3);m(pizz(M(43)),at('C06',3.65),.3)
playful(ST['C07'],ST['C09a']-.05,(ST['C09a']-ST['C07'])/32,.62,kal,0,0,(A2,A1))
for c,n in (('C09a',60),('C09b',62),('C09c',64)):[m(pizz(M(n+k)),at(c,0),.3) for k in (-12,0,4,7)];m(drum(80),at(c,0),.6);[m(mar(M(n+k)),at(c,.9+.15*j),.14) for j,k in enumerate((7,4,0))]
playful(ST['C10'],ST['C11'],(ST['C11']-ST['C10'])/16,.7,mar,0,1,(A1,));
# 2막
playful(ST['C11'],at('C11',2.35),.214,.8,mar);m(pizz(M(43)),at('C11',2.6),.3);[m(kal(M(n)),at('C12',x),.12) for x,n in ((.6,69),(1.7,72),(2.9,71))];[m(pizz(M(n)),at('C13',x),.2) for x,n in ((.03,57),(.84,60),(1.6,57),(2.18,63))]
playful(ST['C14'],ST['C16']-.25,.1875,.95,mar,2,1,(A3,A1,A3,A2));
def slow(t0,notes,st,g=.17,inst=kal,low=None):
    for i,n in enumerate(notes):
        if n:m(inst(M(n)),t0+i*st,g*(.85+.3*r.rand()),r.uniform(-.2,.2))
        if low and i%4==0:m(inst(M(low[(i//4)%len(low)])),t0+i*st,g*.8)
S1=[76,0,72,76,77,0,76,0,72,0,71,72,69,0,0,0];S2=[72,0,71,72,76,0,77,0,81,0,79,76,74,0,71,0]
slow(ST['C16']+.1,[0,0,69,72,0,71,0,69]+[0]*8,.52);pad([45,57,60,64],ST['C16']+2.6,ST['C17']+1.2,.0035)
L=(ST['C20']-ST['C17'])/32;slow(ST['C17'],S1+S2,L,.16,kal,(45,41,48,43));
for i,c in enumerate(([45,57,60,64],[41,57,60,65],[48,55,60,64],[43,55,59,62])*1):pad(c,ST['C17']+i*8*L,ST['C17']+(i+1)*8*L,.0042)
pad([45,57,60,64],ST['C20'],ST['C21'],.005);m(pno(M(45)),ST['C20'],.3);slow(at('C20',1.7),[69,71,72,76,77,79,81,0],.37,.13)
# 3막
pad([45,52,57],ST['C21'],ST['C22'],.006);pad([44,51,56],ST['C22'],ST['C24'],.0065)
t=ST['C21'];i=0
while t<ST['C23']+1.1:m(pizz(M([45,45,52,45,48,45,52,51][i%8])),t,.16);t+=.29;i+=1
pad([41,53,56,60],ST['C24'],ST['C25'],.006);slow(at('C24',.3),[72,0,71,0,68,0],.42,.12);slow(at('C24',2.4),[65,68,72,77],.16,.14)
pad([45,57,60,64],ST['C25'],ST['C25']+2.0,.005);[m(pizz(M(n)),at('C25',2.15+.25*i),.2) for i,n in enumerate((60,64,67,64,60))];[m(pizz(M(n)),at('C26',.3+.55*i),.22) for i,n in enumerate((48,0,55,0,43)) if n]
t=ST['C27'];i=0
while t<ST['C30']:
    e=min(1,(t-ST['C27'])/10);m(pizz(M([45,52,57,52,44,52,56,52][i%8])),t,.13+.07*e);i+=1
    if i%4==0:m(drum(70),t,.15+.25*e)
    t+=.25
pad([45,52,57,60],ST['C27'],ST['C28'],.006);pad([44,52,56,59],ST['C28'],ST['C28']+2.5,.007);pad([41,53,57,60],ST['C28']+2.5,ST['C29'],.008);pad([43,55,59,62],ST['C29'],ST['C30'],.008)
pad([45,57,64,69],ST['C30'],at('C30',2.4),.006);slow(at('C30',.2),[76,0,72,0,71,0,69],.33,.14);pad([40,52,56,59,64],at('C30',2.4),ST['C31'],.010,.3)
pad([41,53,57,60,65],ST['C31'],ST['C32'],.011,.3);pad([43,55,59,62,67],ST['C32'],at('C32',1.2),.012,.4);pad([44,56,59,64,68],at('C32',1.2),at('C32',2.3),.014,.4)
t=ST['C31'];i=0
while t<at('C32',2.25):m(drum(75 if i%2==0 else 110),t,.35+.3*(t-ST['C31'])/4);t+=.24 if t<ST['C32'] else .16;i+=1
c0=at('C32',2.4);pad([45,57,64,69,76],c0,c0+1.4,.019,.25,8);pad([41,53,60,65,77],c0+1.4,ST['C33']+.3,.018,.4,8)
for x,n in ((0,81),(.45,84),(.9,88),(1.4,89),(1.85,88),(2.3,84)):m(pno(M(n)),c0+x,.34);m(kal(M(n)),c0+x,.16)
for x,n in ((0,45),(1.4,41)):m(pno(M(n)),c0+x,.5);m(drum(60),c0+x,.9)
P=ST['C33'];U=(ST['C36']-P-.5)/32
for i,c in enumerate(([48,55,64,67],[43,55,62,67],[45,57,64,69],[41,57,60,65])):pad(c,P+i*8*U,P+(i+1)*8*U,.0068)
slow(P+.4,A1+A2[:14]+[0,0],U,.25,pno,(48,43,45,41))
# 4막: 같은 선율이 따뜻하게
P=ST['C36'];U=(ST['C40']-P)/48
for i,c in enumerate(([48,55,64,67],[43,55,62,67],[45,57,64,69],[41,57,60,65],[48,55,64,72],[43,59,62,67])):pad(c,P+i*8*U,P+(i+1)*8*U,.007)
slow(P,A1+A2+A3[:12]+[72,0,0,0],U,.25,pno,(48,43,45,41));slow(P,A1+A2+A3[:12]+[72,0,0,0],U,.09,kal)
[m(pizz(M(n)),at('C40',x),.22) for x,n in ((.15,60),(.55,64),(.95,67),(1.35,64))];[m(wood(),at('C40',2.1+.5*i),.16) for i in range(3)];[m(wood(),at('C41',.07+.5*i),.16) for i in range(3)]
playful(ST['C42'],ST['C44']-.01,(ST['C44']-ST['C42'])/32,1,mar,2,1,(A3,A1));n1=MU.copy()
playful(ST['C44'],at('C44',5.2),.17,.75,mar,2,1,(A3,A2));e=np.ones(N);i0,i1=int(ST['C44']*SR),int(ST['C45']*SR);e[i0:i1]=np.linspace(1,.12,i1-i0);MU=n1+(MU-n1)*e[:,None]
pad([44,56,59,63],ST['C45'],ST['C46']-.2,.0055);slow(at('C45',.4),[80,0,75,0,79,0,0,83],.42,.10);[m(pizz(M(n)),at('C46',.3+.17*i),.24) for i,n in enumerate((60,64,67,72))];[m(mar(M(n)),at('C46',1.15),.2) for n in (60,67,76)];m(drum(80),at('C46',1.15),.5)
ir=r.randn(int(1.6*SR),2)*np.exp(-np.arange(int(1.6*SR))/SR/.4)[:,None];ir=np.stack([bp(ir[:,c],250,5200) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda X,g:X+g*np.stack([fftconvolve(X[:,c],ir[:,c])[:N] for c in (0,1)],1)
MU=rev(MU,.30);FX=rev(FX,.14)
# 큰 효과음이 날 때 음악을 살짝 낮춤
d=sosfilt(butter(1,5,fs=SR,output='sos'),np.abs(FX).max(1));d=np.clip(d/.14,0,1);X=MU*.95*(1-.38*d)[:,None]+FX*.92+AM
X[:int(.01*SR)]*=np.linspace(0,1,int(.01*SR))[:,None];X=np.tanh(X*1.55)*.80;print('최고',round(20*np.log10(abs(X).max()),2),'길이',D)
wavfile.write('/home/claude/hb/film.wav',SR,(X*32767).astype(np.int16))
