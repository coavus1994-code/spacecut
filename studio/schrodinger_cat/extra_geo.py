import numpy as np
from sdf import *
def cushion(p):
    x,y,z=np.abs(p[...,0]),np.abs(p[...,1]),p[...,2]-.125; r=np.sqrt(x*x+y*y); a=np.arctan2(p[...,1],p[...,0]); R=.60; h=.125*np.clip(1-(r/R)**3.2,0,1)**.55*(1+.05*np.cos(10*a)*np.clip(r/R,0,1)**2)+.004
    d=(np.abs(z)-h)*.55; d=smax(d,(r-R)*.8,.02); piping=np.sqrt((r-R+.005)**2+z**2)-.024; dim=.050*np.exp(-(r/.06)**2); d=d+dim*.6; return smin(d,piping,.008)
v,f=mesh(cushion,(-.72,-.72,-.06),(.72,.72,.30),.012); r=np.hypot(v[:,0],v[:,1]); a=np.arctan2(v[:,1],v[:,0]); s=np.exp(-((np.sqrt((r-.595)**2+(v[:,2]-.125)**2)-.02)/.010)**2)*(r>.565)
np.savez_compressed('geo/extra.npz',cuv=v,cuf=f,cus=s.astype(np.float32)); print(len(v))
