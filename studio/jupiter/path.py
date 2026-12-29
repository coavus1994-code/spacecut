# camera, light and event track of "What happens if you fall into Jupiter?" (seconds of film time)
import numpy as np, math
FPS=30; T1=48.6; NF=int(round(T1*FPS)); LOOP=47.75
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_c={}
def cr(t,K):
    k=id(K)
    if k not in _c:
        from scipy.interpolate import PchipInterpolator; a=np.array(K,float); _c[k]=(PchipInterpolator(a[:,0],a[:,1]),a[0,0],a[-1,0])
    f,a,b=_c[k]; return float(f(min(max(t,a),b)))
L=math.log10
LA=[(-1,L(212000)),(0,L(204000)),(2.4,L(176000)),(4.4,L(108000)),(5.9,L(31000)),(6.9,L(5600)),(7.6,L(1000)),(8.3,L(250)),(9.1,L(105)),(10,L(70))]
ZL=[(10,70),(11.6,59),(13.0,47),(14.2,33),(14.9,14),(15.2,-6),(15.6,-19),(16.8,-27),(18.8,-33),(20.0,-42),(20.9,-58),(21.8,-90),(24.2,-135),(27.4,-156),(28.4,-420),(30.2,-1000),(32.4,-4600),(34.2,-10000),(37.0,-20000),(40.6,-34000),(43.6,-54000),(46.6,-71000),(60,-71000)]
def alt(t): return 10**cr(t,LA) if t<10 else cr(t,ZL)
PI=[(-1,-78.5),(2.4,-78),(4.4,-74),(5.8,-62),(6.9,-39),(7.9,-19),(9.2,-9),(11.4,-7),(13.2,-10),(14.4,-24),(14.95,-36),(15.35,-25),(16.1,-6),(17.4,2),(19.2,0),(20.4,-17),(21.8,-58)]
RO=[(-1,-3),(4.4,-7),(7.6,7),(10,3),(12.4,-4),(14.6,-6),(16.6,3),(19,-2),(21.8,5)]
HD=[(-1,0),(6.5,4),(10.4,-3),(13,3),(16.2,3),(21.8,0)]
FO=[(-1,30),(5.8,34),(9,33),(14.6,37),(21.8,34)]
EL=[(-1,46),(4,40),(6.5,26),(8.3,15.5),(11,12.5),(22,12)]
AZ=[(-1,55),(5,38),(7.5,17),(9.5,10),(22,9)]
def sunv(t): e,a=math.radians(cr(t,EL)),math.radians(cr(t,AZ)); return (math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))
LAT0,LAT1=-15.,12.6
_g=np.linspace(-1,60,6101); _v=np.interp(_g,[0,8.2,14.6,15.6,21,22,60],[95,95,95,62,46,20,20]); _y=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2*np.diff(_g))]); _y-=np.interp(0,_g,_y)
def Y(t): return float(np.interp(t,_g,_y))+math.radians((LAT1-LAT0)*float(ss(t,-1.6,7.35)))*71492.
Y0_=Y(0)
def lon(t): return 137.5+.9*float(np.clip(t,-1,6.5))
# lightning: time, sideways, ahead, height, strength, shape
ST=[(16.35,-24,150,-36,.65,3.),(16.95,18,120,-38,.55,11.),(17.75,-8,104,-40,1.15,27.),(17.86,-8,104,-40,.7,27.),(18.75,25,132,-44,.6,41.),(19.45,-14,96,-46,1.25,63.),(19.58,-14,96,-46,.8,63.),(20.35,6,84,-60,.9,85.)]
SIDE=[(15.75,.7),(16.6,.8),(17.4,.6),(18.3,1.),(19.05,.7),(20.05,.9),(20.8,.8)]
FAR=[(21.9,.55),(22.02,.8),(23.6,.7),(23.72,.45),(25.35,.55),(26.3,.75),(26.38,.4)]
dk=lambda t,L_,k: sum(a*(math.exp(-(t-t0)*k) if t>=t0-1e-6 else 0) for t0,a in L_)
def win(t,a,b,c,d): return float(ss(t,a,b)*(1-ss(t,c,d)))
def state(f):
    t=f/FPS; t=t-T1+0. if t>=LOOP else t          # the last frames are the approach to frame 0 again
    z=alt(t); dt=.5/FPS; y=Y(t); p=math.radians(cr(t,PI)); roll=math.radians(cr(t,RO)); hd=math.radians(cr(t,HD)); zc=max(z,-95.)
    F=np.array([math.sin(hd)*math.cos(p),math.cos(hd)*math.cos(p),math.sin(p)]); X=np.array([math.cos(hd),-math.sin(hd),0]); U=np.cross(X,F); X2=X*math.cos(roll)+U*math.sin(roll); Y2=-X*math.sin(roll)+U*math.cos(roll)
    v=np.array([0,(Y(t+dt)-Y(t-dt))/(2*dt),(max(alt(t+dt),-95)-max(alt(t-dt),-95))/(2*dt)])
    past=[s for s in ST if t>=s[0]-1e-6]; s=past[-1] if past else ST[0]; f1=s[4]*math.exp(-(t-s[0])*13) if past else 0.; yb=Y(s[0]) if s[0] not in(17.86,19.58) else Y(s[0]-.11)
    w=(win(t,21.0,21.65,28.0,28.7),win(t,28.0,28.7,34.0,35.0),win(t,34.0,35.0,41.3,42.2),float(ss(t,41.3,42.2)))
    return dict(cam=(0.,y,zc),F=F,X=X2,Y=Y2,vel=v,t=t,fov=math.tan(math.radians(cr(t,FO))) if t<21.6 else math.tan(math.radians(34+8*float(ss(t,33.5,37)))),sun=sunv(t),lat=LAT0+math.degrees((y-Y0_)/71492.)+(LAT1-LAT0)*float(ss(0,-1.6,7.35)),lon=lon(t),b1=(s[1],yb+s[2],s[3],f1),seed=s[5],b2=(-46. if int(t*1.3)%2 else 44.,Y(t)+120.,-28. if t<20 else -50.),f2=dk(t,SIDE,10),far=dk(t,FAR,9),deep=w,depth=z)
