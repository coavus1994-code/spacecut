# small pixel-art studio: shapes from points -> puffed-up form -> light -> a few colour steps -> dark outline
import numpy as np, cv2, numba as nb, pal
from tissue import spline
from scipy.ndimage import gaussian_filter
INK=np.array((16,10,24),np.float32); LD=np.array((-.60,-.62,.52))
def R(*h): # ramp from hex strings dark->light
    a=np.array([[int(q[i:i+2],16) for i in (0,2,4)] for q in h],np.float32); n=len(a)
    if n!=8: x=np.linspace(0,n-1,8); a=np.stack([np.interp(x,np.arange(n),a[:,j]) for j in range(3)],1)
    return a
class Cv:
    """RGBA art canvas"""
    def __init__(s,w,h): s.w,s.h=w,h; s.c=np.zeros((h,w,3),np.float32); s.a=np.zeros((h,w),bool); s.g=np.zeros((h,w),np.float32)
    def mask(s,pts,sm=True,n=10,closed=True):
        p=np.array(pts,float)
        if sm: q=np.vstack([p[-2:],p,p[:2]]); q=spline(q,n); p=q[n*2:-n-1]
        k=4; m=np.zeros((s.h*k,s.w*k),np.uint8); cv2.fillPoly(m,[np.round(p*k*16).astype(np.int32)],255,cv2.LINE_8,4); return cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_AREA)>127
    def ell(s,cx,cy,rx,ry,an=0): t=np.linspace(0,2*np.pi,40,endpoint=False); c,q=np.cos(an),np.sin(an); x=rx*np.cos(t);y=ry*np.sin(t); return s.mask(np.stack([cx+x*c-y*q,cy+x*q+y*c],1),False)
    def stroke(s,pts,w,sm=True,taper=None):
        p=spline(pts,10) if sm else np.array(pts,float); w=np.broadcast_to(np.asarray(w,float),(len(p),)) if np.ndim(w)==0 else np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(w)),w); k=4; m=np.zeros((s.h*k,s.w*k),np.uint8)
        for i in range(len(p)-1): cv2.line(m,tuple(np.round(p[i]*k).astype(int).tolist()),tuple(np.round(p[i+1]*k).astype(int).tolist()),255,max(1,int(round((w[i]+w[i+1])*.5*k))))
        return cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_AREA)>110
    def form(s,m,r,flat=.0,bias=0.,gain=1.,ld=LD,sig=None):
        """light level 1..7 (float) of a puffed shape; r = how far the roundness reaches in"""
        d=cv2.distanceTransform(np.pad(m,2).astype(np.uint8),cv2.DIST_L2,5)[2:-2,2:-2]; u=np.clip(d/r,0,1); z=np.sqrt(np.clip(1-(1-u)**2,0,1))*r*(1-flat); sg=sig or max(.8,r*.16); w=gaussian_filter(m.astype(np.float32),sg)+1e-3; z=gaussian_filter(z*m,sg)/w; gy,gx=np.gradient(z); n=np.sqrt(gx*gx+gy*gy+1); l=(-gx*ld[0]-gy*ld[1]+ld[2])/n; return 1.3+bias+(l*.5+.42)*5.6*gain
    def put(s,m,lv,ramp,ink=1,inkc=None,dith=.0,glow=0.,lo=1):
        """quantise and paste; ink = outline width drawn outside the shape"""
        if ink:
            k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ink+1,)*2); o=cv2.dilate(m.astype(np.uint8),k)>0; o&=~m; s.c[o]=INK if inkc is None else inkc; s.a|=o; s.g[o]=0
        yy,xx=np.mgrid[0:s.h,0:s.w]; l=lv+(((xx+yy)%2)-.5)*dith if dith else lv; k=np.clip(np.floor(l+.5),lo,7).astype(int); s.c[m]=ramp[k[m]]; s.a|=m; s.g[m]=glow
    def tint(s,m,c,w): m=m&s.a; s.c[m]+=(np.array(c,np.float32)-s.c[m])*w
    def line(s,pts,w,c,sm=True,only=None): m=s.stroke(pts,w,sm); m=m&(s.a if only is None else only); s.c[m]=c; return m
    def spr(s): ys,xs=np.where(s.a); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; return Spr(s.c[y0:y1,x0:x1],s.a[y0:y1,x0:x1],s.g[y0:y1,x0:x1],x0,y0)
class Spr:
    def __init__(s,c,a,g,x0=0,y0=0): s.c,s.a,s.g,s.x0,s.y0=c,a,g,x0,y0; s.h,s.w=a.shape
    def rot(s,an,px,py,sc=1.,sy=None,flip=False): # turn about a point given in the canvas the sprite was drawn on
        sy=sc if sy is None else sy; c,q=np.cos(an),np.sin(an); px-=s.x0; py-=s.y0; fx=-1. if flip else 1.; M=np.array([[c*sc*fx,-q*sy],[q*sc*fx,c*sy]]); cor=np.array([[-px,-py],[s.w-px,-py],[-px,s.h-py],[s.w-px,s.h-py]])@M.T; lo=np.floor(cor.min(0)).astype(int)-1; hi=np.ceil(cor.max(0)).astype(int)+2; w,h=(hi-lo).tolist()
        k=3; c3=cv2.resize(s.c,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); im=np.dstack([c3,cv2.resize(np.dstack([s.a.astype(np.float32),s.g]),None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)]); I=np.linalg.inv(M); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx+.5+lo[0]; Y=yy+.5+lo[1]; mx=((I[0,0]*X+I[0,1]*Y+px)*k-.5).astype(np.float32); my=((I[1,0]*X+I[1,1]*Y+py)*k-.5).astype(np.float32)
        r=cv2.remap(im[...,:3],mx,my,cv2.INTER_NEAREST,borderValue=0); r2=cv2.remap(im[...,3:],mx,my,cv2.INTER_NEAREST,borderValue=0); return Spr(r,r2[...,0]>.5,r2[...,1],int(lo[0]),int(lo[1]))
def paste(out,gl,s,x,y,clip=None,bright=None,alpha=1.):
    """put sprite so that its own (0,0) lands at x,y; offsets x0,y0 are added by the caller if wanted"""
    H,W=out.shape[:2]; x=int(round(x));y=int(round(y)); X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+s.w),min(H,y+s.h)
    if X1<=X0 or Y1<=Y0: return
    a=s.a[Y0-y:Y1-y,X0-x:X1-x]
    if clip is not None: a=a&clip[Y0:Y1,X0:X1]
    c=s.c[Y0-y:Y1-y,X0-x:X1-x][a]; o=out[Y0:Y1,X0:X1]
    if bright is not None: c=c+(np.array(bright[:3],np.float32)-c)*bright[3]
    o[a]=c if alpha==1. else o[a]*(1-alpha)+c*alpha
    g=gl[Y0:Y1,X0:X1]; g[a]=s.g[Y0-y:Y1-y,X0-x:X1-x][a]
@nb.njit(cache=True,fastmath=True)
def blob(out,gl,cx,cy,r,t,seed,ramp,nuc,lob=5.,amp=.16,nr=.44,sx=1.,sy=1.,an=0.,ink=1.4,glow=0.,um=None,lim=-9.):
    """a living cell: wobbling outline, light rim, big nucleus"""
    H,W=out.shape[:2]; m=int(r*1.5*max(sx,sy)+4); ca,sa=np.cos(an),np.sin(an)
    for y in range(max(0,int(cy)-m),min(H,int(cy)+m+1)):
        for x in range(max(0,int(cx)-m),min(W,int(cx)+m+1)):
            X=x-cx;Y=y-cy; q=(X*ca+Y*sa)/sx; w=(-X*sa+Y*ca)/sy; th=np.arctan2(w,q); R=r*(1+amp*np.sin(th*lob+seed+t*.11)+amp*.6*np.sin(th*(lob-2)-seed*2+t*.07)+amp*.35*np.sin(th*(lob*2+1)+seed*3-t*.16)); d=np.sqrt(q*q+w*w); e=R-d
            if e<-ink: continue
            if e<0: c=ramp[0]; out[y,x,0]=c[0]*.55;out[y,x,1]=c[1]*.55;out[y,x,2]=c[2]*.55; gl[y,x]=0; continue
            nx=q/R; ny=w/R; l=(-.6*nx-.62*ny); k=4.+l*1.5
            if e<1.6: k=6.4+l*1.2
            elif e<3.2: k=5.2+l*1.2
            k=min(7,max(2,int(k+.5))); c=ramp[k]
            n=np.sqrt(((q-r*.05)/(nr*1.06))**2+((w-r*.06)/nr)**2)/r; n*=1+.12*np.sin(th*3+seed)
            if n<1.: 
                kk=int(min(6,max(1,(3.2+(-.6*(q-r*.05)-.62*(w-r*.06))/(r*nr)*2.0)))); kk=1 if n>.86 else kk; c=nuc[kk]
                if abs(q+r*nr*.34)<1.2 and abs(w+r*nr*.40)<1.2: c=nuc[7]
            elif (int(x*13+y*7+seed*10)%41)==0 and e>4: c=ramp[7]
            elif (int(x*5+y*23+seed*17)%37)==0 and e>4: c=ramp[2]
            out[y,x,0]=c[0];out[y,x,1]=c[1];out[y,x,2]=c[2]; gl[y,x]=glow
