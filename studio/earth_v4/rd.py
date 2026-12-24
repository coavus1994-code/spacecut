import ctypes, numpy as np, math, cv2
L=ctypes.CDLL('/home/claude/ev4/er.so'); L.init(b'/home/claude/ev4/data')
GW,GH=360,640
fp=ctypes.POINTER(ctypes.c_float); up=ctypes.POINTER(ctypes.c_uint8)
def cam(target,az,el,dist,focal,cx=180,cy=330,roll=0,far=None,stp=.92,near=None):
    az,el=math.radians(az),math.radians(el); T=np.array(target,float)
    d=np.array([math.cos(el)*math.sin(az),math.sin(el),math.cos(el)*math.cos(az)])
    f=-d; r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    if roll: c,s=math.cos(math.radians(roll)),math.sin(math.radians(roll)); r,u=r*c+u*s,-r*s+u*c
    pos=T+d*dist
    return dict(pos=pos,r=r,u=u,f=f,fo=focal,cx=cx,cy=cy,far=far or dist+4,stp=stp,near=near if near is not None else max(.02,dist-3.4))
def proj(c,p):
    q=np.asarray(p,float)-c['pos']; z=q@c['f']
    return c['cx']+q@c['r']/z*c['fo'], c['cy']-q@c['u']/z*c['fo'], z
def render(sc,c,prm,sun):
    a=np.array([*c['pos'],*c['r'],*c['u'],*c['f'],c['fo'],c['cx'],c['cy'],c['far'],c['stp'],c['near']],np.float32)
    P=np.zeros(64,np.float32)
    for k,v in prm.items(): P[k]=v
    P.setflags(write=True)
    if 20 not in prm: P[20],P[21],P[22]=c['cx'],c['cy'],380
    s=np.array(sun,np.float32); rgb=np.zeros((GH,GW,3),np.uint8); i=np.zeros((GH,GW),np.uint8); e=np.zeros((GH,GW),np.uint8); d=np.zeros((GH,GW),np.float32)
    L.render(sc,a.ctypes.data_as(fp),P.ctypes.data_as(fp),s.ctypes.data_as(fp),rgb.ctypes.data_as(up),i.ctypes.data_as(up),e.ctypes.data_as(up),d.ctypes.data_as(fp),0,GH)
    return rgb,i,e,d
