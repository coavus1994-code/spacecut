# small signed-distance toolkit: shapes, smooth booleans, surface extraction, strand growing
import numpy as np
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
F=np.float32
def V(*a): return np.array(a,F)
def ln(p): return np.sqrt(np.einsum('...i,...i',p,p))
def nz(p): return p/np.maximum(ln(p)[...,None],1e-9)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sph(p,c,r): return ln(p-V(*c))-r
def ell(p,c,r):
    q=(p-V(*c))/V(*r); k0=ln(q); k1=ln(q/V(*r)); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,r):
    a,b=V(*a),V(*b); pa=p-a; ba=b-a; h=np.clip((pa@ba)/(ba@ba),0,1); return ln(pa-h[...,None]*ba)-r
def box(p,c,b,r):
    q=np.abs(p-V(*c))-V(*b)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def grad(f,p,e=1e-3):
    g=np.empty_like(p)
    for i in range(3):
        d=np.zeros(3,F); d[i]=e; g[...,i]=f(p+d)-f(p-d)
    return nz(g)
def mesh(f,lo,hi,h,proj=2):
    lo,hi=V(*lo),V(*hi); n=np.ceil((hi-lo)/h).astype(int)+1
    ax=[lo[i]+np.arange(n[i],dtype=F)*h for i in range(3)]; vol=np.empty(tuple(n),F)
    yz=np.stack(np.meshgrid(ax[1],ax[2],indexing='ij'),-1)
    for i in range(0,n[0],16):
        xs=ax[0][i:i+16]; P=np.empty((len(xs),)+yz.shape[:2]+(3,),F); P[...,0]=xs[:,None,None]; P[...,1:]=yz; vol[i:i+16]=f(P)
    v,fa,_,_=marching_cubes(vol,0,spacing=(h,)*3); v=v.astype(F)+lo; fa=fa[:,::-1].astype(np.int32)
    for _ in range(proj): v-=np.clip(f(v),-h,h)[...,None]*grad(f,v)
    # orientation check: normals should follow the gradient
    a,b,c=v[fa[:,0]],v[fa[:,1]],v[fa[:,2]]; nn=np.cross(b-a,c-a); g=grad(f,(a+b+c)/3)
    if np.mean(np.einsum('ij,ij->i',nn,g))<0: fa=fa[:,::-1]
    return v,fa
def fib(n,seed=0,jit=.6):
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; r=np.random.default_rng(seed)
    d=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],-1); d+=r.normal(size=d.shape)*jit/np.sqrt(n); return nz(d).astype(F)
def raysurf(f,c,d,r0,r1,it=18,n=64):
    """outermost surface point along each ray (marches inward, then bisects)"""
    c=V(*c); rs=np.linspace(r1,r0,n,dtype=F); a=np.full(len(d),r0,F); b=np.full(len(d),r0+(r1-r0)/(n-1),F); todo=np.ones(len(d),bool)
    for i in range(1,n):
        k=np.where(todo)[0]
        if not len(k): break
        hit=f(c+d[k]*rs[i])<0; h=k[hit]; a[h]=rs[i]; b[h]=rs[i-1]; todo[h]=False
    for _ in range(it):
        m=(a+b)/2; s=f(c+d*m[:,None])<0; a=np.where(s,m,a); b=np.where(s,b,m)
    return c+d*((a+b)/2)[:,None]
def sample(v,f,n,seed=0):
    r=np.random.default_rng(seed); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; cr=np.cross(b-a,c-a); A=ln(cr); i=r.choice(len(f),n,p=(A/A.sum()).astype(np.float64)/np.sum((A/A.sum()).astype(np.float64)))
    u=r.random((n,2)).astype(F); m=u.sum(1)>1; u[m]=1-u[m]; return a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:], nz(cr[i])
def strands(root,nrm,flow,L,lift=.45,curl=.12,clump=.35,csize=.03,k=5,seed=0,w0=.0021,w1=.0003):
    """root,normal, combing direction -> (N,k,3) points and (N,k) radii"""
    r=np.random.default_rng(seed); N=len(root); t=flow-nrm*np.einsum('ij,ij->i',flow,nrm)[:,None]; t=nz(t); lift=np.broadcast_to(lift,(N,)).astype(F); L=np.broadcast_to(L,(N,)).astype(F)*(.72+.5*r.random(N))
    side=np.cross(nrm,t); jit=r.normal(size=(N,1)); d0=nz(nrm*lift[:,None]+t*(1-lift[:,None])+side*jit*curl)
    u=np.linspace(0,1,k,dtype=F)[None,:,None]; bend=(t*.42-nrm*.22)[:,None]
    P=root[:,None]+L[:,None,None]*(d0[:,None]*u+bend*u*u)
    if clump>0:
        m=max(8,int(N/ max(6,(csize**2)*N/ (np.ptp(root[:,0])*np.ptp(root[:,2])*3+1e-6)))); ids=r.choice(N,min(m,N),replace=False); tr=cKDTree(root[ids]); _,j=tr.query(root); g=ids[j]
        off=(P[g]-root[g][:,None]); tgt=root[g][:,None]+off*(L/np.maximum(L[g],1e-6))[:,None,None]; w=(clump*(.5+.8*r.random(N)))[:,None,None]*u**1.6; P=P*(1-w)+tgt*w
    P+=side[:,None]*(np.sin(u*3.2+r.random((N,1,1))*6.28)*u*L[:,None,None]*curl*.55)
    W=(w0+(w1-w0)*np.linspace(0,1,k,dtype=F)**1.3)[None]*(.75+.5*r.random((N,1))); return P.astype(F),W.astype(F)
