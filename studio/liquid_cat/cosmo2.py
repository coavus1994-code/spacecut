# 3D Cosmo in Blender: materials + parts. Needs kit.py and geo/head.npz
FURC=dict(g='#9aa1b6',d='#3f445c',w='#f3f4fa')
def fur_mat(name='Fur',mel=1.0,ghost=False):
    m,g=mat(name); c=g.attr('hcol'); hi=g.n('ShaderNodeHairInfo')
    if ghost: return ghost_mat(name)
    k=g.mr(hi.outputs['Intercept'],0,1,.62,1.12); col=g.mix(1.0,c,g.comb(k,k,k),'MULTIPLY')
    h=g.n('ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='COLOR'; g.l(col,h.inputs['Color']); h.inputs['Roughness'].default_value=.38; h.inputs['Radial Roughness'].default_value=.55; h.inputs['Coat'].default_value=.05; h.inputs['IOR'].default_value=1.5
    if 'Random Roughness' in h.inputs: h.inputs['Random Roughness'].default_value=.15
    d=g.n('ShaderNodeBsdfDiffuse'); g.l(col,d.inputs[0]); mx=g.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.42; g.l(h.outputs[0],mx.inputs[1]); g.l(d.outputs[0],mx.inputs[2]); g.out(mx.outputs[0]); return m
def skin_mat():
    m,g=mat('Skin'); c=g.attr('paint'); p=g.obj(); x,y,z=g.xyz(p)
    # inside of the mouth: dark red, anything well behind the lips
    inside=g.m('MULTIPLY',g.attr('mouth','Fac'),1.0); col=g.mix(inside,g.mix(1.,c,(.80,.80,.80,1),'MULTIPLY'),hx('#5a0f1e')); b=g.bsdf(col,.55); b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.02,.008,.006); b.inputs['Subsurface Scale'].default_value=1.; g.out(b); return m
def eye_mat(name='Eye'):
    """object space: gaze = -y. IRIS = iris angle (rad), PUP = pupil share of the iris"""
    m,g=mat(name); p=g.obj(); n=g.vm('NORMALIZE',p); x,y,z=g.xyz(n); ang=g.m('ARCCOSINE',g.m('MULTIPLY',y,-1.0)); I=g.val('IRIS',1.02); PU=g.val('PUP',.74); u=g.m('DIVIDE',ang,I)
    th=g.m('ARCTAN2',z,x); fib=g.noise(g.comb(g.m('MULTIPLY',g.m('COSINE',th),5.),g.m('MULTIPLY',g.m('SINE',th),5.),g.m('MULTIPLY',u,.6)),2.2,5,.7)
    iris=g.ramp(u,[(0,hx('#ffd35a')),(.62,hx('#ffb322')),(.86,hx('#c8640c')),(.985,hx('#3a1404'))]); iris=g.mix(g.mr(fib,.35,.7,0,.7),iris,hx('#fff0a0')); low=g.mr(z,-.75,.5,1.,.30,True); iris=g.mix(1.,iris,g.comb(low,low,low),'MULTIPLY')
    pu=g.mr(g.m('ADD',u,g.m('MULTIPLY',g.m('SUBTRACT',fib,.5),.03)),g.m('SUBTRACT',PU,.03),g.m('ADD',PU,.03),1,0,True); c=g.mix(pu,iris,hx('#05060d'))
    wh=g.mr(u,.985,1.03,0,1,True); lim=g.mr(u,.86,1.0,0,.85,True); c=g.mix(g.m('MULTIPLY',lim,g.m('SUBTRACT',1.,wh)),c,hx('#120804')); sc=g.mix(g.mr(z,-.2,.9,0,.45,True),hx('#f6f3ee'),hx('#b8b4c4')); c=g.mix(wh,c,sc)
    b=g.bsdf(c,.28,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.45); b.inputs['Specular IOR Level'].default_value=.4
    # painted catch-lights so the eyes stay alive in any light: fixed to the head (object space of the eye socket is kept in attribute-free form through HLX/HLZ)
    hv=g.comb(g.val('HX',-.36),g.val('HY',-.80),g.val('HZ',.48)); d1=g.m('ARCCOSINE',g.vm('DOT_PRODUCT',n,g.vm('NORMALIZE',hv))); a=g.mr(d1,.20,.165,0,1,True)
    hv2=g.comb(g.val('HX2',.34),g.val('HY2',-.86),g.val('HZ2',-.38)); d2=g.m('ARCCOSINE',g.vm('DOT_PRODUCT',n,g.vm('NORMALIZE',hv2))); a2=g.mr(d2,.095,.07,0,.75,True)
    e=g.m('MAXIMUM',a,a2); glow=g.m('MULTIPLY',g.m('SUBTRACT',1.,pu),g.m('MULTIPLY',g.m('SUBTRACT',1.,wh),low)); GL=g.val('GLOW',.22)
    em=g.mix(e,g.mix(1.,iris,g.comb(1.,1.,1.),'MULTIPLY'),(1,1,1,1)); g.l(em,b.inputs['Emission Color']); g.l(g.m('ADD',g.m('MULTIPLY',e,g.val('CATCH',2.6)),g.m('MULTIPLY',glow,GL)),b.inputs['Emission Strength']); g.out(b); return m
def load_fur(D,k):
    """(points, radii, colour) stored as small integers"""
    Pt=D['p'+k].astype(np.float32)/50000; n,m=Pt.shape[:2]; w=D['w'+k].astype(np.float32)/2e6; W=w*np.linspace(1,.15,m)[None]**.9; c=(D['k'+k].astype(np.float32)/255)**2; return Pt,W,c
def lash_arc(e,R=0.1565):
    """closed-eye line at elevation e (degrees): curved like the real edge of the lids"""
    a=np.linspace(-68,68,40)*np.pi/180; el=np.radians(e); p=np.stack([np.sin(a),-np.cos(a)*np.cos(el),np.cos(a)*np.sin(el)],-1)*R; return tube(p,.0095*np.clip(np.cos(a*1.15),0,1)**.35+.0012,10)
class Head:
    def __init__(s,parent=None,coll=None,geo='geo/head2.npz'):
        D=np.load(P(geo)); s.root=empty('Head',parent,coll=coll); s.fur=fur_mat(); s.skin=skin_mat(); s.lv=[]; pts=0
        for i in range(5):
            v=D[f'v{i}']; o=i/4; w=.045+.045*o; hh=.012+.050*o; q=(v-np.array([0,-.395,-.176-.030*o]))/np.array([w+.012,.130,hh+.012]); ins=((q**2).sum(1)<1.05)&(v[:,1]>-.415+.02*o) if i else np.zeros(len(v),bool)
            ob=mesh_obj(f'head{i}',v,D[f'f{i}'],[s.skin],attrs=dict(paint=('FLOAT_VECTOR',D[f'c{i}']),mouth=('FLOAT',ins.astype(np.float32))),coll=coll); ob.parent=s.root
            hr=hair_obj(f'fur{i}',*load_fur(D,str(i)),s.fur,coll); hr.parent=s.root; s.lv.append((ob,hr))
        st=hair_obj('furS',*load_fur(D,'S'),s.fur,coll); st.parent=s.root; s.st=st
        pink=simple('EarPink','#ff97a2',.6,(60,.15,.004),Subsurface_Weight=.35); pink.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.05,.012,.01)
        s.ear=[]
        for sx in (-1,1):
            e=empty('Ear',s.root,(sx*.268,.035,.262),coll); e.rotation_euler=(math.radians(6),math.radians(sx*20),math.radians(-sx*-14)); 
            ob=mesh_obj('ear',D['ev'],D['ef'],[pink],coll=coll); ob.parent=e; h=hair_obj('earfur',*load_fur(D,'E'),s.fur,coll); h.parent=e; s.ear.append(e)
        s.eye=[]; s.lid=[]; s.em=eye_mat()
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=40,radius=0.1446); ev=np.array([x.co[:] for x in bm.verts],np.float32); ef=[[y.index for y in x.verts] for x in bm.faces]; bm.free()
        lidm=simple('Lid','#767e96',.75,(90,.35,.003))
        # half shell for the lids, pole = +z, rim in the xy plane
        th=np.linspace(0,2*np.pi,72,endpoint=False); ph=np.linspace(0,np.pi/2,20); R=0.1520; r2=0.1463; prof=[(R*np.sin(a),R*np.cos(a)) for a in ph]+[(r2*np.sin(a),r2*np.cos(a)) for a in ph[::-1]]; lv,lf=lathe(prof,72)
        for sx in (-1,1):
            c=empty('EyeC',s.root,(sx*.190,-.236,.006),coll); o=mesh_obj('eye',ev,ef,[s.em],coll=coll); o.parent=c; s.eye.append(o); L=[]
            for up in (1,-1):
                piv=empty('LidP',c,coll=coll); l=mesh_obj('lid',lv*np.array([1,1,up],np.float32),lf if up>0 else lf[:,::-1],[lidm],coll=coll); l.parent=piv; L.append(piv)
                Pt,W,cc=load_fur(D,'L'); h=hair_obj('lidfur',Pt*np.array([1,1,up],np.float32),W,cc,s.fur,coll); h.parent=piv
            s.lid.append(L)
        s.brow=[]
        for sx in (-1,1):
            b=empty('Brow',s.root,(sx*.195,-.335,.215),coll); Pt,W,cc=load_fur(D,'B'); h=hair_obj('brow',Pt*np.array([sx,1,1],np.float32),W,cc,s.fur,coll); h.parent=b; s.brow.append(b)
        s.browy=D['browy']; lash=simple('Lash','#14151f',.45); s.lash=[]
        for k in range(2):
            o=mesh_obj('lash',*lash_arc(0.),[lash],coll=coll); o.parent=s.eye[k].parent; s.lash.append(o)
        s.ml=(D['ml0'],D['ml1']); s.mline=[]
        for a,b in ((0,15),(15,45),(45,75)):
            o=mesh_obj('mline',*tube(s.ml[0][a:b],np.interp(np.linspace(0,1,b-a),[0,.15,.8,1],[.0052,.0058,.0050,.0018]),10),[lash],coll=coll); o.parent=s.root; s.mline.append((o,a,b))
        nm=simple('Nose','#ff7f90',.28,(120,.25,.002),Subsurface_Weight=.3,Coat_Weight=.35,Coat_Roughness=.2); nm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.03,.008,.006)
        nv,nf=D['nv'],D['nf']; s.nose=mesh_obj('nose',nv,nf,[nm],coll=coll); s.nose.parent=s.root
        tm=simple('Tongue','#ff7a8a',.35,(70,.3,.003),Subsurface_Weight=.3); s.tongue=mesh_obj('tongue',D['tv'],D['tf'],[tm],coll=coll); s.tongue.parent=s.root
        wm=simple('Whisker','#ffffff',.3); W=[]
        r=np.random.default_rng(4)
        for sx in (-1,1):
            for i in range(4):
                a=(.16-.12*i)+r.normal()*.03; p0=np.array([sx*(.115+.006*i),-.405,-.105-.017*i]); L=.24-.02*abs(i-1.5); d=np.array([sx*math.cos(a),-.16+.05*i,math.sin(a)]); d/=np.linalg.norm(d); u=np.linspace(0,1,7)[:,None]; W.append(p0+d*L*u+np.array([0,.05,-.055])*u*u)
        s.wh=hair_obj('whisk',np.array(W),np.broadcast_to(np.linspace(.0030,.0006,7),(8,7)),np.ones((8,3)),wm,coll); s.wh.parent=s.root
        s.pose()
    def pose(s,mouth=0.,lid=(0.,0.),arc=0.,squint=0.,gaze=(0.,0.),iris=1.02,pup=.74,ear=(0.,0.),glow=.22,brow=None,smile=0.):
        """lid: 0 open .. 1 closed (l,r); arc: where the lids meet, -1 low sleepy, +1 high happy; squint raises the lower lid only; gaze (right,up) rad; ear 0 rest, -1 back/down, +1 perked; brow None or (raise, tilt): tilt>0 worried"""
        k=int(round(np.clip(mouth,0,1)*4)); s.state={}
        def vis(o,x): o.hide_render=not x; s.state[o]=bool(x)
        for i,(a,b) in enumerate(s.lv): vis(a,i==k); vis(b,i==k)
        vis(s.tongue,k>0); s.tongue.location=(0,.0,-.004-.050*k/4); s.tongue.scale=(.55+.45*k/4,1,1)
        for i in range(2):
            e=30.*arc; u=66+(e-66)*lid[i]; l=-66+(e+66)*max(lid[i],squint*.62); s.lid[i][0].rotation_euler=(math.radians(-u),0,0); s.lid[i][1].rotation_euler=(math.radians(-l),0,0); s.eye[i].rotation_euler=(-gaze[1],0,gaze[0])
            sx=(-1,1)[i]; s.ear[i].rotation_euler=(math.radians(6-ear[i]*16),math.radians(sx*(20-ear[i]*14)),math.radians(sx*(14+ (0 if ear[i]>0 else -ear[i]*30))))
            b=s.brow[i]; h=b.children[0]; vis(h,brow is not None)
            if brow is not None:
                z=.200+.045*brow[0]; y=np.interp(z,s.browy[:,0],s.browy[:,1]); y2=np.interp(z+.02,s.browy[:,0],s.browy[:,1]); b.location=(sx*.192,y+.004,z); b.rotation_euler=(-math.atan2(y2-y,.02),math.radians(sx*22*brow[1]),math.radians(sx*22))
            cl=lid[i]>.93; vis(s.lash[i],cl); s.eye[i].parent.scale=(1.03,1-.40*max(0,min(1,(lid[i]-.55)/.4)),1.03)
            if cl: set_co(s.lash[i],lash_arc(30.*arc)[0])
        for o,a,b in s.mline:
            vis(o,k==0)
            if k==0: q=s.ml[0]*(1-smile)+s.ml[1]*smile; set_co(o,tube(q[a:b],np.interp(np.linspace(0,1,b-a),[0,.15,.8,1],[.0052,.0058,.0050,.0018]),10)[0])
        Ri=Euler((-gaze[1],0,gaze[0])).to_matrix().inverted(); h1=Ri@Vector((-.36,-.80,.48)); h2=Ri@Vector((.34,-.86,-.38)); setv(s.em,IRIS=iris,PUP=pup,GLOW=glow,HX=h1.x,HY=h1.y,HZ=h1.z,HX2=h2.x,HY2=h2.y,HZ2=h2.z)

    def refresh(s):
        for o,x in s.state.items(): o.hide_render=not x
# ------------------------------------------------------------------ body
def bez(p,n=40):
    p=[np.asarray(q,np.float64) for q in p]; t=np.linspace(0,1,n)[:,None]
    while len(p)>1: p=[a*(1-t)+b*t for a,b in zip(p[:-1],p[1:])]
    return np.broadcast_to(p[0],(n,3)) if p[0].ndim==1 else p[0]
def crom(P,n=60):
    """smooth curve through points, even spacing"""
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.vstack(o+[P[-1:]]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]); u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,o[:,k]) for k in range(3)],-1)
def frames(C,up=(0,0,1.)):
    t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; u=np.asarray(up,float); u=u-t[0]*(u@t[0]); u/=np.linalg.norm(u)+1e-9; U=[u]
    for i in range(1,len(C)): u=U[-1]-t[i]*(U[-1]@t[i]); U.append(u/np.linalg.norm(u))
    U=np.array(U); return t,np.cross(U,t),U
def along(uab,C,up=(0,0,1.),frame=None):
    """(u,a,b) -> world along curve C (u<0 or >1 runs on straight)"""
    t,n,b=frame or frames(C,up); m=len(C); u=uab[...,0]; x=np.clip(u,0,1)*(m-1); i=np.clip(x.astype(int),0,m-2); f=(x-i)[...,None]; L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); mixv=lambda A: A[i]*(1-f)+A[i+1]*f
    return mixv(C)+mixv(n)*uab[...,1:2]+mixv(b)*uab[...,2:3]+mixv(t)*((u-np.clip(u,0,1))*L)[...,None]
def suit_mat(name,col,seamcol=None,rough=.82,weave=1.):
    m,g=mat(name); p=g.obj(); w1=g.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w1.inputs['Scale'].default_value=95; g.l(p,w1.inputs['Vector']); w2=g.noise(p,150,3,.6); n=g.noise(p,7,4,.6); n2=g.noise(p,26,3,.6)
    c=g.mix(g.mr(n,.35,.72,0,.13),hx(col),hx('#8d93b8')); sm=g.attr('seam','Fac'); c=g.mix(g.m('MULTIPLY',sm,.75),c,hx(seamcol or '#8a92bd'))
    b=g.bsdf(c,rough); b.inputs['Sheen Weight'].default_value=.35; b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Subsurface Weight'].default_value=.08; b.inputs['Subsurface Radius'].default_value=(.02,.02,.025)
    h=g.m('ADD',g.m('MULTIPLY',w1.outputs[1],.10*weave),g.m('ADD',g.m('MULTIPLY',w2,.16*weave),g.m('MULTIPLY',n2,.28))); g.l(g.bump(h,.30,.010),b.inputs['Normal']); g.out(b); return m
def glass_mat(name='Helmet',tint='#dff0ff',edge=.55,film=.0):
    """thin clear shell: no refraction noise; reflections by Fresnel, slightly milky rim"""
    m,g=mat(name); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.30; f=lw.outputs[0]; gl=g.n('ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value=.02; tr=g.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=hx(tint)
    fr=g.mr(g.m('POWER',lw.outputs[1],2.2),0,1,.035,.75); mx=g.n('ShaderNodeMixShader'); g.l(g.m('MULTIPLY',fr,g.m('SUBTRACT',1.,g.n('ShaderNodeLightPath').outputs['Is Shadow Ray'])),mx.inputs[0]); g.l(tr.outputs[0],mx.inputs[1]); g.l(gl.outputs[0],mx.inputs[2])
    em=g.n('ShaderNodeEmission'); em.inputs[0].default_value=hx('#bfe6ff'); em.inputs[1].default_value=1.; e2=g.n('ShaderNodeAddShader'); mm=g.n('ShaderNodeMixShader'); g.l(g.m('MULTIPLY',g.m('POWER',lw.outputs[1],5.),g.val('EDGE',edge*.25)),mm.inputs[0]); g.l(mx.outputs[0],mm.inputs[1]); g.l(em.outputs[0],mm.inputs[2]); g.out(mm.outputs[0]); return m
def torus_(R,r,n=72,k=20):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return tube(np.stack([R*np.cos(a),R*np.sin(a),0*a],-1),r,k,True)
class Cosmo:
    """whole cat. root = between the feet. Units: about 2 tall"""
    def __init__(s,name='Cosmo',coll=None,ghost=False):
        s.ghost=ghost; s.coll=coll; D=np.load(P('geo/body.npz')); s.D=D; s.root=empty(name,coll=coll); s.body=empty('Body',s.root,coll=coll)     # body carries torso, helmet, limbs
        W=suit_mat('Suit','#f0f2fb'); T=suit_mat('Trim','#a8b0dc','#7d86bb'); B=suit_mat('Boot','#6e78aa','#4c557f',.7); s.mats=[W,T,B]
        met=simple('Metal','#c9cee0',.28,Metallic=1.); wh=simple('Shell','#f4f6ff',.30,Coat_Weight=.5,Coat_Roughness=.08); dk=simple('Dark','#1a1d33',.5); s.met,s.shell,s.dark=met,wh,dk
        def add(n,v,f,m,par=None,at=None): o=mesh_obj(n,v,f,[m],coll=coll,attrs=at); o.parent=par or s.body; return o
        s.torso=add('torso',D['tov'],D['tof'],W,at=dict(seam=('FLOAT',D['tos'])))
        s.arm=[add('arm',D['arv'],D['arf'],W,at=dict(seam=('FLOAT',D['ars']))) for _ in (0,1)]; s.leg=[add('leg',D['lev'],D['lef'],W,at=dict(seam=('FLOAT',D['les']))) for _ in (0,1)]
        pad=simple('Pad','#ff97a6',.5,(80,.2,.003),Subsurface_Weight=.3); s.hand=[]; s.foot=[]
        for i in (0,1):
            my=np.array([1,-1 if i==0 else 1,1],np.float32); fl=lambda f: f[:,::-1] if i==0 else f
            h=empty('Hand',s.body,coll=coll); add('glove',D['glv']*my,fl(D['glf']),W,h); add('pads',D['pav']*my,fl(D['paf']),pad,h); cv,cf=tube([(-.030,0,0),(.022,0,0)],[.078,.078],40); add('cuff',*rounded_ring(.070,.020,.030),T,h); s.hand.append(h)
            f=empty('Foot',s.body,coll=coll); add('boot',D['bov'],D['bof'],B,f); add('sole',D['sov'],D['sof'],simple('Sole','#e9ecfa',.7),f); a=add('ank',*rounded_ring(.074,.022,.026),T,f); a.rotation_euler=(0,math.radians(-90),0); a.location=(0,.012,.018); s.foot.append(f)
        # collar + helmet
        s.neck=empty('Neck',s.body,(0,0,.885),coll); r=add('collar',*rounded_ring(.352,.036,.042),wh,s.neck); r.rotation_euler=(0,math.radians(-90),0); r2=add('collar2',*rounded_ring(.372,.014,.012),T,s.neck); r2.rotation_euler=(0,math.radians(-90),0); r2.location=(0,0,-.004); r3=add('gasket',*rounded_ring(.335,.02,.02),dk,s.neck); r3.rotation_euler=(0,math.radians(-90),0); r3.location=(0,0,.040)
        s.glass=glass_mat(); s.helm=empty('Helm',s.neck,(0,0,.470),coll); a=np.linspace(math.radians(4e-3),math.radians(143),60); gv,gf=lathe([(.590*math.sin(x),.590*math.cos(x)) for x in a],96); s.bub=add('glass',gv,gf,s.glass,s.helm)
        for sx in (-1,1):
            e=empty('Cap',s.helm,(sx*.583,.03,-.01),coll); e.rotation_euler=(0,0,0 if sx>0 else math.pi); add('cap1',*disc_x(.112,.050,.018),wh,e); add('cap2',*disc_x(.074,.066,.012),T,e); o=add('cap3',*disc_x(.030,.072,.008),simple('CapL','#7cf0c6',.4,Emission_Color=hx('#5dffc4'),Emission_Strength=1.6),e)
        an=empty('Ant',s.helm,(.605,.03,.09),coll); s.ant=an; add('rod',*tube([(0,0,0),(.004,0,.16),(.012,0,.30)],[.012,.009,.008],12),met,an); s.ball=add('ball',*sphere(.046,32,20),simple('Ball','#ff3b3b',.18,Coat_Weight=.6,Emission_Color=hx('#ff2a2a'),Emission_Strength=.5),an); s.ball.location=(.013,0,.335)
        s.lamp=[]
        for sx in (-1,1):
            l=point('HelmLamp',(sx*.27,-.41,-.20),2.4,(1,.94,.86),.07,coll); l.parent=s.helm; s.lamp.append(l)
        # chest unit
        s.panel=empty('Panel',s.body,(0,-.283,.575),coll); s.panel.rotation_euler=(math.radians(-7),0,0); add('pbase',*rbox(.150,.030,.098,.022,4),simple('PanelD','#27a37e',.45,Coat_Weight=.3),s.panel); o=add('ptop',*rbox(.138,.030,.084,.018,4),simple('PanelM','#7cf0c6',.35,(140,.05,.002),Coat_Weight=.4),s.panel); o.location=(0,-.014,0)
        s.led=simple('LedR','#ff4040',.3,Emission_Color=hx('#ff2020'),Emission_Strength=.9); b1=add('btnR',*disc_x(.026,.020,.006),s.led,s.panel); b1.rotation_euler=(0,0,math.radians(-90)); b1.location=(-.062,-.040,.018); b2=add('btnK',*disc_x(.026,.022,.006),dk,s.panel); b2.rotation_euler=(0,0,math.radians(-90)); b2.location=(.052,-.040,.018)
        sl=simple('Scr','#0c2a2a',.2,Emission_Color=hx('#48ffc0'),Emission_Strength=.0,Coat_Weight=1.); o=add('slot',*rbox(.085,.006,.014,.005,2),sl,s.panel); o.location=(0,-.044,-.044)
        # name tag and mission patch, bent to the suit
        if 'decal' in globals():
            tn=decal('tagN','name.png',.215,.072,(0,-.336,.432),rot=(97,0,0),parent=s.body,coll=coll,rough=.8,bend=lambda x,y: -(.30-math.sqrt(max(1e-4,.30**2-x*x))),seg=10); pt=decal('patch','patch.png',.118,.118,(-.200,-.236,.672),rot=(98,0,-38),parent=s.body,coll=coll,rough=.8,bend=lambda x,y: -(.30-math.sqrt(max(1e-4,.30**2-x*x))),seg=6)
        # back pack
        bp=empty('Pack',s.body,(0,.300,.60),coll); add('pk',*rbox(.205,.095,.225,.055,5),wh,bp); o=add('pk2',*rbox(.150,.05,.07,.03,4),simple('PackT','#a8b0dc',.4),bp); o.location=(0,.066,.08); o=add('pk3',*rbox(.150,.05,.07,.03,4),simple('PackT2','#a8b0dc',.4),bp); o.location=(0,.066,-.09)
        for sx in (-1,1): add('hose',*tube(bez([(sx*.16,.27,.78),(sx*.25,.20,.92),(sx*.30,.06,.95),(sx*.27,-.20,.88)],24),.017,12),simple('Hose','#6e78aa',.5),s.body)
        # tail
        s.fur=fur_mat('TailFur'); s.tP,tW,tc=load_fur_uab(D,'T'); s.tcore=add('tailcore',np.zeros((len(D['tcv']),3)),D['tcf'],simple('TailSkin','#8f94a6',.9)); s.tail=hair_obj('tail',s.tP,tW,tc,s.fur,coll); s.tail.parent=s.body
        if ghost:
            for o in s.leg+[k for f in s.foot for k in f.children]: o.hide_render=True
            m,g=mat('Wisp'); b=g.bsdf(hx('#eef3ff'),.7); u=g.attr('u','Fac'); g.l(g.mr(u,.38,1.,1,0,True),b.inputs['Alpha']); n=g.noise(g.obj(),6,3,.6); g.l(g.bump(n,.25,.02),b.inputs['Normal']); g.out(b); s.wn=(46,72); s.wisp=add('wisp',np.zeros((46*72,3)),grid_faces(46,72,cv=True),m,at=dict(u=('FLOAT',np.repeat(np.linspace(0,1,46),72))))
            h=empty('Halo',s.helm,(0,.02,.80),coll); s.halo=h; hm=simple('HaloM','#fff3b0',.3,Emission_Color=hx('#ffe27a'),Emission_Strength=3.5); add('halo',*torus_(.30,.034),hm,h)
        s.head=Head(s.neck,coll); s.head.root.location=(0,.0,.405); s.head.root.scale=(.97,)*3; s.pose()
    def pose(s,loc=(0,0,0),rot=(0,0,0),scale=1.,squash=1.,lean=(0,0,0),bob=0.,head=(0,0,0),hoff=(0,0,0),hands=None,elbow=(.10,.10),hrot=((0,0,0),(0,0,0)),feet=None,frot=((0,0,0),(0,0,0)),tail=None,wisp=None,wt=0.,**face):
        """hands: two wrist targets in body space ((l),(r)); feet likewise (ankles); tail: list of points in body space; the rest goes to the face"""
        s.root.location=loc; s.root.rotation_euler=[math.radians(a) for a in rot]; q=squash; s.root.scale=(scale/q**.5,scale/q**.5,scale*q)
        s.body.location=(0,0,bob); s.body.rotation_euler=[math.radians(a) for a in lean]
        hands=hands or ((-.47,-.06,.40),(.47,-.06,.40)); feet=feet or ((-.135,-.01,.115),(.135,-.01,.115)); tail=tail or [(0,.25,.32),(-.10,.50,.30),(-.28,.60,.46),(-.40,.56,.72),(-.36,.50,.92)]
        for i in (0,1):
            sx=(-1,1)[i]; A=np.array([sx*.245,.0,.735]); H=np.array(hands[i],float); d=H-A; L=np.linalg.norm(d); out=np.array([sx*1.,.25,-.55]); mid=(A+H)/2+out*elbow[i]*max(0,1.15-L*1.2); st=A+np.array([sx*.10,0,-.02]); C=crom([A,st*.6+mid*.4,mid,H]) if L>.15 else bez([A,mid,H]); t,n,b=frames(C,(0,-.25,1.))
            set_co(s.arm[i],along(s.D['arv'],C,frame=(t,n,b))); h=s.hand[i]; X=t[-1]; e=hrot[i]; R=Matrix((X,n[-1],b[-1])).transposed(); h.rotation_mode='QUATERNION'; h.location=H; h.rotation_quaternion=(R@Euler([math.radians(a) for a in e]).to_matrix()).to_quaternion()
            A=np.array([sx*.125,.0,.335]); H=np.array(feet[i],float); mid=(A+H)/2+np.array([sx*.02,-.05,0])*(1 if H[2]>.13 or abs(H[1])>.1 else 0); C=bez([A,mid,H+np.array([0,0,.03])]); set_co(s.leg[i],along(s.D['lev'],C,(0,-1.,0))); f=s.foot[i]; f.location=H; f.rotation_euler=[math.radians(a) for a in frot[i]]
        C=crom(tail,64); fr=frames(C,(1.,0,0)); set_hair(s.tail,along(s.tP,C,frame=fr)); set_co(s.tcore,along(s.D['tcv'],C,frame=fr))
        if s.ghost:
            n,k=s.wn; u=np.linspace(0,1,n); C=crom(wisp or [(0,.0,.50),(0,.01,.22),(.03,.08,-.06),(-.05,.22,-.34),(.06,.40,-.52)],n); ph=wt*5.2; C=C+np.stack([.075*u**1.6*np.sin(u*6.5-ph),.05*u**1.6*np.cos(u*5.2-ph*.9),0*u],-1); t,a,b=frames(C,(1.,0,0)); th=np.linspace(0,2*np.pi,k,endpoint=False); r0=np.interp(u,[0,.10,.30,.60,.85,1],[.285,.312,.265,.150,.060,.006])
            U,T=np.meshgrid(u,th,indexing='ij'); rr=r0[:,None]*(1+.13*U*np.sin(5*T+ph*.6+U*5)+.05*np.sin(9*T-ph*.4+U*9)*U); s_v=C[:,None]+rr[...,None]*(np.cos(T)[...,None]*b[:,None]+np.sin(T)[...,None]*a[:,None]*.9); set_co(s.wisp,s_v.reshape(-1,3)); s.halo.rotation_euler=(math.radians(-14+5*math.sin(wt*2.1)),math.radians(8*math.sin(wt*1.7)),0); s.halo.location=(0,.02,.80+.02*math.sin(wt*3))
        r=s.head.root; r.rotation_euler=[math.radians(a) for a in head]; r.location=(hoff[0],hoff[1],.405+hoff[2]); s.head.pose(**face)
def load_fur_uab(D,k):
    a,b,c=load_fur(D,k); a[...,0]*=2; return a,b,c
def rounded_ring(R,r,h,n=72,k=8):
    """ring round the x axis: section rounded, half width h"""
    a=np.linspace(0,2*np.pi,24,endpoint=False); sec=np.stack([R+r*np.sign(np.cos(a))*np.abs(np.cos(a))**.6,h*np.sign(np.sin(a))*np.abs(np.sin(a))**.6],-1); th=np.linspace(0,2*np.pi,n,endpoint=False)
    v=np.stack([np.broadcast_to(sec[None,:,1],(n,24)),np.cos(th)[:,None]*sec[None,:,0],np.sin(th)[:,None]*sec[None,:,0]],-1).reshape(-1,3); return v.astype(np.float32),grid_faces(n,24,cu=True,cv=True)
def disc_x(R,h,r,n=48):
    """disc facing +x with a rounded rim"""
    a=np.linspace(0,np.pi/2,8); prof=[(R,-.01)]+[(R-r+r*math.cos(x),h-r+r*math.sin(x)) for x in a]+[(1e-4,h)]; v,f=lathe(prof,n); return v[:,[2,0,1]],f
def sphere(R,u=48,w=32):
    a=np.linspace(1e-3,np.pi-1e-3,w); v,f=lathe([(R*math.sin(x),-R*math.cos(x)) for x in a],u); return v,f
