import sys; sys.path[:0]=['/home/claude/spacecut/studio','/home/claude/spacecut/studio/scenes']
import numpy as np, math
from PIL import Image
from pause_px import SPR, C as CP
def hx(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def cosmo(expr):
    s=SPR[expr]; h,w=s.shape; im=np.zeros((h,w,4),np.uint8)
    for k,c in CP.items():
        m=s==k; im[m,:3]=c; im[m,3]=255
    return im
def pod(expr,ph,heat=0.0):
    """Cosmo's drill capsule, 52x92, drill pointing down. ph = drill phase 0..1"""
    Wd,Ht=52,94; im=np.zeros((Ht,Wd,4),np.uint8)
    def px(x,y,c):
        if 0<=x<Wd and 0<=y<Ht: im[y,x]=(*c,255)
    K=hx('#0d0b20'); S=[hx(c) for c in ('#1b2348','#33447a','#5a74ac','#8fb0d8','#cfe4f8','#ffffff')]
    Y=[hx(c) for c in ('#5c1230','#b8303c','#f0584a','#ff8f6a','#ffd0ac')]
    cx=25.5
    # drill cone
    for y in range(58,92):
        u=(y-58)/34; r=15.5*(1-u)**.85+.4
        for x in range(Wd):
            d=(x-cx)/max(r,.5)
            if abs(d)<=1:
                st=((y*0.105 + math.asin(max(-1,min(1,d)))/math.pi*0.9 - ph)%1)
                l=2.6-2.2*d*0.9+(1.5 if st<.42 else -1.0)
                c=S[int(max(0,min(5,l)))]
                if heat>0 and u>1-heat*1.1: 
                    H=[hx(c_) for c_ in ('#9a2620','#f26e1c','#ffcc48','#fffce4')]; c=H[int(max(0,min(3,(l/5)*3+ (u-1+heat)*2)))]
                px(x,y,c)
            elif abs(x-cx)<=r+1.2: px(x,y,K)
    # body
    for y in range(26,60):
        r=21 if y<52 else 21-(y-52)*.7
        if y<30: r=17+(y-26)
        for x in range(Wd):
            d=(x-cx)/r
            if abs(d)<=1:
                l=2.8-2.3*d
                b=Y if 36<=y else S
                c=b[int(max(0,min(len(b)-1,l*(len(b)/6))))]
                if y in (35,36): c=K
                if y>=50 and y<52: c=S[int(max(0,min(5,l+1)))]
                if y>=54: c=S[int(max(0,min(5,l-1)))]
                px(x,y,c)
            elif abs(x-cx)<=r+1.2: px(x,y,K)
    for x in (8,43):
        for y in (42,43): px(x,y,S[5] if y==42 else S[1]); px(x+1,y,S[1])
    # emblem
    for (x,y) in ((25,40),(26,40),(24,41),(27,41),(23,42),(28,42),(24,43),(27,43),(25,44),(26,44)): px(x,y,hx('#7ef0c8'))
    for (x,y) in ((25,41),(26,41),(24,42),(25,42),(26,42),(27,42),(25,43),(26,43)): px(x,y,hx('#2fb58a'))
    # side fins
    for sgn,x0 in ((-1,4),(1,47)):
        for y in range(40,56):
            w=min(4,(y-40)//2+1)
            for k in range(w): px(x0+sgn*k-(sgn),y,Y[1 if sgn>0 else 3])
            px(x0+sgn*w-sgn,y,K)
    # Cosmo's head + helmet on top
    c=cosmo(expr); hd=c[:32]
    ox=int(round(cx-19))
    m=hd[...,3]>0
    for y in range(hd.shape[0]):
        for x in range(hd.shape[1]):
            if m[y,x]: 
                X,Y_=x+ox,y+2
                if 0<=X<Wd and 0<=Y_<Ht: im[Y_,X]=hd[y,x]
    return im
if __name__=='__main__':
    from PIL import ImageDraw, ImageFont
    cv=Image.new('RGBA',(360,300),(12,14,40,255))
    for i,e in enumerate(['calm','worry','shock','hero']):
        p=Image.fromarray(pod(e,i*.25,.6 if i==2 else 0)); cv.alpha_composite(p,(6+i*56,4))
        cv.alpha_composite(Image.fromarray(cosmo(e)),(240+(i%2)*40,4+(i//2)*46))
    d=ImageDraw.Draw(cv); d.fontmode='1'; y=104
    for n,s,t in (('jersey-10-400',30,"WHY DO VOLCANOES ERUPT?"),('jersey-10-400',20,"WATER IN THE SINKING PLATE MELTS ROCK 5,400°C"),('jersey-15-400',30,"WHY DO VOLCANOES ERUPT?"),('jersey-15-400',15,"DEEPEST HOLE EVER: 12 KM ≈ 3.6M"),('silkscreen-400',16,"DEEPEST HOLE: 12 KM"),('pixelify-sans-400',24,"WHY DO VOLCANOES ERUPT?"),('press-start-2p-400',8,"DEPTH 5,150 KM  SINKING PLATE"),('vt323-400',16,"WATER IN THE SINKING PLATE")):
        d.text((4,y),t,font=ImageFont.truetype(f'data/{n}.ttf',s),fill=(255,244,214,255)); y+=s+2
    cv.resize((1080,900),0).save('spr.png')
