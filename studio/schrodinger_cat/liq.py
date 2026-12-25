# precompute the liquid surface for each film frame (the PC's Blender has no numba/skimage)
import numpy as np, sys
from sim_flask import liquid_mesh
D=np.load('geo/smash.npz'); dp,rad=D['dp'],D['rad']; DT=1/600.
def tau(f):
    """film frame -> physical seconds since the smash (slow motion first, then faster)"""
    g=f-250; r=[.10*(1) if k<17 else .10+(.62-.10)*min(1,(k-17)/20.) for k in range(max(0,g))]; return sum(r)/30.
def at(t): x=min(t/DT,len(dp)-1.001); i=int(x); a=x-i; return dp[i]*(1-a)+dp[i+1]*a
def fac(t): return np.interp(t,[0,.05,.12,.25,.5],[1.18,1.18,.86,.60,.34])
K=slice(0,320)
if __name__=='__main__':
    o={}
    for f in range(250,315):
        v,fa=liquid_mesh(at(tau(f))[K],rad[K]*fac(tau(f)),h=.0145 if tau(f)>.1 else .0165); o[f'v{f}']=np.clip(np.round(v*8000),-32767,32767).astype(np.int16); o[f'f{f}']=fa.astype(np.uint16 if len(v)<65535 else np.int32)
    # frozen splash for the 'both' passage: a slow drift between two moments
    for k in range(12): v,fa=liquid_mesh(at(.030+.0022*k)[K],rad[K]*1.18,h=.0165); o[f'v{1000+k}']=np.clip(np.round(v*8000),-32767,32767).astype(np.int16); o[f'f{1000+k}']=fa.astype(np.uint16 if len(v)<65535 else np.int32)
    ks=sorted({int(k[1:]) for k in o}); half=[k for k in ks if k<276],[k for k in ks if k>=276]
    for i,h_ in enumerate(half): np.savez_compressed(f'geo/liq{i}.npz',**{c+str(k):o[c+str(k)] for k in h_ for c in 'vf'})
    print({f:(round(tau(f),3),len(o[f'v{f}'])) for f in (250,255,262,268,275,285,300,314)})
