"""python comp2.py v a b out | s out.jpg i1,i2.. cols scale"""
import sys,os,cv2,numpy as np,math
import comp as C, tl
from comp import W,H,ss,lerp,back,paste,text,GOLD,GREEN,FT,FB
D='fr'; D3='fr3'
def load3(k,l):
    for q in(l,l-1,l+1,l-2,l+2,l-3,l+3):
        p=f'{D3}/{k}_{q:03d}.jpg'
        if os.path.exists(p): return p
    # preview fallback
    import glob; c=[(abs(int(p[-7:-4])-l),p) for p in glob.glob(f'out/n/{k}_*.png')]; return min(c)[1]
HEAT=[(255,206,60),(255,150,40),(255,84,40)]
def hot(u): u=min(1,max(0,u))*2; i=min(1,int(u)); return tuple(int(lerp(HEAT[i][c],HEAT[i+1][c],u-i)) for c in range(3))
def new(i,k,l):
    im=np.ascontiguousarray(cv2.imread(load3(k,l))[...,::-1])
    if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    dt,j,gp=tl.since(k,l) if k!='r1' else (99.,-1,20.); hit=math.exp(-dt/1.9)*min(1,gp/4.) if j>=0 else 0; den=max(0,1-gp/2.6) if j>=0 else 0; J=len(tl.BT[k]) if k!='r1' else 1; rg=np.random.default_rng(l)
    end=k in('r3','r4','r5','r6') and l>tl.LEAD[k]+tl.BT[k][-1]+.5
    if end: hit=0; den=0
    dy=165*ss((l-2)/9)*(1-ss((l-94)/17)) if k=='r2' else 0; z=1+.022*hit+.006*den; ox,oy=(rg.normal(size=2)*3.2*den) if den else (0,0)
    if z!=1 or dy or den: M=np.float32([[z,0,540*(1-z)+ox],[0,z,850*(1-z)+oy+dy]]); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if dy>1:   # clean sky above the shifted picture
        t=int(math.ceil(850*(1-z)+oy+dy)); r=np.sort(np.stack([np.roll(im[t+2],q,0) for q in range(-60,61,6)]),0)[7]; r=cv2.GaussianBlur(r[None],(0,0),sigmaX=26,sigmaY=.1)[0]
        f=np.linspace(0,1,24)[:,None,None]; im[:t]=r[None]; im[t:t+24]=(im[t:t+24]*f+r[None]*(1-f)).astype(np.uint8)
    if k=='r2' and l>142 and l<149:   # rewind look
        q=[cv2.resize(cv2.imread(load3(k,g))[...,::-1],(W,H)) for g in(l-1,l+1)]; im=cv2.addWeighted(im,.62,cv2.addWeighted(q[0],.5,q[1],.5,0),.38,0); im=np.ascontiguousarray(np.dstack([np.roll(im[...,0],-9,1),im[...,1],np.roll(im[...,2],9,1)]))
    im=C.grade(im,-1); g=.16*hit
    if k=='r1' and l in(35,36,37,38): g={35:.5,36:.9,37:.6,38:.3}[l]
    if k in('r5','r6') and not end: g+=(.14 if k=='r5' else .22)*ss((l-tl.LEN[k]+34)/30)
    if g>.01: im=cv2.convertScaleAbs(im,alpha=1+g,beta=10*g)
    if i==30: im=cv2.addWeighted(im,.28,np.full_like(im,255),.72,0)
    if 31<=i<35: q=[1.1,.8,.45,.2][i-31]; im=cv2.convertScaleAbs(im,alpha=1+q,beta=14*q)
    if k=='r1': fo=45+l*.5 if l<30 else 60+(l-30)*.7; C.titles(im,999,fo); return im
    a=C.R[k]
    if k=='r2':
        n=0 if j<0 else j+1; done=n>=10; ld=tl.LEAD[k]+tl.BT[k][-1]; C.chips(im,(182+l-ld) if done else 140,k); up=12*ss((l-3)/9)*(1-ss((l-94)/17))
        if done: p=1+.20*math.exp(-(l-ld)/3.5); paste(im,text('10 CUTS',FT,176,GREEN,8,(4,38,22),(40,200,110)),W/2,310-up,p)
        else: paste(im,text('10 CUTS',FT,176,(255,255,255),8,(10,12,34)),W/2,310-up,back((l+1)/8,1.6)*(1+.05*hit))
        if l>141: paste(im,text('<< REWIND',FB,54,(170,215,255),6,(10,12,34)),W/2,424,1,.95 if l%4<3 else .5)
        elif done and l>ld+5: paste(im,text('= 11 SLICES',FB,56,(255,255,255),6,(10,12,34)),W/2,424-1.5*up,back((l-ld-5)/8))
        elif not done: paste(im,text(f'{n} / 10',FB,56,GOLD,5,(24,14,4)),W/2,428-1.5*up,1+.30*hit)
        return im
    n=C.N[k]; C.chips(im,a[0]+l*.1,k); sz=dict(r3=170,r4=156,r5=148,r6=134)[k]; paste(im,text(f'{n:,} CUTS',FT,sz,(255,255,255),8,(10,12,34)),W/2,310+(rg.normal()*3*den),back((l+1)/8,1.6)*(1+.045*hit+.02*den))
    if l>=tl.LEAD[k]-3:
        v=0 if j<0 else min(n,max(j+1,round(n**(j/(J-1))))); u=0 if j<0 else j/(J-1); s=1+.28*hit+.10*den*abs(math.sin(l*1.7))
        paste(im,text(f'{v:,}',FT,int(88+44*u)//4*4,hot(u*1.05),6,(30,10,4)),W/2+rg.normal()*2.5*den,452,s)
    return im
def frame(i):
    s=tl.SEQ[i]
    if s[0]=='h': return C.frame(D,s[1])
    if s[0]=='o': return C.frame(D,s[1]-C.OFF)
    return new(i,s[1],s[2])
if __name__=='__main__':
    if sys.argv[1]=='s':
        sc=float(sys.argv[5]); ims=[cv2.resize(frame(int(x)),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for x in sys.argv[3].split(',')]; c=int(sys.argv[4])
        while len(ims)%c: ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[q:q+c]) for q in range(0,len(ims),c)])[...,::-1],[1,92])
    else:
        o=open(sys.argv[4],'wb')
        for i in range(int(sys.argv[2]),int(sys.argv[3])): o.write(frame(i).tobytes())
