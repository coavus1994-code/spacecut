def body_test(tag='b',pct=45,spp=40,views=None):
    s=studio(pct,spp); s.render.resolution_x,s.render.resolution_y=1080,1350; H=Cosmo()
    gv,gf=lathe([(1e-3,0),(6,0)],64); fl=mesh_obj('floor',gv,gf,[simple('Floor','#1a2344',.35)])
    area('key',(-2.6,-3.6,4.2),(0,0,1),2.0,330,(1,.93,.84)); area('fill',(3.6,-3.0,1.4),(0,0,1),3.0,70,(.62,.78,1)); area('rim',(2.2,3.2,3.0),(0,0,1.2),1.6,520,(.55,.8,1)); area('rim2',(-3,2.6,1.6),(0,0,1.0),1.4,260,(1,.72,.45))
    t2=[(0,.25,.32),(.12,.50,.28),(.34,.58,.42),(.46,.52,.72),(.38,.46,.98)]
    poses=[('a',(0,-7.2,1.15),dict(smile=.6)),('b',(4.2,-5.8,1.5),dict(gaze=(-.3,0),head=(0,0,18),hands=((-.50,-.10,.42),(.52,-.22,.98)),hrot=((0,0,0),(-90,0,0)),mouth=.5,tail=t2)),('c',(0,-7.2,.95),dict(mouth=1.,iris=.62,pup=.5,ear=(-.6,-.6),brow=(1.,.8),hands=((-.55,-.25,.86),(.55,-.25,.86)))),('d',(-3.4,-6.2,1.6),dict(lid=(1,1),arc=1.,smile=1.,head=(8,0,0),hands=((-.16,-.40,.66),(.16,-.40,.66)))),('e',(6.8,1.6,1.7),dict()),('f',(-2.2,6.8,1.7),dict())]
    for n,c,k in poses:
        if views and n not in views: continue
        H.pose(**k); camera(c,(0,-.02,1.02),85,4.,(Vector(c)-Vector((0,-.4,1.2))).length); shoot(P('prev',f'{tag}_{n}.jpg'))
    sheet([P('prev',f'{tag}_{n}.jpg') for n,_,_ in poses if not views or n in views],P('prev',f'{tag}.jpg'),3)
def close_test(tag='c',pct=60,spp=48):
    s=studio(pct,spp); s.render.resolution_x,s.render.resolution_y=1080,1080; H=Cosmo(); gv,gf=lathe([(1e-3,0),(6,0)],64); mesh_obj('floor',gv,gf,[simple('Floor','#1a2344',.35)])
    k=area('key',(-2.6,-3.6,4.2),(0,0,1),2.4,330,(1,.93,.84)); k.visible_glossy=False; area('fill',(3.6,-3.0,1.4),(0,0,1),3.0,70,(.62,.78,1)).visible_glossy=False; area('rim',(2.2,3.2,3.0),(0,0,1.2),1.6,520,(.55,.8,1)); area('rim2',(-3,2.6,1.6),(0,0,1.0),1.4,260,(1,.72,.45)); area('card',(-4.5,-3.2,2.6),(0,0,1.3),.7,40,(1,1,1),3.0)
    t2=[(0,.25,.32),(.12,.50,.28),(.34,.58,.42),(.46,.52,.72),(.38,.46,.98)]
    for n,c,l,fl,k in (('a',(-.5,-4.2,1.5),(0,-.1,1.32),105,dict(smile=.7,gaze=(.12,.02))),('b',(2.6,-4.4,1.4),(.25,.1,.72),85,dict(tail=t2,hands=((-.50,-.10,.42),(.50,-.26,.92)),hrot=((0,0,0),(-80,0,0)))),('c',(-1.6,-4.6,1.2),(0,0,.62),85,dict(hands=((-.30,-.40,.60),(.34,-.40,.62))))):
        H.pose(**k); camera(c,l,fl,4.,(Vector(c)-Vector(l)).length-.35); shoot(P('prev',f'{tag}_{n}.jpg'))
    sheet([P('prev',f'{tag}_{n}.jpg') for n in 'abc'],P('prev',f'{tag}.jpg'),3)

def tag_test(tag='t',pct=50,spp=48):
    s=studio(pct,spp); s.render.resolution_x,s.render.resolution_y=1080,1080; H=Cosmo(); k=area('key',(-2.6,-3.6,4.2),(0,0,1),2.4,330,(1,.93,.84)); k.visible_glossy=False; area('fill',(3.6,-3.0,1.4),(0,0,1),3.0,70,(.62,.78,1)).visible_glossy=False; area('rim',(2.2,3.2,3.0),(0,0,1.2),1.6,520,(.55,.8,1))
    H.pose(smile=.7); camera((-.8,-4.0,.9),(0,0,.62),95,4.,3.7); shoot(P('prev',f'{tag}_a.jpg')); H.pose(**dict(SIT),smile=.6); camera((0,-4.6,1.2),(0,0,.85),70,4.,4.2); shoot(P('prev',f'{tag}_b.jpg')); sheet([P('prev',f'{tag}_{q}.jpg') for q in 'ab'],P('prev',f'{tag}.jpg'),2)
def timing(what,frame,pct=100,spp=48):
    pass
