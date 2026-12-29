# digits of the marquee sign: outline polygons (stroke round a centreline) + bulb positions
import numpy as np, json, math
from shapely.geometry import LineString
from shapely.ops import unary_union
def arc(cx,cy,rx,ry,a,b,n=40): t=np.radians(np.linspace(a,b,n)); return [(cx+rx*math.cos(x),cy+ry*math.sin(x)) for x in t]
def bez(p,n=40):
    t=np.linspace(0,1,n)[:,None]; p=np.array(p,float); return [tuple(x) for x in (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]]
C={'2':[arc(0,.925,.305,.305,168,-38)+[(-.300,.13),(.320,.13)]],
   '0':[arc(0,.68,.300,.55,90,450,80)],
   '7':[[(-.315,1.225),(.315,1.225)]+bez([(.315,1.225),(.12,.90),(-.04,.55),(-.09,.12)],30)[1:]],
   '6':[bez([(.235,1.22),(-.02,1.17),(-.305,.86),(-.305,.43)],40),arc(0,.425,.305,.305,180,540,60)]}
out={}
def poly(ls,w): return unary_union([LineString(l).buffer(w,quad_segs=10,join_style='round',cap_style='round') for l in ls]).simplify(.0012)
for k,ls in C.items():
    o={}
    for nm,w in(('face',.125),('rim',.168)):
        g=poly(ls,w); o[nm]=[[list(map(float,p)) for p in list(r.coords)[:-1]] for r in [g.exterior]+list(g.interiors)]
    B=[]
    for l in ls:
        L=LineString(l); n=max(2,int(round(L.length/.098))); closed=l[0]==l[-1] or np.hypot(l[0][0]-l[-1][0],l[0][1]-l[-1][1])<1e-3
        for i in range(n if closed else n+1):
            p=L.interpolate(i/n,normalized=True); q=(p.x,p.y)
            if all(np.hypot(q[0]-b[0],q[1]-b[1])>.070 for b in B): B.append(q)
    o['bulb']=[list(map(float,b)) for b in B]; out[k]=o; print(k,len(o['face']),[len(r) for r in o['face']],len(B))
json.dump(out,open('geo/ny_digits.json','w'))
