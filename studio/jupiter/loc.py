import moderngl,numpy as np,sys,time,cv2
from PIL import Image; import path as P
UN=['uCam','uF','uX','uY','uVel','uRes','uSun','uGeo','uL1','uL2','uFl']
Y7=P.state(216)['cam'][1]
def uni(s,W,H):
    L1Y,L2Y=Y7+112.,Y7+165.; sun=np.array(s['sun']); 
    return dict(uCam=(*s['cam'],s['t']),uF=(*s['F'],0),uX=(*s['X'],0),uY=(*s['Y'],0),uVel=(*s['vel'],.5/30),uRes=(W,H,s['fov'],0),uSun=(*(sun/np.linalg.norm(sun)),0),uGeo=(np.radians(s['lat']),np.radians(140.),0,0),uL1=(-9.,L1Y,-40.,s['f1']),uL2=(44.,L2Y,-26.,s['seed']),uFl=(s['f2'],0,0,0))
if __name__=='__main__':
    F=[int(x) for x in sys.argv[1].split(',')]; W=int(sys.argv[2]); H=W*16//9; spp=int(sys.argv[3]); out=sys.argv[4]; col=int(sys.argv[5])
    c=moderngl.create_standalone_context(backend='egl'); z=np.load('jnoise.npz')
    def t3(a): t=c.texture3d(a.shape[:3][::-1],4,(np.ascontiguousarray(a.transpose(2,1,0,3)).astype('f4')/65535).astype('f4').tobytes(),dtype='f4'); t.filter=(moderngl.LINEAR,)*2; return t
    def t2(p,w): im=Image.open(p).convert('RGB').resize((w,w//2)); t=c.texture(im.size,3,im.tobytes()); t.filter=(moderngl.LINEAR,)*2; return t
    T=dict(tBase=t3(z['b']),tDet=t3(z['d']),tMap=t2('8k_jupiter.jpg',4096),tStar=t2('8k_stars_milky_way.jpg',4096)); w_=np.load('jswirl.npz')['s']; q=c.texture(w_.shape[:2],4,(w_.astype('f4')/65535).tobytes(),dtype='f4'); q.filter=(moderngl.LINEAR,)*2; T['tSw']=q
    src='#version 430\n'+''.join(f'uniform vec4 {u};\n' for u in UN)+'uniform sampler3D tBase,tDet; uniform sampler2D tMap,tStar,tSw; uniform int spp; out vec4 o;\n'+('#define OFF vec2(%s)\n'%sys.argv[6] if len(sys.argv)>6 else '')+open('jup.glsl').read()+'\nvoid main(){vec2 px=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y)-.5; vec3 c=vec3(0.); for(int i=0;i<spp;i++) c+=min(shade(px,float(i)),vec3(12.)); o=vec4(c/float(spp),1.);}'
    pr=c.program(vertex_shader='#version 430\nin vec2 p; void main(){gl_Position=vec4(p,0,1);}',fragment_shader=src); vao=c.vertex_array(pr,[(c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','p')]); fb=c.framebuffer([c.texture((W,H),4,dtype='f4')]); L=[]
    for i,(k,t) in enumerate(T.items()): t.use(i); pr[k]=i
    pr['spp']=spp
    for f in F:
        t0=time.time(); fb.use(); fb.clear()
        for k,v in uni(P.state(f),W,H).items():
            if k in pr: pr[k]=tuple(float(x) for x in v)
        vao.render(); a=np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(H,W,4)[::-1,:,:3]; from tone import tone; L.append(tone(a)); print(f,round(time.time()-t0,1),P.state(f)['cam'],flush=True)
    while len(L)%col: L.append(L[0]*0)
    im=np.vstack([np.hstack(L[k:k+col]) for k in range(0,len(L),col)]); cv2.imwrite(out,im[...,::-1])
