import numpy as np, cv2
W,H=1080,1920; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.06-.30*(((xx-W/2)/(W*.66))**2+((yy-H*.47)/(H*.64))**2),.62,1.)[...,None]
def shoot(art,gl,cam,hud=None,flash=0.,glitch=0,vig=1.,an=0.):
    """art canvas -> 1080x1920 through a camera; art pixels stay square and crisp at any zoom"""
    cx,cy,z=cam; k=4; a=np.clip(art,0,255).astype(np.uint8); up=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); s=4*z/k; c,q=np.cos(an)*s,np.sin(an)*s; M=np.array([[c,-q,540-(c*cx*k-q*cy*k)],[q,c,960-(q*cx*k+c*cy*k)]],np.float32); im=cv2.warpAffine(up,M,(W,H),flags=cv2.INTER_LINEAR if s<2.2 else cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    im*=(1-(1-VIG)*vig)
    L=a.max(2).astype(np.float32); src=a.astype(np.float32)*np.maximum(gl,np.clip((L-236)/19.,0,1)*.16)[...,None]
    if src.max()>4: b=cv2.GaussianBlur(src,(0,0),3.)*.75+cv2.GaussianBlur(src,(0,0),10.)*.8; M2=M.copy(); M2[:,:2]*=k; b=cv2.warpAffine(b,M2,(W,H),flags=cv2.INTER_LINEAR); im=255-(255-im)*(1-np.clip(b/255.,0,1))
    if flash: im+=(255-im)*flash
    im=np.clip(im,0,255).astype(np.uint8)
    if glitch:
        r=np.random.default_rng(glitch)
        for _ in range(7): y=int(r.integers(0,H-60)); h=int(r.integers(8,60)); im[y:y+h]=np.roll(im[y:y+h],int(r.integers(-90,90)),1); 
        im[...,0]=np.roll(im[...,0],8,1); im[...,2]=np.roll(im[...,2],-8,1)
    return hud.over(im) if hud is not None else im
