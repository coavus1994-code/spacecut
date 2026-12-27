# "100% cat", part 2: shards, acting, cameras, the three rounds. Needs liquid.py
all_children=lambda o:[o]+[x for c in o.children for x in all_children(c)]
def shard_mat():
    m,g=mat('Shard'); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; b=g.bsdf(hx('#dff4ff'),.05,Coat_Weight=1.); b.inputs['Emission Color'].default_value=hx('#c8ecff'); b.inputs['Emission Strength'].default_value=.55; g.l(g.mr(lw.outputs[1],0,1,.20,.95),b.inputs['Alpha']); g.out(b); return m
class Shards:
    """the beaker breaks: curved pieces of its side fly out"""
    def __init__(s,V,m,seed=5):
        r=np.random.RandomState(seed); s.o=[]; NT,NZ=13,8; R0=V.rr+.03; ze=np.linspace(.06,V.zr,NZ+1); J=r.rand(NT,NZ+1,2)-.5
        for i in range(NT):
            for j in range(NZ):
                q=[]
                for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): k=J[a%NT,b]; q.append(((a+.62*k[0])*TAU/NT,ze[b]+(.62*k[1]*(ze[1]-ze[0]) if 0<b<NZ else 0)))
                for tri in((0,1,2),(0,2,3)):
                    A=np.array([q[t] for t in tri]); c=A.mean(0); n=6; v=[]; f=[]; idx={}
                    for u in range(n+1):
                        for w in range(n+1-u): idx[u,w]=len(v); v.append(A[0]+(A[1]-A[0])*u/n+(A[2]-A[0])*w/n)
                    for u in range(n):
                        for w in range(n-u):
                            f.append((idx[u,w],idx[u+1,w],idx[u,w+1]))
                            if w<n-u-1: f.append((idx[u+1,w],idx[u+1,w+1],idx[u,w+1]))
                    v=np.array(v); X=np.stack([R0*np.sin(v[:,0]),-R0*np.cos(v[:,0]),v[:,1]],-1); C=np.array([R0*math.sin(c[0]),-R0*math.cos(c[0]),c[1]]); ob=mesh_obj('shard',X-C,np.array(f),[m]); e=np.array([math.sin(c[0]),-math.cos(c[0]),0.]); sp=2.2+3.2*r.rand(); s.o.append((ob,C,e*sp+np.array([0,0,1.2+2.6*r.rand()+1.2*(c[1]/V.zr)]),r.normal(size=3),4+9*r.rand()))
    def set(s,t):
        for o,C,v,ax,w in s.o:
            o.hide_render=t<0
            if t<0: continue
            p=C+v*t+np.array([0,0,-4.9*t*t]); p[2]=max(p[2],.03 if p[1]>-.95 else -9); o.location=p; o.rotation_mode='AXIS_ANGLE'; o.rotation_axis_angle=(w*t,*(ax/np.linalg.norm(ax)))
ROUND=[('helm',0,105),('beak',105,195),('tiny',195,270)]; HIT={'helm':(64,4),'beak':(38,2),'tiny':(30,1)}; NF_=270; BREAK=57
def pct_(kind,l):
    """cat percent on local frame l (whole numbers)"""
    a,n=HIT[kind]; m=l-a-n+1
    if kind=='helm': return 36+l if l<a else 100 if l<a+n else 100+m+int(.032*m*m)
    if kind=='beak': return 24+2*l if l<a else 100 if l<a+n else min(136,100+3*m) if l<BREAK else 136
    return 0 if l<10 else 5*(l-10) if l<a else 100 if l<a+n else int(100+9*(l-a)+.9*(l-a)**2.35)
def acting(kind,l):
    a,n=HIT[kind]; hit=a<=l<a+n; f=dict(iris=1.05,pup=.80)
    if kind=='helm': f.update(gaze=keys(l,[(0,(0.,-.02)),(22,(0.,0.)),(34,(.25,.20)),(48,(.05,.0)),(74,(0,0)),(84,(-.25,-.30)),(98,(.25,-.30))]),lid=(blink(l,[17]),)*2,mouth=keys(l,[(0,0.),(70,0.),(78,.35),(95,.75)]),smile=.7*(l<70),pup=keys(l,[(0,.80),(60,.86),(72,.84),(82,.58)]),ear=(keys(l,[(0,.3),(60,.7),(76,-.2),(90,-.7)]),)*2)
    elif kind=='beak': f.update(gaze=keys(l,[(0,(0,0)),(14,(-.2,.15)),(30,(0,0)),(44,(0,0)),(52,(.1,-.3)),(64,(0,0)),(70,(-.45,-.05)),(77,(.45,-.05)),(84,(0,0))]),lid=(blink(l,[66,86]),)*2,mouth=keys(l,[(0,0.),(41,0.),(49,.6),(BREAK,1.),(61,1.),(64,0.)]),smile=.6*(l<41),pup=keys(l,[(0,.80),(38,.86),(46,.6),(60,.5),(68,.82)]),ear=(keys(l,[(0,.3),(36,.7),(48,-.5),(62,-.8),(72,.4)]),)*2)
    else: f.update(gaze=(0,keys(l,[(0,.0),(28,0.),(40,.1)])),mouth=keys(l,[(0,0),(31,0.),(38,.4),(48,1.)]),smile=1.,pup=keys(l,[(0,.8),(34,.8),(46,.70)]),ear=(.5,.5))
    if hit: f.update(gaze=(0,0),lid=(0,0),mouth=1.,smile=1.,pup=.90,iris=1.10,ear=(1.,1.))
    return f
class Bar:
    def __init__(s,kind,hq=1.):
        s.kind=kind; nook(); s.earth=earth_ball(); tn=kind=='tiny'; s.tz=2.52 if not tn else 1.52; s.ys=.36 if kind=='helm' else .33 if kind=='beak' else .13; s.tap=Tap(y=s.ys,z=s.tz,sc=1. if not tn else .62); s.sR=.135 if not tn else .074; s.V=Vessel(kind); s.L=Liquid(s.V,int((70000 if not tn else 14000)*hq),int((80000 if not tn else 150000)*hq)); s.H=Head(); s.paw=[Paw(None,1),Paw(None,2)]; s.T=Tail(); s.sh=Shards(s.V,shard_mat()) if kind=='beak' else None
        area('key',(-3.4,-4.2,4.6),(0,0,1.),1.5,430,(1,.93,.84)).visible_glossy=False; area('fill',(3.8,-4.4,1.6),(0,0,1.),3.,46,(.60,.76,1)).visible_glossy=False; area('rimL',(-1.9,1.55,2.9),(0,0,1.),.8,190,(1,.72,.45)); area('rimR',(1.9,1.55,2.4),(0,0,1.),.8,240,(.50,.80,1)); area('top',(0,-.6,5.),(0,.1,0),1.6,70,(1,.94,.85)); s.sun=point('win',(0,1.75,1.5),20,(.50,.74,1),.7)
        s.cam=camera((0,-8.5,1.75),(0,0,1.07),61.)
    def shot(s,l):
        if s.kind=='tiny': u=ein(seg(l,44,74),1.7); c=(0,-8.5+3.3*u,1.15+.75*u); z0=1300/1920*3.05-3.05/2; ai=(0,0,z0+(s.fz-z0)*ez(seg(l,40,72))); lens=36*8.5/3.05
        else: c=(0,-8.5,1.60); ai=(0,0,.86); lens=36*8.5/5.*(1+.05*ez(l/100))
        if s.kind=='beak' and l>=BREAK: k=math.exp(-(l-BREAK)*.28)*.07; dx,dz=k*math.sin(l*2.9),k*math.cos(l*3.7); c=(c[0]+dx,c[1],c[2]+dz); ai=(ai[0]+dx,0,ai[2]+dz)
        s.cam.location=c; aim(s.cam,ai); s.cam.data.lens=lens
    def setup(s,l,g0):
        """l local frame, g0 running frame for the flow"""
        k=s.kind; F=pct_(k,l)/100.; t=g0/30.; V=s.V; T_=k=='tiny'; tr=g0*(.060 if k=='helm' else .085 if k=='beak' else .075); fl=g0*(.010 if k=='helm' else .015 if k=='beak' else .02); br=k=='beak' and l>=BREAK; hit=HIT[k][0]<=l<HIT[k][0]+HIT[k][1]
        if T_ and F>1: F=1+keys(l,[(30,0.),(42,.55),(54,1.5),(66,2.7),(75,3.6)],lambda x:x)
        po=1. if not T_ else ez(seg(l,-14,9)); a=max(0.,F-1); w=0.; sq=0.
        if br: q=(l-BREAK)/30.; w=.10*math.exp(-q*2.6)*math.sin(q*21.); sq=.05*math.exp(-q*3.)*math.cos(q*25.)
        elif F>1 and not T_: w=.018*math.sin(l*.55)*min(1,a*4)
        s.L.warp=(lambda p: np.stack([(p[...,0])*(1+sq)+w*np.clip(p[...,2]/1.5,0,3)**1.5,p[...,1]*(1+sq),p[...,2]*(1-sq)],-1)) if w or sq else None
        hs=1.08 if not T_ else .44+.62*min(1.,a/1.5)+.32*max(0,a-1.5)/2.; z=V.level(F); ho=np.interp(F,[.1,.36,.6,.85,1,1.6],[.10,.27,.29,.31,.335,.46]) if not T_ else .33
        dome=(.13+.36*a) if not br else .2
        s.L.set(F,t,fl,stream=None if br and l>BREAK+5 else ((0,s.ys,s.tz+.06),(0,s.ys,max(.12,z+dome*.7)),s.sR*(1. if not br else max(.2,1-(l-BREAK)/6.)),tr,po),lobes=(lambda t_: 1.+0*t_) if T_ and F>1.2 else None)
        X=np.array([0,-(.14 if not T_ else .06)-.04*a-(.42*a if T_ else 0),z+ho*hs+(.34*a if T_ else 0)]); X=X if not s.L.warp else s.L.warp(X); s.fz=float(X[2])-.05; r=s.H.root; r.location=X; r.scale=(hs,)*3; r.rotation_euler=(R_(-4-(3 if hit else 0)),R_(w*60),R_(keys(l,[(0,-5.),(30,5.),(60,0.),(90,-6.)]) if not T_ else 0)); s.H.pose(**acting(k,l))
        if not hasattr(s,'hk'): s.hk=[o for o in all_children(r) if o.type!='EMPTY']; s.h0=[o.hide_render for o in s.hk]
        for o in s.hk:
            if T_ and l<12: o.hide_render=True
            elif o not in s.H.state: o.hide_render=False
        for i,p in enumerate(s.paw):
            sx=(-1,1)[i]; pc=1. if not T_ else .36; zp=min(z-.17*pc,V.zr-.44*pc); an=sx*(.52 if not T_ else .60); rr=np.interp(zp,V.up[:,1],V.up[:,0])-.012*pc; vs=zp>V.z0+.10*pc and not(T_ and F>1.3); q=np.array([rr*math.sin(an),-rr*math.cos(an),zp+.012*math.sin(l*.5+i*2)*(F<1)]); q=q if not s.L.warp else s.L.warp(q); p.root.scale=(pc,)*3
            for o in p.root.children: o.hide_render=not vs
            p.root.location=q; r1=np.interp(zp+.05,V.up[:,1],V.up[:,0])-np.interp(zp-.05,V.up[:,1],V.up[:,0]); p.root.rotation_euler=(math.atan2(r1,.1),R_(sx*-10),an)
        if not T_: sw=.09*math.sin(l*.16); e=min(1.,.35+F*.65); b=np.array([.30+.25*a,.22,z-.10]); s.T.set([b,b+np.array([.15,.10,.33*e]),b+np.array([.34+sw,.10,.62*e]),b+np.array([.34+sw*1.6,.06,.93*e]),b+np.array([.16+sw*2.2,.02,1.08*e])],1.)
        else: s.T.core.hide_render=s.T.h.hide_render=True
        for o in(s.L.ch,s.L.cb,s.L.wh,s.L.wb): o.hide_render=T_ and l<10
        if s.sh:
            s.sh.set((l-BREAK)/30.*(.55 if l<BREAK+4 else 1.)+.012 if br else -1)
            for o in V.root.children: o.hide_render=br
        s.tap.knob.rotation_euler=(0,0,g0*.05 if not T_ else 2.7*ez(seg(l,0,14))); s.shot(l)
def cat_job(frames,pct=40,spp=16,out='c1',sheet_=None,cols=9,redo=False,hq=1.,erot=None):
    """frames: running numbers 0..269"""
    globals().update(EROT=erot if erot is not None else EROT)
    D=P('fr','liq',out); os.makedirs(D,exist_ok=True); L=[]; F=frames_of(frames)
    for kind,a,b in ROUND:
        fs=[f for f in F if a<=f<b]
        if not fs: continue
        s=new_scene(pct=pct,spp=spp,world=(.012,.012,.022)); s.cycles.denoising_prefilter='FAST'; B=Bar(kind,hq)
        for f in fs:
            p=os.path.join(D,f'{f:04d}.jpg'); L.append(p); t=time.time()
            if os.path.exists(p) and not redo: continue
            B.setup(f-a,f+40); tmp=os.path.join(D,'tmp.jpg'); s.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,p); (globals().get('beat') or print)(f,round(time.time()-t,2))
    if sheet_: sheet([p for p in L if os.path.exists(p)],P('prev',sheet_+'.jpg'),cols)
