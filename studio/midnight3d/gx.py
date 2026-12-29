# "Pause at exactly midnight", second art direction: the real, huge Moon settles on a thick glass 2027. One frame of gold, then it crushes the glass.
import json as _js
OKF,ENDF=60,144; R_=math.radians; TAU=2*math.pi; MR=2.30; GAP0=1.45
def T_(f):
    if f<=OKF: return 0.
    n=f-OKF; a=42; k=.28; w=15; J=.105*min(1.,n)
    if n<=a: return J+n/30*k
    m=min(n-a,w); return J+a/30*k+(k*m+(1-k)*m*m/(2.*w)+max(0,n-a-w))/30
class Shards:
    """glass pieces: released by the Moon, thrown out, collide with Moon and floor"""
    HZ=300; TM=1.95
    def __init__(s,H,CXS):
        z=np.load(P('geo','gl_shards.npz')); s.v=z['v'].astype(np.float64); s.vi=z['vi']; s.loop=z['loop']; s.ln=z['ln']; s.dig=z['dig']; n=s.n=len(s.dig); cnt=np.bincount(s.vi); s.c=np.stack([np.bincount(s.vi,s.v[:,k])/cnt for k in range(3)],-1); s.L=s.v-s.c[s.vi]; s.r=np.sqrt(np.maximum.reduceat((s.L**2).sum(1),np.concatenate([[0],np.cumsum(cnt)[:-1]]))); 
        ext=np.stack([np.maximum.reduceat(np.abs(s.L[:,k]),np.concatenate([[0],np.cumsum(cnt)[:-1]])) for k in range(3)],-1); s.thin=ext.argmin(1); s.tm=ext.min(1); r=np.random.default_rng(8); s.H=H
        # when does each digit get hit, and where
        t_=np.linspace(0,1.2,2400); mz=np.array([moonz(t,H) for t in t_]); s.rel=np.zeros(n); s.hit=[]
        for d in range(4):
            q=s.v[(s.dig[s.vi]==d)]; top=q[q[:,2]>H-.02]; sz=MR-np.sqrt(MR**2-top[:,0]**2); i=sz.argmin(); need=H+MR-sz[i]; t0=float(t_[np.argmax(mz<=need+1e-4)]) *0.+.002*d; cp=np.array([top[i,0],0,H]); s.hit.append((t0,cp)); m=s.dig==d; dist=np.linalg.norm(s.c[m]-cp,axis=1); s.rel[m]=t0+.012+dist/30.+r.uniform(0,.03,m.sum())
        s.t0=[h[0] for h in s.hit]; dt=1/s.HZ; N=int(s.TM*s.HZ); p=s.c.copy(); v=np.zeros((n,3)); w=np.zeros((n,3)); q=np.tile([1.,0,0,0],(n,1)); s.p=np.zeros((N+1,n,3),np.float32); s.q=np.zeros((N+1,n,4),np.float32); s.p[0]=p; s.q[0]=q; small=np.clip(.10/s.r,.5,2.2); done=np.zeros(n,bool)
        for k in range(N):
            t=k*dt; mzc=moonz(t,H); vz=(moonz(t+dt,H)-mzc)/dt; new=(~done)&(t>=s.rel)
            if new.any():
                m=new.sum(); cx=np.array([s.hit[d][1][0] for d in s.dig[new]]); gx=np.array([CXS[d] for d in s.dig[new]]); dx=(p[new,0]-gx)*1.2+.55*np.sign(gx)*(np.abs(gx)>1); up=np.clip(p[new,2]/H,0,1); sy=np.where(p[new,1]+r.normal(0,.10,m)<0,-1.,1.)
                v[new]=np.stack([dx*r.gamma(3,.55,m)+r.normal(0,.35,m),sy*r.gamma(2.4,.70,m)*(.55+.8*up),r.normal(.35,.95,m)+.9*up*r.random(m)],-1)*small[new][:,None]**.6*1.25; fl_=r.random(m)<.13; v[new]+=np.stack([r.normal(0,.9,m),-r.uniform(.8,4.2,m)*(r.random(m)<.75),r.uniform(1.2,3.6,m)*(.35+.65*up)],-1)*fl_[:,None]; w[new]=r.normal(0,5.5,(m,3))*small[new][:,None]**.5; done|=new
            a=done; v[a,2]-=9.8*dt; v[a]*=(1-.25*dt); p[a]+=v[a]*dt
            # Moon
            d=p-np.array([0,0,mzc]); L=np.linalg.norm(d,axis=1); pen=(MR+s.tm*1.1)-L; h=a&(pen>0)
            if h.any():
                nn=d[h]/L[h][:,None]; vn=((v[h]-np.array([0,0,vz]))*nn).sum(1); p[h]+=nn*pen[h][:,None]; v[h]+=nn*np.maximum(0,-vn*1.25)[:,None]; w[h]*=.98
                low=p[h][:,2]<s.tm[h]*1.05                    # squeezed between Moon and floor: slide outwards
                if low.any(): ix=np.where(h)[0][low]; o=p[ix,:2]; ro=np.linalg.norm(o,axis=1)+1e-6; need=np.sqrt(np.maximum(.01,(MR+s.tm[ix])**2-(mzc-s.tm[ix])**2)); mv=np.maximum(0,need-ro); st=np.minimum(mv,3.4*dt); p[ix,:2]+=o/ro[:,None]*st[:,None]; p[ix,2]=s.tm[ix]; v[ix,:2]=np.maximum(np.abs(v[ix,:2]),.0)*np.sign(v[ix,:2])*.96+o/ro[:,None]*(st/dt*.25)[:,None]
            # floor
            fl=a&(p[:,2]<s.tm*1.02)
            if fl.any():
                p[fl,2]=s.tm[fl]*1.02; vz_=v[fl,2]; v[fl,2]=np.where(vz_<-.5,-vz_*.26,0); v[fl,:2]*=np.where(vz_<-.5,.72,1-3.2*dt)[:,None]; w[fl]*=np.where(vz_<-.5,.6,1-16*dt)[:,None]
                # lie down on the flattest side
                R=qmat(q[fl]); ax=R[np.arange(fl.sum()),:,s.thin[fl]]; sg=np.sign(ax[:,2])+(ax[:,2]==0); tq=np.cross(ax*sg[:,None],np.array([0,0,1.])); w[fl]+=tq*70*dt*np.clip(1.2-np.linalg.norm(v[fl],axis=1)*.2,.2,1)[:,None]
            an=np.linalg.norm(w,axis=1); hq=an*dt/2; dq=np.concatenate([np.cos(hq)[:,None],w/(an[:,None]+1e-9)*np.sin(hq)[:,None]],1); q=qmul(dq,q); q/=np.linalg.norm(q,axis=1)[:,None]; s.p[k+1]=p; s.q[k+1]=q
    def at(s,T,show):
        k=min(T*s.HZ,len(s.p)-1.001); i=int(k); u=k-i; p=s.p[i]*(1-u)+s.p[i+1]*u; q=s.q[i]*(1-u)+s.q[i+1]*u; q=q/np.linalg.norm(q,axis=1)[:,None]; R=qmat(q); o=np.einsum('nij,nj->ni',R[s.vi],s.L*(.996*show[s.vi])[:,None])+p[s.vi]; return o
def qmat(q): w,x,y,z=q.T; return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3)
def qmul(a,b): w,x,y,z=a.T; W,X,Y,Z=b.T; return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def moonz(T,H):
    """height of the Moon's centre, T seconds after contact"""
    d=.90*T+1.25*T*T; te=(-.90+math.sqrt(.81+5.*H))/2.5
    if T<te: return H+MR-d
    t=T-te; return MR+.018*math.exp(-9*t)*abs(math.sin(t*26))
def glass(name='Glass',tint='#eef6ff',rough=.0,k=0.,milk=0.):
    m,g=mat(name); b=g.bsdf(hx(tint),rough); b.inputs['Transmission Weight'].default_value=1.; b.inputs['IOR'].default_value=1.47; b.inputs['Coat Weight'].default_value=.0
    if k: g.l(g.bump(g.noise(g.obj(),5.,3,.5),k,.02),b.inputs['Normal'])
    if milk: d=g.n('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=hx('#e4eeff'); tl=g.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=hx('#e4eeff'); a=g.n('ShaderNodeMixShader'); a.inputs[0].default_value=.5; g.l(d.outputs[0],a.inputs[1]); g.l(tl.outputs[0],a.inputs[2]); mx=g.n('ShaderNodeMixShader'); mx.inputs[0].default_value=milk; g.l(b.outputs[0],mx.inputs[1]); g.l(a.outputs[0],mx.inputs[2]); g.out(mx.outputs[0]); return m
    g.out(b); return m
class GLS:
    def __init__(s,s_):
        s.sc=s_; J=_js.load(open(P('geo','gl_digits.json'))); H=s.H=J['H']; TH=J['TH']; s.gm=glass(k=.05,milk=.15); gs_=glass('GlassS','#f6faff',milk=.07); s.D=[]; s.core=[]
        gold,g=mat('GoldCore'); e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=(1.,.52,.06,1); g.l(g.val('POW',0.),e.inputs[1]); g.out(e.outputs[0]); s.gold=gold
        def crv(rs,ext,bev,m):
            c=bpy.data.curves.new('d','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4; c.offset=-bev
            for r in rs: sp=c.splines.new('POLY'); sp.points.add(len(r)-1); sp.points.foreach_set('co',np.array([(p[0],p[1],0,1) for p in r],np.float32).ravel()); sp.use_cyclic_u=True
            c.materials.append(m); o=link(bpy.data.objects.new('d',c)); o.rotation_euler=(R_(90),0,0); return o
        for i in range(4): s.D.append([crv(r,TH/2-.032,.032,s.gm) for r in J['digits'][i]]); s.core.append([crv(r,.045,.02,gold) for r in J['cores'][i]])
        s.six=[crv(r,TH/2-.032,.032,s.gm) for r in J['six']]
        s.S=Shards(H,J['cx']); F=np.split(s.S.loop,np.cumsum(s.S.ln)[:-1]); s.sh=mesh_obj('shards',s.S.v,[list(map(int,f)) for f in F],[gs_],smooth=False,attrs=dict(loose=('FLOAT',np.zeros(len(s.S.v)))))
        nt=gs_.node_tree; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='loose'; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1.075; mr.inputs[4].default_value=1.47; nt.links.new(at.outputs['Fac'],mr.inputs[0]); nt.links.new(mr.outputs[0],[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['IOR'])
        # Moon
        bpy.ops.mesh.primitive_uv_sphere_add(segments=512,ring_count=256,radius=MR); o=bpy.context.object; bpy.ops.object.shade_smooth(); s.mo=o; m,g=mat('Moon'); o.data.materials.append(m)
        t=g.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.path.dirname(P('x')),'..','tex','8k_moon.jpg')); t.interpolation='Cubic'; g.l(g.n('ShaderNodeTexCoord').outputs['UV'],t.inputs[0]); bw=g.n('ShaderNodeRGBToBW'); g.l(t.outputs[0],bw.inputs[0]); p=g.obj(); n1=g.noise(p,14,10,.66); n2=g.noise(p,60,6,.6)
        ct=g.mr(bw.outputs[0],.04,.38,0,1); c=g.mix(ct,hx('#34343a'),hx('#d9d2c6')); c=g.mix(g.mr(n1,.35,.7,0,.28),c,(.05,.05,.055,1))
        vo=g.n('ShaderNodeTexVoronoi',feature='F1'); g.l(p,vo.inputs['Vector']); vo.inputs['Scale'].default_value=7.; cr=g.mr(vo.outputs['Distance'],.0,.30,0,1,True); v2=g.n('ShaderNodeTexVoronoi',feature='F1'); g.l(p,v2.inputs['Vector']); v2.inputs['Scale'].default_value=19.; c2=g.mr(v2.outputs['Distance'],.0,.26,0,1,True)
        h=g.m('ADD',g.m('MULTIPLY',bw.outputs[0],1.5),g.m('ADD',g.m('MULTIPLY',cr,.30),g.m('ADD',g.m('MULTIPLY',c2,.14),g.m('ADD',g.m('MULTIPLY',n1,.20),g.m('MULTIPLY',n2,.06))))); b=g.bsdf(c,.95); b.inputs['Specular IOR Level'].default_value=.15; g.l(g.bump(h,1.,.085),b.inputs['Normal']); g.out(b)
        # black stone table
        m,g=mat('Stone'); p=g.obj(); n=g.noise(p,1.4,7,.62,1.2); n2=g.noise(p,30,5,.6); vein=g.mr(g.m('ABSOLUTE',g.m('SUBTRACT',n,.5)),.0,.018,1,0,True); c=g.mix(g.m('MULTIPLY',vein,.16),hx('#08080a'),hx('#6d675e')); b=g.bsdf(c,g.mr(n2,.3,.7,.05,.13)); b.inputs['Specular IOR Level'].default_value=.55; g.out(b); mesh_obj('table',np.array([(-40,-14,0),(40,-14,0),(40,60,0),(-40,60,0)],float),[[0,1,2,3]],[m],smooth=False)
        # far city: one warm band of light on the horizon, out of focus
        r=np.random.RandomState(3); V=[];F_=[];K=[]
        for i in range(620):
            y=r.uniform(34,58); x=r.normal(0,15); z=abs(r.normal(0,.55))+.05+(2.6*r.rand()**2 if r.rand()<.22 else 0); w=.05+.05*r.rand(); k=np.array([(1.,.60,.26),(1.,.86,.66),(1.,.10,.06),(.10,.80,.22)][r.choice(4,p=[.60,.12,.17,.11])])*r.gamma(1.4,2.2); n=len(V); V+= [(x-w,y,z-w),(x+w,y,z-w),(x+w,y,z+w),(x-w,y,z+w)]; F_.append([n,n+1,n+2,n+3]); K+= [k]*4
        em,g=mat('City'); a=g.n('ShaderNodeAttribute',attribute_name='col'); e=g.n('ShaderNodeEmission'); g.l(a.outputs['Vector'],e.inputs[0]); e.inputs[1].default_value=1.; g.out(e.outputs[0]); s.em=em; s.city=mesh_obj('city',np.array(V),F_,[em],smooth=False,attrs=dict(col=('FLOAT_VECTOR',np.array(K))))
        # golden fireworks (winning frame only)
        V=[];F_=[];K=[]; nv=0
        for (x,z,R,q,cA,cB) in((-6.4,6.9,4.4,1.,(1.,.40,.06),(1.,.72,.35)),(6.6,7.6,4.8,1.,(1.,.40,.06),(1.,.72,.35)),(-8.8,3.0,2.8,1.1,(1.,.05,.04),(1.,.45,.30)),(8.9,2.7,2.8,1.,(.06,.75,.16),(.55,1.,.45)),(0.,10.6,4.4,.7,(1.,.40,.06),(1.,.72,.35))):
            u=r.normal(size=(170,3)); u/=np.linalg.norm(u,axis=1)[:,None]
            for d in u*r.uniform(.72,1.,(170,1)):
                a=np.linspace(.22,1.,8)[:,None]; pth=np.array([x*.5,6.2,.62+(z-.62)*.5])+(d*R*a+np.array([0,0,-.18*R])*a**2)*.5; vv,ff=tube(pth,.006+.015*np.linspace(0,1,8),5); V.append(vv); F_.append(ff+nv); nv+=len(vv); K.append(np.repeat((np.array(cA)[None]*(np.linspace(.15,1,8)[:,None]**1.6*2.6)+np.array(cB)[None]*np.linspace(0,1,8)[:,None]**9*3.)*q,5,0))
        s.fire=mesh_obj('fire',np.concatenate(V),np.concatenate(F_),[em],attrs=dict(col=('FLOAT_VECTOR',np.concatenate(K))))
        s.party=Party(s.em); s.cat=NYCat(H)
        # glass powder + moon dust
        n=2600; q=r.randint(len(s.S.c),size=n); s.pw=dict(p=s.S.c[q]+r.normal(0,.03,(n,3)),t=s.S.rel[q]+r.uniform(0,.05,n),v=np.stack([r.normal(0,1.5,n)+s.S.c[q][:,0]*.7,r.normal(0,2.1,n),r.normal(.7,1.4,n)],-1),r=r.uniform(.0025,.0085,n)); tri=r.normal(size=(n,3,3)); tri/=np.linalg.norm(tri,axis=2)[...,None]; s.pw['q']=tri; s.powd=mesh_obj('powder',np.zeros((3*n,3)),np.arange(3*n).reshape(n,3),[simple('Powder','#f4faff',.04,Metallic=.9)],smooth=False)
        n=700; a=r.uniform(0,TAU,n); rr=r.uniform(0,.95,n)**.7*1.1; s.du=dict(x=rr*np.cos(a),y=rr*np.sin(a),t=r.uniform(-.0,.55,n),v=np.stack([r.normal(0,.35,n),r.normal(0,.35,n),r.uniform(-.6,.2,n)],-1),r=r.gamma(2.,.0045,n)+.003); tri=r.normal(size=(n,3,3)); tri/=np.linalg.norm(tri,axis=2)[...,None]; s.du['q']=tri; s.dust=mesh_obj('mdust',np.zeros((3*n,3)),np.arange(3*n).reshape(n,3),[simple('MDust','#8f8a82',.95)],smooth=False)
        # light: one hard sun, two softboxes for the glass, a breath of cold fill
        s.sun=area('sun',(8.5,-5.5,6.4),(0,0,2.8),1.1,4200,(1,.95,.87)); s.sun.visible_glossy=False; s.sun.visible_transmission=False
        s.fill=area('fill',(-9,-5,3.),(0,0,2.6),5.,95,(.50,.64,1.)); s.fill.visible_glossy=False; s.fill.visible_transmission=False
        s.boxL=area('boxL',(-3.9,-.8,1.6),(0,0,.7),.55,150,(.80,.89,1.),3.4); s.boxR=area('boxR',(3.9,.9,1.5),(0,0,.7),.45,170,(1,.90,.78),3.2); s.back=area('back',(0,4.6,.34),(0,0,.75),5.4,120,(1.,.80,.55),.34)
        for l in(s.boxL,s.boxR,s.back): l.visible_camera=False
        s.back.visible_glossy=False; s.back.visible_transmission=False; s.kl=area('kick',(4.8,-5.2,2.2),(0,0,.9),1.3,240,(1,.96,.90)); s.kl.visible_glossy=False; s.kl.visible_transmission=False; s.kb=area('kickb',(-4.6,3.6,2.4),(0,0,.8),1.6,420,(.70,.84,1.)); s.kb.visible_glossy=False; s.kb.visible_transmission=False
        s.gp=[point('gp',(x,-.9,.65),0.,(1.,.60,.20),.35) for x in J['cx']]; s.gu=point('gu',(0,-.2,1.9),0.,(1.,.62,.24),.5); s.gf=area('gf',(0,18,6),(0,0,2.),14,0.,(1.,.62,.26))
        for l in s.gp+[s.gu,s.gf]: l.visible_camera=False; l.visible_glossy=False; l.visible_transmission=False
        w=s.sc.world.node_tree; bg=w.nodes['Background']; tc=w.nodes.new('ShaderNodeTexCoord'); se=w.nodes.new('ShaderNodeSeparateXYZ'); w.links.new(tc.outputs['Generated'],se.inputs[0]); rp=w.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0.; e[0].color=(.050,.036,.050,1); e[1].position=.42; e[1].color=(.0035,.0070,.022,1); x=e.new(.07); x.color=(.016,.020,.046,1); w.links.new(se.outputs[2],rp.inputs[0]); w.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
        # studio windows behind the camera: only seen in the glass (reflections and refractions)
        g=object.__new__(G); g.nt=w; g.x=0; M=g.m; lp=w.nodes.new('ShaderNodeLightPath'); sx,sy,sz=se.outputs[0],se.outputs[1],se.outputs[2]
        a1=g.mr(M('MULTIPLY',M('SINE',M('MULTIPLY',sx,7.5)),M('SINE',M('ADD',M('MULTIPLY',sz,6.),.9))),.45,.60,0,1); front=g.mr(sy,-.10,-.25,0,1); a2=g.mr(sz,.80,.86,0,1)
        hole=g.mr(M('MAXIMUM',M('DIVIDE',M('ABSOLUTE',sx),.42),M('DIVIDE',M('ABSOLUTE',M('SUBTRACT',sz,.02)),.24)),.92,1.12,0,1); s.sc.world.cycles.sampling_method='NONE'
        wn=M('MULTIPLY',M('ADD',M('MULTIPLY',a1,M('MULTIPLY',front,hole)),M('MULTIPLY',a2,.6)),M('SUBTRACT',1.,M('MAXIMUM',lp.outputs['Is Diffuse Ray'],lp.outputs['Is Camera Ray'])))
        b2=w.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.86,.93,1.,1); w.links.new(M('MULTIPLY',wn,8.),b2.inputs[1]); ad=w.nodes.new('ShaderNodeAddShader'); w.links.new(bg.outputs[0],ad.inputs[0]); w.links.new(b2.outputs[0],ad.inputs[1]); ow=[q for q in w.nodes if q.type=='OUTPUT_WORLD'][0]; w.links.new(ad.outputs[0],ow.inputs[0])
        s.cam=camera((0,-12,.8),(0,0,1.05),50,.20,12)
    def setup(s,F,sub=0.):
        f=F+sub; hit=F==OKF; T=T_(f); H=s.H; r=np.random.RandomState(F+5)
        z=H+MR+GAP0*(1-(min(f,OKF)/OKF)**1.12) if f<=OKF else moonz(T,H); s.mo.location=(0,0,z); s.mo.rotation_euler=(R_(-24+1.5*f/60),R_(4),R_(-86+7*min(f,OKF)/OKF+ (2.2*T if T>0 else 0)))
        broken=[T>0]*4; new=f>=OKF-.4
        for i in range(4):
            for o in s.D[i]: o.hide_render=broken[i] or (i==3 and not new)
            for o in s.core[i]: o.hide_render=not hit
        for o in s.six: o.hide_render=new
        setv(s.gold,POW=2.1 if hit else 0.); s.fire.hide_render=not hit
        if T>0: s.cat.set(f,T,hit,z); ct=np.array(s.cat.root.location)+np.array([0,-.2,.36]); pp=s.S.p[int(min(T*s.S.HZ,len(s.S.p)-1))]; near=(((pp[:,0]-ct[0])/.40)**2+((pp[:,2]-ct[2])/.42)**2<1)&(pp[:,1]<ct[1]+.35)
        if any(broken): s.sh.hide_render=False; set_co(s.sh,s.S.at(T,np.array(broken,float)[s.S.dig]*(~near))); s.sh.data.attributes['loose'].data.foreach_set('value',np.clip((T-s.S.rel)/.035,0,1)[s.S.vi].astype(np.float32))
        else: s.sh.hide_render=True
        for l in s.gp: l.data.energy=46. if hit else 0.
        s.gu.data.energy=130. if hit else 0.; s.gf.data.energy=700. if hit else 0.; s.sun.data.energy=1500. if hit else 4200.; s.boxL.data.energy=70. if hit else 150.; s.boxR.data.energy=70. if hit else 170.
        g_=9.8; w=s.pw; t=np.maximum(0,T-w['t']); q=w['p']+w['v']*((1-np.exp(-1.5*t))/1.5)[:,None]; q[:,2]-=.5*g_*t*t*.55; q[:,2]=np.maximum(q[:,2],.004); d=q-np.array([0,0,z]); L=np.linalg.norm(d,axis=1); k=L<MR+.01; q[k]=np.array([0,0,z])+d[k]/L[k][:,None]*(MR+.01); q[:,2]=np.maximum(q[:,2],.004); on=((T>w['t'])&(T>0)).astype(float); a=t*18; tr=w['q'].copy(); ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]; tr=np.stack([tr[...,0]*ca-tr[...,2]*sa,tr[...,1],tr[...,0]*sa+tr[...,2]*ca],-1); set_co(s.powd,(q[:,None]+tr*(w['r']*on)[:,None,None]).reshape(-1,3)); s.powd.hide_render=T<=0
        w=s.du; t=np.maximum(0,T-w['t']); r0=np.hypot(w['x'],w['y']); z0=z+0*r0; 
        zz=np.array([moonz(x,H) for x in w['t']])-np.sqrt(MR**2-r0**2)-.01; q=np.stack([w['x'],w['y'],zz],-1)+w['v']*t[:,None]; q[:,2]-=.5*g_*t*t*.8; q[:,2]=np.maximum(q[:,2],.004); on=((T>w['t'])&(T>0)).astype(float); set_co(s.dust,(q[:,None]+w['q']*(w['r']*on)[:,None,None]).reshape(-1,3)); s.dust.hide_render=T<=0
        s.party.set(f,T,hit); s.cat.set(f,T,hit,z)
        te=(-.90+math.sqrt(.81+5.*H))/2.5; j=(.010*min(1,T/.05)+(.075*math.exp(-6*(T-te)) if T>te else 0)) if T>0 else 0; u=min(1,f/OKF); d=13.35-.55*ez(u)+.30*ez(max(0,T-.1)/1.); tz=1.14+.10*ez(T/1.2)
        s.cam.location=(.16*math.sin(f*.017)+j*math.sin(f*2.9),-d,.62+j*math.cos(f*3.7)); aim(s.cam,(j*.4*math.sin(f*3.3),0,tz+j*.5*math.sin(f*4.1)),R_(j*6*math.sin(f*2.3))); s.cam.data.dof.focus_distance=d-.15
class Party:
    """what makes it a holiday: two lit trees out of focus, fairy lights on the table, presents, falling snow, gold confetti from midnight on"""
    def __init__(s,em):
        r=np.random.RandomState(11); gr=simple('TreeG','#0c3a1c',.8); C4=[(1.,.55,.18),(1.,.07,.04),(.08,.85,.20),(1.,.80,.45)]; V=[];F=[];K=[]; oc=lambda c,q: (np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float)*q+c,np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]))
        def bulb(c,q,k): v,f=oc(np.array(c,float),q); n=sum(map(len,V)); V.append(v); F.append(f+n); K.append(np.tile(np.array(k,float),(6,1)))
        for sx in(-1,1):
            x0,y0,Ht,Rt=sx*4.05,8.9+.6*(sx>0),4.9+.4*(sx<0),1.75
            for i in range(6):
                a=i/6; v,f=lathe([(Rt*(1-a*.86),.35+Ht*a*.88),(Rt*(1-a*.86)*.42,.35+Ht*(a*.88+.21)),(1e-3,.35+Ht*(a*.88+.24))],40); w=v.copy(); an=np.arctan2(v[:,1],v[:,0]); w[:,:2]*=(1+.07*np.sin(an*9+i*2))[:,None]; o=mesh_obj('tree',w,f,[gr],smooth=False); o.location=(x0,y0,0)
            for i in range(230):
                a=r.rand()**1.25; an=r.uniform(0,TAU); rr=Rt*(1-a*.93)*1.02; c4=C4[r.choice(4,p=[.52,.20,.14,.14])]; bulb((x0+rr*math.cos(an),y0+rr*math.sin(an),.42+Ht*a),.030,np.array(c4)*r.uniform(7,16))
            for i in range(26): bulb((x0+r.normal(0,.075),y0-.1+r.normal(0,.05),.62+Ht+r.normal(0,.085)),.055,np.array((1.,.66,.20))*17)
        s.tl=mesh_obj('treelights',np.concatenate(V),np.concatenate(F),[em],attrs=dict(col=('FLOAT_VECTOR',np.concatenate(K))),smooth=False)
        # fairy lights winding between the numbers, on a thin copper wire
        V.clear();F.clear();K.clear(); t=np.linspace(0,1,14); P1=crom([(-2.75+5.5*u,.62+.34*math.sin(i*1.9)+.10*math.cos(i*3.1),.02+.03*(i%2)) for i,u in enumerate(t)],170); P2=crom([(-2.75+5.5*u,-.47+.10*math.sin(i*2.3+1),.016) for i,u in enumerate(t)],170); wr=simple('Wire','#b8763a',.3,Metallic=1.)
        for P0,st in((P1,5),(P2,7)):
            mesh_obj('wire',*tube(P0,.0055,6),[wr])
            for i in range(3,168,st): c=P0[i]; v,f=ell_(.019,.019,.027,14,10); n=sum(map(len,V)); V.append(v+c+np.array([0,0,.022])); F.append(f+n); K.append(np.tile(np.array(C4[r.choice(4,p=[.60,.17,.13,.10])])*13.,(len(v),1)))
        s.fl=mesh_obj('fairy',np.concatenate(V),np.concatenate(F),[em],attrs=dict(col=('FLOAT_VECTOR',np.concatenate(K))))
        # presents behind the outer numbers
        red=simple('GiftR','#b3121c',.32,Coat_Weight=.4); grn=simple('GiftG','#0d5a30',.35,Coat_Weight=.4); gd=simple('Ribbon','#e8b04a',.25,Metallic=1.)
        for x,y,w,h,m,a in((-3.15,2.7,.50,.44,red,16),(-3.7,4.6,.55,.62,grn,-20),(3.2,2.8,.48,.40,grn,-14),(3.75,4.7,.52,.60,red,24)):
            e=empty('Gift',None,(x,y,h)); e.rotation_euler=(0,0,R_(a))
            for q,mm in((rbox(w,w,h,.03,3),m),(rbox(w*.16,w*1.012,h*1.012,.01,2),gd),(rbox(w*1.012,w*.16,h*1.012,.01,2),gd)): o=mesh_obj('gift',*q,[mm]); o.parent=e
            for sg in(-1,1): u=np.linspace(0,TAU,28,endpoint=False); L_=np.stack([sg*(.17+.17*np.cos(u))*w*1.5,.0*u,h+.02+(.13+.12*np.sin(u+.3*np.cos(u)))*w*1.4],-1); o=mesh_obj('bow',*tube(L_,.034,8,True),[gd]); o.parent=e; o.rotation_euler=(0,0,R_(24*sg))
        # snow
        n=900; s.n=n; s.sp=np.stack([r.uniform(-4.6,4.6,n),r.uniform(-7.5,8,n),r.uniform(0,6.4,n)],-1); s.sv=r.uniform(.42,.85,n); s.sw=np.stack([r.uniform(.5,1.6,n),r.uniform(0,TAU,n),r.uniform(.04,.13,n)],-1); q=r.gamma(4.,.0036,n)+.004; q*=np.clip((s.sp[:,1]+12.5)/12.5,.42,1.6); v,f=oc(np.zeros(3),1.); s.ov=v; s.sr=q; sn=simple('Snow','#ffffff',.7,Emission_Color=(.75,.86,1.,1),Emission_Strength=.55); s.snow=mesh_obj('snow',np.zeros((6*n,3)),(f[None]+6*np.arange(n)[:,None,None]).reshape(-1,3),[sn])
        # confetti: thin gold, red and white foil, everywhere in the air at midnight, then it flutters down
        n=520; s.m=n; s.cp=np.stack([r.uniform(-3.1,3.1,n),r.uniform(-4.2,2.6,n),r.uniform(.5,5.6,n)],-1); s.cv=np.stack([r.normal(0,.35,n),r.normal(0,.25,n),r.uniform(-.55,.9,n)],-1); s.ca=r.normal(size=(n,3)); s.ca/=np.linalg.norm(s.ca,axis=1)[:,None]; s.cw=r.uniform(4,13,n); s.cf=r.uniform(0,TAU,n); s.cs=np.stack([r.uniform(.020,.040,n),r.uniform(.034,.072,n)],-1); ck=np.array([(.95,.60,.16),(.80,.05,.05),(.92,.92,.95),(.06,.42,.16)])[r.choice(4,p=[.62,.17,.12,.09],size=n)]
        m,g=mat('Foil'); a=g.n('ShaderNodeAttribute',attribute_name='col'); b=g.bsdf(a.outputs['Color'],.22,Metallic=.85); g.out(b); s.conf=mesh_obj('confetti',np.zeros((4*n,3)),np.arange(4*n).reshape(n,4),[m],smooth=False,attrs=dict(col=('FLOAT_VECTOR',np.repeat(ck,4,0))))
    def set(s,f,T,hit):
        t=min(f,OKF)/30.+T; p=s.sp.copy(); p[:,2]=(p[:,2]-s.sv*t)%6.4; p[:,0]+=s.sw[:,2]*np.sin(s.sw[:,0]*t*2+s.sw[:,1]); set_co(s.snow,(p[:,None]+s.ov[None]*s.sr[:,None,None]).reshape(-1,3))
        s.conf.hide_render=f<OKF-.4
        if f>=OKF-.4:
            k=1.7; p=s.cp+np.stack([s.cv[:,0]*T,s.cv[:,1]*T,-.95*T+(s.cv[:,2]+.95)*(1-np.exp(-k*T))/k],-1); p[:,0]+=.07*np.sin(s.cf+T*5); p[:,2]=np.maximum(p[:,2],.006); a=s.cf+s.cw*T; x=s.ca; h=np.where(np.abs(x[:,2:3])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); u=np.cross(x,h); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(x,u); U=u*np.cos(a)[:,None]+w*np.sin(a)[:,None]; W_=x
            q=np.stack([p-U*s.cs[:,:1]-W_*s.cs[:,1:],p+U*s.cs[:,:1]-W_*s.cs[:,1:],p+U*s.cs[:,:1]+W_*s.cs[:,1:],p-U*s.cs[:,:1]+W_*s.cs[:,1:]],1); set_co(s.conf,q.reshape(-1,3))
class NYCat:
    """the furry cat of "100% cat" in a Santa hat: a loaf on top of the 7, watching the Moon come down"""
    SC=.98; X=1.93
    def __init__(s,H):
        s.H=H; s.root=empty('NYCat'); s.b=empty('Loaf',s.root); r=np.random.default_rng(5); fm=fur_mat('LoafFur'); sk,g=mat('LoafSkin'); g.out(g.bsdf(g.mix(1.,g.attr('paint'),(.55,.55,.58,1),'MULTIPLY'),.9)); q=np.array([.40,.44,.335]); c=np.array([0,.22,.30])
        def col(d): th=np.arctan2(d[:,0],-d[:,1]); return tabby(th,d[:,2]*.35+.4+d[:,1]*.55,15.,.55)
        v,f=ell_(*q,96,56); o=mesh_obj('loaf',v*.965+c,f,[sk],attrs=dict(paint=('FLOAT_VECTOR',col(v/q)))); o.parent=s.b
        n=60000; d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; P0=d*q*.965+c; N=d/q; N/=np.linalg.norm(N,axis=1)[:,None]; w=wob(d[:,0]*3,d[:,2]*4+d[:,1]*3,1.); t=np.stack([.35*w,.55+0*w,-.75+0*w],-1); t-=N*(t*N).sum(1)[:,None]; e=N*.50+t*.85+r.normal(size=(n,3))*.13; e/=np.linalg.norm(e,axis=1)[:,None]; x=np.linspace(0,1,5)[None,:,None]; L=(.080+.018*r.normal(size=n).clip(-1.5,1.5)); Pt=P0[:,None]+e[:,None]*(L[:,None,None]*x)+(-N*.30+np.array([0,0,-.2]))[:,None]*(L[:,None,None]*x*x); Pt[...,2]=np.maximum(Pt[...,2],.004)
        h=hair_obj('loaffur',Pt,(.0032+.0013*r.random((n,1)))*np.linspace(1,.12,5)[None]**.9,col(d)*(.92+.16*r.random((n,1))),fm); h.parent=s.b
        s.h=Head(s.root); s.paw=[Paw(s.root,1),Paw(s.root,2)]; s.T=Tail()
        for o in(s.T.core,s.T.h): o.parent=s.root
        # Santa hat, tip hanging outwards
        hr=s.hat=empty('Hat',s.h.root,(.035,-.015,.335)); m,g=mat('HatRed'); p=g.obj(); b=g.bsdf(g.mix(g.mr(g.noise(p,9,4,.6),.3,.7,0,.35),hx('#c5101a'),hx('#8a0a12')),.8); b.inputs['Sheen Weight'].default_value=.7; b.inputs['Sheen Roughness'].default_value=.35; g.l(g.bump(g.noise(p,130,3,.6),.25,.008),b.inputs['Normal']); g.out(b)
        C=crom([(0,0,-.02),(.005,.0,.10),(.045,.01,.22),(.135,.0,.305),(.245,-.02,.285),(.315,-.035,.185)],60); u=np.linspace(0,1,60); o=mesh_obj('hat',*tube(C,np.interp(u,[0,.12,.35,.6,.85,1],[.222,.218,.170,.110,.058,.032])*(1+.035*np.sin(u*34)*np.clip(u*4,0,1)),48),[m]); o.parent=hr
        def fluff(P_,N_,L0,nm): n=len(P_); e=N_*.8+r.normal(size=(n,3))*.42; e/=np.linalg.norm(e,axis=1)[:,None]; o=hair_obj(nm,P_[:,None]+e[:,None]*(L0*x)*(.7+.5*r.random((n,1,1)))+np.array([0,0,-.25*L0])*x*x,.0030*np.linspace(1,.2,5)[None]*np.ones((n,1)),np.tile(np.array([.96,.96,1.]),(n,1)),fm); o.parent=hr
        wh=simple('HatW','#e9ebf4',.95); v,f=torus_(.222,.046,72,16); o=mesh_obj('trim',v,f,[wh]); o.parent=hr; n=16000; a,bb=r.random(n)*TAU,r.random(n)*TAU; N=np.stack([np.cos(a)*np.cos(bb),np.sin(a)*np.cos(bb),np.sin(bb)],-1); fluff(np.stack([.222*np.cos(a),.222*np.sin(a),0*a],-1)+N*.044,N,.036,'trimfur')
        c=np.array([.325,-.040,.140]); v,f=ell_(.060,.060,.060); o=mesh_obj('pom',v+c,f,[wh]); o.parent=hr; n=9000; N=r.normal(size=(n,3)); N/=np.linalg.norm(N,axis=1)[:,None]; fluff(N*.058+c,N,.040,'pomfur')
    def set(s,f,T,hit,mz):
        H=s.H; drop=H+MR-mz if T>0 else 0.; D7=.16; fall=max(max(0.,drop-D7)*H/(H-D7),4.2*max(0.,T-.07)**2); land=1. if fall>=H-.02 else 0.; pr=ez(drop/D7) if T>0 else 0.; fl=ez(fall/.35); te=(-.90+math.sqrt(.81+5.*H))/2.5; tl=max(0.,T-te)
        z=H-min(fall,H); sc=s.SC; sq=1-.13*pr*(1-fl)-(.22*math.exp(-9*tl)*math.cos(24*tl) if tl>0 else 0); br=.012*math.sin(f*.16)*(f<OKF)
        fw=ez(fall/.55); sh=ez((f-34)/22) if f<=OKF else 1.; s.root.location=(s.X-.19*(1-sh)+.10*fl*(1-fw)-.20*fw,-.10-.06*fl-.95*fw,z+.03*fw-.03*(1-sh)); s.root.scale=(sc*(1+.5*(1-sq)),sc*(1+.5*(1-sq)),sc*(sq+br)); s.root.rotation_euler=(0,R_(5*pr*(1-fl)+7*math.sin(T*11)*fl*(1-land)),R_(-13))
        up=ez((f-3)/9)*(1-ez((f-51)/8)) if f<=OKF else 0.; hp=s.h.root; hy=-.215
        if f<=OKF: g_=(-.30*up,.42*up); fc=dict(gaze=g_,lid=(blink(f,[24,49]),)*2,mouth=keys(f,[(0,0.),(30,0.),(52,.35),(58,.8)]),smile=1.,pup=keys(f,[(0,.80),(50,.88)]),iris=1.06,ear=(.5+.4*math.sin(f*.35)*up,.6)); ro=(-14*up+2,4*math.sin(f*.10),-10*up)
        elif not land: fc=dict(gaze=(-.42*(1-fl),.40*(1-fl)),lid=(0,0),mouth=.5+.5*fl,smile=0.,pup=keys(f,[(60,.86),(68,.42)]),iris=1.02,ear=(-1.*pr,-.6*pr)); ro=(-4,7*pr,-6*(1-fl))
        else: b=ez((tl-.10)/.18); bl=blink(f,[int(OKF+72)]); fc=dict(gaze=(0.,.02),lid=(max(.60*b,bl),)*2,mouth=.0 if tl>.10 else 1.,smile=-.2,pup=.62,iris=1.02,ear=(-.7+.3*b,-.5+.2*b)); ro=(3,6+5*math.exp(-6*tl)*math.sin(tl*22),2)
        if hit: fc=dict(gaze=(0,0),lid=(0,0),mouth=1.,smile=1.,pup=.90,iris=1.10,ear=(1.,1.)); ro=(-5,6,0)
        hp.location=(0,hy,.40+.012*math.sin(f*.16+.6)-.05*pr); hp.rotation_euler=(R_(ro[0]),R_(ro[1]),R_(ro[2])); s.h.pose(**fc); s.hat.rotation_euler=(R_(-6),R_(15+10*fl-5*land+3*math.sin(f*.2)*(f<OKF)),R_(8))
        for i,p in enumerate(s.paw):
            sx=(-1,1)[i]; p.root.scale=(.86,)*3; wv=.035*max(0,math.sin(f*.30+i*3.1))*(f<OKF)
            if fl<.12: p.root.location=(sx*.205,-.315,-.015+wv); p.root.rotation_euler=(math.pi-.10,0,R_(sx*4))
            elif not land: u_=ez((fl-.12)/.5); p.root.location=(sx*(.22+.12*u_),-.36-.24*u_,-.01+.17*u_+.04*u_*math.sin(f*1.3+i*2)); p.root.rotation_euler=((math.pi-.10)*(1-u_)+.10*u_,R_(sx*16*u_),0)
            else: p.root.location=(sx*.235,-.56,.075); p.root.rotation_euler=(math.pi/2+.06,0,R_(sx*7))
        w=.10*math.sin(f*.17) if f<=OKF else .12*math.sin(T*9); s.T.set([(.16,.55,.14),(.36,.66,.20),(.44+w*.4,.66,.42),(.37+w,.62,.68),(.27+w*1.7,.58,.84)] if not land else [(.16,.55,.10),(.34,.62,.08),(.46,.50,.07),(.50,.30,.08),(.44,.12,.10)],1.)
def frames_ny(L): return [f for a in L for f in (range(*a) if isinstance(a,(list,tuple)) else [a])]
MBL=lambda f: 1
def gl_job(frames,pct=40,spp=16,out='t',sheet_=None,cols=6,redo=False,expo=.3,mb=None,mn=3):
    s=new_scene(pct=pct,spp=spp,world=(.01,.01,.02),lookname='AgX - High Contrast'); c=s.cycles; c.denoising_prefilter='FAST'; c.max_bounces=14; c.transmission_bounces=14; c.glossy_bounces=8; c.sample_clamp_indirect=4.; c.blur_glossy=.6; s.view_settings.exposure=expo; bt=globals().get('beat') or print; t=time.time(); O=GLS(s); bt('built',O.S.n,round(time.time()-t,1)); D=P('fr','gl',out); os.makedirs(D,exist_ok=True); L=[]
    for f in frames_ny(frames):
        subs=[(f'{f:04d}.jpg',0.)] if not(mb and mb[0]<=f<mb[1]) else [(f'{f:04d}_{k}of{mn}.jpg',.46*((k+.5)/mn-.5)) for k in range(mn)]
        for nm,u in subs:
            t=time.time(); p=os.path.join(D,nm); L.append(p)
            if os.path.exists(p) and not redo: continue
            c.samples=int(spp*1.8) if f==OKF else spp if len(subs)==1 else max(16,int(spp*.55)); O.setup(f,u); tmp=os.path.join(D,'tmp.jpg'); s.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,p); bt(nm,round(time.time()-t,2))
    if sheet_: sheet(L,P('prev',sheet_+'.jpg'),cols)
