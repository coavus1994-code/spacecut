# "2027" in thick glass: outlines from a real typeface, and a Voronoi fracture of every digit (prisms through the thickness, 1-3 layers)
import numpy as np, json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from shapely.geometry import Polygon, MultiPolygon, Point, MultiPoint, box
from shapely.ops import unary_union, voronoi_diagram
H=1.80; TH=.50
f=TTFont('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'); gs=f.getGlyphSet(); cm=f.getBestCmap()
def glyph(ch):
    p=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); R=[];c=[]
    for op,a in p.value:
        if op=='moveTo': c=[a[0]]
        elif op=='lineTo': c.append(a[0])
        elif op=='qCurveTo':
            for q1,q2 in decomposeQuadraticSegment(a): P=[np.array(c[-1])]+[np.array(q1),np.array(q2)]; t=np.linspace(0,1,9)[1:,None]; c+=[tuple(x) for x in (1-t)**2*P[0]+2*(1-t)*t*P[1]+t*t*P[2]]
        elif op=='curveTo': P=[np.array(c[-1])]+[np.array(x) for x in a]; t=np.linspace(0,1,13)[1:,None]; c+= [tuple(x) for x in (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]]
        elif op in('closePath','endPath'): R.append(c)
    P=sorted([Polygon(r).buffer(0) for r in R],key=lambda q:-q.area); g=P[0]
    for q in P[1:]: g=g.difference(q) if g.contains(q.representative_point()) else g.union(q)
    return g
G={c:glyph(c) for c in '2027'}; h=max(g.bounds[3] for g in G.values()); k=H/h
from shapely import affinity as A
W={}; x=0; gap=.095; D=[]
for ch in '2027':
    g=A.scale(G[ch],k,k,origin=(0,0)); b=g.bounds; g=A.translate(g,x-b[0],-b[1]); g=A.scale(g,1,H/(g.bounds[3]),origin=(0,0)); x=g.bounds[2]+gap; D.append(g)
tot=x-gap; D=[A.translate(g,-tot/2,0) for g in D]; out0=[g.centroid.x for g in D]; print('width',tot,[tuple(round(v,3) for v in g.bounds) for g in D])
rings=lambda g:[[list(p) for p in list(r.coords)[:-1]] for r in [g.exterior]+list(g.interiors)]
out=dict(H=H,TH=TH,cx=out0,digits=[],cores=[])
S=[]; rng=np.random.default_rng(12)
for i,g in enumerate(D):
    gs_=g.simplify(.0015); out['digits'].append([rings(p) for p in (gs_.geoms if isinstance(gs_,MultiPolygon) else [gs_])]); c=g.buffer(-.085,join_style='round').simplify(.002); out['cores'].append([rings(p) for p in (c.geoms if isinstance(c,MultiPolygon) else [c]) if p.area>.002])
    b=g.bounds; pts=[]
    # finer pieces near the top (impact) and random clusters
    while len(pts)<250:
        p=(rng.uniform(b[0],b[2]),rng.uniform(b[1],b[3])); q=(p[1]/H)
        if g.contains(Point(p)) and rng.random()<.30+.70*q**1.5: pts.append(p)
    cells=voronoi_diagram(MultiPoint(pts),envelope=box(*b).buffer(1))
    for c in cells.geoms:
        z=c.intersection(g.simplify(.004))
        for p in (z.geoms if hasattr(z,'geoms') else [z]):
            if p.geom_type!='Polygon' or p.area<2e-5: continue
            n=rng.choice([2,3,4,6],p=[.2,.35,.3,.15]); cuts=np.concatenate([[-TH/2],np.sort(rng.uniform(-TH/2*.75,TH/2*.75,n-1)),[TH/2]])
            for a_,b_ in zip(cuts[:-1],cuts[1:]):
                if b_-a_>.02: S.append((i,np.array(p.exterior.coords)[:-1],a_,b_))
print('shards',len(S))
g6=glyph('6'); g6=A.scale(g6,k,k,origin=(0,0)); b=g6.bounds; g6=A.translate(g6,-b[0],-b[1]); g6=A.scale(g6,1,H/g6.bounds[3],origin=(0,0)); g6=A.translate(g6,D[3].bounds[0],0).simplify(.0015); out['six']=[rings(p) for p in (g6.geoms if isinstance(g6,MultiPolygon) else [g6])]; print('six',g6.bounds)
V=[];F=[];fs=[];dig=[];vi=[];n0=0
for i,(d,P,a,b) in enumerate(S):
    m=len(P); P=P[::-1] if Polygon(P).exterior.is_ccw is False else P
    V.append(np.concatenate([np.stack([P[:,0],np.full(m,a),P[:,1]],-1),np.stack([P[:,0],np.full(m,b),P[:,1]],-1)])); vi+= [i]*(2*m); dig.append(d)
    F.append([n0+q for q in range(m)]); F.append([n0+m+q for q in range(m)][::-1])
    for q in range(m): F.append([n0+(q+1)%m,n0+q,n0+m+q,n0+m+(q+1)%m])
    n0+=2*m
V=np.concatenate(V); vi=np.array(vi); ln=np.array([len(x) for x in F]); np.savez_compressed('geo/gl_shards.npz',v=V.astype(np.float32),vi=vi.astype(np.int32),loop=np.concatenate(F).astype(np.int32),ln=ln.astype(np.int32),dig=np.array(dig,np.int32)); json.dump(out,open('geo/gl_digits.json','w')); print(V.shape,len(F))
