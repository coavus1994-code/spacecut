# folded filaments like the close-up photos of Jupiter: colour carried by a changing, divergence-free flow. Periodic tile.
import numpy as np, cv2
from scipy.ndimage import map_coordinates
N=2048; r=np.random.default_rng(21); kx=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(kx,kx); K=np.hypot(KX,KY)
def field(k0,k1,p,an=1.): # band-limited periodic noise; an>1 stretches along x
    k=np.hypot(KX*an,KY); A=np.where((k>=k0)&(k<=k1),np.maximum(k,1e-6)**(-p),0); F=np.fft.fft2(r.normal(size=(N,N)))*A; f=np.real(np.fft.ifft2(F)); return f/f.std()
def vort(n,rad): # round storms of both signs
    s=np.zeros((N,N)); y,x=np.mgrid[0:N,0:N]
    for _ in range(n): cx,cy=r.random(2)*N; R=rad*r.uniform(.5,1.5); dx=(x-cx+N/2)%N-N/2; dy=(y-cy+N/2)%N-N/2; s+=r.choice([-1,1],p=[.3,.7])*np.exp(-(dx*dx+(dy*1.35)**2)/(2*R*R))*R
    return s
def vel(psi): return -np.real(np.fft.ifft2(1j*KY*np.fft.fft2(psi)))*2*np.pi/N, np.real(np.fft.ifft2(1j*KX*np.fft.fft2(psi)))*2*np.pi/N
y,x=np.mgrid[0:N,0:N].astype(np.float32); px,py=x.copy(),y.copy(); samp=lambda f,X,Y: cv2.remap(np.pad(f.astype(np.float32),((0,8),(0,8)),mode='wrap'),(X%N).astype(np.float32),(Y%N).astype(np.float32),cv2.INTER_LINEAR)
stages=[(field(2,7,1.9,1.5)*60+vort(14,110)*1.1,150,1.7),(field(6,20,1.9,1.4)*15+vort(34,44)*1.3,46,1.5),(field(20,60,1.8,1.2)*5+vort(120,15)*1.2,16,1.0)]
shear=np.sin(2*np.pi*y/N*3+.6)*1.1+np.sin(2*np.pi*y/N*7+2.)*.6
for psi,n,a in stages[::-1]:       # trace back: the smallest motions happened last
    u,v=vel(psi); u=u+shear*.35
    s=np.percentile(np.hypot(u,v),95); u,v=u/s*a,v/s*a
    for _ in range(n): ux,vy=samp(u,px,py),samp(v,px,py); mx,my=px-.5*ux,py-.5*vy; px=px-samp(u,mx,my); py=py-samp(v,mx,my)
tone=field(2,14,1.2,2.6)*.75+field(6,60,1.1,3.2)*.55+np.sin(2*np.pi*y/N*5)*.8; tone=samp(tone,px,py)
fine=samp(field(30,420,.9,1.6),px*1.,py*1.); h=samp(field(5,40,1.3,1.6),px,py)
tone=tone+.10*fine; q=lambda f,lo=1.,hi=99.: np.clip((f-np.percentile(f,lo))/(np.percentile(f,hi)-np.percentile(f,lo)),0,1)
T,H,F=q(tone),q(h+.18*fine),q(fine); np.savez_compressed('jswirl.npz',s=(np.stack([T,H,F,F*0+1],-1)*65535).astype(np.uint16)); 
w=np.array([.93,.93,.92]); o=np.array([.80,.50,.24]); d=np.array([.42,.22,.12]); c=np.where(T[...,None]>.5,o+(w-o)*((T[...,None]-.5)*2),d+(o-d)*(T[...,None]*2)); gx=np.roll(H,-3,1)-np.roll(H,3,1); c=np.clip(c*(1+gx[...,None]*1.1),0,1); cv2.imwrite('/tmp/w/sw.jpg',(c[:1200,:1600,::-1]*255).astype(np.uint8))
