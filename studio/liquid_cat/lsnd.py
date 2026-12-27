# sound for "100% cat": lounge bass + rising pour, squeaks, glass, meows. all made here. 120 bpm = 15 frames a beat
import re,subprocess
s=open('sfx.py').read().split('# ================================================================== events')[0].replace('NF=1080','NF=270'); exec(s)
sc=open('score.py').read().split('\n'); i0=next(i for i,l in enumerate(sc) if l.startswith('def dr')); exec('\n'.join(sc[:i0+1])); k=next(i for i,l in enumerate(sc) if l.startswith('def render')); m=next(i for i,l in enumerate(sc) if l.startswith('if __name__')); exec('\n'.join(sc[k:m]))
import soundfile as sf
src=open('liquid2.py').read(); g_={}; exec(src[src.index('ROUND=['):src.index('def acting(')],g_); ROUND,HIT,pct_,BREAK=g_['ROUND'],g_['HIT'],g_['pct_'],g_['BREAK']; HF=[a+HIT[k][0] for k,a,b in ROUND]
def groove(a,b,tr=0,v=74,st=7.5):
    bs=['D2',None,'F2','G2',None,'A2','C3','A2']; mel=['A4','C5',None,'D5',None,'C5','A4','G4']; f=a; i=0
    while f<b-.5:
        if bs[i%8]: n('bass',N[bs[i%8]]+tr,f,st*.7,v+10); n('pizz',N[bs[i%8]]+tr+12,f,st*.5,v-10)
        if mel[i%8]: n('vib',N[mel[i%8]]+tr,f,st*.8,v-6); n('clar',N[mel[i%8]]+tr-12,f,st*.45,v-26)
        dr(42,f,54 if i%2 else 70); dr(36,f,84) if i%4==0 else None; dr(37,f,66) if i%4==2 else None; f+=st; i+=1
groove(0,60); groove(105,140,2,80,5.); groove(195,224,4,84,3.75)
for h,c,d in((HF[0],['D3','A3','D4','F#4'],7),(HF[1],['E3','B3','E4','G#4'],6),(HF[2],['F#3','C#4','F#4','A#4'],4)): n('hit',c,h,d,112); n('glock',[N[c[-1]]+12,N[c[-1]]+19],h,8,104); n('harp',N[c[0]]+24,h,8,90); dr(49,h,92)
for i,p in enumerate(['A3','G#3','G3','F#3']): n('mute',p,72+i*6,5 if i<3 else 12,92)
n('trem',['D4','F4','G#4','B4'],86,18,74); swell('trem',[(86,40),(104,112)])
for i,p in enumerate(['C5','B4','Bb4','A4','Ab4']): n('xyl',p,147+i*3,2.5,92)
n('bsn','D3',176,4,86); n('bsn','C#3',183,8,86)                 # after the crash: an awkward silence, two little notes
for i in range(18): n('timp',N['D2']+i//3,227+i*2.35,2.2,62+int(2.6*i)); n('brass',[N['D3']+i//2,N['A3']+i//2],227+i*2.35,2.2,60+int(2.8*i)) if i%2==0 else None
n('tuba','D2',227,42,96); swell('tuba',[(227,60),(268,124)])
render([i for i in ev],'out/lm.wav'); mus,_=sf.read('out/lm.wav'); M=np.zeros((L,2)); q=min(L,len(mus)); M[:q]=mus[:q]; M/=np.abs(M).max()
def squeak(p=1.): t=T(.26); f=np.interp(t,[0,.05,.11,.26],[900,1750,1500,820])*p; ph=2*np.pi*np.cumsum(f)/SR; return norm(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph)+.10*nse(.26))*np.interp(t,[0,.008,.12,.26],[0,1,.7,0])
def boing(f0=170,d=.6): t=T(d); f=f0*(1+.55*np.sin(2*np.pi*11*t)*np.exp(-t*3)); ph=2*np.pi*np.cumsum(f)/SR; return norm(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*5)
def pour(d,f0,f1):
    """a glass filling up: bubbles whose pitch climbs with the level"""
    t=T(d); x=.35*bp(nse(d),250,1500); r=np.random.RandomState(int(d*100)); m=int(d*46)
    for _ in range(m): u=r.rand(); i=int(u*(len(x)-2400)); f=f0*(f1/f0)**u*(.8+.5*r.rand()); q=np.arange(2200)/SR; b=np.sin(2*np.pi*(f*q+f*3.*q*q))*np.exp(-q*70)*(.4+.6*r.rand()); x[i:i+2200]+=b*.9
    return fade(norm(x),.03,.03)
add(0,pour(64/30.,240,900),.30,.05,.12); add(0,purr(62/30.,27),.16,0,.05); add(105,pour(38/30.,260,1150),.32,.05,.12); add(203,pour(22/30.,420,1900),.32,.05,.12)
for h,p in zip(HF,(1.,1.12,1.30)): add(h,mew(p,.36),.42,0,.2); add(h,shimmer(.7),.26,0,.4); add(h,pop(500,1500,.09),.35,0,.1)
add(17,pop(500,340,.05),.10,-.1,.1); add(71,squeak(.62),.26,.1,.1); add(76,slidew(520,190,.7),.16,0,.1); add(80,squeak(.5),.20,-.3,.1); add(88,mew(.72,.5),.30,.1,.15); add(92,boing(95,.5),.24,.2,.1); add(100,whoosh(.30,300,2600,.7),.30,0,.1)
add(105,clonk_ if 0 else bell(900,.25,((1,1),(2.31,.6),(3.9,.4)),12.),.22,0,.2); add(147,squeak(.8),.24,.1,.1); add(152,squeak(1.05),.26,-.1,.1); add(156,squeak(1.35),.30,.1,.1); add(158,scream(.95,.30),.22,0,.1)
c=105+BREAK; add(c,glass(1.5,64),.85,0,.35); add(c,thud(.5,60,.8),.85,0,.2); add(c,bp(nse(.10),2500,12000)*np.exp(-T(.10)*40)*3,.55,0,.2); add(c+2,boing(130,.6),.32,0,.12); add(c+10,glass(.7,14,2600,9500),.22,.4,.3); add(c+17,glass(.5,8,2800,9500),.16,-.5,.3)
add(c+9,pop(300,220,.05),.20,0,.1); add(c+20,pop(320,240,.05),.18,0,.1); add(c+26,mew(1.18,.26),.36,0,.2)
add(195,pop(1200,500,.07),.30,.05,.4); add(200,slidew(1900,500,.10),.12,0,.3); add(226,squeak(1.5),.24,0,.1); add(228,whoosh(1.2,90,1100,.92),.50,0,.1); add(230,boom(1.3,42),.45,0,.1); add(232,purr(1.1,20),.34,0,.05); add(236,mew(.60,1.05),.62,0,.18); add(262,whoosh(.28,500,3200,.9),.45,0,.1); add(268.5,pop(900,220,.09),.55,0,.1)
n_=int(1.*SR); t=np.arange(n_)/SR; ir=np.stack([lp(R.normal(size=n_)*np.exp(-t*6),6500) for _ in (0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c_],ir[:,c_])[:len(wet)] for c_ in (0,1)],-1); o=dry+rv*.8; o[:len(o)-L]+=o[L:]; o=o[:L]
e=np.abs(o).max(1); e=np.convolve(e,np.ones(2400)/2400,'same'); x=M*(.60/(1+1.5*e))[:,None]+o*.75
def meas(p): r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
g=1.
for _ in range(6):
    y=np.tanh(x*g/.66)*.66; sf.write('out/lmix.wav',y,SR,subtype='PCM_16'); I,p=meas('out/lmix.wav')
    if abs(I+14.5)<.3: break
    g*=10**((-14.5-I)/20)
print('LUFS',I,'peak',p); r=np.sqrt((y.reshape(-1,1600*5,2)**2).mean((1,2))); print([int(round(20*np.log10(v+1e-6))) for v in r])
