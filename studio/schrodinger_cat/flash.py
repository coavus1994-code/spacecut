"""rough photosensitivity check. python flash.py video.mp4 -> worst number of flashes in any one second, per screen cell"""
import sys,subprocess,numpy as np
v=sys.argv[1]; w,h=54,96; p=subprocess.run(['ffmpeg','-v','error','-i',v,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,h,w,3).astype(np.float32)/255; lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); L=lin@np.array([.2126,.7152,.0722]); n=len(L); print('frames',n)
def events(x,th=.10):
    """opposing luminance changes of at least th (darker side below .8): list of frames, vectorised over cells"""
    ref=x[0].copy(); d=np.zeros_like(ref,int); E=np.zeros((n,)+ref.shape,bool); hi=x[0].copy(); lo=x[0].copy()
    for f in range(1,n):
        c=x[f]; hi=np.maximum(hi,c); lo=np.minimum(lo,c)
        up=(c-lo>=th)&(lo<.8)&(d<=0); dn=(hi-c>=th)&(c<.8)&(d>=0); E[f]=up|dn; d=np.where(up,1,np.where(dn,-1,d)); hi=np.where(up|dn,c,hi); lo=np.where(up|dn,c,lo)
    return E
E=events(L); S=np.cumsum(np.concatenate([np.zeros((1,)+E.shape[1:]),E]),0); W=30; k=np.stack([S[min(n,f+W)]-S[f] for f in range(n)])     # transitions within one second
area=(k>=7).mean((1,2))      # more than three flashes = 7 or more transitions
bad=np.where(area>.25)[0]; print('worst share of the screen with >3 flashes a second: %.2f at frame %d'%(area.max(),area.argmax())); 
r=[]; 
for f in range(0,n,15): r.append(f'{f}:{area[f:f+15].max():.2f}')
print(' '.join(r))
# red
R=a[...,0]/np.maximum(a.sum(-1),1e-3)>.8; print('saturated red share max %.3f'%R.mean((1,2)).max())
# broadcast style: a flash only counts when at least a quarter of the screen changes the same way at the same time
def directed(x,th=.10):
    hi=x[0].copy(); lo=x[0].copy(); d=np.zeros_like(hi,int); U=np.zeros((n,)+hi.shape,bool); D=U.copy()
    for f in range(1,n):
        c=x[f]; hi=np.maximum(hi,c); lo=np.minimum(lo,c); up=(c-lo>=th)&(lo<.8)&(d<=0); dn=(hi-c>=th)&(c<.8)&(d>=0); U[f]=up; D[f]=dn; d=np.where(up,1,np.where(dn,-1,d)); hi=np.where(up|dn,c,hi); lo=np.where(up|dn,c,lo)
    return U,D
U,D=directed(L); win=lambda M: np.array([M[max(0,f-2):f+1].any(0).mean() for f in range(n)])
u,d=win(U),win(D); seq=[]; last=0; st=0
for f in range(n):
    w0=max(st,f-2); uu=U[w0:f+1].any(0).mean(); dd=D[w0:f+1].any(0).mean()     # do not count the same change twice
    if uu>=.25 and last!=1: seq.append((f,'+',round(float(uu),2))); last=1; st=f+1
    elif dd>=.25 and last!=-1: seq.append((f,'-',round(float(dd),2))); last=-1; st=f+1
print('large changes:',seq); w=max([sum(1 for q in seq if f<=q[0]<f+30) for f in range(n)] or [0]); print('most large changes in one second:',w,'(limit 6)'); print('largest area changing at once %.2f'%max(u.max(),d.max()))
