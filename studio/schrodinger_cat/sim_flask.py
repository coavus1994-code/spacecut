# flask smash: glass shards (rigid bodies) + liquid drops, sampled in physical time. 1 unit = 25 cm
import numpy as np, pybullet as pb, numba as nb, sys, time
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
F0=np.array([-.02,.42,2.13]); g=-39.
prof=np.array([(1e-3,.004),(.10,.0),(.17,.018),(.215,.065),(.235,.135),(.222,.205),(.180,.262),(.125,.300),(.080,.330),(.066,.365),(.064,.44),(.082,.455),(.086,.470)])
NU,NV=200,128
def shell():
    from scipy.interpolate import interp1d
    s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]); u=np.linspace(0,s[-1],NV); r=np.interp(u,s,prof[:,0]); z=np.interp(u,s,prof[:,1]); n=NU; th=np.linspace(0,2*np.pi,n,endpoint=False); v=np.stack([np.cos(th)[:,None]*r,np.sin(th)[:,None]*r,np.broadcast_to(z,(n,NV))],-1).reshape(-1,3)
    i,j=np.meshgrid(np.arange(n),np.arange(NV-1),indexing='ij'); i,j=i.ravel(),j.ravel(); a=i*NV+j; b=((i+1)%n)*NV+j; f=np.stack([a,b,b+1,a+1],-1); dr=np.gradient(r); dz=np.gradient(z); nn=np.stack([np.cos(th)[:,None]*dz,np.sin(th)[:,None]*dz,np.broadcast_to(-dr,(n,NV))],-1).reshape(-1,3); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; return v,f,nn
def smooth_rim(p,f,it=26):
    """turn the stair-stepped outline of a piece into a clean break line"""
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]); k=np.sort(E,1); _,ix,c=np.unique(k,axis=0,return_index=True,return_counts=True); B=k[ix[c==1]]; m=len(p); A=np.zeros((m,3)); D=np.zeros(m); on=np.zeros(m,bool); on[B.ravel()]=True
    for q in range(it):
        A[:]=0; D[:]=0; np.add.at(A,B[:,0],p[B[:,1]]); np.add.at(A,B[:,1],p[B[:,0]]); np.add.at(D,B.ravel(),1); w=.5 if q%2==0 else -.42; t=A[on]/D[on][:,None]; p[on]+=w*(t-p[on])
    return p
def shards(k=64,seed=4,T=.012):
    v,f,nn=shell(); c=v[f].mean(1); r=np.random.default_rng(seed); w=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,3]]-v[f[:,0]]),axis=1); w=w*(1+2.5*np.exp(-((c[:,2]-.33)/.12)**2)); s=c[r.choice(len(c),k,replace=False,p=w/w.sum())]; lab=cKDTree(s).query(c+r.normal(size=c.shape)*.004)[1]; out=[]
    for q in range(k):
        ff=f[lab==q]
        if len(ff)<3: continue
        ids,inv=np.unique(ff,return_inverse=True); inv=inv.reshape(ff.shape); p=v[ids].copy(); n=nn[ids]; m=len(p); p=smooth_rim(p,inv); V=np.concatenate([p,p-n*T]); E=np.concatenate([inv[:,[0,1]],inv[:,[1,2]],inv[:,[2,3]],inv[:,[3,0]]]); key=np.sort(E,1); _,ix,cnt=np.unique(key,axis=0,return_index=True,return_counts=True); B=E[ix[cnt==1]]
        faces=np.concatenate([inv,inv[:,::-1]+m,np.stack([B[:,1],B[:,0],B[:,0]+m,B[:,1]+m],-1)]); ce=V.mean(0); out.append((V-ce,faces,ce))
    return out
def run():
    S=shards(); pb.connect(pb.DIRECT); pb.setGravity(0,0,g); pb.setPhysicsEngineParameter(fixedTimeStep=1/1200,numSolverIterations=30); r=np.random.default_rng(1)
    st=[]; 
    def fix(sh,pos,orn=(0,0,0,1)): b=pb.createMultiBody(0,sh,-1,pos,orn); pb.changeDynamics(b,-1,restitution=.35,lateralFriction=.5); st.append(b)
    fix(pb.createCollisionShape(pb.GEOM_BOX,halfExtents=[.42,.34,.03]),[-.02,.56,2.10]); fix(pb.createCollisionShape(pb.GEOM_SPHERE,radius=.60),[-.02,-.14,1.32]); fix(pb.createCollisionShape(pb.GEOM_BOX,halfExtents=[3,3,.1]),[0,0,-.1]); fix(pb.createCollisionShape(pb.GEOM_BOX,halfExtents=[3,.1,4]),[0,1.29,2]); fix(pb.createCollisionShape(pb.GEOM_CYLINDER,radius=.62,height=.22),[-.02,-.12,.11]); fix(pb.createCollisionShape(pb.GEOM_CYLINDER,radius=.34,height=.7),[-.02,-.10,.60])
    B=[]
    for V,fa,ce in S:
        sh=pb.createCollisionShape(pb.GEOM_MESH,vertices=(V*1.0).tolist()); b=pb.createMultiBody(.02+.4*len(V)*1e-4,sh,-1,(ce+F0).tolist()); d=ce-np.array([0,0,.24]); d/=np.linalg.norm(d)+1e-6; sp=3.2+4.2*r.random()+2.2*(ce[2]>.28); vv=d*sp+np.array([0,-1.2,1.2+1.8*r.random()])+r.normal(size=3)*.7; vv[1]-=.9; pb.resetBaseVelocity(b,vv.tolist(),(r.normal(size=3)*17).tolist()); pb.changeDynamics(b,-1,restitution=.25,lateralFriction=.45,angularDamping=.15,linearDamping=.05,ccdSweptSphereRadius=.01); B.append(b)
    for i in range(len(B)):
        for j in range(i): pb.setCollisionFilterPair(B[i],B[j],-1,-1,0)
    nd=420; rr=np.random.default_rng(2); q=[]
    while len(q)<nd:
        p=rr.random(3)*[.44,.44,.20]+[-.22,-.22,.015]; R=np.interp(p[2],prof[1:7,1],prof[1:7,0])-.03
        if p[0]**2+p[1]**2<R*R: q.append(p)
    q=np.array(q); rad=(.017+.030*rr.random(nd)**2.2); sh=[pb.createCollisionShape(pb.GEOM_SPHERE,radius=float(x)) for x in rad]; Dp=[]
    for p,s_,x in zip(q,sh,rad):
        d=p-np.array([0,0,.10]); d[2]*=.7; d/=np.linalg.norm(d)+.05; vv=d*(1.6+4.6*rr.random()**1.5)+np.array([0,-1.1,1.0+3.8*rr.random()**2])+rr.normal(size=3)*.45; b=pb.createMultiBody(.004,s_,-1,(p+F0).tolist()); pb.resetBaseVelocity(b,vv.tolist()); pb.changeDynamics(b,-1,restitution=.05,lateralFriction=.9,rollingFriction=.02,linearDamping=.1); pb.setCollisionFilterGroupMask(b,-1,2,1); Dp.append(b)
    for b in B: pb.setCollisionFilterGroupMask(b,-1,4,1)
    for b in st: pb.setCollisionFilterGroupMask(b,-1,1,7)
    n=1200; ps,qs,dp=[],[],[]
    for i in range(n+1):
        if i%2==0:
            a=[pb.getBasePositionAndOrientation(b) for b in B]; ps.append([x[0] for x in a]); qs.append([x[1] for x in a]); dp.append([pb.getBasePositionAndOrientation(b)[0] for b in Dp])
        pb.stepSimulation()
    o=dict(ps=np.array(ps,np.float32),qs=np.array(qs,np.float32),dp=np.array(dp,np.float32),rad=rad.astype(np.float32),n=len(S))
    for i,(V,fa,ce) in enumerate(S): o[f'v{i}'],o[f'f{i}']=V.astype(np.float32),fa.astype(np.int32)
    np.savez_compressed('geo/smash.npz',**o); print('shards',len(S),'steps',len(ps))
@nb.njit(parallel=True,fastmath=True)
def splat(P,R,lo,h,n,vol):
    for ix in nb.prange(n[0]):
        x=lo[0]+ix*h
        for k in range(len(P)):
            s=R[k]*2.4
            if abs(x-P[k,0])>s: continue
            y0=max(0,int((P[k,1]-s-lo[1])/h)); y1=min(n[1]-1,int((P[k,1]+s-lo[1])/h)+1); z0=max(0,int((P[k,2]-s-lo[2])/h)); z1=min(n[2]-1,int((P[k,2]+s-lo[2])/h)+1)
            for iy in range(y0,y1+1):
                for iz in range(z0,z1+1):
                    d=((x-P[k,0])**2+(lo[1]+iy*h-P[k,1])**2+(lo[2]+iz*h-P[k,2])**2)/(s*s)
                    if d<1: vol[ix,iy,iz]+=(1-d)**3
def liquid_mesh(P,R,h=.0125,iso=.34):
    lo=P.min(0)-.16; hi=P.max(0)+.16; n=np.ceil((hi-lo)/h).astype(np.int64)+1; vol=np.zeros(tuple(n),np.float32); splat(P.astype(np.float64),R.astype(np.float64),lo.astype(np.float64),h,n,vol); v,f,_,_=marching_cubes(vol,iso,spacing=(h,)*3); return (v+lo).astype(np.float32),f[:,::-1].astype(np.int32)
if __name__=='__main__':
    t=time.time(); run(); print(round(time.time()-t,1),'s')
