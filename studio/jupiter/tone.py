import numpy as np
def tone(a,ex=1.):
    x=np.maximum(np.nan_to_num(a),0)*ex*.72; m=np.array([[.842,.078,.080],[.042,.878,.080],[.042,.078,.880]]); x=x@m.T
    y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1); mi=np.linalg.inv(m); y=np.clip(y@mi.T,0,1); l=(y@np.array([.2126,.7152,.0722]))[...,None]; y=np.clip(l+(y-l)*1.05,0,1); return (np.clip(y,0,1)**(1/2.2)*255+.5).astype(np.uint8)
