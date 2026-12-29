// HOW IT BITES 4: cookiecutter shark. usage: scene out.rgb out.gl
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
enum{M_NONE,FLAKE,EPI,DERM,COLL,WALL,FAT,MUS,RBC,VENOM,SICK,DEBRIS,ANTI,MACRO,FIBRIN,NEWC,FANG,GUM,SCALE,SCALD,BELLY,EYE,SKIN,BOOT,SOCK,SAND,CACT,BACK,STAR,BLOODD,RATT,SHORT,MOUTH,MESA,DEADV,INFL,PURP,BLAK,YELG,BLIS,BONE,MARR,TEND,CARTI,STEEL,HIDE,HIDD,BEAK,WORM,LEAF,REED,SHELL,GRN,ORG,GLV,BLU,EYW,CREM,CORA,CORB,WSAND,ROCK,WOOD,GLAS,NAILM,XRB,XRF,WALP,YFSH,DKG,SHK,LIPM,GLO,HAIR,NSEA,DECK,FATP,NM};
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
{"2c6c8c","4c9cb8","7cc8dc","ace8f0","d4fafc","f0ffff","ffffff"},{"9c4c5c","cc7c80","eaa8a0","f8ccbc","ffe4d8","fff4ee","ffffff"},{"3c78a8","6cacd0","a0d8ec","ccf2fa","eafcff","ffffff","ffffff"},{"041424","082440","0c385c","145078","206c94","3488ac","50a4c4"},{"1c1030","281840","342050","422a62","523674","664888","806098"},{"7c4c04","b87c08","ecac10","ffd428","ffea68","fff6a8","fffce4"},{"040a10","08141c","0c202a","142e38","203e48","30525c","486c74"},
{"120a1a","281828","443038","66484a","8c6858","b48e70","dcbc92"},{"4a0c2c","861c44","c03c60","e8647c","ff9494","ffc2b0","ffe8d6"},{"0a3c3c","106a5c","1ea878","48e08c","90ffa0","d0ffb8","f6ffe0"},{"140a10","24120f","3a2018","543020","74482c","96643e","b88858"},{"060a24","0a143a","10244e","183a64","24547a","347490","50a0ac"},{"1c1018","34201e","523428","744a32","966440","b48452","d4a86c"},{"6a3c38","986458","c89880","e8c8a4","f6e2c4","fff0dc","fffaf0"}};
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
    F q=s*7.2f-.6f+(BY[j&3][i&3]/16.f-.47f)*.62f; int k=(int)floorf(q+.5f); if(ol)k=k>3?1:0; k=k<0?0:k>6?6:k; memcpy(out[j][i],PAL[mt[j][i]][k],3);{int m=mt[j][i];gl[j][i]=m==STAR?255:m==EYE?(k>3?120:0):m==VENOM?(k>2?200:90):m==GLO?(k>3?150:k>1?70:30):0;}}
  if(flash>1){for(int j=0;j<H;j++)for(int i=0;i<W;i++){int l=out[j][i][0]*3+out[j][i][1]*6+out[j][i][2];int k=l>1500?2:l>760?1:0;static const u8 A[3][3]={{20,4,16},{220,20,40},{255,244,226}};memcpy(out[j][i],A[flash>2?2-k:k],3);}flash=0;}
  if(flash>0)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(BY[j&3][i&3]/16.f<flash)for(int c=0;c<3;c++)out[j][i][c]=(u8)(255-(255-out[j][i][c])*.15f);
}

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
// ================================================================ timeline
#define NO 704
#define G_KISS 24
#define F_IN1 44
#define F_SPIN 76
#define F_IN2 94
#define F_POP 120
#define F_HOLE 154
#define F_HAT 206
#define F_HRS 344
#define F_FILL 408
#define F_PAT 440
#define F_OK 524
#define F_SEA 576
static F shx,shy; static F W32=6.2832f/32,W64=6.2832f/64;
static F th(F x,F s){return tanhf(x*s);}
// ================================================================ the night sea
static void sea(F g,F par,F bright){
  static const u8 S[9][3]={{3,5,24},{6,10,40},{9,20,60},{12,36,80},{18,58,102},{34,90,126},{70,136,152},{140,196,186},{228,246,214}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F zz=SB*(1+(cs/SB-1)*par),x=(i+.5f-W/2)/zz+135+(cx-135)*par,y=(j+.5f-H/2)/zz+240+(cy-240)*par;
    F md=hypotf((x-58)/1.15f+1.6f*sinf(y*.16f+g*W32),y-26+1.2f*sinf(x*.12f+g*W32*2));F t=y/480; F dir=(x-58)/(y+70);F ray=powf(mx(0,sinf(dir*21+1.2f*sinf(g*W64))),5)+.6f*powf(mx(0,sinf(dir*37+2-.9f*sinf(g*W64+1))),7);
    F e=4.2f-3.9f*powf(cl(t,0,1),.72f)+ray*1.5f*(1-t)*(y>0)+2.6f*expf(-md*md/3400)+bright; if(md<19)e=8.2f-.02f*md;else if(md<23)e=6.4f; F ca=sinf(x*.10f+2.4f*sinf(y*.21f+g*W32)+g*W32);if(y<34&&fabsf(ca)<.16f)e+=1.3f*(1-y/34);
    rampbg(i,j,S,9,e);}
  for(int k=0;k<46;k++){F per=64,u=fmodf(g+640+hs(k,51)*64,per)/per,X=hs(k,52)*290-10+5*sinf(u*6.2832f+k),Y=480*hs(k,54)-26*u+13;F a=sinf(u*3.1416f);if(a>.25f)ell(X,Y,.9f+.9f*hs(k,55)*a,.9f+.9f*hs(k,55)*a,0,-60,k%3?GLO:GLAS,10,k%3?.1f:-.2f,1);}
  for(int k=0;k<9;k++){F u=fmodf(g+640+hs(k,61)*64,64)/64,X=30+hs(k,62)*220+3*sinf(u*12+k),Y=470-460*u,R=1.3f+2.2f*hs(k,63);ell(X,Y,R,R,0,-50,GLAS,12+k,-.25f,0);ell(X-R*.3f,Y-R*.3f,R*.3f,R*.3f,0,-48,STAR,12+k,.4f,1);}
}
// ================================================================ the leg. LQ is its centre line; the bite sits at index LI
#define LN 420
static F LQ[LN][3];static int LI=165;static F LV=-.16f,BR=27; // where the bite is
static void at_(int i,F v,F*x,F*y,F*tx,F*ty){int a=i>2?i-2:0,b=i<LN-3?i+2:LN-1;F ex=LQ[b][0]-LQ[a][0],ey=LQ[b][1]-LQ[a][1],l=hypotf(ex,ey);ex/=l;ey/=l;*x=LQ[i][0]+ey*LQ[i][2]*v;*y=LQ[i][1]-ex*LQ[i][2]*v;*tx=ex;*ty=ey;} // v>0: to the right (front of the leg)
// one seamless body part made of rounded limbs that melt into each other
typedef struct{F x0,y0,r0,x1,y1,r1;}Cap;
static void soft(int n,const Cap*c,F k,F z,int m,int id,F bias){F x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(int i=0;i<n;i++){F r=mx(c[i].r0,c[i].r1)+3;x0=mn(x0,mn(c[i].x0,c[i].x1)-r);x1=mx(x1,mx(c[i].x0,c[i].x1)+r);y0=mn(y0,mn(c[i].y0,c[i].y1)-r);y1=mx(y1,mx(c[i].y0,c[i].y1)+r);}
  int I0=mx(0,(x0-cx)*cs+W/2),I1=mn(W-1,(x1-cx)*cs+W/2),J0=mx(0,(y0-cy)*cs+H/2),J1=mn(H-1,(y1-cy)*cs+H/2);for(int j=J0;j<=J1;j++){F y=(j+.5f-H/2)/cs+cy;int L[32],l_=0;for(int q=0;q<n;q++){F r=mx(c[q].r0,c[q].r1)+5*k;if(y>mn(c[q].y0,c[q].y1)-r&&y<mx(c[q].y0,c[q].y1)+r)L[l_++]=q;}
    for(int i=I0;i<=I1;i++){F x=(i+.5f-W/2)/cs+cx,S=0,Q=0,gx=0,gy=0;for(int q=0;q<l_;q++){const Cap*e=c+L[q];F dx=e->x1-e->x0,dy=e->y1-e->y0,t=cl(((x-e->x0)*dx+(y-e->y0)*dy)/(dx*dx+dy*dy+1e-6f),0,1),r=e->r0+(e->r1-e->r0)*t,vx=x-e->x0-dx*t,vy=y-e->y0-dy*t,d=sqrtf(vx*vx+vy*vy)+1e-4f;if(d-r>5*k)continue;F w=expf(-(d-r)/k);S+=w;Q+=w*r;gx+=w*vx/d;gy+=w*vy/d;}
      if(S<=1)continue;F R=Q/S,d=-k*logf(S);gx/=S;gy/=S;F l=hypotf(gx,gy)+1e-5f,t=cl(1+d/R,0,1);t*=mn(1,l/.75f);F nz=sqrtf(1-t*t);px(i,j,z+nz*R*.25f,.16f+.84f*cl(gx/l*t*LX+gy/l*t*LY+nz*LZ,0,1)+bias,m,id,0);}}}
// foot and the shin above it. ax,ay ankle; Q the leg's centre line
static void foot(F(*Q)[3],F rot,F s,F fat,F curl,int id,F z,F bias,int nail){F ax=Q[LN-1][0],ay=Q[LN-1][1];F c=cosf(rot),n=sinf(rot);
#define FX(u,v) (ax+s*((u)*c-(v)*n))
#define FY(u,v) (ay+s*((u)*n+(v)*c))
  F f=1+.32f*fat;Cap C[24];int N=0;static const int I_[15]={0,40,75,105,135,165,195,225,250,275,300,325,355,388,LN-1};for(int i=0;i<14;i++)C[N++]=(Cap){Q[I_[i]][0],Q[I_[i]][1],Q[I_[i]][2],Q[I_[i+1]][0],Q[I_[i+1]][1],Q[I_[i+1]][2]};
#define CP(a,b,r,a2,b2,r2) C[N++]=(Cap){FX(a,b),FY(a,b),s*(r)*f,FX(a2,b2),FY(a2,b2),s*(r2)*f}
  CP(0,0,19,-5,24,17);CP(-5,25,16.5f,6,27,15);CP(3,8,19,30,25,16);CP(30,25,16,60,35,11.5f);CP(4,30,12,58,38,9);CP(58,35,11.5f,68,38,10.5f);
  soft(N,C,3.2f*s,z+.6f,SKIN,id,bias);
  {F X=FX(2,8),Y=FY(2,8);for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==id&&mt[j][i]==SKIN){F x=((i+.5f-W/2)/cs+cx-X)/s,y=((j+.5f-H/2)/cs+cy-Y)/s,e=expf(-(x*x+y*y)/34);if(e>.02f)sh[j][i]+=e*(-.030f*x-.040f*y);}}
  for(int q=3;q>=0;q--){F a=.12f+curl*(.55f+.1f*q),L=q?13-1.2f*q:14,r=(q?7.6f-.7f*q:9.0f)*f;F u0=70-q*1.5f,v0=q?31-3.f*q:38.5f;F u1=u0+cosf(a)*L*.55f,v1=v0+sinf(a)*L*.55f,u2=u0+cosf(a+curl*.7f)*L,v2=v0+sinf(a+curl*.7f)*L;Cap T[2]={{FX(u0-8,v0),FY(u0-8,v0),s*r*.95f,FX(u1,v1),FY(u1,v1),s*r},{FX(u1,v1),FY(u1,v1),s*r,FX(u2,v2),FY(u2,v2),s*r*.92f}};F zz=z-q*3+(q?0:.7f);soft(2,T,1.5f*s,zz,SKIN,q?id+1+q:id,bias-.03f*q);
    if(q==0&&nail){F ua=u2+2.4f,va=v2-r*.60f;ell(FX(ua,va),FY(ua,va),s*7.f,s*3.7f,rot+a+.42f,zz+12,NEWC,id+6,.10f,0);ell(FX(ua-1,va-1.2f),FY(ua-1,va-1.2f),s*3.2f,s*1.f,rot+a+.4f,zz+20,STAR,id+6,.2f,1);}}
}
static void hairs(F t,int n,F water,int id,F z,F skipR){ // leg hair, combed down, waving under water
  for(int k=0;k<n;k++){F v=-.88f+1.76f*hs(k,201);int i=20+(int)(hs(k,202)*330);if(i>348)continue;F x,y,ex,ey;at_(i,v,&x,&y,&ex,&ey);F bx,by,q1,q2;at_(LI,LV,&bx,&by,&q1,&q2);if(hypotf((x-bx)/.92f,y-by)<skipR)continue;
    F L=(10+8*hs(k,203)),nx=ey,ny=-ex,o=v*.9f+(hs(k,204)-.5f)*.7f+water*.45f*sinf(t*W32*2+y*.05f+k*.7f);F h[6][3];for(int j=0;j<6;j++){F u=j/5.f;h[j][0]=x+ex*L*u*(1-.25f*u)+nx*L*o*u*u;h[j][1]=y+ey*L*u*(1-.25f*u)+ny*L*o*u*u;h[j][2]=.62f-.22f*u;}tube(6,h,HAIR,id,z+18,-.12f,0);}
}
static void legw(F g,F ox,F oy,F tw,int back){ // hanging in the water
  F s=sinf(g*W32),kk=back?-1:1;F X=ox+(back?46:0),Y=oy-(back?14:0),q=back?.86f:1;
  F k[7][3]={{172,-70,50},{163,0,47},{148,72,52},{143,140,52},{156,215,36},{170,285,21.5f},{177,330,18}};for(int i=0;i<7;i++){F u=i/6.f;k[i][0]=X+k[i][0]+kk*4.5f*s*u*u+tw*u*u*10*sinf(g*1.9f)+(back?-14*u:0);k[i][1]=Y+k[i][1];k[i][2]*=q;}
  static F B[LN][3];F(*Q)[3]=back?B:LQ;spl(7,k,LN,Q);int id=back?30:60;F z=back?-14:10;
  foot(Q,.52f+kk*.10f*sinf(g*W32+.7f)+tw*.25f*sinf(g*1.7f),q,0,.12f+.6f*tw+.08f*s,id==60?60:30,z,back?-.26f:0,!back);
}
// purple: spreads from the bite
static void bruise(F Rb,F sw,int i0,int i1){F bx,by,a,b;at_(LI,LV,&bx,&by,&a,&b);for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]>=i0&&idb[j][i]<=i1&&mt[j][i]==SKIN){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F dx=(x-bx)*1.05f,dy=(y-by)*.80f,n=nz2(x*.8f,y*.8f),d=hypotf(dx,dy)-n*(8+13*sw)+bt_(i,j)*6,v=sh[j][i];F sp=hs((int)(x/1.5f)+700,(int)(y/1.5f)+90);
    if(d<Rb*.72f){mt[j][i]=PURP;v+=.05f+(n>.35f?.07f:0);}else if(d<Rb)mt[j][i]=INFL;if(d>Rb*.45f&&d<Rb*1.12f&&sp<.06f)mt[j][i]=d<Rb*.75f?BLAK:PURP;sh[j][i]=v;}}
// the hole seen from outside. fill 0..1: new flesh comes up; wet: blood
static F hexd(F x,F y,F r){F w=r*1.732f;int row=(int)floorf(y/(r*1.5f));F b=1e9;for(int q=0;q<2;q++){F yy=(row+q)*r*1.5f,xo=((row+q)&1)?w*.5f:0;F c=floorf((x-xo)/w+.5f)*w+xo;F d=hypotf(x-c,y-yy);b=mn(b,d);}return b/r;}
static void crater(F R,F fill,F wet,F t,int i0,int i1,F dark){F X,Y,ex,ey;at_(LI,LV,&X,&Y,&ex,&ey);F c=ey,s=ex;for(int j=0;j<H;j++)for(int i=0;i<W;i++){if(idb[j][i]<i0||idb[j][i]>i1||mt[j][i]==0)continue;F x=(i+.5f-W/2)/cs+cx-X,y=(j+.5f-H/2)/cs+cy-Y;F u=(x*c-y*s)/(R*.90f),v=(x*s+y*c)/R;F r=sqrtf(u*u+v*v),a=atan2f(v,u);F q=r+.022f*sinf(a*3+1)+.016f*sinf(a*7+2)+.010f*sinf(a*13);if(q>1.22f)continue;
    F lx=(u*.55f+v*.70f)/(r+.01f);int m;F z;
    if(q>1){F e=(q-1)/.22f;if(q<1.10f){mt[j][i]=dark>.4f?PURP:INFL;sh[j][i]=.62f-.18f*lx+.1f;}else if(mt[j][i]==SKIN&&bt_(i,j)+.5f>e)mt[j][i]=INFL;continue;}
    F e1=.885f+.018f*sinf(a*5+.6f)+.010f*sinf(a*11);
    if(q>.95f){m=DERM;z=.74f-.14f*lx;}else if(q>e1){m=FATP;z=.66f+.16f*lx+.07f*nz2(x*2.2f,y*2.2f);}
    else{F q0=.42f;F wall=cl((q-q0)/(.90f-q0+.03f),0,1);m=MUS;F st=u*R*.62f+.9f*sinf(v*2.2f+floorf(u*R*.30f)*1.7f);F fb=1-fabsf(2*(st-floorf(st))-1);z=.43f+.34f*lx*wall*(1-fill*.8f)+.24f*(fb-.45f)-.07f*(1-fill)+.05f*nz2(x*1.5f,y*.7f);
      if(wet>0){F p=v-.42f+.10f*sinf(u*5+2)-.18f*u*u;if(p>0){m=RBC;z=.30f+.14f*cl(p*3,0,1);}}}
    if(fill>0){F ed=1.02f-1.12f*fill+.10f*sinf(a*4+1)*(1-fill)+.07f*sinf(a*9+2)*(1-fill)+.05f*nz2(x*2.f,y*2.f);if(q>ed){F k=q-ed;m=INFL;z=.60f-.10f*lx*(1-fill)+.05f*nz2(x*1.3f,y*1.3f)-.02f;if(k<.05f&&fill<.97f)z=.86f;else if(k<.10f&&fill<.97f)z=.72f;}}
    mt[j][i]=m;idb[j][i]=i1+3;sh[j][i]=cl(z-dark*.14f,.04f,1);em[j][i]=1;}
}
// ================================================================ the plug: skin and hair on top, a line of fat, red muscle underneath
static void plug(F X,F Y,F R,F an,F t,F wave,F z,int id,F flat){F c=cosf(an),n=sinf(an),e=R*cs*1.15f,sx=(X-cx)*cs+W/2,sy=(Y-cy)*cs+H/2;
  for(int j=(int)mx(0,sy-e);j<=mn(H-1,sy+e);j++)for(int i=(int)mx(0,sx-e);i<=mn(W-1,sx+e);i++){F x=(i+.5f-W/2)/cs+cx-X,y=(j+.5f-H/2)/cs+cy-Y;F u=(x*c+y*n)/R,v=(-x*n+y*c)/R;if(fabsf(u)>=1)continue;F w=sqrtf(1-u*u),top=-.42f*w,bot=.70f*flat*powf(w,1.25f)+.02f;if(v<top||v>bot)continue;int m;F s;F b1=.03f+.02f*sinf(u*13),b2=b1+.05f,b3=b2+.05f*w+.015f;bot+=.07f*sinf(u*19)*w+.05f*sinf(u*31+1)*w;if(v>bot)continue;F nx=u*.9f;
    if(v<b1){F q=(v-b1)/(top-b1+.001f);m=SKIN;s=.52f+.34f*cl(-nx*.7f+q*.55f,-1,1)+.04f;if(q<.12f)s-=.08f;}
    else if(v<b2){m=DERM;s=.72f-.2f*nx;}
    else if(v<b3){m=FATP;s=.70f-.24f*nx;}
    else{m=MUS;F fb=sinf(u*R*.9f+2.f*v);s=.56f-.30f*nx-.30f*(v-b3)/(bot-b3+.01f)+(fb>.5f?.12f:fb<-.7f?-.12f:0);}
    F X2=nx*c+(v)*-n;(void)X2;px(i,j,z+w*6,cl(s,.05f,1),m,id,0);}
  for(int k=0;k<34;k++){F u=-.86f+1.72f*hs(k,211),w=sqrtf(1-u*u),v=-.40f*w*(.25f+.75f*hs(k,212));F L=R*(.36f+.26f*hs(k,213));F bx=u*R,by=v*R;F h[8][3];for(int j=0;j<8;j++){F q=j/7.f;F a=u*1.0f+.35f*(hs(k,214)-.5f)+wave*q*sinf(t*.30f-q*2.2f+u*2);F x=bx+sinf(a)*L*q,y=by-cosf(a)*L*q+L*.40f*q*q*fabsf(u);h[j][0]=X+x*c-y*n;h[j][1]=Y+x*n+y*c;h[j][2]=(1.35f-.7f*q)*R/28;}tube(8,h,HAIR,id+1,z+7+hs(k,215),-.06f,0);}
}
// eye: white ball, green iris, a lid that comes down from the brow (lid 0 open .. 1 shut), tilt>0: angry on the left eye
static void eyeP(F X,F Y,F R,F fl,F an,F lx,F ly,F lid,F tilt,int skin,int id,F z,F bias){F c=cosf(an),n=sinf(an),e=R*cs*1.2f,sx=(X-cx)*cs+W/2,sy=(Y-cy)*cs+H/2;
  for(int j=(int)mx(0,sy-e);j<=mn(H-1,sy+e);j++)for(int i=(int)mx(0,sx-e);i<=mn(W-1,sx+e);i++){F x=((i+.5f-W/2)/cs+cx-X)/R,y=((j+.5f-H/2)/cs+cy-Y)/R;F u=x*c+y*n,v=(-x*n+y*c)/fl;F q=u*u+v*v;if(q>1.32f)continue;F nz=sqrtf(mx(0,1-q/1.32f));F s=.16f+.84f*cl((x*LX+y*LY)*.8f+nz*LZ,0,1)+bias;int m=skin,em_=0;F L=-1.1f+2.2f*lid+tilt*x;
    if(q>1){s-=.10f;}else if(y<L){s+=.05f-(y>L-.16f?.22f:0);}else if(y>1.05f-.5f*mx(0,lid-.6f)*2){}
    else{F a=x-lx,b=y-ly;F d=hypotf(a,b);em_=1;if(hypotf(a+.17f,b+.20f)<.16f)m=STAR,s=1;else if(hypotf(a-.16f,b-.18f)<.08f)m=STAR,s=.9f;else if(d<.40f)m=BLAK,s=.02f;else if(d<.62f){m=GLO;s=.50f+.25f*(b+.3f)+(d>.55f?-.25f:0)+.10f*(fabsf(sinf(atan2f(b,a)*6))>.8f);}else{m=EYW;s=.74f+.30f*nz-.10f*y-(y<L+.22f?.22f:0);}}
    px(i,j,z+nz*2,cl(s,0,1),m,id,em_);}}
// ================================================================ the shark from the side
static F gR=0,gS=1;static void Pshk(F u,F v,int*m,F*s){F a=asinf(cl(v,-1,1));u/=gS;F d=cosf(a-(-1.02f+gR));F lim=.42f+.05f*sinf(u*.35f);if(u>74&&u<88){*m=SHK;*s-=.26f;return;}if(d>lim&&u<150&&u>7){*m=GLO;*s=.26f+.48f*(*s)+.08f*(d-.6f);F q=hexd(u,a*20,2.6f);if(q<.34f)*s+=.14f;}else{*m=SHK;if(d>lim-.12f)*s-=.10f;if(sinf(u*.9f+3*sinf(a*3))>.93f)*s-=.07f;}
  if(u>90&&u<104){F e=cosf(a-(.95f+gR));if(e>.72f&&fmodf(u,3.6f)<1.1f)*s-=.22f;}}
static void teeth(F x,F y,F ex,F ey,F w,F L,int n,F z,int id){for(int k=0;k<n;k++){F u=(k-(n-1)*.5f)*w;tri(x+ey*0+(-ey)*(u-w*.52f),y+ex*(u-w*.52f),x-ey*(u+w*.52f),y+ex*(u+w*.52f),x-ey*u+ex*L,y+ex*u+ey*L,z,.86f,FANG,id,0);}}
static void sharkS(F mx_,F my_,F ang,F s,F t,F roll_,F open,F suck,F lid,int carry,int id,F z,F bias,F lkx){
  F ex=cosf(ang),ey=sinf(ang),nx=-ey,ny=ex;static const F U[8]={0,10,30,66,104,138,166,182},RR[8]={12.5f,17.5f,22,24,20,13,7,4.6f};F k[8][3],o[170][3];
  for(int i=0;i<8;i++){F w=11*powf(U[i]/182,1.7f)*sinf(t*.42f-U[i]*.021f);k[i][0]=mx_+s*(ex*U[i]+nx*w);k[i][1]=my_+s*(ey*U[i]+ny*w);k[i][2]=s*RR[i];}spl(8,k,170,o);gR=roll_;gS=s;tube(170,o,SHK,id,z,bias,Pshk);
  // fins and tail
  {int e=169;F tx=o[e][0]-o[e-6][0],ty=o[e][1]-o[e-6][1],l=hypotf(tx,ty);tx/=l;ty/=l;F f=.75f+.25f*cosf(roll_);for(int q=-1;q<=1;q+=2){F a=atan2f(ty,tx)+q*.85f*f;F L=q>0?23:18;ell(o[e][0]+s*cosf(a)*L*.7f,o[e][1]+s*sinf(a)*L*.7f,s*L,s*7,a,z-2,SHK,id+1,bias+.05f,0);ell(o[e][0]+s*cosf(a)*L*1.25f,o[e][1]+s*sinf(a)*L*1.25f,s*L*.42f,s*5,a,z-1,BLAK,id+1,bias-.1f,0);}}
  for(int q=0;q<4;q++){static const F fu[4]={.72f,.84f,.56f,.56f},fa[4]={1.75f,1.75f,.0f,3.0f},fl[4]={13,10,20,20};int i=(int)(fu[q]*169);F a=fa[q]+roll_,v=sinf(a),c=cosf(a);F r=o[i][2];F X=o[i][0]+nx*v*r,Y=o[i][1]+ny*v*r;F fl_=.25f*sinf(t*.5f+q);F A=atan2f(ny*v+ey*.75f,nx*v+ex*.75f)+fl_;F L=fl[q]*(.45f+.55f*fabsf(v));ell(X+s*cosf(A)*L*.6f,Y+s*sinf(A)*L*.6f,s*L,s*6.2f*(.5f+.5f*fabsf(v)+.2f),A,c>0?z+8:z-4,SHK,id+2+q,bias+(c>0?.08f:-.05f),0);}
  // eyes, one on each side
  for(int q=0;q<2;q++){F a=.42f+roll_+q*3.1416f,c=cosf(a),v=sinf(a);if(c<.15f)continue;int i=58;F r=o[i][2],X=o[i][0]+nx*v*r*.80f,Y=o[i][1]+ny*v*r*.80f;eyeP(X,Y,s*15.5f,1,0,-ex*.22f+lkx*.2f,-ey*.20f,lid,-.25f*(lid>.02f),SHK,id+7,z+18+10*c,bias);}
  // mouth
  F W_=13+13*suck;if(open>0){ell(mx_+ex*2*s,my_+ey*2*s,s*8,s*(W_+3),ang,z+16,MOUTH,id+13,-.1f,0);}
  if(suck>.05f){ell(mx_+ex*7*s,my_+ey*7*s,s*9.5f,s*W_*.86f,ang,z+20,LIPM,id+14,bias-.04f,0);ell(mx_+ex*1*s,my_+ey*1*s,s*6.5f,s*W_*1.05f,ang,z+23,LIPM,id+15,bias+.05f,0);for(int q=-3;q<=3;q++){F v=q*.27f*W_*s;ell(mx_+ex*5*s+nx*v,my_+ey*5*s+ny*v,s*5,s*.8f,ang,z+34,LIPM,id+15,-.34f,1);}}
  else{F p=1+.10f*sinf(t*.6f);static F q_[30][3]; // a pout seen from the side: upper lip, lower lip, a line between
    for(int q=-1;q<=1;q+=2){F k3[4][3]={{mx_+ex*17*s+nx*q*6*s,my_+ey*17*s+ny*q*6*s,6*s},{mx_+ex*12*s+nx*q*5.4f*s*p,my_+ey*12*s+ny*q*5.4f*s*p,6.6f*s},{mx_+ex*4*s+nx*q*6.6f*s*p,my_+ey*4*s+ny*q*6.8f*s*p,7.4f*s},{mx_-ex*2*s+nx*q*9.0f*s*p,my_-ey*2*s+ny*q*9.6f*s*p,4.6f*s}};spl(4,k3,30,q_);tube(30,q_,LIPM,id+16+(q>0),z+30,bias+.05f,0);ell(q_[29][0],q_[29][1],4.6f*s,4.6f*s,0,z+30,LIPM,id+16+(q>0),bias+.05f,0);}
    {F l[2][3]={{mx_-ex*1*s,my_-ey*1*s,1.5f*s},{mx_+ex*19*s,my_+ey*19*s,.7f*s}};tube(2,l,MOUTH,id+18,z+46,-.15f,0);}}
}
static void heart_(F x,F y,F s,int id,F z){int m=LIPM;ell(x-s*.46f,y-s*.2f,s*.62f,s*.55f,.5f,z,m,id,.12f,0);ell(x+s*.46f,y-s*.2f,s*.62f,s*.55f,-.5f,z,m,id,.12f,0);tri(x-s*1.0f,y+s*.04f,x+s*1.0f,y+s*.04f,x,y+s*1.15f,z+s*.1f,.66f,m,id,0);ell(x-s*.5f,y-s*.35f,s*.2f,s*.14f,-.5f,z+40,STAR,id,.4f,1);}
static struct{F x,y,vx,vy,r;}cb[320];
static void cloud(F bx,F by,F h,F n0,F dirx,F diry){ // blood out of the hole, deterministic in h
  for(int i=0;i<320;i++){F b=hs(i,71)*n0,e=h-b;if(e<0)continue;F life=26+22*hs(i,72);e=fmodf(e,life);F a=hs(i,73)*6.283f,sp=1.2f+3.4f*hs(i,74),k=(1-powf(.90f,e))/.10f;F X=bx+(hs(i,75)-.5f)*22+(cosf(a)*sp*.55f+dirx)*k,Y=by+(hs(i,76)-.5f)*22+(sinf(a)*sp*.55f+diry)*k+.4f*e;F R=(1.4f+3.2f*powf(hs(i,77),2))*sg(e,-1,2)*(1-sg(e,life-8,life));if(R>.5f)ell(X,Y,R,R*.92f,i,120+i*.05f,RBC,300+i,.06f,0);}}
static F hatx,haty;
static void outside(F g){ // g -128..44
  clr();roll(0);F h=g-G_KISS;int hit=h>=0;F q=hit?.9f*expf(-h*.22f):0;shx=7*q*sinf(g*2.9f);shy=7*q*cosf(g*3.4f);F zm=.10f*ez(sg(g,-20,0))+(hit?.30f*eo(sg(h,0,7)):0)+.14f*ez(sg(h,7,20));cs=(1+zm)*SB;cx=135+sg(zm,0,.6f)*-8+shx;cy=240-74*sg(zm,.0f,.54f)+shy;
  sea(g,.6f,0);F dn=1-eo(sg(g,-131,-112));F oy=-dn*330;legw(g,0,oy,hit?.8f*expf(-h*.10f):.0f,1);legw(g,0,oy,hit?expf(-h*.10f):0,0);hairs(g,120,1,72,10,0);
  if(dn>0||g<-84)for(int k=0;k<70;k++){F e=g+126-hs(k,41)*16;if(e<0||e>40)continue;F X=170+(hs(k,42)-.5f)*150,Y=20+300*(1-dn)*hs(k,43)-e*(1.5f+3*hs(k,44)),R=2+5*powf(hs(k,45),2);if(Y>0)ell(X,Y,R,R,0,100+k*.1f,GLAS,200+k,-.05f,0);}
  F bx,by,ex,ey;at_(LI,LV,&bx,&by,&ex,&ey);
  F ap=eo(sg(g,-70,-6)),off=1-ap;F wob=1.5f*sinf(g*W32*2);F gap=hit?0:g<18?19+3*cosf(g*W32*2):17-24*ez(sg(g,12,16))*0+(g<20?6*sg(g,18,20):6-23*sg(g,20,24));F an=2.42f+.05f*sinf(g*W32)-off*.35f;
  F mx1=bx+cosf(an)*(gap+off*190),my1=by+sinf(an)*(gap+off*170)+wob*(1-hit);
  F sk=hit?eo(sg(h,0,4)):0;sharkS(mx1,my1,an,1.22f,g,0,0,sk,g>-50&&!hit?.30f+.45f*powf(sinf(ez(sg(g,2,18))*3.14f),2):hit?.52f*sg(h,3,9):.3f,0,100,60,0,1.f*(1-hit));
  // the first one shows his hat to his brother from behind
  if(g<-14){F u=ez(sg(g,-104,-84)),v=ez(sg(g,-44,-16));F X=34-150*(1-u)-160*v,Y=158+4*sinf(g*W32*2)-30*v,a=3.0f+.08f*sinf(g*W32);sharkS(X+44,Y,a+.16f,.60f,g,0,0,0,.30f,0,140,-30,-.06f,0);hatx=X+44+cosf(a+.16f)*17;haty=Y-19;plug(hatx,haty,17,-.10f,g,.35f,20,170,.45f);}
  if(hit){for(int k=0;k<5;k++){F e=h-k*2.4f;if(e<0||e>26)continue;F X=bx-30+k*17+5*sinf(e*.4f+k),Y=by-26-e*3.6f-6*(k&1),s_=(5+3*hs(k,46))*eo(sg(e,0,5))*(1-sg(e,20,26));heart_(X,Y,s_*1.25f,240+k,220);}
    if(h<5)star(bx-20,by-22,24*(1-h/6)+4,260);}
}
// ================================================================ spinning like a drill
static void spin(F t){clr();roll(0);F r=t*.86f;F q=.35f;shx=6*q*sinf(t*2.9f);shy=6*q*cosf(t*3.4f);cs=1.52f*SB;cx=112+shx;cy=182+shy;F g=60+t;sea(g,.6f,.0f);legw(g,0,0,.8f,1);legw(g,0,0,.45f,0);
  // flesh twists around the mouth
  F bx,by,ex,ey;at_(LI,LV,&bx,&by,&ex,&ey);for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60){F x=(i+.5f-W/2)/cs+cx-bx,y=(j+.5f-H/2)/cs+cy-by,d=hypotf(x,y);if(d<64){F a=atan2f(y,x);F w=sinf(a*5-d*.13f+r*1.0f)*(1-d/64);sh[j][i]+=.20f*w;if(d<40+3*sinf(a*3+r)+bt_(i,j)*8)mt[j][i]=INFL;}}
  hairs(g,120,1.6f,72,10,34);F an=2.42f+.16f*sinf(r);sharkS(bx,by,an,1.18f,g*1.8f,r,0,1,.35f,0,100,60,0,0);
  for(int k=0;k<3;k++)for(int j=0;j<20;j++){F a=r*1.0f+k*2.094f+j*.075f,u=52+k*34,X=bx+cosf(an)*u,Y=by+sinf(an)*u;F c=cosf(a)*37,s=sinf(a)*11;ell(X-sinf(an)*c+cosf(an)*s,Y+cosf(an)*c+sinf(an)*s,1.f+j*.09f,1.f+j*.09f,0,s>0?130:20,GLAS,250+k,.2f,1);}
  for(int k=0;k<90;k++){F e=fmodf(t+hs(k,81)*14,14),a=hs(k,82)*6.283f+r*.6f,d=24+e*(3+4*hs(k,83)),R=(1.6f+3*powf(hs(k,84),2))*(1-e/16);ell(bx+cosf(a+e*.10f)*d,by+sinf(a+e*.10f)*d,R*1.2f,R,a,110+k*.1f,k%6?RBC:GLAS,300+k,.05f,0);}
}
// ================================================================ the hole, close up, outside
static void hole(F t){clr();roll(0);F z=1.35f+.55f*ez(sg(t,2,26))+.10f*sg(t,26,52);F q=.8f*expf(-t*.22f)+.10f;shx=5*q*sinf(t*2.5f);shy=5*q*cosf(t*3.1f);F g=90+t;cs=z*SB;F ax=ez(sg(t,0,24));cx=118+20*ax+shx;cy=196-22*ax+shy;
  sea(g,.6f,.2f);legw(g,0,0,.6f,1);legw(g,0,0,.35f,0);bruise(30+10*sg(t,0,50),.1f,60,60);crater(BR,0,1,t,60,60,0);hairs(g,120,1,72,10,33);
  F bx,by,ex,ey;at_(LI,LV,&bx,&by,&ex,&ey);for(int i=0;i<240;i++){F life=30+20*hs(i,72),e=fmodf(t+hs(i,71)*life,life);F a=2.5f+(hs(i,73)-.5f)*1.7f,sp=.8f+1.6f*hs(i,74);F X=bx-6+(hs(i,75)-.5f)*26+cosf(a)*sp*e,Y=by+20+(hs(i,76)-.5f)*8+sinf(a)*sp*e*.9f+.012f*e*e;F R=(.8f+1.5f*powf(hs(i,77),2))*sg(e,0,4)*(1-sg(e,life-9,life));if(R>.5f)ell(X,Y,R,R*.92f,i,90+i*.05f,RBC,300+i,.04f,0);}
  F u=eo(sg(t,0,30));F an=2.42f;F mx1=bx+cosf(an)*(8+150*u),my1=by+sinf(an)*(8+128*u);if(t<36){sharkS(mx1,my1,an,1.15f,g*1.6f,0,0,.7f,-.0f,1,100,60,0,0);plug(mx1-cosf(an)*9,my1-sinf(an)*9,25,an-1.5708f+3.1416f,t,.3f,150,170,.55f);}
}
static F sqn(F u,F v){u=fabsf(u);v=fabsf(v);F a=u*u,b=v*v;return powf(a*a*u+b*b*v+1e-9f,.2f);} // a square with round corners
static F sqr_(F a){return 1/sqn(cosf(a),sinf(a));}
// ================================================================ the cut seen from inside the leg
typedef struct{F x,y,a,b,an,s,d,t0;int m,plug,ves;}P;
#define MP 5200
static P p[MP];static int np;static struct{F x,y,vx,vy,r,z;int on,m;}bl[1800];static int nb;
#define CXX 92.f
#define CYY 236.f
#define RR 80.f
#define T_STAB 20
#define T_CUT 32
#define T_POP 58
static F TPp=-1;
static F sx0(F y){return 90+(y-CYY)*(y-CYY)/2600;}
static void addp(F x,F y,F a,F b,F an,int m){P*q=p+np++;memset(q,0,sizeof*q);q->x=x;q->y=y;q->a=a;q->b=b;q->an=an;q->m=m;q->s=rn();q->d=hypotf(x-CXX,y-CYY);q->plug=q->d<RR-2.5f;}
#define VA 122.f
#define VB 150.f
static void build(){np=0;for(int l=0;l<96;l++)for(int c=0;c<44;c++){F y=-10+l*5.1f,d=1.5f+c*5.3f+(l&1)*2.6f,x=sx0(y)+d;if(x>300)continue;F ya=y+ru(-.4,.4),xa=x+ru(-.4,.4);F sl=(y-CYY)/1300*1.f;
    if(d<5){addp(x,y,1.9f,3.9f,-sl*2,FLAKE);continue;}if(d<12){addp(xa,ya,3.3f,3.1f,0,EPI);continue;}if(d<22){int f=rn()<.4f;addp(xa,ya,f?4.4f:3.3f,f?2.f:3.f,1.57f+ru(-.5,.5),f?COLL:DERM);continue;}
    if(fabsf(x-VB)<8.5f){if(fabsf(x-VB)>5.2f){addp(VB+(x>VB?7.4f:-7.4f),y,1.9f,3.6f,0,WALL);p[np-1].ves=1;}continue;}
    if(d<36)continue;
    if(x>236&&x<249){addp(xa,ya,3.8f,3.3f,0,BONE);continue;}if(x>=249){addp(xa,ya,3.5f,3.3f,0,rn()<.25f?FAT:MARR);continue;}if(x>231){addp(x,y,1.9f,3.8f,0,TEND);continue;}
    if(fmodf(x-VB+400,31)<4.4f&&x>VB+12){addp(x,y,1.7f,3.8f,0,COLL);continue;}addp(xa,ya,2.9f,4.1f,.10f*sinf(y*.05f),MUS);}
  for(int l=0;l<78;l++)for(int c=0;c<4;c++){F y=-10+l*6.3f+ru(-1.3,1.3),x=sx0(y)+24.5f+c*5.4f+(l&1)*2.7f+ru(-1.4,1.4);if(x>sx0(y)+36.5f)continue;F r=ru(2.6,4.6);addp(x,y,r*1.05f,r*.95f,ru(-.5,.5),FATP);p[np-1].ves=2;}
}
static void spl_(F x,F y,F vx,F vy,int m,F r,F z){int i=nb++%1800;bl[i].x=x;bl[i].y=y;bl[i].vx=vx;bl[i].vy=vy;bl[i].m=m;bl[i].r=r;bl[i].z=z;bl[i].on=1;}
static F SUC,THT,PX_,PY_,PA,RP; // suction, blade angle, plug offset, ripple radius
#define DEG .0174533f
static void state(F t){SUC=ez(sg(t,3,16))*(1-.15f*sinf(t*.8f)*(t<T_STAB));THT=t<T_STAB?118:t<T_CUT?118-62*eo(sg(t,T_STAB,T_STAB+4)):56-150*ez(sg(t,T_CUT,T_CUT+20));if(t>T_STAB+4&&t<T_CUT+20)THT+=3.0f*sinf(t*2.4f);
  F e=t-T_POP;PX_=t<T_CUT+20?0:e<0?-7*ez(sg(t,T_CUT+20,T_POP))+1.8f*sinf(t*3):-7-54*eo(sg(e,0,11))-.75f*e;PY_=e<0?0:.35f*e;PA=e<0?.02f*sinf(t*2.7f)*sg(t,T_CUT+20,T_POP):.10f*eo(sg(e,0,10))*cosf(e*.35f);RP=e>=0?e*9+1:0;}
static void dsp(F x,F y,F*dx,F*dy,F*li){F q=1-powf((y-CYY)/(RR+14),2);F b=q>0?q*expf(-mx(0,x-sx0(y))/46):0;F S=SUC*(TPp>=T_POP?expf(-(TPp-T_POP)*.5f)*cosf((TPp-T_POP)*.9f):1);*dx=-20*S*b;*dy=0;*li=0;F ddx=x-CXX,ddy=y-CYY,d=hypotf(ddx,ddy)+.1f;if(RP>0&&RP<330){F w=(d-RR-RP)/12,k=expf(-w*w)*(1-RP/330);*dx+=ddx/d*11*k;*dy+=ddy/d*11*k;*li=.5f*k;}
  if(TPp>=T_STAB&&TPp<T_POP){F a=atan2f(ddy,ddx)/DEG;if(a>THT-16&&d>RR-14&&d<RR+34){F k=sg(a,THT-16,THT)*(a<120)*(d>RR?1-(d-RR)/34:1-(RR-d)/14);*dx+=ddx/d*5*k*(d>RR?1:-1);*dy+=ddy/d*5*k*(d>RR?1:-1);}}}
static void istep(F t,F dt){ // blood
  if(t>=T_STAB&&t<T_POP){F v=t<T_STAB+4?14:t<T_CUT?2:t<T_CUT+20?9:3;for(int k=0;k<(int)(v*dt+rn());k++){F a=THT*DEG;F X=CXX+cosf(a)*(RR+3),Y=CYY+sinf(a)*(RR+3);spl_(X+ru(-3,3),Y+ru(-3,3),ru(-3,3)+sinf(a)*-2.f,ru(-3,3)+cosf(a)*2.f,rn()<.8f?RBC:rn()<.5f?FATP:MUS,ru(1.5,2.8),14);}}
  if(t>=T_POP&&TPp<T_POP){for(int k=0;k<150;k++){F a=ru(-1.5f,1.5f);F X=CXX+cosf(a)*RR,Y=CYY+sinf(a)*RR;F v=ru(3,17);spl_(X,Y,-v,ru(-4,4)-sinf(a)*3,rn()<.80f?RBC:rn()<.5f?FATP:MUS,ru(1.6,3.2),ru(10,30));}}
  if(t>=T_POP){F e=t-T_POP;F pu=.45f+.55f*mx(0,sinf(e*.62f+1));for(int s=-1;s<=1;s+=2)for(int k=0;k<(int)(3*pu*dt+rn());k++)spl_(VB+ru(-3,3)-3,CYY+s*(sqrtf(RR*RR-(VB-CXX)*(VB-CXX))-1),ru(-7,-1)*pu,-s*ru(1,6)*pu,RBC,ru(1.7,2.8),12);
    for(int k=0;k<(int)(1.4f*dt+rn());k++){F a=ru(-1.3f,1.3f);spl_(CXX+cosf(a)*RR,CYY+sinf(a)*RR,ru(-2.4f,-.4f),ru(-.4f,1),RBC,ru(1.4,2.5),11);}}
  for(int i=0;i<1800;i++)if(bl[i].on){F k=powf(.90f,dt);bl[i].x+=bl[i].vx*dt;bl[i].y+=bl[i].vy*dt;bl[i].vx*=k;bl[i].vy*=k;bl[i].vy+=.05f*dt;if(bl[i].z<0)bl[i].r+=1.0f*dt;if(bl[i].x<-60||bl[i].r>30)bl[i].on=0;}}
static void jaw(F mxo,F myo,F t){F X0=CXX+mxo,Y0=CYY+myo;F th0=128*DEG,th1=THT*DEG;int n=(int)((th0-th1)/.03f)+2;static F o[200][3];if(n>199)n=199;for(int i=0;i<n;i++){F a=th0+(th1-th0)*i/(n-1);o[i][0]=X0+cosf(a)*(RR-6);o[i][1]=Y0+sinf(a)*(RR-6);o[i][2]=5.6f-2.6f*powf((F)i/(n-1),4);}tube(n,o,GUM,900,52,.02f,0);
  int k=0;for(F a=th1+.02f;a<th0-.25f;a+=.215f,k++){F L=k==0?20:15.5f,w=.115f;F r0=RR-5,r1=RR-5+L,b=a-.10f;tri(X0+cosf(a-w)*r0,Y0+sinf(a-w)*r0,X0+cosf(a+w)*r0,Y0+sinf(a+w)*r0,X0+cosf(b)*r1,Y0+sinf(b)*r1,56,.80f,FANG,901,0);}}
static void head(F mxo,F myo,F t,F joy){F X=mxo,Y=myo;ell(X-34,Y+CYY-6,112,150,0,-14,SHK,910,-.02f,0);ell(X-52,Y+CYY+74,104,92,.1f,-9,GLO,911,-.05f,0);ell(X+44,Y+CYY,52,86,0,8,MOUTH,912,-.12f,0);
  ell(X+8-26*SUC,Y+CYY+4,40,56,0,16,GUM,913,-.02f,0);for(int q=-2;q<=2;q++)ell(X+30-26*SUC,Y+CYY+4+q*17,13,2.f,0,36,GUM,913,-.24f,0); // the tongue pulls back: suction
  for(int s=-1;s<=1;s+=2){F y=CYY+s*(RR+10);F k[4][3]={{X-46,Y+CYY+s*(RR+38),22},{X+8,Y+CYY+s*(RR+36),24},{X+54,Y+CYY+s*(RR+22),21},{X+74+4*SUC,Y+y+s*2,14.5f}},o[50][3];spl(4,k,50,o);tube(50,o,LIPM,914+(s>0),60,.02f,0);ell(o[49][0],o[49][1],15,14.5f,0,60.1f,LIPM,914+(s>0),.02f,0);for(int q=0;q<7;q++){int i=8+q*6;F c[7][3];for(int j=0;j<7;j++){F v=-.8f+j*.2f;c[j][0]=o[i][0]+3*(1-v*v);c[j][1]=o[i][1]+v*o[i][2];c[j][2]=.8f;}tube(7,c,LIPM,914+(s>0),90,-.22f,0);}ell(X+30,Y+CYY+s*(RR+34)-10,17,3.2f,.25f*s,92,STAR,914+(s>0),.1f,1);}
  for(int q=0;q<4;q++){F x=X+66-q*13;tri(x-5,Y+CYY-RR-1,x+5,Y+CYY-RR-1,x+3,Y+CYY-RR+15,58,.80f,FANG,918,0);}
  eyeP(X+20,Y+88,33,1,0,.22f+.05f*sinf(t*.9f),.22f,joy>0?.18f:.40f,joy>0?0:.30f,SHK,920,70,0);}
static void bgw(F t,F e0){static const u8 S[7][3]={{4,6,26},{7,12,42},{10,24,62},{14,42,82},{24,68,104},{44,100,128},{90,150,160}};for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F r=powf(mx(0,sinf((x+.4f*y)*.05f+t*.012f)),5);rampbg(i,j,S,7,2.6f-y*.005f+1.3f*r+e0);}}
static void cells(F t,int rep){
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,dx,dy,li;dsp(x,y,&dx,&dy,&li);F X=x-dx,Y=y-dy;if(X<sx0(Y)+3)continue;F d=hypotf(X-CXX,Y-CYY);if(!rep&&t>=T_POP&&d<RR+1.5f)continue;if(rep&&d<RR+1.5f&&(X<sx0(Y)+18||t<4+30*powf(cl((RR-d)/(RR-6),0,1),.72f)))continue;px(i,j,-20,.16f+.22f*(.5f+.5f*sinf(x*.13f+3*sinf(y*.05f))*sinf(y*.17f))+li*.5f,X>240?MARR:BACK,-1,1);}
  F ph=t*2.6f;for(int i=0;i<110;i++){F y=fmodf(hs(i,2)*500+ph*(.8f+.4f*hs(i,3)),500)-10,x=VB+(hs(i,1)*2-1)*4.4f;F d=hypotf(x-CXX,y-CYY);int pl=d<RR;if((rep?t<30:t>=T_POP)&&pl)continue;F dx,dy,li;dsp(x,y,&dx,&dy,&li);if(pl&&!rep)dx+=PX_;ell(x+dx,y+dy,2.6f,2.2f,i,3,RBC,20000+i,li,0);}
  F ca=cosf(PA),sa=sinf(PA);for(int i=0;i<np;i++){P*Q=p+i;F dx,dy,li,X,Y,an=Q->an,sc=1,b=(Q->s-.5f)*.13f;int m=Q->m;F zz=4+(Q->ves==2?1.2f+Q->s:0);if(m==MUS)b+=.13f*sinf(Q->x*.21f+1.3f*sinf(Q->y*.03f))+.08f*nz2(Q->x*.5f,Q->y*.18f);else if(Q->ves==2)b-=.08f;
    F a=atan2f(Q->y-CYY,Q->x-CXX)/DEG;int gap=fabsf(Q->d-RR)<4.2f;if(!rep&&gap&&t>=T_STAB&&(a>THT-2)&&a<125)continue;if(!rep&&gap&&t>=T_POP)continue;
    if(rep&&(Q->plug||gap)){if(t<Q->t0)continue;F e=(t-Q->t0)/6;sc=e>=1?1:mx(.1f,1+3.2f*powf(e-1,3)+2.2f*powf(e-1,2));if(t-Q->t0<9)m=CARTI,b+=.1f;}
    dsp(Q->x,Q->y,&dx,&dy,&li);X=Q->x+dx;Y=Q->y+dy;
    if(Q->plug&&!rep){F u=X-CXX,v=Y-CYY;X=CXX+u*ca-v*sa+PX_;Y=CYY+u*sa+v*ca+PY_;an+=PA;zz+=t>=T_POP?24:0;}
    if(!rep&&!Q->plug&&t>=T_POP&&Q->d<RR+9){b-=.06f;if(m==FLAKE||m==EPI)m=INFL;}
    ell(X,Y,Q->a*sc,Q->b*sc,an,zz,m,i+1,b+li,0);if((Q->m==EPI||Q->m==DERM)&&sc>.8f)ell(X+.3f,Y+.2f,1.2f,1.1f,0,zz+1.3f,EPI,i+1,-.42f+li,1);if(Q->ves==2&&sc>.8f)ell(X-1.2f,Y-1.3f,1.f,.8f,-.6f,zz+2,STAR,i+1,.0f,1);}
}
static void inside(F t){clr();F q=0,z=1.04f;if(t>=T_STAB)q=mx(q,1.0f*expf(-(t-T_STAB)*.25f));if(t>=T_CUT&&t<T_CUT+20)q=mx(q,.28f);if(t>=T_CUT+20&&t<T_POP)q=mx(q,.35f);if(t>=T_POP)q=2.2f*expf(-(t-T_POP)*.13f);
  F Cx=134+6*ez(sg(t,T_CUT,T_CUT+20)),Cy=236;if(t<T_POP)z+=.16f*ez(sg(t,2,30));else z=1.24f-.10f*eo(sg(t,T_POP,T_POP+6))+.16f*ez(sg(t,T_POP+8,92));Cx-=6*sg(z,1.04f,1.2f);if(t>=T_POP)Cx-=50*ez(sg(t,T_POP,T_POP+12));roll(t<T_POP&&t>=T_CUT?.05f*sinf((t-T_CUT)*.7f):0);
  shx=8*q*sinf(t*2.7f);shy=9*q*cosf(t*3.4f);cs=z*SB;cx=Cx+shx;cy=Cy+shy;bgw(t,t>=T_POP?1.6f*expf(-(t-T_POP)*.2f):0);cells(t,0);
  F e=t-T_POP;F MX=t<T_CUT+20?-70*(1-eo(sg(t,-6,4))):PX_*1.0f,MY=PY_;head(MX,MY,t,e>0);if(t>=T_STAB)jaw(t<T_POP?PX_:PX_,PY_,t);
  for(int i=0;i<1800;i++)if(bl[i].on)ell(bl[i].x,bl[i].y,bl[i].r*1.08f,bl[i].r*.94f,i,bl[i].z<0?400+i*.01f:bl[i].z+hs(i,3)*30,bl[i].m,7000+i,.02f,0);
  if(e>=0&&e<7){for(int j=0;j<16;j++){F a=1.5708f+j*.2094f,L=(60+60*hs(j,35))*(1-.1f*e),r=60+14*e;F X0=70,Y0=CYY;tri(X0+cosf(a-.05f)*r,Y0+sinf(a-.05f)*r,X0+cosf(a+.05f)*r,Y0+sinf(a+.05f)*r,X0+cosf(a)*(r+L),Y0+sinf(a)*(r+L),350,.95f,j%2?EYE:STAR,699,1);}}
  for(int k=0;k<26;k++){F y=k*19+4*hs(k,8),d=hypotf(sx0(y)-CXX,y-CYY);int pl=d<RR;F dx,dy,li,x=sx0(y);dsp(x,y,&dx,&dy,&li);F ox=pl?PX_:0,oy=pl?PY_:0;F h[7][3];for(int j=0;j<7;j++){F u=j/6.f;h[j][0]=x+dx+ox+3-(19+6*hs(k,9))*u;h[j][1]=y+oy+13*u*u+2.5f*sinf(t*.3f+k+u*2)*u;h[j][2]=1.7f-1.0f*u;}tube(7,h,HAIR,650,pl?40:16,0,0);}
  // suction lines
  if(t>3&&t<T_STAB)for(int j=0;j<16;j++){F u=fmodf(hs(j,33)+t*.10f,1),y=CYY+(hs(j,34)-.5f)*130;F x=94-58*u;F o[2][3]={{x,y,1.5f*(1-u)+.4f},{x+13,y+(y-CYY)*.10f,.4f}};tube(2,o,STAR,698,140,.2f,0);}
}
static void lampbg(void){static const u8 S[7][3]={{4,16,26},{6,30,42},{8,48,60},{14,72,82},{30,104,108},{70,146,140},{140,196,180}};for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f)/SB,y=(j+.5f)/SB;F d=hypotf((x-175)/130,(y-190)/190);F e=4.4f-3.4f*d+.35f*(((int)floorf(x/26)+(int)floorf(y/26))&1)-.5f*(fmodf(x+440,26)<1||fmodf(y+440,26)<1);rampbg(i,j,S,7,e);}}
// ================================================================ from the front: nice hat
static void Pfr(F u,F v,int*m,F*s){u/=gS;if(u>12&&u<34){*m=SHK;*s-=.28f;return;}if(fabsf(v+.05f)<.70f+.03f*sinf(u*.3f)){*m=GLO;*s=.17f+.50f**s;F q=hexd(u*1.0f,asinf(v)*44,3.6f);if(q<.34f)*s+=.14f;}else *s-=.02f;}
static void face(F X,F Y,F s,F t,F lx,F ly,F lid,F puck,F hat,F sq,F tilt,int id,F z){F b=1.6f*sinf(t*W32*2);Y+=b;
  F k[5][3]={{X,Y+20*s,47*s},{X+2*s,Y+78*s,53*s},{X+5*s*sinf(t*.3f),Y+145*s,48*s},{X+12*s*sinf(t*.3f-.6f),Y+212*s,33*s},{X+20*s*sinf(t*.3f-1.2f),Y+262*s,12*s}},o[120][3];spl(5,k,120,o);gS=s;tube(120,o,SHK,id,z,0,Pfr);
  for(int q=-1;q<=1;q+=2)ell(o[118][0]+q*15*s,o[118][1]+10*s,24*s,9*s,q*.7f+.2f*sinf(t*.3f-1.5f),z-3,SHK,id+1,.02f,0);
  for(int q=-1;q<=1;q+=2){F a=q>0?.55f:2.59f;a+=q*.35f*sinf(t*.45f+q*.4f);F X0=X+q*50*s,Y0=Y+82*s;ell(X0+cosf(a)*20*s,Y0+sinf(a)*20*s,29*s,11.5f*s,a,z+12,SHK,id+2+(q>0),.05f,0);}
  F Yh=Y+sq*4;ell(X,Yh,53*s,(47-sq*4)*s,0,z+20,SHK,id+5,0,0);ell(X,Yh-14*s,34*s,26*s,0,z+30,SHK,id+5,.05f,0);for(int q=-1;q<=1;q+=2)ell(X+q*7*s,Yh+3*s,2.4f*s,1.6f*s,q*.5f,z+62,BLAK,id+5,-.2f,1);
  for(int q=-1;q<=1;q+=2)eyeP(X+q*35*s,Yh-13*s,22.5f*s,1,0,lx,ly,lid,q*tilt,SHK,id+6+(q>0),z+64,0);
  // lips: a wide smile, or a kiss
  if(puck<.5f){F w=30*s,y0=Yh+22*s;ell(X,y0+7*s,25*s,11*s,0,z+50,MOUTH,id+9,-.1f,0);for(int q=-3;q<=3;q++){F x=X+q*6.6f*s;tri(x-3.4f*s,y0+18*s-fabsf((F)q)*1.4f*s,x+3.4f*s,y0+18*s-fabsf((F)q)*1.4f*s,x,y0+6*s-fabsf((F)q)*1.f*s,z+66,.84f,FANG,id+10,0);}
    F u[5][3]={{X-w,y0-4*s,2.6f*s},{X-12*s,y0-1*s,6.6f*s},{X,y0+3.5f*s,6.4f*s},{X+12*s,y0-1*s,6.6f*s},{X+w,y0-4*s,2.6f*s}},l[3][3]={{X-w,y0-3*s,2.8f*s},{X,y0+22*s,9*s},{X+w,y0-3*s,2.8f*s}},c[40][3];spl(3,l,40,c);tube(40,c,LIPM,id+12,z+68,.02f,0);spl(5,u,40,c);tube(40,c,LIPM,id+13,z+70,.05f,0);ell(X-8*s,y0+21*s,8*s,1.8f*s,.1f,z+90,STAR,id+12,.1f,1);}
  else{F e=1+.08f*sinf(t*.9f),w=21*s*e,y0=Yh+22*s;F l[3][3]={{X-w,y0,2.6f*s},{X,y0+9*s*e,8.5f*s},{X+w,y0,2.6f*s}},u[5][3]={{X-w,y0,2.6f*s},{X-9*s,y0-5*s*e,6.4f*s},{X,y0-2*s,6.f*s},{X+9*s,y0-5*s*e,6.4f*s},{X+w,y0,2.6f*s}},m_[3][3]={{X-w,y0,1.0f*s},{X,y0+4*s,1.6f*s},{X+w,y0,1.0f*s}},c[40][3];spl(3,l,40,c);tube(40,c,LIPM,id+12,z+72,.04f,0);spl(5,u,40,c);tube(40,c,LIPM,id+13,z+74,.07f,0);spl(3,m_,40,c);tube(40,c,MOUTH,id+14,z+95,-.1f,0);}
  if(hat>0){plug(X,Yh-37*s+sq*3,47*s,.05f*sinf(t*.2f),t,.30f,z+100,id+20,.42f);}
}
static void hats(F t){clr();roll(0);F br=eo(sg(t,58,76)),z=1.30f-.22f*ez(sg(t,56,74))+.16f*ez(sg(t,98,121));cs=z*SB;F q=t>=26?.5f*expf(-(t-26)*.3f):0;shx=0;shy=7*q*cosf((t-26)*1.8f);cx=135+(1-sg(t,96,121))*0+3*ez(sg(t,98,121));cy=226-10*ez(sg(t,56,74))+shy;sea(150+t,.35f,.2f);
  F X=135-50*ez(sg(t,54,72)),Y=196;F land=t-26;F sq=land>=0?expf(-land*.25f)*cosf(land*.7f):0;int look=t>=90;F blink=(t>=93&&t<96);
  F lid=t<26?0:t<56?.62f*sg(t,28,34):look?.16f:.42f*(1-sg(t,74,80))+.14f;if(blink)lid=1;F lx=t<26?0:t<56?0:look?0:.30f*sg(t,62,68),ly=t<24?(t<11?.22f:-.42f):t<56?.05f:look?.08f:.05f;
  face(X,Y,1.0f,t,lx,ly,lid,0,t>=26,sq,t>=26&&t<56?-.15f:0,1000,40);
  if(t<26){F u=sg(t,9,26);F Yp=Y+20-57*u-330*u*(1-u);F Xp=X-68*sinf(powf(u,.7f)*3.1416f);plug(Xp,Yp,37+10*eo(u),u*12.566f+(t<9?.08f*sinf(t*1.6f):0),t,.4f,200,1050,.55f-.13f*u);if(u>0&&u<.8f)for(int k=0;k<16;k++){F e=t-9-hs(k,71)*12;if(e<0||e>14)continue;ell(Xp+(hs(k,72)-.5f)*50,Yp+20+e*3+(hs(k,73)-.5f)*30,1.2f+2.4f*hs(k,74),1.2f+2.4f*hs(k,74),0,190,RBC,1080+k,.05f,0);}}
  if(land>=0&&land<7)for(int k=0;k<9;k++){F a=-2.9f+k*.33f,r=58+land*5;star(X+cosf(a)*r,Y-20+sinf(a)*r*.9f,8*(1-land/8),1100+k);}
  if(land>=6&&t<56)for(int k=0;k<4;k++){F e=fmodf(land+k*7,26)/26;star(X-62+k*41+4*sinf(k*3.f),Y-80+30*hs(k,5),9*sinf(e*3.1416f),1110+k);}
  if(t>=56){F Xb=330-122*br;F pk=t>=104?1:0;F jl=t<90;face(Xb,Y+34,.80f,t+9,jl?-.42f:0,jl?-.36f:.08f,blink?1:t>=104?.38f:0,pk,0,0,0,1200,140);if(t>=104)for(int k=0;k<3;k++){F e=t-105-k*5;if(e>0)heart_(Xb-14+k*15+3*sinf(e*.4f),Y+20-e*3.2f-10,7*eo(sg(e,0,5)),1290+k,420);}
    if(look&&t<95){star(Xb+38,Y-28,18*sinf((t-89)/6*3.14f),1280);star(X-46,Y-46,18*sinf((t-89)/6*3.14f),1281);}}
}
// ================================================================ on deck
static void deck(F ng,F mo,F t,F day){ // ng night 1..0 dawn; mo moon path 0..1
  static const u8 N[7][3]={{8,8,34},{12,14,50},{18,24,68},{28,36,88},{42,54,108},{64,76,126},{96,106,144}},D[7][3]={{40,28,82},{74,44,110},{126,66,124},{186,96,118},{236,140,108},{255,190,120},{255,226,164}},Y[7][3]={{40,110,190},{62,140,212},{92,170,228},{128,196,238},{166,218,244},{204,236,248},{240,250,250}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F par=.75f,zz=SB*(1+(cs/SB-1)*par),x=(i+.5f-W/2)/zz+135+(cx-135)*par,y=(j+.5f-H/2)/zz+240+(cy-240)*par;u8 a[3],b[3];const F HZ=236;
    if(y<HZ){F e=y/HZ*6;if(day>0){rampbg(i,j,Y,7,e);F cl_=nz2(x*.16f+t*.02f+3,y*.55f);if(y>95&&y<205&&cl_>.42f)rampbg(i,j,Y,7,6);F sd=hypotf(x-232,y-60);if(sd<21){bg[j][i][0]=255;bg[j][i][1]=250;bg[j][i][2]=206;}continue;}rampbg(i,j,N,7,e);memcpy(a,bg[j][i],3);rampbg(i,j,D,7,e);memcpy(b,bg[j][i],3);for(int c=0;c<3;c++)bg[j][i][c]=(u8)(b[c]+(a[c]-b[c])*ng);
      F mx0=226-0*mo,my0=54+150*mo;F md=hypotf(x-mx0,y-my0);if(md<15){int cr=hypotf(x-mx0+5,y-my0+3)<4||hypotf(x-mx0-5,y-my0-5)<3;bg[j][i][0]=cr?214:250;bg[j][i][1]=cr?210:246;bg[j][i][2]=cr?188:220;}else if(md<40&&bt_(i,j)*.9f+.1f>md/40-.35f){for(int c=0;c<3;c++)bg[j][i][c]=(u8)mn(255,bg[j][i][c]+16);}else if(ng>.4f&&hs((int)(x*1.3f),(int)(y*1.3f)+50)<.007f)bg[j][i][0]=bg[j][i][1]=bg[j][i][2]=226;}
    else{F d=(y-HZ)/130;F w=sinf(x*(.09f/(d+.18f))+2*sinf(y*.4f+t*.12f)+t*.07f);F e=day>0?3.4f-2.6f*d+1.1f*(w>.72f):4.2f*(1-ng)+1.9f-1.8f*d+.9f*(w>.72f);F gx=fabsf(x-226)/(8+60*d);if(gx<1&&w>.1f)e+=2.0f*(1-gx);if(day>0)rampbg(i,j,Y,7,e);else{rampbg(i,j,N,7,e);memcpy(a,bg[j][i],3);rampbg(i,j,D,7,e);memcpy(b,bg[j][i],3);for(int c=0;c<3;c++)bg[j][i][c]=(u8)(b[c]+(a[c]-b[c])*ng);}}
    F Yd=(j+.5f-H/2)/cs+cy,Xd=(i+.5f-W/2)/cs+cx;if(Yd>352){F q=(Yd-352)/100;F xx=(Xd-135)/(1+q*.55f);int pl=fabsf(fmodf(xx+816,34)-17)>16.1f;F e=.60f-.10f*q-.30f*pl+.08f*(sinf(xx*.8f+2*sinf(Yd*.06f+floorf((xx+816)/34)*3))>.7f)+(Yd<355?.22f:0)-.16f*ng*(1-day);F sd=hypotf((Xd-186)/84,(Yd-376)/9);if(sd<1)e-=.20f;px(i,j,-30,e,DECK,-5,1);}}
  F b=-.16f*ng*(1-day);for(int q=0;q<3;q++){F x=18+q*117;F t0[2][3]={{x,214,6},{x,356,7}};tube(2,t0,CREM,20+q,-26,b,0);ell(x,212,8.5f,7,0,-25,STEEL,20+q,b,0);}for(int r=0;r<2;r++){F o[60][3];for(int i=0;i<60;i++){F x=-20+i*5.4f,u=fmodf(x-18+117*3,117)/117;o[i][0]=x;o[i][1]=230+r*58+11*sinf(u*3.1416f)*1.f;o[i][2]=2.7f;}tube(60,o,ROCK,25+r,-24,b+.1f,0);for(int i=0;i<59;i+=1)ell(o[i][0],o[i][1],1.0f,2.4f,.7f,-22,ROCK,25+r,b-.1f,1);}
}
static void legd(F S,F oy,F curl,F wob){static const F A[7][3]={{146,-70,50},{139,0,47},{125,72,52},{121,140,52},{135,216,36},{149,285,21.5f},{155,326,18}},B[7]={52,54,66,72,57,40,30};F k[7][3];for(int i=0;i<7;i++){k[i][0]=A[i][0]+wob*(1-i/6.f)*.6f-4*S*(i>2&&i<5);k[i][1]=A[i][1]+oy;k[i][2]=A[i][2]+(B[i]-A[i][2])*S;}spl(7,k,LN,LQ);foot(LQ,-.02f,1,S*1.1f,curl,60,10,0,1);}
static void hrs(F t){clr();roll(0);F u=mn(1,t/62.f),S=powf(ez(cl(u*1.06f,0,1)),1.0f),beat=fmodf(t,11.f),thb=expf(-beat*.38f)*(.3f+.7f*S);S=S*(1+.05f*thb)+.02f*thb;F q=.30f*thb*S;shx=3*q*sinf(t*2.9f);shy=3*q*cosf(t*3.7f);cs=(1.02f+.03f*u)*SB;cx=137+shx;cy=222+shy;deck(1-ez(sg(u,.62f,1)),u,t,0);
  legd(S,0,.10f+.75f*S*(.55f+.45f*thb),.8f*S*sinf(t*.9f));F R=BR*(1+.20f*S);bruise(38+250*powf(u,.85f),S,60,67);crater(R,0,1,t,60,60,.65f*S);hairs(0,120,0,72,10,R*1.25f);
  F X,Y,ex,ey;at_(LI,LV,&X,&Y,&ex,&ey);for(int j=0;j<H;j++)for(int i=0;i<W;i++){if(idb[j][i]!=60)continue;F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,d=y-(Y+R*.80f);if(d<0)continue;F lx=X-3+(y-Y)*.10f,o=(x-lx)/R;for(int k=0;k<4;k++){static const F ox[4]={-.34f,-.02f,.26f,.46f},ln[4]={.42f,1.f,.62f,.25f};F Ln=(20+150*u)*ln[k],w=(.13f*(1-.55f*d/Ln)+.10f*expf(-d/9)+.05f*expf(-powf((d-Ln+5)/5,2)))*(1+.16f*sinf(y*.21f+k*2));if(d<Ln&&fabsf(o-ox[k]-.03f*sinf(y*.09f+k))<w){mt[j][i]=RBC;sh[j][i]=sh[j][i]*.42f+.12f;break;}}}
}
// the healed place: a round patch, a ring of little scars, no hair
static void scar(F R,F col,int i0,int i1){F X,Y,ex,ey;at_(LI,LV,&X,&Y,&ex,&ey);F c=ey,s=ex;for(int j=0;j<H;j++)for(int i=0;i<W;i++){if(idb[j][i]<i0||idb[j][i]>i1||mt[j][i]!=SKIN)continue;F x=(i+.5f-W/2)/cs+cx-X,y=(j+.5f-H/2)/cs+cy-Y,u=(x*c-y*s)/(R*.90f),v=(x*s+y*c)/R,q=sqn(u*.96f,v*.96f)+.006f*sinf(atan2f(v,u)*9);if(q<1){sh[j][i]+=.05f-.08f*(q>.93f);}else if(q<1.055f){mt[j][i]=EPI;sh[j][i]=.70f;}}
  for(int k=0;k<16;k++){F a=k*.3927f+.2f;F l[2][3]={{0}};for(int e=0;e<2;e++){F r=R*(e?1.13f:.97f)*sqr_(a),u=cosf(a)*r*.9f,v=sinf(a)*r;l[e][0]=X+u*c+v*s;l[e][1]=Y-u*s+v*c;l[e][2]=.95f;}tube(2,l,EPI,76,40,.10f,0);}}
static void okay(F t){clr();roll(0);cs=1.02f*SB;F up=t<40?0:t<45?-7*sinf((t-40)/5*3.14f)*-1:-430*ez(sg(t,45,53));shx=shy=0;cx=137;cy=222;deck(0,0,t,1);legd(0,up,.10f+.40f*sinf(t*.75f)*(t<38),1.5f*sinf(t*.3f));scar(BR,0,60,60);hairs(0,120,0,72,10,0);F X,Y,a,b;at_(LI,LV,&X,&Y,&a,&b);F e=t-5;if(e>=0&&e<12)star(X+17,Y-19,20*sinf((e+1)/13*3.1416f),1250);e=t-18;if(e>=0&&e<10)star(X-15,Y+16,14*sinf((e+1)/11*3.1416f),1251);
  {F u=t/52,gx=40+30*u,gy=66+5*sinf(t*.2f),f=sinf(t*.55f);for(int q=-1;q<=1;q+=2){F w[3][3]={{gx,gy,2.6f},{gx+q*13,gy-8*f-3,2.2f},{gx+q*25,gy-2*f+3,1.f}},o[14][3];spl(3,w,14,o);tube(14,o,FANG,8,-60,0,0);}ell(gx,gy+1,6,3.4f,.1f,-58,FANG,9,.05f,0);ell(gx+6.5f,gy,2.6f,1.2f,.2f,-57,ORG,9,0,0);}}
#define NST 16
static F stT(int k){return 26+46*powf(k/(F)NST,.80f);}
static F fadeb;static void heal_leg(F fill,F t){legd(.62f*(1-fadeb)+.10f*fadeb,0,.1f,0);bruise(175*(1-fadeb)+36,.5f*(1-fadeb),60,67);if(fadeb>.85f)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60&&(mt[j][i]==PURP||mt[j][i]==BLAK))mt[j][i]=INFL;crater(BR*(1.16f-.16f*fadeb),fill,0,t,60,60,.5f*(1-fadeb));}
static void fill_(F t){clr();roll(0);shx=shy=0;F f=ez(sg(t,4,29));fadeb=.35f*ez(sg(t,0,31));F z=1.45f+.45f*ez(sg(t,0,30));cs=z*SB;legd(.62f*(1-fadeb)+.10f*fadeb,0,.1f,0);F X,Y,ex,ey;at_(LI,LV,&X,&Y,&ex,&ey);cx=X+18*(1-ez(sg(t,0,30)))+4;cy=Y+40*(1-ez(sg(t,0,30)))+4;clr();lampbg();heal_leg(f,t);hairs(0,120,0,72,10,BR*1.35f);
  for(int k=0;k<16;k++){F e=t-5-k*1.5f;if(e<0||e>7)continue;F a=hs(k,91)*6.283f,r=BR*(.42f+.46f*f)*.92f;star(X+cosf(a)*r*.9f,Y+sinf(a)*r,6*(1-e/8),800+k);}}
static void patch(F t){clr();roll(0);shx=shy=0;F pr=t>=16?expf(-(t-16)*.35f)*cosf((t-16)*.9f):0;F z=1.90f+.45f*ez(sg(t,4,60))-.35f*ez(sg(t,72,84));cs=z*SB;fadeb=.35f+.65f*ez(sg(t,4,66));legd(.62f*(1-fadeb)+.10f*fadeb,0,.1f,0);F X,Y,ex,ey;at_(LI,LV,&X,&Y,&ex,&ey);cx=X+4;cy=Y+4+1.5f*pr;clr();lampbg();heal_leg(1,t);hairs(0,120,0,72,10,BR*1.35f);
  F ds=ez(sg(t,0,15)),hx=X+(1-ds)*44,hy=Y-(1-ds)*70;F sc=1+.22f*(1-ds)+.06f*mx(0,pr),R=BR*(1.16f-.16f*fadeb)*sc*1.0f;F c=ey,s=ex;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx-hx,y=(j+.5f-H/2)/cs+cy-hy;F u=(x*c-y*s)/(R*.9f),v=(x*s+y*c)/R,wv=.10f*(1-ds)*sinf(v*4.f+t*.5f),q=sqn(u*.96f+wv,v*.96f+.10f*(1-ds)*sinf(u*4.f+t*.4f))+.012f*sinf(atan2f(v,u)*9);if(q>1){if(t<16&&q<1.0f+.10f&&v>0){px(i,j,99,.62f,DERM,95,0);}else if(q<1.35f&&t<15){F sx_=(x-6*(1-ds)),sy_=(y-14*(1-ds));(void)sx_;(void)sy_;}continue;}F nz=sqrtf(mx(0,1-q*q*.55f));F l=.72f-.13f*u-.06f*v+.24f*sinf(u*4.2f+v*2.6f+t*.45f)*(1-ds)-(q>.94f?.14f:0);{F w=ez(sg(t,4,16));F n0=mt[j][i]?LQ[LI][0]:0;(void)n0;F v2=((i+.5f-W/2)/cs+cx-LQ[LI][0])/LQ[LI][2],nz_=sqrtf(mx(0,1-v2*v2)),lg=.16f+.84f*cl(v2*LX+nz_*LZ,0,1)-.07f;l=l*(1-w)+(lg-(q>.94f?.12f:0)+.02f*nz2(u*30,v*30))*w;}px(i,j,100+nz,cl(l,0,1),bt_(i,j)+.5f<.30f?INFL:SKIN,96,0);}
  for(int k=0;k<15;k++){F a=k*2.4f,r=.84f*sqrtf((k+.6f)/15),u=cosf(a)*r,v=sinf(a)*r;u*=1.1f;v*=1.1f;F x=hx+(u*.9f*c+v*s)*R,y=hy+(-u*.9f*s+v*c)*R;F o=u*.8f+(hs(k,204)-.5f)*.7f;F L_=(8+6*hs(k,203))*sc;F h[6][3];for(int j=0;j<6;j++){F w=j/5.f;h[j][0]=x+L_*(s*w+o*w*w*.8f);h[j][1]=y+L_*w*(1-.25f*w);h[j][2]=.62f-.22f*w;}tube(6,h,HAIR,98,118,-.12f,0);}
  // tweezers
  {F o=t<18?0:ez(sg(t,18,30));if(o<1){F ax=hx+12+o*70,ay=hy-20-o*110,g=t<18?2.0f:5;for(int q=-1;q<=1;q+=2){F k[3][3]={{ax+q*g*.5f,ay+(q>0?3:0),1.9f},{ax+24+q*7,ay-42+q*3,3.4f},{ax+70,ay-118,5.f}},o2[30][3];spl(3,k,30,o2);tube(30,o2,STEEL,97+(q>0),130+q,.05f,0);}}}
  // stitches: a thread zigzags round the rim
#define RIM(a_,r_,xx,yy) F xx,yy;{F k_=BR*(1.16f-.16f*fadeb)*(r_)*1.04f*sqr_(a_),u_=cosf(a_)*k_*.9f,v_=sinf(a_)*k_;xx=X+u_*c+v_*s;yy=Y-u_*s+v_*c;}
  F gap=6.2832f/NST;for(int k=0;k<NST;k++){F e=t-stT(k);if(e<0)continue;F a=-1.5708f+k*gap;F dn=sg(e,0,1.6f);{RIM(a,.80f,x0,y0)RIM(a+gap*.55f,1.20f,x1,y1)F l[2][3]={{x0,y0,1.25f},{x0+(x1-x0)*dn,y0+(y1-y0)*dn,.80f}};tube(2,l,NSEA,200+k*2,160,.12f,0);}if(e>1){RIM(a+gap*.55f,.80f,x0,y0)RIM(a,1.20f,x1,y1)F l[2][3]={{x0,y0,1.25f},{x1,y1,.80f}};tube(2,l,NSEA,201+k*2,162,.12f,0);}if(e<5){RIM(a+gap*.3f,1.0f,x0,y0)star(x0,y0,8*(1-e/5),260+k);}}
  if(t>=24&&t<76){F f=0;for(int k=0;k<NST;k++)if(t>=stT(k))f=k+mn(1,(t-stT(k))/(stT(k+1)-stT(k)));F a=-1.5708f+(f+.55f)*gap;F w=sinf(t*2.0f)*.10f;RIM(a,1.10f+w,xn,yn)F dirx=-sinf(a),diry=cosf(a);(void)dirx;(void)diry;F o[20][3];for(int j=0;j<20;j++){F b=a+.02f+j*.040f;RIM(b,1.10f+w+.20f*sinf(j/19.f*3.1416f),xx,yy)o[j][0]=xx;o[j][1]=yy;o[j][2]=1.75f*(j>15?1-(j-15)*.2f:1)+.1f;}tube(20,o,STEEL,190,176,.15f,0);
    RIM(a-gap*.6f,1.20f,x0,y0)F th_[4][3]={{x0,y0,.95f},{(x0+xn)*.5f+cosf(a)*9,(y0+yn)*.5f+sinf(a)*9-3,.95f},{xn,yn,.95f},{o[1][0],o[1][1],.95f}},q2[24][3];spl(4,th_,24,q2);tube(24,q2,NSEA,191,172,.12f,0);}
  if(t>=74){F e=t-74;if(e<10)star(X+17,Y-17,13*sinf((e+1)/11*3.1416f),1250);}
}
int main(int c,char**a){
  for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  FILE*o=fopen(a[1],"wb"),*g=fopen(a[2],"wb");build();fprintf(stderr,"cells %d\n",np);
  for(int f=0;f<NO;f++){F fl=0;static const int HT[4]={G_KISS,F_IN1+T_STAB,F_POP,F_HAT+26};for(int k=0;k<4;k++){int q=f-HT[k];if(k==3)continue;if(q>=0&&q<2)fl=k==0?.0f:1.5f;else if(k==2&&q>=2&&q<4)fl=2.5f;else if(k==2&&q==4)fl=.35f;}
    if(f<F_IN1)outside(f);else if((f<F_SPIN)||(f>=F_IN2&&f<F_HOLE)){F t=f<F_SPIN?f-F_IN1:f-F_IN2+T_CUT;state(t);istep(t,1);TPp=t;inside(t);}else if(f<F_IN2)spin(f-F_SPIN);else if(f<F_HAT)hole(f-F_HOLE);else if(f<F_HRS)hats(f-F_HAT);else if(f<F_FILL)hrs(f-F_HRS);else if(f<F_PAT)fill_(f-F_FILL);else if(f<F_OK)patch(f-F_PAT);else if(f<F_SEA)okay(f-F_OK);else outside(f-NO);
    if(f==F_OK)fl=.5f;resolve(fl);fwrite(out,1,sizeof out,o);fwrite(gl,1,sizeof gl,g);}
  fclose(o);fclose(g);return 0;}
