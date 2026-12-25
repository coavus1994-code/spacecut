# original score for "This Cat Is Alive AND Dead": ALIVE = D major (F#), DEAD = D minor (F), BOTH = the two thirds at once. Frames at 30 fps
import mido, subprocess, numpy as np, random, sys
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; TPB=480; BPM=120; F2T=TPB*BPM/60/30.   # ticks per frame
N={}
for o in range(-1,9):
    for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split()): N[f'{n}{o}']=12*(o+1)+i
for a,b in (('Eb','D#'),('Bb','A#'),('Ab','G#'),('Gb','F#'),('Db','C#')):
    for o in range(-1,9): N[a+str(o)]=N[b+str(o)]
P=dict(pizz=45,strings=48,trem=44,choir=52,ooh=53,cel=8,glock=9,mbox=10,vib=11,mar=12,xyl=13,bell=14,harp=46,timp=47,hit=55,tpt=56,tbn=57,tuba=58,mute=59,horn=60,brass=61,oboe=68,bsn=70,clar=71,picc=72,flute=73,oca=79,halo=94,cello=42,bass=43,vln=40)
PAN=dict(pizz=54,strings=64,trem=60,choir=64,ooh=74,cel=80,glock=84,mbox=78,mar=46,xyl=44,harp=90,timp=58,hit=64,tpt=74,tbn=70,tuba=60,mute=78,horn=48,brass=66,bsn=52,clar=44,picc=76,flute=78,oca=84,bell=84,vib=50,halo=64,oboe=56,cello=72,bass=60,vln=44)
ev={}      # instrument -> [(on,off,pitch,vel)]
cc={}      # instrument -> [(frame,value)] expression swells
def n(ins,p,f,d,v=80):
    for q in (p if isinstance(p,(list,tuple)) else [p]): ev.setdefault(ins,[]).append((f,f+d,N[q] if isinstance(q,str) else q,int(max(1,min(127,v)))))
def swell(ins,pts): cc.setdefault(ins,[]).extend(pts)
def seq(ins,ps,f,step,d=None,v=80,dv=0):
    for i,p in enumerate(ps):
        if p: n(ins,p,f+i*step,d or step*.9,v+dv*i)
def dr(p,f,v=90,d=4): ev.setdefault('drum',[]).append((f,f+d,p,int(max(1,min(127,v)))))
def gliss(ins,a,b,f,d,v=60,scale=(0,2,4,6,7,9,11)):
    lo,hi=min(N[a],N[b]),max(N[a],N[b]); s=[p for p in range(lo,hi+1) if (p-N['D4'])%12 in scale]; s=s if N[a]<N[b] else s[::-1]; [n(ins,p,f+i*d/len(s),d/len(s)*2.2,v) for i,p in enumerate(s)]
R=random.Random(4)
# A/B hook
n('trem',['D3','A3'],0,21,84); swell('trem',[(0,62),(12,96),(20,127),(21,90)])
for f in (5,13): n('timp','D2',f,8,105); n('tuba','D2',f,4,84); dr(76,f+2,60); dr(77,f+4,50)
n('hit','D3',20,10,96); dr(49,20,104,40); dr(36,20,118); n('timp','D2',20,14,118); n('choir',['D3','A3','D4'],20,66,88); n('strings',['D3','A3'],20,64,70)
seq('xyl',['A4','D5'],23,4,3,86); gliss('harp','D4','D6',31,10,64)
n('choir',['F#4'],40,12,96); n('strings',['F#4','A4'],40,12,84); seq('cel',['D5','F#5','A5','D6','F#6'],40,2.2,8,92); n('horn',['D4','F#4'],40,12,74)
n('ooh',['F4','A4','D5'],52,24,104); seq('cel',['D5','F5','A5','D6','F6'],52,2.2,9,86); n('oca','A5',53,8,70); n('oca','F5',61,12,66)
for p,f in (('D2',30),('A2',37),('D2',45),('F2',52),('E2',60),('A2',67),('D2',75)): n('pizz',p,f,6,92); n('bass',p,f,5,70)
seq('bsn',['D3',None,'F3','E3','D3','C#3'],45,5,4,74)
seq('xyl',['A5','G5','F5','E5','D5','C#5','A4'],78,1.3,2,82); n('timp','D2',87,12,122); dr(36,87,122); n('tuba','D1',87,8,96)
# C cats love boxes
n('choir',['D4','F#4','A4','E5'],90,15,104); n('halo',['D5','A5'],90,16,60); gliss('harp','D4','A6',90,9,66); seq('glock',['F#6','A6','D7','E7'],92,3,9,58)
for i in range(4): n('pizz',['C#3','D3'][i%2],97+i*1.8,2,80); n('pizz',['G3','A3'][i%2],97+i*1.8,2,62)
gliss('harp','D4','D7',104,8,72); n('flute','D6',104,8,70); n('timp','D2',116,10,112); n('tuba','D2',116,6,98); dr(36,116,112); seq('xyl',['D5','A4','F#4','D4'],118,1.8,3,74,-8)
n('glock','D6',124,14,92); n('pizz',['D3','F#3','A3','D4'],124,8,88); seq('flute',['A5','B5','D6'],125,3,3,80); n('clar',['F#4','A4'],124,11,62)
# D sneaky theme
e=7.5; b=['D2',None,'A2',None,'D2',None,'F2',None,'E2',None,'A1','C#2']; m=['D3','F3','A3','G#3','A3','F3','D3',None,'E3','G3','Bb3','A3']
for i in range(12):
    f=135+i*e; dr(76 if i%2==0 else 77,f,54); 
    if b[i]: n('pizz',b[i],f,6,94); n('bass',b[i],f,5,66)
    if m[i]: n('bsn',m[i],f,4.6,84); n('clar',N[m[i]]+12,f,4,56); 
    if i%2: n('pizz',[N['F3'],N['A3']] if i<8 else [N['G3'],N['C#4']],f,4,60)
seq('cel',['D6','C#6','D6',None,'A5','Bb5'],165,7.5,6,56)
n('trem',['A3','Bb3','C#4'],186,36,88); swell('trem',[(186,30),(204,70),(221,127)])
# E the chain
n('glock',['C#7','F6'],222,14,118); n('harp',['D6','A6','D7'],222,14,92); n('vib',['A5','D6'],222,18,84)
for i in range(13): n('vln',N['D4']+i,226+i*.85,1.6,92); n('strings',N['D4']+i,226+i*.85,1.6,70)
for i in range(6): n('xyl',['A5','E6'][i%2],229+i*3.6,3,86); n('tpt',['A4','E5'][i%2],229+i*3.6,2.4,54)
seq('timp',['A2','G2','F2','E2','D2'],243,1.4,2,80,8); n('hit','D2',250,14,122); n('timp','D2',250,20,127); dr(49,250,122,60); dr(57,250,100,60); dr(36,250,127); n('tbn',['D2','A2'],250,9,116); n('tuba','D1',250,12,116)
# F slow motion
n('choir',['D3','Eb3','A3','C#4'],252,42,84); swell('choir',[(0,110),(250,50),(275,112),(291,70),(293,110)]); n('bass','D1',252,42,96); n('cello',['D2','A2'],254,38,72)
for i in range(22): n('glock',R.choice(['D7','C#7','A6','F6','E7','Bb6','F7']),252+36*(i/22)**1.25+R.random(),7,30+R.random()*34)
for f in (262,273,284): n('timp','D2',f,4,74); n('timp','D2',f+3.2,4,58)
# G ghost
seq('oca',['A5','F5','D5'],293,5.6,6.5,92); n('ooh',['D5','F5'],294,20,80); seq('mbox',['D5','F5','A5','D6','F6','A6'],293,2.6,10,78); n('mute','F4',306,4,92); n('mute','E4',310.5,5,88); n('bsn','D3',306,4,70); n('pizz','D2',312,4,84)
# I he is fine
seq('pizz',['D3','F#3','A3','D4'],325,4,5,92); seq('clar',['A4','F#4','A4','D5'],325,4,4,70); n('strings',['D4','F#4','A4'],325,19,58); n('glock','D6',341,10,94); n('pizz',['D3','D4'],341,6,96)
# J the lid
for p,f,v in (('A2',360,96),('F2',364,100),('E2',370,108),('D2',374,122)): n('timp',p,f,8,v); n('tuba',N[p]-12 if p!='D2' else 'D1',f,5,v-14); dr(36,f,v)
n('trem',['D3','F3','F#3','A3'],374,17,96); swell('trem',[(374,20),(389,127),(391,60)]); gliss('harp','D7','D3',378,12,66); n('bass','D1',374,18,90)
# K both, both, both
H=[404,444,470,490,508]
for i,(a,b_,st) in enumerate(((390,404,3.5),(406,444,3.0),(446,470,2.4),(472,490,1.8),(492,508,1.25))):
    f=a; k=0; M=[['D5','F#5','A5','D6'],['D5','F5','A5','D6']]
    while f<b_-.5: n('cel',N[M[(k//4)%2][k%4]]+(12 if i>=3 else 0),f,st*2.2,58+i*7+(k%4==0)*12); (n('harp',N[M[(k//4)%2][k%4]]-12,f,st*2,46+i*8) if i>=1 else 0); f+=st; k+=1
n('bass','D1',390,150,88); n('ooh',['D4','A4'],390,14,60)
for i,f in enumerate(H):
    v=78+i*11; d=(H+[540])[i+1]-f-1.5; n('choir',['D4','F4','F#4','A4'],f,d,v); n('vib',['F5','F#5'],f,14,v-6); n('glock',['F6','F#6'],f,12,v-16); n('timp','D2',f,8,v); dr(36,f,v+8); n('pizz',['D2','D3'],f,6,v)
    if i>=1: n('strings',['D3','A3','F4','F#4'],f,d,v-16)
    if i>=2: n('horn',['D3','F3','F#3','A3'],f,min(d,14),v-10)
    if i>=3: n('brass',['D3','A3'],f,8,v-8); dr(49,f,v-14,40)
for i in range(18): n('timp','D2',490+i,1,40+i*4)
n('hit','D3',508,12,112); dr(57,508,116,60); n('bell',['D4','F4'],508,34,96); n('bell',['F#4'],523,18,82); n('trem',['D5','F5','F#5'],508,32,70); swell('trem',[(508,100),(539,40)])
# L two of him
gliss('harp','D5','D7',545,8,60); gliss('harp','D5','D3',545,8,60)
seq('pizz',['D3','E3','F3','F#3','G3'],549,4,3,78); seq('bsn',['D2','E2','F2','F#2','G2'],549,4,3,70)
n('trem',['D6','Eb6','F6','F#6'],573.5,14,127); swell('trem',[(573,127),(586,110)]); n('hit','D4',573.5,8,118); n('brass',['D4','Ab4','D5'],573.5,8,118); dr(49,573.5,116,30); n('picc',['D7','C#7'],573.5,12,96)
# M the chase, faster and faster
f=587.; k=0; run=['D5','E5','F#5','G5','A5','G5','F#5','E5','D5','E5','F5','G5','A5','G5','F5','E5']
while f<664:
    u=(f-587)/77.; st=4.2-2.5*min(1,u*1.12); up=12 if u>.62 else 0; n('xyl',N[run[k%16]]+up,f,st*.9,88+18*u); n('strings',N[run[k%16]]+(12 if k%2 else 0),f,st*.9,66+26*u); n('picc',N[run[k%16]]+12,f,st*.8,50+30*u)
    if k%2==0: n('pizz',['D2','A2'][(k//2)%2],f,st,100); n('tuba',['D2','A1'][(k//2)%2],f,st,86); dr(36,f,86+20*u)
    else: dr(38,f,58+34*u); n('pizz',(['F#3','A3'] if (k//8)%2==0 else ['F3','A3']),f,st,74)
    f+=st; k+=1
gliss('harp','D7','D3',662,16,76); n('choir',['D4','F4','F#4','A4'],636,40,92); swell('choir',[(636,30),(662,120),(676,30),(678,100)]); dr(49,664,90,50)
# N palms
n('strings',['D3','A3','D4'],678,31,58); seq('cel',['F5','F#5','A5','D6'],681,7.2,10,72,4); n('ooh',['D4','A4'],680,29,54)
for f in (686,698): n('timp','D2',f,4,62); n('timp','D2',f+3.4,4,46)
n('choir',['D4','F#4','A4','D5','F#5'],709,13,122); n('strings',['D3','A3','D4','F#4','A4'],709,13,112); n('horn',['D4','F#4','A4'],709,12,108); n('timp','D2',709,14,124); dr(49,709,124,60); dr(57,709,112,60); n('bell',['D5','A4'],709,24,110); gliss('harp','D4','D7',704,6,90)
# O open, open, open
for (f,al),nx in zip(((720,1),(758,0),(782,0),(798,1),(809,1),(816,0),(821,1)),(758,782,798,809,816,821,825)):
    L=nx-f; d=min(L-1,12); dr(36,f,112); dr(49,f,92 if L>10 else 74,min(L,30))
    if al: n('tpt',['D5','F#5','A5'],f,min(d,3),104); n('tpt',['D5','F#5','A5'],f+4,d-3,108) if L>10 else 0; n('brass',['D3','A3','D4','F#4'],f,d,104); n('glock',['D6','F#6','A6'],f,d,92); n('timp','D2',f,6,104)
    else: n('oca','A5',f,min(L-1,7),104); (n('oca','F5',f+7,min(L-8,10),96) if L>12 else 0); n('mute',['F4'],f,min(d,5),98); (n('mute','E4',f+6,8,92) if L>12 else 0); n('ooh',['D4','F4','A4'],f,min(L-1,18),104); n('cel',['D6','F6'],f,d,86); n('timp','D2',f,6,96)
    if L>20:
        for j in range(int(L//3.75)-2): dr(42,f+8+j*3.75,44)
seq('pizz',['A3','F#3','D3','A2'],736,5,4,80)
for j in range(8): dr(38,817+j,60+j*7)
# P your turn: major and minor side by side
for j in range(18):
    f=825+j*7.5; dr(42,f,52+10*(j%2==0)); (dr(36,f,104) if j%2==0 else dr(39,f,66 if j%4==1 or 1 else 0))
    A=['D4','F#4','A4'] if j%2==0 else ['D4','F4','A4']; seq('mar',A+[A[1]],f,1.875,2.4,80); n('cel',N[A[1]]+24,f,6,64)
    n('pizz',['D2','D2','A2','D2','F2','F2','E2','A1'][j%8],f,5,94)
n('strings',['D4','A4'],885,74,70); n('choir',['D4','F4','F#4','A4'],885,74,72); swell('choir',[(885,60),(959,118)]); n('horn',['D3','A3'],885,74,60)
for j in range(14): dr(38,945+j,40+j*5)
# Q someone is watching
n('timp','D2',964,16,124); dr(36,964,124); n('tuba','D1',964,10,110); n('bass','D1',964,86,104); n('cello',['D2','Eb2'],966,54,70); swell('cello',[(966,40),(990,110),(1022,60)])
n('tbn',['D2','A2','D3'],982,20,124); n('tuba',['D1'],982,20,124); n('horn',['D3','F3','F#3','A3'],982,20,116); n('timp','D2',982,20,120); dr(49,982,110,60); dr(57,982,96,60)
n('choir',['D4','F4','F#4','A4','D5'],986,38,110); swell('choir',[(986,50),(1000,120),(1023,70),(1024,110)]); n('trem',['D5','F5','F#5'],988,36,74); swell('trem',[(988,60),(1022,120),(1024,40)])
seq('mbox',['D6','F6','F#6','A6','F6','D6'],994,4.6,9,66)
n('timp','D2',1027,14,118); dr(36,1027,118); gliss('harp','D3','D7',1028,14,70)
n('trem',['D3','A3'],1044,36,84); swell('trem',[(1044,24),(1079,60)]); 
for f in (1053,1061,1069,1077): n('timp','D2',f,6,54+(f-1053)*.8); n('pizz','D2',f,4,60)
def render(names,out):
    mid=mido.MidiFile(ticks_per_beat=TPB); t0=mido.MidiTrack(); t0.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM))); mid.tracks.append(t0); ch=0
    for ins in names:
        c=9 if ins=='drum' else ch
        if ins!='drum': ch+=1; ch+=ch==9
        tr=mido.MidiTrack(); L=[]
        if ins!='drum': L.append((0,0,mido.Message('program_change',channel=c,program=P[ins]))); L.append((0,1,mido.Message('control_change',channel=c,control=10,value=PAN.get(ins,64)))); L.append((0,1,mido.Message('control_change',channel=c,control=91,value=54)))
        pts=sorted(cc.get(ins,[])); 
        for (a,va),(b,vb) in zip(pts[:-1],pts[1:]):
            if b-a>120: continue
            for q in range(int((b-a)*2)+1): L.append((a+q/2.,1,mido.Message('control_change',channel=c,control=11,value=int(va+(vb-va)*min(1,q/2./max(b-a,.5))))))
        for a,b,p,v in ev[ins]: L.append((max(0,a),3,mido.Message('note_on',channel=c,note=p,velocity=v))); L.append((b,2,mido.Message('note_off',channel=c,note=p,velocity=0)))
        L.sort(key=lambda x:(x[0],x[1])); T=0
        for f,_,m in L: k=int(round(f*F2T)); m.time=max(0,k-T); T=max(T,k); tr.append(m)
        mid.tracks.append(tr)
    mid.save('/tmp/s.mid'); subprocess.run(['fluidsynth','-ni','-r','48000','-g','0.55','-o','synth.reverb.room-size=0.55','-o','synth.reverb.level=0.35','-o','synth.chorus.active=0','-F',out,SF,'/tmp/s.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
if __name__=='__main__':
    import soundfile as sf
    G=dict(low=['pizz','bass','bsn','clar','timp','tuba','cello','tbn','horn'],high=['strings','trem','vln','picc','flute','harp','xyl','tpt','brass','mute'],magic=['cel','glock','mbox','vib','bell','choir','ooh','oca','halo','mar','hit'],perc=['drum'])
    for k,v in G.items():
        render([i for i in v if i in ev],f'out/mus_{k}.wav'); a,r=sf.read(f'out/mus_{k}.wav'); print(k,a.shape,r,'peak',round(float(np.abs(a).max()),3),'rms',round(float(np.sqrt((a**2).mean())),4))
