def box_test(tag='x',pct=45,spp=40):
    s=studio(pct,spp,world=(.006,.008,.016)); B=Carton(); fl=mesh_obj('floor',np.array([(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],float),np.array([[0,1,2,3]]),[simple('Fl','#3a2a1c',.6,(6,.3,.02))])
    area('key',(-3.5,-4.5,5.5),(0,0,1),2.6,520,(1,.90,.78)); area('fill',(5,-4,1.5),(0,0,1),4,60,(.6,.75,1)); area('rim',(3,4,4),(0,0,1.4),2.,600,(.5,.75,1)); point('in',(0,0,1.4),120,(1,.75,.3),.2)
    for n,c,l,a in (('a',(0,-9.6,2.6),(0,0,1.75),(12,10,20,20)),('b',(4.2,-8.2,4.2),(0,0,1.5),(125,120,110,112)),('c',(-1.2,-3.4,2.9),(-.2,-1.2,1.8),(50,60,80,85))):
        B.set(*a); camera(c,l,50 if n!='c' else 40,4.,(Vector(c)-Vector(l)).length); shoot(P('prev',f'{tag}_{n}.jpg'))
    sheet([P('prev',f'{tag}_{n}.jpg') for n in 'abc'],P('prev',f'{tag}.jpg'),3)
