def hook_test(tag='k',pct=50,spp=48):
    s=new_scene(pct=pct,spp=spp,world=(.004,.006,.012)); R=Room(); C=Cosmo(); R.box.set(200,118,128,128); R.lights(t=1.,key=.35,glow=1.,beams=1.,pillar=.8); R.shake(1.,.3)
    P0=dict(loc=(0,-.70,1.40),hands=((-.62,-.52,1.10),(.62,-.52,1.10)),elbow=(.35,.35),hrot=((50,0,0),(-50,0,0)),smile=.0,mouth=.5,gaze=(.0,-.05),head=(4,0,0),ear=(.5,.5)); C.pose(**P0); c=(0,-9.6,2.9); camera(c,(0,0,2.02),50,5.6,8.6)
    shoot(P('prev',f'{tag}_a.jpg')); H=[o for o in bpy.data.objects if o.name.split('.')[0] in ()]
    for o in all_children(C.root): o.hide_render=True
    shoot(P('prev',f'{tag}_bg.jpg'))
    # ghost alone, same pose and camera
    for o in bpy.context.scene.objects: o.hide_render=True
    s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; G_=Cosmo('Ghost',ghost=True); G_.pose(wt=.4,**P0); ghost_lights((0,-.7,2.6)); hold([R.box.front,R.box.flap['front'].children[0]]); shoot(P('prev',f'{tag}_g.png'))
def all_children(o):
    r=[o]; [r.extend(all_children(c)) for c in o.children]; return r
def ghost_lights(c):
    x,y,z=c; L=[area('gk',(x-2.4,y-4.6,z+2.2),(x,y,z-.4),2.2,230),area('gf',(x+3.4,y-3.6,z-.8),(x,y,z-.5),3.0,60),area('gr',(x+2.6,y+3.0,z+1.2),(x,y,z-.4),1.6,700),area('gr2',(x-2.8,y+2.6,z-.2),(x,y,z-.4),1.6,600),area('gb',(x,y+1.2,z-3.4),(x,y,z-.9),1.6,200)]; return L
def hold(objs):
    for o in objs: o.hide_render=False; o.is_holdout=True
