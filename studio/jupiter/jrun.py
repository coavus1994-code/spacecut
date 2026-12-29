# ray-marched Jupiter on the graphics card, inside a background Blender
def jup_job(frames,W=1080,H=1920,spp=8,out='t',q=95,redo=False,sheet_=None,cols=6):
    import gpu,numpy as np,time,json,importlib
    gpu.init(); T0=time.time(); JB=os.path.join(CAT_BASE,'jup'); TX=os.path.join(os.path.dirname(CAT_BASE),'tex'); UV=json.load(open(os.path.join(JB,'uni.json'))); UN=UV['names']
    z=np.load(os.path.join(JB,'jnoise.npz'))
    def t3(x): x=np.ascontiguousarray(x.transpose(2,1,0,3)).astype(np.float32)/65535; return gpu.types.GPUTexture(x.shape[:3],format='RGBA16F',data=gpu.types.Buffer('FLOAT',x.size,x.ravel()))
    def t2(n): i=bpy.data.images.load(os.path.join(TX,n)); i.colorspace_settings.name='Non-Color'; return gpu.texture.from_image(i)
    S=dict(tBase=t3(z['b']),tDet=t3(z['d']),tMap=t2('8k_jupiter.jpg'),tStar=t2('8k_stars_milky_way.jpg')); w_=np.stack([np.load(os.path.join(JB,f'sw{k}.npz'))['s'] for k in (0,1,1,1)],-1).astype(np.float32)/65535; S['tSw']=gpu.types.GPUTexture(w_.shape[:2],format='RGBA16F',data=gpu.types.Buffer('FLOAT',w_.size,w_.ravel())); inf=gpu.types.GPUShaderCreateInfo()
    for x in S.values(): x.extend_mode('REPEAT'); x.filter_mode(True)
    for n in UN: inf.push_constant('VEC4',n)
    inf.push_constant('VEC4','uTile')
    for i,n in enumerate(S): inf.sampler(i,'FLOAT_3D' if i<2 else 'FLOAT_2D',n)
    inf.image(0,'RGBA32F','FLOAT_2D','acc',qualifiers={'READ','WRITE'}); inf.local_group_size(8,8); inf.typedef_source(''); body=open(os.path.join(JB,'jup.glsl'),encoding='utf-8').read().replace('//DEEP',open(os.path.join(JB,'deep.glsl'),encoding='utf-8').read())
    inf.compute_source(body+'\nvoid main(){ ivec2 p=ivec2(gl_GlobalInvocationID.xy)+ivec2(uTile.xy); if(p.x>=int(uRes.x)||p.y>=int(uRes.y)) return; vec4 o=uTile.z>0.5?imageLoad(acc,p):vec4(0.); vec3 c=min(max(shade(vec2(p),uTile.z),vec3(0.)),vec3(14.)); if(any(isnan(c))) c=vec3(0.); imageStore(acc,p,o+vec4(c,1.)); }')
    sh=gpu.shader.create_from_info(inf); beat('shader',round(time.time()-T0,1)); acc=gpu.types.GPUTexture((W,H),format='RGBA32F'); D=os.path.join(CAT_BASE,'fr','jup',out); os.makedirs(D,exist_ok=True); tg=dict(__name__='tone'); exec(open(os.path.join(JB,'tone.py')).read(),tg); im=bpy.data.images.new('o',W,H,alpha=False); im.colorspace_settings.name='Non-Color'; L=[]
    fr=[f for a in frames for f in (range(*a) if isinstance(a,(list,tuple)) else [a])]; TW,TH=216,192
    for f in fr:
        p=os.path.join(D,f'{f:04d}.jpg'); L.append(p)
        if os.path.exists(p) and not redo: continue
        t=time.time(); sh.bind(); sh.image('acc',acc)
        for n,x in S.items(): sh.uniform_sampler(n,x)
        v=[list(x) for x in UV['v'][f]]; v[UN.index('uRes')][:2]=[W,H]; v[UN.index('uGeo')][2]=1.
        for n,q_ in zip(UN,v): sh.uniform_float(n,tuple(q_))
        for k in range(spp):
            for y in range(0,H,TH):
                for x in range(0,W,TW): sh.uniform_float('uTile',(float(x),float(y),float(k),0.)); gpu.compute.dispatch(sh,TW//8,TH//8,1)
            if k%2==1: gpu.types.GPUTexture((1,1),format='R32F').read()
        a=np.array(acc.read(),dtype=np.float32).reshape(H,W,4); a=a[...,:3]/np.maximum(a[...,3:],1.); o=tg['tone'](a); px=np.ones((H,W,4),np.float32); px[...,:3]=o[::-1].astype(np.float32)/255; im.pixels.foreach_set(px.ravel()); im.file_format='JPEG'; tmp=os.path.join(D,'tmp.jpg'); im.save(filepath=tmp,quality=q); os.replace(tmp,p); beat(f,round(time.time()-t,2))
    if sheet_: sheet(L,P('prev',sheet_+'.jpg'),cols)
