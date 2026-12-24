# accelerating cuts: new footage for every cutting phase (local frame l of segment k). needs scene.py + anim.py
import json
BT={k:np.array(v) for k,v in json.load(open(P('geo','beats.json'))).items()}
LEAD=dict(r1=40,r2=14,r3=11,r4=9,r5=9,r6=9); TAIL=4; R2=dict(s0=14,s1=141,b=150)
LEN=dict(r1=40,r2=150); LEN.update({k:int(math.ceil(LEAD[k]+BT[k][-1]+TAIL)) for k in('r3','r4','r5','r6')})
G0=dict(r1=2000,r2=2100,r3=2300,r4=2420,r5=2560,r6=2720)
GRID=dict(r3=(6,None),r4=(15,(3,4)),r5=(34,(8,9)),r6=(90,(21,24)))
def fold(k,l):
    """local frame -> matching moment of the first version (camera, Cosmo, look)"""
    if k=='r1': return 45+l*.5 if l<30 else 60+(l-30)*.7
    if k=='r2': return 135+13*l/14 if l<14 else 148+(l-14)*38/72 if l<86 else 186+(l-86)*45/55 if l<141 else 231+(l-141)
    r=R[k]; L=LEAD[k]; return r['a']+(r['cut']-r['a'])*l/L if l<L else r['cut']+(r['s0']-r['cut'])*(l-L)/(LEN[k]-L)
def events(k):
    K,co=GRID[k]; sp=2.06/K; o=[]; ax=(0,2,1); J=len(BT[k])
    if co: o+=[(ax[j%3],-1.03+sp*(co[0]+co[1]*(j//3)),1) for j in range(9)]
    n=J-len(o); o+=[(ax[j%3],-1.03+sp*(1+j//3),0) for j in range(n)]; return o
def since(k,l):
    """frames since the last cut, index of that cut, current gap"""
    t=l-LEAD[k]; j=int(np.searchsorted(BT[k],t+1e-6))-1; T=BT[k]
    if j<0: return 99.,-1,20.
    return t-T[j],j,(T[min(j+1,len(T)-1)]-T[max(min(j,len(T)-2),0)])
def flock2(k,sc0,sc1,pool,seed):
    rng=np.random.default_rng(seed); ev=events(k); T=BT[k]+LEAD[k]; gaps=np.r_[np.diff(T),np.diff(T)[-1]]; H=np.array([0,-.32,Z0]); kn=[]; PASS=[]
    for j,(a,u,co) in enumerate(ev):
        g=gaps[max(0,j-1)]; p=float(np.clip(g*.62,2.6,6.0)); t0,t1=T[j]-p*.52,T[j]+p*.48; sg=1 if j%2==0 else -1; late=g<2.4; c=H.copy(); nz=(lambda s_:rng.normal()*s_)
        c[a]+=u*.8
        if a==0: d=np.array([nz(.10),0,-1.]); x=np.array([.80*sg,-.55,.12]); L0,L1=1.75,1.02
        elif a==2: d=np.array([sg,0,nz(.10)]); x=np.array([-.10,-.45,.88]); L0,L1=1.8,1.8
        else: d=np.array([.78*sg,0,.62]); x=np.array([-.62*sg,-.10,.78]); L0,L1=1.45,1.8
        if late: d=d+np.array([nz(.45),0,nz(.35)]); x=x+rng.normal(size=3)*.35
        d/=np.linalg.norm(d); q=1-j/len(ev); sc=sc1+(sc0-sc1)*q**1.5; P0,P1=c-d*L0,c+d*L1; P1[2]=max(P1[2],.62); m0=kmat(x,-d,P0,sc); m1=kmat(x,-d,P1,sc)
        free=[i for i,w in enumerate(kn) if w[-1]['t1']+2.2<t0]
        # reuse the most recently used free knife while the rhythm is slow, spread out when it gets dense
        if free and (len(kn)>=pool or g>4.5 or rng.random()<.55): i=max(free,key=lambda i:kn[i][-1]['t1']) if g>4.5 else free[int(rng.integers(len(free)))]
        elif len(kn)<pool: kn.append([]); i=len(kn)-1
        else: continue
        kn[i].append(dict(t0=t0,t1=t1,m0=m0,m1=m1,d=d)); PASS.append((j,float(t0),float(p),float(P0[0]),float(P1[0])))
    C=Vector((0,0,Z0)); keys={}
    def out(m,s=3.6): v=m.translation-C; v.normalize(); q=m.copy(); q.translation=m.translation+v*s; return q
    def mix(a,b,u,bulge=0.):
        m=a.lerp(b,u); 
        if bulge: v=m.translation-C; v.normalize(); m.translation+=v*bulge*math.sin(math.pi*u)
        return m
    for i,w in enumerate(kn):
        for l in range(0,LEN[k]):
            m=None
            if l<w[0]['t0']:
                en=min(8.,w[0]['t0']+3); u=(l-(w[0]['t0']-en))/en
                if u>0: m=mix(out(w[0]['m0']),w[0]['m0'],1-(1-min(1,u*1.25))**2)
            elif l>w[-1]['t1']: u=(l-w[-1]['t1'])/7.; m=mix(w[-1]['m1'],out(w[-1]['m1'],4.2),u**1.5) if u<=1 else None
            else:
                for a,b in zip(w,w[1:]+[None]):
                    if a['t0']<=l<=a['t1']: u=(l-a['t0'])/(a['t1']-a['t0']); m=a['m0'].lerp(a['m1'],.30*u+.70*u*u*(3-2*u)); break
                    if b and a['t1']<l<b['t0']:
                        tr=min(b['t0']-a['t1'],7.); u=min(1.,(l-a['t1'])/tr); m=mix(a['m1'],b['m0'],ss(u),.55)
                        if u>=1: e=max(0,1-(b['t0']-l)/3.); m=Matrix.Translation(Vector(-b['d']*(.22*ss(e)))+Vector((0,0,.012*math.sin(l*2.3))))@m   # wind-up before the hit
                        break
            if m is not None: keys.setdefault((k,i),{})[G0[k]+l]=m
    return keys,PASS
def chop2():
    """round 2: one knife, ten chops, every gap shorter than the last"""
    n2=np.array([.8,-.6,0]); h=np.array([-.6,-.8,0]); T=BT['r2']+LEAD['r2']; g=np.diff(T); keys={}; up,dn=2.62,.42; U=lambda i:1-2*(i+1)/11
    for l in range(0,LEN['r2']):
        i=int(np.searchsorted(T,l-.0001)); z=None   # next cut index
        def strike(i): gp=g[max(0,min(i-1,len(g)-1))]; ds=min(3.2,.45*gp); return T[i]-ds*.6,T[i]+ds*.4,gp
        if i<10: a0,a1,gp=strike(i)
        if i<10 and l>=a0: u=(l-a0)/(a1-a0); z=lerp(up,dn,min(1,u)**1.5); x=U(i)
        else:
            if i>0:
                b0,b1,_=strike(i-1)
                if l<=b1: z=lerp(up,dn,((l-b0)/(b1-b0))**1.5); x=U(i-1)
            if z is None:
                if i==0: z=lerp(4.8,up,ss((l-1)/8.)); x=U(0)
                elif i<10: rs=min(6.,(a0-b1)*.62); q=(l-b1)/max(rs,.01); z=lerp(dn,up,ss(q)); x=lerp(U(i-1),U(i),ss((q-.45)/.55))
                else: q=(l-b1)/7.; z=lerp(dn,5.8,ss(q)); x=U(9)
                if i<10 and gp>5: z+=.28*ss((l-(a0-4))/4.)
        if i>=10 and l>T[-1]+10: continue
        loc=n2*x*1.02+h*-.12; keys.setdefault(('r2',0),{})[G0['r2']+l]=kmat(h,(0,0,1),(loc[0],loc[1],z),.98)
    return keys
def key_objs(keys):
    obs={}
    for (k,i),d in keys.items():
        o=knife(f'N_{k}_{i}'); o.rotation_mode='QUATERNION'; pq=None
        for f in sorted(d):
            l,q,s=d[f].decompose()
            if pq is not None and pq.dot(q)<0: q.negate()
            pq=q.copy(); o.location,o.rotation_quaternion,o.scale=l,q,s
            for c in('location','rotation_quaternion','scale'): o.keyframe_insert(c,frame=f)
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        obs[(k,i)]=(o,set(d))
    return obs
class Show2(Show):
    def __init__(s,*a,**b):
        super().__init__(*a,**b); s.k2=chop2(); s.passes={}
        for k,q in dict(r3=(.95,.62,6,31),r4=(.86,.54,10,32),r5=(.80,.50,14,33),r6=(.76,.46,18,34)).items(): kk,p=flock2(k,*q); s.k2.update(kk); s.passes[k]=p
        s.o2=key_objs(s.k2)
        for k,g in G0.items():
            for l in range(0,LEN[k]+1): s.camkey(g+l,fold(k,l))
        # droplets, one burst per cut
        rng=np.random.default_rng(77); n2=np.array([.8,-.6,0]); acc=[]
        for i,t in enumerate(BT['r2']):
            u=1-2*(i+1)/11; c=60; rr=math.sqrt(max(.05,1-u*u)); a=np.cross(n2,[0,.3,1.]); a/=np.linalg.norm(a); b=np.cross(n2,a); th=rng.random(c)*6.283; q=np.sqrt(rng.uniform(.01,(rr*.97)**2,c)); d=a*np.cos(th)[:,None]+b*np.sin(th)[:,None]
            acc.append((14+t-.6+rng.random(c)*1.2,d*q[:,None]+n2*u+HOVER,d*(.9+2.2*rng.random((c,1)))+n2*rng.normal(size=(c,1))*.4+rng.normal(size=(c,3))*.3+[0,0,1.0],.009+.027*rng.random(c)**3))
        s.dr.ev['r2x']=[np.concatenate(x) for x in zip(*acc)]
        for k in('r3','r4','r5','r6'):
            T=BT[k]; J=len(T); w=np.maximum(26*np.exp(-np.arange(J)/9.),.6); w=w/w.sum()*600; who=rng.choice(J,600,p=w/w.sum()); ev=events(k); d=rng.normal(size=(600,3)); ax=np.array([ev[j][0] for j in who]); uu=np.array([ev[j][1] for j in who]).clip(-.95,.95)
            d[np.arange(600),ax]=0; d/=np.linalg.norm(d,axis=1,keepdims=True); p=d*np.sqrt(1-uu**2)[:,None]; p[np.arange(600),ax]=uu; v=d*(.8+2.4*rng.random((600,1))**1.5)+rng.normal(size=(600,3))*.35+[0,0,.8]
            s.dr.ev[k+'x']=[LEAD[k]+T[who]+rng.random(600)*.8,p+HOVER,v,.007+.024*rng.random(600)**3]
    def cos2(s,k,l,fo):
        S,B=.62,.80; g=np.array([-1.26,-.98,0.]); a=np.array([-1.26,-.60,2.02]); bob=np.array([.05*math.sin(fo*.105),0,.07*math.sin(fo*.15)])
        def leap(p,q,u,h): u=min(1,max(0,u)); return p*(1-u)+q*u+np.array([0,0,4*h*u*(1-u)])
        kn=s.k2[('r2',0)]; ride=lambda l_:np.array(kn[G0['r2']+l_]@Vector((.55,0,.55)))
        if k=='r2':
            e2=int(LEAD['r2']+BT['r2'][-1])+3; dt,j,gp=since(k,l)
            if l<11: return ('calm' if l<4 else 'hero'),leap(g,ride(11),l/11,.35),.35,0,lerp(S,B,l/11)
            if l<e2: return ('hero' if dt>3 else 'shock'),ride(l),.20,.16*math.exp(-dt/3)*(1 if j%2 else -1),B
            if l<e2+13: return 'shock',leap(ride(e2),g,(l-e2)/13,.25),.35,-6.28*(l-e2)/13,lerp(B,S,(l-e2)/13)
            return cosmo_pose(max(fo,200.))
        if fo<246: return cosmo_pose(fo)
        dt,j,gp=since(k,l); A=min(1,gp/4.); q=math.exp(-dt/2.6)*A; sg=1 if j%2==0 else -1; den=0 if j<0 else max(0,1-gp/2.5); env=ss((LEN[k]-l)/5.)
        jv=np.array([.26*q,0,.09*q])+np.array([math.sin(l*2.3),0,math.cos(l*3.1)])*.035*den
        return ('shock' if den>.55 else 'hero' if dt<4 else 'calm'),a+bob+jv*env,.35,(.12*math.sin(fo*.09))+(.8 if sg>0 else -.6)*q*env+.22*den*math.sin(l*1.9)*env,B
    def frame2(s,k,l):
        fo=fold(k,l)
        if k=='r1':
            a=s.frame(fo)
            for o,_ in s.o2.values(): o.hide_render=True
            s.sc.frame_set(G0[k]+l) if False else None; return a
        t0=time.time(); G=G0[k]+l; s.sc.frame_set(G)
        for o in [s.wh,s.bh,s.ring]+[x.o for x in s.pc.values()]+([s.gr.o] if s.gr else [])+[o for o,_ in s.kn]: o.hide_render=True
        s.core.data.energy=0; dt,j,gp=since(k,l); z={}
        for i in range(6): z.update({f'CN{i}':((1,0,0),(0,1,0),(0,0,1))[i%3],f'CI{i}':0,f'CQ{i}':-9})
        hit=math.exp(-dt/2.2)*min(1,gp/3.) if j>=0 else 0; jit=np.zeros(3)
        if k=='r2':
            T=LEAD[k]+BT[k]; n=int((T<=l).sum()); st=simt(R2,l)
            if n and l<R2['s1']: z.update(CN0=(-.8,.6,0),CS0=2/11,CO0=-1+2/11,CQ0=-1+2*n/11+.03,CI0=1-ss((l-T[-1]-4)/8),CW0=.010)
            if l<R2['s0']: s.wh.hide_render=False; s.wh.location=HOVER
            else:
                if 'r2x' not in s.pc:
                    for q in list(s.pc.values()): bpy.data.objects.remove(q.o,do_unlink=True)
                    q=Pieces('r2',s.em); b=np.load(P('geo','b_r2x.npz')); q.p=b['p']/4096.; q.q=b['q']/32000.; s.pc={'r2x':q}
                s.pc['r2x'].o.hide_render=False; s.pc['r2x'].show(R2,l)
            puls=1.0; tt=l if l<=R2['s1'] else LEAD[k]+st; s.dr.o.hide_render=False; s.dr.show('r2x',tt,1. if l<=R2['s1'] else -4.)
        else:
            K,co=GRID[k]; sp=2.06/K; w=dict(r3=.010,r4=.0060,r5=.0032,r6=.0022)[k]; I=1. if k!='r6' else lerp(.75,.30,ss(j/120.)); ev=events(k)[:j+1]
            for a in range(3):
                nf=sum(1 for e in ev if e[0]==a and not e[2]); nc=sum(1 for e in ev if e[0]==a and e[2])
                z.update({f'CS{a}':sp,f'CO{a}':-1.03,f'CQ{a}':-1.03+sp*(nf+.5),f'CI{a}':I,f'CW{a}':w})
                if co and nc: o=-1.03+sp*co[0]; z.update({f'CS{a+3}':sp*co[1],f'CO{a+3}':o,f'CQ{a+3}':o+sp*co[1]*(nc-.5),f'CI{a+3}':max(I,1.0*(1-ss((j-40)/60.))),f'CW{a+3}':max(w,.009*(1-ss((j-14)/50.)))})
            for i in range(6): z[f'CI{i}']*=1+.8*hit
            rg=np.random.default_rng(l); den=0 if j<0 else max(0,1-gp/3.); jit=rg.normal(size=3)*(.004+.013*den)
            if j>=0: a=events(k)[j][0]; v=[(0,0,-1),(.8,0,.6),(1 if j%2==0 else -1,0,0)][a]; jit=jit*(j>0 or den>0)+np.array(v)*.055*hit*math.cos(dt*1.9)
            s.wh.hide_render=False; s.wh.location=HOVER+jit; s.wh.scale=(1,1,1)
            puls=1.0 if k=='r3' else 1.25; puls=1.25+.9*ss((l-LEN[k]+6)/6) if k=='r6' else puls
            s.dr.o.hide_render=False; s.dr.show(k+'x',l,1.)
        for m in (s.em,s.gm): setv(m,**z)
        setv(s.em,GLOW=puls)
        for o,fs in s.o2.values(): o.hide_render=G not in fs
        e,p,rz,ry,sc=s.cos2(k,l,fo); e2=int(LEAD['r2']+BT['r2'][-1])+3
        cf=(lerp(1.,.62,l/11) if l<11 else .62 if l<e2 else lerp(.62,1.,(l-e2)/13) if l<e2+13 else 1.) if k=='r2' and fo<228 else lerp(1.,.52,ss((fo-228)/18))
        if not hasattr(s,'cb'): s.cb=[[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'][0] for m in bpy.data.materials if m.name.startswith('cos')]; s.cb=[(b,tuple(b.inputs['Base Color'].default_value)) for b in s.cb]
        for b,c in s.cb: b.inputs['Base Color'].default_value=(c[0]*cf,c[1]*cf,c[2]*cf,1)
        s.cf=cf
        for n,o in s.co.items(): o.hide_render=n!=e; o.location=p; o.rotation_euler=Euler((0,ry,rz)); o.scale=(sc,)*3
        s.sc.view_layers[0].update(); return time.time()-t0
    def render2(s,k,l,path):
        a=s.frame2(k,l); t=time.time(); s.sc.render.filepath=path; bpy.ops.render.render(write_still=True); return a,time.time()-t
