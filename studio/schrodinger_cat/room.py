# outside set: a dark room that is itself the inside of a giant cardboard box, nested K times larger each level
GOLDC,CYANC=(1.,.62,.16),(.16,.80,1.)
class Rig:
    """one box with its lamps, beams and light pillar, at any scale"""
    def __init__(s,K=1.,z0=0.,only_box=False):
        s.K=K; s.z0=z0; s.home=empty('Home',None,(0,0,z0)); s.home.scale=(K,)*3; s.pivot=empty('Pivot',s.home); s.box=Carton(); B=s.box; B.root.parent=s.pivot
        if only_box: return
        q=K*K; up=lambda p: (p[0]*K,p[1]*K,p[2]*K+z0)
        s.key=area('key',up((-3.6,-6.0,6.4)),up((0,0,1.2)),2.4*K,260*q,(1,.88,.74)); s.fill=area('fill',up((3.2,-8.,2.4)),up((0,0,1.2)),4.*K,60*q,(.55,.70,1)); s.rim=area('rim',up((2.8,5.0,5.4)),up((0,0,1.6)),2.2*K,420*q,(.42,.70,1)); s.rim2=area('rim2',up((-4.4,4.0,3.4)),up((0,0,1.6)),1.8*K,240*q,(1,.60,.28)); s.top=area('top',up((0,-1.,9.5)),up((0,0,1)),3.*K,200*q,(1,.9,.78))
        for l in (s.key,s.fill,s.top): l.visible_glossy=False
        s.inG=point('inG',(-.55,.15,1.45),0,GOLDC,.16*K); s.inC=point('inC',(.55,.15,1.45),0,CYANC,.16*K)
        for l in (s.inG,s.inC): l.parent=B.root
        o1,mg=beam('bmG',(0,0,0),(0,-1,0),1,.1,.2,GOLDC); o2,mc=beam('bmC',(0,0,0),(0,-1,0),1,.1,.2,CYANC); bpy.data.objects.remove(o1); bpy.data.objects.remove(o2); s.mg,s.mc=mg,mc; s.beams=[]
        for x,y,z in [(sx*.98,-1.27,z) for sx in (-1,1) for z in (.52,1.12,1.98)]+[(sx*1.42,y,z) for sx in (-1,1) for y in (-.6,0,.6) for z in (.75,1.45)]:
            o,_=beam('beam',(x,y,z),(0,-1,0),4.6,.10,.62,None,mat_=mg if x<0 else mc); o.parent=B.root; s.beams.append((o,x,y,z))
        s.pil=[beam('pilG',(-.55,.1,2.2),(-.10,.0,1),4.2,.75,1.35,GOLDC,.5)[0:2],beam('pilC',(.55,.1,2.2),(.10,.0,1),4.2,.75,1.35,CYANC,.5)[0:2]]
        for o,_ in s.pil: o.parent=B.root
    def lights(s,t=0.,key=1.,glow=1.,beams=1.,pillar=0.,rim=1.,front=1.):
        q=s.K**2; s.key.data.energy=260*key*q; s.fill.data.energy=(60*key**.6+34*front)*q; s.top.data.energy=200*key*q; s.rim.data.energy=420*rim*q; s.rim2.data.energy=240*rim*q
        s.inG.data.energy=150*glow*(1+.25*nz1(t*6,1))*q; s.inC.data.energy=150*glow*(1+.25*nz1(t*6.6,7))*q; s.inG.location=(-.5+.18*nz1(t*3.1,2),.1+.3*nz1(t*2.7,5),1.4+.35*nz1(t*3.7,3)); s.inC.location=(.5+.18*nz1(t*2.9,12),.1+.3*nz1(t*3.3,15),1.4+.35*nz1(t*3.5,13))
        setv(s.mg,E=1.0*beams*(1+.22*nz1(t*9,4))); setv(s.mc,E=1.0*beams*(1+.22*nz1(t*8.3,9)))
        for o,x,y,z in s.beams:
            o.hide_render=beams<.01; d=Vector((x,y,z))-Vector((s.inG if x<0 else s.inC).location); d.normalize(); o.rotation_quaternion=d.to_track_quat('Z','Y')
        for (o,m),k in zip(s.pil,(0,5)): o.hide_render=pillar<.01; setv(m,E=.42*max(0,pillar)*(1+.15*nz1(t*7,k)))
    def shake(s,t,amp=1.,hop=0.):
        s.pivot.rotation_euler=(math.radians(1.2*amp*nz1(t*19,1)),math.radians(2.1*amp*nz1(t*17,5)),math.radians(2.2*amp*nz1(t*14,9))); s.pivot.location=(.030*amp*nz1(t*21,3),0,hop)
    def tint(s,al):
        """light inside the open box takes the colour of the answer; None = both"""
        a,b=(GOLDC,CYANC) if al is None else (GOLDC,GOLDC) if al else (CYANC,CYANC); s.inG.data.color=a; s.inC.data.color=b
        for m,c in ((s.pil[0][1],a),(s.pil[1][1],b),(s.mg,a),(s.mc,b)): [setattr(n.inputs[0],'default_value',tuple(c)+(1,)) for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission']
def sky(K=12.):
    """extra daylight for the cheerful shots: a wash on the far wall and a heavenly shaft on the box"""
    w=area('wash',(0,3,13),(0,15,5),9.,0,(1,.80,.55)); o,m=beam('halo',(.9,1.6,11.5),(-.09,-.15,-1),11.6,1.0,2.5,(1.,.86,.62),0.); return w,o,m
KN=12.; FL=.057      # nesting factor, floor thickness of a box
Z1=-FL*KN; Z2=Z1-FL*KN*KN
