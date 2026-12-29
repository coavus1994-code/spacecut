# "Pause at exactly midnight", second art direction: the real, huge Moon settles on a thick glass 2027. One frame of gold, then it crushes the glass.
import json as _js
OKF,ENDF=60,144; R_=math.radians; TAU=2*math.pi; MR=2.30; GAP0=1.45
def T_(f):
    if f<=OKF: return 0.
    n=f-OKF; a=40; k=.34; w=16
    if n<=a: return n/30*k
    m=min(n-a,w); return a/30*k+(k*m+(1-k)*m*m/(2.*w)+max(0,n-a-w))/30
class Shards:
    """glass pieces: released by the Moon, thrown out, collide with Moon and floor"""
    HZ=300; TM=1.95
    def __init__(s,H,CXS):
        z=np.load(P('geo','gl_shards.npz')); s.v=z['v'].astype(np.float64); s.vi=z['vi']; s.loop=z['loop']; s.ln=z['ln']; s.dig=z['dig']; n=s.n=len(s.dig); cnt=np.bincount(s.vi); s.c=np.stack([np.bincount(s.vi,s.v[:,k])/cnt for k in range(3)],-1); s.L=s.v-s.c[s.vi]; s.r=np.sqrt(np.maximum.reduceat((s.L**2).sum(1),np.concatenate([[0],np.cumsum(cnt)[:-1]]))); 
        ext=np.stack([np.maximum.reduceat(np.abs(s.L[:,k]),np.concatenate([[0],np.cumsum(cnt)[:-1]])) for k in range(3)],-1); s.thin=ext.argmin(1); s.tm=ext.min(1); r=np.random.default_rng(8); s.H=H
        # when does each digit get hit, and where
        t_=np.linspace(0,1.2,2400); mz=np.array([moonz(t,H) for t in t_]); s.rel=np.zeros(n); s.hit=[]
        for d in range(4):
            q=s.v[(s.dig[s.vi]==d)]; top=q[q[:,2]>H-.02]; sz=MR-np.sqrt(MR**2-top[:,0]**2); i=sz.argmin(); need=H+MR-sz[i]; t0=float(t_[np.argmax(mz<=need+1e-4)]) if d in(0,3) else 0.004*d; cp=np.array([top[i,0],0,H]); s.hit.append((t0,cp)); m=s.dig==d; dist=np.linalg.norm(s.c[m]-cp,axis=1); s.rel[m]=t0+.012+dist/6.5+r.uniform(0,.05,m.sum())
        s.t0=[h[0] for h in s.hit]; dt=1/s.HZ; N=int(s.TM*s.HZ); p=s.c.copy(); v=np.zeros((n,3)); w=np.zeros((n,3)); q=np.tile([1.,0,0,0],(n,1)); s.p=np.zeros((N+1,n,3),np.float32); s.q=np.zeros((N+1,n,4),np.float32); s.p[0]=p; s.q[0]=q; small=np.clip(.10/s.r,.5,2.2); done=np.zeros(n,bool)
        for k in range(N):
            t=k*dt; mzc=moonz(t,H); vz=(moonz(t+dt,H)-mzc)/dt; new=(~done)&(t>=s.rel)
            if new.any():
                m=new.sum(); cx=np.array([s.hit[d][1][0] for d in s.dig[new]]); gx=np.array([CXS[d] for d in s.dig[new]]); dx=(p[new,0]-gx)*1.2+.55*np.sign(gx)*(np.abs(gx)>1); up=np.clip(p[new,2]/H,0,1); sy=np.where(p[new,1]+r.normal(0,.10,m)<0,-1.,1.)
                v[new]=np.stack([dx*r.gamma(3,.55,m)+r.normal(0,.35,m),sy*r.gamma(2.4,.70,m)*(.55+.8*up),r.normal(.35,.95,m)+.9*up*r.random(m)],-1)*small[new][:,None]**.6; fl_=r.random(m)<.13; v[new]+=np.stack([r.normal(0,.9,m),-r.uniform(.8,4.2,m)*(r.random(m)<.75),r.uniform(1.2,3.6,m)*(.35+.65*up)],-1)*fl_[:,None]; w[new]=r.normal(0,5.5,(m,3))*small[new][:,None]**.5; done|=new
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
        s.sc=s_; J=_js.load(open(P('geo','gl_digits.json'))); H=s.H=J['H']; TH=J['TH']; s.gm=glass(k=.05,milk=.085); gs_=glass('GlassS','#f6faff',milk=.07); s.D=[]; s.core=[]
        gold,g=mat('GoldCore'); e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=(1.,.56,.09,1); g.l(g.val('POW',0.),e.inputs[1]); g.out(e.outputs[0]); s.gold=gold
        def crv(rs,ext,bev,m):
            c=bpy.data.curves.new('d','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4; c.offset=-bev
            for r in rs: sp=c.splines.new('POLY'); sp.points.add(len(r)-1); sp.points.foreach_set('co',np.array([(p[0],p[1],0,1) for p in r],np.float32).ravel()); sp.use_cyclic_u=True
            c.materials.append(m); o=link(bpy.data.objects.new('d',c)); o.rotation_euler=(R_(90),0,0); return o
        for i in range(4): s.D.append([crv(r,TH/2-.032,.032,s.gm) for r in J['digits'][i]]); s.core.append([crv(r,.045,.02,gold) for r in J['cores'][i]])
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
            y=r.uniform(34,58); x=r.normal(0,15); z=abs(r.normal(0,.55))+.05+(2.6*r.rand()**2 if r.rand()<.22 else 0); w=.05+.05*r.rand(); k=np.array((1.,.60,.26) if r.rand()<.80 else (1.,.86,.66))*r.gamma(1.4,2.2); n=len(V); V+= [(x-w,y,z-w),(x+w,y,z-w),(x+w,y,z+w),(x-w,y,z+w)]; F_.append([n,n+1,n+2,n+3]); K+= [k]*4
        em,g=mat('City'); a=g.n('ShaderNodeAttribute',attribute_name='col'); e=g.n('ShaderNodeEmission'); g.l(a.outputs['Vector'],e.inputs[0]); e.inputs[1].default_value=1.5; g.out(e.outputs[0]); s.city=mesh_obj('city',np.array(V),F_,[em],smooth=False,attrs=dict(col=('FLOAT_VECTOR',np.array(K))))
        # golden fireworks (winning frame only)
        V=[];F_=[];K=[]; nv=0
        for (x,z,R,q) in((-6.4,6.6,4.2,1.),(6.6,7.2,4.6,1.),(-9.6,2.9,2.6,.8),(9.4,3.2,2.9,.8),(0.,10.6,4.4,.7)):
            u=r.normal(size=(170,3)); u/=np.linalg.norm(u,axis=1)[:,None]
            for d in u*r.uniform(.72,1.,(170,1)):
                a=np.linspace(.22,1.,8)[:,None]; pth=np.array([x,26.,z])+d*R*a+np.array([0,0,-.18*R])*a**2; vv,ff=tube(pth,.010+.030*np.linspace(0,1,8),5); V.append(vv); F_.append(ff+nv); nv+=len(vv); K.append(np.repeat((np.array([1.,.40,.06])[None]*(np.linspace(.15,1,8)[:,None]**1.6*2.6)+np.array([1.,.72,.35])[None]*np.linspace(0,1,8)[:,None]**9*3.)*q,5,0))
        s.fire=mesh_obj('fire',np.concatenate(V),np.concatenate(F_),[em],attrs=dict(col=('FLOAT_VECTOR',np.concatenate(K))))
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
        w=s.sc.world.node_tree; bg=w.nodes['Background']; tc=w.nodes.new('ShaderNodeTexCoord'); se=w.nodes.new('ShaderNodeSeparateXYZ'); w.links.new(tc.outputs['Generated'],se.inputs[0]); rp=w.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0.; e[0].color=(.030,.022,.018,1); e[1].position=.30; e[1].color=(.0015,.002,.0045,1); x=e.new(.07); x.color=(.010,.0095,.012,1); w.links.new(se.outputs[2],rp.inputs[0]); w.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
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
        broken=[T>s.S.t0[i]+.006 for i in range(4)]
        for i in range(4):
            for o in s.D[i]: o.hide_render=broken[i]
            for o in s.core[i]: o.hide_render=not hit
        setv(s.gold,POW=1.7 if hit else 0.); s.fire.hide_render=not hit
        if any(broken): s.sh.hide_render=False; set_co(s.sh,s.S.at(T,np.array(broken,float)[s.S.dig])); s.sh.data.attributes['loose'].data.foreach_set('value',np.clip((T-s.S.rel)/.035,0,1)[s.S.vi].astype(np.float32))
        else: s.sh.hide_render=True
        for l in s.gp: l.data.energy=34. if hit else 0.
        s.gu.data.energy=75. if hit else 0.; s.gf.data.energy=900. if hit else 0.; s.sun.data.energy=1500. if hit else 4200.; s.boxL.data.energy=70. if hit else 150.; s.boxR.data.energy=70. if hit else 170.
        g_=9.8; w=s.pw; t=np.maximum(0,T-w['t']); q=w['p']+w['v']*((1-np.exp(-1.5*t))/1.5)[:,None]; q[:,2]-=.5*g_*t*t*.55; q[:,2]=np.maximum(q[:,2],.004); d=q-np.array([0,0,z]); L=np.linalg.norm(d,axis=1); k=L<MR+.01; q[k]=np.array([0,0,z])+d[k]/L[k][:,None]*(MR+.01); q[:,2]=np.maximum(q[:,2],.004); on=((T>w['t'])&(T>0)).astype(float); a=t*18; tr=w['q'].copy(); ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]; tr=np.stack([tr[...,0]*ca-tr[...,2]*sa,tr[...,1],tr[...,0]*sa+tr[...,2]*ca],-1); set_co(s.powd,(q[:,None]+tr*(w['r']*on)[:,None,None]).reshape(-1,3)); s.powd.hide_render=T<=0
        w=s.du; t=np.maximum(0,T-w['t']); r0=np.hypot(w['x'],w['y']); z0=z+0*r0; 
        zz=np.array([moonz(x,H) for x in w['t']])-np.sqrt(MR**2-r0**2)-.01; q=np.stack([w['x'],w['y'],zz],-1)+w['v']*t[:,None]; q[:,2]-=.5*g_*t*t*.8; q[:,2]=np.maximum(q[:,2],.004); on=((T>w['t'])&(T>0)).astype(float); set_co(s.dust,(q[:,None]+w['q']*(w['r']*on)[:,None,None]).reshape(-1,3)); s.dust.hide_render=T<=0
        te=(-.90+math.sqrt(.81+5.*H))/2.5; j=(.010*min(1,T/.05)+(.075*math.exp(-6*(T-te)) if T>te else 0)) if T>0 else 0; u=min(1,f/OKF); d=12.6-.75*ez(u)-.35*ez(max(0,T-.1)/1.4); tz=1.14+.10*ez(T/1.2)
        s.cam.location=(.16*math.sin(f*.017)+j*math.sin(f*2.9),-d,.62+j*math.cos(f*3.7)); aim(s.cam,(j*.4*math.sin(f*3.3),0,tz+j*.5*math.sin(f*4.1)),R_(j*6*math.sin(f*2.3))); s.cam.data.dof.focus_distance=d-.15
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
