import numpy as np, re
from supertonic import TTS
from scipy.io import wavfile
t=TTS(); st=t.get_voice_style('M3'); L=["You're falling into Jupiter.","There's no ground down there.","Just clouds.","Then, lightning.","And you never land."]
for i,x in enumerate(L):
    w,d=t.synthesize(x,st,total_steps=16,speed=.74,lang='en'); w=np.asarray(w).ravel(); e=np.abs(w)>.012*np.abs(w).max()*2; a,b=np.where(e)[0][[0,-1]]; w=w[max(0,a-400):b+1500]; wavfile.write(f'v{i}.wav',44100,(w/np.abs(w).max()*.9*32767).astype(np.int16)); print(x,round(len(w)/44100,2))
