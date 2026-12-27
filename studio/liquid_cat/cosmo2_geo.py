# 3D Cosmo: head (several mouth openings), ears, fur, eyes. Head-local axes: x side, y back(-y = face), z up. Units: head half-width ~0.44
import numpy as np, sys, time
from sdf import *
EYE=(.190,-.236,.006); ER=0.1446      # eyeball; moving lids r .1295-.1345; fixed furry rim .137-.156
def head_sdf(o=0.,sock=True):
    """o = mouth opening 0..1"""
    def f(p):
        q=p.copy(); q[...,0]=np.abs(q[...,0])
        d=ell(q,(0,.02,.03),(.432,.375,.355))
        d=smin(d,ell(q,(.235,-.07,-.125),(.215,.235,.185)),.14)          # round cheeks
        d=smin(d,ell(q,(0,-.20,-.13),(.20,.19,.15)),.12)                 # muzzle base
        d=smin(d,ell(q,(0,-.315,-.005),(.060,.075,.085)),.07)            # nose bridge
        m=ell(q,(.072,-.352,-.118),(.093,.080,.074)); d=smin(d,m,.030)   # whisker pads
        cz=-.205-.060*o; d=smin(d,ell(q,(0,-.300+.02*o,cz),(.082,.070,.050)),.035)  # chin
        if o>0:                                                         # open mouth
            w=.045+.045*o; h=.012+.050*o; c=ell(q,(0,-.395,-.176-.030*o),(w,.125,h)); d=smax(d,-c,.012)
        else:
            c=cap(q,(0,-.44,-.118),(0,-.435,-.150),.0045); c=np.minimum(c,cap(q,(0,-.435,-.150),(.050,-.425,-.176),.0050)); c=np.minimum(c,cap(q,(.050,-.425,-.176),(.095,-.395,-.158),.0045)); d=smax(d,-c,.006)
        if sock:
            d=smin(d,sph(q,EYE,0.1774),.040)                               # furry rim that wraps the eyeball
            d=smax(d,-sph(q,EYE,0.1548),.006); d=smax(d,-ell(q,(EYE[0]+.004,EYE[1]-.150,EYE[2]),(.133,.126,.130)),.014)
        return d
    return f
def ear_sdf(p):
    # local: base at origin, tip up (+z), front -y
    x,y,z=p[...,0],p[...,1],p[...,2]; H=.300; W=.150
    yb=y-.10*(z/H)**2*.35+.55*x*x                      # gentle curl
    t=np.clip(z/H,-.35,1.2); half=W*(1-np.clip(t,0,1)**1.35)+.012; side=(np.abs(x)-half)*.86
    d2=smax(side,-(z+.09),.02); d2=smax(d2,z-H*.985,.03)
    shell=np.abs(yb)-.030*(1-.45*np.clip(t,0,1)); d=smax(d2,shell,.022)
    half2=(W-.030)*(1-np.clip(t/.90,0,1)**1.30); s2=(np.abs(x)-half2)*.86; hol=smax(smax(s2,z-H*.84,.02),yb+.004,.012); hol=smax(hol,-(yb+.075),.01); return smax(d,-hol,.014)
C=lambda h: np.array([(lambda c: c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5)],F)
GREY,DARK,WHITE,PINK,BLUSH=C('#9aa1b6'),C('#3f445c'),C('#fafbff'),C('#ff8f9c'),C('#ffb4b8')
def noise3(p,s,seed=0):
    r=np.random.default_rng(seed); out=0
    for i in range(6):
        k=r.normal(size=3)*s*(1+.35*i); out=out+np.sin(p@k.astype(F)+r.random()*6.28)
    return out/6**.5*.8
def head_paint(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; n=noise3(p,16,1)*.010; xx=x+n
    a=np.arctan2(-y,z+.12)                                               # angle over the skull: 0 top .. pi/2 front
    front=ss(.02,-.05,y)
    st=np.maximum(ss(.040,.028,np.abs(xx)),ss(.022,.012,np.abs(xx-.108-.10*np.clip(z-.2,0,1))))*ss(.115,.150,z+n)*ss(.30,.10,y)
    st=np.maximum(st,ss(.018,.010,np.abs(xx-.185-.22*np.clip(z-.2,0,1)))*ss(.155,.19,z+n)*ss(.30,.10,y)*.9)
    back=ss(.02,.06,y)*ss(.030,.014,np.abs(((z*1.0+.02*np.sin(x*9)+n*1.3)%.125)-.062))*.85  # stripes round the back
    ck=0
    for zc,w,x0 in ((-.015,.013,.325),(-.085,.015,.315),(-.155,.013,.300)): ck=np.maximum(ck,ss(w+.006,w-.004,np.abs(z-zc+.35*(x-.33)+n))*ss(x0,x0+.045,x)*ss(.10,.03,y))
    st=np.clip(np.maximum(np.maximum(st,back),ck),0,1)[:,None]
    col=GREY*(1-st)+DARK*st
    wm=ss(.034,-.004,np.minimum(ell(np.stack([x,y,z],-1),(.066,-.345,-.125),(.105,.10,.082)),ell(np.stack([x,y,z],-1),(0,-.29,-.225),(.13,.13,.085)))+n*.9)[:,None]; col=col*(1-wm)+WHITE*wm
    ey=ss(.058,.016,ln(np.stack([x,y,z],-1)-V(*EYE))-ER+n*.6)[:,None]*.45; col=col*(1-ey)+(GREY*.4+WHITE*.6)*ey    # lighter ring round the eyes
    bl=ss(.085,.02,ln(np.stack([x,y,z],-1)-V(.292,-.255,-.100)))[:,None]*.72; col=col*(1-bl)+BLUSH*bl
    return col
def mouthline(p):
    q=p.copy(); q[:,0]=np.abs(q[:,0]); c=cap(q,(0,-.44,-.095),(0,-.435,-.150),0.); c=np.minimum(c,cap(q,(0,-.435,-.150),(.050,-.425,-.176),0.)); return np.minimum(c,cap(q,(.050,-.425,-.176),(.098,-.393,-.156),0.))
def open_d(p):
    q=p.copy(); q[:,0]=np.abs(q[:,0]); return ell(q,(EYE[0]+.004,EYE[1]-.150,EYE[2]),(.133,.126,.130))   # distance to the eye opening
KEEP=[None]
def head_fur(f0,fo,n=112000,seed=3):
    c=(0,.0,-.02); d=fib(n,seed,.7); p=raysurf(f0,c,d,.12,.75); nr=grad(f0,p,2e-3); x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
    ed=open_d(p); rs=ln(np.stack([x,y,z],-1)-V(*EYE)); mz=ell(np.stack([x,y,z],-1),(.066,-.345,-.125),(.105,.10,.082))
    L=.040+.018*ss(-.02,.2,y)+.030*ss(.27,.40,x)*ss(.12,-.05,z)*ss(.2,0,y); L=L*(1-.62*ss(.10,-.01,mz)); L=np.where(z>.05,L*(1-.35*ss(-.10,-.30,y)),L)
    L=np.minimum(L,.0170+.34*np.maximum(ed,0)); ml=mouthline(p); L=np.minimum(L,.010+.42*np.maximum(ml-.006,0)); nose=ln((p-V(0,-.440,-.052))/V(1.15,1,1)); L=np.minimum(L,.010+.35*np.maximum(nose-.045,0))
    keep=(ed>.0015)&(rs>0.1695)&(nose>.040)&(ml>.0062)
    if KEEP[0] is None: KEEP[0]=keep
    keep=KEEP[0]
    flow=nz(p-V(0,-.52,-.05)); flow=flow+V(0,.35,-.18)+np.stack([np.sign(p[:,0])*.25*ss(.05,.30,x),0*x,-.25*ss(.05,.3,x)],-1)*ss(.05,-.05,y)[:,None]
    flow=np.where((z>.10)[:,None]&(y<.05)[:,None],flow+V(0,.2,.55),flow)
    lift=.40+.12*ss(.27,.40,x)*ss(.12,-.05,z); lift=lift-.10*ss(.05,0,ed); rim=ss(.045,.0,ed)[:,None]; away=nz(np.stack([p[:,0]-np.sign(p[:,0])*EYE[0],0*x,p[:,2]-EYE[2]],-1)); flow=flow*(1-rim)+away*rim*1.2
    m=keep; P,W=strands(p[m],nr[m],flow[m],L[m],lift[m],curl=.13,clump=.42,csize=.030,k=5,seed=seed,w0=.0024,w1=.00035); col=head_paint(p[m]); 
    r=np.random.default_rng(7); col=col*(.86+.28*r.random((len(col),1))).astype(F); return P,W,col.astype(F),p[m]
def ear_fur(v,f,n=15000,seed=5):
    p,nr=sample(v,f,n,seed); g=grad(ear_sdf,p,2e-3); inner=(g[:,1]<-.05)&(np.abs(p[:,0])<.116*(1-np.clip(p[:,2]/.262,0,1)**1.3))&(p[:,2]>-.06)
    flow=V(0,.15,1.)+np.stack([np.sign(p[:,0])*.25,0*p[:,0],0*p[:,0]],-1); L=.026+.010*ss(.2,-.05,p[:,2]); m=~inner&(p[:,2]>-.075)
    P,W=strands(p[m],g[m],np.broadcast_to(flow,p.shape)[m],L[m],.32,curl=.12,clump=.35,csize=.022,seed=seed,w0=.0022,w1=.0003); r=np.random.default_rng(1)
    tip=ss(.17,.29,p[m][:,2])[:,None]*.75; col=GREY*(1-tip)+DARK*tip; col=col*(.86+.28*r.random((len(col),1)))
    # long pale tufts at the inner edges
    q,_=sample(v,f,60000,seed+1); gq=grad(ear_sdf,q,2e-3); e=(gq[:,1]<-.1)&(np.abs(np.abs(q[:,0])-.105*(1-np.clip(q[:,2]/.27,0,1)**1.3))<.020)&(q[:,2]>-.03)&(q[:,2]<.17)&(q[:,1]>-.05); q=q[e][:650]; gq=gq[e][:650]
    fl=np.stack([-np.sign(q[:,0])*.85,-.25+0*q[:,0],.75+0*q[:,0]],-1); P2,W2=strands(q,gq,fl,.050+.035*r.random(len(q)),.42,curl=.22,clump=.5,csize=.02,seed=9,w0=.0022,w1=.0003); c2=np.broadcast_to(WHITE*.95,(len(q),3))
    return np.concatenate([P,P2]).astype(F),np.concatenate([W,W2]).astype(F),np.concatenate([col,c2]).astype(F)
def nose_sdf(p):
    q=(p-V(0,-.436,-.060))/1.12; x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]
    d=ell(np.stack([x,y,z],-1),(0,0,.010),(.040,.030,.018)); d=smin(d,ell(np.stack([x,y,z],-1),(0,.002,-.010),(.018,.024,.020)),.022)
    d=smax(d,-ell(np.stack([x,y,z],-1),(.022,-.026,-.004),(.0075,.010,.0045)),.006); return d
def tongue_sdf(p):
    x=np.abs(p[...,0]); d=ell(p,(0,-.330,-.192),(.052,.085,.020)); return smax(d,-cap(p,(0,-.45,-.170),(0,-.25,-.168),.006),.008)
def lid_fur(n=9000,seed=11):
    d=fib(n*2,seed,.7); d=d[d[:,2]>.035]; r=np.random.default_rng(seed); p=d*0.15199; flow=np.stack([d[:,0]*.4,0*d[:,0]+.1,1.+0*d[:,0]],-1)
    P,W=strands(p,d,flow,.0165+0*d[:,0],.30,curl=.12,clump=.3,csize=.02,seed=seed,w0=.0020,w1=.0003); col=GREY*.92; col=np.broadcast_to(col,(len(p),3))*(.86+.28*r.random((len(p),1))); lash=ss(.075,.035,d[:,2])[:,None]; col=col*(1-lash)+C('#23242f')*lash; return P,W,col
def brow_fur(n=900,seed=12):
    r=np.random.default_rng(seed); u=r.random(n)*2-1; a=r.random(n)*6.28; rad=.016*np.sqrt(np.clip(1-u*u*.85,0,1)); p=np.stack([u*.062,-.004+np.cos(a)*rad*.4,np.sin(a)*rad],-1).astype(F); nr=nz(np.stack([0*u,-1.+0*u,np.sin(a)*.35],-1)).astype(F)
    P,W=strands(p,nr,np.stack([.9+0*u,-.1+0*u,.30+0*u],-1).astype(F),.030,.34,curl=.16,clump=.4,csize=.02,seed=seed,w0=.0026,w1=.0004); return P,W,np.broadcast_to(DARK*.55,(n,3))*(.8+.4*r.random((n,1)))
LEVELS=(0,.25,.5,.75,1.)
def cavity(o,p):
    q=p.copy(); q[:,0]=np.abs(q[:,0]); return ell(q,(0,-.395,-.176-.030*o),(.045+.045*o,.125,.012+.050*o))
Q=lambda P: np.clip(np.round(P*50000),-32767,32767).astype(np.int16)      # 0.02 mm steps
def save_fur(out,k,P,W,c):
    out['p'+k]=Q(P); out['w'+k]=np.clip(W*2e6,0,65535).astype(np.uint16)[:,:1]; out['k'+k]=np.clip(np.sqrt(np.clip(c,0,1))*255,0,255).astype(np.uint8)
if __name__=='__main__':
    t=time.time(); out={}; h=.0085 if len(sys.argv)<2 else float(sys.argv[1]); furs=[]
    for i,o in enumerate(LEVELS):
        fo=head_sdf(o); v,f=mesh(fo,(-.52,-.50,-.42),(.52,.46,.46),h); out[f'v{i}'],out[f'f{i}']=v,f; c=head_paint(v); e=ss(.009,.001,open_d(v))[:,None]*.85; c=c*(1-e)+C('#2a2b3a')*e; ml=ss(.010,.005,mouthline(v))[:,None]*(1. if o==0 else .4); c=c*(1-ml)+C('#2a1a22')*ml; out[f'c{i}']=c
        P,W,c,rt=head_fur(head_sdf(o),fo); furs.append((P,W,c,rt)); print(o,len(v),len(P),round(time.time()-t,1),flush=True)
    rt=furs[0][3]; dyn=(np.abs(rt[:,0])<.24)&(rt[:,1]<-.10)&(rt[:,2]<-.055)
    save_fur(out,'S',*[a[~dyn] for a in furs[0][:3]])
    for i,o in enumerate(LEVELS):
        P,W,c,r=[a[dyn] for a in furs[i]]; ok=np.ones(len(P),bool) if o==0 else (cavity(o,r)>.007); save_fur(out,str(i),P[ok],W[ok],c[ok]); print('dyn',i,ok.sum(),'dropped',(~ok).sum())
    v,f=mesh(ear_sdf,(-.21,-.12,-.12),(.21,.12,.34),.006); out['ev'],out['ef']=v,f; P,W,c=ear_fur(v,f); save_fur(out,'E',P,W,c); print('ear',len(v),len(P))
    # depth of the forehead at the brows, and closed-mouth lines (neutral / smile) laid on the surface
    f0=head_sdf(0.); front=lambda x,z: raysurf(f0,(0,0,0),np.repeat(V(0,-1,0)[None],len(x),0),.05,.6) if 0 else None
    def frontal(xz):
        y=np.full(len(xz),-.60,F)
        for _ in range(60): y+=np.clip(f0(np.stack([xz[:,0],y,xz[:,1]],-1).astype(F)),-.02,.04)*.8
        return y
    zz=np.linspace(.12,.34,45,dtype=F); out['browy']=np.stack([zz,frontal(np.stack([0*zz+.192,zz],-1))],-1)
    def mline(sm):
        t=np.linspace(0,1,15); stem=np.stack([0*t,-.092-.056*t],-1); u=np.linspace(0,1,30); w=.098+.030*sm; side=np.stack([w*u,-.148-(.030-.004*sm)*np.sin(np.pi*np.minimum(u*1.18,1.))**.8+(.006+.040*sm)*u**2.2],-1); L=[]
        for q in (stem,side,side*np.array([-1,1])): L.append(np.stack([q[:,0],frontal(q)-.0035,q[:,1]],-1))
        return np.concatenate(L)
    out['ml0'],out['ml1']=mline(0.),mline(1.)
    save_fur(out,'L',*lid_fur()); save_fur(out,'B',*brow_fur())
    out['nv'],out['nf']=mesh(nose_sdf,(-.07,-.49,-.11),(.07,-.38,-.01),.0025); out['tv'],out['tf']=mesh(tongue_sdf,(-.08,-.44,-.24),(.08,-.22,-.15),.004)
    np.savez_compressed('geo/head2.npz',**out); print('saved',round(time.time()-t,1))
