// HOW IT BITES: rattlesnake. 2D particle tissue, drawn as true pixel art. usage: snake out.rgb [first last]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 360
#define H 640
#define SB (4.f/3)
#define NF 576
#define T_EX 506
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
enum{M_NONE,FLAKE,EPI,DERM,COLL,WALL,FAT,MUS,RBC,VENOM,SICK,DEBRIS,ANTI,MACRO,FIBRIN,NEWC,FANG,GUM,SCALE,SCALD,BELLY,EYE,SKIN,BOOT,SOCK,SAND,CACT,BACK,STAR,BLOODD,RATT,SHORT,MOUTH,MESA,DEADV,INFL,PURP,BLAK,YELG,BLIS,BONE,MARR,TEND,CARTI,STEEL,HIDE,HIDD,BEAK,WORM,LEAF,REED,SHELL,NM};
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
{"10160e","222c18","3a4420","58602c","7c803c","a4a258","ccc684"},{"0a0c0a","161a12","262a18","383a20","50502c","6e6a3c","948c58"},{"2a1a10","54361c","84602c","b08a44","d6b468","f0d898","fff4d0"},{"3a0a10","6a1a1a","9c3428","c4523a","e07a58","f4a884","ffd8c0"},{"0c2a1c","164628","226a30","3c9038","6ab444","a4d45c","daf094"},{"12281c","1e4424","34642a","588432","86a444","b8c464","e4e498"},{"0e0c0a","1e1a12","342c1a","4e4224","6c5c32","8e7c48","b4a26a"}};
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

#define NO 512
#define EX_ 432

// ================================================================ a finger, cut lengthwise. centre line y=255. world 270 x 480
#define WW 270
#define HH 480
typedef struct{F x,y,ox,oy,rx,ry,r,a,b,an,hp,sc,t0,z;int m,ty,st;F s;}P;
#define MP 15000
static P p[MP];static int np=0,nt;
enum{T_FL,T_EPI,T_DERM,T_NERVE,T_WALL,T_TEN,T_BONE,T_MAR,T_BL,T_DEB};
enum{OFF,ATT,LOO};
#define CY 255.f
#define S0 110.f
#define S1 400.f
#define VT 182.f
#define VB 328.f
#define NVT 164.f
#define T_IN 4
#define T_HIT 16
#define T_SNAP 64
#define T_OUT 100
#define T_SHOW 190
#define T_PIN 202
#define T_CAL 246
#define T_SOFT 304
#define T_END 350
#define isbone(t) ((t)==T_BONE||(t)==T_MAR)
static F ph_(F y){return y<CY?y:2*CY-y;}
static F base(F x){return 148+4.5f*sinf(x*.105f+.6f);}
static int add(F x,F y,F r,F a,F b,F an,int m,int ty,F z){P*q=p+np;*q=(P){x,y,x,y,x,y,r,a,b,an,1,1,0,z,m,ty,ATT,rn()};return np++;}
#define Q_ .80f
static void build(){
  for(int h=0;h<2;h++){
#define MY(y) (h?2*CY-(y):(y))
    for(int l=0;l<3;l++)for(int i=-2;i<30;i++)add(i*10.6f+(l%2)*5.3f+ru(-1,1),MY(S0+1.6f+l*3.1f),3.0f,6.2f,1.8f,ru(-.05,.05),FLAKE,T_FL,6);
    for(F y=S0+12.4f;y<166;y+=7.1f*Q_){int l=(int)((y-S0)/(7.1f*Q_));for(F x=-6;x<WW+8;x+=8.6f*Q_){F X=x+(l%2)*4.3f*Q_+ru(-.6,.6);if(y>base(X+h*40)-2)continue;add(X,MY(y+ru(-.5,.5)),4.2f*Q_,4.7f*Q_,3.9f*Q_,0,EPI,T_EPI,5);}}
    for(F y=144;y<VT-12;y+=6.4f*Q_){int l=(int)(y/(6.4f*Q_));for(F x=-6;x<WW+8;x+=8.f*Q_){F X=x+(l%2)*4*Q_+ru(-1,1),Y=y+ru(-.8,.8);if(Y<base(X+h*40)+2.6f||fabsf(Y-NVT)<4.6f)continue;int c=rn()<.34f;add(X,MY(Y),3.9f*Q_,c?6.4f:4.4f*Q_,c?1.9f:3.8f*Q_,ru(-.5,.5),c?COLL:DERM,T_DERM,c?4.4f:4.f);}}
    for(F x=-6;x<WW+8;x+=4.4f)add(x,MY(NVT+1.2f*sinf(x*.07f)),2.6f,3.4f,2.5f,0,FAT,T_NERVE,4.9f);
    for(int s=-1;s<=1;s+=2)for(F x=-6;x<WW+8;x+=7.6f)add(x,MY(VT+s*10.f),2.8f,4.4f,2.2f,0,WALL,T_WALL,4.6f);
    for(int l=0;l<3+h;l++)for(F x=-16;x<WW+20;x+=12.6f)add(x+(l%2)*6.3f,MY(197.4f+l*3.7f-h*2.4f),2.7f,7.8f,1.95f,0,TEND,T_TEN,4.5f);
  }
  for(F y=215;y<296.4f;y+=6.24f){int l=(int)((y-215)/6.24f+.5f);for(F x=-8;x<WW+10;x+=7.1f){F X=x+(l%2)*3.55f+ru(-.4,.4),Y=y+ru(-.3,.3);int m=fabsf(Y-CY)<24+3*sinf(X*.09f);add(X,Y,3.5f,m?3.75f:4.f,m?3.6f:3.45f,ru(-.4,.4),m?(rn()<.22f?FAT:MARR):BONE,m?T_MAR:T_BONE,m?3.7f:4.2f);}}
  nt=np;
}
static int fr; static F BRK=0,SWL=0,PK[6]={0};
static const int TS[6]={252,260,268,276,284,292}; static const F SY_[3]={174,143,116}; static const F SB_[3]={186,154,122};
static F jaw(F f,int k){F t,hit=213,deep=249; if(f<T_HIT)t=-30+(hit+30)*powf(sg(f,T_IN-4,T_HIT),1.5f);else if(f<T_SNAP){F u=sg(f,T_HIT,T_SNAP);t=hit+6*u*u+1.3f*u*sinf(f*2.3f);}else if(f<T_OUT)t=deep-30*expf(-(f-T_SNAP)*.9f)+2.6f*sinf((f-T_SNAP)*.5f)*expf(-(f-T_SNAP)*.02f);else t=deep-330*powf(sg(f,T_OUT,T_OUT+16),1.7f);return k?2*CY-t:t;}
#define BL 120.f
static F bw(F d){d=cl(d/BL,0,1);return 1.4f+74*powf(d,1.22f);}
static F gap_(F y){F h=ph_(y);return h>211?0:bw(249-h)*.60f+7;}
static void fld(F rx,F ry,F*dx,F*dy){F s=cl((138-rx)/138,0,1.2f);*dx=rx<138?BRK*(5-9*(ry-CY)/70):0;*dy=rx<138?BRK*(9+26*s):0;F e=(ry-CY)/145;*dy+=SWL*11*e*expf(-powf((rx-135)/110,2));
  F h=ph_(ry);if(h<212){int o=ry<CY?0:3;F P;if(h>=SY_[0])P=PK[o];else if(h>=SY_[1])P=PK[o+1]+(PK[o]-PK[o+1])*(h-SY_[1])/(SY_[0]-SY_[1]);else P=PK[o+2]+(PK[o+1]-PK[o+2])*cl((h-SY_[2])/(SY_[1]-SY_[2]),0,1);if(P>0){F hh=gap_(ry),a=fabsf(rx-135),g=rx<135?1:-1;F q=a>hh?P*hh*(150-a)/(150-hh):P*a;*dx+=g*mx(0,q);*dy+=(ry<CY?-1:1)*P*3.5f*expf(-a*a/900);}}}
static int grid[80][110][16],gn[80][110];
static void collide(){memset(gn,0,sizeof gn);for(int i=0;i<np;i++)if(p[i].st){int gx=(int)((p[i].x+60)/6),gy=(int)((p[i].y+130)/6);if(gx<1||gy<1||gx>78||gy>108)continue;int*n=&gn[gx][gy];if(*n<16)grid[gx][gy][(*n)++]=i;}
  static F fx[MP],fy[MP];static u8 calm[MP];for(int i=0;i<np;i++)if(p[i].st==ATT){fld(p[i].rx,p[i].ry,fx+i,fy+i);calm[i]=fabsf(p[i].x-p[i].rx-fx[i])+fabsf(p[i].y-p[i].ry-fy[i])<.7f;}else calm[i]=0;int close=PK[0]+PK[1]+PK[2]+PK[3]+PK[4]+PK[5]>.01f;
  for(int gx=1;gx<79;gx++)for(int gy=1;gy<109;gy++)for(int a=0;a<gn[gx][gy];a++){int i=grid[gx][gy][a];P*A=p+i;for(int X=-1;X<=1;X++)for(int Y=-1;Y<=1;Y++){int hx=gx+X,hy=gy+Y;if(hx<0||hy<0||hx>79||hy>109)continue;for(int b=0;b<gn[hx][hy];b++){int j=grid[hx][hy][b];if(j<=i)continue;P*B=p+j;int both=A->st==ATT&&B->st==ATT;if(both&&(close||(calm[i]&&calm[j])))continue;F dx=B->x-A->x,dy=B->y-A->y,d2=dx*dx+dy*dy,R=(A->r*A->sc+B->r*B->sc)*.95f;if(both)R=mn(R*.93f,.93f*hypotf(A->rx-B->rx,A->ry-B->ry));if(d2>R*R||d2<1e-6)continue;F d=sqrtf(d2),q=(R-d)/d*.5f;F wa=A->st==ATT?(isbone(A->ty)?.12f:.35f):1,wb=B->st==ATT?(isbone(B->ty)?.12f:.35f):1,s=2/(wa+wb);A->x-=dx*q*wa*s*.8f;A->y-=dy*q*wa*s*.8f;B->x+=dx*q*wb*s*.8f;B->y+=dy*q*wb*s*.8f;}}}
}
static int freeP(){static int k=0;for(int c=0;c<MP;c++){int i=nt+(k++)%(MP-nt);if(i>=np){np=i+1;p[i].st=OFF;return i;}if(p[i].st==OFF)return i;}return -1;}
static void spawn(F x,F y,F vx,F vy,int ty,int m){int i=freeP();if(i<0)return;P*q=p+i;F r=ty==T_BL?1.95f:m==BONE?ru(1.4,3.0):1.4f;*q=(P){x,y,x-vx/4,y-vy/4,x,y,r,r*(m==BONE?1.7f:1.12f),r*(m==BONE?.7f:.92f),ru(0,3),1,1,fr,4.8f+rn()*.8f,m,ty,LOO,rn()};}
static struct{F x,y,r;int on;}mc[7];
static struct{F x,y,a,s,w;int m;}ck[26]; // big pieces that fly at the lens
static F drops[22][5];
static void regrow(int bone){F D=0;static F dd[MP];for(int i=0;i<nt;i++)if(p[i].st!=ATT&&isbone(p[i].ty)==bone){F b=1e9;for(int j=0;j<nt;j++)if(p[j].st==ATT&&isbone(p[j].ty)==bone){F d=hypotf(p[j].rx-p[i].rx,(p[j].ry-p[i].ry)*(bone?1.3f:2.2f));b=mn(b,d);}dd[i]=b;D=mx(D,b);}
  for(int i=0;i<nt;i++)if(p[i].st!=ATT&&isbone(p[i].ty)==bone){P*q=p+i;q->st=OFF;F u=dd[i]/D;q->t0=bone?T_CAL+2+26*powf(cl(dd[i]/22,0,1),.8f)+ru(-2,2):T_SOFT+1+22*powf(u,.8f)+(170-ph_(q->ry))*.05f+ru(-2,2)+(q->ty<=T_EPI?2:0);}
  fprintf(stderr,"regrow %d D=%.1f\n",bone,D);}
static int SUBS(int f){return (f>=T_SNAP&&f<T_SNAP+13)?2:5;}
static void step(int f,int s_){
  fr=f;int SUB=SUBS(f);F fs=f+(F)s_/SUB; SWL=ez(sg(fs,86,170))*(1-ez(sg(fs,T_SOFT,T_SOFT+34)));
  F rel=1-ez(sg(fs,T_SOFT+7,T_SOFT+34));for(int k=0;k<6;k++)PK[k]=eo(sg(fs,TS[k]+5,TS[k]+11))*rel;
  for(int s=s_;s==s_;s++){F ff=f+(F)s/SUB; F tp[2]={jaw(ff,0),jaw(ff,1)},dv=tp[0]-jaw(ff-1.f/5,0);
    BRK=(ff<T_SNAP?0:eo(sg(ff,T_SNAP,T_SNAP+9)))*(ff<T_OUT?.95f:.95f+.05f*eo(sg(ff,T_OUT,T_OUT+10)))*(1-ez(sg(ff,T_PIN+2,T_PIN+20)));
    int in=ff<T_OUT+16;
    for(int i=0;i<np;i++){P*q=p+i;if(!q->st)continue;F vx=q->x-q->ox,vy=q->y-q->oy;q->ox=q->x;q->oy=q->y;
      if(q->st==ATT){F dx,dy;fld(q->rx,q->ry,&dx,&dy);F k=isbone(q->ty)?.16f:f>T_PIN?.14f:.055f;q->x+=vx*.80f+(q->rx+dx-q->x)*k;q->y+=vy*.80f+(q->ry+dy-q->y)*k;}
      else{F dr=(q->y<S0-2||q->y>S1+3)?.996f:.93f;vx=cl(vx,-3.2f,3.2f);vy=cl(vy,-3.2f,3.2f);q->x+=vx*dr;q->y+=vy*dr+.020f;if(q->x<-40||q->x>WW+40||q->y>HH+60)q->st=OFF;}}
    if(in)for(int k=0;k<2;k++)for(int i=0;i<np;i++){P*q=p+i;if(!q->st)continue;F d=k?q->y-tp[1]:tp[0]-q->y;d+=q->r*.8f;if(d<=0||d>BL+14)continue;if(isbone(q->ty)&&ff<T_SNAP&&q->st==ATT)continue;F hw=bw(d)+q->r*.85f,dx=q->x-135;if(fabsf(dx)<hw){F sd=dx>=0?1:-1;if(fabsf(dx)<.5f)sd=(i&1)?1:-1;q->x+=sd*(hw-fabsf(dx))*.42f;if(dv>.8f&&d<22){q->y+=(k?-1:1)*dv*.55f;if(rn()<.10f&&!isbone(q->ty))q->st=LOO;}if(dv<-2&&rn()<.04f&&q->st==ATT&&!isbone(q->ty)){q->st=LOO;q->oy=q->y+(k?-1:1)*ru(1,2.6f);}}}
    // the skin dents before it gives
    if(ff<T_HIT&&dv>.8f)for(int i=0;i<nt;i++){P*q=p+i;if(q->st!=ATT||isbone(q->ty))continue;F a=fabsf(q->x-135),e=q->ry<CY?q->y-tp[0]:tp[1]-q->y;if(e>-6&&e<52&&a<70)q->y+=(q->ry<CY?1:-1)*dv*.40f*expf(-a*a/900)*(1-cl(e/52,0,1));}
    if(in)for(int i=0;i<np;i++){P*q=p+i;if(q->st==LOO){F g0=tp[0]-BL,g1=tp[1]+BL;if(q->y<g0+2&&q->y>g0-70&&fabsf(q->x-135)<112){q->x+=q->x<135?-1.7f:1.7f;q->oy=q->y;}if(q->y>g1-2&&q->y<g1+60&&fabsf(q->x-135)<100){q->x+=q->x<135?-1.7f:1.7f;}}}
    collide();
    if(f<T_PIN)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT&&!isbone(q->ty)){F dx,dy;fld(q->rx,q->ry,&dx,&dy);if(hypotf(q->x-q->rx-dx,q->y-q->ry-dy)>34&&rn()<.05f)q->st=LOO;}}
  }
  if(s_<SUB-1)return;
  if(f>=T_IN+3&&f<=T_HIT+2)for(int k=0;k<2;k++)for(int n=0;n<34;n++)spawn(135+ru(-26,26),k?S1+5:S0-6,ru(-3.6,3.6),k?ru(1,5):ru(-11,-3),rn()<.8f?T_BL:T_DEB,rn()<.8f?RBC:DEBRIS);
  if(f>=T_IN+3&&f<=T_HIT+1)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT&&q->ty<=T_EPI&&fabsf(q->rx-135)<30&&rn()<.10f){q->st=LOO;q->ox=q->x-ru(-1.5,1.5);q->oy=q->y+(q->ry<CY?1:-1)*ru(.6,1.9);}}
  if(f>T_HIT&&f<T_OUT)for(int k=0;k<2;k++){F pu=mx(0,sinf(f*.55f));for(int n=0;n<(int)(4*pu+rn());n++)spawn(135+(rn()<.5?-1:1)*ru(58,76),k?S1+5:S0-6,ru(-2.6,2.6),k?ru(.5,3):-ru(2,8)*pu,T_BL,RBC);}
  if(f>T_HIT+4&&f<T_SNAP&&f%2==0)for(int k=0;k<2;k++)spawn(135+ru(-7,7),k?300:210,ru(-2.4,2.4),k?ru(0,2):ru(-3,-1),T_DEB,BONE);
  if(f==T_SNAP){for(int i=0;i<nt;i++){P*q=p+i;F ax=fabsf(q->rx-136-5*sinf(q->ry*.35f)-3*sinf(q->ry*.9f));if(q->st==ATT&&isbone(q->ty)&&ax<11+6*q->s){q->st=LOO;q->ox=q->x-ru(-2.6,2.6);q->oy=q->y-ru(-2.6,2.6);}
      F d=q->ry<CY?249-q->ry:q->ry-261;if(q->st==ATT&&!isbone(q->ty)&&fabsf(q->rx-135)<bw(d)*.60f)q->st=LOO;}
    for(int n=0;n<150;n++){F a=ru(0,6.283f);spawn(135+ru(-10,10),CY+ru(-36,36),cosf(a)*ru(2,12),sinf(a)*ru(2,12),T_DEB,BONE);}
    for(int n=0;n<110;n++)spawn(135+ru(-70,70),rn()<.5?S0-8:S1+6,ru(-7,7),rn()<.5?ru(-14,-4):ru(1,7),rn()<.5?T_BL:T_DEB,rn()<.5?RBC:BONE);
    for(int n=0;n<170;n++)spawn(135+ru(-12,12),CY+ru(-22,22),ru(-7,7),ru(-7,7),T_BL,rn()<.7f?RBC:MARR);
    for(int n=0;n<26;n++){F a=n*.2417f*6.283f+ru(-.2,.2);ck[n].x=cosf(a);ck[n].y=sinf(a);ck[n].a=ru(0,6);ck[n].s=ru(.6,1.5);ck[n].w=ru(-.5,.5);ck[n].m=rn()<.72f;}
    for(int n=0;n<22;n++){drops[n][0]=ru(14,WW-14);drops[n][1]=ru(20,HH-90);drops[n][2]=4+13*powf(rn(),2.2f);drops[n][3]=ru(1,7);drops[n][4]=rn();}}
  if(f>=T_OUT+2&&f<176){F pr=(1-.62f*sg(f,T_OUT+2,172))*(.70f+.30f*sinf((f-T_OUT)*.62f));for(int n=0;n<(int)(24*pr);n++)spawn(135+ru(-15,15),S0-4-ru(0,14),(ru(-1,1)+ru(-1,1))*1.9f,-ru(3,8)*pr,T_BL,RBC);for(int n=0;n<9;n++)spawn(135+ru(-16,16),ru(150,350),ru(-1.5,1.5),ru(-2,2),T_BL,rn()<.88f?RBC:MARR);}
  if(f>T_OUT&&f<T_PIN)for(int i=0;i<nt;i++){P*q=p+i;if(q->st!=ATT)continue;F d=ph_(q->ry);F lim=gap_(q->ry)-7+(5+17*ez(sg(f,T_OUT,T_SHOW)))*(.6f+.7f*hs(i,3));if(!isbone(q->ty)&&fabsf(q->rx-135)<lim)q->hp=mx(.12f,q->hp-.02f*(.5f+hs(i,5)));if(q->hp<.2f&&rn()<.012f&&fabsf(q->rx-135)<gap_(q->ry)){q->st=OFF;for(int n=0;n<3;n++)spawn(q->x+ru(-3,3),q->y+ru(-3,3),ru(-1,1),ru(-1,1),T_DEB,DEBRIS);}}
  for(int i=nt;i<np;i++){P*q=p+i;if(q->st!=LOO)continue;F age=f-q->t0;if((q->y<S0-4||q->y>S1+2)&&age>40&&rn()<.05f)q->sc-=.2f;if(q->ty==T_BL&&age>70&&f>170&&rn()<.012f)q->m=BLOODD;if(q->ty==T_DEB&&age>80&&rn()<.008f)q->sc-=.25f;if(f>T_PIN+6&&rn()<.10f)q->sc-=.34f;if(f>T_PIN+26)q->sc-=.25f;if(q->sc<.3f)q->st=OFF;}
  if(f>T_SNAP+30)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==LOO){if(rn()<.012f)q->hp-=.3f;if(q->hp<.35f&&rn()<.04f)q->sc-=.25f;if(f>T_PIN&&rn()<.10f)q->sc-=.3f;if(q->sc<.3f||f>=T_CAL)q->st=OFF;}}
  if(f==T_CAL)regrow(1); if(f==T_SOFT)regrow(0);
  if(f>T_PIN&&f<T_SOFT)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT&&q->hp<1){if(fabsf(q->rx-135)<gap_(q->ry)){if(f>T_PIN+14&&rn()<.10f)q->st=OFF;}else q->hp=mn(1,q->hp+.012f);}}
  if(f>=T_CAL)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==OFF&&q->t0>0&&f>=q->t0){F dx,dy;fld(q->rx,q->ry,&dx,&dy);q->st=ATT;q->hp=1;q->x=q->ox=q->rx+dx;q->y=q->oy=q->ry+dy;q->sc=.05f;}if(q->st==ATT&&q->t0>0){F b=(f-q->t0)/7.f;q->sc=b>=1?1:mx(.05f,(1+3.4f*powf(b-1,3)+2.4f*powf(b-1,2)));}}
  for(int k=0;k<7;k++){F a=T_SHOW+k*2;if(f<a||f>T_PIN+34){mc[k].on=0;continue;}if(!mc[k].on){mc[k].on=1;mc[k].x=k%2?WW+24:-24;mc[k].y=k<4?150+k*14:300+(k-4)*22;mc[k].r=12;}F bd=1e9,gx=0,gy=0;for(int i=0;i<np;i++)if(p[i].st==LOO&&p[i].y>S0-14&&p[i].y<S1+8){F d=hypotf(p[i].x-mc[k].x,p[i].y-mc[k].y);if(d<mc[k].r+3){p[i].st=OFF;continue;}d+=hs(i,k)*60+((p[i].y<CY)!=(k<4)?200:0);if(d<bd){bd=d;gx=p[i].x-mc[k].x;gy=p[i].y-mc[k].y;}}F d=hypotf(gx,gy)+.1f;mc[k].x+=gx/d*5.4f;mc[k].y+=gy/d*4.4f+.5f*sinf(f*.2f+k);mc[k].y=k<4?cl(mc[k].y,104,204):cl(mc[k].y,308,404);}
}
static int cF=0,cS=0;
static void upto(F t){while(cF+(F)cS/SUBS(cF)<=t+1e-4f||(t>=T_SNAP&&cF<=T_SNAP)){step(cF,cS);if(++cS>=SUBS(cF)){cS=0;cF++;}}}
static F shx,shy;
static void beak(F tip,int k,F f){ // horn. k 0: the long curved hook from above; 1: the broad, chipped lower edge
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F d=k?y-tip:tip-y;if(d<0||d>BL+(k?9:19))continue;F t=mn(d/BL,1),cen,w,zb_=d>BL-26?58:14;
    if(!k){cen=135+6*t*t-7*sinf(t*3.1f);w=bw(d)*(.90f-.03f*(((int)(d*.13f+.4f))%2)*(d>18))*(d>BL?1-.0009f*(d-BL)*(d-BL):1);}
    else{cen=135-10*t;w=bw(d)*1.10f+3.2f*(1-expf(-d*.5f));F n=fmodf(x+400,23)/23;F chip=6.5f*fabsf(n-.5f)*sg(fabsf(x-135),6,20);if(d<fabsf(x-135)*.95f-2+chip)continue;}
    F dx=x-cen;if(fabsf(dx)>w)continue;if(d>BL+(k?9:19)-(k?.0012f:.0022f)*dx*dx)continue;F u=dx/w,s=(k?.62f:.74f)-.34f*u-.10f*fabsf(u)+.16f*cl(1-d/34,0,1)-.0010f*d;
    if(!k&&fabsf(dx+.20f*w)<1.4f+.02f*d)s+=.20f;F g=fmodf(d+(k?-5:7)*u*u+3*sinf(dx*.13f+k),k?26:34);if(g<1.3f&&d>18)s-=.09f;if(fabsf(u)>.93f)s-=.2f;if(hs((int)x,(int)y+77)<.03f)s-=.14f;if(d<9&&hs((int)(x/2),(int)(y/2))<.5f){px(i,j,zb_,.42f,RBC,34000+k,0);continue;}px(i,j,zb_,s,BEAK,34000+k,0);}
}
static F ZE=0;
static void star_eye(F x,F y,F r,int id,F look){ell(x,y,r*1.42f,r*1.22f,0,ZE+30,HIDD,id,-.05f,0);ell(x,y,r,r*.92f,0,ZE+34,EYE,id+1,-.02f,0);for(int k=0;k<11;k++){F a=k*.5712f;ell(x+cosf(a)*r*.62f,y+sinf(a)*r*.56f,r*.34f,r*.075f,a,ZE+37,HIDD,id+1,-.1f,1);}ell(x+look,y,r*.27f,r*.30f,0,ZE+40,HIDD,id+2,-.5f,1);ell(x-r*.36f,y-r*.40f,r*.15f,r*.13f,0,ZE+42,STAR,id+3,.6f,1);}

static void lens(F f){ // blood on the glass, runs down
  F sx=cx,sy=cy,sc_=cs,r0=cro;cx=135;cy=240;cs=SB;roll(0);F t=f-T_SNAP;for(int n=0;n<22;n++){F a=t-drops[n][3]*.6f;if(a<0)continue;F g=eo(cl(a/2.5f,0,1)),R=drops[n][2]*g*(1-ez(sg(t,20,32)));if(R<.7f)continue;F run=mx(0,a-5)*(.5f+1.5f*drops[n][4])*(R>7?1:.3f);F x=drops[n][0],y=drops[n][1];F T[10][3];for(int j=0;j<10;j++){F u=j/9.f;T[j][0]=x+1.4f*sinf(u*5+n);T[j][1]=y+run*u;T[j][2]=R*(.42f+.10f*u);}if(run>2)tube(10,T,RBC,39000+n,900,-.30f,0);for(int j=0;j<7;j++){F a_=j*.9f+n,d_=R*(.25f+.75f*hs(n*7+j,59)),r_=R*(j?.30f+.35f*hs(n*7+j,60):.86f);if(!j)d_=0;ell(x+cosf(a_)*d_,y+sinf(a_)*d_,r_,r_*.94f,0,905,RBC,39000+n,-.24f,0);}}
  cx=sx;cy=sy;cs=sc_;roll(r0);}
static void needle(F X,F Y,F R,F th0,int id){F c[16][3];for(int j=0;j<16;j++){F a=th0+j*.092f;c[j][0]=X+cosf(a)*R;c[j][1]=Y+sinf(a)*R*.80f;c[j][2]=j<2?.5f+j*.7f:2.3f-.05f*j;}tube(16,c,STEEL,id,26,.16f,0);ell(c[8][0]-.8f,c[8][1]-.8f,2.,.8f,th0+2.2f,60,STAR,id,.5f,1);}
static F zg_(F x){return fabsf(fmodf(x+4000,2)-1);}
static void shard(int n,F X,F Y,F A,F L,F B,F z,int id){ // a hard splinter of the bone's wall: flat facets, torn ends, the marrow groove inside
  F c=cosf(A),s=sinf(A),R=hypotf(L,B)+1;int x0=(int)((X-R-cx)*cs+W/2),x1=(int)((X+R-cx)*cs+W/2),y0=(int)((Y-R-cy)*cs+H/2),y1=(int)((Y+R-cy)*cs+H/2);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  F q1=hs(n,151),q2=hs(n,152),q3=hs(n,153),q4=hs(n,154),jd=mn(.42f,.62f*B/L);int open=n%2==0&&n<40;F ld=-(s*LX*-1+c*LY)*1.f; // light across the piece
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=(i+.5f-W/2)/cs+cx-X,dy=(j+.5f-H/2)/cs+cy-Y,u=(dx*c+dy*s)/L,v=(-dx*s+dy*c)/B;if(fabsf(u)>1||fabsf(v)>1)continue;
    F top=1-(.30f+.25f*q1)*cl((u-(.1f+.4f*q2))/.7f,0,1)-.22f*q3*(u<-.35f),bot=-1+(.35f+.4f*q4)*cl((-u-(.2f*q1))/.8f,0,1)+.20f*q2*(u>.45f);if(v>top||v<bot)continue;
    F e1=1-jd*(1.1f*zg_(v*1.7f+q1*2)+.55f*zg_(v*4.1f+q3*2))-.22f*q2*(v+1)*.5f,e0=-1+jd*(1.1f*zg_(v*1.9f+q4*2)+.5f*zg_(v*4.7f+q2*2))+.22f*q3*(1-v)*.5f;if(u>e1||u<e0)continue;
    F ed=mn(e1-u,u-e0)*L,w=(v-bot)/(top-bot)*2-1;int m=BONE;F sh_=w<-.38f?.70f+.24f*ld:w<.30f?.90f:.70f-.24f*ld;sh_=cl(sh_,.42f,.97f);if(fmodf(fabsf(v*B*1.3f+.5f*sinf(u*5+n)),2.6f)<.35f&&B*cs>9)sh_-=.07f;
    if(open&&fabsf(w+.06f)<.40f){m=MARR;sh_=.36f+.34f*(w+.46f)+.10f*(hs((int)(u*L*.6f)+n*31,(int)(v*B*.6f))-.5f);if(fabsf(w+.06f)>.32f){m=BONE;sh_=w<0?.34f:1.f;}}
    if(ed<.9f+.05f*B){m=RBC;sh_=.52f;}
    px(i,j,z,sh_,m,id,0);}
}
static void inside(F f){
  clr();roll(0);F u=sg(f,T_HIT,T_SNAP);F kz=u*u*(f<T_SNAP?1:1-eo(sg(f,T_SNAP,T_SNAP+5)));F z=1.04f+.95f*kz;if(f>=T_SNAP&&f<T_OUT)z+=.55f*ez(sg(f,T_SNAP+17,T_SNAP+29));F CU=f<38.5f?ez(sg(f,17,25)):0;z+=(1.0f+.012f*(f-17))*CU;if(f>=T_SHOW)z=1.08f+.42f*ez(sg(f,T_PIN,T_PIN+12))*(1-ez(sg(f,T_PIN+36,T_PIN+46)));
  F stz=0,sty=0;if(f>=TS[0]-4&&f<T_SOFT+4){F a=ez(sg(f,TS[0]-4,TS[0]+2))*(1-ez(sg(f,TS[5]+8,T_SOFT+4)));F k=ez(sg(f,TS[2]+6,TS[3]+2));z+=.52f*a;sty=a*(-92+184*k);}
  F q=f>=T_IN+4?1.1f*expf(-mx(0,f-T_IN-4)*.17f)*(f<T_HIT+30):0;q=mx(q,.22f*u*u*(f<T_SNAP));q=mx(q,f>=T_SNAP?2.2f*expf(-(f-T_SNAP)*.10f):0);q=mx(q,(f>=T_PIN+6&&f<T_PIN+32)?.18f:0);for(int k=0;k<6;k++)q=mx(q,f>=TS[k]+6?.28f*expf(-(f-TS[k]-6)*.5f):0);if(f>=T_SHOW+60&&f<TS[0])q=0;
  shx=9*q*sinf(f*2.7f);shy=11*q*cosf(f*3.4f);cs=z*SB;cx=135+shx;cy=244+11*kz+shy+sty-22*CU;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,a,b,c,d;fld(x,S0,&a,&b);fld(x,S1,&c,&d);if(y>S0+1+b&&y<S1-1+d){F n=.5f+.5f*sinf(x*.13f+3*sinf(y*.05f))*sinf(y*.17f+2*sinf(x*.07f));px(i,j,-50,.08f+.32f*n+(((int)(x/3)*7+(int)(y/3)*13)%11==0?.12f:0),BACK,-1,1);}else{static const u8 A[6][3]={{4,10,18},{6,18,26},{8,28,36},{12,40,44},{20,56,54},{34,78,66}};F t=y<CY?cl((y+10)/130,0,1):cl((HH+20-y)/90,0,1);F ray=.9f*powf(mx(0,sinf(x*.045f+y*.016f+f*.012f)),6)*(y<CY);F e=t*4.0f+ray+(BY[j&3][i&3]/16.f-.5f)*.9f;memcpy(bg[j][i],A[(int)cl(e,0,5)],3);}}
  static F ph=0;int hurt=f>=T_HIT-2&&f<T_SOFT;F pulse=.55f+.45f*mx(0,sinf(f*.42f));ph+=(hurt?1.3f:2.6f)*pulse;
  for(int k=0;k<2;k++){F vy=k?VB:VT;F hol=gap_(vy)-3;for(int i=0;i<140;i++){F lane=hs(i,1+k*9)*2-1,x=fmodf(hs(i,2+k*9)*330+ph*(.8f+.4f*hs(i,3)),330)-30,dx,dy;if(hurt&&fabsf(x-135)<hol)continue;fld(x,vy,&dx,&dy);ell(x+dx,vy+lane*6+dy,2.6f,2.1f,i,3.+.4f*(1-fabsf(lane)),RBC,20000+k*200+i,0,0);}
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;if(fabsf(y-vy)>44)continue;F dx,dy;fld(x,vy,&dx,&dy);if(fabsf(y-vy-dy)<9&&!(hurt&&fabsf(x-dx-135)<hol))px(i,j,1,.22f,BLOODD,-2,1);}}
  for(int i=0;i<np;i++){P*q=p+i;if(!q->st)continue;int m=q->m;F b=0,a=q->a*q->sc,bb=q->b*q->sc;if(i<nt){if(q->hp<.72f&&!isbone(q->ty))m=q->hp<.40f?DEBRIS:PURP;if(q->t0>0&&isbone(q->ty)){if(f-q->t0<30+22*q->s)m=CARTI;}else if(q->t0>0&&f-q->t0<13)m=NEWC;b=(q->s-.5f)*.12f;}F an=q->an;if(q->st==LOO)an+=(q->x+q->y)*.06f*(q->s>.5?1:-1);
    if(f>=T_HIT-6&&f<T_OUT&&!isbone(q->ty)){F d=mn(fabsf(q->x-135-bw(249-ph_(q->y))),fabsf(135-q->x-bw(249-ph_(q->y))));b-=.20f*expf(-d*d/90);} // shade next to the horn
    ell(q->x,q->y,a,bb,an,q->z,m,i+1,b,0);
    if(i<nt&&(q->ty==T_EPI||(q->ty==T_DERM&&q->m==DERM))&&q->sc>.7f){ell(q->x+.3f,q->y+.2f,1.25f,1.2f,0,q->z+1.3f,EPI,i+1,-.42f,1);}
    if(i<nt&&q->ty==T_BONE&&q->sc>.7f)ell(q->x,q->y,1.1f,.8f,0,q->z+1.3f,m,i+1,-.34f,1);
    if(i<nt&&m==CARTI&&q->sc>.7f)ell(q->x,q->y,1.5f,1.3f,0,q->z+1.4f,m,i+1,-.30f,1);
    if(i>=nt&&q->ty==T_BL&&q->sc>.7f&&m==RBC)ell(q->x+.2f,q->y+.2f,.8f,.6f,0,q->z+.7f,m,i+1,-.35f,1);}
  // pain: light runs along both nerves
  if(f>=T_HIT-4&&f<T_OUT)for(int k=0;k<2;k++)for(int n=0;n<9;n++){F sp=5+7*u,off=n*46.f/(1+u);F X=138+fmodf(f*sp+off*1.f+k*17,150),dx,dy;if(f<T_SNAP&&n>2+6*u)continue;F Y=k?2*CY-NVT:NVT;fld(X,Y,&dx,&dy);ell(X+dx,Y+dy+1.2f*sinf(X*.07f),6.5f,3.f,0,22,EYE,38000+n+k*20,.30f,1);ell(X+dx+1,Y+dy+1.2f*sinf(X*.07f),2.6f,1.6f,0,24,STAR,38000+n+k*20,.5f,1);}
  // cracks
  if(f>T_HIT+3&&f<T_SNAP)for(int k=0;k<14;k++){F s0=T_HIT+4+40*sqrtf(k/14.f);F g=cl((f-s0)/6.f,0,1);if(g<=0)continue;int up_=k%2;F x=135,y=up_?296:214,dir=up_?-1:1,sl=(k/2-3)*.50f;F t[16][3];int n=0;for(int j=0;j<1+(int)(12*g);j++){t[n][0]=x;t[n][1]=y;t[n][2]=(1.7f*(1-j/15.f)+.35f)*(1+.5f*u);n++;F st=4.6f+3*hs(k,j);x+=(sl+((j&1)?.75f:-.75f)*(.6f+.5f*hs(k,j+40)))*st*.62f;y+=dir*st*.70f;}if(n>1)tube(n,t,BLAK,36000+k,9,-.4f,0);if(g<1)for(int z_=0;z_<4;z_++){F a=hs(k*7+z_,f)*6.283f;ell(t[n-1][0]+cosf(a)*3.5f,t[n-1][1]+sinf(a)*3.5f,1.3f,.8f,a,14,STAR,36100+k,.4f,1);}}
  // steel pin
  if(f>=T_PIN+4&&f<T_END-6){F v=ez(sg(f,T_PIN+4,T_PIN+32)),o=ez(sg(f,T_END-24,T_END-10));F x1=-30+306*v-340*o,x0=x1-350;F t[2][3]={{x0,CY,8.8f},{x1-20,CY,8.8f}};tube(2,t,STEEL,37000,7.2f,.06f,0);F c[8][3];for(int j=0;j<8;j++){c[j][0]=x1-20+j*3.1f;c[j][1]=CY;c[j][2]=8.8f*(1-j/7.5f)+.3f;}tube(8,c,STEEL,37000,7.2f,.1f,0);int sp=v<1||o>0;for(int j=0;j<46;j++){F X=x1-21-j*11+(sp?fmodf(f*4.1f,11):0);if(X<x0+6||X>x1-16)continue;ell(X,CY,1.3f,8.3f,.5f,15.8f,STEEL,37000,-.34f,1);}
    F gx=fmodf(f*9.f,420)-60;if(v>=1&&gx<x1)ell(gx,CY-4.2f,17,1.9f,0,18.5f,STAR,37000,.4f,1);
    if(v>0&&v<1)for(int k=0;k<46;k++){F a=(hs(k,f)-.5f)*2.6f+3.14159f,R=6+52*powf(hs(k,f+50),1.6f);ell(x1-6+cosf(a)*R,CY+sinf(a)*R*.9f,3.f*(1-R/64)+.5f,1.f,a,20,k%3?STAR:BONE,37100+k,.3f,1);}}
  // sutures: deep, middle, skin; upper wound first
  for(int k=0;k<6;k++){F t=f-TS[k];if(t<-3||f>T_END-4)continue;int lo=k>2;F h=SY_[k%3],y=lo?2*CY-h:h,g=gap_(y),dx,dy;F R=(g+15)*(1-PK[k])+ (k%3==2?13:10)*PK[k];if(f>=T_SOFT)R=k%3==2?13:10;F dir=lo?-1:1;
    F yy=y+dir*(k%3==2?6:2);if(t<8){F th=3.45f-1.62f*2.f*ez(cl((t+3)/9.f,0,1));if(lo){F c[16][3];for(int j=0;j<16;j++){F a=-(th+j*.092f);c[j][0]=135+cosf(a)*R;c[j][1]=yy+sinf(a)*R*.80f;c[j][2]=j<2?.5f+j*.7f:2.3f-.05f*j;}tube(16,c,STEEL,38200+k,26,.16f,0);ell(c[8][0],c[8][1]-1,2,.8f,0,60,STAR,38200+k,.5f,1);}else needle(135,yy,R,th,38200+k);}
    F prog=ez(cl((t+1)/8.f,0,1)),pop_=f>=T_END-20+k?(f-(T_END-20+k)):0;if(pop_>9)continue;F pk=f>=T_SOFT?1:PK[k],hw=19.f,by=lo?2*CY-SB_[k%3]:SB_[k%3],th_=2.05f*(1-pop_/9.5f),oy=dir*pop_*pop_*-.9f;int N=26;F c[26][3];
    for(int j=0;j<N;j++){F w=j/(N-1.f),a=3.35f-3.55f*prog*w;if(lo)a=-a;F ax=135+cosf(a)*R,ay=yy+sinf(a)*R*.80f;c[j][0]=ax+(135-hw+2*hw*w-ax)*pk;c[j][1]=ay+(by-ay)*pk+oy;c[j][2]=th_;}
    if(prog>.05f)tube(N,c,CARTI,38300+k,19,-.02f,0);
    if(k%3>0&&t>=0){F pb=lo?2*CY-SB_[k%3-1]:SB_[k%3-1];F l[2][3]={{135+hw,pb+oy,th_*.92f},{c[0][0],c[0][1],th_*.92f}};tube(2,l,CARTI,38340+k,18.2f,-.10f,0);F xg=eo(sg(t,7,11));if(xg>.05f){F m[2][3]={{135-hw,pb+oy,th_*.92f},{135-hw+2*hw*xg,pb+(by-pb)*xg+oy,th_*.92f}};tube(2,m,CARTI,38350+k,17.8f,-.18f,0);}}
    if(t>=5)for(int e=-1;e<=1;e+=2)ell(135+e*(hw+1.2f),by+oy,3.4f,2.9f,0,17.4f,BLAK,38360+k*2+(e>0),-.3f,0);
    if(k%3==2&&t>=8){F kx=135+hw,ky=by-dir*2+oy;ell(kx,ky,4.6f,3.7f,0,21,CARTI,38320+k,.08f,0);for(int e=-1;e<=1;e+=2){F v[2][3]={{kx,ky,1.7f},{kx+e*9,ky-dir*10+pop_,1.1f}};tube(2,v,CARTI,38320+k,20,.05f,0);}}
    if(t>=6&&t<13){F b=(t-6)/7.f;for(int e=0;e<7;e++){F a=e*.897f;ell(135+cosf(a)*(4+22*eo(b)),y+sinf(a)*(3+15*eo(b)),1.8f*(1-b)+.3f,1.8f*(1-b)+.3f,0,62,STAR,38400+e,.5f,1);}}}
  for(int k=0;k<7;k++)if(mc[k].on){F r=mc[k].r*(1-ez(sg(f,T_PIN+20,T_PIN+34)));for(int j=0;j<7;j++){F a=j*.8976f+f*.03f,R=r*.62f;ell(mc[k].x+cosf(a)*R,mc[k].y+sinf(a)*R*.86f,r*(.50f+.09f*sinf(f*.21f+j*2)),r*.46f,a,15,MACRO,33000+k,0,0);}ell(mc[k].x,mc[k].y,r*.80f,r*.70f,0,15.4f,MACRO,33000+k,.03f,0);ell(mc[k].x+2,mc[k].y+1,r*.40f,r*.30f,.5f,20,ANTI,33100+k,-.30f,0);}
  // jaws
  if(f<T_OUT+16){F t0=jaw(f+.5f,0),t1=jaw(f+.5f,1);beak(t0,0,f);beak(t1,1,f);F hy=t0-BL+4,ly=t1+BL-4;
    // his face from the front: skull, snout with nostrils, brow ridge that runs into the snout, eyes deep in their sockets
    ell(135,hy-72,122,76,0,8,HIDE,34050,-.04f,0);for(int q=-1;q<=1;q+=2)ell(135+q*84,hy-24,44,32,q*-.35f,14,HIDE,34051+(q>0),-.05f,0);
    {F t[40][3],n[4][3]={{135,hy-150,46},{135,hy-100,36},{135,hy-60,31},{135,hy-34,33}};spl(4,n,40,t);tube(40,t,HIDE,34053,24,.03f,0);ell(135,hy-34,33,24,0,24,HIDE,34053,.03f,0);}
    // horn: a broad cream plate over the lip, running back to the corners of the mouth
    {F t[60][3],n[7][3]={{26,hy-28,2.5f},{48,hy-14,6},{80,hy-3,11},{135,hy-2,15},{190,hy-3,11},{222,hy-14,6},{244,hy-28,2.5f}};spl(7,n,60,t);tube(60,t,BEAK,34000,44,.04f,0);}
    for(int q=-1;q<=1;q+=2){F X=135+q*55,Y=hy-62,lk=1.5f*sinf(f*.3f);
      ell(135+q*9,hy-37,3.6f,2.7f,q*.5f,52,HIDD,34390+q,-.6f,0);
      ell(X,Y,25,22,q*-.2f,46,HIDD,34300+q*40,-.02f,0);ZE=20;star_eye(X,Y+1,17,34301+q*40,lk-q*2.5f);ZE=0;
      F t[30][3],n[4][3]={{135+q*16,hy-54,7},{135+q*38,hy-68,10},{135+q*66,hy-82,11},{135+q*98,hy-90,7}};spl(4,n,30,t);tube(30,t,HIDE,34380+q,76,.08f,0);
      F t2[24][3],n2[4][3]={{135+q*30,hy-52,2},{135+q*44,hy-43,4.5f},{135+q*64,hy-43,4.5f},{135+q*80,hy-56,2}};spl(4,n2,24,t2);tube(24,t2,HIDE,34384+q,70,.02f,0);}
    for(int k=0;k<60;k++){F a=hs(k,11)*6.283f,r=sqrtf(hs(k,12)),X=135+cosf(a)*r*112,Y=hy-66+sinf(a)*r*58;if(hypotf(fabsf(X-135)-55,Y-hy+66)<36||fabsf(X-135)<34||Y>hy-24)continue;F R=3.2f+4.6f*hs(k,13);ell(X,Y,R*1.15f,R,a,40+hs(k,14)*4,hs(k,15)<.3f?HIDD:HIDE,34100+k,.02f,0);}
    for(int k=0;k<3;k++)for(int q=-1;q<=1;q+=2){F c[6][3];for(int j=0;j<6;j++){c[j][0]=135+q*(104+k*3+j*3.4f);c[j][1]=hy-30+k*13+j*2.2f;c[j][2]=5.5f-j*.95f;}tube(6,c,HIDE,34400+k*2+(q>0),22,0,0);}
    // lower jaw: the same horn along its edge
    ell(135,ly+46,114,48,0,10,HIDE,34500,-.08f,0);{F t[60][3],n[5][3]={{34,ly+16,3},{80,ly+5,10},{135,ly+3,14},{190,ly+5,10},{236,ly+16,3}};spl(5,n,60,t);tube(60,t,BEAK,34001,40,.0f,0);}
    for(int k=0;k<26;k++){F X=135+(hs(k,21)-.5f)*170,Y=ly+28+hs(k,22)*42,R=3+4.5f*hs(k,23);ell(X,Y,R*1.2f,R,0,36,hs(k,24)<.3f?HIDD:HIDE,34530+k,-.04f,0);}
  }

  // pieces of bone fly at the lens
  if(f>=T_SNAP&&f<T_SNAP+27){F t=f-T_SNAP,e=t<13?t*.40f:5.2f+(t-13);for(int n=0;n<17;n++){F d=9+e*(4.5f+15*hs(n,61))+e*e*(.40f+.6f*hs(n,62)),sc=(1.5f+.34f*e+.022f*e*e)*(.65f+.75f*hs(n,54));F an_=n*.2417f*6.283f;shard(n,135+cosf(an_)*d*.86f,CY+sinf(an_)*d*1.25f,hs(n,53)*6.283f+(hs(n,52)-.5f)*.8f*e,(8.5f+4.5f*hs(n,55))*sc,(3.3f+1.7f*hs(n,56))*sc,200+n*4,36500+n);}
    for(int n=0;n<26;n++){F d=5+e*(7+22*hs(n,63)),a_=hs(n,64)*6.283f;F sc=(.8f+.22f*e)*(.6f+hs(n,65));shard(40+n,135+cosf(a_)*d*.86f,CY+sinf(a_)*d*1.2f,hs(n,66)*6.3f+e*(hs(n,67)-.5f),3.4f*sc,1.5f*sc,190,36560+n);}}
  if(f>=T_SNAP&&f<T_OUT)lens(f);
  if(f>=T_END-9){F b=(f-T_END+9)/9.f;for(int s=0;s<2;s++)for(int k=0;k<10;k++){F a=k*.628f+b,R=5+34*eo(b);ell(135+cosf(a)*R,(s?S1+1:S0-1)+sinf(a)*R,2.3f*(1-b)+.5f,2.3f*(1-b)+.5f,0,60,STAR,35000+k,.6f,1);}}
}
// ================================================================ outside
static F nz2(F x,F y){return .5f*sinf(x*.13f+2.1f*sinf(y*.071f))+.32f*sinf(y*.17f+1.7f*sinf(x*.11f)+1.3f)+.26f*sinf((x+y)*.29f+sinf(x*.31f))+.2f*sinf((x-y)*.37f);}
static struct{F x,y,vx,vy;int on;}dr[520];
static void swamp(F g,F par,F ng){ // sky through trees, water with light on it
  static const u8 S[7][3]={{14,40,52},{22,64,66},{44,96,78},{92,134,86},{160,172,92},{222,206,112},{252,232,150}},N[7][3]={{4,8,20},{6,12,30},{10,20,42},{16,32,54},{24,44,64},{34,58,72},{46,72,82}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F zz=SB*(1+(cs/SB-1)*par),x=(i+.5f-W/2)/zz+135+(cx-135)*par,y=(j+.5f-H/2)/zz+240+(cy-240)*par;F t=cl((y+20)/300,0,1)*6.4f+(BY[j&3][i&3]/16.f-.5f)*.9f+.8f*expf(-powf((x-190)/60,2))*(1-ng)+.75f*powf(mx(0,sinf((x*.75f+y*.42f)*.055f+g*.01f)),5)*(1-ng)*(y<300);int k=(int)cl(t,0,6);for(int c=0;c<3;c++)bg[j][i][c]=(u8)(S[k][c]+(N[k][c]-S[k][c])*ng);
    if(ng>.4f&&hs(i,j+900)<.004f*(ng-.3f)&&y<200)for(int c=0;c<3;c++)bg[j][i][c]=220;F md=hypotf(x-206,y-(280-190*ez(ng)));if(ng>.3f&&md<14&&hypotf(x-213,y-4-(280-190*ez(ng)))>11)for(int c=0;c<3;c++)bg[j][i][c]=((const u8[]){244,240,214})[c];
    // trunks with hanging moss
    for(int c=0;c<6;c++){F X=18+c*50+14*hs(c,1),w=5+8*hs(c,2)+mx(0,y-240)*.16f;if(fabsf(x-X-4*sinf(y*.02f+c))<w&&y<330)px(i,j,-60+c,.30f+.14f*((x-X)/w<-.3f)-.10f*((x-X)/w>.4f)+.06f*(((int)(y*.5f+4*sinf(x)))%5==0),REED,-10-c,1);F m=24+44*hs((int)(x/2)+c*90,4)*(.6f+.4f*sinf(x*.06f+c));if(fabsf(x-X)<30&&y<m+8*sinf(g*.05f+x*.2f)&&y>-40)px(i,j,-58,.26f+.10f*(hs((int)x,7)>.6f),LEAF,-20,1);}
    F wl=300+1.2f*sinf(x*.09f+g*.13f);if(y>wl){F d=(y-wl)/180;F r=sinf(y*(1.05f-.55f*d)+1.1f*sinf(x*.05f+y*.11f+g*.05f)+g*.08f)*(.72f+.28f*sinf(x*.07f-y*.31f+g*.04f));static const u8 Wt[5][3]={{8,34,38},{12,52,50},{22,78,64},{58,122,80},{150,184,108}};F e=2.3f-2.2f*d+1.1f*(r>.72f)+1.3f*(r>.9f)*expf(-powf((x-190)/70,2))+(BY[j&3][i&3]/16.f-.5f)*.8f;int kk=(int)cl(e,0,4);for(int c=0;c<3;c++)bg[j][i][c]=(u8)(Wt[kk][c]*(1-.55f*ng));if(mt[j][i]&&zb[j][i]<-50)mt[j][i]=0,zb[j][i]=-1e9;}}
}
#define RT(u_,v_,an_,X,Y) F X=hx0+(u_)*cosf(an_)-(v_)*sinf(an_),Y=hy0+(u_)*sinf(an_)+(v_)*cosf(an_)
static F EYC=-1; // >=0: close-up while he bites, time 0..32
static void outside(F f){
  static F lf=0;F DT=cl(f-lf,0,1);lf=f;clr();int e=f>=EX_;F g=e?f-NO:f;F hit=(!e&&f>=16)?(f<20?(f-16)*.35f:f-18.6f):-1;F q=hit>=0?1.2f*expf(-hit*.16f):0;shx=8*q*sinf(f*2.9f);shy=8*q*cosf(f*3.3f);F tz=.10f*ez(sg(g,0,15))*(!e)+.10f*0,zm=e?0:eo(sg(f,16,23))*.62f+.38f*ez(sg(f,24,46));cs=(1.24f+tz+.95f*zm)*SB;cx=128+(164-128)*zm+shx;cy=226+(228-226)*zm+shy;if(e){F k=ez(sg(f,466,475))*(1-ez(sg(f,491,503)));cs*=1+.62f*k;cx+=-8*k;cy+=-10*k;}if(EYC>=0){F a=1.6f*sinf(f*5.1f)*(.25f+EYC/32);cs=(2.34f+.010f*EYC)*SB;cx=138+a*.35f;cy=222+a*.3f;}F rl=-.44f+(hit>=0?.10f*sinf(hit*.75f)*expf(-hit*.03f):0);roll(0);
  {F a=cx,b=cy;cx=135+(a-128)*.4f;cy=226+(b-226);swamp(g,.5f,0);cx=a;cy=b;}
  for(int k=0;k<7;k++){F X=20+k*42+20*hs(k,31),Y=330+110*hs(k,32);ell(X,Y,17+9*hs(k,33),4.5f+2*hs(k,33),0,-20+Y*.01f,LEAF,60+k,.04f,0);if(k%3==0){for(int j=0;j<7;j++){F a=j*.9f;ell(X+cosf(a)*4,Y-5+sinf(a)*2.2f-2,4,2.2f,a,-12,GUM,70+k,.1f,0);}}}
  roll(rl);
  F br=1.3f*sinf(g*6.283f/48.f),th=hit>=0?5*sinf(hit*.75f)*expf(-hit*.035f):0; // breathing, then the head thrashes
  F op=e?1:f<16?1+.10f*ez(sg(f,11,15)):1-eo(sg(f,15.4f,17.f));op=hit>=0?mx(.17f,op):op;F hx0=62+th*.7f,hy0=252+br+th*.4f;F up=-.46f*op+.02f*th*.2f,lo=.40f*op+.02f*th*.2f;
  // shell and neck
  {F s[5][3]={{-70,300,64},{-40,276,70},{-8,268,64},{24,282,48},{44,300,30}};F t[80][3];for(int i=0;i<5;i++)s[i][1]+=br;spl(5,s,80,t);tube(80,t,SHELL,80,2,0,0);for(int k=0;k<9;k++){F u=k/8.f;F X=-44+u*84,Y=206+u*u*58+br;F c[7][3];for(int j=0;j<7;j++){c[j][0]=X-j*2.4f;c[j][1]=Y+10-j*5.6f*(1-.4f*u);c[j][2]=(14-j*2.f)*(1-.40f*u);}tube(7,c,SHELL,81+k,30-k,.05f,0);}for(int k=0;k<26;k++)ell(-20+hs(k,41)*70,270+hs(k,42)*60+br,3+3*hs(k,43),2+2*hs(k,43),0,50,k%3?SHELL:LEAF,100+k,-.05f,0);
    F n[4][3]={{8,300,40},{30,286+br,44},{hx0-12,hy0+8,45},{hx0+14,hy0+2,43}};spl(4,n,60,t);tube(60,t,HIDE,130,52,-.04f,0);}
  // mouth lining
  {RT(38,-4,up*.5f,X,Y);ell(X,Y,40,30*(.35f+.65f*op),0,55,MOUTH,140,-.24f,0);RT(20,4,0,X2,Y2);ell(X2,Y2,34,26*(.4f+.6f*op),0,56,MOUTH,140,-.34f,0);}
  // lower jaw
  {F t[60][3];F k[5][3]={{-14,14,28},{18,16,24},{52,15,17},{84,10,11},{104,3,6}};F w[5][3];for(int i=0;i<5;i++){RT(k[i][0],k[i][1],lo,X,Y);w[i][0]=X;w[i][1]=Y;w[i][2]=k[i][2];}spl(5,w,60,t);tube(60,t,HIDE,150,60,-.07f,0);ell(t[0][0],t[0][1],28,28,0,60,HIDE,150,-.07f,0);
    F b[5][3]={{24,0,8},{52,-2,9},{82,-4,8},{102,-8,5.5f},{110,-17,1.2f}};for(int i=0;i<5;i++){RT(b[i][0],b[i][1],lo,X,Y);w[i][0]=X;w[i][1]=Y;w[i][2]=b[i][2];}spl(5,w,60,t);tube(60,t,BEAK,151,68,-.02f,0);for(int k2=0;k2<12;k2++){RT(4+hs(k2,51)*76,14+hs(k2,52)*14,lo,X,Y);F R=2.4f+3*hs(k2,53);ell(X,Y,R*1.2f,R,0,86,k2%3?HIDE:HIDD,152+k2,0,0);}
    // tongue and its worm
    if(op>.3f){F c[6][3]={{26,0,10},{46,-1,9},{62,-3,6}};for(int i=0;i<3;i++){RT(c[i][0],c[i][1],lo,X,Y);w[i][0]=X;w[i][1]=Y;w[i][2]=c[i][2];}spl(3,w,30,t);tube(30,t,MOUTH,170,70,.02f,0);RT(62,-5,lo,X0,Y0);F wt[40][3];for(int s=-1;s<=1;s+=2){for(int j=0;j<40;j++){F u=j/39.f;F bo=e?0:expf(-powf((f-5.5f)/2.4f,2))+expf(-powf((f-14.f)/2.f,2));F wv=(sinf(g*6.283f/16.f-u*5+s)*7+bo*9*sinf(f*2.4f+u*6))*u;wt[j][0]=X0+(s>0?30:-22)*u+wv*.4f;wt[j][1]=Y0-20*sinf(u*2.3f)*(s>0?1:.8f)+wv*.8f;wt[j][2]=4.4f*(1-.45f*u)+.5f*(((int)(u*16))%2);}tube(40,wt,WORM,172+s,78,-.10f,0);}}}
  // the finger: comes in from the right
  F off=e?92*(1-ez(sg(f,EX_+16,NO-6)))+3*sinf(g*.4f)*(f<NO-8):0;F poke=e?6*(1-ez(sg(f,NO-10,NO))):f<16?-11*mx(expf(-powf((f-4.5f)/2.4f,2)),expf(-powf((f-13.f)/3.2f,2))):-9;F jx=hit>=0?th*1.0f:0;
  {F cr=hit>=0?eo(sg(hit,0,3)):0;F k[6][3]={{330,176,27},{286,190,24.5f},{246,204,21.5f},{214,215,20},{184,226,17.5f},{158,236,13}};F t[260][3];for(int i=0;i<6;i++){k[i][0]+=off+poke+jx*(.3f+.12f*i);k[i][1]+=.10f*jx-off*.30f+(i>3?cr*(i-3)*5.f:0);}spl(6,k,260,t);tube(260,t,SKIN,180,74,.02f,0);F tx=k[5][0],ty=k[5][1];ell(tx-1,ty+.5f,12.6f,12.4f,0,74.2f,SKIN,180,.02f,0);
    // nail, folds at the joints
    F na=-.36f+cr*.2f;ell(tx+5,ty-8.2f,9.5f,5.2f,na,84,NEWC,181,.16f,0);ell(tx+12,ty-9.6f,4.6f,4.8f,na,83.6f,SKIN,182,.10f,0);
    for(int jn=0;jn<2;jn++){int c0=jn?92:176;for(int s=0;s<=1;s++){int c1=c0+s*7;F dx=t[c1+1][0]-t[c1-1][0],dy=t[c1+1][1]-t[c1-1][1],L=hypotf(dx,dy);F r=t[c1][2];F w[12][3];for(int j=0;j<12;j++){F u=-.95f+j*.085f;w[j][0]=t[c1][0]-dy/L*r*(-u)*-1+dx/L*2.2f*(1-u*u)*s;w[j][1]=t[c1][1]+dx/L*r*u+dy/L*2.f*(1-u*u)*s;w[j][2]=.7f;}tube(9,w,SKIN,180,86,-.16f,0);}}
    // neighbours of the finger at the edge
    ell(312+off+poke,214-off*.3f,34,25,-.3f,70,SKIN,184,-.03f,0);ell(306+off+poke,246-off*.3f,30,23,-.3f,68,SKIN,185,-.07f,0);
    if(EYC>=0)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==180||idb[j][i]==182){F X_=(i+.5f-W/2)/cs,Y_=(j+.5f-H/2)/cs,x=cx+X_*cC+Y_*cSn,y=cy-X_*cSn+Y_*cC,d=hypotf(x-170,(y-232)*.8f)-nz2(x,y)*7+(BY[j&3][i&3]/16.f-.5f)*6,R=22+1.1f*EYC;if(d<R*.45f)mt[j][i]=PURP,sh[j][i]+=.12f;else if(d<R)mt[j][i]=INFL,sh[j][i]+=.03f;}
    if(e){F o=0;if(o>0)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==180){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,d=hypotf((x-k[4][0]-8)*.8f,y-k[4][1])-nz2(x,y)*6+(BY[j&3][i&3]/16.f-.5f)*6,R=30*o;if(R>3){if(d<R*.45f){mt[j][i]=PURP;sh[j][i]+=.14f;}else if(d<R)mt[j][i]=YELG,sh[j][i]+=.05f;}}
      F so=0;if(so>.02f)for(int j=0;j<5;j++)ell(k[4][0]+8+j*1.6f,k[4][1]-14+j*6.5f,2.4f*so,3.f*so,.3f,90,NEWC,187,.05f,0);if(f>EX_+34&&f<EX_+54){F b=(f-EX_-34)/20.f;for(int s=0;s<6;s++){F a=s*1.047f+b;ell(k[4][0]+8+cosf(a)*(4+18*eo(b)),k[4][1]+sinf(a)*(4+18*eo(b)),1.9f*(1-b)+.4f,1.9f*(1-b)+.4f,0,150,STAR,195+s,.6f,1);}}}}
  // upper jaw, in front of the finger
  {F t[60][3],w[6][3];F k[5][3]={{-18,-16,34},{16,-20,31},{50,-18,25},{82,-13,17},{104,-6,10}};for(int i=0;i<5;i++){RT(k[i][0],k[i][1],up,X,Y);w[i][0]=X;w[i][1]=Y;w[i][2]=k[i][2];}spl(5,w,60,t);tube(60,t,HIDE,160,88,.02f,0);ell(t[0][0],t[0][1],34,34,0,88,HIDE,160,.02f,0);
    F b[6][3]={{22,1,9},{50,1,11},{80,0,11},{102,-2,9.5f},{114,8,5.5f},{113,21,1.1f}};for(int i=0;i<6;i++){RT(b[i][0],b[i][1],up,X,Y);w[i][0]=X;w[i][1]=Y;w[i][2]=b[i][2];}spl(6,w,60,t);tube(60,t,BEAK,161,100,.03f,0);
    for(int k2=0;k2<30;k2++){F u=-30+hs(k2,61)*118,v=-34+hs(k2,62)*30+u*.10f;if(hypotf(u-47,v+27)<21)continue;RT(u,v,up,X,Y);F R=2.4f+3.4f*hs(k2,63);ell(X,Y,R*1.2f,R,up,122,k2%3?HIDE:HIDD,200+k2,.02f,0);}
    RT(47,-27,up,ex,ey);ZE=124;F WK=e?ez(sg(f,478,480.5f))*(1-ez(sg(f,488,491))):0;if(WK>.5f){ell(ex,ey,16.3f,14.2f,0,ZE+30,HIDE,240,.02f,0);F c[14][3];for(int j=0;j<14;j++){F v=-1+j*2/13.f;F al=-rl-.10f,h=6-10*(1-v*v);c[j][0]=ex+v*11.5f*cosf(al)-h*sinf(al);c[j][1]=ey+v*11.5f*sinf(al)+h*cosf(al);c[j][2]=2.3f-.8f*fabsf(v);}tube(14,c,HIDD,242,ZE+44,-.5f,0);}else{F wd=e?0:ez(sg(f,10,15))*(f<16)+(hit>=0?.6f:0);F lk_=e?-4.2f*ez(sg(f,468,472))*(1-ez(sg(f,496,501))):EYC<0?0:-4.6f*ez(sg(EYC,9,13));star_eye(ex,ey,11.5f*(1+.10f*wd),240,1.6f+1.6f*wd+lk_);ell(ex+2+wd+lk_,ey,3.1f+2.4f*wd,3.4f+2.2f*wd,0,ZE+41,HIDD,242,-.5f,1);}ZE=0;{RT(43,-42,up,X,Y);{F fw=WK>.5f?-.26f:EYC>=0?.16f+.34f*ez(sg(EYC,17,22)):hit>=0?.16f:e?.60f*expf(-powf((f-EX_-27)/2.6f,2))+.14f*ez(sg(f,EX_+40,EX_+60)):.10f*ez(sg(f,9,15));ell(X,Y+(fw)*22,19,5.4f,up+.42f+fw,172,HIDE,246,.05f,0);}}if(e&&f>479&&f<492){F g=(f-479)/13,R=15*sinf(g*3.1416f);RT(62,-50,up,X,Y);for(int j=0;j<2;j++)ell(X,Y,R,R*.14f,j*1.5708f-rl,900,STAR,248,.6f,1);ell(X,Y,R*.3f,R*.3f,0,901,STAR,248,.6f,1);}
    {RT(100,-14,up,X,Y);ell(X,Y,2.2f,1.7f,0,130,HIDD,247,-.6f,0);}
    for(int k2=0;k2<4;k2++){RT(-26+k2*9,18+k2*5,.1f,X,Y);F c[6][3];for(int j=0;j<6;j++){c[j][0]=X+j*.8f;c[j][1]=Y+j*2.6f;c[j][2]=3.2f-j*.5f;}tube(6,c,HIDE,250+k2,104,-.02f,0);}}
  // water in front of the turtle
  F bX,bY;{F X=170-cx,Y_=236-cy;bX=cx+X*cC-Y_*cSn;bY=cy+X*cSn+Y_*cC;}roll(0);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F sp_=hit>=0?5*expf(-hit*.08f):0;F wl=322+1.6f*sinf(x*.11f+g*.16f)+(2.2f+sp_)*expf(-powf((x-70)/50,2))*sinf(g*.3f+x*.2f);if(y>wl&&mt[j][i]&&((idb[j][i]>=80&&idb[j][i]<180)||(idb[j][i]>=200&&idb[j][i]<260))){if(y<wl+2.2f){sh[j][i]=.9f;mt[j][i]=ANTI;idb[j][i]=-30;em[j][i]=1;}else{mt[j][i]=0;static const u8 Q[3][3]={{10,44,44},{16,62,54},{40,100,72}};int kk=sinf(y*.5f+2*sinf(x*.05f+g*.05f)+g*.06f)>.80f?1:0;memcpy(bg[j][i],Q[kk],3);}}}
  if(f==0)memset(dr,0,sizeof dr);
  if(hit>=0){for(int i=0;i<150;i++){F a=hs(i,81)*3.4f-3.3f,sp=3+9*hs(i,82),t0=hs(i,83)*9,t=hit-t0;if(t<0)continue;F X=62+60*(hs(i,84)-.3f)+cosf(a)*sp*t,Y_=322+sinf(a)*sp*t+.26f*t*t;if(Y_>330&&t>3)continue;F R=1.f+2.4f*powf(hs(i,85),2);ell(X,Y_,R*1.15f,R,a,168,CARTI,900+i,.05f,0);}}
  if(hit>=0){F bx=bX,by=bY;if(hit<26)for(int n=0;n<(int)((hit<6?46:12)*DT+.5f);n++)for(int i=0;i<520;i++)if(!dr[i].on){dr[i].on=1;dr[i].x=bx+ru(-10,12)+th*.7f;dr[i].y=by+ru(-14,10);F a=ru(-3.1,.4),sp=ru(1.5,hit<6?13:6);dr[i].vx=cosf(a)*sp*.9f;dr[i].vy=sinf(a)*sp-.5f;break;}
    for(int i=0;i<520;i++)if(dr[i].on){dr[i].vy+=.34f*DT;dr[i].x+=dr[i].vx*DT;dr[i].y+=dr[i].vy*DT;if(dr[i].y>640)dr[i].on=0;{F R=1.6f+3.2f*powf(hs(i,8),3),v_=hypotf(dr[i].vx,dr[i].vy);ell(dr[i].x,dr[i].y,R*(1+.10f*v_),R,atan2f(dr[i].vy,dr[i].vx),170,RBC,300+i,.08f,0);}}
    for(int k=0;k<7;k++){if(EYC>=0)continue;F L=mx(0,hit-2)*(2.7f-.27f*k);F t[14][3];for(int j=0;j<14;j++){F u=j/13.f;t[j][0]=bx-12+k*5.2f+th*.8f+2.*sinf(u*5+k);t[j][1]=by+4-k*.9f+L*u;t[j][2]=2.5f-.16f*k+(j>11?.7f:0);}if(L>1)tube(14,t,RBC,270+k,k%2?96:140,.05f,0);}}
}

static int HCL=0;
static void hang(F t){
  clr();roll(0);F fall=t>=50?t-50:0,en=ez(sg(t,0,6)),w=.42f+.006f*t,sw=sinf(t*w)*(t<50?1:expf(-fall*.2f));F hx=135+21*sw*en,hy=126+16*fabsf(cosf(t*w))*en-14*en-(fall>0?46*eo(fall/9):0);F ph_a=-.44f*sinf(t*w-1.05f)*en;F ST0=en*(10+26*ez(sg(t,6,44))+5*fabsf(sw)),STF=ST0*(fall>0?1-eo(cl(fall/3,0,1)):1);hy+=STF;
  cs=1.06f*SB;cx=135+10*sw;cy=240+5*cosf(t*w*2);if(HCL){F k=sg(t,34,50);cs=(2.0f+.35f*k)*SB;cx=135+17*sw+1.2f*sinf(t*9)*k;cy=hy+4+1.2f*cosf(t*11)*k;}{F a=cx,b=cy;cx=135+40*sw;cy=196;swamp(t+60,.7f,0);cx=a;cy=b;}
  // hand: one straight finger, the rest of the fist cut by the frame
  {F bend=fall>0?14:0;F k[5][3]={{hx+34,-60,30},{hx+26,-6,27},{hx+13,48,23},{hx+4,hy-34,20},{hx-bend,hy+8,14.5f}};F T_[260][3];spl(5,k,260,T_);tube(260,T_,SKIN,60,60,.02f,0);ell(k[4][0],k[4][1],14.3f,13.6f,0,60.2f,SKIN,60,0,0);
    ell(hx+66,-2,34,44,.2f,50,SKIN,57,-.04f,0);ell(hx+94,8,30,42,.25f,46,SKIN,56,-.08f,0);ell(hx-12,-22,30,40,-.35f,52,SKIN,55,-.05f,0);
    for(int n=0;n<2;n++)for(int s=0;s<2;s++){int c0=(n?168:96)+s*8;F w_[10][3];for(int j=0;j<10;j++){F v=-.72f+j*.16f;w_[j][0]=T_[c0][0]+v*T_[c0][2];w_[j][1]=T_[c0][1]+2.2f*(1-v*v);w_[j][2]=.8f;}tube(10,w_,SKIN,60,90,-.20f,0);}
    for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F d=y-(hy-30)+nz2(x,y)*12+(BY[j&3][i&3]/16.f-.5f)*7;if(d>16)mt[j][i]=RBC,sh[j][i]-=.10f;else if(d>0)mt[j][i]=INFL;else if(d>-20&&t>30&&fall<=0)mt[j][i]=PURP,sh[j][i]+=.12f;}}
  // turtle seen from above, hanging by its beak
  F A=ph_a+(fall>0?.045f*fall:0),ox=hx,oy=hy+(ST0-STF)+(fall>0?1.05f*fall*fall+46*eo(fall/9)*.9f:0),st=1+.05f*fabsf(sw);
#define TT(u_,v_,X,Y) F X=ox+(u_)*cosf(A)*.94f-(v_)*sinf(A)*.94f*st,Y=oy+(u_)*sinf(A)*.94f+(v_)*cosf(A)*.94f*st
  {F tl[14][3];for(int j=0;j<14;j++){F v=j/13.f;TT(26*sinf(t*.9f-v*3)*v,262+v*104,X,Y);tl[j][0]=X;tl[j][1]=Y;tl[j][2]=13*(1-v)+1.5f;}tube(14,tl,HIDE,400,20,-.04f,0);for(int j=1;j<12;j++)ell(tl[j][0],tl[j][1],tl[j][2]*.42f,tl[j][2]*.5f,A,40,HIDD,401+j,.10f,0);}
  for(int s=-1;s<=1;s+=2)for(int r=0;r<2;r++){F ph=t*(.95f+.1f*r)+(s>0?0:3.1f)+r*1.5f,a1=(r?.55f:-.35f)+.55f*sinf(ph),a2=a1+(r?.5f:-.5f)+.6f*sinf(ph-.9f);F u0=s*(r?46:52),v0=r?226:128,u1=u0+s*40*cosf(a1),v1=v0+40*sinf(a1),u2=u1+s*34*cosf(a2),v2=v1+34*sinf(a2);TT(u0,v0,x0,y0);TT(u1,v1,x1,y1);TT(u2,v2,x2,y2);F k[3][3]={{x0,y0,21},{x1,y1,17},{x2,y2,13}},T_[50][3];spl(3,k,50,T_);tube(50,T_,HIDE,420+r*2+(s>0),24,-.03f,0);ell(x2,y2,13.5f,13,0,24,HIDE,420+r*2+(s>0),-.03f,0);for(int n=0;n<9;n++){int q=6+n*5;ell(T_[q][0]+5*(hs(n,r+s+3)-.5f)*2,T_[q][1]+7*(hs(n,r+s+9)-.5f)*2,3.4f,2.8f,A,48,n%3?HIDE:HIDD,440+n+r*20+(s>0)*10,.03f,0);}
      F dx=x2-x1,dy=y2-y1,L=hypotf(dx,dy)+.1f;dx/=L;dy/=L;for(int c=-2;c<=2;c++){F q[5][3];for(int j=0;j<5;j++){F v=j/4.f;q[j][0]=x2+dx*(9+13*v)-dy*c*(4.4f+1.6f*v);q[j][1]=y2+dy*(9+13*v)+dx*c*(4.4f+1.6f*v);q[j][2]=2.5f*(1-v)+.4f;}tube(5,q,BEAK,480+c+2+r*6+(s>0)*12,30,.10f,0);}}
  {F nk[5][3];for(int j=0;j<5;j++){TT(0,50+j*17,X,Y);nk[j][0]=X;nk[j][1]=Y;nk[j][2]=22+j*1.5f;}F T_[60][3];spl(5,nk,60,T_);tube(60,T_,HIDE,500,34,-.05f,0);for(int n=0;n<6;n++){F q[12][3];for(int j=0;j<12;j++){F v=-1+j*2/11.f;TT(v*21,64+n*9+4*(1-v*v),X,Y);q[j][0]=X;q[j][1]=Y;q[j][2]=1.2f;}tube(12,q,HIDD,501,46,.02f,0);}}
  // shell: rim, plates, three rows of spikes
  {TT(0,186,X,Y);ell(X,Y,80,88*st,A,44,SHELL,520,-.06f,0);for(int n=0;n<26;n++){F a=n*.2417f;TT(cosf(a)*78,186+sinf(a)*86,x,y);ell(x,y,11.5f,8.5f,A+a+1.57f,46,n%2?SHELL:HIDD,521+n,.08f,0);}TT(0,184,X3,Y3);ell(X3,Y3,70,78*st,A,60,SHELL,560,.03f,0);
    for(int r=0;r<5;r++)for(int c=-1;c<=1;c++){F u=c*(37-abs(r-2)*3.2f),v=124+r*30.5f+(c?5:0),R=(c?15:18)*(1-.07f*abs(r-2));for(int j=0;j<7;j++){F z_=j/6.f;TT(u*(1+.05f*z_),v+7*z_,x,y);ell(x,y,R*(1-z_*.82f),R*1.12f*(1-z_*.80f),A,84+j*7,j<1?HIDD:SHELL,570+r*3+c+1,-.05f+.11f*z_,0);}for(int s=-1;s<=1;s+=2){F q[2][3];TT(u,v,xa,ya);TT(u+s*R*1.05f,v+R*.95f,xb,yb);q[0][0]=xa;q[0][1]=ya;q[0][2]=1.2f;q[1][0]=xb;q[1][1]=yb;q[1][2]=.8f;tube(2,q,HIDD,570+r*3+c+1,100,-.1f,0);}}
    for(int n=0;n<22;n++){F a=hs(n,91)*6.283f,r=sqrtf(hs(n,92));TT(cosf(a)*r*62,184+sinf(a)*r*70,x,y);ell(x,y,3+3.5f*hs(n,93),2.2f+2*hs(n,93),A,136,LEAF,600+n,-.05f,0);}}
  // head from above
  {F jx=1.6f*sinf(t*2.7f);TT(jx,44,X,Y);ell(X,Y,37,31,A,150,HIDE,640,0,0);TT(jx,24,X2,Y2);ell(X2,Y2,25,25,A,152,HIDE,640,.03f,0);
    F bk_[6][3];for(int j=0;j<6;j++){F v=j/5.f;TT(jx*(1-v),16-24*v,x,y);bk_[j][0]=x;bk_[j][1]=y;bk_[j][2]=17.5f*powf(1-v,.62f)+1.6f;}tube(6,bk_,BEAK,641,170,.04f,0);for(int s=-1;s<=1;s+=2){F q[8][3];for(int j=0;j<8;j++){F v=j/7.f;TT(jx+s*(14+16*v),6+34*v,x,y);q[j][0]=x;q[j][1]=y;q[j][2]=4.6f-1.5f*v;}tube(8,q,BEAK,642+(s>0),172,-.04f,0);TT(jx+s*21,33,ex,ey);ZE=170;star_eye(ex,ey,8.6f,650+s*5+5,0);ZE=0;F sq_=HCL?ez(sg(t,39,43)):0;TT(jx+s*20,27+3.2f*sq_,lx,ly);ell(lx,ly,12.5f,4.8f+2.4f*sq_,A-s*.50f,220,HIDE,660+s,.06f,0);TT(jx+s*4,6,nx,ny);ell(nx,ny,1.6f,1.4f,0,230,HIDD,662,-.5f,0);}
    for(int n=0;n<24;n++){F a=hs(n,95)*6.283f,r=sqrtf(hs(n,96));F u=cosf(a)*r*31,v=50+sinf(a)*r*22;if(hypotf(fabsf(u)-21,v-32)<12)continue;TT(jx+u,v,x,y);ell(x,y,3+3*hs(n,97),2.6f+2.4f*hs(n,97),A,182,n%3?HIDE:HIDD,670+n,.02f,0);}}
  // blood and water thrown around
  for(int i=0;i<150;i++){F per=14+10*hs(i,21),t0=hs(i,22)*per,tt=t+per*4-t0,k=floorf(tt/per),a=tt-k*per;int bl=i%5<2;F born=t-a;if(born<0||(bl&&0))continue;F s0=sinf(born*w),A0=-.44f*sinf(born*w-1.05f);F bx=135+21*s0,by=bl?122:(180+200*hs(i,23));if(!bl){F v=by-122;bx-=v*sinf(A0);}if(fall>0&&!bl)continue;F dir=cosf(born*w)*(bl?5:8),vx=dir*(.5f+hs(i+(int)k*7,24))+(hs(i,25)-.5f)*3,vy=-2.5f*hs(i+(int)k*7,26)-1;F X=bx+vx*a,Y=by+vy*a+.24f*a*a;F R=(bl?1.7f:1.2f)+2.2f*powf(hs(i,27),3);F ang=atan2f(vy+.48f*a,vx);ell(X,Y,R*(1.2f+.08f*fabsf(vx)),R,ang,bl?260:20,bl?RBC:CARTI,700+i,.06f,0);}
  if(fall>0)for(int i=0;i<60;i++){F a=fall-hs(i,31)*4;if(a<0)continue;F X=135+21*sinf(50*w)+(hs(i,32)-.5f)*13*a,Y=126-3-(4+5*hs(i,33))*a+.42f*a*a;F R=1.6f+3*powf(hs(i,34),3);ell(X,Y,R*1.2f,R,a,262,RBC,900+i,.06f,0);}
}
static F LK[7][3];static F swk;
static void fat_(F y,F*xc,F*r){static F q[200][3];static F key=-9;if(key!=swk){key=swk;spl(7,LK,200,q);}int b=0;F bd=1e9;for(int i=0;i<200;i++){F d=fabsf(q[i][1]-y);if(d<bd){bd=d;b=i;}}*xc=q[b][0];*r=q[b][2];}
#define BY0 214.f
static int OKF=0;
static void swollen(F t){F wg=0;if(OKF){wg=t;t=0;}
  clr();F u=mn(1,t/64.f),sw=powf(ez(cl(u*1.08f,0,1)),1.2f),beat=fmodf(t,13.f),th=expf(-beat*.42f)*(.35f+.65f*sw),S=sw*(1+.035f*th)+.03f*th;swk=S+t*1e-4f+wg*.01f;F q=.30f*th*sw;shx=3*q*sinf(t*2.9f);shy=3*q*cosf(t*3.7f);cs=(1.30f-.13f*sw)*SB;roll(0);cx=132+shx;cy=207+shy;F ng=ez(sg(u,.10f,.95f));
  swamp(t+wg+200,.5f,ng);
  F wt=.5f*sinf(t*.5f)+1.4f*th*sw*sinf(t*2.6f);
  F A[7][3]={{152,470,54},{148,390,48},{144,322,43},{142,262,38},{134,206,35},{116,146,32},{100,104,25}},B[7][3]={{152,470,60},{149,390,58},{146,322,58},{146,262,62},{134,206,60},{106,146,52},{82,100,37}};
  for(int i=0;i<7;i++)for(int c=0;c<3;c++)LK[i][c]=A[i][c]+(B[i][c]-A[i][c])*S+(c==0?wt*(1-i*.05f)+(OKF?(20*sinf(wg*.3927f)*ez(sg(wg,2,9))*(1-ez(sg(wg,34,44)))+3*sinf(wg*.19f))*powf(i/6.f,1.5f):0):0);
  F Q[420][3];spl(7,LK,420,Q);
  ell(214+wt,452,50,62,.10f,-6,SKIN,58,-.06f,0);ell(92+wt,476,46,52,-.1f,-7,SKIN,57,-.08f,0);ell(246+wt,474,44,60,.1f,-9,SKIN,56,-.12f,0);
  tube(420,Q,SKIN,60,0,0,0);F tr=LK[6][2],tx=LK[6][0],ty=LK[6][1];ell(tx,ty,tr*.99f,tr*.96f,0,.2f,SKIN,60,0,0);
  F Rb=OKF?-90:5+205*powf(u,.80f);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]>=56&&idb[j][i]<=60){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,xc,r;fat_(y,&xc,&r);F a=asinf(cl((x-xc)/(r+.01f),-1,1));F dx=a*r*.55f,dy=(y-BY0)*.82f,n=nz2(x-xc,y);F d=hypotf(dx,dy)-n*(9+20*sw)+(BY[j&3][i&3]/16.f-.5f)*7;F sp=hs((int)(x/1.6f)+700,(int)(y/1.6f)+90);if(idb[j][i]<60)d+=60;
      F v=sh[j][i];if(d<Rb*.40f){mt[j][i]=BLAK;v+=.10f;}else if(d<Rb*.72f){mt[j][i]=PURP;v+=.03f+(n>.35f?.07f:0);}else if(d<Rb*1.02f)mt[j][i]=INFL;if(d>Rb*.45f&&d<Rb*1.15f&&sp<.085f)mt[j][i]=d<Rb*.75f?BLAK:PURP;
      if(sw>.2f&&idb[j][i]==60){F s2=powf(cl(1-fabsf((a+.62f)/.30f),0,1),2)*cl(1-fabsf(y-230)/150,0,1);v+=.34f*sw*s2;}v+=.07f*th*sw;sh[j][i]=v;}
  // knuckle folds, pulled flat as it swells
  for(int k=0;k<2;k++)for(int s=-1;s<=1;s++){F y=(k?356:276)+s*7,xc,r;fat_(y,&xc,&r);F c[16][3];for(int j=0;j<16;j++){F a=-.85f+j*.113f;c[j][0]=xc+sinf(a)*r;c[j][1]=y+s*3*cosf(a*1.6f)+2;c[j][2]=.95f*(1-.5f*S);}tube(16,c,sw>.35f?PURP:SKIN,60,30,-.34f,0);}
  // nail: pink, then blood collects under it
  {F nx=tx+4+3*S,ny=ty+2+3*S,k=1+.14f*S,ax=-.36f-.05f*S;int nm=sw>.62f?BLAK:sw>.25f?PURP:NEWC;F c[12][3],e_[12][3];for(int j=0;j<12;j++){F v=-1+j*2/11.f;F w=16.5f*k*powf(mx(.05f,1-powf(fabsf(v),v>0?3.2f:5.f)),.5f);F X=nx-v*17*k*ax*-1*-1,Y=ny+v*21*k;c[j][0]=X;c[j][1]=Y;c[j][2]=w;e_[j][0]=X;e_[j][1]=Y+.6f;e_[j][2]=w+2.2f;}F nf=mx(0,t-63),lift=t>50?ez(sg(t,50,63)):0;tube(12,e_,SKIN,60,28,-.16f,0);if(lift>0){for(int j=0;j<12;j++)c[j][2]*=.97f;tube(12,c,INFL,66,30,-.10f,0);for(int j=0;j<9;j++){F v=hs(j,77)*2-1;ell(nx+v*12*k,ny+(hs(j,78)*2-1)*15*k,3+3*hs(j,79),2.4f,0,33,BLOODD,67,.1f,0);}F an=.16f*lift*sinf(t*1.9f)*(nf<=0)+(nf>0?-.16f*nf:0),ox=nx-6*nf+0*lift,oy=ny+20*k*0-2.6f*nf+.42f*nf*nf+lift*2;F c2[12][3];for(int j=0;j<12;j++){F X=c[j][0]-nx,Y=c[j][1]-ny-18*k;c2[j][0]=ox+X*cosf(an)-Y*sinf(an);c2[j][1]=oy+18*k+X*sinf(an)+Y*cosf(an)-(nf<=0?lift*4*(j<6):0);c2[j][2]=c[j][2]*(1-.10f*lift);}tube(12,c2,BLAK,68,nf>0?120:52,.12f,0);if(nf>0)for(int j=0;j<26;j++){F a=hs(j,71)*6.283f,sp=1+5*hs(j,72);F X=nx+cosf(a)*sp*nf,Y=ny+sinf(a)*sp*nf-1.5f*nf+.30f*nf*nf;ell(X,Y,1.6f+1.6f*hs(j,73),1.5f+1.3f*hs(j,73),a,118,RBC,430+j,.08f,0);}for(int j=0;j<12;j++)c[j][2]*=0;}else tube(12,c,nm,62,34,.10f,0);for(int j=0;j<4;j++){c[j][2]*=.98f;}if(lift<=0)tube(3,c,sw>.62f?INFL:FANG,64,44,.05f,0);F h[8][3];for(int j=0;j<8;j++){F v=-.45f+j*.12f;h[j][0]=nx-v*17*k*ax-7.5f*k;h[j][1]=ny+v*21*k;h[j][2]=1.5f;}if(lift<=0)tube(8,h,nm==NEWC?STAR:nm,65,50,nm==NEWC?.2f:.42f,0);}
  // veins
  for(int k=0;k<14;k++){F g=cl((u-.06f-.018f*k)*2.3f,0,1);if(g<=.02f)continue;F an=.4f+k*.449f,x=.1f,y=BY0;int N=(int)(54*g),n=0;F ang=an,P2[60][3];for(int j=0;j<N&&j<58;j++){ang+=(hs(k,j+300)-.5f)*.62f;x+=cosf(ang)*.046f;y+=sinf(ang)*3.2f;if(y>440||y<128||fabsf(x)>1.42f)break;F xc,r;fat_(y,&xc,&r);P2[n][0]=xc+sinf(x)*r;P2[n][1]=y;P2[n][2]=(1.35f-.75f*j/54)*(1+.4f*th);n++;}if(n>2)tube(n,P2,BLAK,60,20,-.10f,0);}
  // blood blisters
  for(int k=0;k<0;k++){F g=cl((u-.40f-.045f*k)*5.f,0,1);if(g<=0)continue;F e=1+1.6f*powf(g-1,3)+.6f*(g-1)*(g-1);F y=BY0+(hs(k,41)-.35f)*150,a=(hs(k,42)-.5f)*1.7f;if(fabsf(y-BY0)<22)y+=34;F xc,r;fat_(y,&xc,&r);F z=(3.4f+5*hs(k,43))*e*(1+.10f*th);ell(xc+sinf(a)*r,y,z*1.08f,z,0,48,hs(k,44)<.6f?INFL:BLIS,360+k,-.04f,0);ell(xc+sinf(a)*r-z*.35f,y-z*.40f,z*.26f,z*.2f,0,64,STAR,380+k,.6f,1);}
  // pain marks round the tip on every beat
  if(!OKF&&sw>.15f&&beat<6)for(int k=0;k<7;k++){F a=-2.75f+k*.41f,r0=tr+9+beat*2.2f,l=(7+5*sw)*(1-beat/7);F q2[2][3]={{tx+cosf(a)*r0,ty+sinf(a)*r0*.96f,2.1f},{tx+cosf(a)*(r0+l),ty+sinf(a)*(r0+l)*.96f,1.1f}};tube(2,q2,EYE,860+k,120,.35f,0);}
  if(OKF){ // the scar, and a clean shine
    F xc,r;fat_(BY0,&xc,&r);F c[24][3];for(int j=0;j<24;j++){F v=-1+j*2/23.f;c[j][0]=xc+v*r*.66f;c[j][1]=BY0+(1-fabsf(v))*8;c[j][2]=1.5f;}tube(24,c,NEWC,390,50,.12f,0);for(int k=0;k<5;k++){int j=3+k*4+(k>2);F q2[2][3]={{c[j][0]-1.2f,c[j][1]-4.6f,1.05f},{c[j][0]+1.2f,c[j][1]+4.6f,1.05f}};tube(2,q2,NEWC,391+k,52,.05f,0);}
    for(int k=0;k<4;k++){F g=wg-3-k*9;if(g<0||g>11)continue;static const F SP[4][2]={{58,112},{152,86},{186,190},{70,214}};F R=17*sinf(g/11*3.1416f);for(int j=0;j<2;j++)ell(SP[k][0],SP[k][1],R,R*.13f,j*1.5708f,900,STAR,870+k,.6f,1);ell(SP[k][0],SP[k][1],R*.3f,R*.3f,0,901,STAR,870+k,.6f,1);}}
  // the bite: a V torn by the beak, bone showing
  if(!OKF){F xc,r;fat_(BY0,&xc,&r);for(int pass=0;pass<4;pass++){static const F W_[4]={9.5f,7.f,4.6f,2.6f};static const int M_[4]={INFL,BLOODD,RBC,BONE};F c[30][3];for(int j=0;j<30;j++){F v=-1+j*2/29.f;c[j][0]=xc+v*r*.86f;c[j][1]=BY0-10*S+(1-fabsf(v))*(15+4*S)+1.5f*sinf(j*1.7f);c[j][2]=W_[pass]*(1+.25f*S)*powf(mx(.02f,1-fabsf(v)),.5f)*(pass==3?(fabsf(v)<.45f?1:0.02f):1);}tube(30,c,M_[pass],390+pass,50+pass*8,pass==1?-.2f:pass==3?.1f:0,0);}
    for(int k=0;k<3;k++){F v=-.40f+k*.36f,L=(10+(k==1?74:36)*u)+4*th;F c[20][3];for(int j=0;j<20;j++){F w=j/19.f,yy=BY0+6+L*w,x2,r2;fat_(yy,&x2,&r2);c[j][0]=x2+v*r2*.86f+1.6f*sinf(w*6+k*2);c[j][1]=yy;c[j][2]=(2.5f-.9f*w)*(k==1?1:.8f);}tube(20,c,RBC,400+k,84,-.06f,0);}}
  resolve(0);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(mt[j][i]&&idb[j][i]<0){F k=.55f*ng;static const F tc[3]={.30f,.34f,.60f};for(int c=0;c<3;c++)out[j][i][c]=(u8)(out[j][i][c]*(1-k)+out[j][i][c]*tc[c]*k);}
}

int main(int c,char**a){
  for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  FILE*o=fopen(a[1],"wb"),*g=fopen(a[2],"wb");build();fprintf(stderr,"cells %d\n",nt);
  // {first frame, scene, time from, time to}: where the film takes its time
  static const struct{int f,sc;F a,b;}C_[]={{0,0,0,16},{24,0,16,21},{29,0,21,42},{56,3,0,34},{120,1,7,16},{136,1,16,38},{168,6,34,50},{200,1,38,64},{232,1,64,77},{258,1,77,96},{296,3,40,50},{312,3,50,64},{328,4,0,10.67f},{356,4,10.67f,21.33f},{378,4,21.33f,32},{396,4,32,42.67f},{411,4,42.67f,53.33f},{424,4,53.33f,63},{440,4,63,80},{472,1,190,252},{520,1,252,300},{560,1,300,350},{584,5,0,48},{632,0,432,512},{704,0,0,0}};
  for(int f=0,q=0;f<704;f++){while(f>=C_[q+1].f)q++;F t=C_[q].a+(C_[q].b-C_[q].a)*(f-C_[q].f)/(F)(C_[q+1].f-C_[q].f),fl=0;
    fl=f==24||f==25?1.5f:f==26?.4f:f==124?.3f:f==232||f==233?1.5f:f==234||f==235?2.5f:f==236?.35f:f==584?.5f:0;
    switch(C_[q].sc){case 0:outside(t);break;case 1:upto(t);inside(t);break;case 2:EYC=t;outside(48+t*.5f);EYC=-1;break;case 3:hang(t);break;case 6:HCL=1;hang(t);HCL=0;break;case 4:swollen(t);fl=-1;break;case 5:OKF=1;swollen(t);OKF=0;if(fl>0)resolve(fl);fl=-1;break;}
    if(fl>=0)resolve(fl);fwrite(out,1,sizeof out,o);fwrite(gl,1,sizeof gl,g);}
  fclose(o);fclose(g);return 0;}
