// HOW IT BITES 3: mantis shrimp. usage: scene out.rgb out.gl
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 360
#define H 640
#define SB (4.f/3)
#define F float
typedef unsigned char u8;
static F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static F sg(F f,F a,F b){return cl((f-a)/(b-a),0,1);}
static F ez(F u){return u*u*(3-2*u);}
static F eo(F u){return 1-(1-u)*(1-u)*(1-u);}
static F mx(F a,F b){return a>b?a:b;} static F mn(F a,F b){return a<b?a:b;}
static unsigned rs=12345; static F rn(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;} static F ru(F a,F b){return a+(b-a)*rn();}
static F hs(int i,int k){unsigned h=i*374761393u+k*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65536.f;}
// ------------------------------------------------ palette: 7-step ramps, dark to light
enum{M_NONE,FLAKE,EPI,DERM,COLL,WALL,FAT,MUS,RBC,VENOM,SICK,DEBRIS,ANTI,MACRO,FIBRIN,NEWC,FANG,GUM,SCALE,SCALD,BELLY,EYE,SKIN,BOOT,SOCK,SAND,CACT,BACK,STAR,BLOODD,RATT,SHORT,MOUTH,MESA,DEADV,INFL,PURP,BLAK,YELG,BLIS,BONE,MARR,TEND,CARTI,STEEL,HIDE,HIDD,BEAK,WORM,LEAF,REED,SHELL,GRN,ORG,GLV,BLU,EYW,CREM,CORA,CORB,WSAND,ROCK,WOOD,GLAS,NAILM,XRB,XRF,WALP,YFSH,DKG,NM};
static const char*HX[NM][7]={{0},
{"5a2436","8f4a4a","c57f63","e6ac7c","f5cf9c","ffe6bd","fff6dc"},{"4d1238","84204c","b83a5e","df5f72","f28a86","ffb29c","ffd8bc"},{"3d0f3a","6b1a4c","9a2c58","c24566","dc6a78","f0948e","ffc0ac"},
{"5a1f48","97405f","cc6f78","eb9d92","fcc6ac","ffe2ca","fff3e4"},{"4a0a22","7e1428","b52a2e","e05338","f58a50","ffb978","ffe0b0"},{"6a2a1c","a4521f","d6822a","f2b03a","ffd35c","ffe98e","fff8c8"},
{"3a081e","62102a","8c1c33","b53140","d3504f","e97a68","f9aa8c"},{"45061a","78091f","ab1022","dc1c28","f84436","ff7a5c","ffb698"},{"0f4a1e","1f7a22","45ad22","86dc2a","c0f83c","e6ff7e","fbffd0"},
{"1c1230","35204c","54335e","75505e","8d7550","a89a4c","cfc56c"},{"150c22","26142f","3d1f3c","573046","704a50","8a685c","ac8f78"},{"0c2a66","1450a0","1f86d6","38bdf6","7be4ff","b8f6ff","f0ffff"},
{"3a3a78","6468a8","969cd0","c2c8ec","dfe4fb","f2f5ff","ffffff"},{"6a4a1a","a07828","d0a53c","f0cc62","ffe696","fff4c4","fffce8"},{"7a2c58","b84c74","e67a90","ffa6a6","ffc8ba","ffe2d2","fff4ea"},
{"5c4a5e","948298","c6b8bc","e6dcd2","f7f0e2","fffaf0","ffffff"},{"5a1038","942050","c83c6a","ea6684","fb94a0","ffbebc","ffe0d8"},{"2c1a22","52331f","7e5426","ab7b36","cfa352","e8c67c","fae6ae"},{"160c16","2a171c","432620","5e3a28","7c5434","9a7246","ba9360"},
{"5c4636","8c7050","b8986c","dabc8c","f0daae","fbeecb","fffae6"},{"1a0a06","5e1a04","b04a06","f08c10","ffc83a","ffec80","ffffff"},{"6a2a2c","9c4a3c","c87250","e39a6c","f4bd8c","ffdab0","fff0d4"},
{"1e1014","3c2018","5e3520","84502c","a8703c","c89456","e4ba80"},{"3a4460","5c6a88","8492ac","acb8cc","ced8e4","e8eef4","ffffff"},{"4a2438","7a3c40","ac6048","d48a54","ecb06a","fad08c","ffeab8"},
{"0c2030","12383c","1c5444","2f7450","50965c","82b872","b8dc98"},{"17061c","240a26","330e2f","441439","571b43","6b244d","803059"},{"c89030","ffd35c","fff0a0","ffffff","ffffff","ffffff","ffffff"},
{"26061a","400a20","5c0f26","7a182c","983036","b45046","cc7a62"},{"3c2a20","6a4c30","9a7444","c49c60","e2c282","f6e0aa","fff6d4"},{"1c2444","2c3a68","40548e","5a74b0","7c98cc","a4bce2","d2e0f4"},{"2a0420","4e0a30","7c1642","a82a54","cc4a68","e67684","faa8a8"},{"3a1c48","54284e","743a54","94505a","b26c62","cc8c70","e2ae88"},{"3a4470","5a6c96","869ab8","b0c2d6","d2e0ec","ecf6fb","ffffff"},
{"5e1020","941c2c","c83440","ee5a50","ff8872","ffb49a","ffe0d0"},{"160620","2c0a38","46104a","641a56","862e62","ac546e","d898a0"},{"0a0616","180a28","2a103e","401a58","5c2c76","8450a0","c49ad8"},{"6a4a34","96703c","bc9a4c","d8bc62","ecd68c","f8eab8","fffade"},{"7a2a4a","b0505a","dc8a70","f4bc8a","ffdcae","fff0d4","ffffff"},
{"5a4438","8c7458","bca27c","e0cba0","f6e8c4","fffae4","ffffff"},{"4a0a1c","82182a","b8343a","dc5e4c","f08c60","fcb67c","ffdca8"},{"4a3a5c","7c6c90","aea4bc","d6d0dc","f0eef2","ffffff","ffffff"},{"16405c","24688c","3c96b8","64c0d8","98e0ec","c8f6f8","f2ffff"},{"1c2434","3c4a62","66788e","96a8b8","c6d4dc","eef6fa","ffffff"},
{"10160e","222c18","3a4420","58602c","7c803c","a4a258","ccc684"},{"0a0c0a","161a12","262a18","383a20","50502c","6e6a3c","948c58"},{"2a1a10","54361c","84602c","b08a44","d6b468","f0d898","fff4d0"},{"3a0a10","6a1a1a","9c3428","c4523a","e07a58","f4a884","ffd8c0"},{"0c2a1c","164628","226a30","3c9038","6ab444","a4d45c","daf094"},{"12281c","1e4424","34642a","588432","86a444","b8c464","e4e498"},{"0e0c0a","1e1a12","342c1a","4e4224","6c5c32","8e7c48","b4a26a"},
{"0c2a26","124a38","1c7048","38985a","6cc070","a8e08c","e2f8b8"},{"5a0c14","941c18","d03c1c","f46a24","ff9a3c","ffc870","fff0b8"},{"5a0420","96082a","d0142c","f43a34","ff6e50","ffa888","ffe8d8"},{"0c1650","142c90","1c52cc","2c86f0","5cbcff","a4e4ff","eafcff"},{"2c1c5c","4c3c94","7c70c8","aca8ec","d4d4fc","f0f0ff","ffffff"},{"7a4c3c","a87c5c","d0aa80","ecd0a4","fae8c4","fff6e0","ffffff"},
{"4a0c4c","801c6c","bc3488","ec5ca0","ff8cb4","ffbccc","ffe8ec"},{"5c1c0c","9c3c10","dc6c18","f89c30","ffc45c","ffe294","fff8d8"},{"2c3468","4c5c8c","7c8ca8","b0b4b4","dcd0ac","f4e8c4","fffce8"},{"1c1044","2c1c5c","442c78","603f94","8058ac","a87cc4","d4acdc"},{"2c1014","4c1c1c","742f24","9c4a30","c06c40","dc9860","f4c890"},
{"2c6c8c","4c9cb8","7cc8dc","ace8f0","d4fafc","f0ffff","ffffff"},{"9c4c5c","cc7c80","eaa8a0","f8ccbc","ffe4d8","fff4ee","ffffff"},{"3c78a8","6cacd0","a0d8ec","ccf2fa","eafcff","ffffff","ffffff"},{"041424","082440","0c385c","145078","206c94","3488ac","50a4c4"},{"1c1030","281840","342050","422a62","523674","664888","806098"},{"7c4c04","b87c08","ecac10","ffd428","ffea68","fff6a8","fffce4"},{"040a10","08141c","0c202a","142e38","203e48","30525c","486c74"}};
static u8 PAL[NM][7][3];
static F zb[H][W]; static F sh[H][W]; static u8 mt[H][W]; static int idb[H][W]; static u8 em[H][W];
static F cro=0,cC=1,cSn=0; static void roll(F a){cro=a;cC=cosf(a);cSn=sinf(a);}
static u8 gl[H][W];
static F cx,cy,cs=1; // camera: world point at screen centre and scale
static const F LX=-.52,LY=-.62,LZ=.59;
static int nid=1;
static inline void px(int x,int y,F z,F s,int m,int id,int e){ if(x<0||y<0||x>=W||y>=H||z<zb[y][x])return; zb[y][x]=z;sh[y][x]=s;mt[y][x]=m;idb[y][x]=id;em[y][x]=e; }
static void ell(F x,F y,F a,F b,F an,F z,int m,int id,F bias,int e){
  {F X=x-cx,Y=y-cy;x=(X*cC-Y*cSn)*cs+W/2;y=(X*cSn+Y*cC)*cs+H/2;}an+=cro;a*=cs;b*=cs; F r=mx(a,b)+1; if(a<.35||b<.35||x<-r||y<-r||x>W+r||y>H+r)return; F c=cosf(an),s=sinf(an);
  for(int j=(int)floorf(y-r);j<=y+r;j++)for(int i=(int)floorf(x-r);i<=x+r;i++){F dx=i+.5f-x,dy=j+.5f-y,u=(dx*c+dy*s)/a,v=(-dx*s+dy*c)/b,q=u*u+v*v; if(q>1)continue; F nz=sqrtf(1-q),nx=u*c-v*s,ny=u*s+v*c; px(i,j,z+nz*b*.25f,.16f+.84f*cl(nx*LX+ny*LY+nz*LZ,0,1)+bias+(nz<.35?-.06:0),m,id,e);}
}
// swept tube with a pattern: pat(u along, v across) may change material / shade
typedef void(*Pat)(F u,F v,int*m,F*s);
static void tube(int n,F(*p)[3],int m,int id,F z,F bias,Pat pat){
  static F tn[600][2]; for(int k=0;k<n;k++){int a=k?k-1:0,b=k<n-1?k+1:n-1;F x=p[b][0]-p[a][0],y=p[b][1]-p[a][1],l=hypotf(x,y)+1e-6f;tn[k][0]=(x*cC-y*cSn)/l;tn[k][1]=(x*cSn+y*cC)/l;}
  F ac=0; for(int k=0;k<n-1;k++){F ax=p[k][0]-cx,ay=p[k][1]-cy,bx=p[k+1][0]-cx,by=p[k+1][1]-cy,x0=(ax*cC-ay*cSn)*cs+W/2,y0=(ax*cSn+ay*cC)*cs+H/2,x1=(bx*cC-by*cSn)*cs+W/2,y1=(bx*cSn+by*cC)*cs+H/2; F dx=x1-x0,dy=y1-y0,L=hypotf(dx,dy); if(L<1e-4)continue; dx/=L;dy/=L; int S=(int)(L/.35f)+1;
    for(int q=0;q<S;q++){F t=(F)q/S,r=(p[k][2]+(p[k+1][2]-p[k][2])*t)*cs,x=x0+dx*L*t,y=y0+dy*L*t; if(r<.3)continue; F ex=tn[k][0]+(tn[k+1][0]-tn[k][0])*t,ey=tn[k][1]+(tn[k+1][1]-tn[k][1])*t,el=hypotf(ex,ey)+1e-6f;ex/=el;ey/=el; F u=(ac+L*t)/cs; for(F w=-r;w<=r;w+=.5f){F v=w/r,X=x-ey*w,Y=y+ex*w,nz=sqrtf(mx(0,1-v*v)); F s=.16f+.84f*cl(-ey*v*LX+ex*v*LY+nz*LZ,0,1)+bias; int mm=m; if(pat)pat(u,v,&mm,&s); px((int)floorf(X),(int)floorf(Y),z+nz*r*.25f,s,mm,id,0);}} ac+=L;}
}
static int spl(int n,const F(*k)[3],int N,F(*o)[3]){for(int i=0;i<N;i++){F t=(F)i/(N-1)*(n-1);int j=(int)t;if(j>n-2)j=n-2;t-=j;for(int c=0;c<3;c++){F a=k[j?j-1:0][c],b=k[j][c],d=k[j+1][c],e=k[j+2<n?j+2:n-1][c];o[i][c]=.5f*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t);}}return N;}
static void clr(){for(int j=0;j<H;j++)for(int i=0;i<W;i++){zb[j][i]=-1e9;mt[j][i]=0;idb[j][i]=0;em[j][i]=0;sh[j][i]=0;}nid=1;}
static u8 out[H][W][3]; static u8 bg[H][W][3];
static const u8 BY[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
static void resolve(F flash){ // flash>1: comic impact frame
  memset(gl,0,sizeof gl);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ if(!mt[j][i]){memcpy(out[j][i],bg[j][i],3);continue;} F s=sh[j][i]; int id=idb[j][i],ol=0; F z=zb[j][i]; if(!em[j][i]){static const int D[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; for(int k=0;k<4;k++){int x=i+D[k][0],y=j+D[k][1]; if(x<0||y<0||x>=W||y>=H)continue; if(idb[y][x]!=id&&mt[y][x]&&zb[y][x]>z+.02f)ol=1; if(!mt[y][x]&&(D[k][0]>0||D[k][1]>0))ol=1;} }
    F q=s*7.2f-.6f+(BY[j&3][i&3]/16.f-.47f)*.62f; int k=(int)floorf(q+.5f); if(ol)k=k>3?1:0; k=k<0?0:k>6?6:k; memcpy(out[j][i],PAL[mt[j][i]][k],3);{int m=mt[j][i];gl[j][i]=m==STAR?255:m==EYE?(k>3?120:0):m==VENOM?(k>2?200:90):0;}}
  if(flash>1){for(int j=0;j<H;j++)for(int i=0;i<W;i++){int l=out[j][i][0]*3+out[j][i][1]*6+out[j][i][2];int k=l>1500?2:l>760?1:0;static const u8 A[3][3]={{20,4,16},{220,20,40},{255,244,226}};memcpy(out[j][i],A[flash>2?2-k:k],3);}flash=0;}
  if(flash>0)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(BY[j&3][i&3]/16.f<flash)for(int c=0;c<3;c++)out[j][i][c]=(u8)(255-(255-out[j][i][c])*.15f);
}


// ================================================================ timeline
#define NO 768
#define OLD 528
#define G_HIT 24   // the punch
#define F_IN 48    // slow motion, inside
#define F_GLS 176  // he punches the glass
#define F_SW 272   // hours
#define F_FIX 336  // repair
#define F_HEAL 424 // the same hand, healed
#define F_BK 448   // back in the tank
static F shx,shy;
static F DT=1,TP_=-1; // scene time passed since the last frame, and the time of the last frame
static F bt_(int i,int j){return BY[j&3][i&3]/16.f-.5f;}
static void rampbg(int i,int j,const u8 (*R)[3],int n,F e){int k=(int)cl(e+bt_(i,j)*.9f+.5f,0,n-1);memcpy(bg[j][i],R[k],3);}
static F nz2(F x,F y){return .5f*sinf(x*.13f+2.1f*sinf(y*.071f))+.32f*sinf(y*.17f+1.7f*sinf(x*.11f)+1.3f)+.26f*sinf((x+y)*.29f+sinf(x*.31f))+.2f*sinf((x-y)*.37f);}
static void tri(F x0,F y0,F x1,F y1,F x2,F y2,F z,F s,int m,int id,int e){
#define SX(x) (((x)-cx)*cs+W/2)
#define SY(y) (((y)-cy)*cs+H/2)
  x0=SX(x0);x1=SX(x1);x2=SX(x2);y0=SY(y0);y1=SY(y1);y2=SY(y2);F A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<.5f)return;
  for(int j=(int)mx(0,mn(y0,mn(y1,y2)));j<=mn(H-1,mx(y0,mx(y1,y2)));j++)for(int i=(int)mx(0,mn(x0,mn(x1,x2)));i<=mn(W-1,mx(x0,mx(x1,x2)));i++){F X=i+.5f,Y=j+.5f,a=((x1-X)*(y2-Y)-(x2-X)*(y1-Y))/A,b=((x2-X)*(y0-Y)-(x0-X)*(y2-Y))/A,c=1-a-b;if(a<0||b<0||c<0)continue;F ed=mn(a,mn(b,c));px(i,j,z,s+(ed<.05f?.35f:0)+(m==BONE?.10f*(a-b):.18f*(fmodf(a*3+b*2,1)<.16f)),m,id,e);}
}
static void star(F x,F y,F r,int id){for(int k=0;k<4;k++)ell(x,y,r,r*.16f,k*.7854f,900,STAR,id,.6f,1);ell(x,y,r*.3f,r*.3f,0,901,STAR,id,.6f,1);}
// ================================================================ the room: wall, window with the sky, a clock whose hands can race
static void clock_(F x,F y,F r,F h,int id){ell(x,y,r*1.16f,r*1.16f,0,-70,WOOD,id,.05f,0);ell(x,y,r,r,0,-66,CREM,id+1,.12f,0);for(int k=0;k<12;k++){F a=k*.5236f;ell(x+cosf(a)*r*.80f,y+sinf(a)*r*.80f,r*.07f,r*.07f,0,-60,BLAK,id+2,-.1f,1);}
  for(int q=0;q<2;q++){F a=(q?h*6.2832f:h*.5236f)-1.5708f,L=q?.74f:.50f;F t[2][3]={{x,y,r*.07f},{x+cosf(a)*r*L,y+sinf(a)*r*L,r*(q?.05f:.075f)}};tube(2,t,q?RBC:BLAK,id+3+q,-56,q?.1f:-.1f,0);}ell(x,y,r*.10f,r*.10f,0,-52,BLAK,id+5,0,0);}
static void room(F par,F ng,F hour){
  static const u8 Wl[6][3]={{26,16,46},{42,26,68},{62,38,92},{88,54,114},{120,76,134},{160,106,146}};static const u8 Dy[6][3]={{70,120,196},{120,176,220},{196,206,196},{250,206,140},{255,176,106},{255,220,160}},Nt[6][3]={{6,8,30},{10,14,46},{16,22,64},{22,32,84},{30,44,104},{44,60,124}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F zz=SB*(1+(cs/SB-1)*par),x=(i+.5f-W/2)/zz+135+(cx-135)*par,y=(j+.5f-H/2)/zz+240+(cy-240)*par;
    F d=hypotf((x-200)/150,(y-130)/170);F e=(3.6f-2.1f*d)*(1-.45f*ng)+.5f*(fmodf(x+400,28)<14)-.3f;{F u=fmodf(x+407,28)-14,v=fmodf(y+400+(((int)((x+407)/28))&1)*21,42)-21;if(fabsf(u)+fabsf(v)*.7f<3.4f)e+=.9f;}rampbg(i,j,Wl,6,e);
    // window
    if(x>18&&x<92&&y>70&&y<184){F t=(y-70)/114*5;int f_=x<23||x>87||y<75||y>179||fabsf(x-55)<2||fabsf(y-127)<2;if(f_){static const u8 Fr[3][3]={{84,44,40},{150,90,60},{206,146,96}};memcpy(bg[j][i],Fr[(x<20.5f||y<72.5f||(fabsf(x-55)<2&&x<55)||(fabsf(y-127)<2&&y<127))?2:(x>89.5f||y>181)?0:1],3);}
      else{u8 a[3],b[3];rampbg(i,j,Dy,6,t);memcpy(a,bg[j][i],3);rampbg(i,j,Nt,6,t);memcpy(b,bg[j][i],3);F q=ez(ng);for(int c=0;c<3;c++)bg[j][i][c]=(u8)(a[c]+(b[c]-a[c])*q);F mdx=x-(30+50*hour/6),mdy=y-(98+18*powf((hour-3)/3,2)-10);if(q>.4f&&hypotf(mdx,mdy)<8.5f&&hypotf(mdx-4,mdy+2)>7)bg[j][i][0]=250,bg[j][i][1]=244,bg[j][i][2]=214;else if(q>.5f&&hs((int)(x*1.3f),(int)(y*1.3f)+50)<.012f)bg[j][i][0]=bg[j][i][1]=bg[j][i][2]=236;}}}
}
// ================================================================ tank
static void coral(F x,F y,F L,F a,F r,int d,int m,int id,F g){F b=a+.05f*sinf(g*.11781f+y*.05f+id)*(4-d);F X=x+cosf(b)*L,Y=y+sinf(b)*L;F t[2][3]={{x,y,r},{X,Y,r*.80f}};tube(2,t,m,id,-40+d,-.06f,0);if(d>0){coral(X,Y,L*.80f,a-.42f-.1f*hs(d,id),r*.74f,d-1,m,id,g);coral(X,Y,L*.74f,a+.38f+.2f*hs(d,id+9),r*.74f,d-1,m,id,g);}else ell(X,Y,r*1.15f,r*1.15f,0,-39,m,id,.10f,0);}
static void tank(F g,F par,F WL){ // WL: water line in world units (58 = full)
  static const u8 S[8][3]={{6,18,62},{8,38,94},{10,66,126},{16,104,156},{34,144,180},{82,188,196},{156,226,206},{230,252,226}};
  static const u8 A[6][3]={{30,18,48},{46,28,68},{70,42,88},{104,64,104},{150,98,112},{206,150,120}};F w=6.2832f/64;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F zz=SB*(1+(cs/SB-1)*par),x=(i+.5f-W/2)/zz+135+(cx-135)*par,y=(j+.5f-H/2)/zz+240+(cy-240)*par;
    F wl=WL+1.6f*sinf(x*.08f+g*w*2)+1.1f*sinf(x*.17f-g*w*3);
    if(y<wl){F d=hypotf((x-190)/130,(y+10)/110);rampbg(i,j,A,6,4.6f-3.4f*d);if(y>WL-13&&y<WL-9)memcpy(bg[j][i],A[5],3);}
    else if(y<wl+2.4f){bg[j][i][0]=226;bg[j][i][1]=255;bg[j][i][2]=246;}
    else{F t=(y-WL)/330;F ray=powf(mx(0,sinf((x+.42f*y)*.060f+.6f*sinf(g*w))),4)+.7f*powf(mx(0,sinf((x+.36f*y)*.113f+1.4f-.7f*sinf(g*w+1))),6);F e=5.6f-5.0f*powf(cl(t,0,1),.75f)+ray*1.7f*(1-.75f*t)+1.0f*expf(-powf((x-150)/70,2)-powf((y-250)/90,2));if(y<wl+9)e+=1.2f;rampbg(i,j,S,8,e);}
    F sy=374+5*sinf(x*.035f+1)+2.5f*sinf(x*.09f);if(y>sy){F c=sinf(x*.16f+2*sinf(y*.11f+g*w)+g*w)*sinf(y*.21f+1.6f*sinf(x*.07f-g*w));px(i,j,-34+(y-sy)*.02f,.70f-.30f*cl((y-sy)/110,0,1)-.10f*(y<sy+2?-1:0)+.12f*(fabsf(c)<.10f)-.12f*(sinf(y*.42f+1.8f*sinf(x*.045f))>.72f)-(hs((int)x,(int)y)<.03f?.15f:0),WSAND,-3,1);}}
  // far reef silhouettes, corals, rock
  coral(238,392,38,-1.62f,8.5f,4,CORA,21,g);coral(196,398,17,-1.45f,5.2f,3,CORB,22,g);
  for(int k=0;k<4;k++){F X=6+k*13,h=70+26*hs(k,3)-k*12;F t[12][3];for(int j=0;j<12;j++){F u=j/11.f;t[j][0]=X+3*sinf(g*w+u*2+k)*u;t[j][1]=330-h*u;t[j][2]=6.5f+2*u;}tube(12,t,CORB,30+k,-42-k,-.10f,0);ell(t[11][0],t[11][1]-1,8,3.4f,0,-40-k,BACK,34+k,.05f,0);}
  static const F Rk[9][4]={{-14,352,46,40},{26,384,40,24},{-6,392,50,26},{58,398,26,15},{-20,312,34,28},{262,410,30,18},{232,416,22,12},{12,346,24,20},{92,404,14,8}};for(int k=0;k<9;k++){ell(Rk[k][0],Rk[k][1],Rk[k][2],Rk[k][3],.1f*k,-30+k*.6f,ROCK,40+k,-.02f,0);for(int q=0;q<5;q++){F a=hs(k,q+20)*6.28f,r=.75f*sqrtf(hs(k,q+30));ell(Rk[k][0]+cosf(a)*r*Rk[k][2],Rk[k][1]+sinf(a)*r*Rk[k][3],Rk[k][2]*.16f,Rk[k][3]*.15f,0,-20+k*.6f,q%3?ROCK:CORA,40+k,q%3?-.20f:-.1f,0);}}
  // little fish, bubbles
  for(int k=0;k<5;k++){F u=g*w*.5f,X=196+k*13-9*(k&1)+10*sinf(g*w+k*.4f),Y=150+k%3*13+4*sinf(g*w*2+k);if(Y<WL)continue;ell(X,Y,6,3.2f,0,-46,YFSH,60+k,0,0);tri(X+5,Y,X+11,Y-4,X+11,Y+4,-46,.5f,YFSH,60+k,0);ell(X-3,Y-.6f,1,1,0,-40,BLAK,66+k,-.3f,1);}
  for(int k=0;k<12;k++){F per=64,u=fmodf(g+640+hs(k,51)*64,per)/per,X=24+hs(k,52)*230+3*sinf(u*12+k),Y=380-(380-WL)*u;F R=1.2f+2.2f*hs(k,53);if(Y>WL+3){ell(X,Y,R,R,0,-36,GLAS,70+k,-.1f,0);ell(X-R*.3f,Y-R*.3f,R*.3f,R*.3f,0,-34,STAR,70+k,.5f,1);}}
}
// ================================================================ the mantis shrimp, side view, facing right
static void Pbody(F u,F v,int*m,F*s){F q=fmodf(u,19);if(q<2.4f)*s-=.34f;else if(q<5.2f){*m=v>.1f?ORG:BLU;*s+=.05f;}else if(q>16)*s-=.10f;if(v>.62f){*m=q<5.2f?ORG:CREM;*s-=.06f;}else if(v<-.05f&&hypotf(fmodf(u,19)-11,(fmodf(v*3+9,1.f)-.5f)*8)<2.6f)*m=DKG;}
static void Pcara(F u,F v,int*m,F*s){F a=u*.23f,b=(v+1)*2.4f;F d=hypotf(fmodf(a+9,1.7f)-.85f,(fmodf(b+(((int)((a+9)/1.7f))&1)*.6f,1.2f)-.6f)*1.2f);if(v>.55f){*m=CREM;*s-=.03f;}else if(d<.34f){*m=DKG;*s-=.05f;}else if(d<.52f)*m=CREM;}
static void eye_(F x,F y,F a,F b,F an,F z,int id,F lx,F ly,F lid,F dir){ // big oval compound eye with a dark band; lid<0: angry
  ell(x,y,a*1.10f,b*1.08f,an,z,DKG,id,-.1f,0);ell(x,y,a,b,an,z+2,EYW,id+1,.06f,0);
  F c=cosf(an),s=sinf(an),zz=b*cs*.30f;for(int k=-1;k<=1;k++){F o=k*b*.17f;ell(x-s*o,y+c*o,a*.94f,b*.055f,an,z+zz+1,k?BLU:ORG,id+1,.05f,1);}
  ell(x+lx,y+ly,a*.40f,b*.40f,an,z+zz+2,BLAK,id+2,-.45f,1);ell(x+lx-a*.14f,y+ly-b*.17f,a*.17f,b*.14f,0,z+zz+4,STAR,id+3,.6f,1);
  if(lid!=0){ell(x-dir*0,y-b*(1.02f-lid*.55f),a*1.42f,b*.52f,dir*.42f,z+zz+6,GRN,id+4,.02f,0);}}
static void side(F g,F pn,F tx,F ty,F fear,F lk){ // pn 0..1: arm extension to (tx,ty)
  F w=6.2832f/32,br=1.2f*sinf(g*w),wind=pn<=0?ez(sg(g,G_HIT-9,G_HIT-1))*(g<G_HIT):0;F bp_=g>=0&&g<G_HIT?expf(-powf((g-6.5f)/2.6f,2))+expf(-powf((g-17.5f)/2.4f,2)):0;F ox=pn*7-wind*6-bp_*7,oy=br*.6f-pn*2+wind*2;
  {F k[5][3]={{-60,366,31},{-24,352,33},{18,328,32},{56,302+br*.4f,29},{88+ox*.6f,284+oy,23}},t[120][3];spl(5,k,120,t);tube(120,t,GRN,80,0,0,Pbody);
    for(int q=0;q<5;q++){F X=20+q*13,Y=346-q*8;F a=.5f*sinf(g*w*2-q*.9f);F s[3][3]={{X,Y,5.5f},{X+5*a,Y+13,4.5f},{X+10*a-2,Y+23,2.5f}};tube(3,s,ORG,82+q,-3+q*.1f,-.04f,0);}
    for(int q=0;q<3;q++){F X=62+q*11,Y=322-q*6,a=.35f*sinf(g*w*2+q*1.7f);F gy=378+q*3;F s[4][3]={{X,Y,4.4f},{X+8+3*a,Y+20,3.8f},{X+2+4*a,(Y+gy)*.5f+10,3.f},{X+6+3*a,gy,1.6f}},o[20][3];spl(4,s,20,o);tube(20,o,ORG,88+q,8+q,.03f,0);}
    F c[4][3]={{54,300,31},{74+ox*.4f,290+oy*.6f,30},{92+ox*.8f,280+oy,25},{106+ox,274+oy,17}},o[60][3];spl(4,c,60,o);tube(60,o,GRN,92,10,.05f,Pcara);}
  F hx=106+ox,hy=272+oy;
  // antennules
  for(int q=0;q<3;q++){F s[24][3];for(int j=0;j<24;j++){F u=j/23.f;s[j][0]=hx+6+u*(34+q*12)+7*u*sinf(g*w-u*4+q);s[j][1]=hy-10-u*(66-q*21)+22*u*u+5*u*cosf(g*w*2-u*3+q*2);s[j][2]=1.7f-.9f*u;}tube(24,s,ORG,96+q,6,.10f,0);}
  // antennal scales: blue paddles, red rim
  for(int q=0;q<2;q++){F a=-.30f+q*.62f+.13f*sinf(g*w*2+q*1.5f)-.35f*fear,X=hx+20,Y=hy+3+q*7;F ex=X+cosf(a)*9,ey=Y+sinf(a)*9;ell(ex,ey,20,9.6f,a,11+q*3,ORG,100+q*2,.10f,0);ell(ex+1,ey,16.5f,6.6f,a,16+q*3,BLU,101+q*2,.06f,0);}
  // eyes on stalks
  F wd=1+.14f*fear;for(int q=0;q<2;q++){F X=hx+(q?1:16)+1.5f*sinf(g*w+q),Y=hy-31-(q?0:3)+1.1f*cosf(g*w*2+q);F s[2][3]={{hx-(q?4:-6),hy-10,6.5f},{X,Y+8,5.2f}};tube(2,s,q?GRN:DKG,106+q,q?24:4,.05f,0);eye_(X,Y,(q?11.5f:9.5f)*wd,(q?14.5f:12.5f)*wd,.12f,q?30:8,110+q*8,3.6f*lk,1.8f*lk,-.05f+.30f*(1-fear),1);}
  // arms: far, then near with the club
  for(int q=0;q<2;q++){F e=q?pn:0;F sx=hx-18+q*-4,sy=hy+24-q*2,gx=hx+15+q*-3-wind*13,gy=hy+32+q*7-wind*4+1.4f*sinf(g*w*2+q*2);F ex=sx+16-wind*6+(q?e*9:0),ey=sy+27-e*16;F X=gx+(tx-gx)*e,Y=gy+(ty-gy)*e;
    F a[3][3]={{sx,sy,8},{(sx+ex)*.5f-2,(sy+ey)*.5f+3,10.5f},{ex,ey,8}},o[24][3];spl(3,a,24,o);tube(24,o,GRN,126+q*6,q?34:7,q?.05f:-.12f,0);F b[2][3]={{ex,ey,6.8f},{X-6*e,Y+4*(1-e),6.2f}};tube(2,b,ORG,127+q*6,q?36:8,q?.06f:-.10f,0);ell(ex,ey,7.5f,7.5f,0,q?38:8.5f,ORG,128+q*6,q?.02f:-.12f,0);
    ell(X,Y,13.8f-q*-1.4f,12.6f-q*-1.2f,.3f,q?42:9,GLV,129+q*6,q?.05f:-.10f,0);ell(X-5*(1-e)-8*e,Y+8*(1-e),7,4.4f,.3f+1.2f*e,q?48:9.6f,CREM,130+q*6,q?.05f:-.1f,0);if(q)ell(X-3,Y-5,4.2f,2.6f,-.5f,60,STAR,131+q*6,.4f,1);}
}
static struct{F x,y,vx,vy,r;}cb[260];
static void outside(F gi){ // gi runs -80..47; 0 is the first frame
  F g=gi;clr();roll(0);F h=g-G_HIT;int hit=h>=0;F q=hit?1.5f*expf(-h*.17f):0;shx=9*q*sinf(g*2.9f);shy=9*q*cosf(g*3.4f);
  F zm=hit?.40f*eo(sg(h,0,5))+.20f*ez(sg(h,6,24)):0,ti=.05f*sinf((g+80)*6.2832f/128*1.f)*0;cs=(1.0f+zm)*SB;cx=135+20*sg(zm,0,.6f)+shx;cy=240+24*sg(zm,0,.6f)+shy;
  tank(g,.75f,58);
  // finger comes down from the upper right; two pokes, then the punch
  F en=ez(sg(g,-62,-16)),off=1-en;F pk=g<G_HIT?expf(-powf((g-6)/3.2f,2))+expf(-powf((g-17)/3.f,2))+.0f:0;if(g<-2)pk+=.0f;F rec=hit?eo(sg(h,0,3)):0,sh_=hit?expf(-h*.10f)*sinf(h*1.5f):0,out_=hit?ez(sg(h,9,24)):0;
  F dx=off*92-pk*26+rec*13+sh_*6+out_*20,dy=-off*150+pk*12-rec*10-sh_*7-out_*26+1.6f*sinf(g*6.2832f/32)*(1-rec);
  F k[6][3]={{318,-40,31},{284,38,29},{250,108,26},{221,166,23.5f},{194,214,21},{171,249,16.5f}};for(int i=0;i<6;i++){F u=i/5.f;k[i][0]+=dx*(.35f+.65f*u)+rec*(i>3?(i-3)*(9+3*sh_):0);k[i][1]+=dy*(.35f+.65f*u)-rec*(i>3?(i-3)*(i-3)*5:0);}
  F t[260][3];spl(6,k,260,t);tube(260,t,SKIN,180,64,.02f,0);F tx=k[5][0],ty=k[5][1],px_=k[4][0]-tx,py_=k[4][1]-ty,L=hypotf(px_,py_);px_/=L;py_/=L;F an=atan2f(py_,px_);ell(tx+px_,ty+py_,16.4f*(1-.18f*rec),16.2f*(1+.12f*rec),an,64.2f,SKIN,180,.02f,0);
  {F nx=-py_,ny=px_;if(nx>0){nx=-nx;ny=-ny;}nx=-fabsf(py_);ny=-fabsf(px_);F X=tx+px_*9+nx*6.5f,Y=ty+py_*9+ny*6.5f;ell(X+px_*2,Y+py_*2,15.5f,10.8f,an,78,SKIN,181,-.12f,0);ell(X,Y,13.6f,9.2f,an,80,NEWC,182,.10f,0);ell(X-px_*10.5f,Y-py_*10.5f,3.6f,7.6f,an,83,STAR,182,.0f,1);ell(X+px_*2+nx*3,Y+py_*2+ny*3,7,1.7f,an,86,STAR,183,.4f,1);
    for(int jn=0;jn<2;jn++)for(int s=0;s<2;s++){int c0=(jn?106:176)+s*8;F qx=t[c0+1][0]-t[c0-1][0],qy=t[c0+1][1]-t[c0-1][1],l=hypotf(qx,qy),r=t[c0][2];F w[12][3];for(int j=0;j<12;j++){F u=-.9f+j*.11f;w[j][0]=t[c0][0]+qy/l*r*u+qx/l*2.5f*(1-u*u);w[j][1]=t[c0][1]-qx/l*r*u+qy/l*2.5f*(1-u*u);w[j][2]=.8f;}tube(12,w,SKIN,180,92,-.17f,0);}}
  // rest of the hand at the corner
  ell(k[0][0]+16,k[0][1]+60,30,44,.45f,58,SKIN,184,-.06f,0);ell(k[0][0]-60,k[0][1]+16,34,30,.3f,57,SKIN,185,-.05f,0);
  // where it goes through the surface
  for(int j=0;j<16;j++){F a=j*.3927f,X=k[2][0]-px_*-46,Y=59;X=0;for(int i=0;i<259;i++)if((t[i][1]-59)*(t[i+1][1]-59)<=0){X=t[i][0];break;}if(X>0)ell(X+cosf(a)*(36+3*sinf(g*.4f)),Y+sinf(a)*5,6,1.7f,0,sinf(a)>0?90:50,GLAS,190,.30f,1);}
  F pn=!hit?0:h<9?1-.0f*h:1-ez(sg(h,9,17));if(hit&&h<1)pn=1;F fear=g<0?.9f*ez(sg(g,-46,-30))*(1-ez(sg(g,-10,-2))):0;
  side(g,pn,tx-13+(hit?-rec*8:0),ty+3+rec*7,fear,g<-60?0:ez(sg(g,-60,-46)));
  if(hit){F bx=162,by=252;if(gi>=G_HIT&&TP_<G_HIT)for(int i=0;i<260;i++){F a=hs(i,61)*6.283f,sp=2+13*powf(hs(i,62),1.6f);cb[i].x=bx+6;cb[i].y=by-4;cb[i].vx=cosf(a)*sp+3.0f;cb[i].vy=sinf(a)*sp-2.5f;cb[i].r=1.5f+5.2f*powf(hs(i,63),3);}
    for(int i=0;i<260;i++){{F k_=powf(.86f,DT);cb[i].x+=cb[i].vx*DT;cb[i].y+=cb[i].vy*DT;cb[i].vx*=k_;cb[i].vy*=k_;cb[i].vy-=(.05f+(i%4==3)*.10f)*DT;}F R=cb[i].r*(i%4==3?.8f:1.f)*(1+.02f*h);if(h<9&&hypotf(cb[i].x-tx+10,cb[i].y-ty-6)<17)continue;ell(cb[i].x,cb[i].y,R,R*.92f,i,(i%3?30:120)+i*.05f,i%4==3?GLAS:RBC,300+i,.06f,0);}
    // vapour bubble flash at the knuckle and speed rings
    F b=h<6?eo(h/2.f+.4f)*(1-.12f*h):0;if(b>0)for(int j=0;j<14;j++){F a=j*.449f+h,r=17*b;ell(tx-16+cosf(a)*r,ty+4+sinf(a)*r,9*b*(1-.1f*h),8*b*(1-.1f*h),a,150+j*.1f,j%2?STAR:GLAS,600+j,.25f,1);}
    for(int n=0;n<2;n++){F r=(h-n*3)*13;if(r>0&&h-n*3<11)for(int j=0;j<90;j++){F a=j*.0698f;F s=(1-(h-n*3)/11.f);ell(bx+cosf(a)*r,by+sinf(a)*r,4.4f*s+.6f,1.5f*s+.4f,a+1.57f,160,GLAS,640+n,.2f,1);}}}
}
// ================================================================ he turns to the viewer: front view, boxing guard
static void glove(F X,F Y,F r,F an,F z,int id,F bias){ell(X,Y,r,r*.92f,an,z,GLV,id,.03f+bias,0);ell(X+cosf(an+1.57f)*r*.62f,Y+sinf(an+1.57f)*r*.62f,r*.74f,r*.36f,an,z+r*.27f+1,CREM,id+1,.05f+bias,0);ell(X-r*.36f,Y-r*.42f,r*.26f,r*.15f,-.5f,z+r*.4f+2,STAR,id+2,.5f,1);}
static void boxer(F X,F Y,F s,F t,const F*jab,F lean,F lk,F beck){ // jab[0..1]: 0 guard, 1 at the glass
  F w=6.2832f/16,b=sinf(t*w),bb=fabsf(sinf(t*w*.5f));F c0=cosf(lean),s0=sinf(lean);
#define BX(u,v) (X+s*((u)*c0-((v)-90)*s0))
#define BYY(u,v) (Y+s*((u)*s0+((v)-90)*c0+90))
  // tail fan and the body curling away behind
  for(int q=-3;q<=3;q++){F a=1.57f+q*.40f;F u=cosf(a)*52+q*13,v=98+sinf(a)*20;ell(BX(u,v),BYY(u,v),s*24,s*9.5f,a+lean,-14-abs(q),q&1?BLU:ORG,400+q,0,0);ell(BX(u+cosf(a)*13,v+sinf(a)*13),BYY(u+cosf(a)*13,v+sinf(a)*13),s*8,s*7,a,-8-abs(q),CREM,410+q,0,0);}
  // walking legs on the ground
  for(int q=0;q<6;q++){int sd=q&1?1:-1,r=q/2;F u0=sd*(20-r*2),v0=66+r*13,a=.16f*sinf(t*w*2+q*1.9f);F k[4][3]={{u0,v0,7},{sd*(46+r*4)+4*a*8,v0-6+r*6+3*b,6},{sd*(62+r*2),92+r*10,4.6f},{sd*(66-r*3)+a*14,118+r*5,2}},o[24][3];for(int j=0;j<4;j++){F u=k[j][0],v=k[j][1];if(j==3){k[j][0]=X+s*u;k[j][1]=Y+s*v;}else{k[j][0]=BX(u,v);k[j][1]=BYY(u,v);}k[j][2]*=s;}spl(4,k,24,o);tube(24,o,ORG,420+q,-2+r,.02f,0);}
  // belly: plates, one over the other
  for(int j=8;j>=0;j--){F v=22+j*11.5f,u=1.5f*sinf(j*.5f-t*w)*.6f,R=31-1.5f*j;ell(BX(u,v),BYY(u,v),s*R,s*11.5f,lean,2+(8-j)*2.2f,GRN,430+j,.02f,0);ell(BX(u,v+1.5f),BYY(u,v+1.5f),s*R*.62f,s*8.6f,lean,4.5f+(8-j)*2.2f,CREM,440+j,-.02f,0);ell(BX(u,v+7.4f),BYY(u,v+7.4f),s*R*.60f,s*1.6f,lean,6+(8-j)*2.2f,ORG,440+j,0,0);}
  // small arms under the mouth
  for(int q=-1;q<=1;q+=2)for(int r=0;r<2;r++){F k[3][3]={{q*(7+r*5),12,4.6f},{q*(13+r*6),25+r*4+2*b,4},{q*(5+r*5),32+r*5+3*b*q,2.2f}},o[14][3];for(int j=0;j<3;j++){F u=k[j][0],v=k[j][1];k[j][0]=BX(u,v);k[j][1]=BYY(u,v);k[j][2]*=s;}spl(3,k,14,o);tube(14,o,ORG,450+r+(q>0)*2,32+r,.05f,0);}
  F hy=-2.2f*bb;
  // paddles, antennae
  for(int q=-1;q<=1;q+=2)for(int r=0;r<2;r++){F a=(q>0?0:3.1416f)+q*(-.42f+r*.62f+.12f*sinf(t*w*2+r*2+q)),u=q*27+cosf(a)*21,v=3+hy+r*5+sinf(a)*21;ell(BX(u,v),BYY(u,v),s*27,s*12.5f,a+lean,14-r,ORG,460+r+(q>0)*2,.08f,0);ell(BX(u+q*1.5f,v),BYY(u+q*1.5f,v),s*22.5f,s*8.6f,a+lean,22-r,BLU,464+r+(q>0)*2,.05f,0);}
  for(int q=-1;q<=1;q+=2)for(int r=0;r<2;r++){F o[26][3];for(int j=0;j<26;j++){F z=j/25.f;F u=q*(7+z*(34+r*26)+6*z*sinf(t*w-z*5+q+r)),v=-16+hy-z*(66-r*22)+18*z*z;o[j][0]=BX(u,v);o[j][1]=BYY(u,v);o[j][2]=s*(2.2f-1.2f*z);}tube(26,o,ORG,470+r+(q>0)*2,30,.10f,0);}
  // head shield
  {ell(BX(0,2+hy),BYY(0,2+hy),s*31,s*25,lean,36,GRN,480,.04f,0);ell(BX(0,-13+hy),BYY(0,-13+hy),s*15,s*12,lean,46,GRN,481,.05f,0);for(int q=0;q<14;q++){F u=(hs(q,71)-.5f)*50,v=-8+hs(q,72)*24;if(hypotf(u/28,(v-2)/22)>.86f||(fabsf(u)<12&&v>2))continue;ell(BX(u,v+hy),BYY(u,v+hy),s*3.4f,s*2.8f,0,52,DKG,482,-.05f,0);}
    F o[9][3];for(int j=0;j<9;j++){F u=(j-4)*2.7f,v=14-3.2f*(1-powf((j-4)/4.f,2));o[j][0]=BX(u,v+hy);o[j][1]=BYY(u,v+hy);o[j][2]=s*1.8f;}tube(9,o,BLAK,484,60,-.25f,0);}
  // eyes
  for(int q=-1;q<=1;q+=2){F u=q*(20+1.2f*b*q),v=-36+hy+1.5f*sinf(t*w*2+q);F k[2][3]={{BX(q*9,-12+hy),BYY(q*9,-12+hy),s*9},{BX(u*.92f,v+13),BYY(u*.92f,v+13),s*8}};tube(2,k,GRN,486+(q>0),50,0,0);eye_(BX(u,v),BYY(u,v),s*16,s*19.5f,lean+q*.10f,58,490+(q>0)*8,-q*2.6f*s+lk*s,2.6f*s,.30f,(F)-q);}
  // arms
  for(int q=-1;q<=1;q+=2){F e=jab[q>0];F gx=q*(27-2*b*q),gy=33+3*b*q-beck*(q>0)*20*fabsf(sinf(t*.55f));F ex=q*(57-16*e),ey=58-14*e;F jx=q*5.f,jy=26;F u=gx+(jx-gx)*e,v=gy+(jy-gy)*e,r=19+44*e*e;
    F k[3][3]={{q*27,24,9},{q*50,38,13},{ex,ey,10}},o[24][3];for(int j=0;j<3;j++){F a=k[j][0],c=k[j][1];k[j][0]=BX(a,c);k[j][1]=BYY(a,c);k[j][2]*=s;}spl(3,k,24,o);tube(24,o,GRN,510+(q>0),70,0,0);
    F m[2][3]={{BX(ex,ey),BYY(ex,ey),s*9},{BX(u,v+6),BYY(u,v+6),s*(8+16*e*e)}};tube(2,m,ORG,512+(q>0),80,.02f,0);ell(m[0][0],m[0][1],s*10,s*10,0,82,ORG,514+(q>0),.03f,0);
    glove(BX(u,v),BYY(u,v),s*r,q*(-.35f)*(1-e),100+80*e,520+(q>0)*4,0);}
}
static void crackl(F X,F Y,F R,int sd,F z,int id){ // broken glass web: rays and rings
  for(int k=0;k<13;k++){F a=k*.4833f+.3f*hs(k,sd),l=R*(.55f+.75f*hs(k,sd+1));F o[14][3];int n=0;F x=X,y=Y;for(int j=0;j<14;j++){o[n][0]=x;o[n][1]=y;o[n][2]=(1.5f-.09f*j);n++;F A=a+(hs(k*17+j,sd+2)-.5f)*1.0f;x+=cosf(A)*l/13;y+=sinf(A)*l/13;}tube(n,o,STAR,id,z,.2f,0);for(int j=0;j<n;j++)o[j][0]+=1.3f,o[j][1]+=1.3f;tube(n,o,GLAS,id,z-.5f,-.30f,0);}
  for(int r=1;r<4;r++)for(int k=0;k<13;k++){if(hs(k*3+r,sd+5)<.30f)continue;F a0=k*.4833f+.3f*hs(k,sd),a1=(k+1)*.4833f+.3f*hs((k+1)%13,sd),d=R*(.12f+.19f*r)*(.8f+.3f*hs(k,sd+r+7));F o[2][3]={{X+cosf(a0)*d,Y+sinf(a0)*d,1.f},{X+cosf(a1)*d*1.06f,Y+sinf(a1)*d*1.06f,.8f}};tube(2,o,STAR,id,z-.2f,.1f,0);}
}
#define C_P1 6
#define C_P2 16
static const int JB[5][2]={{34,0},{40,1},{45,0},{49,1},{52,0}};
static F jb_(F t,F a){F u=t-a;return u<-2?0:u<0?sg(u,-2,0):u<1.5f?1:1-ez(sg(u,1.5f,6));}
static void front(F c){
  clr();roll(0);F t=c;F jab[2]={jb_(t,C_P1),jb_(t,C_P2)};for(int k=0;k<5;k++)jab[JB[k][1]]=mx(jab[JB[k][1]],.86f*jb_(t,JB[k][0]));
  F bump=0;for(int k=0;k<3;k++)bump=mx(bump,jb_(t,59+k*5));if(bump>0){jab[0]=mx(jab[0],.27f*bump);jab[1]=mx(jab[1],.27f*bump);}if(t>88)jab[1]=mx(jab[1],.45f*jb_(t,91));F br=t-C_P2,q=t>=C_P1?.55f*expf(-(t-C_P1)*.35f):0;if(br>=0)q=1.5f*expf(-br*.14f);for(int k=0;k<5;k++)if(t>=JB[k][0])q=mx(q,.38f*expf(-(t-JB[k][0])*.5f));shx=8*q*sinf(t*2.9f);shy=8*q*cosf(t*3.5f);cs=SB*(1+.03f*sg(t,56,96));cx=135+shx;cy=240+shy;
  F fall=br<0?0:ez(sg(br,0,20));F WL=58+350*powf(fall,1.2f);
  if(br<21){F D_=br<0?0:230*ez(sg(br,1,17));cy-=D_;tank(t+48,.8f,WL-D_*.8f);cy+=D_;if(br>=0){static u8 sv[H][W][3];static u8 sm[H][W];memcpy(sv,bg,sizeof bg);room(.4f,0,2);for(int j=0;j<H;j++)for(int i=0;i<W;i++){F y=(j+.5f-H/2)/cs+cy;if(y>WL-14)memcpy(bg[j][i],sv[j][i],3);if(mt[j][i]&&y<WL&&idb[j][i]>=60&&idb[j][i]<90)mt[j][i]=0,zb[j][i]=-1e9;}if(WL>60)clock_(214,132,25,2.1f,900);}}
  else{room(.4f,0,2);clock_(214,132,25,2.1f,900);}
  F land=sg(br,2,20);
  // table with what is left of the sea on it
  if(br>=0){F ty=372+(1-eo(sg(br,0,10)))*140;for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;if(y<ty)continue;F d=(y-ty)/110;int pl=fabsf(fmodf((x-135)/(1+d*.9f)+800,44)-22)>21;F pud=hypotf((x-135)/(126+6*sinf(x*.09f)),(y-ty-52)/(38+4*sinf(x*.05f+2)))+.05f*sinf(x*.21f+y*.3f);if(pud<1){F e=.42f+.30f*(sinf(y*.5f+2*sinf(x*.05f+t*.12f)+t*.10f)>.72f)+.35f*(pud>.94f)+.1f*(1-d);px(i,j,-30,e,XRF,-5,1);}else px(i,j,-30,.50f-.16f*d+(y<ty+3?.25f:0)-.22f*pl+.08f*(sinf(x*.02f+y*1.1f+2*sinf(x*.06f))>.8f),WOOD,-5,1);}}
  // a stunned fish flops about
  if(br>=8)for(int k=0;k<2;k++){F u=fmodf(t*.9f+k*7,12)/12,h=fabsf(sinf(u*3.1416f)),X=k?228:44,Y=(k?424:436)-h*26,a=.7f*sinf(u*6.28f)+k*3.1416f;ell(X,Y,13,8,a,120,YFSH,920+k,.02f,0);F ex=X-cosf(a)*12,ey=Y-sinf(a)*12,f_=5*sinf(t*1.8f);tri(ex,ey,ex-cosf(a)*11-sinf(a)*(8+f_),ey-sinf(a)*11+cosf(a)*(8+f_),ex-cosf(a)*11+sinf(a)*(8-f_),ey-sinf(a)*11-cosf(a)*(8-f_),119,.6f,YFSH,920+k,0);ell(X+cosf(a)*6,Y+sinf(a)*6-2,3.4f,3.4f,0,130,STAR,924+k,.1f,1);ell(X+cosf(a)*6.6f,Y+sinf(a)*6.6f-2,1.5f,1.5f,0,133,BLAK,926+k,-.3f,1);}
  // the fighter: rides the wave out, slips, then plants his feet
  {F s=.80f+.54f*eo(land)+.02f,Y=232+12*eo(land)-46*sinf(land*3.1416f)*(br>=0),X=135+(br>=0?16*sinf(br*.5f)*(1-sg(br,8,26)):0);F lean=br>=0?.34f*sinf(br*.45f)*(1-sg(br,6,26)):0;F bob=t>30?1:0;X+=bob*9*sinf(t*6.2832f/32);Y-=bob*4*fabsf(sinf(t*6.2832f/16));
    boxer(X,Y,s,t,jab,lean+bob*.10f*sinf(t*6.2832f/32),1.5f*sinf(t*.2f),t>=74&&t<90);
    for(int k=0;k<3;k++){F e=t-59-k*5;if(e>=0&&e<3)star(X,Y-6,26*(1-e/3.5f)+4,1251);}}
  if(t>=66&&t<92){F e=t-66,yy=20+e*e*.95f,A=.3f+e*.14f;if(yy<500)tri(238+cosf(A)*20,yy+sinf(A)*20,238+cosf(A+2.2f)*17,yy+sinf(A+2.2f)*17,238+cosf(A+4.1f)*15,yy+sinf(A+4.1f)*15,390,.5f,GLAS,1252,0);}
  // cracks in the glass right in front of us
  if(t>=C_P1&&br<0){crackl(128,250,30+90*eo(sg(t,C_P1,C_P1+4)),11,400,940);}
  if(br>=0&&br<2)crackl(142,246,330,23,400,941);
  // it bursts at us
  if(br>=0){for(int k=0;k<54;k++){F a=k*.3633f*6.283f,d0=20+130*hs(k,81),v=7+15*hs(k,82),e=br;F X=142+cosf(a)*(d0*.8f+v*e),Y=246+sinf(a)*(d0*1.2f+v*e*1.2f)+.35f*e*e,R=(9+20*hs(k,83))*(1+.16f*e),A=hs(k,84)*6.28f+e*(hs(k,85)-.5f)*.7f;if(e>17)continue;F f_=.35f+.65f*fabsf(cosf(e*.35f+k));tri(X+cosf(A)*R,Y+sinf(A)*R*f_,X+cosf(A+2.2f)*R*.8f,Y+sinf(A+2.2f)*R*.8f*f_,X+cosf(A+3.9f)*R*.7f,Y+sinf(A+3.9f)*R*.7f*f_,300+k,.42f+.4f*hs(k,86)*f_,GLAS,950+k,0);}
    for(int k=0;k<190;k++){F a=hs(k,91)*6.283f,v=3+12*hs(k,92),e=br-hs(k,93)*9;if(e<0||e>20)continue;F X=135+(hs(k,94)-.5f)*190+cosf(a)*v*e,Y=mn(WL+60,330)-40*hs(k,95)+sinf(a)*v*e*.6f-3*e+.45f*e*e;F R=(1.8f+5*powf(hs(k,96),2))*(1+.06f*e);ell(X,Y,R*1.2f,R,a,200+k*.1f,k%4?GLAS:CARTI,1010+k,.02f,0);}
    // teeth of glass left in the frame
    for(int k=0;k<30;k++){int sd=k%4;F p_=(k/4)/7.f+hs(k,97)*.06f,L=15+34*hs(k,98),w_=13+16*hs(k,99);F X,Y,nx=0,ny=0;if(sd==0){X=p_*290-10;Y=-4;ny=1;L*=.6f;}else if(sd==1){X=p_*290-10;Y=484;ny=-1;L*=.8f;}else if(sd==2){X=-3;Y=p_*490;nx=1;}else{X=273;Y=p_*490;nx=-1;}tri(X-ny*w_,Y-nx*w_,X+ny*w_,Y+nx*w_,X+nx*L+ny*(hs(k,96)-.5f)*w_,Y+ny*L+nx*(hs(k,96)-.5f)*w_,380,.34f+.3f*hs(k,95),GLAS,1210+k,0);}}
  for(int k=0;k<5;k++){F e=t-JB[k][0];if(e>=0&&e<4)star(135+(k%2?8:-8),268,44*(1-e/4.5f)+8,1250);}
}
// ================================================================ hours: the whole hand, one finger up
static F LK[7][3];static F swk;
static F SJ=0;static F jn_(F y){return 1+SJ*(-.20f*expf(-powf((y-318)/13,2))-.17f*expf(-powf((y-222)/12,2))+.07f*expf(-powf((y-272)/26,2))+.05f*expf(-powf((y-170)/30,2)));}
static void fat_(F y,F*xc,F*r){static F q[200][3];static F key=-9;if(key!=swk){key=swk;spl(7,LK,200,q);}int b=0;F bd=1e9;for(int i=0;i<200;i++){F d=fabsf(q[i][1]-y);if(d<bd){bd=d;b=i;}}*xc=q[b][0];*r=q[b][2]*jn_(y);}
static void hand(F t,F xr,F ok){ if(ok)t=0; // t 0..63 hours, xr: x-ray scan line in world y (<0 none)
  clr();F u=mn(1,t/62.f),sw=powf(ez(cl(u*1.06f,0,1)),1.1f),beat=fmodf(t,11.f)+ok*50,th=expf(-beat*.38f)*(.30f+.70f*sw),S=sw*(1+.06f*th)+.03f*th;swk=S+t*1e-4f+ok;F q=.32f*th*sw;shx=3*q*sinf(t*2.9f);shy=3*q*cosf(t*3.7f);cs=(1.12f-.09f*sw)*SB;roll(0);cx=135+shx;cy=236+shy;F ng=ez(sg(u,.10f,.80f));
  room(.6f,ng,6*u);clock_(222,128,27,2.1f+6*u+ok*.6f,900);
  F wt=.5f*sinf(t*.5f)+2.6f*sw*sinf(t*.55f);F ox=-18;
  F A[7][3]={{146,560,40},{126,344,28.5f},{120,286,25.5f},{113,240,25},{108,198,23.5f},{118,154,22},{137,124,17.5f}},B[7][3]={{146,560,40},{127,350,35},{119,300,43},{114,250,45},{114,206,48},{121,164,51},{129,132,44}};
  if(ok){static const F G[7][3]={{146,560,40},{126,344,28.5f},{120,286,25.5f},{117,240,24.5f},{115,196,22.5f},{114,152,21},{114,120,17.5f}};memcpy(A,G,sizeof A);F wv=17*sinf((ok-1)*.62f);for(int i=2;i<7;i++){A[i][0]+=wv*powf((i-1)/5.f,1.5f);A[i][1]+=fabsf(wv)*.03f*(i-1);}swk=-5-ok;}
  for(int i=0;i<7;i++)for(int c=0;c<3;c++)LK[i][c]=A[i][c]+(B[i][c]-A[i][c])*S+(c==0?ox+22+wt*i*.32f:0);
  // the fist seen from the back: wrist, back of the hand, three knuckles, thumb tucked at the side
  {F k[5][3]={{150,560,58},{150,500,60},{156,452,70},{164,414,70},{168,392,62}},o[90][3];for(int i=0;i<5;i++)k[i][0]+=ox;spl(5,k,90,o);tube(90,o,SKIN,58,0,-.02f,0);ell(166+ox,398,63,46,0,.1f,SKIN,58,-.02f,0);
    static const F Kn[3][4]={{178,352,29,32},{216,366,27,30},{246,388,22,27}};for(int n=0;n<3;n++){F X=Kn[n][0]+ox,Y=Kn[n][1];F f_[4][3]={{X-14+n*-3,Y+92,30},{X-7,Y+52,29},{X-1,Y+16,28-n*2.f},{X,Y,Kn[n][2]*.96f}},o2[50][3];spl(4,f_,50,o2);tube(50,o2,SKIN,58,1-n*.3f,-.01f,0);ell(X,Y-1,Kn[n][2]*.98f,Kn[n][2]*.92f,0,5-n*.5f,SKIN,53+n,.03f,0);for(int z=0;z<3;z++){F c[10][3];for(int j=0;j<10;j++){F v=-1+j*2/9.f;c[j][0]=X+v*12;c[j][1]=Y+9+z*5+3*v*v;c[j][2]=.9f;}tube(10,c,SKIN,53+n,36,-.20f,0);}
      }
    F th_[4][3]={{128,560,44},{84,440,28},{72,396,21},{84,362,17}},o3[60][3];for(int i=0;i<4;i++)th_[i][0]+=ox;spl(4,th_,60,o3);tube(60,o3,SKIN,52,10,0,0);ell(th_[3][0],th_[3][1],17,16.5f,0,10.1f,SKIN,52,0,0);for(int z=0;z<2;z++){F c[9][3];for(int j=0;j<9;j++){F v=-.8f+j*.2f;c[j][0]=th_[2][0]+v*20;c[j][1]=396+z*6+3*v;c[j][2]=.8f;}tube(9,c,SKIN,52,40,-.2f,0);}}
  F Q[420][3];SJ=ok?0:S;spl(7,LK,420,Q);for(int i=0;i<420;i++)Q[i][2]*=jn_(Q[i][1]);tube(420,Q,SKIN,60,20,0,0);F tr=LK[6][2],tx=LK[6][0],ty=LK[6][1];ell(tx,ty,tr*.99f,tr*.97f,0,20.2f,SKIN,60,0,0);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60&&(j+.5f-H/2)/cs+cy>352){idb[j][i]=58;if(j&&idb[j-1][i]==60)zb[j][i]=zb[j-1][i];}
  F Rb=6+235*powf(u,.80f),by0=150;
  if(!ok)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]>=52&&idb[j][i]<=60&&mt[j][i]==SKIN){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,xc,r;fat_(y,&xc,&r);F a=asinf(cl((x-xc)/(r+.01f),-1,1));int fin=idb[j][i]==60;F dx=fin?a*r*.5f:(x-xc)*.9f,dy=(y-by0)*.88f,n=nz2(x-xc,y);F d=hypotf(dx,dy)-n*(9+16*sw)+bt_(i,j)*7;F sp=hs((int)(x/1.6f)+700,(int)(y/1.6f)+90);if(!fin)d+=34;
      F v=sh[j][i];if(d<Rb*.16f){mt[j][i]=BLAK;v+=.16f;}else if(d<Rb*.70f){mt[j][i]=PURP;v+=.06f+(n>.35f?.07f:0);}else if(d<Rb)mt[j][i]=INFL;if(d>Rb*.45f&&d<Rb*1.12f&&sp<.07f)mt[j][i]=d<Rb*.75f?BLAK:PURP;
      if(sw>.2f&&fin){F s2=powf(cl(1-fabsf((a+.62f)/.26f),0,1),2)*cl(1-fabsf(y-180)/110,0,1);v+=.26f*sw*s2;}v+=.07f*th*sw;sh[j][i]=v;}
  for(int k=0;k<2;k++)for(int s=-1;s<=1;s++){F y=(k?318:222)+s*5,xc,r;fat_(y,&xc,&r);F c[18][3];for(int j=0;j<18;j++){F a=-.95f+j*.1118f;c[j][0]=xc+sinf(a)*r;c[j][1]=y+(s*2+3*S)*cosf(a*1.5f);c[j][2]=(s?.8f:1.1f+.9f*S);}tube(18,c,(k?u>.80f:sw>.25f)?PURP:SKIN,60,60,-.30f,0);}
  if(ok){F nx=tx+(LK[6][0]-LK[5][0])*.1f,ny=ty+14,tl=(LK[6][0]-LK[5][0])/32;F e_[14][3],c[14][3];for(int j=0;j<14;j++){F v=-1+j*2/13.f,w=13*powf(mx(.05f,1-powf(fabsf(v),3.4f)),.5f);e_[j][0]=c[j][0]=nx-v*18*tl;e_[j][1]=c[j][1]=ny+v*18;e_[j][2]=w+2.4f;c[j][2]=w;}tube(14,e_,SKIN,60,70,-.20f,0);tube(14,c,NEWC,66,72,.06f,0);tube(4,c,CREM,67,80,.12f,0);F h[6][3];for(int j=0;j<6;j++){h[j][0]=c[4+j][0]-5.5f;h[j][1]=c[4+j][1];h[j][2]=1.4f;}tube(6,h,STAR,68,90,.4f,0);F e=ok-9;if(e>=0&&e<9)star(nx+6,ny-8,26*sinf((e+1)/10.f*3.1416f),1250);
    for(int j=0;j<5;j++){F xc,r;fat_(196+j*5,&xc,&r);ell(xc-5+j*2.4f,196+j*5,1.5f,3.2f,.5f,80,CREM,69,.02f,1);}return;}
  // nail bed: plainly a finger that lost its nail
  {F k=1+.62f*S,nx=tx+1-3*S,ny=ty+17+17*S,tl=-.10f-.05f*S;F cc=cosf(tl),ss=sinf(tl);
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){if(idb[j][i]!=60)continue;F x=(i+.5f-W/2)/cs+cx-nx,y=(j+.5f-H/2)/cs+cy-ny;F U=(x*cc-y*ss)/(13.5f*k),V=(x*ss+y*cc)/(19*k);F q4=powf(fabsf(U),3.f)+powf(fabsf(V),3.f);if(q4>1.55f)continue;F s0=sh[j][i];
      if(q4>1){mt[j][i]=sw>.3f?PURP:SKIN;sh[j][i]=s0+(y<0?-.16f:.12f);continue;}
      F W_=1.05f-.0f*V;mt[j][i]=q4>.86f?BLOODD:V>.52f+.16f*U*U?RBC:INFL;sh[j][i]=q4>.86f?.34f:V>.52f+.16f*U*U?.36f:.60f-.20f*powf(fabsf(U+.25f),1.7f)-.10f*(V<-.70f)+.03f*sinf(U*9);idb[j][i]=66;}
    for(int j=0;j<1;j++){F L=20+70*u,x0=nx-2*k,y0=ny+15*k;F c2[24][3];for(int n=0;n<24;n++){F w=n/23.f,y=y0+L*w,xc,r;fat_(y,&xc,&r);F o=(x0-nx)*(1-.25f*w);c2[n][0]=(x0)*(1-ez(cl(w*2,0,1)))+(xc+o)*ez(cl(w*2,0,1))+1.3f*sinf(w*4+j*2);c2[n][1]=y;c2[n][2]=(j?2.f:2.7f)*(1-.45f*w)*(1+.25f*S)+(n>19?1.5f*S+.8f:0);}tube(24,c2,RBC,90+j,110,-.05f,0);ell(c2[23][0]-.8f,c2[23][1]-1,1.1f,1.5f,0,130,STAR,90+j,.4f,1);}}
  // it throbs: short pain strokes on each beat
  if(xr<0&&sw>.12f&&beat<6){F g=beat/6;for(int j=0;j<7;j++){F a=-3.75f+j*.72f,R0=tr*1.0f+9+10*eo(g),X=tx+1,Y=ty+10;F l[2][3]={{X+cosf(a)*(R0+3),Y+sinf(a)*(R0+3),2.6f*(1-.6f*g)},{X+cosf(a)*(R0+13*(1-.4f*g)),Y+sinf(a)*(R0+13*(1-.4f*g)),1.6f*(1-.6f*g)}};tube(2,l,EYE,144,15,.25f,0);}}
  // a plaster tries its best: stretches, then flies off flat like a plaster does
  {const int TP=31;F y=268,xc,r;fat_(y,&xc,&r);F HW=11.5f;F X=xc,Y=y,A=0,s=1,fl=1,LL=1e9;int fly=t>=TP;F e=t-TP;if(fly){X=xc+20+6.4f*e;Y=y-11*e+.62f*e*e;A=.5f+e*.42f;s=1+.045f*e;fl=.40f+.60f*fabsf(cosf(e*.34f));LL=43*s;}
    if(!fly||e<26){F cc=cosf(A),ss=sinf(A);for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx-X,yy=(j+.5f-H/2)/cs+cy-Y,U,V,sd;if(!fly){if(idb[j][i]!=60&&idb[j][i]!=90&&idb[j][i]!=91)continue;F a=asinf(cl(x/(r+.5f),-1,1));U=a*r;V=yy-5*cosf(a)*.6f+3;if(fabsf(V)>HW*(1-.22f*S))continue;sd=.86f-.42f*powf(fabsf(a+.35f)/1.9f,1.6f)-(fabsf(V)>HW*(1-.22f*S)-1.3f?.22f:0);}
        else{U=x*cc+yy*ss;V=(-x*ss+yy*cc)/fl;F ov=mx(0,fabsf(U)-(LL-HW*s));if(fabsf(U)>LL||hypotf(ov,V)>HW*s)continue;sd=.74f+.16f*cosf(U*.05f/s+e*.5f)-(hypotf(ov,V)>HW*s-1.6f?.25f:0);}
        F q=fly?s:1+.0f;F pw=(fly?13:12+4*S)*q,ph_=8.2f*q;int m=FANG;F un=U/q,vn=V/q;if(fabsf(U)<pw&&fabsf(V)<ph_){m=fly?STAR:CREM;sd+=.05f-(fabsf(U)>pw-1.2f||fabsf(V)>ph_-1.2f?.22f:0)-.06f*(((int)floorf(un/2.4f)+(int)floorf(vn/2.4f))&1);if(m==STAR)m=CREM;if(fly&&hypotf(un+2,vn)<5.5f)m=INFL,sd-=.2f;}else{m=CORB;sd=.52f+.42f*sd-.05f;F gu=fmodf(fabsf(un)+.01f,5.2f)-2.6f,gv=fmodf(fabsf(vn)+3.f,6.f)-3.f;if(hypotf(gu,gv)<.85f&&fabsf(U)>pw+2)sd-=.24f;}
        px(i,j,fly?320:131,cl(sd,0,1),m,140,0);}
      if(!fly&&t>TP-9)for(int q=-1;q<=1;q+=2)for(int j=0;j<3;j++){F a=j*.6f-.6f+(q>0?0:3.14f);F l[2][3]={{xc+cosf(a)*(r+7),y+sinf(a)*14,1.3f},{xc+cosf(a)*(r+13+2*sinf(t*2.f)),y+sinf(a)*22,.8f}};tube(2,l,STAR,143,160,.3f,0);}
      if(fly&&e<4)star(xc,y,36*(1-e/5),1250);}}
  // x-ray: everything the scan has passed turns to bone and shadow
  if(xr>=0){static u8 keep[H][W];memset(keep,0,sizeof keep);for(int j=0;j<H;j++){F y=(j+.5f-H/2)/cs+cy;if(y<xr)for(int i=0;i<W;i++){int fl=mt[j][i]&&zb[j][i]>-40;F s=fl?.30f+.30f*sh[j][i]:.10f+.05f*(((i/12)&1)^((j/12)&1));mt[j][i]=XRF;sh[j][i]=s;idb[j][i]=fl?2:1;em[j][i]=1;zb[j][i]=0;keep[j][i]=1;}}
    static F zs[H][W];memcpy(zs,zb,sizeof zb);for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(!keep[j][i])zb[j][i]=1e8;
    #define BN(x0,y0,x1,y1,r0,r1,r2,ID) {F k_[5][3]={{(x0),(y0),r0},{(x0)+((x1)-(x0))*.16f,(y0)+((y1)-(y0))*.16f,r0*.85f},{((x0)+(x1))*.5f,((y0)+(y1))*.5f,r1},{(x0)+((x1)-(x0))*.86f,(y0)+((y1)-(y0))*.86f,r2*.85f},{(x1),(y1),r2}},o_[60][3];spl(5,k_,60,o_);tube(60,o_,XRB,ID,20,-.12f,0);ell((x0),(y0),r0,r0*.7f,0,20,XRB,ID,-.12f,0);ell((x1),(y1),r2,r2*.7f,0,20,XRB,ID,-.12f,0);}
    F X0=LK[0][0],Xm=LK[2][0],Xt=LK[4][0];BN(X0+6,480,X0+2,378,17,10,17,700);BN(X0,350,Xm,262,15,9,14,701);
    BN(186+ox,500,182+ox,408,11,7,12,703);BN(214+ox,510,214+ox,420,10,6.5f,11,705);BN(242+ox,520,240+ox,436,9,6,10,707);for(int n=0;n<3;n++)ell((n==0?179:n==1?216:245)+ox,n==0?362:n==1?376:396,12-n,14-n,0,20,XRB,711+n,-.12f,0);BN(98+ox,476,84+ox,428,11,7,10,709);BN(76+ox,410,82+ox,374,9,6,7,710);
    BN(Xm,240,Xt+1,205,14,11,13,702);
    static const F Fr[9][5]={{0,186,12,7,.1f},{-15,172,9,5,1.1f},{14,168,10,5,-.8f},{-3,158,8,6,.5f},{-19,146,8,4.5f,2.2f},{17,144,9,5,.7f},{1,136,10,6,-.4f},{-11,120,8,5,.9f},{12,117,8,4.5f,-1.2f}};for(int k=0;k<9;k++){F X=Xt-1+Fr[k][0]*1.25f,Y=Fr[k][1],a=Fr[k][4],c=cosf(a),s=sinf(a),L=Fr[k][2]*(1.1f+.8f*hs(k,7)),w=Fr[k][3]*(.7f+.7f*hs(k,8));tri(X-c*L,Y-s*L,X+c*L*.8f-s*w,Y+s*L*.8f+c*w,X+c*L*.3f+s*w*1.3f,Y+s*L*.3f-c*w*1.3f,30,.78f,XRB,730+k,0);tri(X-c*L,Y-s*L,X-s*w*1.2f,Y+c*w*1.2f,X+c*L*.8f-s*w,Y+s*L*.8f+c*w,30,.62f,XRB,730+k,0);}
    for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(!keep[j][i])zb[j][i]=zs[j][i];
    for(int j=0;j<H;j++){F y=(j+.5f-H/2)/cs+cy,d=fabsf(y-xr);if(d<2.2f)for(int i=0;i<W;i++)px(i,j,1e6,.95f,d<1?STAR:ANTI,990,1);}}
  else for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(mt[j][i]&&zb[j][i]>-40)sh[j][i]-=.05f*ng;
}
// ================================================================ inside: the fingertip cut open, pointing down, nail on the right. local time 0..95, repair 0..127
typedef struct{F x,y,X,Y,vx,vy,a,b,an,s,t0,bd,z;int m,ty,st,sh;}P;
enum{T_SK,T_FAT,T_BO,T_MA,T_VES,T_CAR};enum{OFF,ATT,LOO};
#define MP 6000
static P p[MP];static int np;static struct{F x,y,vx,vy,t0,r;int on,m;}bl[1500];static int nb=0;
#define XC 150.f
#define YB 322.f
#define TH1 16
#define TB0 33
#define TH2 64
#define HLD 32 // the broken bone hangs there, close up, before the nail comes
#define BXX 86.f
#define BYYY 246.f
static F hw_(F y){F h=62+3*sinf((y-60)*.035f);if(y>228){F t=(y-228)/(YB-228);h*=sqrtf(mx(0,1-t*t));}return h;}
static F bh_(F y){ // half width of the last bone
  if(y<138||y>294)return -1;F h=y<205?28-14*ez(sg(y,138,196)):14+9*ez(sg(y,205,262));if(y<146)h*=sqrtf(sg(y,134,146));if(y>274)h*=sqrtf(mx(0,1-powf((y-274)/20,2)));return h;}
static F bm_(F y){if(y>127)return -1;F h=24+6*ez(sg(y,80,116));if(y>112)h*=sqrtf(mx(0,1-powf((y-112)/15,2)));return h;}
#define NS 11
static const F SE[NS][2]={{140,152},{168,156},{152,176},{143,200},{161,204},{150,224},{137,246},{160,248},{147,266},{168,272},{140,284}};
static F sx_[NS],sy_[NS],sa[NS]; // where each splinter is now
static F DEP,CRK,BLS,TL,RT_;static int NAILON;static F RG[4]; 
static void D(F x,F y,F*dx,F*dy,F*lit){F e=0,g=0,li=0;F xl=XC-hw_(y);F s=(y-BYYY)/36;F q=mx(0,x-xl);e=DEP*expf(-s*s)*expf(-q/66);g=DEP*.22f*s*expf(-s*s)*expf(-q/60);F dd=hypotf(x-BXX,y-BYYY)+.1f,ux=(x-BXX)/dd,uy=(y-BYYY)/dd;
  for(int n=0;n<4;n++)if(RG[n]>0){F w=(dd-RG[n])/9;F k=expf(-w*w)*mx(0,1-RG[n]/330);e+=ux*10*k;g+=uy*10*k;li+=.85f*k;}
  F r=BLS*26*expf(-dd/70);e+=ux*r;g+=uy*r;F sw=TL*(y+40)/360;*dx=e+sw;*dy=g-fabsf(sw)*.10f;*lit=li;}
static void addp(F x,F y,F a,F b,F an,int m,int ty,F z){P*q=p+np;memset(q,0,sizeof*q);q->x=x;q->y=y;q->a=a;q->b=b;q->an=an;q->m=m;q->ty=ty;q->st=ATT;q->s=rn();q->sh=-1;q->bd=99;q->z=z;np++;}
static F vx_(F y){return 113+4*sinf(y*.04f);}
static void build(){np=0;
  for(int l=0;l<70;l++)for(int c=0;c<34;c++){F y=-8+l*5.05f,x=78+c*5.6f+(l&1)*2.8f;F h=hw_(y);if(y>YB)continue;F ed;{ed=1e9;for(int k=-12;k<=12;k++){F yy=y+k*2.5f,hh=hw_(yy);if(yy>YB)hh=0;ed=mn(ed,hypotf(x-(XC+hh),yy-y));ed=mn(ed,hypotf(x-(XC-hh),yy-y));}}
    if(fabsf(x-XC)>h||ed<2.0f)continue;x+=ru(-.45,.45);y+=ru(-.4,.4);F b=bh_(y),b2=bm_(y);F bx=fabsf(x-XC-2);
    if(b>0&&bx<b){int ma=bx<b-7.5f&&y>150&&y<282;int i=np;addp(x,y,ma?3.3f:3.7f,ma?3.2f:3.2f,ru(-.4,.4),ma?(rn()<.22f?FAT:MARR):BONE,ma?T_MA:T_BO,ma?3.7f:4.3f);F d1=1e9,d2=1e9;int s1=0;for(int k=0;k<NS;k++){F d=hypotf(x-SE[k][0]+3*nz2(x*2,y*2),y-SE[k][1]);if(d<d1){d2=d1;d1=d;s1=k;}else if(d<d2)d2=d;}p[i].sh=s1;p[i].bd=d2-d1;continue;}
    if(b2>0&&bx<b2){int ma=bx<b2-7.5f&&y<108;addp(x,y,ma?3.3f:3.7f,ma?3.2f:3.2f,ru(-.4,.4),ma?(rn()<.22f?FAT:MARR):BONE,ma?T_MA:T_BO,ma?3.7f:4.3f);continue;}
    if(y>118&&y<150&&bx<32){addp(x,y,3.5f,3.2f,0,CARTI,T_CAR,4.2f);continue;}
    if(y<270&&fabsf(x-vx_(y))<9.4f&&y<268){if(fabsf(x-vx_(y))>5.8f)addp(vx_(y)+(x>vx_(y)?8.f:-8.f),y,1.9f,3.6f,0,WALL,T_VES,4.8f);continue;}
    if(ed<4.6f){addp(x,y,4.0f,2.0f,atan2f(y>232?(y-232)*1.0f:.01f,(x-XC))+1.5708f,FLAKE,T_SK,6);continue;}
    if(ed<13){addp(x,y,3.3f,3.1f,0,EPI,T_SK,5);continue;}
    if(ed<22){addp(x,y,rn()<.35f?4.4f:3.3f,rn()<.35f?2.f:3.f,ru(-.5,.5)+1.57f,rn()<.35f?COLL:DERM,T_SK,4.6f);continue;}
    if(y<200&&bx<b+9+(y<130?6:0)&&bx>b){addp(x,y,1.9f,3.6f,0,TEND,T_VES,4.5f);continue;}
    int f_=nz2(x*1.3f,y*1.3f)>-.12f;addp(x,y,f_?3.7f:3.2f,f_?3.5f:3.f,0,f_?FAT:DERM,T_FAT,4.2f);}
  for(int k=0;k<NS;k++)sx_[k]=sy_[k]=sa[k]=0;}
static void spl_(F x,F y,F vx,F vy,int m,F r){int i=nb++%1500;bl[i].x=x;bl[i].y=y;bl[i].vx=vx;bl[i].vy=vy;bl[i].m=m;bl[i].r=r;bl[i].on=1;}
static F clubx(F t){ // front edge of the fist
  if(t<TH1)return -52+140*powf(sg(t,-6,TH1),1.6f);if(t<TH1+7)return 88+40*eo(sg(t,TH1,TH1+7));if(t<TH1+13)return 128+1.5f*sinf(t*2.f);return 128-230*powf(sg(t,TH1+13,TH1+30),1.5f);}
static F DEPmax=0;
static F TS_[NS];static const int SCF[4]={41,50,57,63};static const F SCY[4]={164,196,234,264};
#define EV(a_) (t>=(a_)&&TP_<(a_))
static int FC=0;
static void step(int rep,F t){FC++;
  if(!rep){F cx0=clubx(t);DEP=t<TH1?0:t<TH1+13?mx(0,cx0-88):40*expf(-(t-TH1-13)*.16f)*(.75f+.25f*cosf((t-TH1-13)*.7f));DEP=t<TH2?DEP:DEP*expf(-(t-TH2)*.3f);
    CRK=t<TH1?0:150*eo(sg(t,TH1,TH1+22));BLS=t<TH2?0:eo(sg(t,TH2,TH2+16));TL=t<TH1?0:t<TH2?9*expf(-(t-TH1)*.06f)*sinf((t-TH1)*.32f)+4*eo(sg(t,TH1,TH1+8)):13*eo(sg(t,TH2,TH2+7))*(1-.6f*sg(t,TH2+7,TH2+30))+3*sinf((t-TH2)*.7f)*expf(-(t-TH2)*.08f);
    for(int n=0;n<4;n++){F a=n<3?TH1+n*5:TH2;RG[n]=t>=a?(t-a+.6f)*(n<3?6.2f:13.f):0;if(RG[n]>330)RG[n]=0;}
    NAILON=t<TH2;
    if(EV(TH2)){nb=0;for(int i=0;i<np;i++){P*q=p+i;F d=hypotf((q->x-BXX)*.86f,q->y-BYYY),dx,dy,li;D(q->x,q->y,&dx,&dy,&li);F lim=46+16*nz2(q->x*2.2f,q->y*2.2f)+6*q->s;int nl=q->sh<0&&q->x>XC+bh_(q->y)+16&&q->y>196&&q->y<304&&fabsf(q->x-XC-hw_(q->y))<9+5*q->s;if(q->sh<0&&(d<lim||nl)){q->st=LOO;q->X=q->x+dx;q->Y=q->y+dy;F a=atan2f(q->y-BYYY,q->x-BXX-26)+ru(-.5,.5),v=ru(3,13);q->vx=nl?ru(2,9):cosf(a)*v;q->vy=nl?ru(-4,4):sinf(a)*v-1;}}
      for(int k=0;k<430;k++){F a=ru(0,6.283f),v=2+14*sqrtf(rn());spl_(116+ru(-26,40),BYYY+ru(-34,34),cosf(a)*v,sinf(a)*v,rn()<.86f?RBC:MARR,ru(1.5,2.7));}
      for(int k=0;k<110;k++)spl_(206+ru(-8,4),250+ru(-46,46),ru(2,11),ru(-5,4),RBC,ru(1.5,2.6));}
    if(t>=TH2){F e=t-TH2;for(int k=0;k<NS;k++){F ux=SE[k][0]-150,uy=SE[k][1]-214;F b=eo(sg(e,0,8)),g_=b*(1+.012f*e);sx_[k]=(ux*1.75f+(hs(k,5)-.5f)*46-10)*g_;sy_[k]=(uy*(uy<0?.36f:.60f)+(hs(k,8)-.5f)*22)*g_;sa[k]=(hs(k,6)-.5f)*2.6f*b+(hs(k,6)>.5f?1:-1)*.020f*e;}
      if(e>2&&e<12)for(int n=0;n<(int)(9*DT+rn());n++)spl_(vx_(206)+ru(-4,4)+TL*.6f,206+ru(-3,5),ru(-13,2.5f)*(.55f+.45f*sinf(e*.6f)),ru(-4,10)*(.55f+.45f*sinf(e*.6f)),RBC,ru(1.6,2.5));}
  }else{ // ---------------- repair
    RG[0]=RG[1]=RG[2]=RG[3]=0;TL=0;DEP=0;CRK=150;BLS=1-ez(sg(t,66,90));NAILON=0;
    for(int k=0;k<NS;k++){if(EV(0)){static const int O[NS]={0,1,2,4,3,5,7,9,6,8,10};for(int i=0;i<NS;i++)TS_[O[i]]=1+27*powf(i/10.f,.62f);}static F a0[NS],b0[NS],c0[NS];if(EV(0)){a0[k]=sx_[k];b0[k]=sy_[k];c0[k]=sa[k];}F u=sg(t,TS_[k],TS_[k]+5);u=u<=0?0:u>=1?1:u*u*(2.4f-1.4f*u);sx_[k]=a0[k]*(1-u);sy_[k]=b0[k]*(1-u);sa[k]=c0[k]*(1-u);}
    if(EV(0))for(int i=0;i<np;i++)if(p[i].st==LOO)p[i].t0=0;
    if(EV(64)){F M=0;for(int i=0;i<np;i++)if(p[i].st!=ATT){F b=1e9;for(int j=0;j<np;j++)if(p[j].st==ATT&&p[j].sh<0)b=mn(b,hypotf(p[i].x-p[j].x,p[i].y-p[j].y));p[i].bd=b;M=mx(M,b);}for(int i=0;i<np;i++)if(p[i].st!=ATT){p[i].st=OFF;p[i].t0=66+24*powf(p[i].bd/M,.8f)+3*p[i].s;}}
    if(t>64)for(int i=0;i<np;i++)if(p[i].st==OFF&&t>=p[i].t0)p[i].st=ATT;
    CRK=150*(1-ez(sg(t,74,96)));
  }
  for(int i=0;i<np;i++){P*q=p+i;if(q->st==LOO){F k_=powf(.88f,DT);q->X+=q->vx*DT;q->Y+=q->vy*DT;q->vx*=k_;q->vy*=k_;if(rep&&t<64&&hs(i,FC)<.12f*DT){q->st=OFF;q->t0=999;}}}
  for(int i=0;i<1500;i++)if(bl[i].on){F k_=powf(.87f,DT);bl[i].x+=bl[i].vx*DT;bl[i].y+=bl[i].vy*DT;bl[i].vx*=k_;bl[i].vy*=k_;bl[i].vx+=(hs(i,FC)-.5f)*.12f*DT;bl[i].vy-=.012f*DT;if(rep&&hs(i,FC+7)<.10f*DT)bl[i].on=0;}
}
static void screw(F x,F y,F L,F ph){F t[2][3]={{x-L+7,y,3.7f},{x,y,3.9f}};tube(2,t,STEEL,700,40,.02f,0);F c[6][3];for(int j=0;j<6;j++){c[j][0]=x-L+7-j*1.6f;c[j][1]=y;c[j][2]=3.7f*(1-j/5.5f)+.3f;}tube(6,c,STEEL,700,40,.05f,0);for(int j=0;j<11;j++){F X=x-4-fmodf(j*4.6f+ph,50.6f);if(X<x-L+4)continue;ell(X,y,1.15f,5.6f,.34f,44,STEEL,701,.22f,0);}ell(x+3,y,4.4f,8.2f,0,48,STEEL,702,.14f,0);ell(x+6,y,1.6f,5.f*fabsf(cosf(ph*.25f))+1.f,0,54,BLAK,703,-.2f,1);}
static void water(F t,F WX){static const u8 S[6][3]={{4,10,40},{6,20,62},{8,34,88},{12,54,112},{22,84,136},{54,130,162}};for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F r=powf(mx(0,sinf((x+.4f*y)*.05f+t*.012f)),5);F e=2.9f-y*.0062f+1.3f*r;for(int n=0;n<4;n++)if(RG[n]>0){F w=(hypotf(x-BXX,y-BYYY)-RG[n])/5;e+=1.9f*expf(-w*w)*mx(0,1-RG[n]/330);}e+=WX*expf(-powf(hypotf(x-60,y-BYYY)/70,2));rampbg(i,j,S,6,e);}}
static void lamp(F t){static const u8 S[7][3]={{4,16,26},{6,30,42},{8,48,60},{14,72,82},{30,104,108},{70,146,140},{140,196,180}};for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F d=hypotf((x-205)/120,(y-215)/170);F e=4.3f-3.6f*d+.35f*(((int)floorf(x/22)+(int)floorf(y/22))&1)-.5f*(fmodf(x+440,22)<1||fmodf(y+440,22)<1);rampbg(i,j,S,7,e);}}
static F zg_(F x){x=fabsf(fmodf(x+4000,2)-1);return x;}
static int cell_(F x,F y,F*bd){F d1=1e9,d2=1e9;int s=-1;F X=x+5.5f*zg_(y*.17f+.05f*x)-2.7f,Y=y+5.5f*zg_(x*.19f-.06f*y)-2.7f;for(int k=0;k<NS;k++){F d=hypotf(X-SE[k][0],Y-SE[k][1]);if(d<d1){d2=d1;d1=d;s=k;}else if(d<d2)d2=d;}*bd=d2-d1;return s;}
static void chunk(int k,F CX,F CY_,F A,F s,F z,int id,int crk,int open){ // k>=0: a splinter of the last bone. k<0: the whole bone above it. white shell, marrow only in the middle
  F c=cosf(A),n=sinf(A),X0=k<0?152:SE[k][0],Y0=k<0?60:SE[k][1],R=(k<0?95:50)*s*cs;F sx=((CX-cx)*cC-(CY_-cy)*cSn)*cs+W/2,sy=((CX-cx)*cSn+(CY_-cy)*cC)*cs+H/2;
  for(int j=(int)mx(0,sy-R);j<=mn(H-1,sy+R);j++)for(int i=(int)mx(0,sx-R);i<=mn(W-1,sx+R);i++){F px_=(i+.5f-W/2)/cs,py_=(j+.5f-H/2)/cs;F x=px_*cC+py_*cSn+cx-CX,y=-px_*cSn+py_*cC+cy-CY_;F u=(x*c+y*n)/s+X0,v=(-x*n+y*c)/s+Y0;F b=k<0?bm_(v):bh_(v);if(b<=0)continue;F q=(u-XC-2)/b;if(fabsf(q)>1)continue;F bd=99;if(k>=0&&cell_(u,v,&bd)!=k)continue;
    F nx=q*c,ny=q*-n*-1*0+((v>270&&k>=0)?(v-270)/24:(v<148&&k>=0)?-(148-v)/14:0);F nz=sqrtf(mx(0,1-q*q*.94f));F sh_=.20f+.80f*cl(nx*LX+ny*LY*.7f+nz*.80f,0,1);int m=BONE;
    F gr=sinf(u*1.1f+1.6f*sinf(v*.09f+k));if(gr>.93f&&fabsf(q)<.8f)sh_-=.10f; // fine grain along the bone
    F hw=k<0?6.f:3.4f+2.f*ez((1-sg(v,170,205)))+1.4f*ez(sg(v,235,262));F du=fabsf(u-XC-2+1.2f*sinf(v*.21f));F v0=k<0?-50:156,v1=k<0?98:276;{F en=mn(v-v0,v1-v);if(en<hw)hw=en<=0?0:sqrtf(mx(0,hw*hw-(hw-en)*(hw-en)));}if(du<hw){F rim=hw-du;m=rim<1.1f?FANG:INFL;sh_=rim<1.1f?.52f:.34f+.05f*nz2(u*2.5f,v*2.f)-.10f*(u>XC+3);}
    if(crk&&k>=0){if(open){if(bd<4.4f){m=INFL;sh_=.30f+.05f*bd;}if(bd<1.5f){m=FANG;sh_=.93f;}}else if(bd<1.9f){m=BLAK;sh_=.12f;}}
    px(i,j,z,cl(sh_,.05f,1),m,id,0);}}
static void inside(int rep,F t){
  clr();roll(0);F q=0,z=1.02f,Cx=138,Cy=236,hz=0;
  if(!rep){z=1.20f+.14f*ez(sg(t,4,TH1+4));q=t>=TH1?1.1f*expf(-(t-TH1)*.13f):0;q=mx(q,.30f*sg(t,TB0+8,TH2)*(t<TH2));if(t>=TH2){q=2.4f*expf(-(t-TH2)*.11f);z=1.34f-.12f*eo(sg(t,TH2,TH2+8))+.07f*sg(t,TH2+8,96);}if(t>=TH2){F h=ez(sg(t,TH2+4,TH2+16))*(1-ez(sg(t,TH2+HLD-2,TH2+HLD+8)));z+=.10f*h+.16f*h*sg(t,TH2+12,TH2+HLD);hz=h;}Cx=132-6*ez(sg(t,4,TH1))+12*ez(sg(t,TH2,TH2+8));Cy=206+8*ez(sg(t,4,TH1));Cx+=6*hz;Cy+=0*hz;roll(-.10f*hz-.08f*hz*sg(t,TH2+8,TH2+HLD));}
  else{F a=ez(sg(t,0,10))*(1-ez(sg(t,66,76)));z=1.24f+.24f*a+.16f*ez(sg(t,84,112));Cx=148+8*a+12*ez(sg(t,84,112));Cy=212+2*a+18*ez(sg(t,84,112));for(int k=0;k<NS;k++)if(t>=TS_[k]+5)q=mx(q,.20f*expf(-(t-TS_[k]-5)*.7f));if(t>=36)q=mx(q,.5f*expf(-(t-36)*.5f));for(int k=0;k<4;k++){F e=t-SCF[k];if(e>=0&&e<8-k)q=mx(q,.16f);if(e>=8-k)q=mx(q,.42f*expf(-(e-8+k)*.7f));}}
  shx=8*q*sinf(t*2.7f);shy=10*q*cosf(t*3.4f);cs=z*SB;cx=Cx+shx;cy=Cy+shy;F cb=!rep?(t>=TB0&&t<TH2?1.2f*sg(t,TB0,TH2-6):t>=TH2?3.f*expf(-(t-TH2)*.3f):0):0;if(rep)lamp(t);else water(t,cb);
  // dark flesh behind the cells
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;if(y>YB+30)continue;F dx,dy,li;D(x,y,&dx,&dy,&li);D(x-dx,y-dy,&dx,&dy,&li);F X=x-dx,Y=y-dy;if(Y<YB&&fabsf(X-XC)<hw_(Y)-2){F d=hypotf((X-BXX)*.86f,Y-BYYY);if(BLS>0&&d<38+14*nz2(X*2.2f,Y*2.2f))continue;px(i,j,-20,.14f+.26f*(.5f+.5f*sinf(x*.13f+3*sinf(y*.05f))*sinf(y*.17f))+li*.8f,BACK,-1,1);}}
  // blood running in the artery
  static F ph=0;ph+=2.6f*DT*(.55f+.45f*mx(0,sinf(t*.42f)));for(int i=0;i<74;i++){F y=fmodf(hs(i,2)*290+ph*(.8f+.4f*hs(i,3)),282)-12;if(BLS>.02f&&y>204)continue;F dx,dy,li,x=vx_(y)+(hs(i,1)*2-1)*5;D(x,y,&dx,&dy,&li);ell(x+dx,y+dy,2.6f,2.2f,i,3,RBC,20000+i,li,0);}
  for(int i=0;i<np;i++){P*Q=p+i;if(Q->st==OFF)continue;F dx,dy,li,X,Y,an=Q->an,b=(Q->s-.5f)*.12f,sc=1;int m=Q->m;
    if(Q->st==LOO){X=Q->X;Y=Q->Y;li=0;an+=(X+Y)*.06f*(Q->s>.5f?1:-1);}else{D(Q->x,Q->y,&dx,&dy,&li);if(Q->sh>=0){int k=Q->sh;F c=cosf(sa[k]),s=sinf(sa[k]),u=Q->x-SE[k][0],v=Q->y-SE[k][1];F f=1-.6f*BLS;D(SE[k][0],SE[k][1],&dx,&dy,&li);F dx2,dy2;D(Q->x,Q->y,&dx2,&dy2,&li);F mix_=rep?0:t<TH2?1:mx(0,1-(t-TH2)/3.f);dx=dx*f*(1-mix_)+dx2*mix_;dy=dy*f*(1-mix_)+dy2*mix_;X=SE[k][0]+u*c-v*s+dx+sx_[k];Y=SE[k][1]+u*s+v*c+dy+sy_[k];an+=sa[k];F rr=hypotf(Q->x-BXX,Q->y-BYYY);if(Q->bd<4.6f&&rr<CRK+30*nz2(Q->x,Q->y)&&CRK>0){b-=.50f*(1-Q->bd/6);if(Q->bd<2.6f&&(rep==0||t<76))m=BLAK;}if(BLS>.02f&&(!rep||t<60))b+=.10f;if(rep&&t>=76&&t<104&&Q->bd<7){m=NEWC;}}else{X=Q->x+dx;Y=Q->y+dy;}
      if(rep&&Q->sh<0&&Q->t0>0){F e=(t-Q->t0)/6;sc=e>=1?1:mx(.1f,1+3.4f*powf(e-1,3)+2.4f*powf(e-1,2));if(t-Q->t0<12)m=NEWC;}}
    int chk=0;if(Q->ty==T_BO||Q->ty==T_MA)continue;ell(X,Y,Q->a*sc*(chk?1.12f:1),Q->b*sc*(chk?1.12f:1),an,Q->z+(chk?30+Q->sh*3:Q->sh>=0&&BLS>0?3:0)+(Q->st==LOO?6:0),m,chk?5000+Q->sh:i+1,b+li,0);if((Q->m==EPI||Q->m==DERM)&&sc>.8f&&Q->st==ATT)ell(X+.3f,Y+.2f,1.2f,1.1f,0,Q->z+1.3f,EPI,i+1,-.42f+li,1);if(Q->m==BONE&&sc>.8f&&!chk)ell(X,Y,1.f,.8f,0,Q->z+4.3f,m,i+1,-.30f+b+li,1);}
  {F dx,dy,li;D(152,60,&dx,&dy,&li);chunk(-1,152+dx,60+dy,0,1,8,4990,0,0);}
  for(int k=0;k<NS;k++){F dx,dy,li,f=1-.6f*BLS;D(SE[k][0],SE[k][1],&dx,&dy,&li);int bl_=!rep&&t>=TH2;F g=bl_?0:1;int home=fabsf(sx_[k])+fabsf(sy_[k])<.5f;int ck_=rep?t<92:hypotf(SE[k][0]-BXX,SE[k][1]-BYYY)<CRK;chunk(k,SE[k][0]+dx*f*g+sx_[k],SE[k][1]+dy*f*g+sy_[k],sa[k],bl_?1+.24f*eo(sg(t,TH2,TH2+10)):rep&&!home?1.24f-.24f*sg(t,0,TS_[k]+5):1,home?8.f:30+k*2,home?5000:5001+k,ck_,!home);}
  for(int i=0;i<1500;i++)if(bl[i].on)ell(bl[i].x,bl[i].y,bl[i].r*1.1f,bl[i].r*.92f,i,12+hs(i,3)*9,bl[i].m,7000+i,0,0);
  // the nail: whole, then gone, then growing back
  {F g=!rep?1:ez(sg(t,86,114));if(NAILON||(rep&&g>0)){F o[60][3];int n=0;F y1=196+128*g;for(int j=0;j<60;j++){F y=188+(y1-188)*j/59.f,hh=y<300?hw_(y):hw_(300)-(y-300)*-.05f;F X=XC+(y<292?hw_(y):hw_(292)-(y-292)*.55f)+1.5f-7*(1-sg(y,188,206)),dx,dy,li;D(X,y,&dx,&dy,&li);o[n][0]=X+dx;o[n][1]=y+dy;o[n][2]=4.6f*(j>54?1-.12f*(j-54):1);n++;}
      if(n>2){tube(n,o,NAILM,800,24,.02f,0);if(g>.75f)tube(8,o+52,STAR,800,24.2f,-.25f,0);F h[30][3];for(int j=0;j<30;j++){h[j][0]=o[8+j][0]+1.4f;h[j][1]=o[8+j][1];h[j][2]=.9f;}tube(30,h,STAR,801,40,.3f,0);}
      if(rep&&g<1&&g>0)for(int j=0;j<7;j++){F a=hs(j,t)*6.28f,r=4+12*hs(j,t+9);ell(o[59][0]+cosf(a)*r,o[59][1]+sinf(a)*r,1.8f,1.8f,0,300,STAR,810+j,.4f,1);}
      if(rep&&t>=112&&t<124)star(XC+58,222+(t-112)*6,34*sinf((t-111)/13.f*3.1416f),820);}}
  // steel plate and four screws
  if(rep&&t>=29){F u=eo(sg(t,29,36)),X=182+130*(1-u);F l[2][3]={{X,154,4.6f},{X,274,4.6f}};tube(2,l,STEEL,690,36,.10f,0);ell(X,154,4.6f,4.6f,0,36,STEEL,690,.1f,0);ell(X,274,4.6f,4.6f,0,36,STEEL,690,.1f,0);for(int k=0;k<4;k++)ell(X,SCY[k],4.8f,5.2f,0,37,BLAK,691+k,-.1f,0);F gx=fmodf(t*9.f,300);if(u>=1&&gx>150&&gx<278)ell(X-1.5f,gx,1.4f,10,0,46,STAR,690,.4f,1);
    for(int k=0;k<4;k++){int dur=8-k;F e=t-SCF[k]+3;if(e<0)continue;F v=ez(sg(e,0,3)),d=sg(e,3,3+dur);F x=300-(300-232)*v-(232-188)*d;screw(x,SCY[k],46,d<1?t*3.1f:k);if(d>0&&d<1)for(int j=0;j<18;j++){F a=(hs(j,t)-.5f)*2.4f,r=5+34*powf(hs(j,t+50),1.4f);ell(190+cosf(a)*r,SCY[k]+sinf(a)*r,2.4f*(1-r/44)+.4f,1.f,a,60,j%3?STAR:BONE,720+j,.3f,1);}if(d>=1&&e<3+dur+5)star(192,SCY[k],30*(1-(e-3-dur)/5),740);}}
  if(rep)for(int k=0;k<NS;k++){F e=t-TS_[k]-5;if(e>=0&&e<4)for(int j=0;j<7;j++){F a=j*.9f+k;ell(SE[k][0]+cosf(a)*(5+14*eo(e/4)),SE[k][1]+sinf(a)*(5+14*eo(e/4)),2.2f*(1-e/4)+.3f,2.2f*(1-e/4)+.3f,0,60,STAR,760+j,.5f,1);}}
  if(!rep){
    // his fist, slowed down
    F fx=clubx(t+.5f);if(fx>-70){F X=fx-44;F a[3][3]={{X-150,BYYY+92,24},{X-70,BYYY+42,22},{X-14,BYYY+8,25}},o[40][3];spl(3,a,40,o);tube(40,o,ORG,650,70,.02f,0);for(int k=0;k<4;k++)ell(o[8+k*8][0],o[8+k*8][1],4,22,-.55f,80,CREM,651,-.1f,0);ell(X-6,BYYY+4,45,42,.1f,74,GLV,652,.03f,0);ell(X+6,BYYY,37,38.5f,0,76,GLV,652,.05f,0);ell(X-24,BYYY+16,15,33,.25f,92,CREM,653,.03f,0);ell(X-4,BYYY-19,11,6,-.5f,99,STAR,654,.45f,1);for(int k=0;k<16;k++)ell(X+hs(k,41)*30-4,BYYY-26+hs(k,42)*54,1.8f,1.6f,0,97,GLV,652,-.18f,1);
      if(t<TH1)for(int k=0;k<4;k++){F r=50+k*11,al=.62f-.08f*k;for(int j=0;j<26;j++){F b=-al+j*al/12.5f;ell(X+cosf(b)*r,BYYY+sinf(b)*r,1.1f,4.2f,b,60,GLAS,660+k,.2f-.12f*k,1);}}}
    if(t>=TH1&&t<TH1+6)star(90,BYYY,84*(1-(t-TH1)/6.f)+10,1250);
    // vapour bubble left behind: swells, glows, then folds in on itself
    if(t>=TB0&&t<TH2){F g=eo(sg(t,TB0,TB0+20)),c=1-powf(sg(t,TB0+24,TH2),1.7f);F R=(40*g+1.5f*sinf(t*1.3f))*c+1.5f,X=64+20*(1-c),A=t*.05f;ell(X,BYYY,R*1.04f,R*1.02f,0,100,ANTI,670,-.10f,0);ell(X,BYYY,R*.93f,R*.91f,0,104,GLAS,671,-.12f+.30f*(1-c),0);ell(X+R*.12f,BYYY+R*.16f,R*.66f,R*.60f,0,112,ANTI,671,-.05f+.45f*(1-c),1);for(int k=0;k<14;k++){F a=.5f+k*.10f;ell(X+cosf(a)*R*.80f,BYYY+sinf(a)*R*.78f,R*.05f+.5f,R*.05f+.5f,0,140,STAR,672,.2f,1);}ell(X-R*.36f,BYYY-R*.42f,R*.26f,R*.15f,-.6f,140,STAR,672,.5f,1);ell(X-R*.60f,BYYY-R*.10f,R*.08f,R*.08f,0,140,STAR,672,.5f,1);
      for(int j=0;j<9;j++){F a=hs(j,31)*6.283f+A,r=R+5+9*hs(j,32),rr=2+3.4f*hs(j,33);if(c<.9f)r*=c;ell(X+cosf(a)*r,BYYY+sinf(a)*r,rr,rr,0,150,GLAS,680+j,0,0);ell(X+cosf(a)*r-rr*.3f,BYYY+sinf(a)*r-rr*.35f,rr*.3f,rr*.25f,0,156,STAR,680+j,.5f,1);}
      if(t>=TB0+24)for(int j=0;j<30;j++){F a=j*.2094f,u=fmodf(hs(j,33)+t*.13f,1),r=16+92*(1-u);F o[2][3]={{X+cosf(a)*r,BYYY+sinf(a)*r,1.7f*u+.4f},{X+cosf(a)*(r+20*u+6),BYYY+sinf(a)*(r+20*u+6),.4f}};tube(2,o,STAR,698,140,.3f,0);}}
    if(t>=TH2&&t<TH2+7){F e=t-TH2;for(int j=0;j<16;j++){F a=j*.3927f+.2f,L=(70+60*hs(j,35))*(1-.1f*e),r=6+16*e;tri(74+cosf(a-.07f)*r,BYYY+sinf(a-.07f)*r,74+cosf(a+.07f)*r,BYYY+sinf(a+.07f)*r,74+cosf(a)*(r+L),BYYY+sinf(a)*(r+L),150,.95f,j%2?EYE:STAR,699,1);}}
    // the nail comes off at the lens; splinters too
    if(t>=TH2){F e0=t-TH2,e=mx(0,e0-HLD),pre=mn(e0,HLD),u=sg(e,0,13),k=u*u*(1.5f-.5f*u),stuck=e>=13,sl=stuck?.16f*(e-13)*(e-13):0;F S=1.05f+3.0f*k,X=218+.75f*pre-(84+.75f*HLD)*k,Y=246+.10f*pre-58*sinf(k*2.5f)-24*k+sl,A=1.45f-.024f*pre+(6.12f+.024f*HLD)*eo(u)-.10f*stuck*sinf(e*1.3f)*expf(-(e-13)*.3f),f_=stuck?1:e<=0?.45f+.012f*pre:.72f+.28f*fabsf(cosf(e*.62f));
      if(Y<430){F c=cosf(A),s=sinf(A);F L=15.5f*S,w0=13.2f*S*f_;
#define NP(u_,v_,xx,yy) F xx=X+(v_)*c-(u_)*s,yy=Y+(v_)*s+(u_)*c
        L=16.8f*S;w0=11.2f*S*f_;for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx-X,y=(j+.5f-H/2)/cs+cy-Y;F un=(-x*s+y*c)/w0*-1,vn=(x*c+y*s)/L;if(fabsf(un)>1.05f||vn<-1.1f||vn>1.02f)continue;
          // outline: straight sides, round root, softly curved white tip
          F top=-1.f+.34f*(1-sqrtf(mx(0,1-un*un*.96f)))*1.6f,bot=1.f-.20f*un*un;if(fabsf(un)>1||vn<top||vn>bot)continue;F z=un;
          F sh_=.60f-.30f*powf(fabsf(z+.12f),2.2f)-.05f*vn;int m=NAILM;
          F lun=hypotf(z/.62f,(vn+1.02f)/.50f);if(lun<1){m=CREM;sh_=.80f-.16f*z*z;}else if(lun<1.07f)sh_-=.05f;
          F tipl=.66f+.10f*(1-z*z);if(vn>tipl){m=FANG;sh_=.84f-.22f*z*z;}else if(vn>tipl-.035f)sh_-=.20f;
          if(vn<top+.13f+.05f*sinf(un*19)){m=INFL;sh_=.42f;} // torn root
          sh_+=.03f*sinf(z*22)*(m==NAILM);if(fabsf(z)>.93f||vn>bot-.03f)sh_-=.20f;
          if(m==NAILM&&z>-.62f&&z<-.46f&&vn>-.40f&&vn<.40f)sh_=1;if(m==NAILM&&z>-.38f&&z<-.32f&&vn>-.30f&&vn<.20f)sh_=.86f;
          px(i,j,300+S*6,cl(sh_,0,1),m,830,0);}
        for(int j=0;j<5;j++){static const F Dv[5]={-.55f,-.30f,-.42f,.34f,.12f},Dw[5]={.52f,.66f,-.58f,.40f,.74f};F v=Dv[j]*L,w=Dw[j]*w0;NP(w,v,x,y);F r=(.6f+.8f*hs(j,39))*S;ell(x,y,r,r*.85f,0,345+S*6,RBC,834,.05f,0);}
        if(stuck)for(int j=0;j<2;j++){F x=X-20+j*22,y0=Y-L*.9f-sl*.8f;F T_[2][3]={{x,y0-4,2.6f},{x+2,Y-L*.7f,3.6f}};tube(2,T_,RBC,836,290,-.1f,0);}
        if(stuck&&e<16)for(int j=0;j<14;j++){F a=j*.449f,r=54+(e-13)*14;NP(sinf(a)*r*.9f,cosf(a)*r,x,y);ell(x,y,3.4f,3.4f,0,352,RBC,837,.05f,0);}}
      if(e0<9)for(int n=0;n<10;n++){F g=e0*1.7f,a=n*.349f+hs(n,55)*.3f,d=8+g*(5+15*hs(n,61))+g*g*.5f,sc=(1.0f+.30f*g+.04f*g*g)*(.5f+.7f*hs(n,62)),x=120+cosf(a)*d*.86f,y=BYYY+sinf(a)*d*1.2f,Q=hs(n,63)*6+g*(hs(n,64)-.5f)*.9f,L=11*sc,w=4*sc;tri(x-cosf(Q)*L,y-sinf(Q)*L,x+cosf(Q)*L*.8f-sinf(Q)*w,y+sinf(Q)*L*.8f+cosf(Q)*w,x+cosf(Q)*L*.2f+sinf(Q)*w*1.3f,y+sinf(Q)*L*.2f-cosf(Q)*w*1.3f,200+n,.72f,BONE,850+n,0);tri(x-cosf(Q)*L,y-sinf(Q)*L,x-sinf(Q)*w*1.4f,y+cosf(Q)*w*1.4f,x+cosf(Q)*L*.8f-sinf(Q)*w,y+sinf(Q)*L*.8f+cosf(Q)*w,200+n,.45f,BONE,850+n,0);}}
  }
}
static const int KN[][2]={{0,0},{24,40},{28,45},{48,72},{64,104},{68,109},{81,136},{112,184},{120,195},{144,240},{158,258},{176,280},{192,312},{196,317},{212,344},{228,368},{272,432},{320,496},{331,520},{336,536},{358,580},{382,608},{424,656},{448,696},{528,768}}; // {old time, frame on screen}: where the film takes its time
static F when(F f){int i=0;while(f>=KN[i+1][1]&&KN[i+1][0]<OLD)i++;return KN[i][0]+(f-KN[i][1])*(KN[i+1][0]-KN[i][0])/(F)(KN[i+1][1]-KN[i][1]);}
int main(int c,char**a){
  for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  FILE*o=fopen(a[1],"wb"),*g=fopen(a[2],"wb");build();fprintf(stderr,"cells %d\n",np);
  F last=-1;int sc0=-1;
  for(int f=0;f<NO;f++){F ot=when(f),fl=0;int sc=ot<F_IN?0:ot<F_GLS?1:ot<F_SW?2:ot<F_FIX?3:ot<F_HEAL?4:ot<F_BK?5:6;static const int S0[7]={0,F_IN,F_GLS,F_SW,F_FIX,F_HEAL,OLD};F t=ot-S0[sc];if(sc!=sc0){TP_=sc==6?t-1:-1;DT=1;}else{TP_=last;DT=t-last;}sc0=sc;last=t;
#define AT(a_) (t>=(a_)&&TP_<(a_))
    static int kf=-9,kt=0;int hit=(sc==0&&AT(G_HIT))||(sc==1&&(AT(TH1)||AT(TH2)))||(sc==2&&(AT(C_P1)||AT(C_P2)));if(hit){kf=f;kt=(sc==0||AT(TH2)||AT(C_P2));}
    int q=f-kf;fl=q<2?1.5f:kt&&q<4?2.5f:kt&&q==4?.35f:0;
    if(sc==0)outside(t);else if(sc==1){step(0,t);inside(0,t);}else if(sc==2)front(t);else if(sc==3)hand(t<48?t*63/47.f:63+t-48,t<48?-1:t<59?-10+(t-47)*36.f:700,0);
    else if(sc==4){F r=t<22?t*36/22:t<46?36+(t-22)*34/24:70+(t-46)*50/42;static F rl=-1;TP_=rl;DT=rl<0?1:r-rl;rl=r;step(1,r);inside(1,r);}
    else if(sc==5){hand(0,-1,t+1);if(t<1)fl=.5f;}else outside(t);
    resolve(fl);fwrite(out,1,sizeof out,o);fwrite(gl,1,sizeof gl,g);}
  fclose(o);fclose(g);return 0;}
