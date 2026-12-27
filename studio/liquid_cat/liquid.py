# "100% cat": Cosmo pours out of a tap like a liquid and fills a glass. Needs gpu, kit, cosmo2, t_head, props, acting, t_moon, shots
EROT=globals().get('EROT',100); R_=math.radians; TAU=2*math.pi
CG,CD,CW=[np.array(hx(c)[:3]) for c in('#8f98b4','#2b3048','#ffffff')]
sm=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def wob(a,b,s=0.): return (np.sin(a*3.1+s)+np.sin(b*4.3+s*1.7)+.6*np.sin(a*7.7-b*5.1+s*2.3)+.4*np.sin(a*13.+b*11.+s))/3.
def tabby(th,s,k=15.,bib=.62):
    """fur colour: th = angle from the front (0 = towards the camera), s = distance along the cat"""
    w=wob(th*1.3,s*3.,.4); st=np.sin(s*k+1.5*np.sin(th*1.5+.6)+1.6*w); d=sm(st,.25,.62)*(1-.85*sm(wob(th*2.2,s*5.,2.),.35,.8)); c=CG*(1-d[...,None])+CD*d[...,None]
    b=1-sm(np.abs(th)+.10*w,bib*.72,bib); return c*(1-b[...,None])+CW*b[...,None]
class Vessel:
    """glass turned round z. pr = inner profile (r,z) from the bottom centre to the rim"""
    def __init__(s,kind):
        s.kind=kind; s.root=empty(kind); G_=glass_mat('G'+kind,'#eef8ff',.9); s.gm=G_; wh=simple('VW','#f4f6ff',.25,Coat_Weight=.6); T=simple('VT','#ff7a2e',.35,Coat_Weight=.4); ad=lambda v,f,m,l=(0,0,0): (lambda o:(setattr(o,'parent',s.root),setattr(o,'location',l),o)[2])(mesh_obj('ves',v,f,[m]))
        if kind=='helm':
            R=.80; zc=.90; a=np.linspace(.0,R_(141.5),70); s.pr=np.stack([R*np.sin(a),zc-R*np.cos(a)],-1); s.parts=[ad(*lathe(np.stack([(R+.03)*np.sin(np.linspace(.02,R_(142),80)),zc-(R+.03)*np.cos(np.linspace(.02,R_(142),80))],-1),128),G_)]
            zr=s.pr[-1,1]; rr=s.pr[-1,0]; 
            v,f=torus_(rr+.030,.036,128,18); s.parts.append(ad(v,f,G_,(0,0,zr)))
            v,f=rounded_ring(.42,.035,.05,96); ad(v[:,[2,1,0]]*np.array([1,1,-1.]),f,wh,(0,0,.06)); v,f=rounded_ring(.445,.016,.016,96); ad(v[:,[2,1,0]]*np.array([1,1,-1.]),f,T,(0,0,.06))
            for sx in(-1,1):
                e=empty('Cap',s.root,(sx*(R+.025),0,zc)); e.rotation_euler=(0,0,0 if sx>0 else math.pi)
                for q,m in((disc_x(.150,.060,.022),wh),(disc_x(.100,.082,.014),T),(disc_x(.040,.090,.010),simple('CapL','#7cf0c6',.4,Emission_Color=hx('#5dffc4'),Emission_Strength=1.4))): o=mesh_obj('cap',*q,[m]); o.parent=e
        elif kind=='beak':
            R=.52; H=1.50; c=.09; a=np.linspace(0,math.pi/2,10); s.pr=np.concatenate([np.stack([np.linspace(0,R-c,12)[:-1],0*np.linspace(0,1,11)+.05],-1),np.stack([R-c+c*np.sin(a),.05+c-c*np.cos(a)],-1),np.stack([0*np.linspace(0,1,46)+R,np.linspace(.05+c,H,47)[1:]],-1)])
            t=.03; op=np.concatenate([np.stack([np.linspace(.001,R-c,8),0*np.linspace(0,1,8)+.012],-1),np.stack([R-c+(c+t)*np.sin(a),.05+c-(c+.038)*np.cos(a)],-1),[[R+t,.6],[R+t,H-.10],[R+t+.004,H-.04],[R+t+.045,H]]]); s.parts=[ad(*lathe(op,128),G_)]; v,f=torus_(R+t+.040,.022,128,14); s.parts.append(ad(v,f,G_,(0,0,H)))
            ink=simple('Ink','#ffffff',.5,Emission_Color=(1,1,1,1),Emission_Strength=.35); s.marks=[]
            for i in range(1,21):
                z=.05+(H-.05)*i/20*1.; w=.30 if i%5==0 else .13; an=np.linspace(-w/2,w/2,12)+R_(38); rr=R+t+.004; v,f=tube(np.stack([rr*np.sin(an),-rr*np.cos(an),0*an+z],-1),.0075 if i%5==0 else .0050,6); s.marks.append(ad(v,f,ink)) if i<20 else None
        else:
            H=.50; s.pr=np.concatenate([np.stack([np.linspace(0,.20,10)[:-1],0*np.linspace(0,1,9)+.09],-1),np.stack([np.interp(np.linspace(0,1,40),[0,1],[.20,.262]),np.linspace(.09,H,40)],-1)]); op=np.array([[.001,.0],[.215,.0],[.232,.012],[.240,.09],[.290,H]]); s.parts=[ad(*lathe(op,96),G_)]; v,f=torus_(.276,.016,96,12); s.parts.append(ad(v,f,G_,(0,0,H)))
        s.arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(s.pr,axis=0),axis=1))]); s.zr=s.pr[-1,1]; s.rr=s.pr[-1,0]; s.z0=s.pr[0,1]
        i=int(np.argmin(np.abs(s.pr[:,1]-s.z0-.0)*0+np.arange(len(s.pr))*0+np.where(s.pr[:,1]>s.z0+1e-4,s.pr[:,1],9))); s.up=s.pr[i:]
    def ro(s,z): return np.interp(z,s.up[:,1],s.up[:,0])+.045
    def at(s,q): return np.interp(q,s.arc,s.pr[:,0]),np.interp(q,s.arc,s.pr[:,1])
    def level(s,F): return s.z0+(s.zr-s.z0)*np.clip(F,.02,1)
class Liquid:
    warp=None
    def HH(s,o,p): set_hair(o,s.warp(p) if s.warp else p)
    def MM(s,o,p): set_co(o,s.warp(p) if s.warp else p)
    NU,NT,WU=72,168,64
    def __init__(s,V,nw=70000,nc=70000,ns=16000,seed=3):
        s.V=V; r=np.random.default_rng(seed); s.r=r; s.fm=fur_mat('LiqFur'); s.skin,g=mat('LiqSkin'); g.out(g.bsdf(g.mix(1.,g.attr('paint'),(.55,.55,.58,1),'MULTIPLY'),.9)); s.th=np.linspace(-math.pi,math.pi,s.NT,endpoint=False)
        # wall roots: fixed places on the inside of the glass, even by area
        rr=V.pr[:,0]; A=np.concatenate([[0],np.cumsum((rr[1:]+rr[:-1])/2*np.diff(V.arc))]); s.ws=np.sort(np.interp(r.random(nw)*A[-1],A,V.arc)); s.wt=r.random(nw)*TAU-math.pi; s.wn=r.normal(size=(nw,4)); s.wc=tabby(s.wt,s.ws)*(.92+.16*r.random((nw,1)))
        s.cq=r.random(nc); s.ct=r.random(nc)*TAU-math.pi; s.cn=r.normal(size=(nc,4)); s.cc=tabby(s.ct,np.sqrt(s.cq)*1.0,17.,.50)*(.92+.16*r.random((nc,1)))
        m=5; tp=np.linspace(1,.12,m)[None]**.9; s.WW=(.0030+.0013*r.random((nw,1)))*tp; s.CW=(.0030+.0014*r.random((nc,1)))*tp
        s.wh=hair_obj('wallfur',np.zeros((nw,m,3)),s.WW,s.wc,s.fm); s.ch=hair_obj('capfur',np.zeros((nc,m,3)),s.CW,s.cc,s.fm)
        gv=lambda a,b: mesh_obj('body',np.zeros((a*b,3)),grid_faces(a,b,cv=True),[s.skin],attrs=dict(paint=('FLOAT_VECTOR',np.zeros((a*b,3))+.3)))
        s.wb=gv(s.WU,s.NT); s.cb=gv(s.NU,s.NT)
        s.sl=r.random(ns); s.st=r.random(ns)*TAU; s.sn=r.normal(size=(ns,4)); s.sc=None; s.SW=(.0032+.0014*r.random((ns,1)))*tp; s.sh=hair_obj('streamfur',np.zeros((ns,m,3)),s.SW,np.zeros((ns,3))+.3,s.fm); s.sb=mesh_obj('stream',np.zeros((60*28,3)),grid_faces(60,28,cv=True),[s.skin],attrs=dict(paint=('FLOAT_VECTOR',np.zeros((60*28,3))+.3)))
    def cap(s,F,t,bulge=1.,top=0.,lobes=None):
        """grid of the free surface: (NU,NT,3), row 0 = contact with the glass, last row = middle"""
        V=s.V; z=V.level(F); a=max(0.,F-1); q=np.interp(z,V.up[:,1],V.up[:,0]); th=s.th; L=np.clip(.5+.5*(np.sin(th*2+.9)*.55+np.sin(th*3-.4)*.45+np.sin(th*5+2.)*.25),0,1.2) if lobes is None else lobes(th); T=np.full_like(th,1e-3+.62*a**.8)*(.72+.45*L); D=np.minimum((1e-3+1.75*a**1.15)*(.30+.85*L),z+.05-.03); hd=(.085+.05*min(1,F)+.36*a+top)*bulge; k=lambda *p: np.stack([np.broadcast_to(np.asarray(x,float),th.shape) for x in p],-1)
        r0=q-.014 if a==0 else q-.010; e=.012
        if a<=0: C=[k(r0,z-.0),k(r0*.90,z+hd*.42),k(r0*.68,z+hd*.78),k(r0*.34,z+hd*.97),k(0.,z+hd)]
        else:
            z1=z+.05*min(1,a*8); o=lambda zz,x: np.maximum(V.ro(np.maximum(zz,V.z0)),V.rr+.045)+x
            C=[k(r0,z-.0),k(r0+.01,z1),k(o(z1-D*.45,.0),z1-D*.45),k(o(z1-D,.42*T),z1-D),k(o(z1-D*.62,1.02*T),z1-D*.62),k(o(z1,.0)+.86*T,z1+.10*T+.02),k(V.rr*.92+.50*T,z1+hd*.62),k(V.rr*.52+.2*T,z1+hd*.92),k(0.,z1+hd)]
        C=np.array(C); K=len(C); Q=np.concatenate([2*C[:1]-C[1:2],C,2*C[-1:]-C[-2:-1]]); u=np.linspace(0,1,12,endpoint=False)[:,None,None]; o_=[]
        for i in range(1,K):
            A,B,C_,D_=Q[i-1],Q[i],Q[i+1],Q[i+2]; o_.append(.5*((2*B)+(C_-A)*u+(2*A-5*B+4*C_-D_)*u*u+(3*B-A-3*C_+D_)*u**3))
        P_=np.concatenate(o_+[C[-1:]]); P_[...,0]=np.maximum(P_[...,0],0); d=np.linalg.norm(np.diff(P_,axis=0),axis=2); S=np.concatenate([np.zeros((1,s.NT)),np.cumsum(d,0)]); U=np.linspace(0,1,s.NU)
        r=np.empty((s.NU,s.NT)); zz=r.copy()
        for j in range(s.NT): x=U*S[-1,j]; r[:,j]=np.interp(x,S[:,j],P_[:,j,0]); zz[:,j]=np.interp(x,S[:,j],P_[:,j,1])
        w=np.sin(U*math.pi)[:,None]; zz=zz+w*.018*np.sin(th[None]*3+t*7.)*(1+1.5*a)+w*.012*np.sin(U[:,None]*16-t*16.)
        s.S=S[-1]; return np.stack([r*np.sin(th),-r*np.cos(th),zz],-1)
    def grid(s,G,c,th):
        """position, normal and outward direction at (c: 0 middle .. 1 contact, th)"""
        U=(1-c)*(s.NU-1); i=np.clip(U.astype(int),0,s.NU-2); f=(U-i)[:,None]; W=(th+math.pi)/TAU*s.NT; j=W.astype(int)%s.NT; h=(W-np.floor(W))[:,None]; j2=(j+1)%s.NT; g=lambda A: (A[i,j]*(1-h)+A[i,j2]*h)*(1-f)+(A[i+1,j]*(1-h)+A[i+1,j2]*h)*f
        return g(G),g(s.Nn),g(s.Tt)
    def set(s,F,t,flow,stream=None,**k):
        V=s.V; G=s.cap(F,t,**k); du=np.gradient(G,axis=0); dv=np.roll(G,-1,1)-np.roll(G,1,1); n=np.cross(dv,du); n/=np.linalg.norm(n,axis=2)[...,None]+1e-9; n=np.where((n[-6:,:,2].mean()<0),-n,n); n[-2:]=(0,0,1); tt=-du/(np.linalg.norm(du,axis=2)[...,None]+1e-9); s.Nn,s.Tt=n,tt; s.G=G
        s.MM(s.cb,(G-n*.012).reshape(-1,3)); U=np.linspace(1,0,s.NU); q=(U[:,None]**2-flow)%1; s.cb.data.attributes['paint'].data.foreach_set('vector',tabby(np.broadcast_to(s.th,(s.NU,s.NT)),np.sqrt(q)*1.*np.ones((1,s.NT)),17.,.50).astype(np.float32).ravel())
        # free surface fur, carried outwards
        q=(s.cq+flow)%1; c=np.sqrt(q); p,nn,tg=s.grid(G,c,s.ct); fade=sm(q,.0,.03)*sm(1-q,.0,.02); L=(.062+.016*s.cn[:,0].clip(-1.5,1.5))*fade; wv=wob(p[:,0]*6,p[:,1]*6+p[:,2]*5,t*.6); sd=np.cross(nn,tg); d=nn*(.50+.10*s.cn[:,1:2])+tg*(.80+.10*s.cn[:,2:3])+sd*(.45*wv[:,None]+.16*s.cn[:,3:4]); d/=np.linalg.norm(d,axis=1)[:,None]
        x=np.linspace(0,1,5)[None,:,None]; Pt=p[:,None]-nn[:,None]*.010+d[:,None]*(L[:,None,None]*x)+(tg*.35-nn*.30+np.array([0,0,-.15]))[:,None]*(L[:,None,None]*x*x)
        if F<=1:
            rq=np.hypot(Pt[...,0],Pt[...,1]); rm=np.interp(Pt[...,2],V.up[:,1],V.up[:,0])-.006; k_=np.where((rq>rm)&(Pt[...,2]<V.zr+.01),rm/np.maximum(rq,1e-6),1.); Pt[...,0]*=k_; Pt[...,1]*=k_
        Pt[fade<.02]=(0,0,-6); s.HH(s.ch,Pt)
        # fur pressed against the glass
        z=V.level(F); sl=np.interp(z,V.up[:,1],V.arc[len(V.arc)-len(V.up):]); a=sm(sl-s.ws,-.01,.05); r,zz=V.at(s.ws); r2,z2=V.at(np.minimum(s.ws+.01,V.arc[-1])); r1,z1=V.at(s.ws-.01); tr,tz=r2-r1,z2-z1; l=np.hypot(tr,tz)+1e-9; tr,tz=tr/l,tz/l; er=np.stack([np.sin(s.wt),-np.cos(s.wt),0*s.wt],-1); ep=np.stack([np.cos(s.wt),np.sin(s.wt),0*s.wt],-1); up=er*tr[:,None]; up[:,2]=tz; ni=-er*tz[:,None]; ni[:,2]=tr
        ps=er*r[:,None]; ps[:,2]=zz; sw=wob(s.wt*2.2,s.ws*7.,t*.35); d=up*(.75+.12*s.wn[:,0:1])+ep*(.75*sw[:,None]+.22*s.wn[:,1:2]); L=(.075+.018*s.wn[:,2].clip(-1.5,1.5))*a; dp=.030+.012*np.abs(s.wn[:,3]).clip(0,2)
        Pt=ps[:,None]+ni[:,None]*(dp[:,None,None]*(1-.80*np.minimum(1,x*1.6)))+d[:,None]*(L[:,None,None]*x)+(ep*(sw*.5)[:,None])[:,None]*(L[:,None,None]*x*x); Pt[...,2]=np.minimum(Pt[...,2],V.zr+.0) if F<=1 else np.minimum(Pt[...,2],V.zr); Pt[a<.02]=(0,0,-6); s.HH(s.wh,Pt)
        qs=np.linspace(0,max(sl,.02),s.WU); r,zz=V.at(qs); r=np.maximum(r-.030,0); th=s.th; M=np.stack([r[:,None]*np.sin(th),-r[:,None]*np.cos(th),np.broadcast_to((zz+.02*(qs<.05))[:,None],(s.WU,s.NT))],-1); s.MM(s.wb,M.reshape(-1,3)); s.wb.data.attributes['paint'].data.foreach_set('vector',tabby(np.broadcast_to(th,(s.WU,s.NT)),np.broadcast_to(qs[:,None],(s.WU,s.NT))).astype(np.float32).ravel())
        for o in(s.wb,s.cb,s.sb): o.data.update()
        s.pour(stream,t)
    def pour(s,st,t):
        """st = (top point, foot point, radius, travelled distance, share poured 0..1)"""
        on=st is not None; s.sh.hide_render=s.sb.hide_render=not on
        if not on: return
        a,b,R,tr,k=st; a,b=np.array(a,float),np.array(b,float); b=a+(b-a)*k; H=np.linalg.norm(b-a); n=60; u=np.linspace(0,1,n); C=a+(b-a)*u[:,None]; C[:,0]+=.022*np.sin(u*7-t*11)*u; C[:,1]+=.018*np.cos(u*6-t*9)*u; rad=lambda u: R*np.interp(u,[0,.10,.35,.75,.92,1],[.86,1.,.93,.92,1.10,1.75])*(1+.06*np.sin(u*H*13-tr*13)); th=np.linspace(0,TAU,28,endpoint=False); rr=rad(u)
        M=np.stack([C[:,None,0]+rr[:,None]*np.sin(th),C[:,None,1]-rr[:,None]*np.cos(th),np.broadcast_to(C[:,None,2],(n,28))],-1); set_co(s.sb,((M-C[:,None])*.93+C[:,None]).reshape(-1,3)); pat=lambda th,l: tabby(((th+math.pi)%TAU)-math.pi,l-tr,19.,.0001); s.sb.data.attributes['paint'].data.foreach_set('vector',pat(np.broadcast_to(th,(n,28)),np.broadcast_to((u*H)[:,None],(n,28))).astype(np.float32).ravel())
        m0=s.sl*2.6; l=(m0+tr)%2.6; ok=l<H; uu=np.clip(l/H,0,1); i=np.clip((uu*(n-1)).astype(int),0,n-2); f=(uu*(n-1)-i)[:,None]; c=C[i]*(1-f)+C[i+1]*f; e=np.stack([np.sin(s.st),-np.cos(s.st),0*s.st],-1); p=c+e*rad(uu)[:,None]*.95; L=(.075+.018*s.sn[:,0].clip(-1.5,1.5))*ok*sm(uu,0,.03); sd=np.stack([np.cos(s.st),np.sin(s.st),0*s.st],-1); d=np.array([0,0,-.85])+e*(.42+.12*s.sn[:,1:2])+sd*(.18*s.sn[:,2:3]+.25*np.sin(l*9+s.st*2)[:,None]); d/=np.linalg.norm(d,axis=1)[:,None]; x=np.linspace(0,1,5)[None,:,None]
        q_=p[:,None]+d[:,None]*(L[:,None,None]*x)+(np.array([0,0,-.25])-e*.12)[:,None]*(L[:,None,None]*x*x); q_[L<.003]=(0,0,-6); set_hair(s.sh,q_); col=pat(s.st,l)
        s.sh.data.attributes['hcol'].data.foreach_set('vector',col.astype(np.float32).ravel())
class Paw:
    """a white paw flattened on the glass, pads outwards. local: -y looks at the camera"""
    def __init__(s,parent,seed=1,sc=1.):
        s.root=empty('Paw',parent); s.root.scale=(sc,)*3; w=simple('PawS','#d9dbe6',.9); pk=simple('PawP','#ff8fa3',.35,(60,.15,.003),Subsurface_Weight=.35,Coat_Weight=.3); pk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.05,.015,.012); r=np.random.default_rng(seed); P0=[]; N0=[]; f=fur_mat('PawFur')
        for c,q in(((0,.045,-.015),(.125,.060,.110)),((-.088,.040,.085),(.050,.050,.056)),((-.032,.040,.118),(.052,.050,.058)),((.032,.040,.118),(.052,.050,.058)),((.088,.040,.085),(.050,.050,.056))):
            v,fa=ell_(*q); o=mesh_obj('paw',v,fa,[w]); o.parent=s.root; o.location=c; n=int(9000*q[0]*q[2]*22); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d[d[:,1]>-.55]; P0.append(d*np.array(q)+np.array(c)); N0.append(d/np.array(q))
        P_=np.concatenate(P0); N=np.concatenate(N0); N/=np.linalg.norm(N,axis=1)[:,None]; n=len(P_); x=np.linspace(0,1,5)[None,:,None]; d=N*.55+np.array([0,.1,.5])+r.normal(size=(n,3))*.18; d/=np.linalg.norm(d,axis=1)[:,None]; h=hair_obj('pawfur',P_[:,None]+d[:,None]*(.034*x)*(.8+.4*r.random((n,1,1))),(.0026*np.linspace(1,.15,5))[None]*np.ones((n,1)),np.tile(CW,(n,1)),f); h.parent=s.root
        for c,q in(((0,-.006,-.030),(.058,.020,.044)),((-.084,-.004,.088),(.024,.016,.028)),((-.032,-.006,.122),(.026,.016,.031)),((.032,-.006,.122),(.026,.016,.031)),((.084,-.004,.088),(.024,.016,.028))): v,fa=ell_(*q); o=mesh_obj('pad',v,fa,[pk]); o.parent=s.root; o.location=c
def ell_(a,b,c,u=32,w=20): v,f=sphere(1.,u,w); return v*np.array([a,b,c],np.float32),f
class Tail:
    def __init__(s,parent=None):
        D=np.load(P('geo/body.npz')); s.D=D; s.P,W,c=load_fur_uab(D,'T'); s.core=mesh_obj('tailcore',np.zeros((len(D['tcv']),3)),D['tcf'],[simple('TailSkin','#8f94a6',.9)]); s.h=hair_obj('tail',s.P,W,c,fur_mat('TailFur'))
    def set(s,pts,k=1.): C=crom(pts,64); fr=frames(C,(1.,0,0)); K=np.array([1,k,k]); set_hair(s.h,along(s.P*K,C,frame=fr)); set_co(s.core,along(s.D['tcv']*K,C,frame=fr))
class Tap:
    def __init__(s,x=0.,y=.24,z=2.52,sc=1.):
        r=empty('Tap',None,(x,y,z)); r.scale=(sc,)*3; s.root=r; br=simple('TapB','#f0b23c',.16,(20,.04,.003),Metallic=1.); en=simple('TapE','#e8342a',.22,Coat_Weight=.7); wh=simple('TapW','#fff6e6',.3,Coat_Weight=.6); ad=lambda v,f,m,l=(0,0,0),e=(0,0,0): (lambda o:(setattr(o,'parent',r),setattr(o,'location',l),setattr(o,'rotation_euler',e),o)[3])(mesh_obj('tap',v,f,[m]))
        ad(*lathe([(.150,.0),(.185,.0),(.198,.015),(.198,.075),(.180,.095),(.165,.10),(.165,.24)],72),br); ad(*lathe([(.150,.0),(.150,.24)],72),simple('TapI','#2a1606',.6))
        ad(*tube(crom([(0,0,.20),(0,0,.42),(0,.10,.62),(0,.34,.72),(0,.8,.74),(0,2.2,.74)],60),.165,40),br); ad(*lathe([(.175,-.05),(.205,-.04),(.205,.04),(.175,.05)],72),br,(0,.42,.735),(math.pi/2,0,0))
        ad(*lathe([(.12,0),(.13,.02),(.09,.06),(.055,.09),(.055,.20)],48),br,(0,.42,.86)); s.knob=empty('Knob',r,(0,.42,1.08)); 
        for a in(0,math.pi/2): v,f=tube([(-.27,0,0),(.27,0,0)],.032,16); o=mesh_obj('kn',v,f,[br]); o.parent=s.knob; o.rotation_euler=(0,0,a)
        for a in range(4): v,f=sphere(.062,28,18); o=mesh_obj('kb',v,f,[en]); o.parent=s.knob; o.location=(.29*math.cos(a*math.pi/2),.29*math.sin(a*math.pi/2),0)
def nook():
    """space-station snack bar: orange wall, big round window with Earth, white counter"""
    m,g=mat('Wall'); p=g.obj(); x,y,z=g.xyz(p); n=g.noise(p,2.5,5,.6); c=g.mix(g.mr(z,-.5,4.2,0,1),hx('#c9350c'),hx('#e8601a')); c=g.mix(g.mr(n,.3,.7,0,.35),c,hx('#a82a08')); b=g.bsdf(c,.42,Coat_Weight=.15); g.l(g.bump(g.noise(p,60,3,.6),.06,.008),b.inputs['Normal']); g.out(b)
    Y=1.95; WX,WZ,WR=0.,1.52,1.16; th=np.linspace(0,TAU,128,endpoint=False); inner=np.stack([WX+WR*np.cos(th),0*th+Y,WZ+WR*np.sin(th)],-1); k=7.5/np.maximum(np.abs(np.cos(th)),np.abs(np.sin(th))); outer=np.stack([WX+k*np.cos(th),0*th+Y,WZ+k*np.sin(th)],-1); mesh_obj('wall',np.concatenate([inner,outer]),np.array([[i,(i+1)%128,128+(i+1)%128,128+i] for i in range(128)]),[m],smooth=False)
    wh=simple('Frame','#fff4e2',.25,Coat_Weight=.6); br=simple('Brass','#e8b04a',.2,(30,.05,.003),Metallic=1.)
    for r_,t,m_,dy in((WR+.06,.105,wh,-.05),(WR+.215,.032,br,-.03)): v,f=torus_(r_,t,128,20); o=mesh_obj('ring',v,f,[m_]); o.location=(WX,Y+dy,WZ); o.rotation_euler=(math.pi/2,0,0)
    for i in range(12): a=i*TAU/12+.26; v,f=sphere(.030,18,12); o=mesh_obj('bolt',v,f,[br]); o.location=(WX+(WR+.06)*math.cos(a),Y-.150,WZ+(WR+.06)*math.sin(a))
    tl=simple('Strip','#fff0c8',.4,Emission_Color=hx('#ffcf70'),Emission_Strength=3.2)
    for sx in(-1,1):
        v,f=rbox(.05,.05,3.2,.03,3); o=mesh_obj('post',v,f,[wh]); o.location=(sx*1.42,Y-.05,1.6); v,f=rbox(.012,.008,3.,.004,2); o=mesh_obj('strip',v,f,[tl]); o.location=(sx*1.42,Y-.105,1.6)
    # window view
    sk,g=mat('Sky'); p=g.obj(); vo=g.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.; g.l(p,vo.inputs['Vector']); st=g.m('MULTIPLY',g.mr(vo.outputs[0],.018,.045,1,0,True),2.2); neb=g.noise(p,.35,5,.6); e=g.n('ShaderNodeEmission'); g.l(g.mix(st,g.mix(g.mr(neb,.35,.72,0,1,True),(.004,.007,.030,1),(.030,.022,.110,1)),(1,1,1,1)),e.inputs[0]); e.inputs[1].default_value=1.; g.out(e)
    o=mesh_obj('skyc',np.array([(-20,26,-20),(20,26,-20),(20,26,20),(-20,26,20)],float),np.array([[0,1,2,3]]),[sk],smooth=False); o.visible_glossy=False
    # counter
    m,g=mat('Counter'); p=g.obj(); vo=g.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9.; g.l(p,vo.inputs['Vector']); ch=g.mr(vo.outputs[0],.16,.20,1,0,True); c=g.mix(g.m('MULTIPLY',ch,g.mr(g.xyz(vo.outputs[1])[0],.45,.5,0,1)),hx('#fff1dc'),g.mix(g.mr(g.xyz(vo.outputs[1])[1],.45,.55,0,1),hx('#ff8a4a'),hx('#38b8b0'))); g.out(g.bsdf(c,.16,Coat_Weight=.5,Coat_Roughness=.05))
    v,f=rbox(4.,1.55,.07,.05,5); o=mesh_obj('counter',v,f,[m]); o.location=(0,.45,-.07); tq=simple('Front','#0b6f73',.35,Coat_Weight=.5); v,f=rbox(4.,1.40,1.2,.03,3); o=mesh_obj('front',v,f,[tq]); o.location=(0,.45,-1.34); v,f=rbox(4.,.02,.028,.012,3); o=mesh_obj('trim',v,f,[br]); o.location=(0,-.96,-.22)
def earth_ball():
    o,m,g,c=tex_ball('earth','8k_earth_daymap.jpg',3.1,rot=(0,0,0)); o.rotation_mode='ZYX'; o.rotation_euler=(R_(18),0,R_(EROT)); h=g.n('ShaderNodeHueSaturation'); g.l(c,h.inputs['Color']); h.inputs['Saturation'].default_value=1.3; h.inputs['Value'].default_value=1.4; b=g.bsdf(h.outputs[0],.5); g.l(h.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.55; g.out(b); o.location=(.35,14.,-1.0)
    a,m,g,_=tex_ball('air','2k_neptune.jpg',3.27); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.28; f=g.m('SUBTRACT',1,lw.outputs['Facing']); k=g.m('MULTIPLY',g.mr(f,.0,.42,0,1,True),g.mr(f,.42,.9,1,.0,True)); em=g.n('ShaderNodeEmission'); em.inputs[0].default_value=(.10,.36,1,1); g.l(g.m('MULTIPLY',k,.45),em.inputs[1]); tr=g.n('ShaderNodeBsdfTransparent'); ad=g.n('ShaderNodeAddShader'); g.l(em.outputs[0],ad.inputs[0]); g.l(tr.outputs[0],ad.inputs[1]); g.out(ad); a.location=o.location
    l=bpy.data.lights.new('sun','SUN'); l.energy=0.; return o
