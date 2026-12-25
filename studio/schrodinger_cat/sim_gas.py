# art-directed green "poof": billowing puffs with attached noise -> density grid per frame. World units.
import numpy as np, numba as nb, time, sys, cv2
F=np.float32; h=.021; lo=np.array([-1.62,-1.30,.0],F); n=(154,114,148)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
@nb.njit(fastmath=True)
def hsh(i,j,k):
    q=(i*374761393+j*668265263+k*2147483647*0+k*1274126177)&0xffffffff; q=((q^(q>>13))*1274126177)&0xffffffff; return ((q^(q>>16))&0xffff)/65535.*2-1
@nb.njit(fastmath=True)
def vn(x,y,z):
    i=int(np.floor(x)); j=int(np.floor(y)); k=int(np.floor(z)); a=x-i; b=y-j; c=z-k; a=a*a*(3-2*a); b=b*b*(3-2*b); c=c*c*(3-2*c); s=0.
    for di in (0,1):
        for dj in (0,1):
            for dk in (0,1): s+=hsh(i+di,j+dj,k+dk)*(a if di else 1-a)*(b if dj else 1-b)*(c if dk else 1-c)
    return s
@nb.njit(parallel=True,fastmath=True)
def field(C,R,A,S,t,lo,h,n0,n1,n2):
    o=np.zeros((n0,n1,n2),np.float32); N=len(C)
    for i in nb.prange(n0):
        x=lo[0]+i*h
        for j in range(n1):
            y=lo[1]+j*h
            for k in range(n2):
                z=lo[2]+k*h; v=0.
                for p in range(N):
                    dx=x-C[p,0]; dy=y-C[p,1]; dz=z-C[p,2]; r=R[p]; d2=dx*dx+dy*dy+dz*dz
                    if d2>r*r*2.0 or A[p]<=.01: continue
                    f=2.6/r; q=S[p]; c=np.cos(t*.5+q); s=np.sin(t*.5+q); ux=(dx*c-dy*s)*f+q*17; uy=(dx*s+dy*c)*f+q*31; uz=dz*f-t*.35
                    b=1-abs(vn(ux,uy,uz)); b=b*b; b2=1-abs(vn(ux*2.1+5,uy*2.1,uz*2.1)); b3=1-abs(vn(ux*4.3+9,uy*4.3,uz*4.3)); w=1.05-np.sqrt(d2)/r+.42*(b-.62)+.20*(b2-.70)+.10*(b3-.7)
                    e=(w-(1-A[p])*.95)*3.2
                    if e>0: v=max(v,min(1.,e))
                o[i,j,k]=v
    return o
def puffs(t,seed=5,N=74):
    """t = seconds of screen time after the smash"""
    r=np.random.default_rng(seed); C=np.zeros((N,3)); R=np.zeros(N); A=np.zeros(N); S=r.random(N)*6.28
    for i in range(N):
        g=i/N
        if i<26:   # burst at the flask
            b=r.random()*.10; d=r.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])*.5-.15; L=.18+.42*r.random(); u=max(0,t-b); c=np.array([-.02,.30,2.36])+d*L*(1-np.exp(-u*5.5))+np.array([0,-.10,-.55])*u*u*.9; rad=(.12+.20*r.random())*(1-np.exp(-u*9)); life=1.05+.5*r.random()
        else:      # pours over the cat and swallows him
            b=.12+.42*r.random(); a=r.random()*6.28; q=.24+.40*r.random(); zt=.25+1.75*r.random()**.8; u=max(0,t-b); w=1-np.exp(-u*3.6); c=np.array([-.02,.25,2.30])*(1-w)+np.array([-.02+q*np.cos(a),-.30+q*.72*np.sin(a)-.10,zt])*w; c+=np.array([np.cos(a),np.sin(a)*.6,.35])*.32*max(0,u-.55); rad=(.24+.20*r.random())*(1-np.exp(-u*5)); life=1.10+.55*r.random()
        x=np.clip((t-b)/life,0,1); C[i]=c; R[i]=max(rad*(1+.45*x),1e-3); A[i]=0 if t<b else (1-ss(.42,1.0,x))
    return C.astype(F),R.astype(F),A.astype(F),S.astype(F)
if __name__=='__main__':
    t0=time.time(); o=[]
    for f in range(66): C,R,A,S=puffs(f/30.); o.append((field(C,R,A,S,f/30.,lo,h,*n)*255).astype(np.uint8))
    o=np.stack(o); np.savez_compressed('geo/gas.npz',d=o,lo=lo,h=h); print(o.shape,round(time.time()-t0,1),'s'); cv2.imwrite('out/gas.jpg',np.hstack([np.flipud(np.clip(o[k].astype(float).sum(1)/12,0,255).T) for k in (2,6,10,15,21,28,36,46,58)]).repeat(2,0).repeat(2,1))
