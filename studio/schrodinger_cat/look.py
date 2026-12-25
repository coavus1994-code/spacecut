# picture effects shared by the compositor: ghost look, glow, light, grade, captions
import cv2,numpy as np,math,os
from PIL import Image,ImageDraw,ImageFont
FD='/home/claude/slice/fonts/'; FT=FD+'lilita-one-latin-400-normal.ttf'; FB=FD+'baloo-2-latin-800-normal.ttf'
W,H=1080,1920; F=np.float32
ss=lambda x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,x))); lerp=lambda a,b,t:a+(b-a)*t; clamp=lambda x,a=0.,b=1.:min(b,max(a,x))
def back(x,k=1.9): x=clamp(x); return 1+(k+1)*(x-1)**3+k*(x-1)**2
def elast(x): x=clamp(x); return 1-math.exp(-6.5*x)*math.cos(11*x)*(1-x)
def rd(p,size=None):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED); a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGB)
    if size and (a.shape[1],a.shape[0])!=size: a=cv2.resize(a,size,interpolation=cv2.INTER_CUBIC)
    return a
def blur(a,s):
    """wide blurs at quarter size"""
    if s<5: return cv2.GaussianBlur(a,(0,0),s)
    h,w=a.shape[:2]; k=4 if s<40 else 8; q=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),s/k); return cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)
def lut_grad(st):
    x=np.linspace(0,1,256); return np.stack([np.interp(x,[s[0] for s in st],[s[1][i] for s in st]) for i in range(3)],-1).astype(F)
CY=lut_grad([(0,(2,16,44)),(.22,(8,70,120)),(.48,(40,160,205)),(.72,(140,232,250)),(1,(255,255,255))]); GO=lut_grad([(0,(40,14,2)),(.25,(130,58,8)),(.5,(226,140,28)),(.75,(255,214,110)),(1,(255,252,236))])
def wave(a,t,amp=3.,seed=0.,y0=.0):
    """gentle under-water shimmer, stronger toward the bottom"""
    h,w=a.shape[:2]; y=np.arange(h,dtype=F); k=amp*(.35+1.1*np.clip((y/h-y0),0,1)); dx=k*(np.sin(y/46+t*5.1+seed)+.6*np.sin(y/19-t*7.3+seed*2)); X=np.arange(w,dtype=F)[None]+dx[:,None]; Y=np.broadcast_to(y[:,None],(h,w)); return cv2.remap(a,X.astype(F),Y.astype(F),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def duo(rgba,t,grad=CY,op=.80,gamma=1.05,keep=.14,shimmer=2.6,rimw=9.,edge=.62,seed=0.):
    """see-through luminous copy. returns (premultiplied rgb float 0..255, alpha float 0..1, glow layer)"""
    a=wave(rgba,t,shimmer,seed) if shimmer else rgba; al=a[...,3].astype(F)/255; L=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2GRAY).astype(F)/255; L=np.where(al>.01,np.clip(L,0,1),0); hi=np.clip(L**gamma*1.12,0,1); col=grad[(hi*255).astype(np.uint8)]
    if keep: col=col*(1-keep)+a[...,:3].astype(F)*keep
    inn=blur(al,rimw); rim=np.clip(1-inn,0,1)*al*2.1; r2=np.clip(1-blur(al,rimw*4),0,1)*al
    col=col+rim[...,None]*grad[225]*.85*edge+r2[...,None]*grad[170]*.35*edge; o=al*np.clip(op+.30*rim+.10*r2,0,1); return np.clip(col,0,255)*o[...,None],o,al
def glow(al,grad,s1=14,s2=60,k1=.55,k2=.40): g=blur(al,s1)*k1+blur(al,s2)*k2; return g[...,None]*grad[165]
def over(bg,pm,o): return bg*(1-o[...,None])+pm
def screen(bg,add): return 255-(255-bg)*(255-np.clip(add,0,255))/255
def bloom(im,th=205,s=(8,34),k=(.22,.20)):
    b=np.clip(im-th,0,None)*(255/(255-th)); return screen(im,blur(b,s[0])*k[0]+blur(b,s[1])*k[1])
