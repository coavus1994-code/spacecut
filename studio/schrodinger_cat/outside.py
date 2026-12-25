# every shot seen from outside the box. Global frame numbers (30 fps)
SC=1.35
def all_children(o):
    r=[o]; [r.extend(all_children(c)) for c in o.children]; return r
def show(root,on):
    for o in all_children(root):
        if on and o.get('keep_hidden'): continue
        o.hide_render=not on
def cam_set(c,loc,look,lens,fstop=5.6,focus=None,roll=0.):
    c.location=loc; aim(c,look,roll); c.data.lens=lens; c.data.dof.use_dof=fstop is not None
    if fstop: c.data.dof.aperture_fstop=fstop; c.data.dof.focus_distance=focus or (Vector(look)-Vector(loc)).length
def ghost_lights(par=None,k=1.):
    L=[area('gk',(-2.4,-4.6,2.2),(0,0,-.4),2.2,230*k),area('gf',(3.4,-3.6,-.8),(0,0,-.5),3.0,60*k),area('gr',(2.6,3.0,1.2),(0,0,-.4),1.6,700*k),area('gr2',(-2.8,2.6,-.2),(0,0,-.4),1.6,600*k),area('gb',(0,1.2,-3.4),(0,0,-.9),1.6,200*k)]
    for l in L: l.parent=par
    L[0].visible_glossy=False; L[1].visible_glossy=False; return L
def peek(f,up,lookx=0.,dz=0.):
    """body placement for the cat rising behind the front wall; up 0 hidden .. 1 out"""
    z=-.30+(1.42+dz)*up; return dict(loc=(0,-.52,z),scale=SC),z
def edge_hands(z,l=1.,r=1.,w=.86,y=-1.235):
    """wrists resting on the front edge (l, r: 0 = down inside)"""
    g=lambda sx,u: (sx*w/SC,(y+.52)/SC*u+(-.30)*(1-u),((2.52-z)/SC)*u+.75*(1-u)); return (g(-1,l),g(1,r))
class Outside:
    def __init__(s,what='m'):
        s.what=what; s.R=Rig(); s.R2=Rig(KN,Z1); s.R3=Rig(KN*KN,Z2,True); s.R2.box.set(3,3,2,2); s.R3.box.set(3,3,2,2); s.R2.inG.visible_glossy=False; s.R2.inC.visible_glossy=False; s.wash,s.shaft,s.shm=sky(); s.cam=camera((0,-9.9,3.05),(0,0,2.15),50,5.6,9); s.cam.data.clip_end=6000; s.cc=bpy.data.collections.new('CatOnly'); bpy.context.scene.collection.children.link(s.cc); s.cat=Cosmo('Ghost',s.cc,True) if what=='g' else Cosmo('Cat',s.cc); s.gpiv=None; s.face=[area('face',(-1.9,-7.2,4.6),(0,-.6,2.7),2.0,0.,(1,.95,.88)),area('face2',(2.6,-6.6,3.0),(0,-.6,2.7),2.4,0.,(.86,.94,1))]
        for l in s.face: l.visible_glossy=False; l.light_linking.receiver_collection=s.cc
        if what=='g': s.gpiv=empty('GP'); s.gl=ghost_lights(s.gpiv)
        s.bodyparts=all_children(s.cat.hand[0])+all_children(s.cat.hand[1])+[s.cat.torso,s.cat.tail,s.cat.tcore]+s.cat.arm+s.cat.leg+[o for f in s.cat.foot for o in f.children]+[o for o in all_children(s.cat.body) if o.name.split('.')[0] in ('pk','pk2','pk3','hose','pbase','ptop','btnR','btnK','slot','wisp','tagN','patch')]
    def rig1(s,R,f):
        """state of a box during the hook; also used (f<0) by the last shot one size up, so the loop closes"""
        t=f/30.; o=spring((f-20)/30.,2.0,6.) if f<83 else 1-ein((f-83)/4.,1.5); o=max(o,-.02); rat=(3+7*abs(nz1(t*23,2))) if o<=.02 else 0
        R.box.set(rat+o*203,rat*.7+o*(116+3*nz1(t*8,3)),rat*.4+o*(127+3*nz1(t*7,5)),rat*.5+o*(127+3*nz1(t*7.5,8)))
        amp=1.25 if f<20 else 1.+(.18-1.)*ez((f-20)/14) if f<80 else .18+.9*seg(f,80,86); hop=.20*abs(math.sin(math.pi*(f+3.2)/8.))*(f<20)*(1-.3*(f>12)); R.shake(t*1.0+.37,amp,hop); R.tint(None)
        R.lights(t=t,key=.30,glow=.85+.5*(f<20)+1.6*math.exp(-max(0,f-20)/3.)*(f>=20),beams=1.1 if f<20 else .8,pillar=(0.10*abs(nz1(t*21)) if f<20 else .95*bk((f-20)/9.))*(1-seg(f,83,87)))
    # ---- shot 1: the hook
    def s1(s,f):
        t=f/30.; s.rig1(s.R,f)
        up=0. if f<31 else bk((f-31)/11.,1.6) if f<77 else 1-ein((f-77)/6.,1.6); k,z=peek(f,max(0,up),dz=.03*nz1(t*3)); l=bk((f-23)/5.,2.4) if f<77 else 1-seg(f,79,83); r=bk((f-27)/5.,2.4) if f<77 else 1-seg(f,78,82); hz=z if up>.35 else max(z,-.30+1.42*.55)
        if up<=.35: k['loc']=(0,-.52,hz-.0); 
        hide=(f<22) or f>=84; H=edge_hands(k['loc'][2],l,r); wig=.10*math.sin(f*1.9)*(23<f<34)
        P=dict(hands=((H[0][0]+wig*.4,H[0][1],H[0][2]+abs(wig)*.7),(H[1][0]-wig*.4,H[1][1],H[1][2]+abs(wig)*.5)),elbow=(.30,.30),hrot=((55,0,0),(-55,0,0)),head=(keys(f,[(42,2),(50,-3),(70,3)]),keys(f,[(40,0),(47,-9),(56,-9),(62,8),(72,6)]),keys(f,[(40,0),(47,-14),(56,-14),(62,12),(72,8)])),gaze=(keys(f,[(42,0),(46,-.22),(56,-.22),(60,.2),(66,0)]),keys(f,[(42,.0),(66,-.02)])),ear=(.6*math.sin(f*.5),.6*math.sin(f*.5+1)),mouth=keys(f,[(58,0),(61,.75),(70,.75),(73,.25)]),smile=1.,lid=(blink(f,[53,75]),)*2,pup=keys(f,[(33,.5),(44,.80)]),iris=keys(f,[(33,.75),(42,1.02)]))
        if up<=.35 and f<77: P['hoff']=(0,0,0)
        C=dict(k,**P); c,L=s.cam1(f); return C,(tuple(c),tuple(L),50),hide,(up<=.35)
    # ---- shot 2: cats love boxes
    def s2(s,f):
        R=s.R; t=f/30.; g=f-90; land=26; q=g-land; sq=1-.10*math.exp(-q/3.2)*math.cos(q*1.25) if q>=0 else 1.; R.shake(0,0); R.pivot.scale=(1+(1-sq)*.45,1+(1-sq)*.45,sq); fl=22*math.exp(-q/5.)*math.sin(q*1.15) if q>=0 else 0
        R.box.set(205+fl,118-fl,126-fl*1.1,126-fl); R.lights(t=t,key=1.45,glow=0.,beams=0.,pillar=0.); s.day(1.,1.-.6*seg(g,16,30))
        A=Vector((-1.02,-2.85,0)); B=Vector((.0,-.30,-.28))
        if g<14:
            cr=ez((g-7)/5.); wig=math.sin(g*2.6)*.09*(g>7); P=dict(loc=tuple(A),rot=(0,0,17+wig*60),scale=SC*.92,squash=1-.24*cr,bob=-.02*cr,head=(-13+8*cr,0,13),gaze=(.26,.24),ear=(1.,1.) if g>2 else (0,0),mouth=.5 if 2<g<8 else 0.,smile=1.,pup=keys(g,[(0,.55),(5,.86)]),hands=((-.50,.20*cr,.42+.10*cr),(.50,.20*cr,.42+.10*cr)),tail=[(0,.25,.32),(-.08+wig,.46,.38),(-.22+wig*3,.55,.62),(-.26+wig*4,.52,.92),(-.12+wig*5,.50,1.15)])
        elif g<land:
            u=(g-14)/(land-14.); p=A.lerp(B,u); p.y=A.y+(B.y-A.y)*u**1.6+.55*ez((g-20.5)/3.5); p.z=A.z+(B.z-A.z)*u+4.*3.35*u*(1-u); st=1+.20*math.cos(u*math.pi)**2; P=dict(loc=tuple(p),rot=(-12+30*u,0,17*(1-u)),scale=SC*.92,squash=st,head=(-14+34*u,0,14*(1-u)),gaze=(0,-.2),ear=(-.5,-.5),mouth=.75,smile=1.,hands=((-.42,-.30+.36*u*u,1.12-.45*u),(.42,-.30+.36*u*u,1.12-.45*u)),feet=((-.20,.16-.3*u,.06),(.20,.20-.3*u,.10)),frot=((25,0,0),(35,0,0)),tail=[(0,.25,.32),(0,.42,.10),(.03,.52,-.14),(-.02,.60,-.36),(.02,.66,-.60)])
        else:
            up=bk((g-34)/7.,2.2) if g>33 else 0.; k,z=peek(f,up,dz=-.06); H=edge_hands(z,ez((g-36)/4.),ez((g-37)/4.)); P=dict(k,hands=H,elbow=(.3,.3),hrot=((55,0,0),(-55,0,0)),lid=(ez((g-39)/3.),)*2,arc=1.,smile=1.,mouth=0.,head=(6*math.sin(g*.5),9*math.sin(g*.42),0),ear=(.4,.4))
        c=(-.10,-12.6,2.75); L=(-.12,-.4,keys(g,[(0,2.0),(12,2.05),(20,2.75),(28,2.35),(45,2.45)])); return P,(c,L,keys(g,[(0,48),(28,49),(45,62)])),(land+1<=g<=33),False
    # ---- shot 4: the lid closes, nobody looks
    def s4(s,f):
        R=s.R; g=f-345; t=f/30.; a=1-ein((g-9)/6.,2.); b=1-ein((g-13)/6.,2.); c_=1-ein((g-19)/6.,2.); d=1-ein((g-23)/6.,2.); j=lambda x,k: 7*math.exp(-(g-x)/2.2)*abs(math.cos((g-x)*1.3)) if g>=x else 0; R.box.set(max(0,205*d)+j(29,0)*0,max(0,118*c_)+j(25,1),max(0,126*a)+j(15,2)*(g<19),max(0,126*b)+j(19,3)*(g<19)); th=math.exp(-abs(g-29)/1.6)*(g>=29); lit=1-ez((g-26)/8.); w=seg(g,31,44)
        R.shake(t,.12+.9*w,0); R.pivot.scale=(1,1,1-.035*th); R.lights(t=t,key=max(.13,1.45*lit),glow=1.0*w,beams=1.05*ez(w),pillar=0.); s.day(lit,0.)
        up=1-ez((g-12)/9.); k,z=peek(f,up); k=dict(k,loc=(0,-.52+.46*(1-up),z)); H=edge_hands(z,1-seg(g,11,16),0.); wv=math.sin(g*1.1); P=dict(k,hands=(H[0],(.62+.10*wv,-.42*ez(up*1.15)+.10*(1-up),1.42-.5*(1-up))),elbow=(.3,.2),hrot=((55,0,0),(-85,18*wv,0)),smile=1.,mouth=.5 if g<8 else .25,lid=(blink(g,[5]),)*2,head=(2,7*wv*.6,0),ear=(.2,.2))
        z0=ein(seg(g,33,45),2.2); c=(-.98*z0,keys(g,[(0,-10.6),(33,-10.0)])*(1-z0)+(-2.25)*z0,3.0*(1-z0)+1.13*z0); L=(-.98*z0,0*(1-z0)+-1.2*z0,2.2*(1-z0)+1.12*z0); return P,(c,L,50),g>20,False
    # ---- shot 7: look = one answer (list of openings)
    OP=[(720,1,'hooray'),(758,0,'wave'),(782,0,'tongue'),(798,1,'yawn'),(809,1,'freeze'),(816,0,'boo'),(821,1,'grin')]
    def act(s,name,g,z):
        w=math.sin(g*.95); H=edge_hands(z)
        if name=='hooray': u=bk(g/7.); return dict(hands=((-.60,-.30,.60+.75*u+.05*w),(.60,-.30,.60+.75*u-.05*w)),elbow=(.10,.10),hrot=((-90,0,0),(90,0,0)),mouth=.75,smile=1.,lid=(1 if 14<g<24 else 0,)*2,arc=1.,ear=(.8,.8),head=(-6,5*w,0),pup=.8)
        if name=='wave': return dict(hands=(H[0],(.66+.12*w,-.40,1.36)),elbow=(.3,.2),hrot=((55,0,0),(-85,20*w,0)),mouth=.25,smile=1.,ear=(.2,.2),head=(0,8*w*.5,0),pup=.8)
        if name=='tongue': return dict(hands=((-.60,-.35,1.24),(.60,-.35,1.24)),elbow=(.2,.2),hrot=((-60,0,20),(60,0,-20)),mouth=.5,smile=1.,lid=(1,0),arc=.8,ear=(-.4,.6),head=(-4,-12,0))
        if name=='yawn': return dict(hands=(H[0],(.26,-.62,1.10)),elbow=(.3,.35),hrot=((55,0,0),(-30,0,60)),mouth=1.,lid=(1,1),arc=-.5,ear=(-.5,-.5),head=(-12,4,0))
        if name=='freeze': return dict(hands=((-.62,-.35,1.15),(.62,-.35,1.15)),elbow=(.2,.2),hrot=((-90,0,0),(90,0,0)),mouth=1.,iris=.60,pup=.45,brow=(1.,.5),ear=(-.6,-.6))
        if name=='boo': return dict(hands=((-.58,-.52,1.30),(.58,-.52,1.30)),elbow=(.25,.25),hrot=((-40,0,0),(40,0,0)),mouth=.75,smile=1.,ear=(.5,.5),pup=.5,head=(4,0,0))
        return dict(hands=H,elbow=(.3,.3),hrot=((55,0,0),(-55,0,0)),smile=1.,mouth=.5,pup=.86,head=(0,4*w,0),ear=(.3,.3))
    def s7(s,f):
        R=s.R; t=f/30.; i=max(j for j,o in enumerate(s.OP) if f>=o[0]); a,al,nm=s.OP[i]; e=(s.OP[i+1][0] if i+1<len(s.OP) else 825); g=f-a; cd=5 if i<2 else 3 if i==2 else 0; o=min(1.06,.55+.45*bk((g+1)/6.)) if g<8 else 1.; 
        if cd and f>=e-cd: o=1-ein((f-(e-cd)+1)/cd,1.4)
        R.box.set(205*o,118*o,127*o,127*o); R.shake(t,.10+.8*math.exp(-g/3.),0); fl=math.exp(-g/5.); R.lights(t=t,key=.42,glow=.35+1.8*fl,beams=.45,pillar=.35+1.1*fl); R.tint(al)
        up=.35+.65*bk((g+2)/6.,2.) if o>.6 else max(0,o); k,z=peek(f,up,dz=.05*(nm=='hooray')*abs(math.sin(g*.42)))
        P=dict(k,**s.act(nm,g,z)); c=(0,-8.8,3.05); L=(0,0,2.62); return P,(c,L,50-1.5*fl),o<.3,False
    # ---- shot 8: pause = open the box (even frames alive, odd frames ghost)
    def s8(s,f):
        R=s.R; t=f/30.; g=f-825; R.box.set(205,118,127,127); R.shake(0,0); R.lights(t=1.3,key=.42,glow=.6,beams=.5,pillar=.55); R.tint(None); k,z=peek(f,1.,dz=.035*math.sin(g*.21)); w=math.sin(g*.42)
        P=dict(k,hands=(edge_hands(z)[0],(.60,-.55+.10*w,1.22+.08*w)),elbow=(.3,.25),hrot=((55,0,0),(100,0,25*w)),smile=1.,pup=.84,mouth=keys(g%60,[(0,.5),(30,.25),(60,.5)]),head=(0,5*math.sin(g*.105),6*math.sin(g*.08)),ear=(.4*math.sin(g*.3),.4*math.sin(g*.3+1)),lid=(blink(g,[22,64,65,104]),)*2)
        return P,((0,-8.8,3.05),(0,0,2.62),50),False,False
    # ---- shot 9: the room is a box too -> loops into frame 0
    def cam1(s,f): return Vector((keys(f,[(0,0),(89,.10)]),keys(f,[(0,-10.6),(20,-10.2),(46,-8.7),(89,-8.4)]),keys(f,[(0,3.0),(89,3.1)]))),Vector((0,0,keys(f,[(0,2.12),(20,2.15),(46,2.62),(89,2.66)])))
    def cam9(s,f):
        g=f-960
        u=pch(g,[(0,0),(12,.018),(32,.120),(60,.150),(72,.27),(82,.62),(94,.86),(107,.965),(119,1.),(120,1.)]); S=math.exp(math.log(KN)*u); c0,l0=s.cam1(0); a=ez(seg(g,0,12)); c=Vector((0,-8.8,3.05)).lerp(c0,a)*S; L=Vector((0,0,2.62)).lerp(l0,a)*S; off=Z1*seg(S,1.5,12.); c.z+=off; L.z+=off
        yw=-1.25*KN; hole=math.exp(-((c.y-yw)/7.)**2); c.z=c.z*(1-hole)+(.30*KN+Z1)*hole; w=ez(seg(g,13,35))*(1-ez(seg(g,58,76))); L=L.lerp(Vector((0,6.5,18.2)),w*.80); lens=50-32.6*w; return c,L,lens
    def s9(s,f):
        R,Q=s.R,s.R2; g=f-960; t=f/30.; c1=1-ein((g+1)/5.,1.4); sh=ez(seg(g,4,24)); r=3+7*abs(nz1(t*23,2)); R.box.set(*([max(0,x*c1) for x in (205,118,127,127)] if g<5 else [r,r*.7,r*.4,r*.5])); R.shake(t+.2,.2+.7*sh,0); R.tint(None); R.lights(t=t,key=.42-.12*sh,glow=.6+.6*sh,beams=.5+.6*sh,pillar=.55*(1-seg(g,0,5)))
        op=bk((g-22)/9.,1.5) if g<66 else 1-ein((g-66)/6.,1.5); op=max(0.,op)
        if g<76: Q.box.set(3+202*op,3+113*op,2+124*op,2+124*op); Q.shake(t,.0,0); Q.tint(None); Q.lights(t=t,key=.30,glow=.02+.42*min(1,op)*(1+.3*math.exp(-max(0,g-22)/4.)*(g>=22)),beams=.6,pillar=0.)
        else: s.rig1(Q,f-1080)
        c,L,lens=s.cam9(f)
        # giant Cosmo looks in from above
        dn=bk((g-28)/10.,1.4) if g<62 else 1-ein((g-62)/6.,1.6); G=SC*KN; h=Vector((0,.5,41-10.5*max(0,dn))); R3=Euler((math.radians(62),0,0)).to_matrix(); w2=math.sin(g*.5)
        P=dict(loc=tuple(h-R3@Vector((0,0,1.355*G))),rot=(62,0,0),scale=G,hands=((-.80,-.10,1.25),(.80,-.10,1.25)),hrot=((60,0,0),(-60,0,0)),head=(6,5*w2*.6,0),gaze=(0,-.20),smile=1.,mouth=.5 if 40<g<56 else .25,pup=.82,lid=(blink(g,[44]),)*2,ear=(.3,.3)); s.big=True
        return P,(tuple(c),tuple(L),lens),not (27<=g<69),False
    def at(s,f): return (s.s1 if f<90 else s.s2 if f<135 else s.s4 if 345<=f<390 else s.s7 if 720<=f<825 else s.s8 if 825<=f<960 else s.s9)(f)
    def day(s,k,shaft=0.): s.wash.data.energy=1900*k; s.shaft.hide_render=shaft<.01; setv(s.shm,E=.20*shaft)
    def setup(s,f):
        s.R.pivot.scale=(1,1,1); s.day(0.)
        if f<960: s.R2.box.set(3,3,2,2); s.R2.lights(t=1.,key=.0,glow=.0,beams=.0,pillar=0.,rim=0.,front=0.); s.R2.shake(0,0)
        P,(c,L,ln),hide,honly=s.at(f); fc=(Vector((0,-.6,2.6))-Vector(c)).length if f<960 else (Vector(L)-Vector(c)).length; cam_set(s.cam,c,L,ln,5.6,fc); s.cam.data.dof.use_dof=f<960
        s.cat.pose(**(dict(P,wt=f/30.) if s.what=='g' else P))
        if s.gpiv: k=P.get('scale',1.)/SC; s.gpiv.scale=(k,)*3; hc=s.cat.helm.matrix_world.translation if 0 else None; bpy.context.view_layer.update(); s.gpiv.location=s.cat.helm.matrix_world.translation; [setattr(l.data,'energy',e*k*k) for l,e in zip(s.gl,(230,60,700,600,200))]
        for l in s.cat.lamp: l.data.energy=2.4*(P.get('scale',1.))**2
        k=0. if f>=960 else .30 if 90<=f<135 else 1.; s.face[0].data.energy=210*k; s.face[1].data.energy=60*k
        s.big=f>=960; return hide,honly
    def visible(s,f,hide,honly):
        """what is drawn: m = everything, b = without the cat, g = the ghost alone"""
        cat=all_children(s.cat.root); [setattr(o,'hide_render',bool(hide or s.what=='b')) for o in cat if not o.get('keep_hidden')]
        if not hide and s.what!='b':
            s.cat.head.refresh()
            for o in s.cat.leg*(s.cat.ghost)+[k for q in s.cat.foot for k in q.children]*(s.cat.ghost): o.hide_render=True
            if honly:
                H=set(all_children(s.cat.hand[0])+all_children(s.cat.hand[1])+s.cat.arm)
                for o in cat: o.hide_render=o not in H
            if s.big: [setattr(o,'hide_render',True) for o in s.bodyparts]
