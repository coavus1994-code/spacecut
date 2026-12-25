def light_rig():
    a=area('key',(-2.3,-4.6,4.6),(0,.2,1.7),1.6,150,(1,.90,.78)); b=area('fill',(3.2,-4.6,1.2),(0,0,1.6),3.0,42,(.42,.62,1)); c=area('top',(0,-.6,6.6),(0,.2,2.5),1.4,110,(.62,.82,1)); d=area('kick',(1.55,.9,1.6),(-.1,-.1,1.2),.7,26,(.45,.75,1)); [setattr(o,'visible_glossy',False) for o in (a,b,d)]; return a,b,c,d
SIT=dict(loc=(-.02,-.14,.18),bob=-.215,feet=((-.20,-.40,.33),(.20,-.40,.33)),frot=((-72,0,-12),(-72,0,12)),hands=((-.40,-.24,.42),(.40,-.24,.42)),tail=[(0,.25,.32),(.20,.42,.26),(.52,.36,.25),(.74,.12,.24),(.70,-.16,.26)],smile=.7,gaze=(.0,.30),head=(-9,0,0))
def mach_test(tag='m',pct=40,spp=48,which='abcd'):
    s=studio(pct,spp,world=(.004,.005,.009)); s.render.resolution_x,s.render.resolution_y=1080,1920; interior(); M=dressing(Machine()); C=Cosmo(); C.pose(**SIT)
    light_rig()
    for i,(p,dr) in enumerate((((-1.7,-.5,2.3),(1,-.10,-.42)),((1.7,-.5,3.0),(-1,-.1,-.5)),((1.7,-.5,4.3),(-1,.05,-.45)),((-1.7,-.5,3.6),(1,.0,-.4)))): beam('bm',p,dr,3.6,.09,.34,hx('#bfe4ff'),.16)
    M.set(t=.5); V=dict(a=((0,-9.2,2.75),(0,.3,2.68),46),b=((-.5,-3.6,4.72),(-.35,.45,4.42),50),c=((.35,-4.1,3.2),(.28,.5,3.0),50),d=((-.1,-5.2,1.5),(-.03,0,1.35),50))
    for n in which: c,l,f=V[n]; camera(c,l,f,3.2,(Vector(c)-Vector(l)).length); shoot(P('prev',f'{tag}_{n}.jpg'))
    sheet([P('prev',f'{tag}_{n}.jpg') for n in which],P('prev',f'{tag}.jpg'),len(which))
