import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=19.1;N=int(SR*D);r=np.random.RandomState(4);L=np.zeros((N,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x)
def put(x,t,g=1,p=0):
    i=int(t*SR);x=x[:N-i];a=(p+1)*np.pi/4;L[i:i+len(x),0]+=x*g*np.cos(a)*1.2;L[i:i+len(x),1]+=x*g*np.sin(a)*1.2
def env(n,a,d): t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
t=np.arange(N)/SR
def seg(a,b,f=.4): return np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
# 바람
w=bp(r.randn(N),180,900);w/=w.std();L[:,0]+=w*.012*(1+.5*np.sin(t*.9))*seg(0,11.9);w2=bp(r.randn(N),180,900);w2/=w2.std();L[:,1]+=w2*.012*(1+.5*np.sin(t*.9+.8))*seg(0,11.9)
# 귀뚜라미 (밤)
cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*33*t)>0)*((t*1.55%1)<.42);cr=bp(cr,3500,5200);g=np.clip((t-7.6)/2,0,1)*np.clip((11.9-t)/.3,0,1)
L[:,0]+=cr*.022*g;L[:,1]+=np.roll(cr,9000)*.018*g
# 저녁 새
for tt,f,p in [(.9,2300,-.6),(1.05,2600,-.6),(3.9,2100,.7),(5.7,2350,.5),(5.86,2050,.5)]:
    n=int(.13*SR);q=np.arange(n)/SR;put(np.sin(2*np.pi*(f*q+900*q*q*np.sign(f-2200)))*np.hanning(n),tt,.018,p)
# 씹는 소리
for tt,g in [(.20,.5),(.42,1),(.62,.5),(.83,.9),(1.17,.5),(1.42,.8),(1.95,.4),(2.33,.6)]:
    n=int(.12*SR);x=bp(r.randn(n),350,1500)*env(n,.012,.03);k=np.zeros(n)
    for _ in range(7):
        j=r.randint(0,n-900);k[j:j+700]+=np.sin(2*np.pi*r.uniform(500,1300)*np.arange(700)/SR)*np.hanning(700)*r.uniform(.2,.8)
    put(x*1.5+k*.35,tt,.16*g,.05)
# 한숨
n=int(1.15*SR);e=np.hanning(n)**.7*np.linspace(1,.35,n);x=bp(r.randn(n),300,1400)*e+bp(r.randn(n),1500,3200)*e*.35;x+=.10*np.sin(2*np.pi*np.cumsum(np.linspace(190,120,n))/SR)*e;put(x,3.1,.20)
# 꿀 떨어지는 소리
for tt in (3.0,):
    n=int(.09*SR);q=np.arange(n)/SR;put(np.sin(2*np.pi*(520*q+2600*q*q))*env(n,.004,.025),tt,.07,.3)
# 구덩이: 낮은 울림, 흙 부스러기, 쉭
x=lp(r.randn(N),140);x/=x.std();L+=(x*.02*seg(12.0,19,.3))[:,None]
for _ in range(16):
    n=int(.03*SR);put(bp(r.randn(n),900,4200)*env(n,.001,.008),12.35+abs(r.randn())*.35,.10*r.rand(),.25)
n=int(.9*SR);x=bp(r.randn(n),3000,9000)*np.hanning(n);put(x,13.5,.05,-.1)
# 칼림바
def kal(f,g,tt,p=0,d=1.1):
    n=int(2.6*SR);q=np.arange(n)/SR
    x=np.sin(2*np.pi*f*q)*np.exp(-q/d)+.35*np.sin(2*np.pi*f*2.0*q)*np.exp(-q/.35)+.16*np.sin(2*np.pi*f*5.4*q)*np.exp(-q/.07)+bp(r.randn(n),1500,5000)*np.exp(-q/.006)*.25
    x*=np.minimum(1,q/.002);wet.append((tt,x*g,p))
wet=[];M=lambda m:440*2**((m-69)/12)
for tt,m,g in [(.05,69,.5),(.75,72,.45),(1.45,76,.5),(2.15,74,.4),(3.1,72,.35),(4.1,69,.4),
  (5.0,65,.5),(5.02,72,.35),(5.7,76,.45),(6.4,77,.45),(7.1,76,.4),(7.8,72,.35),(8.5,64,.45),(8.52,71,.35),(9.3,74,.4),(10.1,76,.35),(10.9,71,.3),
  (12.15,57,.45),(13.0,64,.35),(13.9,69,.4),(14.6,71,.4),(15.0,72,.45),
  (15.5,65,.5),(15.5,77,.45),(15.85,81,.4),(16.2,84,.45),(16.4,67,.5),(16.55,83,.45),(16.9,79,.45),(17.25,81,.5),(17.3,69,.5),(17.6,84,.5),(17.95,88,.55),(18.3,86,.4)]:
    kal(M(m),g*.17,tt,r.uniform(-.3,.3))
K=np.zeros((N,2))
S=L;L=K
for tt,x,p in wet: put(x,tt,1,p)
# 현악 느낌 패드 (구출에서 부풀어 오름)
def pad(ms,a,b,g):
    q=t;x=np.zeros((N,2))
    for m in ms:
        for c in (0,1):
            for det in (-.06,.05,.11):
                f=M(m+det*(1 if c else -1));ph=r.rand()*6
                x[:,c]+=sum(np.sin(2*np.pi*f*h*q+ph*h)/h**1.6 for h in range(1,7))
    return x*seg(a,b,.7)[:,None]*g
K+=pad([45,57,64],11.9,15.8,.006)+pad([53,57,65,72],15.2,16.7,.010)+pad([55,59,67,74],16.2,17.6,.012)+pad([57,64,69,76],17.0,19.1,.014)
ir=r.randn(int(1.7*SR),2)*np.exp(-np.arange(int(1.7*SR))/SR/.45)[:,None];ir=np.stack([bp(ir[:,c],250,5000) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
K=K+.35*np.stack([fftconvolve(K[:,c],ir[:,c])[:N] for c in (0,1)],1)
S=S+K*.95
# AI 컷 원래 소리 + 무는 순간
raw=subprocess.run(['ffmpeg','-v','error','-i','pull.mp4','-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float);i=int(15.5*SR);a=a[:N-i];f=np.ones(len(a));f[-4800:]*=np.linspace(1,0,4800);S[i:i+len(a)]+=a*f[:,None]*1.5
L=S
n=int(.25*SR);q=np.arange(n)/SR;put(np.sin(2*np.pi*(150*q-180*q*q))*env(n,.003,.06)+bp(r.randn(n),700,3000)*env(n,.001,.02)*.5,15.5+.79,.35,-.1)
S*=np.clip((D-t)/.5,0,1)[:,None]
S=np.tanh(S*1.9)*.72;print('peak',20*np.log10(abs(S).max()))
wavfile.write('snd.wav',SR,(S*32767).astype(np.int16))
