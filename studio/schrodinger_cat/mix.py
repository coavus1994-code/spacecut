# music + effects -> one master, about -14 LUFS, true peak under -1 dB
import numpy as np, soundfile as sf, subprocess, re, sys
from scipy.signal import butter,sosfilt
SR=48000; FR=1600; L=1080*FR; S={k:sf.read(f'out/mus_{k}.wav')[0] for k in ('low','high','magic','perc')}; fx=sf.read('out/sfx.wav')[0]
def fit(x): y=np.zeros((L,2)); n=min(L,len(x)); y[:n]=x[:n]; t=x[L:]; m=min(len(t),L); y[:m]+=t[:m]; return y
G=dict(low=1.05,high=.95,magic=1.15,perc=.90); mus=sum(fit(S[k])*G[k] for k in S)
def follow(x,a=.004,r=.18):
    e=np.abs(x).max(1); b=e.reshape(-1,96).max(1); o=np.zeros_like(b); y=0.; ka,kr=np.exp(-96/SR/a),np.exp(-96/SR/r)
    for i,v in enumerate(b): y=v+(y-v)*(ka if v>y else kr); o[i]=y
    return np.repeat(o,96)
duck=1/(1+1.1*np.clip(follow(fx)-.25,0,None)); mus*=duck[:,None]
# slow motion: the music sinks under water between the smash and the ghost
def seg(a,b,x0,x1,v0,v1): e=np.ones(L)*v0; i,j=int(x0*FR),int(x1*FR); return e
w=np.zeros(L); i0,i1,i2,i3=[int(q*FR) for q in (250,256,284,293)]; w[i0:i1]=np.linspace(0,1,i1-i0); w[i1:i2]=1; w[i2:i3]=np.linspace(1,0,i3-i2); lpm=sosfilt(butter(4,520,'lowpass',fs=SR,output='sos'),mus,axis=0); mus=mus*(1-w[:,None])+lpm*1.35*w[:,None]
# short breath of silence before the scream and before the palms meet
g=np.ones(L)
for a,b,v in ((566,573.4,.10),(706,708.8,.25)): i,j=int(a*FR),int(b*FR); q=int(.012*SR); g[i:j]=v; g[i-q:i]=np.linspace(1,v,q); g[j-q:j]=np.linspace(v,1,q)
mus*=g[:,None]; x=mus*.92+fx*.62
def comp(x,th=.36,ratio=2.6): e=follow(x,.006,.14); k=np.where(e>th,(e/th)**(1/ratio-1),1.); return x*k[:,None]
def shelf(x,f,db,hi=True):   # RBJ shelf
    A=10**(db/40); w=2*np.pi*f/SR; c,sn=np.cos(w),np.sin(w); al=sn/2*np.sqrt(2); q=2*np.sqrt(A)*al
    b=[A*((A+1)+(A-1)*c+q),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-q)] if hi else [A*((A+1)-(A-1)*c+q),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-q)]; a=[(A+1)-(A-1)*c+q,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-q] if hi else [(A+1)+(A-1)*c+q,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-q]
    return sosfilt(np.array([[*b,*a]])/a[0],x,axis=0)
x=shelf(x,95,-3.2,False); x=shelf(x,2600,1.8); x=shelf(x,6500,2.8); x=comp(x); x=sosfilt(butter(2,28,'highpass',fs=SR,output='sos'),x,axis=0)
def lufs(p):
    r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
def limit(x,c=.80):
    e=np.abs(x).max(1); b=e.reshape(-1,48).max(1); g=np.minimum(1,c/np.maximum(b,1e-6)); g=np.minimum.reduce([np.roll(g,k) for k in range(-6,7)]); k=np.hanning(13); k/=k.sum(); g=np.convolve(np.pad(g,6,mode='wrap'),k,'valid'); return x*np.interp(np.arange(len(x)),np.arange(len(g))*48+24,g)[:,None]
gain=1.
for _ in range(7):
    y=limit(x*gain); sf.write('out/mix.wav',y,SR,subtype='PCM_16'); I,p=lufs('out/mix.wav'); 
    if abs(I+14.2)<.15: break
    gain*=10**((-14.2-I)/20)
print('LUFS',I,'peak',p,'gain',round(gain,2)); e=np.sqrt((y.reshape(-1,FR*15,2)**2).mean((1,2))); print('level per half second (dB):',[int(round(20*np.log10(v+1e-6))) for v in e])
