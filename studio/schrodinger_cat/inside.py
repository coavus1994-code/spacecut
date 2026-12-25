# every shot inside the box. Passes: m full scene | b set without the moving things | A "alive" things alone | B "dead" things alone (rendered on transparent)
SIT=dict(loc=(-.02,-.16,.215),bob=-.215,feet=((-.20,-.40,.33),(.20,-.40,.33)),frot=((-72,0,-12),(-72,0,12)),hands=((-.40,-.24,.42),(.40,-.24,.42)),tail=[(0,.25,.32),(.20,.42,.26),(.52,.36,.25),(.74,.12,.24),(.70,-.16,.26)])
SF,SG=.86,.86
def sitting(t,**k):
    P=dict(SIT); w=.05*math.sin(t*2.1); P['tail']=[(0,.25,.32),(.20,.42,.26),(.52,.36+w,.25),(.74,.12+w*2,.24+abs(w)),(.70+w,-.16+w*3,.26+abs(w)*2.4)]; P['bob']=-.215+.008*math.sin(t*2.6); P.update(k); return P
def tau(f):
    g=f-250; r=[.10 if k<17 else .10+.52*min(1,(k-17)/20.) for k in range(max(0,int(g)))]; return sum(r)/30.
def shard_mat():
    m,g=mat('ShardGlass'); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; gl=g.n('ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value=.05; tr=g.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=hx('#c4ffd6'); mx=g.n('ShaderNodeMixShader'); g.l(g.mr(lw.outputs[1],0,1,.18,.80),mx.inputs[0]); g.l(tr.outputs[0],mx.inputs[1]); g.l(gl.outputs[0],mx.inputs[2]); em=g.n('ShaderNodeEmission'); em.inputs[0].default_value=hx('#c9ffd9'); em.inputs[1].default_value=.16; a=g.n('ShaderNodeAddShader'); g.l(mx.outputs[0],a.inputs[0]); g.l(em.outputs[0],a.inputs[1]); g.out(a.outputs[0]); return m
class Smash:
    """glass pieces, liquid and green gas"""
    def __init__(s,M,gas=True):
        D=np.load(P('geo/smash.npz')); s.ps,s.qs=D['ps'],D['qs']; g=shard_mat(); s.sh=[]
        for i in range(int(D['n'])): o=mesh_obj('shard',D[f'v{i}'],[list(map(int,q)) for q in D[f'f{i}']],[g],smooth=False); o.rotation_mode='QUATERNION'; s.sh.append(o)
        s.L=[np.load(P('geo/liq0.npz')),np.load(P('geo/liq1.npz'))]; m,gg=mat('Splash'); b=gg.bsdf(hx('#4dff66'),.06,Coat_Weight=1.); b.inputs['Emission Color'].default_value=hx('#39ff55'); b.inputs['Emission Strength'].default_value=.55; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.02,.06,.02); gg.out(b); s.lm=m; s.lo=None; s.vol=None; s.gas=gas; s.gl=point('SplashL',(-.02,.1,2.35),0,(.35,1,.4),.2)
    def hide(s):
        for o in s.sh: o.hide_render=True
        if s.lo: s.lo.hide_render=True
        if s.vol: s.vol.hide_render=True
        s.gl.data.energy=0
    def set(s,t,key,glow=1.):
        i=min(int(t*600),len(s.ps)-2); a=t*600-i; p=s.ps[i]*(1-a)+s.ps[i+1]*a
        for k,o in enumerate(s.sh): o.hide_render=False; o.location=p[k]; q=s.qs[i][k]; o.rotation_quaternion=(q[3],q[0],q[1],q[2])
        D=s.L[0] if f'v{key}' in s.L[0] else s.L[1]; v=D[f'v{key}'].astype(np.float32)/8000; f=D[f'f{key}'].astype(np.int32)
        if s.lo: me=s.lo.data; bpy.data.objects.remove(s.lo); bpy.data.meshes.remove(me)
        s.lo=mesh_obj('splash',v,f,[s.lm]); s.gl.data.energy=16*glow
    def fog(s,k,dens=14.):
        """k = gas frame 0..65"""
        if s.vol: vd=s.vol.data; bpy.data.objects.remove(s.vol); bpy.data.volumes.remove(vd); s.vol=None
        if k<0 or k>65: return
        import openvdb
        D=np.load(P('geo/gas.npz')) if not hasattr(s,'gd') else None
        if D is not None: s.gd=D['d']; s.glo=D['lo']; s.gh_=float(D['h'])
        p=P('geo',f'gas_{k:02d}.vdb')
        if not os.path.exists(p):
            a=s.gd[k].astype(np.float32)/255; g=openvdb.FloatGrid(); g.copyFromArray(a,tolerance=.004); g.name='density'; g.transform=openvdb.createLinearTransform(voxelSize=s.gh_); openvdb.write(p+'.tmp.vdb',grids=[g]); os.replace(p+'.tmp.vdb',p)
        v=bpy.data.volumes.new('gas'); v.filepath=p; s.vol=link(bpy.data.objects.new('gas',v)); s.vol.location=tuple(float(x) for x in s.glo)
        if not hasattr(s,'vm'):
            m,g=mat('Gas'); q=g.n('ShaderNodeVolumePrincipled'); q.inputs['Color'].default_value=hx('#c8ffc4'); q.inputs['Density'].default_value=dens; q.inputs['Anisotropy'].default_value=.25; q.inputs['Emission Color'].default_value=hx('#4dff6a'); q.inputs['Emission Strength'].default_value=.0
            at=g.n('ShaderNodeAttribute',attribute_name='density'); g.l(g.m('MULTIPLY',at.outputs['Fac'],.75),q.inputs['Emission Strength']); o=g.n('ShaderNodeOutputMaterial'); g.l(q.outputs[0],o.inputs['Volume']); s.vm=m
        v.materials.append(s.vm)
def tolocal(p,loc,rot,sc):
    R=Euler([math.radians(a) for a in rot]).to_matrix(); return tuple((R.transposed()@(Vector(p)-Vector(loc)))/sc)
class Inside:
    def __init__(s,what='m'):
        s.what=what; s.G=interior(); s.M=dressing(Machine()); s.cat=Cosmo('Ghost',ghost=True) if what=='B' else Cosmo('Cat'); s.lit=light_rig(); s.E0=[l.data.energy for l in s.lit]; s.cam=camera((0,-9,3),(0,0,2.7),50,3.2,9); s.sm=Smash(s.M); s.sm.hide(); s.bm=[]
        for p,dr in (((-1.7,-.5,2.3),(1,-.10,-.42)),((1.7,-.5,3.0),(-1,-.1,-.5)),((1.7,-.5,4.3),(-1,.05,-.45)),((-1.7,-.5,3.6),(1,.0,-.4))): s.bm.append(beam('bm',p,dr,3.6,.09,.34,hx('#bfe4ff'),.13))
        s.cL=[point('cG',(0,0,0),0,GOLDC,.25),point('cC',(0,0,0),0,CYANC,.25)]; M=s.M
        s.act=[o for o in all_children(M.nuc)]+[o for n in M.needles for o in all_children(n)]+all_children(M.ham)+all_children(M.flask)
        if what in 'AB': s.piv=empty('LP'); s.ol=ghost_lights(s.piv,.8)
        s.alpha=[M.nb[i] for i in (0,1,2,3)]
    # -------- cameras
    def cam3(s,f):
        ks=[(135,((0,-9.5,2.95),(0,.3,2.80),46.)),(159,((0,-8.8,2.95),(0,.3,2.85),46.)),(177,((-.95,-3.5,4.80),(-.60,.45,4.50),50.)),(209,((-.40,-3.15,4.72),(-.60,.45,4.55),50.)),(221,((-.52,-2.75,4.70),(-.60,.45,4.58),50.)),(225,((-.50,-2.95,4.68),(-.55,.45,4.52),50.)),(232,((.22,-3.35,3.72),(.50,.6,3.50),50.)),(240,((.26,-3.30,3.66),(.50,.6,3.46),50.)),(247,((.16,-3.55,2.92),(.10,.45,2.72),50.)),(256,((.08,-3.50,2.74),(.02,.38,2.54),50.)),(271,((.0,-4.75,1.95),(-.02,.05,1.70),50.)),(292,((.0,-5.2,1.80),(-.02,.0,1.72),50.)),(314,((.0,-5.5,1.80),(-.02,.0,1.76),50.))]
        a,b,c=[keys(f,[(k,v[i]) for k,v in ks],ez) for i in range(3)]; return a,b,c
    def cam5(s,f):
        ks=[(390,((-.75,-3.4,4.74),(-.60,.45,4.50),50.)),(428,((-.45,-3.2,4.70),(-.60,.45,4.52),50.)),(440,((.24,-3.4,3.70),(.50,.6,3.48),50.)),(460,((.28,-3.3,3.66),(.50,.6,3.46),50.)),(469,((.16,-3.8,2.95),(.12,.45,2.74),50.)),(484,((.12,-3.75,2.90),(.10,.45,2.70),50.)),(490,((.02,-3.4,2.62),(-.02,.40,2.44),50.)),(501,((.0,-3.4,2.60),(-.02,.40,2.42),50.)),(510,((.0,-5.6,1.60),(-.02,.0,1.50),50.)),(540,((.0,-6.4,1.62),(-.02,.0,1.50),50.))]
        a,b,c=[keys(f,[(k,v[i]) for k,v in ks],ez) for i in range(3)]; return a,b,c
    def cam6(s,f): return keys(f,[(540,(0,-6.4,1.62)),(556,(0,-7.4,1.60)),(592,(0,-7.15,1.60)),(676,(0,-7.15,1.60)),(708,(0,-6.55,1.60))]),keys(f,[(540,(-.02,0,1.50)),(556,(0,0,1.45)),(592,(0,0,1.54)),(676,(0,0,1.54)),(708,(0,0,1.50))]),50.
    def view(s,f): return s.cam3(f) if f<315 else ((0,-6.3,2.0),(0,.1,1.86),keys(f,[(325,50.),(344,53.)])) if f<390 else s.cam5(f) if f<540 else s.cam6(f)
    # -------- the living cat
    def cat3(s,f):
        t=f/30.; b=blink(f,[143,176,204])
        if f<222: return sitting(t,smile=.8,gaze=(.05*nz1(t),.28),head=(-10,3*nz1(t*.8,2),2*nz1(t,4)),lid=(b,b),ear=(.25*(math.sin(t*9)>.95),0))
        if f<250: return sitting(t,smile=.2,gaze=(keys(f,[(224,0),(230,.20),(242,.12)]),.36),head=(-13,keys(f,[(224,0),(230,-9)]),0),ear=(1,1),pup=keys(f,[(224,.74),(230,.5)]),iris=keys(f,[(224,1.02),(232,.80)]),mouth=.25 if f>236 else 0.,brow=(.5,.3) if f>238 else None)
        if f<325: u=bk((f-254)/12.); w=math.sin(f*1.7)*.02; return sitting(t,gaze=(0,.34),head=(-13,0,3*w*20),ear=(-.6,-.6),pup=.42,iris=.60,mouth=1. if f>255 else .5,brow=(1.,.8),hands=((-.40-.22*u,-.24-.10*u,.42+.56*u+w),(.40+.22*u,-.24-.10*u,.42+.56*u-w)),hrot=((-70*u,0,0),(70*u,0,0)),elbow=(.12,.12))
        g=f-325; y=ez(seg(g,0,5))*(1-ez(seg(g,12,16))); return sitting(t,head=(-14*y-3,3,0),mouth=round(y*4)/4,lid=(y,y),arc=-.5*(1-seg(g,13,14))+.0,ear=(-.4*y,-.4*y),smile=.3+.7*seg(g,14,17),gaze=(0,.05),hands=((-.40,-.24,.42),(.40-.16*y,-.24-.34*y,.42+.62*y)),hrot=((0,0,0),(-30*y,0,60*y)),elbow=(.10,.10+.25*y))
    def ghost3(s,f):
        """he notices he is a ghost: rises, looks at his paws, shrugs"""
        g=f-292; t=f/30.; up=bk(g/14.,1.2); lk=ez(seg(g,4,8))*(1-ez(seg(g,12,15))); sh=ez(seg(g,14,18)); return dict(loc=(-.02,-.16,.10+.50*up+.03*math.sin(t*4)),wt=t,head=(10*lk-3*sh,0,8*sh),gaze=(0,-.34*lk+.04),mouth=.5 if g<12 else .25,smile=1.,ear=(-.3+.5*sh,-.3+.5*sh),pup=.80,brow=(.8,.5) if g<13 else None,hands=((-.40-.18*sh,-.52*lk-.25*(1-lk),.80+.10*sh),(.40+.18*sh,-.52*lk-.25*(1-lk),.80+.10*sh)),hrot=((-60-30*sh,0,0),(60+30*sh,0,0)),elbow=(.2,.2))
    # -------- shot 6: two of him
    def s6(s,f):
        t=f/30.; g=f-540; C=Vector((0,-.10,1.45)); spl=ez(seg(g,5,17)); scr=ez(seg(g,33,37))*(1-seg(g,46,52)); j=.018*math.sin(f*3.3)*scr; fr=28<=g<34; turn=ez(seg(g,20,27)); up=bk((g-33)/6.)*seg(g,33,34); lift=ez(seg(g,2,14))
        if g<46:
            face=dict(gaze=(0,0),pup=keys(g,[(0,.74),(27,.78),(30,.42)]),iris=keys(g,[(27,1.02),(31,.62)]),mouth=1. if g>=34 else .25 if 6<g<20 else 0.,ear=(1,1) if g<33 else (-.7,-.7),brow=(1.,.8) if g>=28 else None,smile=.4,lid=(blink(g,[16]),)*2)
            o=[]
            for sx,gh in ((-1,0),(1,1)):
                x=.70*sx*spl; hz=.42+.75*scr*bk((g-33)/5.); base=dict(loc=(x+j*sx,-.16,.215*(1-lift)+.42*lift+.22*up*scr+.03*math.sin(t*3.1+sx)),scale=1-.10*lift,rot=(0,0,-sx*9*turn),head=(-2-5*scr,sx*-6*turn,-sx*36*turn),hands=((-.46-.12*scr,-.24,hz+.02*math.sin(f*2.1)*scr),(.46+.12*scr,-.24,hz-.02*math.sin(f*2.1)*scr)),hrot=((-80*scr,0,0),(80*scr,0,0)),feet=((-.16,-.16*(1-lift)-.03,.30*(1-lift)+.10),(.16,-.16*(1-lift)-.03,.30*(1-lift)+.10)),frot=((-60*(1-lift)+22*lift,0,0),(-60*(1-lift)+30*lift,0,0)),bob=-.215*(1-lift)+.02*0)
                base['gaze']=(sx*-.30*turn,0); o.append(dict(face,**{k:v for k,v in base.items()}))
            return o
        # chase: angle runs up and winds down onto a whole number of turns
        u=seg(g,46,134); ph=2*math.pi*2*chase(u); fun=u>.56; sp=u*(1-u)*4; settle=ez(seg(g,128,142)); r=.70+.16*ez(seg(g,46,58))-.12*settle; sc=.90-.10*ez(seg(g,46,58))+.12*settle; o=[]
        for i,sx in enumerate((-1,1)):
            fl=math.pi*(ez(seg(g,46,57)) if i else 0.)*(1-ez(seg(g,126,138)))   # the ghost dives head first, then rights himself
            a=ph+(math.pi if i else 0.); pos=C+Vector((-r*math.cos(a),0,r*math.sin(a))); be=ph+fl; B=Matrix.Rotation(be,3,'Y'); fz=-sx*-1*58*settle; side=1.
            if settle<=0:
                rr=r/sc; ar=lambda q,dy=0.: (rr*(1-math.cos(q)),dy,.95-rr*math.sin(q)); wv=math.sin(f*1.1+i*2)
                PP=dict(hands=((-.50,-.36,1.02+.10*wv),(.66,-.36,1.06-.10*wv)),elbow=(.2,.2),hrot=((20,0,0),(-20,0,0)),feet=((-.15+.10,.05+.08*wv,.16),(.15+.10,.05-.08*wv,.16)),frot=((40+20*wv,0,0),(40-20*wv,0,0)),tail=[(0,.25,.32),(.06,.36,.12),ar(.82,.36),ar(1.12,.30),ar(1.44,.22)],head=(-6,6,24),gaze=(.22,.16),wisp=[(0,0,.50),(.02,.02,.24),ar(.74,.08),ar(1.06,.12),ar(1.40,.14)]); q=0.
                # first a real chase (one runs scared, one enjoys it), then both of them are having fun
                PP.update(dict(mouth=.75,smile=1.,lid=(1.,1.),arc=1.,ear=(.3,.3)) if fun else dict(mouth=1.,smile=0.,ear=(-.8,-.8),pup=.42,iris=.64,brow=(1.,.7),gaze=(-.25,-.10)) if i==0 else dict(mouth=.75,smile=1.,ear=(.4,.4),pup=.84))
            else:
                q=ez(seg(g,146,168)); inn=1 if sx<0 else 0; tgt=(sx*.035-sx*.10*0,-.34,1.60+.03*math.sin(t*2)); rest=(sx*.42,-.42,1.42); hw=tuple(p+(w-p)*q for p,w in zip(rest,tgt)); PP=dict(smile=1.,mouth=.25 if g<150 else 0.,head=(-3,0,-sx*8),gaze=(-sx*.12,.02),ear=(.4,.4),pup=.84,lid=(blink(g,[144,158]),)*2)
            loc=pos-B@Vector((0,0,.95*sc)); loc.z+=.03*math.sin(t*2.6+i)*settle; rot=(0,math.degrees(be)%360 if settle<=0 else math.degrees(fl),-sx*48*settle); 
            K=dict(loc=tuple(loc),rot=rot,scale=sc)
            if settle>0:
                h=tolocal(hw,loc,rot,sc); other=((-.46 if sx<0 else .46),-.16,.46); hs=(other,h) if sx<0 else (h,other); PP['hands']=hs; PP['hrot']=((0,0,0),(-80*q,0,0)) if sx<0 else ((80*q,0,0),(0,0,0)); PP['elbow']=(.1,.1); PP['feet']=((-.14,.02,.10),(.14,.06,.12)); PP['frot']=((25,0,0),(32,0,0))
            o.append(dict(PP,**K))
        return o
    # -------- everything for one frame
    def setup(s,f):
        t=f/30.; M=s.M; w=s.what; c,L,ln=s.view(f); foc=(Vector(L)-Vector(c)).length-(.45 if (262<f<390 or f>=505) else 0); cam_set(s.cam,c,L,ln,3.2 if f<540 else 5.6,foc); s.sm.hide(); s.sm.fog(-1); hide=False
        for o in s.cL: o.data.energy=0
        for o in all_children(M.root): o.hide_render=False
        for h,k in zip(M.hands,(1/12.,1.)): h.rotation_euler=(0,-2*math.pi*k*-1*ez(seg(f,138,214)) if f<390 else 0,0)
        if f<390:
            chain=f<325; dec=f>=222 and chain; buzz=ez(seg(f,188,221))*(f<222) if chain else 0.; nd=(bk((f-226)/8.,2.6)+.02*nz1(t*31)) if (chain and f>=226) else .02*nz1(t*8)+.10*buzz*abs(nz1(t*25)); lamp=(1. if (f-229)%6<4 else .35) if (chain and f>=229) else 0.; ham=1. if (not chain or f<243) else 1-ein((f-243)/7.,2.4) if f<250 else .02*math.exp(-(f-250)/5.)
            M.set(t=t,needle=nd,ham=ham,flask=(not chain or f<250),lamp=lamp,buzz=buzz,bulb=1.-.35*(224<=f<228)); [setattr(l.data,'energy',e) for l,e in zip(s.lit,s.E0)]
            for b,m in s.bm: b.hide_render=False
            M.nL.data.energy=6.*(1+1.5*buzz)+(90*math.exp(-(f-222)/2.4) if dec else 0.); sc=1+.55*math.exp(-(f-222)/2.)*math.cos((f-222)*.9) if dec else 1+.05*buzz*nz1(t*40); M.nuc.scale=(sc,)*3
            if dec:   # four balls leave together and fly into the detector
                u=seg(f,222,227); A0=Vector((0,0,0)); T=Vector((.53,.06,-.02)); 
                for k,b in enumerate(s.alpha): off=Vector(((k%2-.5)*.05,(k//2-.5)*.05,(k%2-.5)*.04)); p=A0.lerp(T,u)+Vector((0,0,.10*math.sin(u*math.pi)))+off; b.location=p; b.hide_render=f>=227
            if chain and f>=250:
                s.sm.set(tau(f),f,glow=math.exp(-(f-250)/22.)); 
                if f>=251 and s.what in 'm': s.sm.fog(f-251)
                M.fl.data.energy=0
            P=s.cat3(f); hide=chain and f>=288
            if w=='B': P=s.ghost3(f); hide=f<292 or f>=315
        elif f<540:
            deadv=w=='B'; M.set(t=t*.8,needle=(1.+.02*nz1(t*31)) if deadv else .02*nz1(t*8),ham=0. if deadv else 1.,flask=not deadv,lamp=0.,bulb=.10*(1+.5*nz1(t*13)),buzz=.2); M.nuc.scale=(1,1,1); [setattr(l.data,'energy',e*k) for l,e,k in zip(s.lit,s.E0,(.10,.35,.30,.5))]; M.nL.data.energy=2.; M.fl.data.energy=.6 if w!='b' else 0.
            for b,m in s.bm: b.hide_render=True
            if deadv:
                sp=1+.55*ez(seg(f,390,420))+.10*math.sin(t*2)
                for b in M.nb: b.location=Vector(b.location)*sp
                for b in s.alpha: b.hide_render=True
                k=int((f-390)*.12)%22; k=k if k<12 else 22-k; k=min(11,k); (s.sm.set(.030+.0022*k,1000+k,glow=0.) if 487<=f<503 else None)
            hide=(w=='B' and f<507)
            P=sitting(t,smile=.5,gaze=(0,.05),lid=(blink(f,[520]),)*2,ear=(.3,.3)) if w!='B' else dict(loc=(-.02,-.16,.30+.03*math.sin(t*3)),wt=t,smile=1.,mouth=.25,gaze=(0,.05),hands=((-.50,-.25,.78),(.50,-.25,.78)),hrot=((-50,0,0),(50,0,0)),pup=.8)
            z=L[2]; on=1.; s.cL[0].location=(L[0]-.75,-.55,z+.15); s.cL[1].location=(L[0]+.75,-.55,z-.05); s.cL[0].data.energy=26*on; s.cL[1].data.energy=26*on
        else:
            P=s.s6(f)[1 if w=='B' else 0]; [setattr(l.data,'energy',e*k) for l,e,k in zip(s.lit,s.E0,(.10,.35,.30,.5))]; M.set(t=t*.8,bulb=.10,flask=True); 
            for b,m in s.bm: b.hide_render=True
            s.cL[0].location=(-1.2,-.7,1.6); s.cL[1].location=(1.2,-.7,1.5); s.cL[0].data.energy=26; s.cL[1].data.energy=26
        if w=='B': P=dict(P,wt=t)
        else: P={k:v for k,v in P.items() if k not in('wisp','wt')}
        s.cat.pose(**P); return hide,(c,L)
    def visible(s,f,hide):
        w=s.what; cat=all_children(s.cat.root)
        for o in cat: o.hide_render=bool(hide) or w=='b'
        if not hide and w!='b':
            s.cat.head.refresh()
            if s.cat.ghost: [setattr(o,'hide_render',True) for o in s.cat.leg+[k for q in s.cat.foot for k in q.children]]
        if w=='b': [setattr(o,'hide_render',True) for o in s.act]
        if w in 'AB':
            keep=set(cat)|set(s.ol)|set(s.cat.lamp)|({s.sm.lo}|set(s.sm.sh) if (w=='B' and 487<=f<503) else set())|(set(s.act) if 390<=f<(505 if w=='B' else 540) else set()); needle=set(all_children(s.M.needles[1]))
            for o in bpy.context.scene.objects:
                if o not in keep and o.type not in('EMPTY','CAMERA'): o.hide_render=True
            for o in needle: o.hide_render=True
            if f<325:   # the ghost is drawn alone over the full picture
                for o in s.act: o.hide_render=True
            bpy.context.view_layer.update(); s.piv.location=s.cat.helm.matrix_world.translation if (f<325 or f>=505) else Vector(s.view(f)[1])
            for l in s.ol: l.hide_render=False
def inside_job(frames,what='m',pct=22,spp=12,out='pv',sheet_=None,cols=8,redo=False,mb=None,cyc=None):
    s=new_scene(pct=pct,spp=spp,world=(.004,.005,.009)); [setattr(s.cycles,a,v) for a,v in (cyc or {}).items()]; I=Inside(what); D=P('fr',out,'i'+dict(m='m',b='bg',A='alive',B='dead')[what]); os.makedirs(D,exist_ok=True); L=[]; (png if what in 'AB' else jpg)(s); ext='png' if what in 'AB' else 'jpg'; s.cycles.volume_step_rate=1.; s.cycles.volume_max_steps=256
    for f0 in frames_of(frames):
      t=time.time(); did=0
      for f,suf,k in subs(f0,mb,spp):
        p=os.path.join(D,f'{f0:04d}{suf}.{ext}'); L.append(p)
        if os.path.exists(p) and not redo: continue
        s.cycles.samples=k; hide,_=I.setup(f); I.visible(f,hide)
        if what=='B' and hide and not 390<=f<540: continue
        tmp=os.path.join(D,f'tmp.{ext}'); s.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,p); did+=1
      if did: beat('i'+what,f0,round(time.time()-t,2))
    if sheet_: sheet([p for p in L if os.path.exists(p)],P('prev',sheet_+'.jpg'),cols)
