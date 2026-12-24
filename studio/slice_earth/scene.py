# The Space Cut - "Slicing the Earth": scene, materials, props (works in bpy module and in Blender UI)
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix, Euler
BASE=globals().get('SLICE_BASE') or os.environ.get('SLICE_BASE') or r"C:\PATH\TO\slice"
P=lambda *a: os.path.join(BASE,*a)
def hx(h,a=1.0):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)
class G:
    """tiny node-graph helper"""
    def __init__(s,nt): s.nt=nt; s.nt.nodes.clear(); s.x=0
    def n(s,t,**k):
        nd=s.nt.nodes.new(t); s.x+=1; nd.location=(s.x*30%2400,-(s.x//80)*300)
        for a,b in k.items(): setattr(nd,a,b)
        return nd
    def l(s,a,b): s.nt.links.new(a,b)
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.l(v,sock)
        else: sock.default_value=v
    def m(s,op,a,b=None,c=None,clamp=False):
        nd=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if v is not None: s.put(nd.inputs[i],v)
        return nd.outputs[0]
    def vm(s,op,a,b=None,scale=None):
        nd=s.n('ShaderNodeVectorMath',operation=op); s.put(nd.inputs[0],a)
        if b is not None: s.put(nd.inputs[1],b)
        if scale is not None: s.put(nd.inputs[3],scale)
        return nd.outputs[1] if op in('DOT_PRODUCT','LENGTH') else nd.outputs[0]
    def val(s,name,v):
        nd=s.n('ShaderNodeValue'); nd.name=name; nd.outputs[0].default_value=v; return nd.outputs[0]
    def vec(s,name,v):
        nd=s.n('ShaderNodeCombineXYZ'); nd.name=name
        for i in range(3): nd.inputs[i].default_value=v[i]
        return nd.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        nd=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(nd.inputs[0],f); s.put(nd.inputs[6],a); s.put(nd.inputs[7],b); return nd.outputs[2]
    def ramp(s,f,stops,interp='LINEAR'):
        nd=s.n('ShaderNodeValToRGB'); r=nd.color_ramp; r.interpolation=interp
        while len(r.elements)>1: r.elements.remove(r.elements[-1])
        r.elements[0].position=stops[0][0]; r.elements[0].color=stops[0][1]
        for p,c in stops[1:]: e=r.elements.new(p); e.color=c
        s.put(nd.inputs[0],f); return nd.outputs[0]
    def noise(s,v,scale,detail=4,rough=.55,dist=0):
        nd=s.n('ShaderNodeTexNoise'); s.put(nd.inputs['Vector'],v); nd.inputs['Scale'].default_value=scale; nd.inputs['Detail'].default_value=detail; nd.inputs['Roughness'].default_value=rough; nd.inputs['Distortion'].default_value=dist; return nd.outputs[0]
    def mr(s,v,a,b,c=0.,d=1.,smooth=False):
        nd=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); s.put(nd.inputs[0],v)
        for i,x in enumerate((a,b,c,d)): s.put(nd.inputs[i+1],x)
        return nd.outputs[0]
def img(name,noncolor=False):
    im=bpy.data.images.load(P('tex',name),check_existing=True)
    if noncolor: im.colorspace_settings.name='Non-Color'
    return im
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,G(m.node_tree)
# ------------------------------------------------------------------ Earth
def earth_material(M,name='Earth',grain=False):
    m,g=mat(name)
    at=g.n('ShaderNodeAttribute',attribute_name='rest'); p=at.outputs['Vector']
    sk=g.n('ShaderNodeAttribute',attribute_name='skin').outputs['Fac']
    r0=g.vm('LENGTH',p)
    cx=g.n('ShaderNodeCombineXYZ')
    for i in range(3): g.l(g.vm('DOT_PRODUCT',p,tuple(M[i])),cx.inputs[i])
    # Blender's equirect lookup is seen from inside: flip y
    fl=g.vm('MULTIPLY',cx.outputs[0],(1,-1,1))
    def tex(n,nc): 
        t=g.n('ShaderNodeTexEnvironment'); t.image=img(n,nc); g.l(fl,t.inputs[0]); return t.outputs[0]
    col=tex('earth.png',False); cl=tex('cloud.png',True); wa=tex('water.png',True); bu=tex('bump.png',True)
    # ---- skin
    cl2=g.m('MULTIPLY',cl,1.0)
    scol=g.mix(cl2,col,hx('#ffffff')); srough=g.mr(wa,0,1,.62,.13); srough=g.m('MAXIMUM',srough,g.m('MULTIPLY',cl,.6))
    # ---- flesh
    n1=g.noise(p,3.2,3,.5); n2=g.noise(p,14,4,.6)
    r=g.m('ADD',r0,g.m('MULTIPLY',g.m('SUBTRACT',n1,.5),.055)); r=g.m('ADD',r,g.m('MULTIPLY',g.m('SUBTRACT',n2,.5),.012))
    C=hx
    base=g.ramp(r,[(0,C('#fff2b0')),(.235,C('#ffe680')),(.255,C('#ffc018')),(.40,C('#ff9a08')),(.505,C('#ff7600')),(.53,C('#e83000')),(.70,C('#cc1a02')),(.84,C('#960c02')),(.885,C('#620802')),(.90,C('#4a1a0c')),(.915,C('#6e3a1c')),(.94,C('#96592c')),(.965,C('#7a4522')),(.985,C('#a8703a')),(1,C('#8a5a2c'))])
    # mantle fibres / veins (like fruit flesh, radial)
    dirn=g.vm('NORMALIZE',p); fib=g.noise(g.vm('ADD',g.vm('SCALE',dirn,scale=9.0),g.vm('SCALE',p,scale=1.6)),1.6,4,.6)
    veins=g.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); g.l(g.vm('ADD',g.vm('SCALE',p,scale=5.5),g.vm('SCALE',dirn,scale=2.5)),veins.inputs['Vector']); veins.inputs['Scale'].default_value=1.0
    vn=g.mr(g.m('ADD',veins.outputs[0],g.m('MULTIPLY',n2,.05)),.018,.06,1,0,True)
    mantle=g.m('MULTIPLY',g.mr(r,.50,.56,0,1,True),g.mr(r,.86,.895,1,0,True))
    base=g.mix(g.m('MULTIPLY',mantle,g.mr(fib,.45,.75,0,.55)),base,C('#ff7a22'))
    base=g.mix(g.m('MULTIPLY',mantle,g.mr(fib,.46,.25,0,.55)),base,C('#8c1206'))
    # crust strata + pebbles
    crust=g.mr(r,.893,.903,0,1,True)
    st=g.noise(g.m('MULTIPLY',r,1.0),70,2,.5); base=g.mix(g.m('MULTIPLY',crust,g.mr(st,.4,.62,0,.6)),base,C('#c89058'))
    pb=g.n('ShaderNodeTexVoronoi'); g.l(p,pb.inputs['Vector']); pb.inputs['Scale'].default_value=34; base=g.mix(g.m('MULTIPLY',crust,g.mr(pb.outputs[0],.32,.16,0,.55)),base,C('#3a2010'))
    # top layer: ocean slab / green sod
    sea=g.m('MULTIPLY',g.m('GREATER_THAN',wa,.5),g.mr(r0,.952,.956)); base=g.mix(sea,base,g.ramp(r0,[(.952,C('#0a2f86')),(.99,C('#1e86e6')),(1.0,C('#7fd8ff'))]))
    sod=g.m('MULTIPLY',g.m('LESS_THAN',wa,.5),g.mr(g.m('ADD',r0,g.m('MULTIPLY',n2,.01)),.982,.986)); base=g.mix(sod,base,C('#4f9a2c'))
    # ---- emission of the hot parts
    GL=g.val('GLOW',1.0)
    em=g.ramp(r,[(0,(1,1,1,1)),(.235,(.9,.9,.9,1)),(.26,(.50,.50,.50,1)),(.48,(.34,.34,.34,1)),(.53,(.085,.085,.085,1)),(.86,(.03,.03,.03,1)),(.90,(0,0,0,1))])
    em=g.m('ADD',em,g.m('MULTIPLY',g.m('MULTIPLY',vn,mantle),.26))
    ecol=g.mix(g.m('MULTIPLY',vn,mantle),base,C('#ff7a10')); 
    es=g.m('MULTIPLY',g.m('MULTIPLY',em,GL),g.m('SUBTRACT',1.0,sk)); es=g.m('MULTIPLY',es,g.val('ESTR',3.6))
    # ---- glowing cut lines on the skin
    line=None
    for k in range(6):
        nv=g.vec(f'CN{k}',((1,0,0),(0,1,0),(0,0,1))[k%3]); u=g.vm('DOT_PRODUCT',p,nv); s=g.val(f'CS{k}',.2); o=g.val(f'CO{k}',0.); q=g.val(f'CQ{k}',-9.); I=g.val(f'CI{k}',0.); wd=g.val(f'CW{k}',.008)
        f=g.m('FRACT',g.m('DIVIDE',g.m('SUBTRACT',u,o),s)); d=g.m('MULTIPLY',g.m('MINIMUM',f,g.m('SUBTRACT',1.0,f)),s)
        L=g.m('MULTIPLY',g.mr(d,wd,g.m('MULTIPLY',wd,.35),0,1,True),g.m('LESS_THAN',u,q)); 
        L=g.m('MULTIPLY',L,I); line=L if line is None else g.m('MAXIMUM',line,L)
    line=g.m('MULTIPLY',line,sk)
    # ---- combine
    c=g.mix(sk,base,scol); rough=g.m('ADD',g.m('MULTIPLY',sk,srough),g.m('MULTIPLY',g.m('SUBTRACT',1.0,sk),g.mr(r,.88,.91,.34,.75)))
    c=g.mix(g.m('MINIMUM',line,1.0),c,C('#2a0a04'))
    b=g.n('ShaderNodeBsdfPrincipled'); g.l(c,b.inputs['Base Color']); g.l(rough,b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.12
    g.l(g.m('MULTIPLY',g.m('SUBTRACT',1.0,sk),.10),b.inputs['Coat Weight']); g.l(g.mr(sk,0,1,.18,.5),b.inputs['Specular IOR Level'])
    lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22
    rim=g.m('MULTIPLY',g.m('MULTIPLY',lw.outputs[1],sk),g.val('RIM',.40))
    ec=g.mix(sk,ecol,C('#5ab4ff')); ec=g.mix(g.m('MINIMUM',g.m('MULTIPLY',line,8.0),1.0),ec,C('#ffbe28'))
    ht=g.n('ShaderNodeAttribute',attribute_name='hot').outputs['Fac'] if grain else None
    if grain: ec=g.mix(ht,ec,C('#ffb428'))
    g.l(ec,b.inputs['Emission Color'])
    tot=g.m('ADD',g.m('ADD',es,rim),g.m('MULTIPLY',line,4.2))
    if grain: tot=g.m('ADD',tot,g.m('MULTIPLY',g.m('MULTIPLY',ht,ht),2.6))
    g.l(tot,b.inputs['Emission Strength'])
    if not grain:
        h=g.m('ADD',g.m('MULTIPLY',g.m('MULTIPLY',bu,sk),1.0),g.m('MULTIPLY',g.m('SUBTRACT',1.0,sk),g.m('ADD',g.m('MULTIPLY',n2,.35),g.m('MULTIPLY',g.m('MULTIPLY',crust,pb.outputs[0]),-.35))))
        bn=g.n('ShaderNodeBump'); bn.inputs['Strength'].default_value=.55; bn.inputs['Distance'].default_value=.03; g.l(h,bn.inputs['Height']); g.l(bn.outputs[0],b.inputs['Normal'])
        bv=g.n('ShaderNodeBevel',samples=4); bv.inputs[0].default_value=.012; g.l(bv.outputs[0],bn.inputs['Normal'])
    o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0]); m.cycles.emission_sampling='FRONT' if hasattr(m,'cycles') else None
    return m
def setv(m,**k):
    for a,b in k.items():
        nd=m.node_tree.nodes[a]
        if nd.bl_idname=='ShaderNodeValue': nd.outputs[0].default_value=float(b)
        else:
            for i in range(3): nd.inputs[i].default_value=float(b[i])
# ------------------------------------------------------------------ meshes
def mesh_obj(name,v,f,mats=(),smooth=True,attrs=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); f=np.asarray(f,np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); n=f.shape[1]
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,n,dtype=np.int32))
    me.update(calc_edges=True); 
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    for k,(typ,a) in (attrs or {}).items():
        at=me.attributes.new(k,typ,'POINT'); at.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',np.asarray(a,np.float32).ravel())
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def set_co(o,v):
    o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def rbox(name,size,loc,bev,seg,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=size; bpy.ops.object.transform_apply(location=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    for q in o.data.polygons: q.use_smooth=True
    o.data.materials.append(m); return o
def wood_material():
    m,g=mat('Wood'); tc=g.n('ShaderNodeTexCoord').outputs['Object']; s=g.n('ShaderNodeSeparateXYZ'); g.l(tc,s.inputs[0]); x,y,z=s.outputs
    # glued strips running along x
    wob=g.m('ADD',y,0); k=g.m('FLOOR',g.m('MULTIPLY',wob,3.6)); fr=g.m('FRACT',g.m('MULTIPLY',wob,3.6))
    wn=g.n('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); g.l(k,wn.inputs['W']); rnd=wn.outputs['Value']; rc=wn.outputs['Color']
    q=g.n('ShaderNodeCombineXYZ'); g.l(g.m('ADD',g.m('MULTIPLY',x,.55),g.m('MULTIPLY',rnd,37.0)),q.inputs[0]); g.l(g.m('MULTIPLY',y,5.5),q.inputs[1]); g.l(g.m('MULTIPLY',z,5.5),q.inputs[2])
    n=g.noise(q.outputs[0],1.5,3,.5,.6); rings=g.m('FRACT',g.m('MULTIPLY',n,9.0)); rg=g.ramp(rings,[(0,(0,0,0,1)),(.72,(.75,.75,.75,1)),(.93,(1,1,1,1)),(1,(0,0,0,1))])
    q2=g.n('ShaderNodeCombineXYZ'); g.l(g.m('MULTIPLY',x,2.2),q2.inputs[0]); g.l(g.m('MULTIPLY',y,85.0),q2.inputs[1]); g.l(g.m('MULTIPLY',z,85.0),q2.inputs[2]); fine=g.noise(q2.outputs[0],1.0,4,.65)
    c=g.mix(rg,hx('#c98a4b'),hx('#8d5226')); c=g.mix(g.mr(fine,.35,.7,0,.6),c,hx('#5e3216')); c=g.mix(g.m('MULTIPLY',rnd,.45),c,hx('#6b3a1a')); 
    seam=g.m('LESS_THAN',g.m('MINIMUM',fr,g.m('SUBTRACT',1.0,fr)),.012); c=g.mix(g.m('MULTIPLY',seam,.75),c,hx('#1f0e06'))
    # knife scars
    sc=g.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); mp=g.n('ShaderNodeMapping'); g.l(tc,mp.inputs[0]); mp.inputs['Scale'].default_value=(5,.7,1); mp.inputs['Rotation'].default_value=(0,0,.5); g.l(mp.outputs[0],sc.inputs['Vector']); sc.inputs['Scale'].default_value=1.4
    scar=g.mr(sc.outputs[0],0,.006,1,0); c=g.mix(g.m('MULTIPLY',scar,.45),c,hx('#e8b67c'))
    b=g.n('ShaderNodeBsdfPrincipled'); g.l(c,b.inputs['Base Color']); g.l(g.mr(fine,.3,.7,.32,.55),b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=.18; b.inputs['Coat Roughness'].default_value=.25
    bn=g.n('ShaderNodeBump'); bn.inputs['Strength'].default_value=.35; bn.inputs['Distance'].default_value=.01; g.l(g.m('SUBTRACT',g.m('SUBTRACT',g.m('MULTIPLY',fine,-.6),g.m('MULTIPLY',seam,1.5)),scar),bn.inputs['Height']); g.l(bn.outputs[0],b.inputs['Normal'])
    o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0]); return m
def simple(name,col,rough=.5,metal=0,coat=0,emit=0,alpha=None):
    m,g=mat(name); b=g.n('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=hx(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    b.inputs['Emission Color'].default_value=hx(col); b.inputs['Emission Strength'].default_value=emit
    o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0]); return m
def lava_material():
    m,g=mat('Lava'); h=g.n('ShaderNodeAttribute',attribute_name='hot').outputs['Fac']; b=g.n('ShaderNodeBsdfPrincipled'); g.l(g.ramp(h,[(0,hx('#1c0805')),(.35,hx('#6a1002')),(1,hx('#ff4a00'))]),b.inputs['Base Color']); g.l(g.ramp(h,[(0,hx('#300400')),(.4,hx('#c81c00')),(1,hx('#ff5200'))]),b.inputs['Emission Color']); g.l(g.mr(h,0,1,.05,1.15),b.inputs['Emission Strength']); b.inputs['Roughness'].default_value=.25; b.inputs['Coat Weight'].default_value=.4
    o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0]); return m
def steel_material():
    m,g=mat('Steel'); tc=g.n('ShaderNodeTexCoord').outputs['Object']; mp=g.n('ShaderNodeMapping'); g.l(tc,mp.inputs[0]); mp.inputs['Scale'].default_value=(2.0,1.0,160)
    n=g.noise(mp.outputs[0],1.5,3,.6); b=g.n('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=hx('#d9dde4'); g.l(g.mr(n,.3,.7,.13,.26),b.inputs['Roughness'])
    bn=g.n('ShaderNodeBump'); bn.inputs['Strength'].default_value=.08; bn.inputs['Distance'].default_value=.004; g.l(n,bn.inputs['Height']); g.l(bn.outputs[0],b.inputs['Normal']); b.inputs['Anisotropic'].default_value=.5; b.inputs['Emission Color'].default_value=hx('#9fb6e0'); b.inputs['Emission Strength'].default_value=.16
    o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0]); return m
_kn=None
def knife(name):
    """chef's knife. local frame: tip at +x, edge at -z, thickness along y. origin = middle of the blade edge. blade length 2.6"""
    global _kn
    if _kn is None:
        L=2.6; H=.62; N=60; xs=np.linspace(0,1,N); V=[];F=[]
        top=np.where(xs<.55,H,H-(H*.93)*((xs-.55)/.45).clip(0,1)**2.0); bot=.0+.10*(xs.clip(0,1))**4*0+np.where(xs>.35,.16*((xs-.35)/.65).clip(0,1)**2.3,0)
        prof=[(0,.0),(.16,.45),(.55,.85),(1.,1.)]  # (height fraction, half thickness fraction)
        T=.032
        for i,x in enumerate(xs):
            z0,z1=bot[i],max(top[i],bot[i]+.004)
            for s in (1,-1):
                for a,b in prof: V.append(((x-.5)*L, s*b*T*(1-.55*x)*(min(1,(z1-z0)/.2)), z0+(z1-z0)*a))
        K=len(prof)
        for i in range(N-1):
            a=i*2*K; b=a+2*K
            for j in range(K-1): F+= [(a+j,b+j,b+j+1,a+j+1),(a+K+j+1,b+K+j+1,b+K+j,a+K+j)]
            F.append((a+K-1,b+K-1,b+2*K-1,a+2*K-1))
        F.append(tuple(range(K))+(2*K-1,)); F=[f for f in F if len(f)==4]; 
        for j in range(K-1): F.append((j,j+1,K+j+1,K+j))
        bl=mesh_obj('blade',V,F,[steel_material()],True); bl.data.set_sharp_from_angle(angle=math.radians(12))
        blk=simple('Handle','#15161b',.35,0,.4); st=bpy.data.materials['Steel']
        x0=-L/2
        def box(sx,sy,sz,lx,ly,lz,be,m): 
            o=rbox('k',(sx,sy,sz),(lx,ly,lz),be,4,m); return o
        parts=[bl,box(.13,.125,.40,x0-.03,0,.42,.03,st),box(1.12,.14,.27,x0-.64,0,.46,.055,blk),box(.10,.15,.30,x0-1.22,0,.45,.04,st)]
        for i in (.28,.62,.96):
            bpy.ops.mesh.primitive_cylinder_add(radius=.036,depth=.152,location=(x0-i,0,.46),rotation=(math.pi/2,0,0)); c=bpy.context.object; c.data.materials.append(st); parts.append(c)
        dg=bpy.context.evaluated_depsgraph_get(); bpy.ops.object.select_all(action='DESELECT')
        for q in parts: q.select_set(True)
        bpy.context.view_layer.objects.active=bl; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; o.name=name; _kn=o.data; return o
    o=bpy.data.objects.new(name,_kn); bpy.context.scene.collection.objects.link(o); return o
def cosmo_objs():
    """puffy voxel figures from the pixel sprite (npz: per expression verts, faces, colour index)"""
    z=np.load(P('geo','cosmo.npz')); out={}; pal=z['pal']
    ms=[]
    for i,c in enumerate(pal):
        h='#%02x%02x%02x'%tuple(int(x) for x in c); ms.append(simple(f'cos{i}',h,.42,0,.35))
    for e in z['names']:
        o=mesh_obj('cosmo_'+str(e),z[f'{e}_v'],z[f'{e}_f'],ms,False); o.data.polygons.foreach_set('material_index',z[f'{e}_m']); out[str(e)]=o
    return out
# ------------------------------------------------------------------ stage
def reset(res=(1080,1920),pct=100,spp=48,gpu=True):
    global _kn; _kn=None
    for c in (bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.cameras,bpy.data.node_groups):
        for b in list(c):
            try: c.remove(b)
            except Exception: pass
    s=bpy.context.scene; s.render.engine='CYCLES'; s.render.fps=30; s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=pct
    c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=8; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4.0; c.sample_clamp_direct=0
    c.use_light_tree=True; s.render.use_persistent_data=True; s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.look='None'; s.view_settings.exposure=0
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    if gpu:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='HIP'; p.get_devices()
        for d in p.devices: d.use=d.type!='CPU'
        c.device='GPU'; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    return s
def area(name,loc,tgt,size,power,col,sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=hx(col)[:3]; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def stage():
    s=bpy.context.scene; w=bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; g=G(w.node_tree)
    tc=g.n('ShaderNodeTexCoord').outputs['Generated']; mp=g.n('ShaderNodeMapping'); g.l(tc,mp.inputs[0]); mp.inputs['Rotation'].default_value=(.9,.35,1.9)
    t=g.n('ShaderNodeTexEnvironment'); t.image=img('stars.jpg'); g.l(mp.outputs[0],t.inputs[0])
    sep=g.n('ShaderNodeSeparateXYZ'); g.l(tc,sep.inputs[0]); grad=g.ramp(g.mr(sep.outputs[2],-.5,.35),[(0,hx('#1a1036')),(.45,hx('#101a48')),(1,hx('#04060f'))])
    nb=g.noise(tc,2.6,6,.6,.9); nc=g.noise(tc,1.7,3,.5); neb=g.mix(g.mr(nc,.42,.60),hx('#1b3fae'),hx('#8a1f9c')); neb=g.mix(g.mr(nb,.44,.78,0,.42,True),(0,0,0,1),neb)
    b1=g.n('ShaderNodeBackground'); g.l(g.mix(1.0,g.mix(1.0,g.mix(1.0,t.outputs[0],(3.6,3.3,4.6,1),'MULTIPLY'),grad,'ADD'),neb,'ADD'),b1.inputs[0]); b1.inputs[1].default_value=1.0
    o=g.n('ShaderNodeOutputWorld'); g.l(b1.outputs[0],o.inputs[0])
    wood=wood_material(); bd=rbox('Board',(3.5,2.5,.24),(0,.05,-.12),.07,5,wood)
    # table: dark glossy stone reflecting the stars
    m,g=mat('Table'); p=g.n('ShaderNodeTexCoord').outputs['Object']; n=g.noise(p,2.5,6,.65,1.2); b=g.n('ShaderNodeBsdfPrincipled'); g.l(g.ramp(n,[(0,hx('#070914')),(.55,hx('#0d1122')),(.62,hx('#131a36')),(.68,hx('#0c1020'))]),b.inputs['Base Color']); g.l(g.mr(n,.3,.7,.12,.28),b.inputs['Roughness']); o=g.n('ShaderNodeOutputMaterial'); g.l(b.outputs[0],o.inputs[0])
    tb=rbox('Table',(14,9,.3),(0,.6,-.39),.05,3,m)
    area('Key',(-3.6,-3.4,5.2),(0,0,1.2),2.6,620,'#fff1dc'); area('Rim',(3.8,3.2,3.6),(0,0,1.4),1.6,300,'#8fb6ff',3.0); area('RimL',(-3.9,3.0,2.2),(0,0,1.3),1.2,110,'#ff8fd0',2.4); area('Fill',(2.8,-5,2.0),(0,0,1.0),3.5,90,'#bcd2ff')
    cd=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cd); s.collection.objects.link(cam); s.camera=cam; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=20.25; return cam
def set_cam(cam,dist=10.5,az=0.,el=17.,tgt=(0,0,1.28),lens=62.,roll=0.,fstop=2.0):
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); cam.location=Vector(tgt)+d*dist
    cam.rotation_euler=((-d).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler(); cam.data.lens=lens; cam.data.dof.use_dof=True; cam.data.dof.focus_distance=dist-.6; cam.data.dof.aperture_fstop=fstop
