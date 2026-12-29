# tileable cloud noise: base (perlin-worley + 3 worley octaves) 128^3, detail 64^3
import numpy as np
from scipy.spatial import cKDTree
r=np.random.default_rng(5)
def worley(n,f):
    g=np.stack(np.meshgrid(*[np.arange(f)]*3,indexing='ij'),-1).reshape(-1,3); p=(g+r.random(g.shape))/f; t=cKDTree(p%1.,boxsize=1.); x=(np.arange(n)+.5)/n; q=np.stack(np.meshgrid(x,x,x,indexing='ij'),-1).reshape(-1,3); d=t.query(q,workers=-1)[0]*f; return 1-np.clip(d.reshape(n,n,n)/1.05,0,1)
def perlin(n,f):
    a=r.normal(size=(f,f,f,3)); a/=np.linalg.norm(a,axis=-1)[...,None]; x=np.arange(n)/n*f; i=x.astype(int); u=x-i; s=u*u*u*(u*(u*6-15)+10); o=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                G=a[np.ix_((i+dx)%f,(i+dy)%f,(i+dz)%f)]; D=G[...,0]*(u-dx)[:,None,None]+G[...,1]*(u-dy)[None,:,None]+G[...,2]*(u-dz)[None,None,:]; w=(s if dx else 1-s)[:,None,None]*(s if dy else 1-s)[None,:,None]*(s if dz else 1-s)[None,None,:]; o=o+D*w
    return o
n=128; P=sum(perlin(n,f)*a for f,a in((4,1),(8,.5),(16,.25),(32,.12))); P=np.clip(P/ (3.2*P.std())*.5+.5,0,1); w=[worley(n,f) for f in(4,8,16,32)]
W0=w[0]*.625+w[1]*.25+w[2]*.125; W1=w[1]*.625+w[2]*.25+w[3]*.125; W2=w[2]*.7+w[3]*.3; PW=np.clip((P-(-(1-W0)))/(1+(1-W0)),0,1); PW=(PW-PW.min())/(PW.max()-PW.min())
B=(np.stack([PW,W0,W1,P],-1)*65535).astype(np.uint16); m=64; d=[worley(m,f) for f in(4,8,16)]; D=(np.stack([d[0]*.6+d[1]*.28+d[2]*.12,d[1]*.65+d[2]*.35,np.clip(perlin(m,6)*1.1+.5,0,1),np.clip(perlin(m,12)*1.1+.5,0,1)],-1)*65535).astype(np.uint16)
np.savez_compressed('jnoise.npz',b=B,d=D); print([ (B[...,k].mean()/65535,B[...,k].std()/65535) for k in range(4)])
