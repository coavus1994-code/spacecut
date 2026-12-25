# printed graphics for the props: dial, signs, labels, stamps, patches (all original drawings)
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
L='/home/claude/slice/fonts/lilita-one-latin-400-normal.ttf'; B='/home/claude/slice/fonts/baloo-2-latin-800-normal.ttf'
def font(p,s): return ImageFont.truetype(p,s)
def text(d,xy,t,f,fill,anchor='mm',**k): d.text(xy,t,font=f,fill=fill,anchor=anchor,**k)
def save(im,n): im.save('tex/'+n); print(n,im.size)
def dial():
    S=1024; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); c=(S/2,S*.60); R=S*.40
    d.ellipse([8,8,S-8,S-8],fill='#f6ecd2',outline='#3a2c1c',width=14)
    for a0,a1,col in ((200,262,'#2fa866'),(278,340,'#e03a2c')): d.arc([c[0]-R,c[1]-R,c[0]+R,c[1]+R],a0,a1,fill=col,width=66)
    for i in range(15):
        a=math.radians(200+140*i/14); r0,r1=R-92,R-(118 if i%7 else 140); d.line([c[0]+r0*math.cos(a),c[1]+r0*math.sin(a),c[0]+r1*math.cos(a),c[1]+r1*math.sin(a)],fill='#2a2018',width=8 if i%7 else 13)
    text(d,(S*.235,S*.70),'NO',font(L,150),'#238a52'); text(d,(S*.765,S*.70),'YES',font(L,150),'#cf2f22'); text(d,(S*.5,S*.86),'DECAYED?',font(L,92),'#2a2018'); save(im,'dial.png')
def trefoil():
    S=1024; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([10,10,S-10,S-10],fill='#ffcb1f',outline='#1c1810',width=34); c=S/2; R=S*.36
    for k in range(3): d.pieslice([c-R,c-R,c+R,c+R],-90+120*k+30+0,-90+120*k+90,fill='#1c1810')
    r=S*.115; d.ellipse([c-r,c-r,c+r,c+r],fill='#ffcb1f'); r=S*.075; d.ellipse([c-r,c-r,c+r,c+r],fill='#1c1810'); save(im,'trefoil.png')
def skull():
    W,H=900,760; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([14,14,W-14,H-14],60,fill='#f4ead0',outline='#2a2018',width=18); k='#2a2018'; cx,cy=W/2,300
    d.polygon([(cx-175,cy-60),(cx-165,cy-235),(cx-40,cy-140)],fill=k); d.polygon([(cx+175,cy-60),(cx+165,cy-235),(cx+40,cy-140)],fill=k); d.ellipse([cx-190,cy-170,cx+190,cy+130],fill=k); d.rounded_rectangle([cx-95,cy+60,cx+95,cy+185],36,fill=k)
    p='#f4ead0'; d.ellipse([cx-130,cy-70,cx-30,cy+45],fill=p); d.ellipse([cx+30,cy-70,cx+130,cy+45],fill=p); d.polygon([(cx-24,cy+62),(cx+24,cy+62),(cx,cy+92)],fill=p)
    for x in (-46,0,46): d.line([cx+x,cy+118,cx+x,cy+180],fill=p,width=11)
    text(d,(cx,H-125),'POISON',font(L,180),'#c22a1c'); save(im,'skull.png')
def boxlabel():
    # shipping label: one cat, both boxes ticked
    W,H=1400,1050; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([10,10,W-10,H-10],36,fill='#fbf8ee',outline='#23201c',width=16); d.rectangle([10,60,W-10,250],fill='#23201c'); text(d,(W/2,158),'CONTENTS: 1 CAT',font(L,150),'#fbf8ee')
    for y,t in ((440,'ALIVE'),(720,'DEAD')): d.rounded_rectangle([150,y-95,340,y+95],22,outline='#23201c',width=20); text(d,(420,y+4),t,font(L,235),'#23201c','lm')
    r=np.random.default_rng(3)
    for y in (440,720):
        pts=[(165,y-10),(235,y+80),(420,y-165)]; 
        for q in range(3): j=lambda p:(p[0]+r.normal()*3,p[1]+r.normal()*3); d.line([j(p) for p in pts],fill='#e3261b',width=40,joint='curve')
        for p in pts: d.ellipse([p[0]-20,p[1]-20,p[0]+20,p[1]+20],fill='#e3261b')
    text(d,(W/2,H-100),'HANDLE WITH PROBABILITY',font(B,72),'#23201c'); save(im,'label.png')
def stamp(name,lines,col,size,W,H,seed=1,frame=True,arrows=False):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    if frame: d.rounded_rectangle([20,20,W-20,H-20],50,outline=255,width=26)
    n=len(lines); y0=H/2-(n-1)*size*.52
    if arrows:
        for x in (W*.27,W*.73): d.polygon([(x,50),(x-95,190),(x-42,190),(x-42,330),(x+42,330),(x+42,190),(x+95,190)],fill=255)
        d.rectangle([W*.10,360,W*.90,384],fill=255); y0=H-92
    for i,t in enumerate(lines): text(d,(W/2,y0+i*size*1.04),t,font(L,size),255)
    r=np.random.default_rng(seed); a=np.asarray(im,float)/255; g=np.zeros((H,W)); 
    for s,w in ((6,.5),(24,.7),(90,.6)): q=Image.fromarray((r.random((H//s+2,W//s+2))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC); g+=np.asarray(q,float)/255*w
    g=(g-g.min())/(g.max()-g.min()); a*=np.clip((g-.22)*4.5,.10,1); c=[int(col[i:i+2],16) for i in (1,3,5)]; o=np.zeros((H,W,4),np.uint8); o[...,:3]=c; o[...,3]=(a*235).astype(np.uint8); save(Image.fromarray(o),name)
def patch():
    S=700; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([6,6,S-6,S-6],fill='#1d2560',outline='#ffb82e',width=34); r=np.random.default_rng(5)
    for _ in range(36):
        a,q=r.random()*6.28,r.random()**.5*280; x,y=S/2+q*math.cos(a),S/2+q*math.sin(a); s=r.integers(2,7); d.ellipse([x-s,y-s,x+s,y+s],fill='#ffffff')
    c=S/2; R=150; d.ellipse([c-R,c-R-20,c+R,c+R-20],fill='#ff7a3c'); d.chord([c-R,c-R-20,c+R,c+R-20],20,200,fill='#d94f22'); d.ellipse([c-225,c-52,c+225,c+20],outline='#ffd98a',width=20); d.chord([c-R,c-R-20,c+R,c+R-20],205,335,fill='#ff9a55')
    d.line([c-250,c+190,c+250,c-230],fill='#7cf0c6',width=22); save(im,'patch.png')
def nametag():
    W,H=900,300; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([8,8,W-8,H-8],54,fill='#232c6b',outline='#7cf0c6',width=20); text(d,(W/2,H/2+4),'COSMO',font(L,205),'#ffffff'); 
    for x in range(50,W-40,34): d.line([x,34,x+18,34],fill='#8f9ae0',width=6); d.line([x,H-34,x+18,H-34],fill='#8f9ae0',width=6)
    save(im,'name.png')
def suspatch():
    # floor sign: wet-floor style "quantum" plate
    W,H=900,420; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([8,8,W-8,H-8],40,fill='#ffcb1f',outline='#1c1810',width=22); text(d,(W/2,130),'1 ATOM',font(L,170),'#1c1810'); text(d,(W/2,300),'50 / 50',font(L,150),'#c22a1c'); save(im,'plate.png')
def paper(name,W,H,fn,col='#f7f0dc',seed=1):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.polygon([(8,14),(W-12,6),(W-6,H-14),(14,H-8)],fill=col)
    for y in range(90,H-30,58): d.line([22,y,W-22,y-3],fill='#cfd6e6',width=3)
    fn(d,W,H); r=np.random.default_rng(seed); a=np.asarray(im).astype(float); n=np.asarray(Image.fromarray((r.random((H//40+2,W//40+2))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),float)/255; a[...,:3]*=(.90+.14*n)[...,None]; save(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),name)
def cat(d,x,y,s,k,w,dead=False):
    d.line([(x-s*.8,y-s*.2),(x-s*.75,y-s),(x-s*.25,y-s*.62),(x+s*.25,y-s*.62),(x+s*.75,y-s),(x+s*.8,y-s*.2)],fill=k,width=w,joint='curve'); d.arc([x-s*.82,y-s*.75,x+s*.82,y+s*.75],-8,188,fill=k,width=w)
    for q in (-1,1):
        ex=x+q*s*.32; ey=y-s*.08; r=s*.13
        if dead: d.line([ex-r,ey-r,ex+r,ey+r],fill=k,width=w); d.line([ex-r,ey+r,ex+r,ey-r],fill=k,width=w)
        else: d.ellipse([ex-r*.8,ey-r,ex+r*.8,ey+r],fill=k)
        d.line([x+q*s*.45,y+s*.22,x+q*s*1.05,y+s*.14],fill=k,width=max(2,w//2)); d.line([x+q*s*.45,y+s*.32,x+q*s*1.02,y+s*.40],fill=k,width=max(2,w//2))
    d.arc([x-s*.24,y+s*.08,x,y+s*.36],10,170,fill=k,width=w); d.arc([x,y+s*.08,x+s*.24,y+s*.36],10,170,fill=k,width=w)
def eq(d,W,H):
    k='#27306b'; cat(d,215,250,120,k,13); text(d,(W/2,262),'+',font(L,190),k); cat(d,W-215,250,120,'#c22a1c',13,True); d.line([90,430,W-90,424],fill=k,width=12); text(d,(W/2,505),'2',font(L,130),k); d.line([W/2-95,515,W/2-72,555,W/2-50,440,W/2+62,438],fill=k,width=11)
def nopeek(d,W,H): text(d,(W/2,150),'NO',font(L,190),'#c22a1c'); text(d,(W/2,330),'PEEKING!',font(L,128),'#c22a1c'); 
def sketch(d,W,H):
    k='#27306b'; d.line([(120,330),(120,560),(480,560),(480,330)],fill=k,width=12); d.line([(120,330),(40,250)],fill=k,width=12); d.line([(480,330),(560,250)],fill=k,width=12); cat(d,300,290,120,k,12); text(d,(W/2,110),'?  ?',font(L,120),'#c22a1c')
def clock():
    S=800; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([4,4,S-4,S-4],fill='#f8f1de'); c=S/2; d.pieslice([c-300,c-300,c+300,c+300],-90,-90+30*12*.0833*12*.0833*12,fill='#f8f1de')
    for i in range(60):
        a=math.radians(i*6-90); r0=S*.45; r1=S*(.39 if i%5==0 else .425); d.line([c+r0*math.cos(a),c+r0*math.sin(a),c+r1*math.cos(a),c+r1*math.sin(a)],fill='#2a2018',width=12 if i%5==0 else 5)
    for i in range(1,13): a=math.radians(i*30-90); text(d,(c+S*.31*math.cos(a),c+S*.31*math.sin(a)+4),str(i),font(L,88),'#2a2018')
    save(im,'clock.png')
def bowl():
    W,H=1600,200; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k in range(2): text(d,(W*(.25+.5*k),H/2),'COSMO',font(L,170),'#ffffff')
    save(im,'bowl.png')
paper('eq.png',760,600,eq,seed=2); paper('nopeek.png',620,440,nopeek,'#fff0a8',3); paper('sketch.png',600,620,sketch,seed=4); clock(); bowl()
dial(); trefoil(); skull(); boxlabel(); stamp('up.png',['THIS SIDE UP'],'#4a2f1a',118,900,560,2,False,True); stamp('noopen.png',['DO NOT','OPEN'],'#c4201a',300,1200,800,3); stamp('quantum.png',['QUANTUM','INSIDE'],'#2a4f9a',170,900,480,4); patch(); nametag(); suspatch()
ims=[Image.open('tex/'+f).convert('RGBA') for f in ('dial.png','trefoil.png','skull.png','label.png','up.png','noopen.png','quantum.png','patch.png','name.png','plate.png')]
sh=Image.new('RGB',(5*320,2*320),'#9a7650')
for i,m in enumerate(ims): m.thumbnail((300,300)); sh.paste(m,(10+(i%5)*320,10+(i//5)*320),m)
sh.save('out/tex.jpg',quality=88)
