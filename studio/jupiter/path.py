# camera and event track of the 8 s test
import numpy as np, math
FPS=30; NF=240
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cr(t,K):
    from scipy.interpolate import PchipInterpolator; k=np.array(K,float); return float(PchipInterpolator(k[:,0],k[:,1])(t))
LA=[(0,math.log10(205000)),(.6,math.log10(165000)),(1.5,math.log10(46000)),(2.3,math.log10(5200)),(2.9,math.log10(900)),(3.4,math.log10(230)),(3.9,math.log10(96)),(4.5,math.log10(60))]
ZL=[(4.5,56),(5.0,44),(5.45,31),(5.8,13),(6.02,-6),(6.25,-19),(6.7,-27),(7.3,-31),(8.05,-34)]
def alt(t): return 10**cr(t,LA) if t<4.5 else cr(t,ZL)
PI=[(0,-78),(1.2,-76),(2.0,-62),(2.7,-36),(3.3,-17),(4.0,-9),(4.7,-8),(5.3,-16),(5.8,-34),(6.1,-26),(6.6,-6),(7.3,0),(8.05,1)]
def sunv(t):
    e=math.radians(cr(t,[(0,44),(1.6,32),(3.0,15),(4.2,12.5),(8.05,12)])); a=math.radians(cr(t,[(0,52),(2.2,30),(3.4,13),(5.2,9),(8.05,9)])); return (math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))
LAT0,LAT1=-15.,12.6
def lat(t): return LAT0+(LAT1-LAT0)*float(ss(t,-.3,2.75))
def ypos(t,n=400):
    x=np.linspace(0,t,n); v=[150 if q<5.2 else 150-85*ss(q,5.2,6.2) for q in x]; return float(np.trapezoid(v,x)) if t>0 else 0.
def flash(t):
    f=0
    for t0,a in((6.62,.55),(6.72,.9),(7.22,1.),(7.30,.5),(7.40,1.15),(7.80,.8)): f+=a*(math.exp(-(t-t0)*16) if t>=t0 else 0)
    return f
SD=[(6.62,3.),(7.22,11.),(7.80,27.)]
def seed(t): return [s for a,s in SD if t>=a-.01][-1] if t>=SD[0][0]-.01 else 3.
def flash2(t):
    f=0
    for t0,a in((6.35,.7),(6.95,1.),(7.05,.6),(7.62,1.1)): f+=a*(math.exp(-(t-t0)*11) if t>=t0 else 0)
    return f
def state(f):
    t=f/FPS; z=alt(t); dt=.5/FPS; Y0=lambda q: ypos(q)+math.radians(lat(q)-LAT0)*71492.; y=Y0(t); p=math.radians(cr(t,PI)); roll=math.radians(cr(t,[(0,-3),(1.6,-7),(3.0,7),(4.2,2),(5.4,-5),(6.4,3),(8.05,0)])); hd=math.radians(cr(t,[(0,0),(3,4),(4.6,-3),(6.3,3),(8.05,0)]))
    F=np.array([math.sin(hd)*math.cos(p),math.cos(hd)*math.cos(p),math.sin(p)]); X=np.array([math.cos(hd),-math.sin(hd),0]); Y=np.cross(X,F); X2=X*math.cos(roll)+Y*math.sin(roll); Y2=-X*math.sin(roll)+Y*math.cos(roll)
    v=np.array([0,(Y0(t+dt)-Y0(max(0,t-dt)))/(2*dt if t>dt else dt+t),(alt(t+dt)-alt(max(0,t-dt)))/(2*dt if t>dt else dt+t)])
    return dict(cam=(0.,y,z),F=F,X=X2,Y=Y2,vel=v,t=t,fov=math.tan(math.radians(cr(t,[(0,30),(2.6,34),(4,33),(5.4,37),(8.05,34)]))),f1=flash(t),f2=flash2(t),seed=seed(t),sun=sunv(t),lat=LAT0+math.degrees(y/71492.))
