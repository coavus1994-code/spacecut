# entry points used by the job files
def png(s): s.render.film_transparent=True; i=s.render.image_settings; i.file_format='PNG'; i.color_mode='RGBA'; i.compression=15
def jpg(s): s.render.film_transparent=False; i=s.render.image_settings; i.file_format='JPEG'; i.color_mode='RGB'; i.quality=96
def frames_of(spec):
    r=[]
    for a in spec: r+=list(range(*a)) if isinstance(a,(list,tuple)) else [a]
    return r
CUTS=[0,90,135,315,325,345,390,540,720,758,782,798,809,816,821,825,960,1080]
def subs(f,mb,spp):
    """moments to draw for frame f: one, or n inside a half-open shutter where something moves fast"""
    for a,b,n in (mb or []):
        if a<=f<b:
            lo=max(c for c in CUTS if c<=f); hi=min(c for c in CUTS if c>f); return [(min(max(f+((i+.5)/n-.5)*.5,lo),hi-1e-3),f'_{i}of{n}',max(8,int(round(spp*1.3/n)))) for i in range(n)]
    return [(f,'',spp)]
def outside_job(frames,what='m',pct=22,spp=12,out='pv',sheet_=None,cols=8,redo=False,mb=None,box=None,cyc=None):
    """what: m main, b plate without the cat, g ghost alone (transparent). box: only draw this part (x0,y0,x1,y1 in full-size pixels)"""
    s=new_scene(pct=pct,spp=spp,world=(.004,.006,.012));
    if box: r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box[0]/1080,box[2]/1080,1-box[3]/1920,1-box[1]/1920
    for a,v in (cyc or {}).items(): setattr(s.cycles,a,v)
    O=Outside(what); D=P('fr',out,'o'+dict(m='m',b='bg',g='ghost')[what]); os.makedirs(D,exist_ok=True); L=[]
    if what=='g':
        png(s); keep=set([o for l in s and [s.objects] for o in l if o.type in('LIGHT',)]) if 0 else None
        cat=set(all_children(O.cat.root)); ho=set(all_children(O.R.box.root))-set(o for o,*_ in O.R.beams)-set(o for o,_ in O.R.pil); ho2=set(all_children(O.R2.box.root))-set(o for o,*_ in O.R2.beams)-set(o for o,_ in O.R2.pil)
        for o in s.objects:
            if o in cat or o in O.gl or o.type in('EMPTY','CAMERA'): continue
            if (o in ho or o in ho2) and o.type=='MESH': o.is_holdout=True; continue
            o.hide_render=True
    else: jpg(s)
    for f0 in frames_of(frames):
      ext='png' if what=='g' else 'jpg'; t=time.time(); did=0
      for f,suf,k in subs(f0,mb,spp):
        p=os.path.join(D,f'{f0:04d}{suf}.{ext}'); L.append(p)
        if os.path.exists(p) and not redo: continue
        s.cycles.samples=k; hide,honly=O.setup(f); O.visible(f,hide,honly)
        if what=='g':
            for o in s.objects:
                if o.type=='LIGHT' and o not in O.gl and o not in O.cat.lamp: o.hide_render=True
            for R in (O.R,O.R2): [setattr(o,'hide_render',True) for o,*_ in R.beams]; [setattr(o,'hide_render',True) for o,_ in R.pil]
            for o in (ho2 if f<960 else ho): o.hide_render=True
            if hide: continue
        tmp=os.path.join(D,f'tmp.{ext}'); s.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,p); did+=1
      if did: beat(what,f0,round(time.time()-t,2))
    if sheet_: sheet([p for p in L if os.path.exists(p)],P('prev',sheet_+'.jpg'),cols)
def zip_job(src,out,a=0,b=99999):
    """pack a folder of finished frames so it can be collected in one piece"""
    import zipfile
    root=P(*src.split('/')); q=P('prev',out+'.zip'); z=zipfile.ZipFile(q+'.tmp','w',zipfile.ZIP_STORED); n=0
    for d,_,fs in os.walk(root):
        for f in sorted(fs):
            if f.startswith('tmp') or not (f[:4].isdigit() and a<=int(f[:4])<b): continue
            p=os.path.join(d,f); z.write(p,os.path.relpath(p,root).replace(os.sep,'/')); n+=1
    z.close(); os.replace(q+'.tmp',q); beat('zipped',n,round(os.path.getsize(q)/1e6,1),'MB')
