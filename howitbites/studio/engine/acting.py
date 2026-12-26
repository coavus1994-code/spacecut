# easing + small acting helpers used by every shot
def cl(x,a=0.,b=1.): return min(b,max(a,x))
def ez(x): x=cl(x); return x*x*(3-2*x)
def ez2(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def ein(x,p=2.): return cl(x)**p
def eout(x,p=2.): return 1-(1-cl(x))**p
def bk(x,k=1.9): x=cl(x); return 1+(k+1)*(x-1)**3+k*(x-1)**2
def spring(x,f=2.6,d=5.): return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def seg(f,a,b): return cl((f-a)/(b-a))
def keys(f,ks,e=ez):
    """[(frame,value)..] eased; value scalar or tuple"""
    if f<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks[:-1],ks[1:]):
        if f<=b:
            x=e((f-a)/(b-a)) if b>a else 1.
            return tuple(p+(q-p)*x for p,q in zip(u,v)) if hasattr(u,'__len__') else u+(v-u)*x
    return ks[-1][1]
def nz1(t,seed=0.): return (math.sin(t*1.7+seed)+.6*math.sin(t*3.1+seed*2.3)+.35*math.sin(t*5.9+seed*4.1))/1.95
def blink(f,ats,l=5):
    b=0.
    for a in ats: b=max(b,1-abs((f-a)/(l/2.)) if abs(f-a)<l/2. else 0.)
    return ez(b)
def lerp3(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def pch(x,pts):
    """smooth monotone curve through points (no overshoot)"""
    X=[p[0] for p in pts]; Y=[p[1] for p in pts]; n=len(X); d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]; m=[d[0]]+[0. if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    if x<=X[0]: return Y[0]
    if x>=X[-1]: return Y[-1]
    i=max(j for j in range(n-1) if X[j]<=x); h=X[i+1]-X[i]; t=(x-X[i])/h; return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1]

_ch=[]
def chase(u):
    """share of the way round the chase (0..1): starts slowly, gets faster and faster, brakes at the very end"""
    if not _ch:
        s=0.; _ch.append(0.)
        for i in range(600):
            x=(i+.5)/600; s+=(.42+1.33*min(1.,x/.84))*ez(x/.08)*(1-ez((x-.84)/.16)); _ch.append(s)
        _ch[:]=[v/s for v in _ch]
    x=cl(u)*600; i=min(599,int(x)); return _ch[i]+(_ch[i+1]-_ch[i])*(x-i)
