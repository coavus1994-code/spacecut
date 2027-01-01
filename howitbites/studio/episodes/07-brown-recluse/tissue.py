import numpy as np, numba as nb
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
U,H=250,640; rng=np.random.default_rng(7)
# material ids
M_CORN,M_EPI,M_NUC,M_BASE,M_DERM,M_CAP,M_ART,M_VEIN,M_FAT,M_NERV=range(10)
LX,LY=-.62,-.60 # light from the top left
def smooth_noise(n,s,a,r=rng): x=gaussian_filter1d(r.normal(size=n+200),s)[100:n+100]; return x/np.abs(x).max()*a
@nb.njit(cache=True)
def tube(mat,sh,tid,ts,tl,P,rad,m,idn,outline=1.25,soft=0.):
    H,U=mat.shape; n=len(P); S=np.zeros(n)
    for i in range(1,n): S[i]=S[i-1]+np.hypot(P[i,0]-P[i-1,0],P[i,1]-P[i-1,1])
    x0=max(0,int(P[:,0].min()-rad.max()-3)); x1=min(U,int(P[:,0].max()+rad.max()+4)); y0=max(0,int(P[:,1].min()-rad.max()-3)); y1=min(H,int(P[:,1].max()+rad.max()+4))
    for y in range(y0,y1):
        for x in range(x0,x1):
            bd=1e9; bs=0.; br=1.; bl=0.; bx=0.; by=0.; bo=0.
            for i in range(n-1):
                ax,ay=P[i]; dx=P[i+1,0]-ax; dy=P[i+1,1]-ay; L2=dx*dx+dy*dy+1e-9; t=((x-ax)*dx+(y-ay)*dy)/L2; t=min(1.,max(0.,t)); qx=x-ax-dx*t; qy=y-ay-dy*t; d=np.hypot(qx,qy); r=rad[i]+(rad[i+1]-rad[i])*t
                if d-r<bd: bd=d-r; br=r; bs=S[i]+(S[i+1]-S[i])*t; bx=qx/max(r,.5); by=qy/max(r,.5); bo=(dx*qy-dy*qx)/np.sqrt(L2)/max(r,.5)
            if bd<0.2:
                z=np.sqrt(max(0.,1-bx*bx-by*by)); l=.5*z+(-.62*bx-.60*by)*.62+.18; k=int(1.05+l*6.0+.22*np.sin(bs*.55+idn)*np.sin(bs*.21+idn*2.)); k=max(1,min(7,k)); mat[y,x]=m; sh[y,x]=k; tid[y,x]=idn; ts[y,x]=bs; tl[y,x]=bo
            elif bd<outline+.2 and mat[y,x]!=m: mat[y,x]=m; sh[y,x]=0; tid[y,x]=idn; ts[y,x]=bs; tl[y,x]=9.
def spline(p,n=14):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[q[-2][None]])
def build():
    yy,uu=np.mgrid[0:H,0:U].astype(np.float32); mat=np.full((H,U),M_DERM,np.uint8); sh=np.full((H,U),2,np.uint8); cid=np.full((H,U),-1,np.int32); tid=np.full((H,U),-1,np.int16); ts=np.zeros((H,U),np.float32); tl=np.full((H,U),9.,np.float32)
    # -- rete ridges
    yc=[]; y=-20.
    while y<H+40: yc.append(y); y+=46+rng.uniform(-6,7)
    yc=np.array(yc); hgt=rng.uniform(24,33,len(yc)); wid=rng.uniform(12.5,16,len(yc)); Y=np.arange(H)
    E=67+smooth_noise(H,7,2.2)+smooth_noise(H,1.6,1.1)
    for c,h,w in zip(yc,hgt,wid): E-=h*np.exp(-np.abs((Y-c)/w)**2.6)
    C=12.5+smooth_noise(H,5,1.5) # corneum depth
    # -- dermis: collagen strokes over a dark ground
    g=gaussian_filter(rng.normal(size=(H,U)),5); g/=g.std(); sh[:]=np.clip(2.0+g*.55+.3,1,3)
    for k in range(3000):
        x=rng.uniform(34,150); y=rng.uniform(0,H); a=rng.normal(.55 if rng.random()<.6 else -.7,.45); L=rng.uniform(4,15); c=rng.normal(0,.09); v=rng.choice([3,4,5,5]); x0=x;y0=y
        for s in range(int(L)):
            i,j=int(y),int(x)
            if 0<=i<H and 0<=j<U:
                sh[i,j]=v+(s%5==2); 
                if i+1<H: sh[i+1,j]=1
            x+=np.cos(a); y+=np.sin(a); a+=c
    for k in range(420): i,j=rng.integers(1,H-1),rng.integers(36,150); sh[i,j]=7 if k%4==0 else 6
    # -- epidermal cells
    sd=[]; row=0; u=9.
    while u<80:
        st=9.4 if u>22 else 11.5; y=(row%2)*st*.5-10
        while y<H+10: sd.append((u+rng.normal(0,1.0),y+rng.normal(0,1.15))); y+=st
        u+=8.0 if u>20 else 5.6; row+=1
    sd=np.array(sd); wy=np.ones(len(sd)); tr=cKDTree(sd); m=(uu>=C[:,None])&(uu<E[:,None]); q=np.stack([uu[m],yy[m]],-1)+np.stack([rng.normal(0,.22,m.sum()),rng.normal(0,.22,m.sum())],-1); d,ix=tr.query(q,k=2)
    s=sd[ix[:,0]]; rx=(q[:,0]-s[:,0])/5.0; ry=(q[:,1]-s[:,1])/5.2; gap=(d[:,1]-d[:,0]); tone=rng.choice([-1,0,0,0,1],len(sd))[ix[:,0]]
    lit=(LX*rx+LY*ry); k=3.6+tone*.55+lit*2.2+ (1-np.clip(rx**2+ry**2,0,1))*.35; k=np.clip(np.round(k),2,6); k[(gap<1.25)]=1; e=(gap>=1.25)&(gap<2.9)&(lit>.28); k[e]=np.minimum(7,k[e]+1); e=(gap>=1.25)&(gap<2.9)&(lit<-.3); k[e]=2
    mat[m]=M_EPI; sh[m]=k.astype(np.uint8); cid[m]=ix[:,0]
    # nuclei
    nr=np.where(sd[:,0]>20,2.35,1.6)+rng.uniform(-.25,.45,len(sd)); nx=(q[:,0]-s[:,0]-.5)/nr[ix[:,0]]; ny=(q[:,1]-s[:,1]-.4)/(nr[ix[:,0]]*1.05); r2=nx**2+ny**2; n=r2<1; yy_=q[:,1].round().astype(int)
    a=np.where(m); o=(a[0][n],a[1][n]); mat[o]=M_NUC; sh[o]=np.clip(2.1+(LX*nx[n]+LY*ny[n])*2.2,1,4).astype(np.uint8)
    # -- corneum: flakes laid along the surface
    for y in range(H):
        for x in range(int(np.ceil(C[y]))+1):
            if x<C[y]: pass
    m=uu<C[:,None]; lay=np.floor((uu+1.2*np.sin(yy*.07+uu*.3)+np.array([smooth_noise(H,9,.9)]).T)/2.25); off=(lay*37)%23; seg=np.floor((yy+off*3)/(13+(lay*7)%9)); h=np.modf(np.sin(seg*12.9898+lay*78.233)*43758.5453)[0]; h=np.abs(h)
    k=6.2-uu*.20+(h-.5)*2.2; ed=((uu+1.2*np.sin(yy*.07+uu*.3))/2.25)%1; k-=(ed>.62)*1.5; k-=(((yy+off*3)/(13+(lay*7)%9))%1<.07)*1.4; mat[m]=M_CORN; sh[m]=np.clip(k,1,7)[m].astype(np.uint8); cid[m]=-2
    sh[:,0][sh[:,0]<6]=6
    # -- basement membrane: dark line, then a light stitched line
    for y in range(H):
        e=E[y]
        for x in range(int(e)-1,int(e)+6):
            if 0<=x<U:
                dd=min(np.hypot(x-E[j],y-j) for j in range(max(0,y-7),min(H,y+8))) * (1 if x>=e else -1)
                if 0<=dd<1.6: mat[y,x]=M_BASE; sh[y,x]=0; cid[y,x]=-1
                elif 1.6<=dd<2.6: mat[y,x]=M_BASE; sh[y,x]=5 if (y//2)%2 else 3; cid[y,x]=-1
                elif 2.6<=dd<4.: mat[y,x]=M_BASE; sh[y,x]=1; cid[y,x]=-1
    # -- fat
    F=[]; 
    for r in (13.,11.,9.5,8.,6.5,5.,3.8):
        for k in range(2600):
            x=rng.uniform(148,U+10); y=rng.uniform(-10,H+10); rr=r*rng.uniform(.88,1.1)
            if x-rr<141+5*np.sin(y*.05)+4*np.sin(y*.13+1): continue
            if all((x-a)**2+(y-b)**2>(rr+c)**2*.70 for a,b,c in F): F.append((x,y,rr))
    F=np.array(F); d,ix=cKDTree(F[:,:2]).query(np.stack([uu.ravel(),yy.ravel()],-1),k=10); rr=F[ix,2]; z=1-(d/rr)**2; z=np.where(z>0,np.sqrt(np.maximum(z,0))*rr,-1e3); b=z.argmax(1); I=np.arange(len(b)); zz=z[I,b]; f=F[ix[I,b]]; ok=(zz>-1)&(uu.ravel()>138)
    nx=(uu.ravel()-f[:,0])/f[:,2]; ny=(yy.ravel()-f[:,1])/f[:,2]; nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); l=.45*nz+(LX*nx+LY*ny)*.66+.12; rim=(1-np.sqrt(nx*nx+ny*ny))*f[:,2]
    k=np.clip(np.round(1.2+l*5.6),1,6); hl=((nx+.38)**2+(ny+.42)**2)<.032; k[hl]=7; k[rim<1.05]=0; k[(rim>=1.05)&(rim<2.3)&((nx*.6+ny*.6)>.35)]=3
    bgm=(uu>143+5*np.sin(yy*.05)+4*np.sin(yy*.13+1)); mat[bgm]=M_FAT; sh[bgm]=0; ok=ok.reshape(H,U)&(uu>138); mat[ok]=M_FAT; sh[ok]=k.reshape(H,U)[ok].astype(np.uint8)
    # -- vessels. ids: 0..n loops, 100 artery, 101 vein, 200+ nerves
    art=spline([(121+5*np.sin(y*.021)+2*np.sin(y*.06),y) for y in range(-20,H+40,20)],8); vei=spline([(134+4*np.sin(y*.019+.7)+2.2*np.sin(y*.05),y) for y in range(-20,H+40,20)],8)
    paths={}
    nid=0
    def ner(p,r,i): P=spline(p,10); tube(mat,sh,tid,ts,tl,P,np.linspace(r,r*.62,len(P)),M_NERV,i,1.1); paths[i]=P
    for q_,(c,h,w) in enumerate(zip(yc,hgt,wid)):
        if c<-30 or c>H+30: nid+=1; continue
        top=67-h+9; j=lambda a:rng.uniform(-a,a)
        a=(7,11,5,9)[q_%4]; b=(13,8,15,10)[q_%4]; top+=(0,5,2,8)[q_%4]; P=spline([(121,c-16+j(4)),(105,c-a-4+j(4)),(92,c-a+3+j(3)),(78,c-10+j(3)),(64,c-6.5+j(1)),(top+4,c-5),(top,c),(top+4,c+5),(62,c+6.5+j(1)),(75,c+6+j(3)),(90,c+b+j(3)),(107,c+b-2+j(4)),(122,c+18+j(4))],9); r=2.7+1.2*np.clip((P[:,0]-62)/50,0,1)+.35*np.sin(np.arange(len(P))*.5)
        if q_%2: Q=spline([P[78],P[78]+(9,(-1)**q_*9),P[78]+(20,(-1)**q_*10+j(3)),(122,P[78][1]+(-1)**q_*6)],8); tube(mat,sh,tid,ts,tl,Q,np.full(len(Q),1.9),M_CAP,60+nid)
        tube(mat,sh,tid,ts,tl,P,r,M_CAP,nid); paths[nid]=P; nid+=1
    ner([(U-6,330),(178,322),(150,300),(118,292),(98,300),(84,290),(73,296)],2.4,200); ner([(118,292),(100,276),(88,268),(77,262)],1.7,201); ner([(98,300),(88,316),(76,322)],1.5,202)
    ner([(U-6,120),(170,128),(140,118),(108,124),(90,112),(76,116)],2.1,203); ner([(U-4,520),(172,500),(138,506),(104,492),(84,498),(74,490)],2.1,204)
    tube(mat,sh,tid,ts,tl,art,np.full(len(art),5.4),M_ART,100); tube(mat,sh,tid,ts,tl,vei,np.full(len(vei),5.0),M_VEIN,101)
    return dict(mat=mat,sh=sh,cid=cid,tid=tid,ts=ts,tl=tl,sd=sd.astype(np.float32),E=E.astype(np.float32),C=C.astype(np.float32),yc=yc,paths=paths)
if __name__=='__main__':
    import cv2,pal,time
    t=time.time(); T=build(); print(time.time()-t); P=np.stack([pal.CORN,pal.EPI,pal.NUC,pal.EPI,pal.DERM,pal.RED,pal.RED,pal.VEIN,pal.FAT,pal.NERV]); im=P[T['mat'],T['sh']]; im=np.concatenate([np.full((H,80,3),pal.AIR),im],1)
    v=im[80:560,0:270]; cv2.imwrite('t.png',cv2.resize(v[...,::-1],None,fx=3,fy=3,interpolation=0))
