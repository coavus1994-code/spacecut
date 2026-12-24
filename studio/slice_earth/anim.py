# The Space Cut - "Slicing the Earth": direction. needs scene.py in the same namespace
import time
END=810; Z0=1.62; HOVER=np.array([0,0,Z0])
R=dict(r1=dict(a=45,cut=62,s0=72,s1=128,b=135),r2=dict(a=135,cut=147,s0=148,s1=231,b=240),r3=dict(a=240,cut=250,s0=280,s1=337,b=345),r4=dict(a=345,cut=353,s0=383,s1=428,b=435),r5=dict(a=435,cut=443,s0=473,s1=531,b=540),r6=dict(a=540,cut=548,s0=592,s1=697,b=810))
BH0,BH1,POP=688,772,782
ss=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
lerp=lambda a,b,t:a+(b-a)*t
def rnd(f):
    for k,r in R.items():
        if r['a']<=f<r['b']: return k,r
    return 'r6',R['r6']
def simt(r,f):
    """simulation time (frames) shown at video frame f; the end of a round plays backwards"""
    if f<r['s0']: return 0.
    if f<=r['s1']: return float(f-r['s0'])
    u=(f-r['s1'])/(r['b']-r['s1']); return (r['s1']-r['s0'])*(1-ss(u))
# ------------------------------------------------------------------ rigid pieces
class Pieces:
    def __init__(s,name,mat):
        z=np.load(P('geo',name+'.npz')); b=np.load(P('geo','b_'+name+'.npz')); s.pid=z['pid']; s.L=(z['v']-z['com'][z['pid']]).astype(np.float32); s.p=b['p']/4096.; s.q=b['q']/32000.
        s.o=mesh_obj('E_'+name,z['v'],z['f'],[mat],True,{'rest':('FLOAT_VECTOR',z['v']),'skin':('FLOAT',z['skin'].astype(np.float32)),'velocity':('FLOAT_VECTOR',z['v']*0)}); s.o.hide_render=True
    def at(s,t):
        t=min(max(t,0),len(s.p)-1.001); i=int(t); a=t-i; p=s.p[i]*(1-a)+s.p[i+1]*a; q=s.q[i]*(1-a)+s.q[i+1]*a; q=q/np.linalg.norm(q,axis=1,keepdims=True); x,y,z,w=q.T
        M=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3).astype(np.float32)
        return np.einsum('nij,nj->ni',M[s.pid],s.L)+p[s.pid].astype(np.float32)
    def bullet(s,t,T):
        """the planet hangs in the air as thousands of drifting cubes"""
        if not hasattr(s,'c0'):
            rg=np.random.default_rng(55); s.c0=s.p[0]-HOVER; s.r0=np.linalg.norm(s.c0,axis=1); s.ax=rg.normal(size=s.c0.shape); s.ax/=np.linalg.norm(s.ax,axis=1,keepdims=True); s.rs=rg.uniform(.25,1.,len(s.c0)); s.rj=1+rg.normal(size=len(s.c0))*.10
        e=1-math.exp(-t/7.); dr=.0022*t; sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); g=e*(.04+.36*sm(.34,.62,s.r0)+.34*sm(.86,.93,s.r0))*s.rj+dr*(.2+s.r0)
        cv=np.array([math.sin(math.radians(-26)),-math.cos(math.radians(-26)),.18]); n=s.c0/np.maximum(s.r0,1e-6)[:,None]; c=n@cv; lat=n-c[:,None]*cv; lat/=np.maximum(np.linalg.norm(lat,axis=1,keepdims=True),1e-3)
        op=e*sm(.05,.75,c)*sm(.26,.40,s.r0)*(.45+.55*s.r0); q=s.c0*(1+g)[:,None]+lat*(op*.80*s.rj)[:,None]+cv*(op*.25)[:,None]; q[:,2]=q[:,2]*.92+.26*e; q=q+HOVER; q[:,2]=np.where(q[:,2]<.06,.06+(.06-q[:,2])*.10,q[:,2]); a=s.rs*(1.5*(1-math.exp(-t/8.))+.012*t)
        k=s.ax; ca=np.cos(a); sa=np.sin(a); L=s.L; K=k[s.pid]; C=ca[s.pid][:,None]; S_=sa[s.pid][:,None]; return (L*C+np.cross(K,L)*S_+K*(K*L).sum(1,keepdims=True)*(1-C)+q[s.pid]).astype(np.float32)
    def show(s,r,f):
        if r is R['r5']: at=lambda f_:s.bullet(simt(r,f_),0)
        else: at=lambda f_:s.at(simt(r,f_))
        v=at(f); vel=(at(f+.25)-at(f-.25))*60.; sp=np.linalg.norm(vel,axis=1,keepdims=True); vel=vel*np.minimum(1,6.5/np.maximum(sp,1e-6)); set_co(s.o,v); s.o.data.attributes['velocity'].data.foreach_set('vector',vel.astype(np.float32).ravel())
# ------------------------------------------------------------------ one million grains
class Grains:
    def __init__(s,mat):
        z=np.load(P('geo','g6.npz')); s.g=z['g'].astype(np.float32)/16000; s.par=z['par']; s.r=float(z['r']); s.s=z['s']; s.off=s.g-s.s[s.par]; s.p=np.cumsum(np.load(P('geo','b_r6.npz'))['p'],axis=0,dtype=np.int16).astype(np.float32)/4096; s.rad=s.r*1.12
        rr=np.linalg.norm(s.g,axis=1); s.skin=(rr>.985).astype(np.float32); n=len(s.g)
        pc=bpy.data.pointclouds.new('Grains'); pc.resize(n); s.pc=pc; s.set('position','FLOAT_VECTOR',s.g+HOVER); s.set('rest','FLOAT_VECTOR',s.g*(np.where(rr<.955,.884*rr/.955,.884+(rr-.955)*.116/.045)/np.maximum(rr,1e-6))[:,None]); s.set('skin','FLOAT',s.skin); s.set('radius','FLOAT',np.full(n,s.rad)); s.set('hot','FLOAT',np.zeros(n)); pc.materials.append(mat)
        s.o=bpy.data.objects.new('Grains',pc); bpy.context.scene.collection.objects.link(s.o); s.o.hide_render=True; s.bh=None
    def set(s,k,t,a):
        at=s.pc.attributes.get(k) or s.pc.attributes.new(k,t,'POINT'); at.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',np.asarray(a,np.float32).ravel())
    def sim(s,t):
        t=min(max(t/2,0),len(s.p)-1.001); i=int(t); a=t-i; g=lambda k:s.p[min(max(k,0),len(s.p)-1)]; p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2); return .5*(2*p1+(p2-p0)*a+(2*p0-5*p1+4*p2-p3)*a*a+(3*p1-p0-3*p2+p3)*a**3)
    def blackhole(s):
        """swirl every simulated particle into the hole; positions per video frame BH0..BH1"""
        p=s.sim(BH0-R['r6']['s0']).astype(np.float64); v=np.zeros_like(p); c=np.array([0,0,1.62]); rng=np.random.default_rng(9); n=len(p); K=8; dt=1/30/K; out=[]; alive=np.ones(n); kj=.75+.5*rng.random(n); tilt=np.array([.18,-.42,.89]); tilt/=np.linalg.norm(tilt)
        for f in range(BH1-BH0+1):
            out.append((p.astype(np.float32).copy(),alive.astype(np.float32).copy())); u=f/(BH1-BH0); G=2.4+62*u**1.7; sq=max(0,u-.80)*.20
            for _ in range(K):
                d=c-p; r=np.linalg.norm(d,axis=1)+1e-6; n_=d/r[:,None]; reach=np.clip((.75+8.5*u**1.0-r*(.9+.35*kj))/.5,0,1)
                a=n_*(G*kj*reach/(r+.25))[:,None]; tg=np.cross(tilt,-n_); a+=tg*(G*.62*reach/(r+.35))[:,None]; a-=tilt*((p-c)@tilt)[:,None]*(reach*6*np.clip(1.4-r,0,1))[:,None]
                a-=v*(1.1+2.2*np.clip(.8-r,0,1))[:,None]*1.0; a[:,2]-=(1-reach)*0; v+=a*dt; p+=v*dt; p+=(c-p)*sq*(.6+kj[:,None]); alive=np.where(r<.17,0,alive)
        s.bh=out; print('bh left',alive.mean())
    def show(s,f):
        r=R['r6']; n=len(s.g)
        if f<BH0:
            q=s.sim(f-r['s0']); w=(s.sim(f+.5-r['s0'])-s.sim(f-.5-r['s0']))*30.; al=1; spread=1
        else:
            i=min(f-BH0,len(s.bh)-1); j=min(i+1,len(s.bh)-1); q,al=s.bh[i]; w=(s.bh[j][0]-q)*30.
            d=np.linalg.norm(q-HOVER,axis=1); spread=np.clip(d/1.1,.25,1)[s.par][:,None]; al=(al*np.clip((d-.15)/.25,.35,1))[s.par]; s.set('hot','FLOAT',np.clip((1.15-d)/.9,0,1)[s.par])
        s.set('position','FLOAT_VECTOR',q[s.par]+s.off*spread); s.set('radius','FLOAT',np.full(n,s.rad)*al)
        sp=np.linalg.norm(w,axis=1,keepdims=True); w=w*np.minimum(1,6/np.maximum(sp,1e-6)); s.set('velocity','FLOAT_VECTOR',w[s.par]); s.pc.update_tag()
# ------------------------------------------------------------------ lava droplets: closed form in simulation time
class Drops:
    def __init__(s,mat):
        import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1); s.u=np.array([v.co[:] for v in b.verts],np.float32); fc=np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); s.n=620; m=len(s.u)
        f=(fc[None]+(np.arange(s.n)*m)[:,None,None]).reshape(-1,3); s.o=mesh_obj('Drops',np.zeros((s.n*m,3)),f,[mat],True,{'velocity':('FLOAT_VECTOR',np.zeros((s.n*m,3))),'hot':('FLOAT',np.ones(s.n*m))}); s.ev={}
        rng=np.random.default_rng(12); n1=np.load(P('geo','r1n.npy')); n2=np.array([.8,-.6,0]); 
        def disc(n,k,r0,r1):
            a=np.cross(n,[0,.3,1.]); a/=np.linalg.norm(a); b=np.cross(n,a); t=rng.random(k)*6.283; r=np.sqrt(rng.uniform(r0*r0,r1*r1,k)); d=a*np.cos(t)[:,None]+b*np.sin(t)[:,None]; return d*r[:,None],d
        def emit(k,T,p,v,sz): s.ev.setdefault(k,[]).append((np.broadcast_to(T,len(p)).astype(float),p+HOVER,v,sz))
        q,d=disc(n1,330,.2,.97); emit('r1',-6+rng.random(330)*7,q,d*(1.0+2.6*rng.random((330,1)))+n1*rng.normal(size=(330,1))*.6+rng.normal(size=(330,3))*.35+[0,0,1.2],.010+.030*rng.random(330)**3)
        q,d=disc(n1,40,.05,.8); emit('r1',10+rng.random(40)*14,q*.7+[-.3,-.1,-.45],rng.normal(size=(40,3))*.12+[0,-.35,-.2],.010+.02*rng.random(40)**2)
        for i in range(10):
            u=1-2*(i+1)/11; k=52; rr=np.sqrt(max(.05,1-u*u)); q,d=disc(n2,k,.1,rr*.97); emit('r2',i*3.75-1.5+rng.random(k),q+n2*u,d*(.8+2.*rng.random((k,1)))+n2*rng.normal(size=(k,1))*.4+rng.normal(size=(k,3))*.3+[0,0,1.0],.009+.026*rng.random(k)**3)
        for k,c,sp in (('r3',560,2.6),('r4',600,2.9),('r5',600,3.2)):
            d=rng.normal(size=(c,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); emit(k,-30+rng.random(c)**.8*38,d*.98,d*(.6+sp*rng.random((c,1))**1.6)+rng.normal(size=(c,3))*.4+[0,0,.7],.007+.024*rng.random(c)**3)
        for k in s.ev: s.ev[k]=[np.concatenate(x) for x in zip(*s.ev[k])]
    def pos(s,k,t):
        T,p,v,sz=s.ev[k]; g=11.; a=np.maximum(t-T,0); x=p+v*a[:,None]/30; x[:,2]-=.5*g*(a/30)**2; vz=v[:,2]-g*a/30; on=(np.abs(x[:,0])<1.72)&(np.abs(x[:,1]-.05)<1.22); 
        # landing time and spot
        def land(h): return (v[:,2]+np.sqrt(np.maximum(v[:,2]**2+2*g*(p[:,2]-h),0)))/g*30
        tb=land(0.0); xb=p+v*tb[:,None]/30; onb=(np.abs(xb[:,0])<1.72)&(np.abs(xb[:,1]-.05)<1.22); tl=np.where(onb,tb,land(-.24)); xl=p+v*tl[:,None]/30; xl[:,2]=np.where(onb,0,-.24)+.002; ld=a>=tl
        s.heat=np.where(ld,np.exp(-(a-tl)/np.where(onb,26.,13.)),1.); return np.where(ld[:,None],xl,x),np.where(ld[:,None],0,np.stack([v[:,0],v[:,1],vz],1)),sz*(t>=T)*np.where(ld&~onb,.55,1.),np.clip((a-tl)/3,0,1)*ld
    def show(s,k,t,dt=1.):
        n,m=s.n,len(s.u); V=np.zeros((n,m,3),np.float32); V[:,:,2]=-50; W=np.zeros_like(V)
        if k in s.ev:
            x,v,sz,ld=s.pos(k,t); c=min(n,len(x)); sp=np.linalg.norm(v,axis=1); e=np.where(sp[:,None]>.2,v/np.maximum(sp,1e-6)[:,None],[0,0,1.]); st=1+np.minimum(sp*.09,.7)
            al=s.u@e.T   # m,n
            q=s.u[None]*(sz[:,None,None]*(1/np.sqrt(st))[:,None,None])+ (al.T*(sz*(st-1/np.sqrt(st)))[:,None])[:,:,None]*e[:,None,:]
            q[:,:,:2]*=(1+1.1*ld)[:,None,None]; q[:,:,2]*=(1-.72*ld)[:,None]; q=q+x[:,None]; q[sz<=0]=-50; V[:c]=q[:c]; W[:c]=(v*dt)[:c,None]
        ht=np.ones((n,m),np.float32)
        if k in s.ev: ht[:c]=s.heat[:c,None]
        s.o.data.attributes['hot'].data.foreach_set('value',ht.ravel())
        set_co(s.o,V.reshape(-1,3)); sp=np.linalg.norm(W,axis=2,keepdims=True); W*=np.minimum(1,9/np.maximum(sp,1e-6)); s.o.data.attributes['velocity'].data.foreach_set('vector',W.ravel())
# ------------------------------------------------------------------ knives
def kmat(x,z,loc,sc):
    x=Vector(x).normalized(); z=Vector(z); z=(z-x*z.dot(x)).normalized(); y=z.cross(x); m=Matrix((x,y,z)).transposed().to_4x4(); return Matrix.Translation(Vector(loc))@m@Matrix.Scale(sc,4)
def slerp(a,b,t): return a.slerp(b,t)
EV=[]
def knives():
    """key every knife on every frame (so that motion blur has real curves)"""
    rng=np.random.default_rng(21); n1=np.load(P('geo','r1n.npy')); n2=np.array([.8,-.6,0]); H=Vector((0,0,Z0)); tr=[]; far=Matrix.Translation((0,0,-60))
    keys={}   # knife -> {frame: (loc, quat, scale)}
    def put(i,f,m): keys.setdefault(i,{})[f]=m
    # round 1: one giant blade swings along the cutting plane
    t=np.cross(n1,np.cross([0,0,-1.],n1)); t/=np.linalg.norm(t); M=np.cross(n1,t); M=-M if M[0]>0 else M
    for f in range(43,78):
        if f<60: u=ss((f-46)/9); d=lerp(-5.4,-2.05,u)-.30*ss((f-55)/5)+.02*math.sin(f*1.7); tw=lerp(.5,.0,u)
        else: u=(f-60)/6; d=lerp(-2.43,3.3,min(1,u))+max(0,f-66)*.5; tw=0
        loc=np.array(H)+M*d-t*.15; x=np.array(t)*math.cos(tw)+n1*math.sin(tw); put(0,f,kmat(x,-M,loc,1.42))
    # round 2: ten quick chops
    h=np.array([-.6,-.8,0]); 
    for f in range(134,200):
        c=(f-148)/3.75+.55; i=math.floor(c); a=c-i; up=2.55; dn=.42
        if c<0: z=lerp(4.6,up,ss((f-136)/9)); u=1-2/11
        elif i<10: u=1-2*(i+1)/11; z=lerp(up,dn,ss(a/.5)) if a<.5 else lerp(dn,up,ss((a-.5)/.5)); u=u if a<.72 else lerp(u,u-2/11,(a-.72)/.28)
        else: u=-.9; z=lerp(up,5.5,ss((c-10)/2.5))
        loc=n2*u*1.02+h*-.12; put(0,f,kmat(h*-1 if False else h,(0,0,1),(loc[0],loc[1],z),.98))
    # later rounds: a flock of knives zig-zags through the planet
    def flock(k,cnt,sc,dur,wait,base):
        r=R[k]; 
        for j in range(cnt):
            ang=(j+rng.random()*.6)/cnt*6.283; f=r['a']+1+int(rng.integers(0,4)); g=rng.integers(0,2)
            def spot(a,rad): return Vector((math.cos(a)*rad,rng.uniform(-.8,.35),max(math.sin(a)*rad,-.95)))+H
            p=spot(ang,1.60); out=spot(ang,4.4); st=r['cut']-4; X=rng.normal(size=3); 
            def pose(p,d,ax): 
                d=Vector(d).normalized(); x=Vector(ax); x=(x-d*x.dot(d)); return kmat(x,-d,p,sc)
            d=(H-p); ax=(rng.normal(),rng.normal()*.35,rng.normal()); m0=pose(p,d,ax); mo=pose(out,d,ax)
            for ff in range(r['a']-1,st+1): u=ss((ff-r['a'])/max(1,st-r['a'])); m=mo.lerp(m0,u); put(base+j,ff,m)
            f=st+int(j*dur/cnt)+1
            for ff in range(st+1,f+1): put(base+j,ff,Matrix.Translation((0,0,.02*math.sin(ff*2.1+j)))@m0)
            cur=m0; cp=p
            while f<r['s0']-dur-1:
                off=Vector(rng.normal(size=3)*.38); a2=math.atan2((H-cp).z,(H-cp).x)+rng.normal()*.45; q=spot(a2,1.62); d=q-cp; ax=(rng.normal(),rng.normal()*.35,rng.normal()); m1=pose(cp,d,ax); 
                for w in range(1,wait+1): put(base+j,f+w,cur.lerp(m1,ss(w/wait)))
                f+=wait; EV.append((k,int(f),dur,float(cp.x),float(q.x)))
                for w in range(1,dur+1):
                    m=m1.copy(); u=w/dur; m.translation=cp.lerp(q,u*u*(3-2*u)*.35+u*.65); put(base+j,f+w,m)
                f+=dur; cur=m1.copy(); cur.translation=q; cp=q
            o2=(cp-H).normalized()*5.2+H; 
            for w in range(1,11): m=cur.copy(); m.translation=cp.lerp(o2,(w/9)**1.6); put(base+j,f+w,m)
    flock('r3',6,.60,5,4,0); flock('r4',10,.54,4,3,0); flock('r5',14,.50,4,3,0); flock('r6',18,.46,3,2,0)
    obs=[]
    for i,k in keys.items():
        o=knife(f'Knife{i}'); o.rotation_mode='QUATERNION'; pq=None; prev=False
        fs=sorted(k); L=[];Q=[];S=[]
        for f in fs:
            l,q,s=k[f].decompose(); 
            if pq is not None and pq.dot(q)<0: q.negate()
            pq=q.copy(); L.append(l);Q.append(q);S.append(s)
        o.location=(0,0,-60); act=bpy.data.actions.new(o.name); 
        for idx,f in enumerate(fs):
            o.location=L[idx]; o.rotation_quaternion=Q[idx]; o.scale=S[idx]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); o.keyframe_insert('scale',frame=f)
        o['spans']=fs; obs.append((o,set(fs)))
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    return obs,keys
def fcurves(o):
    a=o.animation_data.action
    if hasattr(a,'fcurves'):
        try: return list(a.fcurves)
        except Exception: pass
    out=[]
    for ly in a.layers:
        for st in ly.strips:
            for cb in st.channelbags: out+=list(cb.fcurves)
    return out
# ------------------------------------------------------------------ Cosmo
_kk={}
def ride(f,lx,lz):
    """point on the back of knife 0"""
    k=_kk.get(0,{}); f=min(f,max(k)); i=math.floor(f); a=f-i; m=k[i]; q=np.array(m@Vector((lx,0,lz))); return q if a<1e-6 or i+1 not in k else q*(1-a)+np.array(k[i+1]@Vector((lx,0,lz)))*a
def cosmo_pose(f):
    """expression, location, rotation(z,y), scale"""
    S=.62; g=np.array([-1.26,-.98,0.]); a=np.array([-1.26,-.60,2.02]); B=.80
    hop=lambda t0,h,l:max(0,4*h*((f-t0)/l)*(1-(f-t0)/l)) if t0<=f<=t0+l else 0
    bob=np.array([.05*math.sin(f*.105),0,.07*math.sin(f*.15)])
    def leap(p,q,u,h): u=min(1,max(0,u)); return p*(1-u)+q*u+np.array([0,0,4*h*u*(1-u)])
    if f<78:      # he swings the giant blade, then jumps off
        if f<=66: return ('hero' if f<60 else 'shock'),ride(f,-.05,.60)+[0,-.05,-.10],.30,(-.55 if f<60 else -.55+.5*(f-60)/6),B
        return 'shock',leap(ride(66,-.05,.60),g,(f-66)/12,.55),.35,-6.28*min(1,(f-66)/12),lerp(B,S,(f-66)/12)
    if f<135: z=hop(94,.10,7)+hop(110,.18,9)+hop(121,.12,8); return ('shock' if f<92 else 'hero'),g+[0,0,z],.35,0,S
    if f<146: return 'calm',leap(g,ride(146,.55,.58),(f-136)/10,.35),.35,0,lerp(S,B,(f-136)/10)
    if f<187: return ('hero' if (f-148)%7.5<4 else 'shock'),ride(f,.55,.58)+[0,0,-.03],.20,.10*math.sin((f-148)*2*math.pi/7.5),B
    if f<200: return 'shock',leap(ride(186,.55,.58),g+[.0,-.0,0],(f-187)/13,.25),.35,-6.28*min(1,(f-187)/13),lerp(B,S,(f-187)/13)
    if f<228: z=hop(203,.12,8)+hop(214,.12,8); return 'hero',g+[0,0,z],.35,0,S
    if f<246: u=ss((f-228)/18); return 'worry',g*(1-u)+(a+bob)*u+[0,0,.4*math.sin(u*3.14)],.35,.35*math.sin(u*3.14),lerp(S,B,u)
    if f<BH0:
        k,r=rnd(f); fl=r['cut']<=f<r['s0']; j=np.zeros(3); ry=.12*math.sin(f*.09)
        if fl: u=((f-r['cut'])%10)/10; q=math.sin(math.pi*u)**2; j=np.array([.26*q,.0,.10*q]); ry=.75*q if (f-r['cut'])//10%2==0 else -.55*q      # karate chops with the knives
        d=f-r['s0']; 
        if 0<=d<14: j=np.array([-.10,0,.16])*math.sin(math.pi*d/14); ry=-6.28*ss(d/13)
        e='hero' if fl and (f-r['cut'])%10<6 else 'shock' if fl or 0<=d<10 else 'hero' if 10<=d and f<r['s1'] else 'calm'
        if k=='r5' and f>=r['s0']:
            e='shock' if f<r['s0']+30 else 'hero'; w=ss((f-r['s0'])/(r['s1']-r['s0']))*(1-ss((f-r['s1'])/(r['b']-r['s1']))); o=ss((f-r['s0'])/14)*(1-ss((f-r['s1'])/(r['b']-r['s1']))); th=math.radians(-50*w); p=lerp(a,np.array([-1.0,-2.6,2.62]),o)+bob+j; p=np.array([p[0]*math.cos(th)-p[1]*math.sin(th),p[0]*math.sin(th)+p[1]*math.cos(th),p[2]]); return e,p,.35+th,ry+.35*o*math.sin(f*.11),lerp(B,.62,o)
        return e,a+bob+j,.35,ry,B
    if f<BH1+6:
        u=(f-BH0)/(BH1-BH0); th=u*u*9; rad=lerp(1.0,.0,ss((u-.62)/.38)); o=np.array([0,-.55,1.62]); d=a+bob-o; x=d[0]*math.cos(th)+d[2]*math.sin(th); z=-d[0]*math.sin(th)+d[2]*math.cos(th)
        return ('worry' if u<.12 else 'shock'),o+np.array([x,d[1]*rad,z])*max(rad,.02),.35,-th*1.15,B*max(.02,rad)
    u=ss((f-POP-2)/9); k=1+.35*math.sin(min(1,(f-POP-2)/12)*3.14) if f>POP+2 else 0; return ('hero' if f<END-6 else 'calm'),a+bob,.35,.12*math.sin(f*.09),B*max(.001,u*k)
# ------------------------------------------------------------------ everything together
class Show:
    def __init__(s,pct=100,spp=48,gpu=True):
        s.sc=reset(pct=pct,spp=spp,gpu=gpu); s.cam=stage(); M=np.load(P('geo','orient.npy')); s.em=earth_material(M); s.gm=earth_material(M,'Grain',True); s.hm=None
        dm=lava_material()
        z=np.load(P('geo','whole.npz')); s.wh=mesh_obj('Whole',z['v'],z['f'],[s.em],True,{'rest':('FLOAT_VECTOR',z['v']),'skin':('FLOAT',z['skin'].astype(np.float32))}); s.pc={}; s.gr=None; s.dr=Drops(dm); s.kn,s.kk=knives(); _kk.update(s.kk); s.co=cosmo_objs()
        # black hole: dark ball + photon ring
        bm=simple('Hole','#000000',1.,0,0); bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=1); s.bh=bpy.context.object; s.bh.data.materials.append(bm)
        for p_ in s.bh.data.polygons: p_.use_smooth=True
        rm=simple('Ring','#ffd9a0',.5,0,0,14.); bpy.ops.mesh.primitive_torus_add(major_radius=1.10,minor_radius=.035,major_segments=128,minor_segments=16); s.ring=bpy.context.object; s.ring.data.materials.append(rm)
        b=[n for n in bm.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'][0]; b.inputs['Specular IOR Level'].default_value=0
        l=bpy.data.lights.new('Core','POINT'); l.color=hx('#ff8a2a')[:3]; l.shadow_soft_size=.25; s.core=bpy.data.objects.new('Core',l); s.core.location=HOVER; s.sc.collection.objects.link(s.core)
        s.camkeys()
    def camp(s,f):
        k,r=rnd(f); dist=10.7; el=17.; az=4.*math.sin((f-45)/110.); tx=0; tz=1.30; roll=0
        o=ss((f-r['s0']+4)/22)*(1-ss((f-r['s1'])/(r['b']-r['s1']))) if k!='r6' else ss((f-r['s0'])/60)*(1-ss((f-BH0)/60))
        if k=='r1': dist=lerp(dist,10.0,o); tx=.12*o; tz=1.30-.12*o; dist-=.6*ss((f-48)/12)*(1-ss((f-66)/10))
        elif k=='r2': dist=lerp(dist,11.4,o); tx=.18*o; tz-=.10*o
        elif k in('r3','r4'): dist=lerp(dist,11.6,o); tz-=.12*o; el=17+3*o
        elif k=='r5': o=ss((f-r['s0'])/16)*(1-ss((f-r['s1'])/(r['b']-r['s1']))); dist=lerp(dist,11.9,o); tz+=.12*o; w=ss((f-r['s0'])/(r['s1']-r['s0']))*(1-ss((f-r['s1'])/(r['b']-r['s1']))); az+=-50*w; el=17-3*o
        else: dist=lerp(dist,11.8,o); el=17+3*o; tz-=.12*o; u=ss((f-BH0)/80)*(1-ss((f-BH1-2)/10)); dist-=1.0*u; roll=5*u*math.sin(f*.05)
        if f>=r['cut'] and f<r['s0'] and k in('r3','r4','r5','r6'): dist-=.55*ss((f-r['cut'])/(r['s0']-r['cut']))
        # impacts
        for t0,am in ((64,.05),(96,.05),(293,.05),(397,.06),(474,.06),(POP+1,.07)):
            if f>=t0: q=math.exp(-(f-t0)/4.); az+=am*9*q*math.sin((f-t0)*2.4); tz+=am*q*math.cos((f-t0)*2.9)
        if BH0+20<f<BH1+4: u=(f-BH0-20)/60; az+=.16*u*math.sin(f*2.7); tz+=.010*u*math.sin(f*3.3)
        return dist,az,el,(tx,0,tz),62.,roll,2.4
    def camkey(s,f,fo):
        set_cam(s.cam,*s.camp(fo)); c=s.cam; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    def camkeys(s):
        for f in range(0,END+2): s.camkey(f,f)
    def frame(s,f):
        k,r=rnd(f); t=simt(r,f); t0=time.time(); s.sc.frame_set(int(math.floor(f)),subframe=f-math.floor(f))
        for o in [s.wh,s.bh,s.ring]+[x.o for x in s.pc.values()]+([s.gr.o] if s.gr else []): o.hide_render=True
        cut=t>0 and f<r['b']; jit=np.zeros(3); rot=0
        if k in('r3','r4','r5','r6') and r['cut']<=f<r['s0']: a=.010+.012*(f-r['cut'])/(r['s0']-r['cut']); rg=np.random.default_rng(f); jit=rg.normal(size=3)*a*.6
        if k=='r1' and 62<=f<72: jit=np.array([.03,.0,0])*math.exp(-(f-62)/2.)*math.sin(f*2.5)
        # cut lines
        z=dict(CN0=(1,0,0),CN1=(0,1,0),CN2=(0,0,1),CI0=0,CI1=0,CI2=0,CQ0=-9,CQ1=-9,CQ2=-9)
        fade=1-ss((t-1)/8) if t>0 else 1.
        if f>r['s1']: fade=0
        if k=='r1' and f>=62: z.update(CN0=np.load(P('geo','r1n.npy')),CS0=40.,CO0=0,CQ0=9,CI0=ss((f-61)/3)*(1-ss((t-6)/16) if t>0 else 1)*1.3,CW0=.016)
        if k=='r2' and f>=148: n=min(10,int((f-148)/3.75)+1); z.update(CN0=(-.8,.6,0),CS0=2/11,CO0=-1+2/11,CQ0=-1+2*(n)/11+.03,CI0=fade if t<40 else 0,CW0=.010)
        if k in('r3','r4','r5','r6') and f>=r['cut']:
            K=dict(r3=6,r4=15,r5=34,r6=90)[k]; sp=2.06/K; w=dict(r3=.010,r4=.0060,r5=.0032,r6=.0022)[k]; u=(f-r['cut'])/(r['s0']-2-r['cut'])
            for a in range(3): z.update({f'CS{a}':sp,f'CO{a}':-1.03,f'CQ{a}':-1.03+2.1*min(1,max(0,(u*1.25-a*.125))),f'CI{a}':fade*(1 if k!='r6' else .30),f'CW{a}':w})
        for m in (s.em,s.gm): setv(m,**z)
        puls=1.0 if k in('r1','r2','r3') else 1.25
        if k=='r6' and f>=r['s0']-6 and f<BH0: puls=1.25+.9*math.exp(-max(0,f-r['s0'])/10)
        if k in('r3','r4','r5') and t>0: puls=puls+.7*math.exp(-t/7)
        if k=='r5' and f>=r['s0']: puls=1.25-.30*ss((f-r['s0'])/8)*(1-ss((f-r['s1'])/(r['b']-r['s1'])))
        setv(s.em,GLOW=puls); setv(s.gm,GLOW=puls*1.7)
        s.core.data.energy=0
        # planet
        if k!='r6' or f<r['s0']:
            if not cut or (k=='r1' and f<r['s0']): s.wh.hide_render=False; s.wh.location=HOVER+jit; s.wh.scale=(1,1,1)
            else:
                if k not in s.pc:
                    for q in list(s.pc.values()): bpy.data.objects.remove(q.o,do_unlink=True)
                    s.pc={k:Pieces(k,s.em)}
                s.pc[k].o.hide_render=False; s.pc[k].show(r,f)
        else:
            if f<BH1:
                if s.gr is None:
                    for q in list(s.pc.values()): bpy.data.objects.remove(q.o,do_unlink=True)
                    s.pc={}; s.gr=Grains(s.gm)
                if f>=BH0 and s.gr.bh is None: s.gr.blackhole()
                s.gr.o.hide_render=False; s.gr.show(f)
            if BH0-4<=f<POP:
                u=ss((f-BH0+4)/14); R_=.30*u*(1+.10*ss((f-BH0)/70))+.012*math.sin(f*1.3)*u; R_*=1-ss((f-BH1-1)/(POP-BH1-2)); R_=max(R_,.001)
                for o in (s.bh,s.ring): o.hide_render=False; o.location=HOVER; o.scale=(R_,)*3
                c=s.cam.matrix_world.to_quaternion(); s.ring.rotation_mode='QUATERNION'; s.ring.rotation_quaternion=c; s.core.data.energy=60*u*(R_/.3)
            if f>=POP:
                u=(f-POP)/27; e=1-math.exp(-5.2*u)*math.cos(u*11) if u<1 else 1.; e=max(.02,e if u>0 else .02); s.wh.hide_render=False; s.wh.location=HOVER; s.wh.scale=(e,)*3; s.core.data.energy=0
        # droplets
        s.dr.o.hide_render=not(k in s.dr.ev and (f<r['b'])); 
        if not s.dr.o.hide_render: tt=t if f>r['s1'] else f-r['s0']; s.dr.show(k,tt,1. if f<=r['s1'] else -4.)
        for o,fs in s.kn: o.hide_render=math.floor(f) not in fs
        e,l,rz,ry,sc=cosmo_pose(f)
        cf=1.0 if 78<=f<136 or 200<=f<228 else .62 if f<78 or 146<=f<187 else lerp(1.,.62,(f-136)/10) if f<146 else lerp(.62,1.,(f-187)/13) if f<200 else lerp(1.,.52,ss((f-228)/18))
        if abs(cf-getattr(s,'cf',1.))>.001 or not hasattr(s,'cb'):
            if not hasattr(s,'cb'): s.cb=[(m,[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'][0]) for m in bpy.data.materials if m.name.startswith('cos')]; s.cb=[(b,tuple(b.inputs['Base Color'].default_value)) for m,b in s.cb]
            for b,c in s.cb: b.inputs['Base Color'].default_value=(c[0]*cf,c[1]*cf,c[2]*cf,1)
            s.cf=cf
        for n,o in s.co.items(): o.hide_render=n!=e; o.location=l; o.rotation_euler=Euler((0,ry,rz)); o.scale=(sc,)*3
        s.sc.view_layers[0].update(); return time.time()-t0
    def render(s,f,path): 
        a=s.frame(f); t=time.time(); s.sc.render.filepath=path; bpy.ops.render.render(write_still=True); return a,time.time()-t
