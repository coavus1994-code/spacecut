# Blender helpers shared by every cat-video scene (works in the bpy module here and in Blender on the PC)
import bpy, math, os, numpy as np, time
from mathutils import Vector, Matrix, Euler, Quaternion
CAT_BASE=globals().get('CAT_BASE') or os.environ.get('CAT_BASE') or '/home/claude/cat'
P=lambda *a: os.path.join(CAT_BASE,*a)
os.makedirs(P('prev'),exist_ok=True)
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
        return nd.outputs[1] if op in('DOT_PRODUCT','LENGTH','DISTANCE') else nd.outputs[0]
    def val(s,name,v):
        nd=s.n('ShaderNodeValue'); nd.name=name; nd.outputs[0].default_value=v; return nd.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        nd=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(nd.inputs[0],f); s.put(nd.inputs[6],a); s.put(nd.inputs[7],b); return nd.outputs[2]
    def ramp(s,f,stops,interp='LINEAR'):
        nd=s.n('ShaderNodeValToRGB'); r=nd.color_ramp; r.interpolation=interp
        while len(r.elements)>1: r.elements.remove(r.elements[-1])
        r.elements[0].position=stops[0][0]; r.elements[0].color=stops[0][1]
        for p,c in stops[1:]: e=r.elements.new(p); e.color=c
        s.put(nd.inputs[0],f); return nd.outputs[0]
    def noise(s,v,scale,detail=4,rough=.55,dist=0):
        nd=s.n('ShaderNodeTexNoise')
        if v is not None: s.put(nd.inputs['Vector'],v)
        nd.inputs['Scale'].default_value=scale; nd.inputs['Detail'].default_value=detail; nd.inputs['Roughness'].default_value=rough; nd.inputs['Distortion'].default_value=dist; return nd.outputs[0]
    def mr(s,v,a,b,c=0.,d=1.,smooth=False):
        nd=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); s.put(nd.inputs[0],v)
        for i,x in enumerate((a,b,c,d)): s.put(nd.inputs[i+1],x)
        return nd.outputs[0]
    def attr(s,name,out='Vector'): return s.n('ShaderNodeAttribute',attribute_name=name).outputs[out]
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def xyz(s,v): nd=s.n('ShaderNodeSeparateXYZ'); s.put(nd.inputs[0],v); return nd.outputs
    def comb(s,x,y,z): nd=s.n('ShaderNodeCombineXYZ'); [s.put(nd.inputs[i],v) for i,v in enumerate((x,y,z))]; return nd.outputs[0]
    def bsdf(s,col,rough=.5,**k):
        b=s.n('ShaderNodeBsdfPrincipled'); s.put(b.inputs['Base Color'],col); s.put(b.inputs['Roughness'],rough)
        for a,v in k.items(): s.put(b.inputs[a.replace('_',' ')],v)
        return b
    def bump(s,h,strength=.3,dist=.01,normal=None):
        nd=s.n('ShaderNodeBump'); nd.inputs['Strength'].default_value=strength; nd.inputs['Distance'].default_value=dist; s.put(nd.inputs['Height'],h)
        if normal is not None: s.l(normal,nd.inputs['Normal'])
        return nd.outputs[0]
    def out(s,b,vol=None):
        o=s.n('ShaderNodeOutputMaterial'); 
        if b is not None: s.l(b.outputs[0] if hasattr(b,'outputs') else b,o.inputs[0])
        if vol is not None: s.l(vol.outputs[0] if hasattr(vol,'outputs') else vol,o.inputs[1])
        return o
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,G(m.node_tree)
def simple(name,col,rough=.5,bump=None,**k):
    m,g=mat(name); b=g.bsdf(hx(col) if isinstance(col,str) else col,rough,**k)
    if bump: g.l(g.bump(g.noise(g.obj(),bump[0],5,.6),bump[1],bump[2]),b.inputs['Normal'])
    g.out(b); return m
def setv(m,**k):
    for a,b in k.items(): m.node_tree.nodes[a].outputs[0].default_value=float(b)
def link(ob,coll=None): (coll or bpy.context.scene.collection).objects.link(ob); return ob
def mesh_obj(name,v,f,mats=(),smooth=True,attrs=None,coll=None,mi=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32)
    if isinstance(f,np.ndarray) and f.ndim==2: loops=f.ravel().astype(np.int32); starts=np.arange(0,f.size,f.shape[1],dtype=np.int32)
    else: starts=np.cumsum([0]+[len(x) for x in f][:-1]).astype(np.int32); loops=np.concatenate([np.asarray(x,np.int32) for x in f])
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops); me.polygons.add(len(starts)); me.polygons.foreach_set('loop_start',starts)
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    for k,(typ,a) in (attrs or {}).items():
        at=me.attributes.new(k,typ,'POINT'); at.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',np.asarray(a,np.float32).ravel())
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    return link(bpy.data.objects.new(name,me),coll)
def set_co(ob,v): ob.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); ob.data.update()
def hair_obj(name,Pt,W,col=None,m=None,coll=None):
    n,k=Pt.shape[:2]; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n)
    h.attributes['position'].data.foreach_set('vector',np.asarray(Pt,np.float32).ravel())
    r=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); r.data.foreach_set('value',np.asarray(W,np.float32).ravel())
    if col is not None: a=h.attributes.new('hcol','FLOAT_VECTOR','CURVE'); a.data.foreach_set('vector',np.asarray(col,np.float32).ravel())
    if m: h.materials.append(m)
    return link(bpy.data.objects.new(name,h),coll)
def set_hair(ob,Pt): ob.data.attributes['position'].data.foreach_set('vector',np.asarray(Pt,np.float32).ravel()); ob.data.update_tag()
def empty(name,parent=None,loc=(0,0,0),coll=None):
    o=link(bpy.data.objects.new(name,None),coll); o.parent=parent; o.location=loc; return o
def grid_faces(nu,nv,cu=False,cv=False):
    i=np.arange(nu if cu else nu-1); j=np.arange(nv if cv else nv-1); I,J=np.meshgrid(i,j,indexing='ij'); I,J=I.ravel(),J.ravel(); a=I*nv+J; b=((I+1)%nu)*nv+J; c=((I+1)%nu)*nv+(J+1)%nv; d=I*nv+(J+1)%nv
    return np.stack([a,b,c,d],-1).astype(np.int32)
def lathe(prof,n=64,cap=True):
    """profile [(r,z)..] turned round z -> verts, quads"""
    pr=np.asarray(prof,np.float32); th=np.linspace(0,2*np.pi,n,endpoint=False); v=np.stack([np.cos(th)[:,None]*pr[None,:,0],np.sin(th)[:,None]*pr[None,:,0],np.broadcast_to(pr[None,:,1],(n,len(pr)))],-1).reshape(-1,3); return v,grid_faces(n,len(pr),cu=True)
def tube(path,r,n=16,closed=False):
    """swept circle along a polyline; r scalar or per point"""
    p=np.asarray(path,np.float32); m=len(p); t=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    u=np.cross(t[0],(0,0,1.)); u=u if np.linalg.norm(u)>.1 else np.cross(t[0],(1.,0,0)); u/=np.linalg.norm(u); U=[u]
    for i in range(1,m): u=U[-1]-t[i]*np.dot(U[-1],t[i]); U.append(u/np.linalg.norm(u))
    U=np.array(U); W=np.cross(t,U); th=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.broadcast_to(np.asarray(r,np.float32),(m,))
    v=(p[:,None]+rr[:,None,None]*(np.cos(th)[None,:,None]*U[:,None]+np.sin(th)[None,:,None]*W[:,None])).reshape(-1,3); return v,grid_faces(m,n,cu=closed,cv=True)
def rbox(sx,sy,sz,r=.05,seg=4):
    """rounded box, half sizes"""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=r,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True); bm.verts.index_update()
    v=np.array([x.co[:] for x in bm.verts],np.float32); f=[[y.index for y in x.verts] for x in bm.faces]; bm.free(); return v,f
def area(name,loc,look,size,power,col=(1,1,1),sizey=None,coll=None,spread=math.pi):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col[:3]; l.size=size; l.spread=spread
    if sizey: l.shape='RECTANGLE'; l.size_y=sizey
    o=link(bpy.data.objects.new(name,l),coll); o.location=loc; aim(o,look); return o
def aim(o,look,roll=0.): o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(look)-Vector(o.location)).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)
def point(name,loc,power,col=(1,1,1),r=.05,coll=None):
    l=bpy.data.lights.new(name,'POINT'); l.energy=power; l.color=col[:3]; l.shadow_soft_size=r; o=link(bpy.data.objects.new(name,l),coll); o.location=loc; return o
def camera(loc,look,lens=50,fstop=None,focus=None,name='Cam'):
    c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.01; o=link(bpy.data.objects.new(name,c)); o.location=loc; aim(o,look); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(look)-Vector(loc)).length
    return o
def new_scene(res=(1080,1920),pct=50,spp=48,gpu=True,world=(0,0,0),wstr=1.0,view='AgX',lookname='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=res; r.resolution_percentage=pct; r.fps=30
    c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    for a,v in dict(denoising_input_passes='RGB_ALBEDO_NORMAL',denoising_prefilter='ACCURATE',denoising_quality='HIGH',max_bounces=8,diffuse_bounces=3,glossy_bounces=4,transmission_bounces=6,transparent_max_bounces=24,volume_bounces=0,caustics_reflective=False,caustics_refractive=False,sample_clamp_indirect=6.,sample_clamp_direct=0.,blur_glossy=.5).items():
        try: setattr(c,a,v)
        except Exception as e: print('skip',a,e)
    s.cycles_curves.shape='RIBBONS'; s.cycles_curves.subdivisions=2
    s.view_settings.view_transform=view
    try: s.view_settings.look=lookname
    except Exception as e: print(e)
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=tuple(world)+(1,); w.node_tree.nodes['Background'].inputs[1].default_value=wstr
    r.use_persistent_data=True; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
    if globals().get('ON_PC'):
        gpu_setup(JOB.get('hiprt',False)); c.device='GPU'
        try: c.denoising_use_gpu=True
        except Exception: pass
    else: c.device='CPU'; r.threads_mode='AUTO'
    return s
def shoot(path,s=None):
    s=s or bpy.context.scene; s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); dt=time.time()-t
    (globals().get('beat') or print)(os.path.basename(path),round(dt,2)); return dt
