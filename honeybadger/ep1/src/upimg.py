import sys,torch,cv2,re
src=open('/home/claude/hb/up.py').read().split("src,dst,W,H")[0];exec(src)
for f in sys.argv[1:]:
    i=cv2.imread(f);out=None
    with torch.inference_mode():
        # tiles
        import numpy as np
        H,W=i.shape[:2];res=np.zeros((H*4,W*4,3),np.uint8);T=448;P=12
        for y in range(0,H,T):
            for x in range(0,W,T):
                y0,x0=max(0,y-P),max(0,x-P);y1,x1=min(H,y+T+P),min(W,x+T+P)
                q=m(torch.from_numpy(i[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1)
                q=(q*255).byte().permute(1,2,0).numpy()[:,:,::-1]
                ye,xe=min(H,y+T),min(W,x+T)
                res[y*4:ye*4,x*4:xe*4]=q[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4]
    cv2.imwrite(f.replace('.png','_u.png'),cv2.resize(res,(2880,1620),interpolation=cv2.INTER_AREA));print(f)
