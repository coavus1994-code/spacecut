import numpy as np, sys, subprocess, re
from scipy.io import wavfile; from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
sr,x=wavfile.read('raw.wav'); x=x/32768.
def lufs(y): wavfile.write('/tmp/w/l.wav',sr,(np.clip(y,-1,1)*32767).astype(np.int16)); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run('ffmpeg -nostats -i /tmp/w/l.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr)[-1])
def lim(y,c=.76):
    u=resample_poly(y,4,1,axis=0); g=np.minimum(1,c/np.maximum(np.abs(u).max(1),1e-9)); w=int(.006*sr*4); g=gaussian_filter1d(minimum_filter1d(g,w*2),w/2.2); return resample_poly(u*g[:,None],1,4,axis=0)[:len(y)]
G=1.
for _ in range(4): y=lim(x*G); G*=10**((-14.3-lufs(y))/20)
y=lim(x*G); print(lufs(y),np.abs(y).max()); wavfile.write('mix.wav',sr,(y*32767).astype(np.int16))
