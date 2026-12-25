# the box and the machine
def tex_img(n,nc=False):
    im=bpy.data.images.load(P('tex',n),check_existing=True)
    if nc: im.colorspace_settings.name='Non-Color'
    return im
def decal_mat(name,file,rough=.6,mult=1.,emit=0.,coat=0.):
    m,g=mat(name); t=g.n('ShaderNodeTexImage'); t.image=tex_img(file); uv=g.n('ShaderNodeUVMap'); g.l(uv.outputs[0],t.inputs[0]); b=g.bsdf(t.outputs[0],rough,Coat_Weight=coat); g.l(g.m('MULTIPLY',t.outputs[1],mult),b.inputs['Alpha'])
    if emit: g.l(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    g.out(b); return m
def decal(name,file,w,h,loc,rot=(90,0,0),parent=None,coll=None,bend=None,seg=1,**k):
    """picture on a flat (or gently bent) card; faces -y by default"""
    nx=max(2,seg+1); xs=np.linspace(-w/2,w/2,nx); v=[]; uv=[]
    for j,y in enumerate((-h/2,h/2)):
        for i,x in enumerate(xs): v.append((x,y,0 if bend is None else bend(x,y))); uv.append((i/(nx-1),j))
    f=[(i,i+1,nx+i+1,nx+i) for i in range(nx-1)]; o=mesh_obj(name,np.array(v),np.array(f),[decal_mat(name,file,**k)],coll=coll); l=o.data.uv_layers.new(name='UVMap')
    li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); l.uv.foreach_set('vector',np.array(uv,np.float32)[li].ravel()); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; o.parent=parent; return o
def card_mat(name='Card',col='#b58a5e',dark='#86603c',scale=1.,edge=False):
    m,g=mat(name); p=g.obj(); p=g.vm('SCALE',p,scale=1/scale); n=g.noise(p,3.0,5,.6); f=g.noise(g.vm('MULTIPLY',p,(1.,1.,.12)),60,3,.6); sp=g.noise(p,130,2,.5)
    c=g.mix(g.mr(n,.3,.75,0,.55),hx(col),hx(dark)); c=g.mix(g.mr(f,.55,.80,0,.14),c,hx('#d4ab7c')); c=g.mix(g.mr(sp,.66,.74,0,.35),c,hx('#5f3f22'))
    if edge:
        u=g.attr('eu','Fac'); v=g.attr('ev','Fac'); w=g.m('ADD',.5,g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY',u,2*math.pi/(.052*scale))),.36)); d=g.m('ABSOLUTE',g.m('SUBTRACT',v,w)); wall=g.mr(d,.06,.12,1,0); lin=g.m('GREATER_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',v,.5)),.40); k=g.m('MAXIMUM',wall,lin); c=g.mix(k,hx('#2b1a0c'),hx('#c99a63'))
    b=g.bsdf(c,.86); b.inputs['Specular IOR Level'].default_value=.25
    x,y,z=g.xyz(p); rib=g.m('SINE',g.m('MULTIPLY',g.attr('rib','Fac'),2*math.pi/.052)); h=g.m('ADD',g.m('MULTIPLY',rib,.22),g.m('ADD',g.m('MULTIPLY',f,.5),g.m('MULTIPLY',n,1.2))); g.l(g.bump(h,.35,.006*scale),b.inputs['Normal']); g.out(b); return m
def panel(name,w,h,t,holes=(),coll=None,mats=None,seg=6,scale=1.):
    """cardboard sheet in the xz plane (centre bottom at the origin), thickness along y; round holes [(x,z,r)]"""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(w,t,h),verts=bm.verts); bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me),coll)
    if holes:
        bm=bmesh.new()
        for x,z,r in holes: bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=r,radius2=r,depth=t*4,matrix=Matrix.Translation((x,0,z))@Matrix.Rotation(math.pi/2,4,'X'))
        mc=bpy.data.meshes.new('cut'); bm.to_mesh(mc); bm.free(); c=link(bpy.data.objects.new('cut',mc),coll); md=o.modifiers.new('b','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'; dg=bpy.context.evaluated_depsgraph_get(); n2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=n2; bpy.data.objects.remove(c)
    me=o.data; me.materials.clear(); [me.materials.append(m) for m in mats]; nv=len(me.vertices); co=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); nf=len(me.polygons); no=np.empty(nf*3,np.float32); me.polygons.foreach_get('normal',no); no=no.reshape(-1,3); me.polygons.foreach_set('material_index',(np.abs(no[:,1])<.5).astype(np.int32)); me.polygons.foreach_set('use_smooth',np.zeros(nf,bool))
    # edge pattern coordinates per corner: along the edge, and 0..1 through the sheet
    nl=len(me.loops); li=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',li); st=np.empty(nf,np.int32); tot=np.empty(nf,np.int32); me.polygons.foreach_get('loop_start',st); me.polygons.foreach_get('loop_total',tot); fi=np.repeat(np.arange(nf),tot); L=co[li]; horiz=np.abs(no[fi,2])>.5; eu=np.where(horiz,L[:,0],L[:,2])
    for k,a in (('eu',eu),('ev',L[:,1]/t+.5),('rib',L[:,0]/scale)): at=me.attributes.new(k,'FLOAT','CORNER'); at.data.foreach_set('value',a.astype(np.float32))
    return o
class Carton:
    """closed box standing on z=0, centred; flaps on top: front, back (long), left, right"""
    def __init__(s,w=2.8,d=2.5,h=2.45,t=.055,coll=None,scale=1.,holes=True,labels=True):
        s.w,s.d,s.h,s.t=w,d,h,t; s.root=empty('Carton',coll=coll); M=[card_mat('Card',scale=scale),card_mat('CardE',scale=scale,edge=True)]; s.mats=M; H=[]
        fr=[(x,z,.115) for x in (-.98,.98) for z in (.52,1.12)]+[(0,.30,.115)] if holes else []; sd=[(x,z,.115) for x in (-.6,0,.6) for z in (.75,1.45)] if holes else []
        def wall(n,W,loc,rz,hl): o=panel(n,W,h,t,hl,coll,M,scale=scale); o.parent=s.root; o.location=loc; o.rotation_euler=(0,0,rz); return o
        s.front=wall('front',w,(0,-d/2+t/2,0),0,fr+([(x,1.98,.115) for x in (-.98,.98)] if holes else [])); s.back=wall('back',w,(0,d/2-t/2,0),0,[(x,1.75,.115) for x in (-.7,0,.7)] if holes else []); s.left=wall('left',d-2*t,(-w/2+t/2,0,0),math.pi/2,sd); s.right=wall('right',d-2*t,(w/2-t/2,0,0),math.pi/2,sd)
        b=panel('floor',w-2*t,d-2*t,t,(),coll,M,scale=scale); b.parent=s.root; b.rotation_euler=(math.radians(-90),0,0); b.location=(0,-(d-2*t)/2,t/2+.002); s.floor=b; s.flap={}
        for n,L,D,loc,rz in (('front',w,d/2-.01,(0,-d/2+t/2,h),0),('back',w,d/2-.01,(0,d/2-t/2,h),math.pi),('left',d-.02,w/2*.72,(-w/2+t/2,0,h),-math.pi/2),('right',d-.02,w/2*.72,(w/2-t/2,0,h),math.pi/2)):
            e=empty('Hinge_'+n,s.root,loc,coll); e.rotation_euler=(0,0,rz); p=panel('flap_'+n,L-.02,D,t*.9,(),coll,M,scale=scale); q=empty('Fold',e,coll=coll); p.parent=q; s.flap[n]=q
        s.set(0,0,0,0); decal('upin','up.png',.62,.386,(.165,d/2-t-.004,.60),parent=s.root,coll=coll,mult=.62)
        if labels:
            y=-d/2-.0045; s.dec=[decal('lab','label.png',1.18,.885,(-.02,y-.002,1.02),parent=s.root,coll=coll,rough=.45),decal('up','up.png',.62,.386,(.80,y,2.10) if not holes else (.40,y,2.02),parent=s.root,coll=coll,mult=.85)]
            s.dec.append(decal('noop','noopen.png',.78,.52,(-.44,y,2.02),rot=(90,-7,0),parent=s.root,coll=coll,mult=.95))
    def set(s,front,back,left,right):
        """flap angles in degrees: 0 = closed flat, 90 = standing up, 180+ = folded outside"""
        for n,a,off in (('front',front,.004),('back',back,.004),('left',left,-.05),('right',right,-.05)): f=s.flap[n]; f.rotation_euler=(math.radians(-90+a),0,0); f.location=(0,0,off*max(0,1-a/40))
