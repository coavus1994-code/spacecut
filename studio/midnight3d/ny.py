# "Pause at exactly midnight", 3D: the real Moon comes down as the New Year ball on a marquee sign, Cosmo is the counterweight
import json as _js
OKF,ENDF=60,150; R_=math.radians; TAU=2*math.pi
MR=1.15; BASE=.33; TOP=BASE+1.35+.045; ZL=TOP+MR-.012; ZS=ZL+1.20; MROT=globals().get('MROT',(6,8,-90)); CX_=-1.70; CS=.74
DXS=[-1.5,-.5,.5,1.5]; ROPEZ=8.6
rs0=np.random.RandomState(5)
def T_(f):
    """seconds after contact: slow motion first, then real time"""
    if f<=OKF: return 0.
    n=f-OKF; a=26; k=.34
    if n<=a: return n/30*k
    m=min(n-a,14); s=0.
    ramp=lambda x: k*x+(1-k)*x*x/28.   # speed k -> 1 over 14 frames
    return a/30*k+(ramp(m)+max(0,n-a-14))/30
def curve2d(name,rings,ext,bev,m,parent,y=0.):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=3
    for r in rings:
        sp=c.splines.new('POLY'); sp.points.add(len(r)-1); sp.points.foreach_set('co',np.array([(p[0],p[1],0,1) for p in r],np.float32).ravel()); sp.use_cyclic_u=True
    c.materials.append(m); o=link(bpy.data.objects.new(name,c)); o.parent=parent; o.rotation_euler=(R_(90),0,0); o.location=(0,y,0); return o
def bulb_mat():
    m,g=mat('Bulb'); a=g.n('ShaderNodeAttribute',attribute_name='lit'); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35
    b=g.bsdf((.115,.085,.060,1),.12,Coat_Weight=1.); b.inputs['Transmission Weight'].default_value=.0; g.l(a.outputs['Vector'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.; g.out(b); return m
class Bulbs:
    def __init__(s,pts,r,m,parent,name='bulbs',u=12,w=8):
        v,f=sphere(1.,u,w); s.n=len(pts); s.nv=len(v); P0=np.asarray(pts,float); V=(P0[:,None]+v[None]*r).reshape(-1,3); F=np.concatenate([np.asarray(f)+i*s.nv for i in range(s.n)]) if isinstance(f,np.ndarray) else [[a+i*s.nv for a in q] for i in range(s.n) for q in f]
        s.V=V; s.c=V.reshape(s.n,s.nv,3).mean(1); s.o=mesh_obj(name,V,F,[m],attrs=dict(lit=('FLOAT_VECTOR',np.zeros((len(V),3))))); s.o.parent=parent
    def lit(s,c): c=np.broadcast_to(np.asarray(c,np.float32).reshape(-1,3),(s.n,3)); s.o.data.attributes['lit'].data.foreach_set('vector',np.repeat(c,s.nv,0).astype(np.float32).ravel()); s.o.data.update_tag()
    def keep(s,on):
        V=s.V.reshape(s.n,s.nv,3).copy(); V[~on]=V[~on].mean(1,keepdims=True); set_co(s.o,V.reshape(-1,3))
def enamel(name,col,rough=.22,rust=0.):
    m,g=mat(name); p=g.obj(); n=g.noise(p,3.2,6,.62); n2=g.noise(p,38,4,.6); c=g.mix(g.mr(n,.40,.72,0,.35),hx(col),(.02,.01,.02,1)); r=g.m('ADD',rough,g.m('MULTIPLY',n2,.16))
    if rust: k=g.mr(g.noise(p,5.,8,.68),.50-rust*.18,.58,0,1); c=g.mix(k,c,g.mix(n2,hx('#5a2a12'),hx('#a8572a'))); r=g.m('ADD',r,g.m('MULTIPLY',k,.5))
    b=g.bsdf(c,r); b.inputs['Coat Weight'].default_value=.6 if not rust else .05; b.inputs['Coat Roughness'].default_value=.08; g.l(g.bump(n2,.10 if not rust else .5,.004),b.inputs['Normal']); g.out(b); return m
def brass(name='Brass',col='#e2a63c',rough=.20):
    m,g=mat(name); n=g.noise(g.obj(),22,5,.6); b=g.bsdf(hx(col),g.mr(n,.3,.7,rough-.06,rough+.14)); b.inputs['Metallic'].default_value=1.; g.l(g.bump(n,.08,.004),b.inputs['Normal']); g.out(b); return m
def emis(name,attr='col',k=1.):
    m,g=mat(name); a=g.n('ShaderNodeAttribute',attribute_name=attr); e=g.n('ShaderNodeEmission'); g.l(a.outputs['Vector'],e.inputs[0]); e.inputs[1].default_value=k; g.out(e.outputs[0]); return m
class NY:
    def __init__(s,s_):
        s.sc=s_; J=_js.load(open(P('geo','ny_digits.json'))); s.bm=bulb_mat(); red=enamel('Red','#c4122c'); br=brass(); s.br=br
        rusty=enamel('Rusty','#3f6b57',.45,1.); brr=brass('BrassOld','#8a5a2a',.45)
        s.D=[]
        for i,(ch,x) in enumerate(list(zip('2027',DXS))+[('6',1.5)]):
            e=empty('digit'+ch); old=i==4; curve2d('rim',J[ch]['rim'],.120,.022,brr if old else br,e,.050); curve2d('face',J[ch]['face'],.118,.018,rusty if old else red,e,0.)
            pts=[(p[0],-.150,p[1]) for p in J[ch]['bulb']]; B=Bulbs(pts,.0375,s.bm,e); sk=Bulbs([(p[0],-.134,p[2]) for p in pts],.044,br if not old else brr,e,'sock',12,6); s.D.append((e,B,np.array(J[ch]['bulb'])))
        # base: dark steel box with brass lips and a row of chasing bulbs
        st=simple('Steel','#20243a',.38,(30,.15,.003),Metallic=.6); v,f=rbox(2.20,.34,.150,.03,4); o=mesh_obj('base',v,f,[st]); o.location=(0,.04,.150)
        for z in(.035,.283): v,f=rbox(2.225,.365,.020,.012,3); o=mesh_obj('lip',v,f,[br]); o.location=(0,.04,z)
        s.row=Bulbs([(x,-.318,.160) for x in np.linspace(-2.08,2.08,34)],.040,s.bm,None,'row')
        # Moon
        s.mo=empty('MoonRoot'); s.ms=empty('MoonSpin',s.mo); bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=MR); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.parent=s.ms; o.rotation_euler=[R_(a) for a in MROT]; m,g=mat('Moon'); o.data.materials.append(m); s.moob=o
        t=g.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.path.dirname(P('x')),'..','tex','8k_moon.jpg')); t.interpolation='Cubic'; g.l(g.n('ShaderNodeTexCoord').outputs['UV'],t.inputs[0]); hv=g.n('ShaderNodeHueSaturation'); g.l(t.outputs[0],hv.inputs['Color']); hv.inputs['Value'].default_value=1.; hv.inputs['Saturation'].default_value=.75
        gold=g.val('GOLD',0.); bw=g.n('ShaderNodeRGBToBW'); g.l(t.outputs[0],bw.inputs[0]); ct=g.mr(bw.outputs[0],.045,.36,.0,1.); tn=g.mix(ct,hx('#3a3c4a'),hx('#f4ecdc')); hv2=g.mix(.85,g.mix(1.,hv.outputs[0],(1.55,1.55,1.55,1),'MULTIPLY'),tn); c=g.mix(g.m('MULTIPLY',gold,.60),hv2,g.mix(1.,hv2,hx('#ffb63a'),'MULTIPLY')); n=g.noise(g.obj(),26,8,.62); b=g.bsdf(c,.92); g.l(g.bump(g.m('ADD',t.outputs[0],g.m('MULTIPLY',n,.16)),1.,.060),b.inputs['Normal']); g.out(b); s.mm=m
        # fairy lights: two wires round the Moon with coloured bulbs
        wire=simple('Wire','#1a2a1c',.6); s.fl=[]; COLS=[hx(c)[:3] for c in('#ff1450','#ffae00','#00d060','#1070ff')]
        for k,(tx,ty,z0) in enumerate(((14,-10,.30),(-16,8,-.34))):
            e=empty('gar',s.ms,(0,0,0)); e.rotation_euler=(R_(tx),R_(ty),0); a=np.linspace(0,TAU,220,endpoint=False); z=z0+.055*np.sin(a*9)-.0; r=np.sqrt(np.maximum(.01,MR**2-z**2))+.012; v,f=tube(np.stack([r*np.cos(a),r*np.sin(a),z],-1),.0085,8,True); w=mesh_obj('wire',v,f,[wire]); w.parent=e
            n_=34; a=np.linspace(0,TAU,n_,endpoint=False)+.05; z=z0+.055*np.sin(a*9)-.030; r=np.sqrt(np.maximum(.01,MR**2-z**2))+.030; B=Bulbs(np.stack([r*np.cos(a),r*np.sin(a),z],-1),.034,s.bm,e,'fairy',12,8); s.fl.append((B,np.array([COLS[(i+k)%4] for i in range(n_)])))
        rope,g=mat('Rope'); wv=g.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); wv.inputs['Scale'].default_value=16.; g.l(g.obj(),wv.inputs['Vector']); b=g.bsdf(g.mix(wv.outputs[1],hx('#8a5c2c'),hx('#e2b878')),.85); g.l(g.bump(wv.outputs[1],.8,.012),b.inputs['Normal']); g.out(b)
        v,f=torus_(.105,.026); s.ring=mesh_obj('ring',v,f,[br]); s.ring.parent=s.mo; s.ring.rotation_euler=(R_(90),0,0); s.ring.location=(0,0,MR+.085); v,f=lathe([(.001,.0),(.17,.0),(.17,.02),(.12,.05),(.05,.075),(.001,.08)],40); o=mesh_obj('cap',v,f,[br]); o.parent=s.mo; o.location=(0,0,MR-.02)
        v,f=tube([(0,0,0),(0,0,.5),(0,0,1.)],.024,12); s.rM=mesh_obj('ropeM',v,f,[rope]); s.rC=mesh_obj('ropeC',v,f,[rope])
        # Cosmo + harness + party hat
        s.C=Cosmo(); v,f=torus_(.375,.036); h=mesh_obj('belt',v,f,[rope]); h.parent=s.C.body; h.location=(0,0,.36); v,f=torus_(.075,.022); h=mesh_obj('hook',v,f,[br]); h.parent=s.C.body; h.location=(0,.40,.98); h.rotation_euler=(R_(90),0,0)
        v,f=tube(bez([(0,.36,.36),(0,.50,.55),(0,.50,.75),(0,.41,.92)],20),.028,10); h=mesh_obj('strap',v,f,[rope]); h.parent=s.C.body
        hm,g=mat('Hat'); x,y,z=g.xyz(g.obj()); an=g.m('ADD',g.m('MULTIPLY',z,16.),g.m('MULTIPLY',g.m('ARCTAN2',y,x),.32)); st_=g.mr(g.m('SINE',an),-.08,.08); g.out(g.bsdf(g.mix(st_,hx('#ff2f86'),hx('#ffd84a')),.45)); s.hat=empty('HatR',s.C.helm); v,f=lathe([(.001,.0),(.215,.0),(.205,.02),(.012,.56),(.001,.565)],48); o=mesh_obj('hat',v,f,[hm]); o.parent=s.hat; v,f=sphere(.062,28,18); o=mesh_obj('pom',v*(1+.18*rs0.rand(len(v),1)),f,[simple('Pom','#ffffff',.9)]); o.parent=s.hat; o.location=(0,0,.58)
        # wet roof
        m,g=mat('Roof'); p=g.obj(); n=g.noise(p,.9,5,.6); n2=g.noise(p,14,6,.65); wet=g.mr(n,.42,.58,0,1,True); b=g.bsdf(g.mix(wet,hx('#23222e'),hx('#0b0c14')),g.mr(wet,0,1,.42,.045)); g.l(g.bump(g.m('MULTIPLY',n2,g.m('SUBTRACT',1.15,wet)),.35,.02),b.inputs['Normal']); g.out(b); v=np.array([(-30,-14,0),(30,-14,0),(30,9,0),(-30,9,0)],float); mesh_obj('roof',v,[[0,1,2,3]],[m],smooth=False)
        v,f=rbox(30,.16,.20,.03,3); o=mesh_obj('parapet',v,f,[simple('Para','#15141f',.7)]); o.location=(0,9,.2)
        s.city(); s.fx()
        # light
        warm=(1,.86,.70); s.key=area('key',(-7.5,-5.6,7.4),(0,0,2.8),1.6,1150,warm); s.key.visible_glossy=False
        s.k2=area('moonkey',(3.8,-6.,8.5),(0,0,3.6),1.6,160,(.80,.88,1)); s.k2.visible_glossy=False
        area('rimR',(5.2,4.5,5.5),(0,0,2.6),2.4,1900,(.42,.55,1)).visible_glossy=False; area('rimL',(-5.5,4.2,4.),(-.4,0,2.2),2.,900,(1,.38,.72)).visible_glossy=False; area('low',(0,-6.,.5),(0,0,1.),3.,60,(.5,.6,1),1.).visible_glossy=False
        s.gl=area('glow',(0,-2.2,1.05),(0,0,1.05),3.6,1.,(1,.70,.30),1.1); s.gl.visible_glossy=False; s.gl.visible_camera=False; s.gb=point('gback',(0,2.4,3.6),1.,(1,.62,.22),.6); s.gu=area('gup',(0,-.9,1.9),(0,0,3.4),3.4,1.,(1,.72,.32),.5); s.gu.visible_camera=False; s.gu.visible_glossy=False
        s.cl=area('cosmokey',(CX_-1.4,-3.4,4.),(CX_,0,3.),.9,210,(1,.93,.84),spread=R_(70)); s.cl.visible_glossy=False
        s.im=point('impact',(0,-1.3,TOP-.2),0.,(1,.50,.18),.35); s.im2=point('impact2',(0,1.6,TOP),0.,(1,.42,.14),.4); s.im.visible_glossy=False; s.im2.visible_glossy=False; s.gb.visible_glossy=False
        s.cam=camera((0,-15,1.9),(0,0,2.16),50,.16,14.9)
    def city(s):
        r=np.random.RandomState(11); V=[];F=[];K=[]; bx=[]; bf=[]
        def quad(x,y,z,w,h,c):
            n=len(V); V.extend([(x-w,y,z-h),(x+w,y,z-h),(x+w,y,z+h),(x-w,y,z+h)]); F.append([n,n+1,n+2,n+3]); K.extend([c]*4)
        dk=simple('Bld','#0c0c1c',.8)
        for lay,(y,n,h0,h1) in enumerate(((22,11,1.0,5.5),(34,15,3.,9.5),(52,20,5.,15.))):
            wd=14+lay*9
            for i in range(n):
                x=-wd+2*wd*(i+.5)/n+r.uniform(-.5,.5); w=r.uniform(.38,.62)*2*wd/n; h=r.uniform(h0,h1)*(1.-.45*math.exp(-(x/5.)**2)); v,f=rbox(w,.8,h/2+4,.05,1); o=mesh_obj('bld',v,f,[dk],smooth=False); o.location=(x,y,h/2-4)
                tint=[(1.,.46,.12),(1.,.60,.24),(.25,.62,1.),(1.,.16,.46)][r.choice(4,p=[.44,.24,.19,.13])]; sx=.42+.12*lay; sz=.52+.14*lay
                for xx in np.arange(x-w+.25,x+w-.2,sx):
                    for zz in np.arange(-3.,h-.35,sz):
                        if r.rand()<.34: k=r.uniform(.5,2.4)*(3.2 if r.rand()<.05 else 1.); quad(xx,y-.86,zz,.085+.03*lay,.12+.03*lay,tuple(np.array(tint)*k))
                if r.rand()<.3: quad(x,y-.9,h+.35,.10,.10,(6.,.35,.3))
        for i in range(70): quad(r.uniform(-30,30),18.5,r.uniform(-1.6,-.1),.10,.10,tuple(np.array([(1.,.55,.2),(1.,.2,.15),(1,.9,.7)][r.randint(3)])*r.uniform(2,7)))
        s.win=mesh_obj('win',np.array(V),F,[emis('Win','col',1.05)],smooth=False,attrs=dict(col=('FLOAT_VECTOR',np.array(K))))
        w=s.sc.world.node_tree; g=G.__new__(G); g.nt=w; g.x=0; bg=w.nodes['Background']; tc=w.nodes.new('ShaderNodeTexCoord'); se=w.nodes.new('ShaderNodeSeparateXYZ'); w.links.new(tc.outputs['Generated'],se.inputs[0]); rp=w.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.085,.030,.115,1); e[1].position=.42; e[1].color=(.004,.006,.028,1); x=e.new(.14); x.color=(.030,.014,.080,1); w.links.new(se.outputs[2],rp.inputs[0]); w.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
    def fx(s):
        r=np.random.RandomState(21); s.fm=emis('Fire','col',1.)
        # fireworks (winning frame only)
        V=[];F=[];K=[]
        for (x,z,R,c) in((-3.9,8.0,2.5,'#ff1460'),(4.1,8.6,2.8,'#1890ff'),(-5.2,3.6,1.7,'#ffa000'),(5.0,4.3,1.9,'#10e070'),(.4,10.0,2.4,'#ffa010'),(-1.9,5.9,1.3,'#7a30ff'),(2.4,6.1,1.3,'#ff4a10')):
            c=np.array(hx(c)[:3]); u=r.normal(size=(150,3)); u/=np.linalg.norm(u,axis=1)[:,None]
            for d in u*r.uniform(.78,1.,(150,1)):
                a=np.linspace(.30,1.,7)[:,None]; q=np.array([x,13.,z])+d*R*a+np.array([0,0,-.16*R])*a**2; v,f=tube(q,.006+.013*np.linspace(0,1,7),5); n=sum(len(k) for k in V); V.append(v); F.append(f+n); K.append(np.repeat(c[None]*(np.linspace(.3,1,7)[:,None]**2*4.2+.05)+np.linspace(0,1,7)[:,None]**8*2.2,5,0))
        s.fire=mesh_obj('fire',np.concatenate(V),np.concatenate(F),[s.fm],attrs=dict(col=('FLOAT_VECTOR',np.concatenate(K))))
        # confetti (winning frame)
        n=620; p=np.stack([r.uniform(-3.2,3.2,n),r.uniform(-4.5,2.8,n),r.uniform(.1,6.8,n)],-1); k=(np.abs(p[:,0])<1.25)&(p[:,1]<0)&(p[:,2]>1.7)&(p[:,2]<4.1); p=p[~k|(r.rand(n)<.12)]; n=len(p); a=r.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,r.normal(size=(n,3))); b/=np.linalg.norm(b,axis=1)[:,None]; w=r.uniform(.022,.045,(n,1)); h=w*r.uniform(.6,1.8,(n,1)); V=np.stack([p-a*w-b*h,p+a*w-b*h,p+a*w+b*h,p-a*w+b*h],1).reshape(-1,3); C=np.array([hx(c)[:3] for c in('#ff2f86','#ffd23a','#38b6ff','#2fe0a0','#ff7a2e','#ffffff')])[r.randint(6,size=n)]
        m,g=mat('Conf'); b_=g.bsdf(g.attr('paint'),.35); g.l(g.attr('paint'),b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value=.55; b_.inputs['Metallic'].default_value=.3; g.out(b_); s.conf=mesh_obj('conf',V,np.arange(4*n).reshape(n,4),[m],smooth=False,attrs=dict(paint=('FLOAT_VECTOR',np.repeat(C,4,0))))
        # glass shards, sparks, moon rocks, dust (after contact)
        n=520; s.sh=dict(p=np.stack([r.uniform(-1.3,1.3,n),r.uniform(-.25,.05,n),TOP-.03-1.25*r.rand(n)**1.6],-1),v=np.stack([r.normal(0,2.1,n),r.uniform(-4.6,1.2,n),r.uniform(.2,5.0,n)],-1),t=r.uniform(0,.16,n),ax=r.normal(size=(n,3)),w=r.uniform(6,26,n),r=r.uniform(.010,.034,n)); s.sh['t']+= (TOP-s.sh['p'][:,2])*.16; s.sh['ax']/=np.linalg.norm(s.sh['ax'],axis=1)[:,None]
        tri=r.normal(size=(n,4,3)); tri/=np.linalg.norm(tri,axis=2)[...,None]; tri[:,:,1]*=.35; s.sh['q']=tri; gm=simple('Shard','#e8f4ff',.05,Metallic=.75,Coat_Weight=1.); s.shard=mesh_obj('shard',np.zeros((n*4,3)),np.concatenate([np.arange(n)[:,None]*4+np.array([[0,1,2]]),np.arange(n)[:,None]*4+np.array([[0,2,3]]),np.arange(n)[:,None]*4+np.array([[1,2,3]])]),[gm],smooth=False)
        n=360; a=r.uniform(0,TAU,n); sp=r.gamma(2.2,1.5,n); s.sp=dict(p=np.stack([r.normal(0,.55,n),r.uniform(-.2,.0,n),r.uniform(TOP-.7,TOP+.05,n)],-1),v=np.stack([np.cos(a)*sp,-np.abs(np.sin(a))*sp*.6-.3,r.uniform(.4,5.2,n)],-1),t=r.uniform(0,.30,n),l=r.uniform(.25,.75,n)); s.spk=mesh_obj('spark',np.zeros((n*4,3)),np.arange(4*n).reshape(n,4),[s.fm],smooth=False,attrs=dict(col=('FLOAT_VECTOR',np.zeros((4*n,3)))))
        rk=[]; mk,g=mat('Rock'); no=g.noise(g.obj(),9,6,.6); b_=g.bsdf(g.mix(no,hx('#5e5c5a'),hx('#b8b4ae')),.95); g.l(g.bump(no,.6,.03),b_.inputs['Normal']); g.out(b_); s.rk=[]
        for i in range(46):
            v,f=sphere(1.,10,7); v=v*(1+.42*r.rand(len(v),1))*r.uniform(.6,1.2,3); o=mesh_obj('rock',v,f,[mk],smooth=False); aa=r.uniform(math.pi*1.02,math.pi*1.98); s.rk.append((o,np.array([MR*.95*math.cos(aa),-.35-.3*r.rand(),MR*.95*math.sin(aa)]),np.array([math.cos(aa)*r.uniform(.8,3.2),r.uniform(-3.4,-.3),r.uniform(.6,4.2)]),r.uniform(0,.22),r.uniform(.018,.062)*(1.8 if i<5 else 1),r.normal(size=3)*6))
        m,g=mat('Puff'); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; oi=g.n('ShaderNodeObjectInfo'); n_=g.noise(g.obj(),1.3,4,.58); al=g.m('MULTIPLY',g.m('MULTIPLY',g.m('POWER',g.mr(lw.outputs[1],.0,.80,1,0,True),1.6),g.mr(n_,.28,.78,.05,1,True)),oi.outputs['Alpha']); b_=g.bsdf(hx('#e6dccf'),1.); g.l(al,b_.inputs['Alpha']); g.out(b_); s.pf=[]
        for i in range(30):
            v,f=sphere(1.,28,18); o=mesh_obj('puff',v,f,[m]); an=r.uniform(-1,1); s.pf.append((o,np.array([an*1.7,-.15-.5*r.rand(),.20+.55*r.rand()**2]),np.array([an*r.uniform(1.2,3.6),r.uniform(-1.9,-.2),r.uniform(.05,.9)]),r.uniform(0,.12),r.uniform(.28,.70)))
    # ---------------------------------------------------------------- motion
    def moon(s,f):
        if f<=OKF: u=f/OKF; return Vector((0,0,ZS+(ZL-ZS)*u**1.10)),(0.,0.,R_(-7*(1-u)))
        T=T_(f); t1=.30
        if T<t1: q=T/t1; return Vector((0,0,ZL-.86*(1-(1-q)**1.9))),(R_(2*q),0.,0.)
        t=T-t1; t2=.78; z0=ZL-.86; ye=3.3; xe=.55
        if t<t2: g_=9.8; vz=(MR-z0+.5*g_*t2*t2)/t2; q=t/t2; return Vector((xe*q,ye*q,z0+vz*t-.5*g_*t*t)),(R_(2-150*q),R_(10*q),0.)
        t-=t2; return Vector((xe+.10*eout(t/.8),ye+.5*eout(t/.8),MR+.16*abs(math.sin(min(t/.34,1)*math.pi))*(1 if t<.34 else 0))),(R_(-148-22*eout(t/.9)),R_(10),0.)
    def digit(s,i,f):
        """pose of digit i: x, y, z, tilt (deg, about y), pitch, shown"""
        x=DXS[min(i,3)]; T=T_(f); z=BASE+.045
        if f<=OKF: return (x,0,z,0,0,i<4)
        t1=.30; pr=eout(min(1,T/t1),1.6); re=lambda t,a,w=2.6,d=4.2: a*math.exp(-d*t)*math.cos(TAU*w*t) if t>0 else a
        if i==0: k=re(T-.22,1.) if T>.22 else ez(T/.22); return (x-.05*pr,0,z,-3.5*pr-7*k,0,True)
        if i==1: a=27*pr if T<t1 else 6+21*math.exp(-5*(T-t1))*math.cos(TAU*2.1*(T-t1)); return (x-.16*pr*(1 if T<t1 else math.exp(-4*(T-t1))*.6+.4),0,z,-a,3*pr*(1 if T<t1 else math.exp(-4*(T-t1))),True)
        if i==2: a=27*pr if T<t1 else 7+20*math.exp(-5*(T-t1))*math.cos(TAU*2.3*(T-t1)+.2); return (x+.16*pr*(1 if T<t1 else math.exp(-4*(T-t1))*.6+.4),0,z,a,0,True)
        if i==3:                                      # the 7 is kicked off
            t=T-.10
            if t<=0: return (x+.10*T/.1,0,z,9*T/.1,0,True)
            return (x+.10+2.15*t,-3.0*t,z+4.7*t-4.9*t*t,9+520*t,120*t,t<1.35)
        t=T-1.30; d=.36                              # an old 6 drops in
        if t<-.02: return (x,0,30,0,0,False)
        if t<d: q=max(0,t)/d; return (x+.02,0,z+5.6*(1-q*q),16*(1-q),0,True)
        t-=d; return (x+.02,0,z+.24*abs(math.sin(math.pi*min(1,t/.26)))*(t<.26)+.05*abs(math.sin(math.pi*min(1,max(0,t-.26)/.16)))*(.26<=t<.42),5.5+(-9*math.exp(-6*t)*math.cos(TAU*3*t)),0,True)
    def cosmo(s,f):
        C=s.C; T=T_(f); w=f*.33; hat=dict(l=(0,.02,.575),r=(-6,8,0))
        if f<=OKF:
            up=(ZS-s.moon(f)[0].z); z=TOP+up*.985; air=ez(up/.10); k=ez((f-6)/30); sw=math.sin(f*.20)*4.5*air*k; kick=lambda p: math.sin(w*1.6+p)*air*(.35+.65*k)
            feet=((-.150,-.03+.13*kick(0),.115-.10*air+.05*abs(kick(.6))),(.150,-.03+.13*kick(math.pi),.115-.10*air+.05*abs(kick(2.2))))
            if f==OKF: C.pose(loc=(CX_,0,z),rot=(0,-5,10),scale=CS,hands=((-.70,-.16,1.06),(.70,-.16,1.10)),elbow=(.05,.05),hrot=((0,0,0),(0,0,0)),feet=((-.20,-.14,.09),(.20,-.05,.02)),frot=((14,0,0),(-10,0,0)),mouth=1.,smile=1.,lid=(1.,1.),arc=1.,ear=(.5,.5),head=(-8,-6,8)); return z,hat
            fl=.55*k*air; hands=((-.50-.16*fl,-.10-.05*math.sin(w*1.9),.42+.42*fl+.12*fl*math.sin(w*1.9)),(.50+.16*fl,-.10-.05*math.sin(w*1.9+2.),.42+.42*fl+.12*fl*math.sin(w*1.9+2.4)))
            C.pose(loc=(CX_+.015*math.sin(f*.2)*air,0,z),rot=(4*air,sw,14+5*math.sin(f*.13)*air),scale=CS,hands=hands,feet=feet,frot=((-22*air,0,0),(-22*air,0,0)),tail=[(0,.25,.32),(-.10,.48,.26),(-.26,.58,.10-.10*air),(-.38+.1*math.sin(w),.55,-.05*air+.2),(-.42+.16*math.sin(w),.50,-.12*air+.42)],mouth=.10+.75*k,iris=1.02-.36*k,pup=.72-.18*k,ear=(-.15-.4*k,-.15-.4*k),brow=(.4+.5*k,.4+.4*k),gaze=(.42,-.05+.12*k),head=(-2,3,16)); return z,hat
        zt=TOP+(ZS-ZL)*.985
        if T<.46: q=T/.46; z=zt+6.2*q**1.6; C.pose(loc=(CX_,0,z),rot=(0,-16*q,10),scale=CS,squash=1+.10*min(1,q*4),hands=((-.60,-.12,.18),(.60,-.12,.16)),feet=((-.14,-.02,-.02),(.14,-.02,-.05)),frot=((-50,0,0),(-50,0,0)),mouth=1.,iris=.55,pup=.45,ear=(-.7,-.7),brow=(1.,1.),gaze=(.1,-.35),head=(12,0,6)); return z,hat
        t=T-.62; d=.52; zl=TOP-.03
        if t<d: q=max(0,t)/d; z=zl+7.*(1-q*q); C.pose(loc=(CX_+.04,0,z),rot=(-8*(1-q),22*(1-q),12),scale=CS,hands=((-.62,-.10,1.12),(.62,-.10,1.12)),feet=((-.20,-.06,.06),(.20,-.02,.02)),frot=((-20,0,0),(-20,0,0)),mouth=1.,iris=.55,pup=.45,ear=(.4,.4),brow=(1.,1.),gaze=(0,-.4),head=(10,0,0)); return z,dict(l=(0,.02,.575+.55*(1-q)),r=(-6,8,40*(1-q)))
        t-=d; q=1-.26*math.exp(-9*t)*math.cos(TAU*3.4*t); k=ez((t-.25)/.35); C.pose(loc=(CX_+.04,0,zl),rot=(0,3*math.sin(t*5)*math.exp(-1.2*t),16),scale=CS,squash=q,hands=((-.44,-.10,.42+.25*math.exp(-5*t)),(.44,-.10,.42+.25*math.exp(-5*t))),feet=((-.17,-.05,.115),(.17,-.03,.115)),mouth=.55-.40*k,smile=-.0,iris=.78,pup=.55,ear=(-.75,-.75),brow=(1.,.9),lid=(.10+.18*k,.10+.18*k),gaze=(.55*k,.42*k),head=(10+10*k,6*math.sin(t*4)*math.exp(-1.*t)+4,18*k)); return zl,dict(l=(.13,-.06,.545),r=(18,26,0))
    def setup(s,f,sub=0.):
        F=f; f=f+sub; hit=F==OKF and sub==0; T=T_(f); r=np.random.RandomState(int(F)*7+3)
        p,ro=s.moon(f); s.mo.location=p; s.ms.rotation_euler=ro; setv(s.mm,GOLD=1. if hit else 0.); s.ring.rotation_euler=(R_(90),0,0)
        for i,(B,c) in enumerate(s.fl): on=((np.arange(B.n)+int(F//6)+i)%2)[:,None]; B.lit(c*(5. if hit else (.25+2.6*on)) if T<.12 or hit else c*(on*3.*(r.rand(B.n)<.5)[:,None] if T<1.2 else .15))
        off=np.array([.004,.003,.002])
        for i,(e,B,pts) in enumerate(s.D):
            x,y,z,ti,pi_,on=s.digit(i,f); e.location=(x,y,z); e.rotation_euler=(R_(pi_),R_(ti),0); hid=not on
            for o in e.children: o.hide_render=hid
            if hid: continue
            if hit: B.lit(np.array([1.,.46,.085])*11.); continue
            if T<=0: ph=(np.arange(B.n)+i*7-int(F//3))%9; B.lit(off+(ph==0)[:,None]*np.array([1.,.42,.10])*2.2); continue
            brk=np.random.RandomState(40+i).rand(B.n)*(1.4 if i in(1,2) else 3.4)+(1.35-pts[:,1])*.10; alive=(brk>min(T,.45)*2.6) if i in(1,2) else (brk>min(T,.45)*1.2); alive=alive if i<4 else np.random.RandomState(9).rand(B.n)>.12; B.keep(alive)
            on_=T>1.86; fk=1.
            if on_: q=T-1.86; fk=(1. if q>.42 else float(int(q*24)%3!=1))*(.86+.14*r.rand())
            B.lit((np.array([1.,.10,.018])*4.2*fk*(.55+.45*np.random.RandomState(77+i).rand(B.n))[:,None]*alive[:,None]) if on_ else off*alive[:,None]*.6+(r.rand(B.n)<.05)[:,None]*np.array([1.,.7,.4])*8.*(T<.6))
        red=T>1.86 and (T>2.28 or int((T-1.86)*24)%3!=1)
        ph=(np.arange(s.row.n)-int(F//2))%4; s.row.lit(np.array([1.,.46,.085])*8. if hit else (off*.5+(ph==0)[:,None]*np.array([1.,.45,.11])*(3.4 if T<=0 else 0.)+(np.array([1.,.14,.05])*2.5 if red else 0.)))
        s.gl.data.energy=170. if hit else (60. if red else .0); s.gl.data.color=(1,.55,.16) if hit else (1,.16,.06); s.gb.data.energy=900. if hit else 0.; s.gu.data.energy=260. if hit else 0.; s.key.data.energy=760. if hit else 1080.; s.cl.data.energy=58. if hit else 72.; 0
        fl_=0. if T<=0 else math.exp(-3.2*T)*(.70+.60*r.rand()); s.im.data.energy=210.*fl_; s.im2.data.energy=900.*fl_
        s.fire.hide_render=s.conf.hide_render=not hit
        # Cosmo, hat, ropes
        z,h=s.cosmo(f if not hit else OKF); s.zc=z; s.cl.location=(CX_-1.4,-3.4,z+1.7); aim(s.cl,(CX_,-.1,z+.95)); s.hat.location=h['l']; s.hat.rotation_euler=[R_(a) for a in h['r']]; bpy.context.view_layer.update(); hk=s.C.body.matrix_world@Vector((0,.41,1.05))
        def rope(o,a,b): v,f_=tube([tuple(Vector(a).lerp(Vector(b),q)) for q in(0,.5,1.)],.024,12); set_co(o,v)
        mt=Vector(p)+Vector((0,0,MR+.18)); s.rM.hide_render=T>.30; s.rC.hide_render=T>.46
        if T<=.30: rope(s.rM,mt,(mt.x,mt.y,ROPEZ))
        if T<=.46: rope(s.rC,hk,(CX_,.35,max(ROPEZ,hk.z+1)))
        # debris
        g_=9.8; sh=s.sh; t=np.maximum(0,T-sh['t']); q=sh['p']+sh['v']*t[:,None]*np.array([1,1,1]); q[:,2]-=.5*g_*t*t; fl=q[:,2]<.02; q[fl,2]=.02; a=sh['w']*t*np.where(fl,.0,1.); ax=sh['ax'][:,None]; c,s_=np.cos(a)[:,None,None],np.sin(a)[:,None,None]; Q=sh['q']; Q=Q*c+np.cross(np.broadcast_to(ax,Q.shape),Q)*s_+ax*(ax*Q).sum(-1,keepdims=True)*(1-c); vis=((T>sh['t'])&(T>0)).astype(float)[:,None,None]; set_co(s.shard,(q[:,None]+Q*sh['r'][:,None,None]*vis).reshape(-1,3)); s.shard.hide_render=T<=0
        sp=s.sp; t=np.maximum(0,T-sp['t']); on=(T>sp['t'])&(t<sp['l'])&(T>0); v=sp['v']*np.exp(-1.2*t)[:,None]; q=sp['p']+sp['v']*((1-np.exp(-1.2*t))/1.2)[:,None]; q[:,2]-=.5*g_*t*t*.6; v=v-np.array([0,0,1.])*(g_*.6*t)[:,None]; d=v/(np.linalg.norm(v,axis=1)[:,None]+1e-6); L=d*np.clip(np.linalg.norm(v,axis=1)*.018,.012,.10)[:,None]*on[:,None]; W=np.cross(d,(0,1.,0)); W=W/(np.linalg.norm(W,axis=1)[:,None]+1e-6)*.0065*on[:,None]; set_co(s.spk,np.stack([q-L-W*.3,q+L-W,q+L+W,q-L+W*.3],1).reshape(-1,3)); k=np.clip(1-t/sp['l'],0,1)[:,None]; s.spk.data.attributes['col'].data.foreach_set('vector',np.repeat(np.array([1.,.55,.18])*k*34.+k**3*np.array([10,14,16]),4,0).astype(np.float32).ravel()); s.spk.hide_render=T<=0 or T>1.3
        for o,a,v,t0,rr,w in s.rk:
            t=max(0,T-t0); q=np.array([0,0,ZL-.45])+a+v*t; q[2]-=.5*g_*t*t; o.hide_render=T<=t0; tt=t
            if q[2]<rr: q[2]=rr*.7; tt=.6
            o.location=q; o.scale=(rr,)*3; o.rotation_euler=w*tt
        for o,a,v,t0,rr in s.pf:
            t=max(0,T-t0); dr=(1-math.exp(-2.2*t))/2.2; k=min(1,t/.05)*math.exp(-3.1*t); o.hide_render=T<=t0 or k<.05 or T>1.1; o.location=a+v*dr; o.scale=(rr*(.35+2.3*dr),)*3; o.color=(1,1,1,.26*k)
        # camera: slow push, a jolt on impact, then a slow move in on "2026"
        u=min(1,f/OKF); e=ez2(max(0,T-1.0)/1.5); d=13.5-.45*ez(u)-.8*e-(.75*math.sin(math.pi*min(1,(f-OKF)/46)) if 0<f-OKF<46 else 0); j=(.085*math.exp(-3.4*T)+(.05*math.exp(-9*max(0,T-1.66)) if T>1.66 else 0)+(.035*math.exp(-9*max(0,T-1.14)) if T>1.14 else 0)) if T>0 else .004*u
        s.cam.location=(.10*math.sin(f*.021)+j*math.sin(f*2.9),-d,1.55+j*math.cos(f*3.7)); aim(s.cam,(j*.4*math.sin(f*3.3),0,1.86-.26*e+j*.6*math.sin(f*4.1)),R_(j*9*math.sin(f*2.3))); s.cam.data.dof.focus_distance=d-.1
def frames_ny(L): return [f for a in L for f in (range(*a) if isinstance(a,(list,tuple)) else [a])]
MBL=lambda f: 1 if f<=OKF else (2 if f<87 else (3 if f<131 else 1))
def ny_job(frames,pct=40,spp=16,out='t',sheet_=None,cols=6,redo=False,mb=0,expo=0.,mrot=None):
    if mrot: globals()['MROT']=mrot
    s=new_scene(pct=pct,spp=spp,world=(.01,.01,.02)); s.cycles.denoising_prefilter='FAST'; s.cycles.transparent_max_bounces=72; s.view_settings.exposure=expo; O=NY(s); D=P('fr','ny',out); os.makedirs(D,exist_ok=True); L=[]; bt=globals().get('beat') or print
    for f in frames_ny(frames):
        t=time.time(); n=MBL(f) if mb else 1
        for i in range(n):
            p=os.path.join(D,f'{f:04d}'+(f'_{i}of{n}' if n>1 else '')+'.jpg'); L.append(p) if i==0 else None
            if os.path.exists(p) and not redo: continue
            s.cycles.samples=spp*2 if f==OKF else (spp if n==1 else max(8,int(round(spp*1.4/n)))); O.setup(f,((i+.5)/n-.5)*.6 if n>1 else 0.); tmp=os.path.join(D,'tmp.jpg'); s.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,p)
        bt(f,n,round(time.time()-t,2))
    if sheet_: sheet(L,P('prev',sheet_+'.jpg'),cols)
