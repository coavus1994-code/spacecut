# Cosmo's space suit, tail, helmet parts. Suit limbs and tail are stored "straight" as (u, a, b) and bent along a curve at render time
import numpy as np
from sdf import *
def wr(th,u,freq,seed,lo=5.):
    """wrinkle noise: fine round the limb, slow along it; periodic in th"""
    r=np.random.default_rng(seed); o=0
    for i in range(7):
        k=r.integers(int(freq*.5),int(freq*1.6)+1); o=o+np.sin(k*th+r.random()*6.28+np.sin(u*lo*(1+r.random())+r.random()*6.28)*1.3)*(.6+.4*r.random())
    return o/7**.5
def tubeset(nu,nt,rad,seams,depth=.13,wamp=.030,freq=17,seed=0,squish=1.,caps=(True,True)):
    """rad(u) base radius; seams = u of the quilting seams -> (u,a,b), quads, seam mask"""
    u=np.unique(np.concatenate([np.linspace(0,1,nu)]+[s+np.linspace(-.02,.02,7) for s in seams])); u=u[(u>=0)&(u<=1)]; th=np.linspace(0,2*np.pi,nt,endpoint=False); U,T=np.meshgrid(u,th,indexing='ij')
    ed=np.concatenate([[-.02 if caps[0] else -9],np.sort(seams),[1.02 if caps[1] else 9]]); R=np.zeros_like(U); D=np.min(np.abs(U[...,None]-np.array(seams)),-1) if len(seams) else np.ones_like(U)
    k=np.clip(np.searchsorted(np.sort(seams),U)-0,0,len(seams)); a=ed[k]; b=ed[k+1]; t=np.clip((U-a)/np.maximum(b-a,1e-6),0,1); bul=np.sqrt(np.clip(1-(2*t-1)**4,0,1)); R=rad(U)*(1-depth+depth*bul)
    seg=np.array([ed[i+1]-ed[i] for i in range(len(ed)-1)])[k]; R=R*(1+wamp*wr(T,U*9+k*1.7,freq,seed)*np.exp(-D/(.16*seg))+wamp*.35*wr(T,U*5,freq*.45,seed+1)*np.exp(-D/(.5*seg)))
    R=R*(1-.045*np.exp(-(D/.006)**2)); v=np.stack([U,R*np.cos(T),R*np.sin(T)*squish],-1).reshape(-1,3).astype(F)
    n,m=len(u),nt; I,J=np.meshgrid(np.arange(n-1),np.arange(m),indexing='ij'); I,J=I.ravel(),J.ravel(); f=np.stack([I*m+J,I*m+(J+1)%m,(I+1)*m+(J+1)%m,(I+1)*m+J],-1).astype(np.int32); return v,f,np.exp(-(D/.010)**2).reshape(-1).astype(F)
def torso():
    zs=[.215,.222,.245,.30,.38,.48,.58,.68,.77,.835,.875,.90]; rx=[.02,.10,.200,.272,.307,.318,.312,.296,.276,.268,.285,.29]
    from scipy.interpolate import PchipInterpolator as PI
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(zs),np.diff(rx)))]); s/=s[-1]; fz,fr=PI(s,zs),PI(s,rx); nu,nt=170,220; u=np.linspace(0,1,nu); th=np.linspace(0,2*np.pi,nt,endpoint=False); U,T=np.meshgrid(u,th,indexing='ij'); z=fz(U); r=fr(U)
    x=np.cos(T); y=np.sin(T); P=np.stack([r*np.sign(x)*np.abs(x)**.92,r*.84*np.sign(y)*np.abs(y)**.95,z],-1); P[...,1]-=.035*np.exp(-((z-.46)/.15)**2)*np.clip(-y,0,1)   # belly
    d=9*np.ones_like(z); 
    for zz in (.355,.715): d=np.minimum(d,np.abs(z-zz-.012*np.sin(2*T)))
    dv=np.abs(np.abs(P[...,0])-.262*np.sqrt(np.clip(1-((z-.53)/.42)**2,0,1))); side=np.where((z>.36)&(z<.71),np.abs(np.arctan2(np.abs(y),np.abs(x)))*r,9); d=np.minimum(d,side)
    n=np.stack([x,y*1.1,0*x],-1); n/=np.linalg.norm(n,axis=-1)[...,None]; am=ss(.24,.32,z); puff=.026*(1-np.exp(-d/.040))-.016*np.exp(-(d/.007)**2)+.0048*wr(T,z*3.0,24,5,2.)*np.exp(-d/.034)+.0050*wr(T,z*2.2,6,6,2.)*(1-np.exp(-d/.05)); P=P+n*(puff*am)[...,None]
    v=P.reshape(-1,3).astype(F); I,J=np.meshgrid(np.arange(nu-1),np.arange(nt),indexing='ij'); I,J=I.ravel(),J.ravel(); f=np.stack([I*nt+J,I*nt+(J+1)%nt,(I+1)*nt+(J+1)%nt,(I+1)*nt+J],-1).astype(np.int32); return v,f,np.exp(-(d/.010)**2).reshape(-1).astype(F)
def glove(p):
    # local: wrist at the origin, fingers toward +x, palm toward -z, thumb toward -y
    d=ell(p,(.082,0,0),(.090,.080,.066))
    for y,x,r in ((-.046,.150,.036),(0,.164,.039),(.046,.150,.036)): d=smin(d,ell(p,(x,y,-.004),(.036,r*.86,r*.92)),.012)
    d=smin(d,ell(p,(.072,-.078,-.006),(.036,.030,.030)),.018); d=smin(d,cap(p,(-.01,0,0),(.03,0,0),.062),.03); return smax(d,-(p[...,0]+.012),.01)
def pads(p):
    d=ell(p,(.078,.002,-.058),(.034,.042,.016))
    for y,x in ((-.046,.156),(0,.172),(.046,.156)): d=np.minimum(d,ell(p,(x,y,-.034),(.0165,.0165,.012)))
    return d
def boot(p):
    # local: ankle at the origin, toe toward -y, sole at z=-.115
    q=p.copy(); d=ell(q,(0,-.060,-.052),(.088,.128,.070)); d=smin(d,cap(q,(0,.012,-.055),(0,.012,.012),.075),.035); d=smax(d,-(q[...,2]+.094),.012); return smax(d,q[...,2]-.030,.012)
def sole(p):
    q=p.copy(); a=ell(q,(0,-.062,-.098),(.098,.140,.075)); b=ell(q,(0,.018,-.098),(.086,.082,.075)); d=smin(a,b,.03); d=smax(d,-(q[...,2]+.122),.008); return smax(d,q[...,2]+.084,.008)
def tail(n=34000,seed=21):
    """strands round a straight tail: (N,k,3) as (u,a,b), radii, colours"""
    r=np.random.default_rng(seed); u=r.random(n)**.92*1.0; th=r.random(n)*2*np.pi; L0=.66; rad=.040*(1-.25*u)*np.clip(1.02-(np.clip((u-.86)/.16,0,1))**2,0,1)**.5+.004
    root=np.stack([u*L0,rad*np.cos(th),rad*np.sin(th)],-1).astype(F); nr=np.stack([.10+.9*np.clip((u-.9)/.1,0,1),np.cos(th),np.sin(th)],-1).astype(F); nr=nz(nr); flow=np.broadcast_to(V(1,0,0),root.shape)
    Pt,W=strands(root,nr,flow,.050+.022*ss(.5,.95,u),.46,curl=.16,clump=.4,csize=.03,seed=seed,w0=.0024,w1=.00035); Pt[...,0]/=L0
    A,B,C3=C('#bcc1cf'),C('#646982'),C('#fafbff'); nn=.012*np.sin(th*3+u*20); band=ss(.030,.012,np.abs(((u+nn)%.165)-.082))[:,None]; col=A*(1-band)+B*band; tip=ss(.80,.845,u+nn)[:,None]; col=col*(1-tip)+C3*tip; col=col*(.86+.28*r.random((n,1))); core=tubeset(60,24,lambda x:.038*(1-.25*x)*np.clip(1.0-(np.clip((x-.86)/.16,0,1))**2,0,1)**.5+.001,[],wamp=0)[:2]; return Pt.astype(F),W.astype(F),col.astype(F),core
from cosmo_geo import C,save_fur
if __name__=='__main__':
    o={}; o['tov'],o['tof'],o['tos']=torso()
    o['arv'],o['arf'],o['ars']=tubeset(130,72,lambda u:.102-.012*u+.010*np.exp(-((u)/.12)**2),[.34,.68],seed=31); o['lev'],o['lef'],o['les']=tubeset(100,80,lambda u:.128-.022*u,[.50],seed=32,freq=20)
    for k,f,lo,hi,h in (('gl',glove,(-.03,-.13,-.09),(.23,.11,.09),.005),('pa',pads,(.02,-.08,-.09),(.21,.08,.0),.003),('bo',boot,(-.11,-.21,-.12),(.11,.11,.05),.005),('so',sole,(-.12,-.22,-.14),(.12,.12,-.06),.005)): o[k+'v'],o[k+'f']=mesh(f,lo,hi,h)
    P,W,c,core=tail(); P[...,0]*=.5; save_fur(o,'T',P,W,c); o['tcv'],o['tcf']=core
    np.savez_compressed('geo/body.npz',**o); print({k:v.shape for k,v in o.items()})
