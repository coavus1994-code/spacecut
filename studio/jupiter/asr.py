import numpy as np
from faster_whisper import WhisperModel
from scipy.io import wavfile
from scipy.signal import resample_poly
sr,x=wavfile.read('mix.wav'); x=resample_poly(x.mean(1)/32768.,1,3).astype(np.float32); m=WhisperModel('base.en',device='cpu',compute_type='int8'); s,_=m.transcribe(x,word_timestamps=True)
for a in s: print(round(a.start,2),a.text,[(w.word.strip(),round(w.start,2)) for w in a.words])
