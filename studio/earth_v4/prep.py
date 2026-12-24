import numpy as np, cv2
from scipy.fft import dst, idst, rfft, irfft
B='/home/claude/blender/base/tex4k/'
def sv(n,a): a.tofile('data/'+n)
day=cv2.cvtColor(cv2.resize(cv2.imread(B+'8k_earth_daymap.jpg'),(2048,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
sv('day.bin',day)
sv('cloud.bin',cv2.resize(cv2.imread(B+'8k_earth_clouds.jpg',0),(2048,1024),interpolation=cv2.INTER_AREA))
sv('moon.bin',cv2.resize(cv2.imread(B+'8k_moon.jpg',0),(2048,1024),interpolation=cv2.INTER_AREA))
e=cv2.imread('data/elev_bump_4k.jpg',0); w=cv2.imread('data/earth_specular_2048.jpg',0)
sv('elev.bin',cv2.resize(e,(2048,1024),interpolation=cv2.INTER_AREA)); sv('water.bin',cv2.resize(w,(2048,1024)))
print('elev',e.shape,e.mean(),'water',w.mean())
# --- mantle convection: infinite Prandtl number, free-slip, periodic in angle (real Stokes flow driven by temperature)
Nx,Nz=768,80; Lx=10.7; Ra=2.2e6
dx=Lx/Nx; dz=1/(Nz+1); z=(np.arange(Nz)+1)*dz
k=2*np.pi*np.fft.rfftfreq(Nx,dx)[None,:]; m=(np.pi*(np.arange(Nz)+1))[:,None]
rng=np.random.default_rng(4)
cond=(1-z)[:,None]; T=(0.5+0.45*np.exp(-z/0.05)[:,None]-0.45*np.exp(-(1-z)/0.05)[:,None])+0.05*rng.normal(size=(Nz,Nx))
X,Z=np.meshgrid(np.arange(Nx,dtype=np.float32),np.arange(Nz,dtype=np.float32))
inv=1/(k*k+m*m)**2
kd=k*k+m*m
def step(T):
    th=T-cond
    Th=rfft(dst(th,type=1,axis=0),axis=1)
    psi=Ra*1j*k*Th*inv
    P=idst(irfft(psi,n=Nx,axis=1),type=1,axis=0)
    u=np.gradient(P,dz,axis=0); wv=-irfft(1j*k*psi,n=Nx,axis=1); wv=idst(wv,type=1,axis=0)
    dt=min(2.0*dz/np.abs(wv).max(),2.0*dx/np.abs(u).max(),3e-5)
    mx=(X-(u*dt/dx)).astype(np.float32); my=(Z-(wv*dt/dz)).astype(np.float32)
    pad=8
    Tp=np.concatenate([np.ones((1,Nx)),T,np.zeros((1,Nx))],0).astype(np.float32)
    Tp=np.concatenate([Tp[:,-pad:],Tp,Tp[:,:pad]],1)
    Tn=cv2.remap(Tp,(mx%Nx)+pad,my+1,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    th=Tn-cond
    Th=rfft(dst(th,type=1,axis=0),axis=1)/(1+dt*kd)
    return idst(irfft(Th,n=Nx,axis=1),type=1,axis=0)+cond, dt,u,wv
tt=0
for i in range(2600):
    T,dt,u,wv=step(T); tt+=dt
    if i%400==0: print(i,tt,dt,np.abs(wv).max(),np.sqrt((wv**2).mean()),flush=True)
F=420; out=np.zeros((F,Nz,Nx),np.uint8); UV=np.zeros((F,Nz//2,Nx//2,2),np.float32)
per=0.0
vr=np.sqrt((wv**2).mean()); fdt=0.0075/vr/1.0   # rms rise of ~0.0075 mantle depths per frame
for f in range(F):
    acc=0
    while acc<fdt: T,dt,u,wv=step(T); acc+=dt
    out[f]=np.clip(T*255,0,255); UV[f,...,0]=(u*fdt/Lx)[::2,::2]; UV[f,...,1]=(wv*fdt)[::2,::2]
out.tofile('data/temp.bin'); np.save('data/uv.npy',UV)
print('uv max',UV[...,0].max(),UV[...,1].max())
L=np.vstack([out[i][::-1] for i in (0,100,200,419)]); cv2.imwrite('sim.png',cv2.applyColorMap(L,cv2.COLORMAP_INFERNO))
