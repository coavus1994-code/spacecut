def ghost_test(tag='g',pct=50,spp=40):
    s=studio(pct,spp,world=(.0,.0,.0)); s.render.resolution_x,s.render.resolution_y=1080,1350; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    G_=Cosmo('Ghost',ghost=True); area('k',(-2.4,-4.6,3.8),(0,0,1.1),2.2,230,(1,1,1)); area('f',(3.4,-3.6,.8),(0,0,.9),3.0,60,(1,1,1)); area('r1',(2.6,3.0,2.6),(0,0,1.1),1.6,700); area('r2',(-2.8,2.6,1.2),(0,0,1.0),1.6,600); area('b',(0,1.2,-2.2),(0,0,.6),1.6,200)
    P0=dict(a=dict(smile=1.,hands=((-.56,-.16,.88),(.50,-.30,.98)),hrot=((0,0,0),(-80,0,0)),wt=.3,gaze=(.0,.05),head=(0,0,6)),b=dict(mouth=1.,iris=.62,pup=.45,ear=(-.4,-.4),brow=(1.,.8),hands=((-.54,-.24,.90),(.54,-.24,.90)),wt=1.1))
    for n,k in P0.items(): G_.pose(loc=(0,0,.62),**k); c=(0,-7.4,1.45); camera(c,(0,0,1.42),80); shoot(P('prev',f'{tag}_{n}.png'))
