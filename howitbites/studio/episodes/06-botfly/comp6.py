import numpy as np,cv2,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H,NF=360,640,744; FN='Silkscreen-Regular.ttf'
m=np.memmap('v.rgb',np.uint8,'r').reshape(NF,H,W,3); g=np.memmap('v.gl',np.uint8,'r').reshape(NF,H,W)
Y=(255,224,102); WH=(255,255,255); CY=(123,228,255); OR=(255,168,84); PK=(255,158,168); GR=(150,240,160); LV=(240,224,190)
_f={}
def glyph(s,sz):
    f=_f.setdefault(sz,ImageFont.truetype(FN,sz)); w=int(f.getlength(s))+4; q=Image.new('L',(w,sz+12),0); ImageDraw.Draw(q).text((2,2),s,font=f,fill=255); a=np.array(q)>110; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def put(im,a,x,y,c):
    h,w=a.shape; X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+w),min(H,y+h)
    if X1>X0 and Y1>Y0: im[Y0:Y1,X0:X1][a[Y0-y:Y1-y,X0-x:X1-x]]=c
def box(im,x0,y0,x1,y1,c,edge):
    x0,y0,x1,y1=[int(round(q)) for q in (x0,y0,x1,y1)]; im[max(0,y0):y1,max(0,x0+2):x1-2]=c; im[max(0,y0+2):y1-2,max(0,x0):x1]=c
    im[max(0,y0):y0+1,x0+2:x1-2]=edge; im[y1-1:y1,x0+2:x1-2]=edge; im[y0+2:y1-2,x0:x0+1]=edge; im[y0+2:y1-2,x1-1:x1]=edge
    for a,b in ((x0+1,y0+1),(x1-2,y0+1),(x0+1,y1-2),(x1-2,y1-2)): im[b,a]=edge
def line(im,p,c,u): # pointer drawn on from the tag to the thing
    P=[np.array(q,float) for q in p]; L=[np.linalg.norm(b-a) for a,b in zip(P[:-1],P[1:])]; r=u*sum(L)
    for a,b,l in zip(P[:-1],P[1:],L):
        if r<=0: break
        e=a+(b-a)*min(1,r/l); cv2.line(im,tuple(int(q) for q in a),tuple(int(q) for q in e),(14,10,26),4); r-=l
    r=u*sum(L)
    for a,b,l in zip(P[:-1],P[1:],L):
        if r<=0: break
        e=a+(b-a)*min(1,r/l); cv2.line(im,tuple(int(q) for q in a),tuple(int(q) for q in e),c,1); cv2.line(im,(int(a[0])+1,int(a[1])),(int(e[0])+1,int(e[1])),c,1); r-=l
    if u>=1: q=tuple(int(v) for v in P[-1]); cv2.circle(im,q,4,(14,10,26),-1); cv2.circle(im,q,3,c,-1)
# tag: (from,to,[lines],size,colour,centre x,top y,pointer target or None)
TAG=[(72,103,['CARRYING','BOTFLY EGGS'],24,LV,240,70,[(244,114),(244,330)]),
 (112,148,['BODY HEAT','HATCHES THEM'],24,OR,180,70,None),
 (172,212,['IN THROUGH','THE BITE HOLE'],24,PK,112,84,[(70,128),(70,270),(149,366)]),
 (318,358,['HOOKED SPINES'],24,WH,112,196,[(100,220),(100,292),(158,338)]),
 (392,420,['AIR HOLES'],24,OR,276,150,[(262,174),(262,214),None]),
 (518,542,['SMALL CUT'],24,WH,84,140,[(84,164),(84,240),(180,306)]),
 (560,594,['SPINES HOLD ON'],24,Y,112,140,[(96,164),(96,244),(140,318)]),
 (640,669,['SALINE RINSE'],24,CY,100,184,[(70,208),(70,310),(166,396)]),
 (684,709,['NEW TISSUE'],24,GR,92,184,[(70,208),(70,330),(164,410)]),
 (727,747,['TINY SCAR'],24,WH,262,120,[(262,144),(262,240),(210,344)])]
BIG=[(4,33,'NOT A PIMPLE',32,Y,52),(388,418,'IT BREATHES',24,WH,46),(388,418,'THROUGH ITS BUTT',32,Y,72),(420,457,'SHARE THIS WITH',24,WH,44),(420,457,"A FRIEND WHO'D",24,WH,68),(420,457,'POKE IT',40,Y,94),(463,508,'AIR HOLES BLOCKED',24,WH,46),(474,508,'NO AIR!',40,CY,72),(604,632,'POP!',56,Y,40),(752,780,'NOT AGAIN...',32,Y,52)]
CLK=[(222,262,'DAY 1')]+[(a,b,f'WEEK {i+1}') for i,(a,b) in enumerate(zip((262,286,307,325,340,353,364,373),(286,307,325,340,353,364,373,382)))]+[(672,716,'WEEKS LATER')]
SCL=[(48,222,'1 MM',None),(262,382,'5 MM',82),(640,672,'5 MM',86),(674,714,'5 MM',86)]
def ease(t,n): u=np.clip(t/n,0,1); return 1-(1-u)**3
def hud(im,i):
    for a,b,L,sz,c,cx,y,pt in TAG:
        if not a<=i<b: continue
        if pt and pt[-1] is None: pt=pt[:-1]+[(180+34*np.sin(np.clip((i-392)/27.,0,1)*9.42)+8,254)]
        G=[glyph(s,sz) for s in L]; w=max(q.shape[1] for q in G)+14; h=sum(q.shape[0] for q in G)+4*(len(G)-1)+12; t=i-a; o=ease(t+1,4) if b-i>3 else (b-i)/4.
        if pt and t>3 and b-i>3: line(im,[(p[0],p[1]) for p in pt],c,min(1,(t-3)/5.))
        hh=max(2,h*o); x0=max(6,min(W-6-w,cx-w//2)); box(im,x0,y+h/2-hh/2,x0+w,y+h/2+hh/2,(20,14,36),tuple(int(q*.62) for q in c))
        if o>.95:
            yy=y+6
            for q in G: put(im,q,x0+(w-q.shape[1])//2,yy,c); yy+=q.shape[0]+4
    for a,b,s in CLK:
        if a<=i<b:
            G=glyph(s,24); w=G.shape[1]+44; h=G.shape[0]+14; x0=(W-w)//2; k=i-a; y=34+(-2 if k==0 and a not in(222,262) else 0); box(im,x0,y,x0+w,y+h,(14,22,44),CY); cx,cy=x0+18,y+h//2; cv2.circle(im,(cx,cy),9,CY,1); cv2.circle(im,(cx,cy),8,CY,1); an=(i-262)*.75 if a<600 else (i-672)*.6
            cv2.line(im,(cx,cy),(int(cx+7*np.sin(an)),int(cy-7*np.cos(an))),WH,1); cv2.line(im,(cx,cy),(int(cx+4*np.sin(an/7)),int(cy-4*np.cos(an/7))),WH,2); put(im,G,x0+34,y+7,CY)
    for a,b,s,w in SCL:
        if a<=i<b:
            q=w or int(round(360/np.interp(i,[104,130,160,190],[15.5,10.5,10.5,7.6]))); G=glyph(s,16); ww=max(q,G.shape[1])+16; x0,y0=14,470; box(im,x0,y0,x0+ww,y0+32,(20,14,36),(120,112,140)); put(im,G,x0+(ww-G.shape[1])//2,y0+6,WH); a0=x0+(ww-q)//2; im[y0+23:y0+25,a0:a0+q]=WH; im[y0+20:y0+28,a0:a0+2]=WH; im[y0+20:y0+28,a0+q-2:a0+q]=WH
    for a,b,s,sz,c,y in BIG:
        if a<=i<b:
            G=glyph(s,sz); t=i-a; dy=(6,-3,0)[min(t,2)] if a>4 else 0; p=np.pad(G,5); o=cv2.dilate(p.astype(np.uint8),np.ones((7,7) if sz>30 else (5,5),np.uint8))>0; o|=np.roll(o,2,0); x=(W-p.shape[1])//2; put(im,o,x,y+dy,(16,8,26)); put(im,p,x,y+dy,c)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.05-.24*(((XX-W/2)/(W*.62))**2+((YY-H*.47)/(H*.62))**2),.68,1.05)[...,None]
WA=np.array([[0,0],[48,48],[130,150],[242,262],[346,382],[744,780]],float)
def tsrc(o): return int(np.floor(np.interp(o,WA[:,0],WA[:,1])+1e-6))
def fr(i,final=False):
    a=m[i].astype(np.float32); G=g[i].astype(np.float32)/255.; L=a.max(2); src=a*(np.clip(G,0,1)[...,None]*.9+np.clip((L-236)/19.,0,1)[...,None]*.07); s=cv2.resize(src,(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),2.2)*.70+cv2.GaussianBlur(s,(0,0),7)*.75+cv2.GaussianBlur(s,(0,0),20)*.45
    a=a*VIG; b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); k=1
    if final: a=cv2.resize(np.clip(a,0,255).astype(np.uint8),(W*3,H*3),interpolation=cv2.INTER_NEAREST).astype(np.float32); b=cv2.resize(b,(W*3,H*3),interpolation=cv2.INTER_LINEAR); k=3
    a=np.clip(255-(255-a)*(1-np.clip(b/255.,0,1)),0,255).astype(np.uint8)
    KEY=(1,254,3); o=np.full((H,W,3),KEY,np.uint8); hud(o,tsrc(i)); M=(o!=np.array(KEY,np.uint8)).any(2)
    if k==3: o=np.repeat(np.repeat(o,3,0),3,1); M=np.repeat(np.repeat(M,3,0),3,1)
    a[M]=o[M]; return a
if __name__=='__main__':
    if sys.argv[1]=='s':
        ii=[int(x) for x in sys.argv[3].split(',')]; c=int(sys.argv[4]); s=float(sys.argv[5]); I=[cv2.resize(fr(i),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST if s>=1 else cv2.INTER_AREA) for i in ii]; [cv2.putText(q,str(i),(3,12),0,.4,(255,255,255),1) for q,i in zip(I,ii)]; I+=[I[0]*0]*((-len(I))%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)])[...,::-1],[1,93])
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',sys.argv[4],'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(NF): p.stdin.write(fr(i,True).tobytes())
        p.stdin.close(); assert p.wait()==0
