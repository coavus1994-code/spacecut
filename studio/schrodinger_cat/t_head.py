def studio(pct=50,spp=48,world=(.012,.016,.035)):
    s=new_scene(pct=pct,spp=spp,world=world); return s
def head_test(tag='h',pct=45,spp=40,views=None):
    s=studio(pct,spp); s.render.resolution_x,s.render.resolution_y=1080,1080; H=Head()
    area('key',(-1.6,-2.4,1.9),(0,0,0),1.3,95,(1,.93,.84)); area('fill',(2.4,-2.0,.3),(0,0,0),2.2,24,(.62,.78,1)); area('rim',(1.2,2.2,1.6),(0,0,.1),1.0,170,(.55,.8,1)); area('rim2',(-1.9,1.8,.6),(0,0,.1),.9,80,(1,.72,.45))
    poses=[('a',(0,-3.1,.10),dict()),('b',(1.45,-2.6,.35),dict(gaze=(.25,.05),mouth=.25)),('c',(0,-3.1,.05),dict(mouth=1.,iris=.62,pup=.5,ear=(-.6,-.6),brow=(1.,.8))),('d',(-.6,-3.0,.2),dict(lid=(1,1),arc=-.8)),('e',(.5,-3.0,.0),dict(lid=(1,1),arc=1.,mouth=.75)),('f',(3.0,-.6,.3),dict(lid=(.3,.3)))]
    for n,c,k in poses:
        if views and n not in views: continue
        H.pose(**k); cam=camera(c,(0,-.03,.05),85,2.8,(Vector(c)-Vector((0,-.35,0))).length); shoot(P('prev',f'{tag}_{n}.jpg'))
    sheet([P('prev',f'{tag}_{n}.jpg') for n,_,_ in poses if not views or n in views],P('prev',f'{tag}.jpg'),3)
def sheet(files,out,cols=3,q=92):
    ims=[bpy.data.images.load(f) for f in files]; w,h=ims[0].size; rows=(len(ims)+cols-1)//cols; A=np.zeros((rows*h,cols*w,4),np.float32); A[...,3]=1
    for i,im in enumerate(ims):
        b=np.empty(w*h*4,np.float32); im.pixels.foreach_get(b); r=rows-1-i//cols; c=i%cols; A[r*h:(r+1)*h,c*w:(c+1)*w]=b.reshape(h,w,4)
    o=bpy.data.images.new('sheet',cols*w,rows*h); o.pixels.foreach_set(A.ravel()); o.file_format='JPEG'; o.filepath_raw=out; o.save(); [bpy.data.images.remove(i) for i in ims]
