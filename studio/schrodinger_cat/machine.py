# Schrodinger's machine inside the box: atom jar -> detector -> hammer -> flask. Units as Cosmo; back wall at y=+1.15
IN=dict(w=3.5,d=2.5,h=6.6)
class Mats: pass
def machine_mats():
    M=Mats()
    def metal(n,c,c2,r,scale=9.):
        m,g=mat(n); p=g.obj(); a=g.noise(p,scale,5,.65); f=g.noise(g.vm('MULTIPLY',p,(1.,1.,14.)),16,3,.6); col=g.mix(g.mr(a,.35,.75,0,.8),hx(c),hx(c2)); b=g.bsdf(col,g.mr(g.m('ADD',g.m('MULTIPLY',a,.6),g.m('MULTIPLY',f,.4)),.3,.75,r*.7,r*1.7),Metallic=1.); g.l(g.bump(f,.08,.003),b.inputs['Normal']); g.out(b); return m
    M.brass=metal('Brass','#e0a13c','#a86a22',.22); M.copper=metal('Copper','#e07a45','#9a4522',.20); M.steel=metal('Steel','#c8ced8','#7f8794',.24); M.iron=metal('Iron','#5a5f6e','#30343f',.38)
    m,g=mat('Wood'); p=g.obj(); q=g.vm('MULTIPLY',p,(1.,6.,6.)); n=g.noise(q,2.2,6,.6,1.2); n2=g.noise(g.vm('MULTIPLY',p,(2.,30.,30.)),3,4,.6); c=g.ramp(n,[(.25,hx('#3d2110')),(.48,hx('#6e4021')),(.60,hx('#8a5530')),(.80,hx('#4a2814'))]); c=g.mix(g.mr(n2,.5,.8,0,.5),c,hx('#2a1509')); b=g.bsdf(c,.42,Coat_Weight=.35,Coat_Roughness=.22); g.l(g.bump(g.m('ADD',n,g.m('MULTIPLY',n2,.5)),.22,.006),b.inputs['Normal']); g.out(b); M.wood=m
    m,g=mat('Oak'); p=g.obj(); n=g.noise(g.vm('MULTIPLY',p,(1.,8.,8.)),3.,5,.6,.8); c=g.ramp(n,[(.3,hx('#b5793c')),(.55,hx('#dba765')),(.8,hx('#9a622e'))]); b=g.bsdf(c,.40,Coat_Weight=.3); g.l(g.bump(n,.2,.004),b.inputs['Normal']); g.out(b); M.oak=m
    M.black=simple('Ebonite','#15151c',.32,Coat_Weight=.4); M.red=simple('RedP','#d8261c',.30,Coat_Weight=.5); M.cream=simple('Cream','#f3e6c4',.5); M.rubR=simple('WireR','#c9281e',.45); M.rubK=simple('WireK','#1a1a22',.45)
    M.glass=glass_mat('JarGlass','#eefaff',.35)
    m,g=mat('Bulb'); b=g.bsdf(hx('#ffb347'),.4); b.inputs['Emission Color'].default_value=hx('#ffb038'); g.l(g.val('E',14.),b.inputs['Emission Strength']); g.out(b); M.fil=m
    m,g=mat('Lamp'); b=g.bsdf(hx('#ff3a24'),.18,Coat_Weight=1.); b.inputs['Emission Color'].default_value=hx('#ff2a14'); g.l(g.val('E',.15),b.inputs['Emission Strength']); g.out(b); M.lamp=m
    return M
def put(o,par,loc=(0,0,0),rot=(0,0,0),sc=None):
    o.parent=par; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]
    if sc is not None: o.scale=sc if hasattr(sc,'__len__') else (sc,)*3
    return o
def bx(n,s,r,m,par,loc=(0,0,0),rot=(0,0,0),seg=3): return put(mesh_obj(n,*rbox(*s,r,seg),[m]),par,loc,rot)
def lt(n,prof,m,par,loc=(0,0,0),rot=(0,0,0),k=64): return put(mesh_obj(n,*lathe(prof,k),[m]),par,loc,rot)
def tb(n,path,r,m,par,k=14,closed=False): return put(mesh_obj(n,*tube(path,r,k,closed),[m]),par)
def torus(R,r,n=72,k=20):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return tube(np.stack([R*np.cos(a),R*np.sin(a),0*a],-1),r,k,True)
def coil(R,r,h,turns,m,par,loc=(0,0,0),rot=(0,0,0),k=10):
    t=np.linspace(0,1,turns*28); a=t*turns*2*np.pi; return put(mesh_obj('coil',*tube(np.stack([R*np.cos(a),R*np.sin(a),t*h],-1),r,k),[m]),par,loc,rot)
def screw(par,loc,m,r=.022,rot=(90,0,0)): return lt('screw',[(1e-4,.012),(r*.7,.011),(r,.004),(r,-.004)],m,par,loc,rot,20)
class Machine:
    def __init__(s,coll=None):
        M=s.M=machine_mats(); R=s.root=empty('Machine')
        # ---- atom jar
        A=s.A=empty('Atom',R,(-.62,.45,4.18)); bx('shelf',(.62,.40,.035),.014,M.wood,A,(0,.10,-.035)); 
        for x in (-.42,.42): tb('brk',crom([(x,.46,-.40),(x,.44,-.18),(x,.20,-.08),(x,-.16,-.075)],30),.017,M.brass,A); screw(A,(x,.475,-.36),M.brass,.03)
        lt('jbase',[(1e-3,.0),(.40,.0),(.41,.02),(.40,.05),(.36,.065),(.35,.10),(.33,.115),(.30,.12),(1e-3,.12)],M.brass,A); g=lt('jar',[(.300,.115),(.300,.50),(.290,.60),(.25,.70),(.18,.765),(.09,.80),(1e-3,.81)],M.glass,A); s.jar=g; lt('knob',[(1e-3,.90),(.030,.89),(.045,.865),(.036,.835),(.022,.82),(.05,.808),(.055,.80),(1e-3,.80)],M.brass,A)
        decal('tref','trefoil.png',.30,.30,(.0,-.303,.0),parent=A,rough=.4); bx('plq',(.20,.012,.075),.01,M.brass,A,(0,-.300,-.115)); decal('plate','plate.png',.36,.168,(0,-.3135,-.115),parent=A,rough=.35)
        s.nuc=empty('Nucleus',A,(0,0,.44)); s.build_atom()
        # ---- detector
        D=s.D=empty('Detector',R,(.66,.72,2.98)); bx('cab',(.52,.24,.47),.05,M.wood,D,(0,.0,.47)); bx('capT',(.55,.27,.030),.014,M.brass,D,(0,0,.965)); bx('capB',(.55,.27,.030),.014,M.brass,D,(0,0,-.015))
        for x in (-.40,.40):
            for z in (.10,.84): screw(D,(x,-.242,z),M.brass,.024)
        dl=s.dl=empty('Dial',D,(0,-.245,.49)); lt('rim',[(.335,-.02),(.375,-.02),(.392,.01),(.392,.05),(.375,.075),(.345,.075),(.335,.055)],M.brass,dl,(0,0,0),(90,0,0)); f=decal('face','dial.png',.70,.70,(0,-.012,0),parent=dl,rough=.5,emit=.22); s.face=f
        lt('dglass',[(1e-3,.085),(.15,.081),(.27,.068),(.340,.050)],M.glass,dl,(0,0,0),(90,0,0)); s.needles=[]
        for k in range(2):
            n=empty('Needle',dl,(0,-.032-.006*k,-.070)); v=np.array([(-.014,0,-.05),(.014,0,-.05),(.005,0,.285),(-.005,0,.285)]); v=np.concatenate([v,v+np.array([0,-.006,0])]); nf=np.array([[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]); put(mesh_obj('needle',v,nf,[M.black if k==0 else M.red],smooth=False),n); s.needles.append(n)
        lt('hub',[(1e-3,.030),(.022,.028),(.036,.015),(.036,0)],M.brass,dl,(0,-.036,-.070),(90,0,0),32); s.lampO=lt('lamp',[(1e-3,.155),(.035,.148),(.062,.12),(.070,.08),(.062,.03),(.055,0)],M.lamp,D,(.30,0,.985),(0,0,0),40); lt('lampb',[(.085,0),(.085,.02),(.070,.035),(.060,.035)],M.brass,D,(.30,0,.985),(0,0,0),40); s.lampL=point('LampL',(0,0,0),0.,(1,.16,.08),.06); put(s.lampL,D,(.30,-.18,1.10))
        # Geiger tube looking up at the jar
        T=empty('Tube',D,(-.36,-.10,1.05)); T.rotation_euler=(0,math.radians(-38),0); lt('gm',[(1e-3,0),(.075,0),(.085,.012),(.085,.40),(.095,.41),(.095,.45),(.085,.46),(.078,.46)],M.brass,T); lt('gmw',[(1e-3,.462),(.078,.458)],M.black,T); lt('gmr',[(.092,.10),(.098,.11),(.098,.15),(.092,.16)],M.copper,T); lt('gmr2',[(.092,.24),(.098,.25),(.098,.29),(.092,.30)],M.copper,T)
        tb('wire',crom([(.10,-.10,1.0),(.02,-.12,1.12),(-.12,-.10,1.10),(-.30,-.08,1.12)],40),.014,M.rubR,D)
        # ---- hammer
        H=s.H=empty('HamBase',R,(.98,.48,2.36)); bx('hb',(.13,.10,.22),.03,M.iron,H,(.10,.14,0)); 
        for z in (-.15,.15): screw(H,(.10,.035,z),M.brass,.026)
        lt('piv',[(1e-3,.10),(.05,.095),(.065,.07),(.065,-.07),(.05,-.095),(1e-3,-.10)],M.brass,H,(0,0,0),(90,0,0),40)
        h=s.ham=empty('Hammer',H); v,f=tube([(0,0,0),(-.35,0,0),(-.70,0,0),(-.98,0,0)],[.046,.050,.056,.052],24); put(mesh_obj('handle',v,f,[M.oak]),h); hd=empty('Head',h,(-1.0,0,0)); bx('head',(.105,.105,.20),.026,M.steel,hd,(0,0,0),seg=4); lt('face1',[(1e-3,-.012),(.088,-.010),(.100,.004),(.100,.030),(.088,.04)],M.steel,hd,(0,0,-.225)); lt('band',[(.058,-.03),(.068,-.022),(.068,.022),(.058,.03)],M.brass,h,(-.86,0,0),(0,90,0),24)
        # electromagnet that holds the hammer up
        E=s.E=empty('Magnet',R,(.30,.62,2.86)); bx('eb',(.17,.06,.10),.02,M.iron,E,(0,.10,0)); lt('core',[(1e-3,-.17),(.060,-.17),(.064,-.16),(.064,.10),(1e-3,.10)],M.steel,E,(0,-.10,0),(0,0,0),36); coil(.092,.017,.20,7,M.copper,E,(0,-.10,-.125)); lt('f1',[(.125,-.012),(.125,.012),(.05,.012)],M.black,E,(0,-.10,.095)); lt('f2',[(.05,-.012),(.125,-.012),(.125,.012)],M.black,E,(0,-.10,-.14))
        tb('w2',crom([(.42,.66,2.96),(.44,.50,2.90),(.40,.46,2.80),(.34,.50,2.86)],40),.013,M.rubR,R); tb('w3',crom([(1.02,.66,2.96),(1.20,.56,2.85),(1.18,.58,2.60),(1.08,.60,2.52)],40),.013,M.rubK,R)
        # ---- flask shelf
        F=s.F=empty('Flask',R,(-.02,.42,2.13)); bx('fsh',(.42,.34,.030),.012,M.wood,F,(0,.14,-.030)); 
        for x in (-.28,.28): tb('fbr',crom([(x,.46,-.34),(x,.44,-.15),(x,.22,-.07),(x,-.10,-.065)],30),.015,M.brass,F)
        s.flask=empty('FlaskO',F); prof=[(1e-3,.004),(.10,.0),(.17,.018),(.215,.065),(.235,.135),(.222,.205),(.180,.262),(.125,.300),(.080,.330),(.066,.365),(.064,.44),(.082,.455),(.086,.470),(.078,.482),(.064,.478)]; s.fprof=prof; s.fg=lt('fglass',prof,M.glass,s.flask)
        m,g=mat('Poison'); p=g.obj(); z=g.xyz(p)[2]; n=g.noise(p,9,3,.6); b=g.bsdf(g.mix(g.mr(n,.4,.7),hx('#1fbf4a'),hx('#a8ff5a')),.12,Coat_Weight=1.); b.inputs['Emission Color'].default_value=hx('#4dff5e'); g.l(g.m('MULTIPLY',g.mr(z,.02,.22,.55,1.5),g.val('E',.75)),b.inputs['Emission Strength']); g.out(b); M.poison=m
        s.liq=lt('liquid',[(1e-3,.016),(.10,.013),(.160,.028),(.203,.072),(.222,.135),(.212,.195),(.196,.212),(1e-3,.214)],m,s.flask); s.fl=point('PoisonL',(0,0,0),5.,(.35,1,.35),.10); put(s.fl,F,(0,-.36,.20))
        r=np.random.default_rng(2); s.bub=[]
        for i in range(12): a=r.random()*6.28; q=.13*r.random()**.5; o=put(mesh_obj('bub',*sphere(.008+.012*r.random(),14,10),[simple('Bub','#d8ffb0',.2,Emission_Color=hx('#c8ff90'),Emission_Strength=1.2)] if i==0 else [s.bub[0].data.materials[0]]),s.flask,(q*math.cos(a),q*math.sin(a)-.06,.05+.14*r.random())); s.bub.append(o)
        lt('cork',[(1e-3,.545),(.058,.543),(.066,.53),(.056,.45),(1e-3,.45)],simple('Cork','#b98a58',.9,(50,.6,.01)),s.flask,(0,0,0),(0,0,0),32); lb=decal('lab','skull.png',.235,.198,(0,-.2405,.128),parent=s.flask,rough=.6,bend=lambda x,y:-(.236-math.sqrt(max(0,.236**2-x*x)))*1.0,seg=14); s.flab=lb
        # ---- warm bulbs
        s.bulbs=[]
        for i,(x,y,z,l) in enumerate(((-1.18,.35,3.55,1.5),(1.22,.10,4.55,.8),(-1.20,.40,1.95,3.1))): s.bulbs.append(s.bulb(R,x,y,z))
        s.set()
    def bulb(s,R,x,y,z):
        M=s.M; b=empty('Bulb',R,(x,y,z)); lt('sock',[(1e-3,.20),(.030,.20),(.050,.18),(.056,.10),(.062,.095),(.062,.02),(.050,.0)],M.brass,b,k=36); lt('gl',[(.045,.01),(.060,-.05),(.100,-.13),(.112,-.20),(.095,-.27),(.055,-.32),(1e-3,-.335)],M.glass,b,k=40)
        t=np.linspace(0,1,60); tb('fil',np.stack([.035*np.cos(t*4*np.pi+.5),.035*np.sin(t*4*np.pi+.5)*.6,-.06-.17*np.abs(np.sin(t*np.pi*2.5))],-1),.0045,M.fil,b,8); tb('cord',[(0,0,.19),(0,0,.6),(.0,.0,IN['h']-z-.02)],.013,M.rubK,b,10); L=point('BulbL',(0,0,0),34.,(1,.62,.28),.07); put(L,b,(0,-.05,-.18)); return dict(root=b,light=L)
    def build_atom(s):
        """nucleus of glossy balls + three electron orbits"""
        r=np.random.default_rng(8); P0=r.normal(size=(34,3)); P0=P0/np.linalg.norm(P0,axis=1)[:,None]*(r.random((34,1))**.4)*.09
        for _ in range(400):
            d=P0[:,None]-P0[None]; L=np.linalg.norm(d,axis=-1)+np.eye(34); push=np.clip(.058-L,0,1)[...,None]*d/L[...,None]; P0+=push.sum(1)*.25-P0*.010
        s.nP=P0; mp=simple('Proton','#ff5a3c',.22,Coat_Weight=.8,Emission_Color=hx('#ff4a20'),Emission_Strength=.55); mn=simple('Neutron','#e9f1ff',.22,Coat_Weight=.8,Emission_Color=hx('#a8c8ff'),Emission_Strength=.45); v,f=sphere(.036,24,16); s.nb=[put(mesh_obj('nuc',v,f,[mp if i%2 else mn]),s.nuc,tuple(p)) for i,p in enumerate(P0)]
        m,g=mat('Orbit'); e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=hx('#7fe3ff'); a=g.attr('tr','Fac'); g.l(g.m('MULTIPLY',g.m('ADD',.12,g.m('MULTIPLY',g.m('POWER',a,3.),2.6)),g.val('E',1.)),e.inputs[1]); t=g.n('ShaderNodeBsdfTransparent'); ad=g.n('ShaderNodeAddShader'); g.l(e.outputs[0],ad.inputs[0]); g.l(t.outputs[0],ad.inputs[1]); g.out(ad.outputs[0]); s.orbM=m
        s.orb=[]; em=simple('Electron','#d8f6ff',.2,Emission_Color=hx('#9fe8ff'),Emission_Strength=6.)
        for k in range(3):
            o=empty('Orb',s.nuc); o.rotation_euler=(math.radians((68,68,68)[k]),0,math.radians((0,60,120)[k])); n=96; a=np.linspace(0,2*np.pi,n,endpoint=False); R=.225; tv,tf=tube(np.stack([R*np.cos(a),R*np.sin(a),0*a],-1),.0045,8,True); ring=put(mesh_obj('ring',tv,tf,[m],attrs=dict(tr=('FLOAT',np.repeat(a/(2*np.pi),8)))),o); el=put(mesh_obj('el',*sphere(.020,20,14),[em]),ring,(R,0,0)); s.orb.append(ring)
        s.nL=point('NucL',(0,0,0),6.,(.75,.88,1),.10); put(s.nL,s.nuc,(0,-.02,.0))
    def set(s,t=0.,needle=0.,needle2=None,ham=1.,flask=True,lamp=0.,buzz=0.,bulb=1.,wob=1.):
        """t seconds (idle life); needle 0=NO 1=YES; ham 1=held up .. 0=struck; lamp red light"""
        r=np.random.default_rng(int(t*30)+5); s.nuc.rotation_euler=(0,0,t*.6); 
        for i,b in enumerate(s.nb): p=s.nP[i]*(1+.05*math.sin(t*9+i)*wob); b.location=tuple(p+r.normal(size=3)*.0016*(1+6*buzz))
        for k,o in enumerate(s.orb): o.rotation_euler=(0,0,t*(7.5+k*1.3)+k*2.1)
        s.nL.data.energy=6.*(1+.15*math.sin(t*13)); a=lambda x: math.radians(-52+104*x)
        s.needles[0].rotation_euler=(0,a(needle),0); vis=needle2 is not None; [setattr(c,'hide_render',not vis) for c in s.needles[1].children]; 
        if vis: s.needles[1].rotation_euler=(0,a(needle2),0)
        s.ham.rotation_euler=(0,math.radians(np.interp(ham,[0,1],[-6,40])),0)
        for o in s.flask.children: o.hide_render=not flask
        s.fl.data.energy=5. if flask else 0.; s.lampL.data.energy=14.*lamp; setv(s.M.lamp,E=.15+7*lamp)
        for i,b in enumerate(s.bub): z=(b.location.z-.03+.0035*(1+i%3)) ; b.location.z=.03+(.045+i*.0133+t*(.05+.02*(i%4)))%.165
        for i,b in enumerate(s.bulbs): f=bulb*(1+.05*math.sin(t*17+i*2)); b['light'].data.energy=34.*f; b['root'].rotation_euler=(math.radians(1.6*math.sin(t*1.7+i)),math.radians(2.2*math.sin(t*1.4+i*2)),0)
        setv(s.M.fil,E=14*bulb+.02)
def interior(coll=None,holes=True):
    """tall cardboard inside; open to the camera (front)"""
    w,d,h=IN['w'],IN['d'],IN['h']; M=[card_mat('CardI','#a07a55','#6f5138'),card_mat('CardIE',edge=True)]; r=np.random.default_rng(6); R=empty('Interior'); t=.06
    H=[(-1.32,z,.10) for z in (1.35,2.65)]+[(1.32,z,.10) for z in (1.05,3.75)] if holes else []
    b=panel('iback',w,h,t,H,coll,M,seg=6); b.location=(0,d/2,0); b.parent=R
    for sx in (-1,1): p=panel('iside',d+.4,h,t,[(-.3,z,.10) for z in ((1.0,2.3,3.6) if sx<0 else (1.7,3.0,4.3))] if holes else [],coll,M); p.rotation_euler=(0,0,math.pi/2); p.location=(sx*(w/2),-.2,0); p.parent=R
    f=panel('ifl',w,d+1.6,t,(),coll,M); f.rotation_euler=(math.radians(-90),0,0); f.location=(0,-d/2-1.6+.0,0); f.location=(0,-(d+1.6)/2-.8,-.03); f.parent=R
    for z in (1.86,3.62): bx('tape',(w/2-.03,.004,.075),.003,simple('Tape','#c9a067',.25,(8,.25,.01),Coat_Weight=.6),R,(0,d/2-.034,z))
    s_top=[]
    for k,(y,D) in enumerate(((-.62,1.24),(.62,1.24))): q=panel('itop',w,D-.012,t,(),coll,M); q.rotation_euler=(math.radians(-90),0,0); q.location=(0,y-(D-.012)/2,h); q.parent=R; s_top.append(q)
    R['tops']=[q.name for q in s_top]
    decal('qi','quantum.png',.95,.507,(-.98,d/2-.036,2.72),rot=(90,5,0),parent=R,mult=.8); decal('up2','up.png',.8,.498,(1.12,d/2-.036,1.55),parent=R,mult=.8); return R
def yarn(R=.17,n=70,seed=3):
    r=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,40); L=[]
    for i in range(n): q=r.normal(size=(2,3)); u=q[0]/np.linalg.norm(q[0]); w=q[1]-u*(u@q[1]); w/=np.linalg.norm(w); off=np.cross(u,w)*R*.55*(r.random()-.5); rr=math.sqrt(R*R-off@off)*(1+.05*r.random()); L.append(off+rr*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    return np.array(L)
def dressing(C):
    """set dressing: clock, notes, cushion, yarn, bowl. C = Machine"""
    M,R=C.M,C.root; yb=IN['d']/2-.037; K=empty('Clock',R,(-.98,yb,2.30)); lt('crim',[(.265,0),(.300,0),(.315,.03),(.312,.08),(.29,.10),(.265,.085)],M.brass,K,(0,0,0),(90,0,0)); decal('cface','clock.png',.55,.55,(0,-.02,0),parent=K,rough=.5,emit=.10); C.hands=[]
    for L,w,k in ((.155,.013,0),(.215,.009,1)): h=empty('Hand',K,(0,-.035-.008*k,0)); put(mesh_obj('hand',np.array([(-w,0,-.03),(w,0,-.03),(w*.6,0,L),(-w*.6,0,L)]),np.array([[0,1,2,3]]),[M.black]),h); C.hands.append(h)
    lt('chub',[(1e-3,.02),(.02,.018),(.022,0)],M.brass,K,(0,-.04,0),(90,0,0),24)
    pin=simple('Pin','#e0332a',.25,Coat_Weight=.6)
    for f,w,h,x,z,a in (('eq.png',.60,.474,1.17,3.86,4),('nopeek.png',.42,.298,1.24,1.42,-5),('sketch.png',.42,.434,-1.27,3.18,-4)):
        decal('note',f,w,h,(x,yb-.012,z),rot=(90,a,0),parent=R,rough=.8,bend=lambda x,y,h=h: .018*max(0,-(y/h)-.1)**2*8,seg=6); put(mesh_obj('pin',*sphere(.024,20,14),[pin]),R,(x,yb-.030,z+h*.43))
    cu=mesh_obj('cushion',np.load(P('geo/extra.npz'))['cuv'],np.load(P('geo/extra.npz'))['cuf'],[velvet()],attrs=dict(seam=('FLOAT',np.load(P('geo/extra.npz'))['cus']))); put(cu,R,(0,-.12,.0)); C.cushion=cu
    ym=simple('Yarn','#ff6f91',.85,(120,.5,.004),Sheen_Weight=.6); Y=empty('YarnBall',R,(1.05,-.45,.18)); y=yarn(); hy=hair_obj('yarn',y,np.full(y.shape[:2],.0085),None,ym); put(hy,Y); put(mesh_obj('ycore',*sphere(.158,32,20),[ym]),Y); t=np.linspace(0,1,60); hair=np.stack([1.05-.15*np.sin(t*3)-1.6*t*.5,-.62-.35*t+.10*np.sin(t*9),.012+0*t],-1); put(hair_obj('yline',hair[None],np.full((1,60),.0085),None,ym),R); C.yarn=Y
    B=empty('Bowl',R,(-1.12,-.50,0)); lt('bowl',[(1e-3,.0),(.27,.0),(.30,.02),(.255,.19),(.235,.20),(.215,.185),(.20,.10),(1e-3,.09)],simple('BowlM','#2f6fe0',.22,Coat_Weight=.8),B); k=40; a=np.linspace(-.95,.95,k)-math.pi/2; v=[]; uv=[]
    for j,(rr,z) in enumerate(((.2945,.045),(.2640,.165))): [v.append((rr*math.cos(q),rr*math.sin(q),z)) or uv.append((.25+(i/(k-1)-.5)*.5,j)) for i,q in enumerate(a)]
    o=mesh_obj('bname',np.array(v),np.array([(i,i+1,k+i+1,k+i) for i in range(k-1)]),[decal_mat('bname','bowl.png',.4)]); l=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); l.uv.foreach_set('vector',np.array(uv,np.float32)[li].ravel()); put(o,B)
    r=np.random.default_rng(4); fm=simple('Kib','#c98238',.6,(60,.4,.006)); 
    for i in range(34): q=.19*r.random()**.5; an=r.random()*6.28; put(mesh_obj('kib',*rbox(.028,.028,.012,.010,2),[fm]),B,(q*math.cos(an),q*math.sin(an),.10+.05*r.random()),(r.random()*50,r.random()*50,r.random()*180))
    return C
def velvet():
    m,g=mat('Velvet'); p=g.obj(); n=g.noise(p,40,3,.6); s=g.attr('seam','Fac'); c=g.mix(g.mr(n,.3,.7,0,.35),hx('#c01f3a'),hx('#7a0f24')); c=g.mix(s,c,hx('#f0b23c')); b=g.bsdf(c,.75,Sheen_Weight=1.); b.inputs['Sheen Roughness'].default_value=.3; g.l(g.bump(n,.25,.004),b.inputs['Normal']); g.out(b); return m
def beam(name,p0,dirn,L,r0,r1,col,power=.6,n=40,coll=None,mat_=None):
    """visible light shaft: soft additive cone"""
    if mat_ is None:
        m,g=mat(name); lw=g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=tuple(col[:3])+(1,); u=g.attr('u','Fac'); fall=g.m('MULTIPLY',g.m('POWER',g.m('SUBTRACT',1.,u),1.6),g.mr(u,0,.02)); soft=g.m('POWER',g.m('SUBTRACT',1.,lw.outputs[1]),2.4); dust=g.mr(g.noise(g.obj(),3.2,4,.6),.25,.8,.45,1.25)
        g.l(g.m('MULTIPLY',g.m('MULTIPLY',g.m('MULTIPLY',fall,soft),dust),g.val('E',power)),e.inputs[1]); t=g.n('ShaderNodeBsdfTransparent'); a=g.n('ShaderNodeAddShader'); g.l(e.outputs[0],a.inputs[0]); g.l(t.outputs[0],a.inputs[1]); g.out(a.outputs[0]); m.cycles.emission_sampling='NONE' if hasattr(m,'cycles') else None
    else: m=mat_
    u=np.linspace(0,1,24); v,f=lathe([(r0+(r1-r0)*x,x*L) for x in u],n); o=mesh_obj(name,v,f,[m],attrs=dict(u=('FLOAT',np.tile(u,n))),coll=coll); o.location=p0; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(dirn).to_track_quat('Z','Y'); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o,m
