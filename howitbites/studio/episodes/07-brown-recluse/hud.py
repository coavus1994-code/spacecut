import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
W,H=270,480; INK=(14,9,22); WH=(255,255,255); YL=(255,214,92); CY=(128,232,255); GR=(150,246,170); RD=(255,96,96); VG=(178,255,92)
_f={}; _g={}
FN={'J':'fonts/Jersey10-Regular.ttf','S':'fonts/Silkscreen-Regular.ttf'}
def glyph(s,f='J',sz=20):
    """text -> mask, letters set one by one so none touch"""
    k=(s,f,sz)
    if k not in _g:
        F=_f.setdefault((f,sz),ImageFont.truetype(FN[f],sz)); C=[]; u=sz//10 if f=='J' else 1
        for ch in s:
            if ch==' ': C.append(np.zeros((sz*2,u*3+(1 if f=='J' else 1)),bool)); continue
            q=Image.new('L',(sz*2,sz*2),0); d=ImageDraw.Draw(q); d.fontmode='1'; d.text((4,2),ch,font=F,fill=255); m=np.array(q)>110; xs=np.where(m.any(0))[0]; C.append(np.pad(m[:,xs[0]:xs[-1]+1],((0,0),(0,u if f=='J' else 1))))
        a=np.hstack(C); q=Image.new('L',(60,sz*2),0); d=ImageDraw.Draw(q); d.fontmode='1'; d.text((4,2),'HE',font=F,fill=255); ys=np.where((np.array(q)>110).any(1))[0]; _g[k]=a[ys[0]:ys[-1]+1,:-1]
    return _g[k]
class Hud:
    def __init__(s): s.c=np.zeros((H,W,3),np.uint8); s.a=np.zeros((H,W),np.uint8)
    def put(s,m,x,y,c,al=255):
        h,w=m.shape; x=int(x);y=int(y); X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+w),min(H,y+h)
        if X1>X0 and Y1>Y0: q=m[Y0-y:Y1-y,X0-x:X1-x]; s.c[Y0:Y1,X0:X1][q]=c; s.a[Y0:Y1,X0:X1][q]=al
    def rect(s,x0,y0,x1,y1,c,al=255): x0,y0,x1,y1=[int(q) for q in (x0,y0,x1,y1)]; s.c[max(0,y0):y1,max(0,x0):x1]=c; s.a[max(0,y0):y1,max(0,x0):x1]=al
    def label(s,lines,cx,y,t,end=99,pt=None,sz=20,cols=None):
        """typed-on tag boxes; pt = place it points at"""
        if t<0 or end<=0: return
        if end<4 and end%2==1: return
        y0=y; n=0; cols=cols or [WH]*len(lines); B=[]
        for L,c in zip(lines,cols):
            g=glyph(L,'J',sz); w=g.shape[1]+12; h=g.shape[0]+8; x0=int(min(max(8,cx-w//2),W-8-w)); B.append((L,c,g,w,h,x0,y0)); y0+=h+1
        if pt is not None and t>3:
            u=min(1,(t-3)/5.); L,c,g,w,h,x0,yy=B[-1]; up=pt[1]<y; a=np.array([min(max(x0+10,pt[0]+ (18 if pt[0]<cx else -18)),x0+w-10),y if up else y0-1],float); b=np.array([a[0],a[1]+(-10 if up else 10)*1.]); p=np.array(pt,float); l1=np.linalg.norm(b-a); l2=np.linalg.norm(p-b); r=u*(l1+l2); e1=a+(b-a)*min(1,r/max(l1,1)); e2=b+(p-b)*np.clip((r-l1)/max(l2,1),0,1); m=np.zeros((H,W),np.uint8); q=lambda v:(int(round(v[0])),int(round(v[1])))
            cv2.line(m,q(a),q(e1),1,3); cv2.line(m,q(e1),q(e2),1,3) if r>l1 else None; s.put(m>0,0,0,INK); m[:]=0; cv2.line(m,q(a),q(e1),1,1); cv2.line(m,q(e1),q(e2),1,1) if r>l1 else None; s.put(m>0,0,0,WH)
            if u>=1: m[:]=0; cv2.circle(m,q(p),3,1,-1); s.put(m>0,0,0,INK); m[:]=0; cv2.circle(m,q(p),2,1,-1); s.put(m>0,0,0,YL)
        k=int(t*1.5)+1
        for L,c,g,w,h,x0,yy in B:
            if k<=0: break
            v=min(1,k/len(L)); ww=max(8,int(w*v)) if v<1 else w; s.rect(x0-1,yy-1,x0+ww+1,yy+h+1,(74,104,128)); s.rect(x0,yy,x0+ww,yy+h,(13,13,28)); gg=g[:,:max(1,int(g.shape[1]*v))]; s.put(gg,x0+6,yy+4,c); k-=len(L)
    def tag(s,L,t,c=WH):
        if t<0: return
        m=np.array([[1,0,0,0],[1,1,0,0],[1,1,1,0],[1,1,1,1],[1,1,1,0],[1,1,0,0],[1,0,0,0]],bool)
        g=glyph(L[:max(1,int(t*1.4)+1)],'S',8); s.put(np.ones((g.shape[0]+6,g.shape[1]+18),bool),16,38,(13,13,28),170)
        if (t//8)%2==0: s.put(m,20,40,YL)
        s.put(g,29,41,c)
    def title(s,L,cx,y,sz=30,c=WH,f='J',ol=2,al=255): g=glyph(L,f,sz); p=np.pad(g,ol+1); o=cv2.dilate(p.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_RECT,(2*ol+1,)*2))>0; o|=np.roll(o,1,0); x=cx-p.shape[1]//2; s.put(o,x,y,INK,al); s.put(p,x,y,c,al)
    def over(s,im): # im 1080x1920
        k=4; A=np.repeat(np.repeat(s.a,k,0),k,1); m=A>0
        if not m.any(): return im
        c=np.repeat(np.repeat(s.c,k,0),k,1); a=(A[m].astype(np.float32)/255)[:,None]; im[m]=(im[m]*(1-a)+c[m]*a).astype(np.uint8); return im
