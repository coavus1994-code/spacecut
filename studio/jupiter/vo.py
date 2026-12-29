import numpy as np, jvo
from supertonic import TTS
from scipy.io import wavfile
t=TTS(); st=t.get_voice_style('M3')
for i,(t0,x) in enumerate(jvo.T):
    w,d=t.synthesize(x,st,total_steps=20,speed=.80,lang='en'); w=np.asarray(w).ravel(); e=np.abs(w)>.025*np.abs(w).max(); a,b=np.where(e)[0][[0,-1]]; w=w[max(0,a-400):b+2200]; r=np.sqrt((w[np.abs(w)>.02]**2).mean()); w=w/r*.13; w=np.tanh(w*1.0); wavfile.write(f'v{i}.wav',44100,(np.clip(w,-1,1)*32767).astype(np.int16)); nx=jvo.T[i+1][0] if i+1<len(jvo.T) else 48; print(f'{t0:5.2f} {len(w)/44100:.2f} gap {nx-t0-len(w)/44100:.2f}  {x}')
