import numpy as np, numba as nb, pal
from tissue import build,tube,spline,smooth_noise,U,H
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
CW,CH=350,640; S0=124; Y0=300; T=build(); rng=np.random.default_rng(21)
BASE=np.stack([pal.CORN,pal.EPI,pal.NUC,pal.EPI,pal.DERM,pal.RED,pal.RED,pal.VEIN,pal.FAT,pal.NERV]).astype(np.float32); ST=np.stack([pal.PALE,pal.BLUE,pal.NEC,pal.INFL,pal.GRAN,pal.NEW,pal.COLL,pal.CRUST]).astype(np.float32)
g=gaussian_filter(rng.normal(size=(H,U)),9); N1=(g/np.abs(g).max()).astype(np.float32); g=gaussian_filter(rng.normal(size=(H,U)),3.0); N2=g.argsort(None).argsort().reshape(H,U).astype(np.float32)/(H*U)
CR=rng.random(len(T['sd'])).astype(np.float32); Y=np.arange(H)
nz=smooth_noise(H,5,.10)+smooth_noise(H,1.5,.035); CMX=(75*np.maximum(0,(.99-nz*.9)**2-((Y-Y0)/62.)**2)**.66).astype(np.float32); CMX[CMX<=2.5]=0
# ---- what grows back: granulation ground, vessels, collagen, new skin cells
def bumps(st,rmp_lo=1):
    sd=[]; 
    for r in range(int(U/st)+2):
        for c in range(int(H/st)+2): sd.append((r*st*.9+rng.normal(0,.9),c*st+(r%2)*st*.5+rng.normal(0,.9)))
    sd=np.array(sd); yy,uu=np.mgrid[0:H,0:U]; d,ix=cKDTree(sd).query(np.stack([uu.ravel(),yy.ravel()],-1),k=2); s=sd[ix[:,0]]; rx=(uu.ravel()-s[:,0])/(st*.55); ry=(yy.ravel()-s[:,1])/(st*.55); gp=d[:,1]-d[:,0]; to=rng.choice([-1,0,0,1],len(sd))[ix[:,0]]
    k=3.3+to*.5+(-.62*rx-.6*ry)*2.2; k=np.clip(np.round(k),2,6); k[gp<1.2]=1; return k.reshape(H,U).astype(np.uint8),ix[:,0].reshape(H,U).astype(np.int32),sd.astype(np.float32),rx.reshape(H,U),ry.reshape(H,U),gp.reshape(H,U)
GR,_,_,_,_,_=bumps(6.6)
NK,NI,NS,nrx,nry,ngp=bumps(8.6); nuc=((nrx-.05)**2+(nry-.05)**2)<.17; NK=np.where(nuc,8,NK).astype(np.uint8)
def blank(): return np.zeros((H,U),np.uint8),np.zeros((H,U),np.uint8),np.full((H,U),-1,np.int16),np.zeros((H,U),np.float32),np.full((H,U),9.,np.float32)
GVm,GVs,GVi,GVt,GVl=blank(); GVp=[]
def nv(p,r,i): P=spline(p,10); tube(GVm,GVs,GVi,GVt,GVl,P,np.linspace(r,r*.7,len(P)),1,i,1.1); GVp.append(P)
j=lambda a:rng.uniform(-a,a)
for i,(y,tp) in enumerate(((252,34),(270,26),(288,24),(306,24),(325,26),(345,34))):
    s=(-1)**i; nv([(118,y+4*s),(98,y-7*s+j(3)),(80,y+5*s+j(3)),(62,y-5*s),(44,y+4*s),(tp,y-2*s),(tp-4,y+5*s),(tp+4,y+10*s),(tp+18,y+10*s),(56,y+13*s)],3.3,i)
    nv([(86,y+2*s),(76,y+11*s),(64,y+15*s),(52,y+9*s)],2.2,i+10)
GCm,GCs,GCi,GCt,GCl=blank(); GCo=np.full((H,U),9.,np.float32); GCp=[]
for i in range(46):
    y=rng.uniform(Y0-52,Y0+52); u=rng.uniform(28,70); a=rng.choice([1,-1])*rng.uniform(.9,1.5); L=rng.uniform(26,46); c=np.cos(a);s=np.sin(a); P=spline([(u-c*L/2+j(3),y-s*L/2),(u-c*L/5+4*(-1)**i,y-s*L/5+j(3)),(u+c*L/5-4*(-1)**i,y+s*L/5+j(3)),(u+c*L/2+j(3),y+s*L/2)],8)
    m0=GCi.copy(); tube(GCm,GCs,GCi,GCt,GCl,P,np.full(len(P),1.75),1,i,1.0); ch=GCi==i; GCo[ch]=(i/46.*.72+GCt[ch]/L*.25); GCp.append((P,i/46.*.72))
A=dict(T,N1=N1,N2=N2,CR=CR)
@nb.njit(cache=True,fastmath=True)
def skin(out,gl,um,mat,sh,cid,tid,ts,tl,sd,C,N1,N2,CR,BASE,ST,CMX,GR,NK,NI,NS,GVs,GVi,GVt,GVl,GCs,GCi,GCo,S,sw,b,op,ev,p,Y0):
    t,inf,nr,nA,ven,vA,vg,cp,rem,cool,fill,vlen,newA,scar=p; CH,CW=out.shape[:2]; Uw=mat.shape[1]; L=150.
    for y in range(CH):
        o=op[y]; do=(op[min(CH-1,y+2)]-op[max(0,y-2)])*.25; nn=1./np.sqrt(1+do*do); by=b[y]; db=(b[min(CH-1,y+3)]-b[max(0,y-3)])/6.
        for x in range(CW):
            q=x+.5-S[y]
            if q<0: um[y,x]=-1; continue
            if by>.6:
                if q<C[y]*.45: ur=q/.45
                elif q<C[y]*.45+by: # clear blister fluid, lit like a bubble
                    f=(q-C[y]*.45)/by; ny=-db*1.1; nx=-(1-f)*.9+.15; l=.52+(-.62*nx-.6*ny)*.42-f*.10; k=min(7,max(1,int(1.6+l*6.))); r=(.55+.45*((x*7+y*13)%11==0)); 
                    if f>.93 or f*by<1.: k=1
                    for j in range(3): out[y,x,j]=ST[1,k,j]*.34+ST[3,k,j]*.66
                    hh=((f-.34)**2)/.012+((y-Y0+b[int(Y0)]*.42)/5.)**2
                    if hh<1: out[y,x,0]=255;out[y,x,1]=236;out[y,x,2]=226
                    if (x*31+y*17)%83==0 and k<6: out[y,x,0]=255;out[y,x,1]=170;out[y,x,2]=150
                    um[y,x]=-2; continue
                else: ur=q-by
            else: ur=q
            Ls=L+sw[y]; ur=ur*L/Ls if ur<Ls else ur-sw[y]
            iu=int(ur)
            if iu>=Uw or iu<0: um[y,x]=-1; continue
            e=(ur-o)*nn
            if o>1.5 and e<0: um[y,x]=-1; continue
            ee=99.
            if ev[y]<900 and CMX[y]>0:
                ee=min(ur-CMX[y],9.) if ur>CMX[y]-2 else ev[y]+5*N1[y,iu]*3-ur
                if ee<0:
                    w=min(1.,max(0.,(ur-4)/60.)); out[y,x,0]=16+22*w; out[y,x,1]=6+2*w; out[y,x,2]=20+4*w; um[y,x]=-3; continue
            um[y,x]=ur; grown=fill>0 and ur<CMX[y]+1.5*N1[y,iu]*4 and CMX[y]>0 and not (N2[y,iu]<rem)
            if grown:
                k=int(GR[y,iu]); c=ST[4,k]; r0=c[0];r1=c[1];r2=c[2]
                gi=GCi[y,iu]
                if gi>=0 and GCo[y,iu]<cp:
                    k=int(GCs[y,iu]); c=ST[6,k]; r0=c[0];r1=c[1];r2=c[2]
                    if cp-GCo[y,iu]<.02: r0=255;r1=250;r2=225;gl[y,x]=.5
                vi=GVi[y,iu]
                if vi>=0 and GVt[y,iu]<vlen*(1. if vi<10 else 1.)-(0. if vi<10 else 30.) and not (gi>=0 and GCo[y,iu]<cp and (vi+gi)%2==0):
                    k=int(GVs[y,iu]); ph=(GVt[y,iu]-t*.55)%9.; k=k-2 if (((ph-2.)/1.9)**2+(GVl[y,iu]*1.25)**2<1 and k>2) else k; c=BASE[5,k]; r0=c[0];r1=c[1];r2=c[2]
                    if vlen-GVt[y,iu]<5 and vi<10 and k>1: r0=255;r1=190;r2=150; gl[y,x]=.55
                if newA>0 and ur<23+3*np.sin(y*.19)+12*N1[y,min(iu,Uw-1)]:
                    k=int(NK[y,iu]); 
                    if k==8: r0=150;r1=62;r2=112
                    else: c=ST[5,k]; r0=c[0];r1=c[1];r2=c[2]
                elif newA>0 and ur<26+3*np.sin(y*.19)+12*N1[y,min(iu,Uw-1)]: r0=92;r1=20;r2=44
            else:
                m=int(mat[y,iu]); k=int(sh[y,iu]); ci=cid[y,iu]; su=ur; sy=float(y); cr=.5
                if ci>=0: su=sd[ci,0]; sy=sd[ci,1]; cr=CR[ci]
                nzv=N1[y,iu] if ci<0 else N1[min(CH-1,max(0,int(sy))),min(Uw-1,max(0,int(su)))]
                dd=np.sqrt(((su-6)/70.)**2+((sy-Y0)/62.)**2)+.20*nzv+(cr-.5)*.10; n=min(1.,max(0.,(nr-dd)*2.6))*nA; di=np.sqrt((su/165.)**2+((sy-Y0)/165.)**2)+.16*nzv+(cr-.5)*.10; i=min(1.,max(0.,(inf-di)*2.4))
                if scar>0 and CMX[y]>0 and ur<CMX[y]+4: i=max(i,scar*.30); 
                if m>=5 and m<=7:
                    if n<.45: 
                        pr=10. if m==5 else 9.; bs=ts[y,iu]-t*(.55 if m==5 else 1.5)*(1 if m!=7 else -1); ph=bs%pr; j=int(bs//pr); of=0. if m==5 else ((j*37)%7-3)*.13; la=tl[y,iu]-of; rr=1.9 if m==5 else 2.6; d2=((ph-3.)/rr)**2+(la*(1.3 if m==5 else 1.75))**2
                        if k>2 and d2<1: k=max(2,k-2) if d2>.22 else max(2,k-1)
                        if i>.4 and k>1 and k<7: k+=0
                    else: k=max(0,k-1)
                c=BASE[m,k]; r0=c[0];r1=c[1];r2=c[2]
                if i>.02 and m!=9 and m!=7 and m!=6:
                    w=np.floor(i*5+.5)/5.*(.92 if m<4 else .55); c=ST[3,k if m!=4 else max(0,k-1)]; r0+=(c[0]-r0)*w;r1+=(c[1]-r1)*w;r2+=(c[2]-r2)*w
                if n>.02:
                    q3=n*3.; lo=int(min(2,q3)); fr=np.floor(min(1.,q3-lo)*3+.5)/3.; kk=k if m!=4 else max(0,k-1); a=ST[lo,kk]; w0=1. if lo>0 else fr
                    if lo<2: bb=ST[min(2,lo+1),kk]
                    else: bb=a
                    if lo==0: r0+=(a[0]-r0)*fr; r1+=(a[1]-r1)*fr; r2+=(a[2]-r2)*fr
                    else: z0=a[0]+(bb[0]-a[0])*fr; z1=a[1]+(bb[1]-a[1])*fr; z2=a[2]+(bb[2]-a[2])*fr; w1=.94 if m<5 else .80; r0+=(z0-r0)*w1; r1+=(z1-r1)*w1; r2+=(z2-r2)*w1
                if vA>0 and m!=0: # venom runs through the gaps between cells
                    dv=np.sqrt(((ur-22)/1.25)**2+((y-Y0)/1.0)**2)+14*N1[y,iu]+5*(N2[y,iu]-.5); v=(ven-dv)/14.
                    if v>0:
                        v=min(1.,v)*vA; gap=(m==1 and k<=1) or (m==4 and k<=3) or m==3
                        if gap: f=.75+.25*np.sin(t*.35+dv*.35); w=v*f; r0+=(150-r0)*w; r1+=(255-r1)*w; r2+=(70-r2)*w; gl[y,x]=max(gl[y,x],w*.75)
                        elif v<.35 and m<5: r0+=(214-r0)*.55; r1+=(255-r1)*.55; r2+=(120-r2)*.5; gl[y,x]=max(gl[y,x],.4*vA)
                        else: r0*=1-.25*v; r2*=1-.3*v
            if o>1.5:
                if e<1.3: r0=42;r1=8;r2=22
                elif e<2.7: r0=min(255,r0*1.1+52); r1=min(255,r1*1.1+34); r2=min(255,r2*1.1+30)
                elif e<5.5: r0*=.84;r1*=.80;r2*=.86
            if ee<1.4: r0=34;r1=6;r2=18
            elif ee<2.8: r0=min(255,r0*1.1+46); r1=min(255,r1*1.1+26); r2=min(255,r2*1.1+28)
            if cool>0: w=cool*max(0.,1-ur/105.)*max(0.,1-abs(y-Y0)/150.); w=np.floor(w*6+.5)/6; r0*=1-.42*w; r1=r1*(1-.10*w)+10*w; r2=min(255.,r2*(1+.22*w)+34*w)
            out[y,x,0]=r0;out[y,x,1]=r1;out[y,x,2]=r2
def draw(out,gl,**k):
    """k: t,inf,nr,nA,ven,vA,vg,cp,rem,cool,fill,vlen,newA,scar, sw,b,op arrays, dent"""
    sw=k.get('sw',np.zeros(CH)).astype(np.float32); b=k.get('b',np.zeros(CH)).astype(np.float32); op=k.get('op',np.zeros(CH)).astype(np.float32); ev=k.get('ev',np.full(CH,999.)).astype(np.float32); S=(S0+1.6*np.sin(Y*.021)+1.0*np.sin(Y*.057+1)-sw-b).astype(np.float32)
    p=tuple(float(k.get(q,0)) for q in 't inf nr nA ven vA vg cp rem cool fill vlen newA scar'.split()); um=np.empty((CH,CW),np.float32)
    skin(out,gl,um,T['mat'],T['sh'],T['cid'],T['tid'],T['ts'],T['tl'],T['sd'],T['C'],N1,N2,CR,BASE,ST,CMX,GR,NK,NI,NS,GVs,GVi,GVt,GVl,GCs,GCi,GCo,S,sw,b,op,ev,p,float(Y0)); return S,um
if __name__=='__main__':
    import cv2,time
    def air(): o=np.empty((CH,CW,3),np.float32); o[:]=pal.AIR; return o
    bell=lambda w,p=2.: np.exp(-np.abs((Y-Y0)/w)**p)
    V=[dict(),dict(sw=-20*bell(16),ven=34,vA=1,inf=.3),dict(sw=12*bell(70),ven=80,vA=.9,inf=.7,nr=.55,nA=1),dict(sw=14*bell(80),inf=.95,nr=1.12,nA=1,b=34*np.sqrt(np.maximum(0,1-((Y-Y0)/34.)**2))),
       dict(sw=9*bell(80),inf=.8,nr=1.1,nA=1,cool=1),dict(sw=4*bell(80),inf=.6,nr=1.05,nA=.6,op=CMX*.98),dict(inf=.5,op=np.minimum(CMX*.98,30),fill=1,vlen=70),dict(inf=.35,op=np.minimum(CMX*.98,24),fill=1,vlen=200,cp=.6),dict(inf=.2,op=np.minimum(CMX,24)*np.clip((20-np.abs(Y-Y0))/14,0,1),fill=1,vlen=200,cp=1,newA=1),dict(inf=.1,fill=1,vlen=200,cp=1,newA=1,rem=.5,scar=1)]
    I=[]; t0=time.time()
    for i,v in enumerate(V): o=air(); gl=np.zeros((CH,CW),np.float32); draw(o,gl,t=i*9.,**v); I.append(o[90:530,40:310])
    print(time.time()-t0); im=np.vstack([np.hstack(I[:5]),np.hstack(I[5:])]); cv2.imwrite('s.png',cv2.resize(np.clip(im,0,255).astype(np.uint8)[...,::-1],None,fx=1.4,fy=1.4,interpolation=cv2.INTER_AREA)); cv2.imwrite('s1.png',cv2.resize(np.clip(np.hstack([I[3],I[8]]),0,255).astype(np.uint8)[...,::-1],None,fx=3,fy=3,interpolation=0))
