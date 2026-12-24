"""Instagram cut of earth_v4: hook (3 s) + exploded view + assembly, 9.5 s, loops, share banner from ~3.4 s."""
import sys, numpy as np, main as M
N=285
def tmap(i):
    s=i/30
    if s<3.0: return s
    if s<3.8: return 22.0+(s-3.0)
    if s<6.1: return 22.8+(s-3.8)*(3.8/2.3)
    return min(29.9999,26.6+(s-6.1))
_sh=M.share
def share(cv,t):
    if t<3.0:
        a="SHARE THIS WITH A FRIEND WHO'D DIG TOO DEEP"; f=M.T20; w=M.tw(a,f)+12; l=180-w//2; cv.box(l,452+128,l+w,452+148,M.GOLD,M.INK); cv.text(l+6,452+127,a,f,M.INK); return
    u=M.back(M.seg(t,22.35,22.6),2.2); v=1-M.seg(t,29.2,29.4)
    if t<22.35 or v<=0: return
    a,b="SHARE THIS WITH A FRIEND","WHO'D DIG TOO DEEP"; w=max(M.tw(a,M.T20),M.tw(b,M.T30))+22; y0=452 if t<27.3 else 452+int(118*M.ss(M.seg(t,27.3,27.8))); y=int(M.lerp(660,y0,min(u,1.05))); y=int(M.lerp(660,y,v)); l=180-w//2
    cv.box(l,y,l+w,y+52,M.GOLD,M.INK); cv.d.rectangle((l+2,y+2,l+w-2,y+50),outline=M.hx('#fff08c')); cv.text(180-M.tw(a,M.T20)//2,y,a,M.T20,M.INK); cv.text(180-M.tw(b,M.T30)//2,y+15,b,M.T30,M.hx('#a8243a'))
M.share=share; M.SH=[x for x in M.SH]; M.IR=[(3.0,'#fff6c8'),(22.0,'#fff6c8')]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); f=open(sys.argv[3],'wb')
    for i in range(a,b): f.write(M.frame(tmap(i)*30).tobytes())
