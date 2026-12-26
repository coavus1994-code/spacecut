// HOW IT BITES: rattlesnake. 2D particle tissue, drawn as true pixel art. usage: snake out.rgb [first last]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 270
#define H 480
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
enum{M_NONE,FLAKE,EPI,DERM,COLL,WALL,FAT,MUS,RBC,VENOM,SICK,DEBRIS,ANTI,MACRO,FIBRIN,NEWC,FANG,GUM,SCALE,SCALD,BELLY,EYE,SKIN,BOOT,SOCK,SAND,CACT,BACK,STAR,BLOODD,RATT,SHORT,MOUTH,MESA,DEADV,INFL,PURP,BLAK,YELG,BLIS,NM};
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
{"5e1020","941c2c","c83440","ee5a50","ff8872","ffb49a","ffe0d0"},{"1e0830","3a0e4c","5a1664","7e2278","a2387e","c85c8a","f0a4b0"},{"0a0616","180a28","2a103e","401a58","5c2c76","8450a0","c49ad8"},{"6a4a34","96703c","bc9a4c","d8bc62","ecd68c","f8eab8","fffade"},{"7a2a4a","b0505a","dc8a70","f4bc8a","ffdcae","fff0d4","ffffff"}};
static u8 PAL[NM][7][3];
static F zb[H][W]; static F sh[H][W]; static u8 mt[H][W]; static int idb[H][W]; static u8 em[H][W];
static F cx,cy,cs=1; // camera: world point at screen centre and scale
static const F LX=-.52,LY=-.62,LZ=.59;
static int nid=1;
static inline void px(int x,int y,F z,F s,int m,int id,int e){ if(x<0||y<0||x>=W||y>=H||z<zb[y][x])return; zb[y][x]=z;sh[y][x]=s;mt[y][x]=m;idb[y][x]=id;em[y][x]=e; }
static void ell(F x,F y,F a,F b,F an,F z,int m,int id,F bias,int e){
  x=(x-cx)*cs+W/2;y=(y-cy)*cs+H/2;a*=cs;b*=cs; F r=mx(a,b)+1; if(a<.35||b<.35||x<-r||y<-r||x>W+r||y>H+r)return; F c=cosf(an),s=sinf(an);
  for(int j=(int)floorf(y-r);j<=y+r;j++)for(int i=(int)floorf(x-r);i<=x+r;i++){F dx=i+.5f-x,dy=j+.5f-y,u=(dx*c+dy*s)/a,v=(-dx*s+dy*c)/b,q=u*u+v*v; if(q>1)continue; F nz=sqrtf(1-q),nx=u*c-v*s,ny=u*s+v*c; px(i,j,z+nz*b*.25f,.16f+.84f*cl(nx*LX+ny*LY+nz*LZ,0,1)+bias+(nz<.35?-.06:0),m,id,e);}
}
// swept tube with a pattern: pat(u along, v across) may change material / shade
typedef void(*Pat)(F u,F v,int*m,F*s);
static void tube(int n,F(*p)[3],int m,int id,F z,F bias,Pat pat){
  static F tn[600][2]; for(int k=0;k<n;k++){int a=k?k-1:0,b=k<n-1?k+1:n-1;F x=p[b][0]-p[a][0],y=p[b][1]-p[a][1],l=hypotf(x,y)+1e-6f;tn[k][0]=x/l;tn[k][1]=y/l;}
  F ac=0; for(int k=0;k<n-1;k++){F x0=(p[k][0]-cx)*cs+W/2,y0=(p[k][1]-cy)*cs+H/2,x1=(p[k+1][0]-cx)*cs+W/2,y1=(p[k+1][1]-cy)*cs+H/2; F dx=x1-x0,dy=y1-y0,L=hypotf(dx,dy); if(L<1e-4)continue; dx/=L;dy/=L; int S=(int)(L/.35f)+1;
    for(int q=0;q<S;q++){F t=(F)q/S,r=(p[k][2]+(p[k+1][2]-p[k][2])*t)*cs,x=x0+dx*L*t,y=y0+dy*L*t; if(r<.3)continue; F ex=tn[k][0]+(tn[k+1][0]-tn[k][0])*t,ey=tn[k][1]+(tn[k+1][1]-tn[k][1])*t,el=hypotf(ex,ey)+1e-6f;ex/=el;ey/=el; F u=(ac+L*t)/cs; for(F w=-r;w<=r;w+=.5f){F v=w/r,X=x-ey*w,Y=y+ex*w,nz=sqrtf(mx(0,1-v*v)); F s=.16f+.84f*cl(-ey*v*LX+ex*v*LY+nz*LZ,0,1)+bias; int mm=m; if(pat)pat(u,v,&mm,&s); px((int)floorf(X),(int)floorf(Y),z+nz*r*.25f,s,mm,id,0);}} ac+=L;}
}
static int spl(int n,const F(*k)[3],int N,F(*o)[3]){for(int i=0;i<N;i++){F t=(F)i/(N-1)*(n-1);int j=(int)t;if(j>n-2)j=n-2;t-=j;for(int c=0;c<3;c++){F a=k[j?j-1:0][c],b=k[j][c],d=k[j+1][c],e=k[j+2<n?j+2:n-1][c];o[i][c]=.5f*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t);}}return N;}
static void clr(){for(int j=0;j<H;j++)for(int i=0;i<W;i++){zb[j][i]=-1e9;mt[j][i]=0;idb[j][i]=0;em[j][i]=0;sh[j][i]=0;}nid=1;}
static u8 out[H][W][3]; static u8 bg[H][W][3];
static const u8 BY[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
static void resolve(F flash){
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ if(!mt[j][i]){memcpy(out[j][i],bg[j][i],3);continue;} F s=sh[j][i]; int id=idb[j][i],ol=0; F z=zb[j][i]; if(!em[j][i]){static const int D[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; for(int k=0;k<4;k++){int x=i+D[k][0],y=j+D[k][1]; if(x<0||y<0||x>=W||y>=H)continue; if(idb[y][x]!=id&&mt[y][x]&&zb[y][x]>z+.02f)ol=1; if(!mt[y][x]&&(D[k][0]>0||D[k][1]>0))ol=1;} }
    F q=s*7.2f-.6f+(BY[j&3][i&3]/16.f-.47f)*.62f; int k=(int)floorf(q+.5f); if(ol)k=k>3?1:0; k=k<0?0:k>6?6:k; memcpy(out[j][i],PAL[mt[j][i]][k],3);}
  if(flash>0)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(BY[j&3][i&3]/16.f<flash)for(int c=0;c<3;c++)out[j][i][c]=(u8)(255-(255-out[j][i][c])*.15f);
}
// ================================================================ tissue
typedef struct{F x,y,ox,oy,rx,ry,r,a,b,an,hp,sc,t0,z;int m,ty,st;F s;}P;
#define MP 9000
static P p[MP];static int np=0;
enum{T_FL,T_EPI,T_DERM,T_WALL,T_FAT,T_MUS,T_BL,T_DEB,T_BACK};
enum{OFF,ATT,LOO,FLOW};
#define SY 176.f
#define VY 318.f
static F base(F x){return 222+7*sinf(x*.105f+.6f);}
static int add(F x,F y,F r,F a,F b,F an,int m,int ty,int st,F z){if(np>=MP)return -1;P*q=p+np;*q=(P){x,y,x,y,x,y,r,a,b,an,1,1,0,z,m,ty,st,rn()};return np++;}
static int nt;
static void build(){
  for(int l=0;l<3;l++)for(int i=-2;i<24;i++)add(i*13+(l%2)*6.5f+ru(-1,1),SY+2+l*3.6f,3.6f,7.4f,2.1f,ru(-.05,.05),FLAKE,T_FL,ATT,6);
  for(F y=SY+15;y<240;y+=7.4f){int l=(int)((y-SY)/7.4f);for(F x=-6;x<W+8;x+=8.6f){F X=x+(l%2)*4.3f+ru(-.7,.7);if(y>base(X)-3)continue;F t=(y-SY)/45;add(X,y+ru(-.6,.6),4.3f,4.7f,4.1f-.5f*(1-t),0,EPI,T_EPI,ATT,5);}}
  for(F y=218;y<VY-23;y+=6.6f){int l=(int)(y/6.6f);for(F x=-6;x<W+8;x+=8.f){F X=x+(l%2)*4+ru(-1.2,1.2),Y=y+ru(-1.,1.);if(Y<base(X)+3)continue;int c=rn()<.34f;add(X,Y,4.0f,c?7.2f:4.4f,c?2.3f:3.9f,ru(-.5,.5),c?COLL:DERM,T_DERM,ATT,c?4.4f:4.f);}}
  for(int s=-1;s<=1;s+=2)for(int l=0;l<2;l++)for(F x=-6;x<W+8;x+=9.2f)add(x+l*4.6f,VY+s*(17.5f+l*4.6f)+2*sinf(x*.05f),3.6f,5.2f,2.7f,0,WALL,T_WALL,ATT,4.6f);
  for(int l=0;l<4;l++)for(F x=-10;x<W+16;x+=17.f)add(x+(l%2)*8.5f+ru(-1.5,1.5),VY+34+l*14.2f+ru(-1.2,1.2),8.2f,9.1f,8.0f,ru(0,3),FAT,T_FAT,ATT,3.8f);
  for(int l=0;l<16;l++)for(F x=-20;x<W+24;x+=19)add(x+hs(l,7)*19,VY+92+l*8.4f,4.4f,10.6f,4.3f,ru(-.03,.03),MUS,T_MUS,ATT,3.5f);
  nt=np;
}
static F TX[2]={88,186},TIP=0,HEAD=-400; static F tipx[2],tipy[2];
static F swell=0; static int fr;
#define MV 700
static struct{F x,y,vx,vy,l;int on;F s;}v[MV];
#define MA 190
static struct{F x,y,vx,vy,an;int on,tg;F s;}ab[MA];
static struct{F x,y,r;int on;F s;}mc[6];
static F fangx(int i,F q){return TX[i]+(i?-1:1)*(-13*q*q+2);} // slight curve inwards at the base, tip outwards
static F fangr(F q){return 14.5f*powf(1-q,.80f)*(1-.10f*q)+.45f;}
#define FL 176.f
static int grid[80][110][14],gn[80][110];
static void collide(){memset(gn,0,sizeof gn);for(int i=0;i<np;i++)if(p[i].st==ATT||p[i].st==LOO){int gx=(int)((p[i].x+60)/6),gy=(int)((p[i].y+130)/6);if(gx<1||gy<1||gx>78||gy>108){p[i].hp=p[i].hp;continue;}int*n=&gn[gx][gy];if(*n<14)grid[gx][gy][(*n)++]=i;}
  for(int gx=1;gx<79;gx++)for(int gy=1;gy<109;gy++)for(int a=0;a<gn[gx][gy];a++){int i=grid[gx][gy][a];P*A=p+i;for(int X=-2;X<=2;X++)for(int Y=-2;Y<=2;Y++){int hx=gx+X,hy=gy+Y;if(hx<0||hy<0||hx>79||hy>109)continue;for(int b=0;b<gn[hx][hy];b++){int j=grid[hx][hy][b];if(j<=i)continue;P*B=p+j;if(A->st==ATT&&B->st==ATT&&fabsf(A->x-A->rx)+fabsf(B->x-B->rx)<.8f)continue;F dx=B->x-A->x,dy=B->y-A->y,d2=dx*dx+dy*dy,R=(A->r*A->sc+B->r*B->sc)*.95f;if(A->st==ATT&&B->st==ATT)R=mn(R*.93f,.93f*hypotf(A->rx-B->rx,A->ry-B->ry));if(d2>R*R||d2<1e-6)continue;F d=sqrtf(d2),q=(R-d)/d*.5f;F wa=A->st==ATT?.35f:1,wb=B->st==ATT?.35f:1,s=2/(wa+wb);A->x-=dx*q*wa*s*.8f;A->y-=dy*q*wa*s*.8f;B->x+=dx*q*wb*s*.8f;B->y+=dy*q*wb*s*.8f;}}}
}
static int freeP(){static int k=0;for(int c=0;c<MP;c++){int i=nt+(k++)%(MP-nt);if(i>=np){np=i+1;p[i].st=OFF;return i;}if(p[i].st==OFF)return i;}return -1;}
static int nb=0;
static void spawn(F x,F y,F vx,F vy,int ty){int i=freeP();if(i<0)return;P*q=p+i;F r=ty==T_BL?2.25f:1.5f;*q=(P){x,y,x-vx/4,y-vy/4,x,y,r,r*1.12f,r*.92f,ru(0,3),1,1,fr,4.8f+rn()*.8f,ty==T_BL?RBC:DEBRIS,ty,LOO,rn()};}
static void emitv(F x,F y,F vx,F vy){for(int i=0;i<MV;i++)if(!v[i].on){v[i].x=x;v[i].y=y;v[i].vx=vx;v[i].vy=vy;v[i].l=0;v[i].on=1;v[i].s=rn();return;}}
static int nv(){int n=0;for(int i=0;i<MV;i++)n+=v[i].on==1;return n;}
static F reach(F f){return f<60?0:16+16*ez(sg(f,60,122))+27*ez(sg(f,128,282));}
static F ddist(F x,F y){F d=1e9;for(int i=0;i<2;i++){F ax=TX[i]+(i?-9:9)*0,ay=236,by=VY-8;F t=cl((y-ay)/(by-ay),0,1),Y=ay+(by-ay)*t;d=mn(d,hypotf((x-ax),(y-Y)*1.12f));}F t=cl((x-TX[0])/(TX[1]-TX[0]),0,1);d=mn(d,hypotf(x-(TX[0]+(TX[1]-TX[0])*t),(y-292)*1.05f)+20);return d;}
static F loosef=0;
#define T_IN 44
#define T_FULL 53
#define T_OUT 124
#define T_AV 300
#define T_HEAL 378
static F headY(F f){ // y of the gum line
  F y; if(f<T_FULL)y=-235+ (SY-6+235)*powf(sg(f,T_IN-2,T_FULL),1.7f); else if(f<T_OUT){y=SY-6+3.2f*sinf((f-T_FULL)*.55f)*expf(-(f-T_FULL)*.05f)+2.2f*sinf((f-T_FULL)*.29f);F q=0;for(int k=0;k<3;k++){F c=60+k*20;q=mx(q,expf(-powf((f-c)/5.f,2)));}y+=4*q;} else y=SY-6-300*powf(sg(f,T_OUT,T_OUT+15),1.8f); return y;}
static void healplan();
static void step(int f){
  fr=f; int SUB=5; swell=20*ez(sg(f,95,250))*(1-ez(sg(f,330,440)));
  for(int s=0;s<SUB;s++){F ff=f+(F)s/SUB; F hy=headY(ff),h0=headY(ff-1.f/SUB),dv=(hy-h0);
    for(int i=0;i<2;i++){tipx[i]=fangx(i,1);tipy[i]=hy+FL;}
    int in=ff<T_OUT+16;
    for(int i=0;i<np;i++){P*q=p+i;if(q->st==OFF||q->st==FLOW)continue;F vx=q->x-q->ox,vy=q->y-q->oy;q->ox=q->x;q->oy=q->y;
      if(q->st==ATT){F w=expf(-powf((q->rx-135)/92,2));F sw=swell*w*cl((VY+60-q->ry)/140,0,1);F tx=q->rx,ty=q->ry-sw;F imp=ff>=T_IN&&ff<T_OUT?0:0;(void)imp;q->x+=vx*.80f+(tx-q->x)*.055f;q->y+=vy*.80f+(ty-q->y)*.055f;}
      else{F dr=q->y<SY-2?.996f:.93f;vx=cl(vx,-3.2,3.2);vy=cl(vy,-3.2,3.2);q->x+=vx*dr;q->y+=vy*dr+.020f;if(q->x<-40||q->x>W+40||q->y>H+60)q->st=OFF;}}
    if(in)for(int k=0;k<2;k++)for(int i=0;i<np;i++){P*q=p+i;if(q->st!=ATT&&q->st!=LOO)continue;F t=(q->y-hy)/FL;if(t<-.02||t>1.03f)continue;t=cl(t,0,1);F c=fangx(k,t),r=fangr(t)+q->r*.92f,dx=q->x-c;if(fabsf(dx)<r){F s=dx>=0?1:-1;if(fabsf(dx)<.4f)s=(i&1)?1:-1;F push=r-fabsf(dx);q->x+=s*push*.55f;if(dv>1.2f&&t>.80f){q->y+=dv*.62f;if(rn()<.10f&&q->ty<=T_FAT){q->st=LOO;}}if(dv<-2&&rn()<.05f&&q->st==ATT){q->st=LOO;q->oy=q->y+ru(1.0,2.6);}}}
    // the skin is pushed in before it breaks
    if(ff>T_IN&&ff<T_FULL+2&&dv>.5f)for(int i=0;i<nt;i++){P*q=p+i;if(q->st!=ATT)continue;for(int k=0;k<2;k++){F d=fabsf(q->x-TX[k]);if(d<34&&q->y>tipy[k]-10&&q->y<tipy[k]+46)q->y+=dv*.30f*expf(-d*d/300)*(1-sg(q->y,tipy[k],tipy[k]+46));}}
    if(hy>SY-60&&ff<T_OUT+3){F gy=hy-2;for(int i=0;i<np;i++){P*q=p+i;if(q->st==LOO&&q->y<gy&&q->y>gy-60&&fabsf(q->x-137)<104){q->x+=q->x<137?-1.6f:1.6f;q->oy=q->y;}}}
    collide();
    for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT){F w=expf(-powf((q->rx-135)/92,2));F sw=swell*w*cl((VY+60-q->ry)/140,0,1);if(hypotf(q->x-q->rx,q->y-q->ry+sw)>15&&rn()<.05f&&f<T_HEAL)q->st=LOO;}}
  }
  // tearing: a burst of cells at the moment of impact
  if(f>=T_IN+5&&f<=T_FULL+3)for(int k=0;k<2;k++)for(int n=0;n<16;n++)spawn(TX[k]+ru(-13,13),SY-6,ru(-3.2,3.2),ru(-9,-3),rn()<.75f?T_BL:T_DEB);
  if(f>=T_IN+5&&f<=T_FULL+1)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT&&q->ty<=T_EPI)for(int k=0;k<2;k++)if(fabsf(q->rx-TX[k])<15&&rn()<.24f){q->st=LOO;q->ox=q->x-ru(-1.5,1.5);q->oy=q->y+ru(.6,1.9);}}
  if(f>T_FULL&&f<T_OUT&&f%2==0)for(int k=0;k<2;k++)spawn(TX[k]+(rn()<.5?-1:1)*ru(12,16),SY-7,ru(-2.2,2.2),ru(-4.5,-1.5),T_BL);
  // venom pulses
  for(int k=0;k<3;k++){int c=58+k*20;if(f>=c&&f<c+9)for(int j=0;j<2;j++)for(int n=0;n<8;n++){F a=ru(-.9,.9)+(j?-.25f:.25f);emitv(tipx[j],tipy[j]-6,sinf(a)*ru(2,7),cosf(a)*ru(2,7)*.8f);}}
  F R=reach(f);int live=nv();
  for(int i=0;i<MV;i++)if(v[i].on){v[i].l++;if(v[i].on==2){v[i].s-=.055f;if(v[i].s<=0)v[i].on=0;continue;}v[i].vx*=.86f;v[i].vy*=.86f;v[i].vx+=ru(-.42,.42);v[i].vy+=ru(-.42,.42);v[i].x+=v[i].vx;v[i].y+=v[i].vy;F d=ddist(v[i].x,v[i].y);if(d>R+3){F gx=ddist(v[i].x+1,v[i].y)-d,gy=ddist(v[i].x,v[i].y+1)-d;v[i].vx-=gx*.8f;v[i].vy-=gy*.8f;}}
  if(f>60&&f<T_AV+20)for(int i=0;i<nt;i++){P*q=p+i;if(q->st!=ATT)continue;F d=ddist(q->rx,q->ry)+(hs(i,3)-.5f)*13;if(q->ty<=T_EPI)d+=14;if(d>R)continue;q->hp-=(q->ty==T_FAT?.022f:q->ty==T_MUS?.03f:.045f)*(.5f+hs(i,5));if(q->hp<=0){q->st=OFF;q->t0=-1;int n=q->ty==T_FAT?6:3;for(int k=0;k<n;k++)spawn(q->x+ru(-3,3),q->y+ru(-3,3),ru(-1.6,1.6),ru(-2.2,.6),T_DEB);if(q->ty==T_FAT)for(int k=0;k<3;k++){int m=np;(void)m;spawn(q->x,q->y,ru(-1.5,1.5),ru(-1.5,.5),T_DEB);}if(live<330&&rn()<.75f)emitv(q->x,q->y,ru(-2,2),ru(-2,2));if(rn()<.5f&&f>T_OUT)spawn(q->x,q->y,ru(-1,1),ru(-1.5,.5),T_BL);}}
  // the roof of dead skin falls in
  if(f==236)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==ATT&&q->ty<=T_DERM&&q->ry<250&&fabsf(q->rx-137+4*sinf(q->ry))<66){q->st=LOO;q->t0=-1;q->ox=q->x+ru(-.3,.3);q->oy=q->y-ru(0,.8);}}
  // bleeding: two geysers, then the vessel empties into the hole
  if(f>=T_OUT+2&&f<205){F pr=(1-.62f*sg(f,T_OUT+2,200))*(.72f+.28f*sinf((f-T_OUT)*.62f));for(int k=0;k<2;k++)for(int n=0;n<(int)(19*pr+rn());n++)spawn(TX[k]+ru(-6,6),SY-5-ru(0,14),(ru(-1.,1.)+ru(-1.,1.))*1.15f+(k?.35f:-.35f),-ru(6.5,14.)*pr,T_BL);for(int k=0;k<2;k++)for(int n=0;n<3;n++)spawn(TX[k]+ru(-8,8),ru(SY+30,VY-10),ru(-1.5,1.5),ru(-3,1),T_BL);}
  if(f>=T_FULL&&f<270)for(int n=0;n<3;n++)if(rn()<.8f)spawn(TX[0]+ru(-10,10),VY+ru(-10,10),ru(-2,2),ru(-3,0),T_BL);
  for(int i=nt;i<np;i++){P*q=p+i;if(q->st!=LOO)continue;F age=f-q->t0;if(q->y<SY-swell-1&&age>40&&rn()<.05f)q->sc-=.2f;if(q->ty==T_BL&&age>70&&f>200&&rn()<.012f)q->m=BLOODD;if(q->ty==T_DEB&&age>80&&rn()<.006f)q->sc-=.25f;if(f>T_HEAL+20&&rn()<.045f)q->sc-=.34f;if(f>T_HEAL+66)q->sc-=.12f;if(q->sc<.3f)q->st=OFF;}
  if(f>T_FULL)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==LOO){if(q->t0>=0)q->t0=-1;if(f>140&&rn()<.012f)q->hp-=.3f;if(q->hp<.35f&&rn()<.04f)q->sc-=.25f;if(f>T_HEAL+30&&rn()<.05f)q->sc-=.3f;if(q->sc<.3f||(f>T_HEAL+52)){q->st=OFF;}}}
  // antivenom
  if(f>=T_AV&&f<T_AV+46)for(int n=0;n<5;n++)for(int i=0;i<MA;i++)if(!ab[i].on){int s=rn()<.5;ab[i].on=1;ab[i].x=s?W+10:-10;ab[i].y=VY+ru(-12,12);ab[i].vx=s?-6:6;ab[i].vy=0;ab[i].tg=-1;ab[i].s=rn();break;}
  for(int i=0;i<MA;i++)if(ab[i].on==1){F gx=0,gy=0;if(ab[i].tg<0||v[ab[i].tg].on!=1){F bd=1e9;int b=-1;for(int j=0;j<MV;j++)if(v[j].on==1){F d=hypotf(v[j].x-ab[i].x,v[j].y-ab[i].y)+hs(i,j)*50;if(d<bd){bd=d;b=j;}}ab[i].tg=b;}
    if(ab[i].tg>=0){gx=v[ab[i].tg].x-ab[i].x;gy=v[ab[i].tg].y-ab[i].y;F d=hypotf(gx,gy)+.01f;if(d<6){v[ab[i].tg].on=2;v[ab[i].tg].s=1;ab[i].tg=-1;}else{gx/=d;gy/=d;}}else{gx=(ab[i].x<135?-1:1);gy=0;if(ab[i].x<-15||ab[i].x>W+15)ab[i].on=2;}
    ab[i].vx=ab[i].vx*.86f+gx*.95f+ru(-.3,.3);ab[i].vy=ab[i].vy*.86f+gy*.95f+ru(-.3,.3);ab[i].x+=ab[i].vx;ab[i].y+=ab[i].vy;ab[i].an+=.12f*(ab[i].s-.5f)*3+ab[i].vx*.01f;}
  if(f>=T_AV+66)for(int i=0;i<MV;i++)if(v[i].on==1&&rn()<.2f){v[i].on=2;v[i].s=1;}
  if(f==T_HEAL)healplan();
  // white cells crawl in and eat what is left
  for(int k=0;k<6;k++){F a=T_HEAL-16+k*3;if(f<a||f>T_HEAL+72){mc[k].on=0;continue;}if(!mc[k].on){mc[k].on=1;mc[k].x=k%2?W+24:-24;mc[k].y=250+k*24;mc[k].r=13;mc[k].s=k;}F bd=1e9,gx=0,gy=0;if(f<T_HEAL+58){for(int i=0;i<np;i++)if(p[i].st==LOO&&p[i].y>SY){F d=hypotf(p[i].x-mc[k].x,p[i].y-mc[k].y)+hs(i,k)*70;if(d<bd){bd=d;gx=p[i].x-mc[k].x;gy=p[i].y-mc[k].y;}if(hypotf(p[i].x-mc[k].x,p[i].y-mc[k].y)<mc[k].r+2){p[i].st=OFF;mc[k].r=mn(19,mc[k].r+.05f);}}}else{gx=k%2?1:-1;gy=.1;}F d=hypotf(gx,gy)+.1f;mc[k].x+=gx/d*3.6f;mc[k].y+=gy/d*3.f+.5f*sinf(f*.2f+k);mc[k].y=mn(mc[k].y,378);}
  if(f>=T_HEAL)for(int i=0;i<nt;i++){P*q=p+i;if(q->st==OFF&&q->t0>0&&f>=q->t0){q->st=ATT;q->hp=1;q->x=q->ox=q->rx;q->y=q->oy=q->ry;q->sc=.05f;}if(q->st==ATT&&q->t0>0){F b=(f-q->t0)/8.f;q->sc=b>=1?1:(1+3.4f*powf(b-1,3)+2.4f*powf(b-1,2));q->sc=mx(.05f,q->sc);}}
}
static F TH[90][4];static int nth=0;
static void healplan(){int E[MP],ne=0;for(int i=0;i<nt;i++)if(p[i].st==ATT)for(int j=0;j<nt;j++)if(p[j].st!=ATT&&hypotf(p[i].rx-p[j].rx,p[i].ry-p[j].ry)<11){E[ne++]=i;break;}
 for(int t=0;t<20000&&nth<24&&ne>2;t++){int a=E[(int)(rn()*ne)],b=E[(int)(rn()*ne)];F d=hypotf(p[a].rx-p[b].rx,p[a].ry-p[b].ry);if(d<60||d>270||fabsf(p[a].rx-p[b].rx)<20)continue;TH[nth][0]=p[a].rx;TH[nth][1]=p[a].ry;TH[nth][2]=p[b].rx;TH[nth][3]=p[b].ry;nth++;} // every lost cell gets the time at which it grows back: from the edge of the hole inwards, skin last
  F D=0;static F dd[MP];for(int i=0;i<nt;i++)if(p[i].st!=ATT){F b=1e9;for(int j=0;j<nt;j++)if(p[j].st==ATT){F d=hypotf(p[j].rx-p[i].rx,(p[j].ry-p[i].ry)*1.3f);if(p[j].ry>p[i].ry)d*=.72f;b=mn(b,d);}dd[i]=b;D=mx(D,b);}else{p[i].t0=0;p[i].hp=1;}
  int last=0;F lb=0;for(int i=0;i<nt;i++)if(p[i].st!=ATT){P*q=p+i;if(q->st==LOO)q->st=OFF;F u=dd[i]/D;if(q->ty<=T_EPI){F e=1-cl(fabsf(q->rx-137)/92,0,1);q->t0=T_HEAL+62+46*powf(e,.9f)+(q->ty==T_FL?7:0)-(q->ry-SY)*.12f;}else q->t0=T_HEAL+8+62*powf(u,.85f)+ru(-3,3);if(q->t0>lb){lb=q->t0;last=i;}}
  fprintf(stderr,"heal D=%.1f last cell at %.0f (%.0f,%.0f)\n",D,lb,p[last].rx,p[last].ry);
}
static void snakepat(F u,F v,int*m,F*s){F k=fmodf(u,30)/15-1;F d=fabsf(k)+fabsf(v)*.95f;if(d<.62f)*m=SCALD;else if(d<.80f)*m=BELLY;if(v>.62f){*m=BELLY;}F q=fmodf(u*.5f+((int)floorf(v*5)&1)*.5f+100,1);if(q<.28f)*s-=.10f;}
static void rattpat(F u,F v,int*m,F*s){(void)v;(void)m;if(fmodf(u,5)<1.3f)*s-=.35f;}
static F shx,shy;
static void inside(int f){
  clr(); F z=1+.24f*ez(sg(f,56,84))*(1-ez(sg(f,118,134)))+.05f*ez(sg(f,300,330))*(1-ez(sg(f,466,500)));F k=ez(sg(f,56,84))*(1-ez(sg(f,118,134)));
  F q=mx(f>=T_IN+5?expf(-(f-T_IN-5)*.16f):0,f>=T_OUT?.7f*expf(-(f-T_OUT)*.12f):0);q=mx(q,f>=240?.5f*expf(-(f-246>0?f-246:0)*.2f)*(f>244):0);for(int c=0;c<3;c++)q=mx(q,f>=58+c*20?.22f*expf(-(f-58-c*20)*.3f):0);shx=9*q*sinf(f*2.7f);shy=11*q*cosf(f*3.4f);
  F lo=ez(sg(f,186,232));z+=.20f*lo;cs=z;cx=135+shx;cy=240+34*k+shy-14*ez(sg(f,T_OUT-4,T_OUT+12))*(1-lo)+34*lo;
  // air / deep tissue behind everything
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F w=expf(-powf((x-135)/92,2)),s0=SY-swell*w*.95f;if(y>s0+1){F n=.5f+.5f*sinf(x*.13f+3*sinf(y*.05f))*sinf(y*.17f+2*sinf(x*.07f));F s=.10f+.36f*n+(((int)(x/3)*7+(int)(y/3)*13)%11==0?.12f:0);px(i,j,-50,s*(1-.35f*sg(y,300,470)),BACK,-1,1);}else{F t=cl(y/200,0,1);static const u8 A[5][3]={{10,8,30},{18,12,44},{30,18,60},{46,26,74},{70,38,86}};F e=t*4.2f+(BY[j&3][i&3]/16.f-.5f)*.8f;int kk=(int)cl(e,0,4);memcpy(bg[j][i],A[kk],3);}}
  // blood in the vessel
  int breach=0;for(int i=0;i<nt;i++)if(p[i].ty==T_WALL&&p[i].st!=ATT)breach++;
  F flow=(f<T_FULL||f>T_HEAL+64)?1:(f>=T_AV-4&&f<T_HEAL+64?.7f:.55f);static F ph=0;ph+=2.3f*flow;
  for(int i=0;i<190;i++){F lane=hs(i,1)*2-1,x=fmodf(hs(i,2)*330+ph*(.8f+.4f*hs(i,3)),330)-30,y=VY+lane*13+2*sinf(x*.05f);int hole=f>=T_FULL&&f<T_HEAL+58&&(ddist(x,y)<reach(f)-4||fabsf(x-TX[0])<10);if(hole)continue;ell(x,y,3.1f,2.6f,x*.05f+i,3.+.4f*(1-fabsf(lane)),RBC,20000+i,0,0);}
  {F y0=VY-15,y1=VY+15;for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy-2*sinf(x*.05f);if(y>y0&&y<y1&&!(f>=T_FULL&&f<T_HEAL+58&&ddist(x,y)<reach(f)))px(i,j,1,.22f,BLOODD,-2,1);}}
  for(int i=0;i<np;i++){P*q=p+i;if(q->st==OFF)continue;int m=q->m;F b=0;F a=q->a*q->sc,bb=q->b*q->sc;if(i<nt){if(q->hp<.72f)m=q->hp<.38f?DEBRIS:SICK;if(q->hp<1&&q->hp>0)a*=1+.10f*sinf(f*1.9f+i),bb*=1+.10f*cosf(f*1.7f+i);if(q->t0>0&&f-q->t0<16)m=NEWC;b=(q->s-.5f)*.10f;}F an=q->an;if(q->st==LOO)an+=(q->x+q->y)*.06f*(q->s>.5?1:-1);
    ell(q->x,q->y,a,bb,an,q->z,m,i+1,b,0);
    if(i<nt&&(q->ty==T_EPI||q->ty==T_DERM&&q->m==DERM||q->ty==T_MUS)&&q->sc>.7f){F r=q->ty==T_MUS?1.3f:1.45f;ell(q->x+.3f,q->y+.2f,r,r,0,q->z+1.3f,m==NEWC?EPI:m==EPI?EPI:m==DERM?EPI:MUS,i+1,-.42f,1);}
    if(i<nt&&q->ty==T_FAT&&q->sc>.7f)ell(q->x-2.6f,q->y-2.8f,2.,1.5f,-.6f,q->z+3,m,i+1,.4f,1);
    if(i>=nt&&q->ty==T_BL&&q->sc>.7f&&m==RBC)ell(q->x+.2f,q->y+.2f,.9f,.7f,0,q->z+.7f,m,i+1,-.35f,1);}
  // fibrin net
  if(f>T_HEAL+1&&f<T_HEAL+74){F g=ez(sg(f,T_HEAL+1,T_HEAL+24)),o=1-sg(f,T_HEAL+40,T_HEAL+72);for(int i=0;i<nth;i++){if(hs(i,40)>o)continue;F x0=TH[i][0],y0=TH[i][1],x1=TH[i][2],y1=TH[i][3];F l=cl(g*1.7f-.7f*hs(i,33),0,1);if(l<=0)continue;F q[30][3];for(int j=0;j<30;j++){F t=(F)j/29*l;q[j][0]=x0+(x1-x0)*t;q[j][1]=y0+(y1-y0)*t+9*sinf(t*3.14f)*(hs(i,34)-.25f)+.7f*sinf(f*.3f+j*.5f+i);q[j][2]=.62f+.3f*(hs(i,36)>.7f);}tube(30,q,FIBRIN,30000+i,(i&1)?7.5f+hs(i,35):3.2f,(i&1)?.10f:-.18f,0);}}
  for(int i=0;i<MV;i++)if(v[i].on){F r=(1.7f+1.5f*v[i].s)*(v[i].on==2?mx(.1f,v[i].s*.7f+.2f):1);if(v[i].on==2)r=2.8f*v[i].s;ell(v[i].x,v[i].y,r,r,0,9+v[i].s,v[i].on==2?DEADV:VENOM,31000+i,.16f,0);}
  for(int i=0;i<MA;i++)if(ab[i].on==1){F a=ab[i].an,X=ab[i].x,Y=ab[i].y;F s=3.9f;F B[3]={a,a+2.2f,a-2.2f};for(int k=0;k<3;k++){F L=k?s*1.2f:s*1.25f;ell(X+cosf(B[k])*L*.5f,Y+sinf(B[k])*L*.5f,L*.62f,1.25f,B[k],10,ANTI,32000+i,.18f,0);}}
  for(int k=0;k<6;k++)if(mc[k].on){F r0=mc[k].r;mc[k].r*=1-ez(sg(f,T_HEAL+54,T_HEAL+71));for(int j=0;j<7;j++){F a=j*.8976f+f*.03f,R=mc[k].r*.62f;ell(mc[k].x+cosf(a)*R,mc[k].y+sinf(a)*R*.86f,mc[k].r*(.50f+.09f*sinf(f*.21f+j*2)),mc[k].r*.46f,a,8,MACRO,33000+k,0,0);}ell(mc[k].x,mc[k].y,mc[k].r*.80f,mc[k].r*.70f,0,8.4f,MACRO,33000+k,.03f,0);ell(mc[k].x+2,mc[k].y+1,mc[k].r*.40f,mc[k].r*.30f,.5f,13,ANTI,33100+k,-.30f,0);mc[k].r=r0;}
  // the snake's face
  F hy=headY(f+.5f);if(f<T_OUT+16){F pu=0;for(int c=0;c<3;c++)pu=mx(pu,expf(-powf((f-60-c*20)/5.f,2)));
    for(int k=0;k<2;k++){F q[60][3];int s=k?-1:1;for(int j=0;j<60;j++){F t=(F)j/59;q[j][0]=fangx(k,t);q[j][1]=hy+FL*t;q[j][2]=fangr(t);}tube(60,q,FANG,34000+k,14,.05f,0);
      for(int j=0;j<60;j++){F t=(F)j/59*.955f;q[j][0]=fangx(k,t)+s*fangr(t)*.10f;q[j][1]=hy+FL*t;q[j][2]=mx(.9f,fangr(t)*.27f);}tube(60,q,FANG,34002+k,18.6f,-.62f,0);
      if(f>=56&&f<T_OUT+4)for(int j=0;j<26;j++){F t=fmodf(j/26.f+f*.045f,1)*.95f;F r=mx(1.f,fangr(t)*.24f)*(1+.5f*pu);ell(fangx(k,t)+s*fangr(t)*.10f,hy+FL*t,r,r*1.7f,0,19.4f,VENOM,34010+k,.2f,1);}
      for(int j=0;j<9;j++){F t=j/8.f;ell(TX[k]+s*1.5f+(k?1:-1)*(-3+4*t),hy-22+30*t,25-8.5f*t*t-1.5f*(j&1),6.2f,(k?-1:1)*.10f,16+t*2,MOUTH,34020+k*20+j,-.06f+.05f*t,0);}}
    // roof of the mouth and head
    ell(137,hy-26,84,30,0,11,MOUTH,34030,0,0);for(int j=-5;j<=5;j++)ell(137+j*9.5f,hy-14-3*cosf(j*.5f),3.2f,9,0,12+.01f*j,MOUTH,34031+j+6,.05f,0);
    ell(137,hy-78,112+4*pu,58,0,10,SCALE,34050,0,0);ell(137-62-6*pu,hy-52,44+7*pu,36+4*pu,.35f,11.5f,SCALE,34051,0,0);ell(137+62+6*pu,hy-52,44+7*pu,36+4*pu,-.35f,11.5f,SCALE,34052,0,0);ell(137,hy-52,56,26,0,20,SCALE,34053,.03f,0);
    for(int j=-9;j<=9;j++){F t=j/9.f;ell(137+t*92,hy-30-20*(1-t*t)+16*t*t*0-4*fabsf(t),7,5.4f,t*.4f,23,BELLY,34060+j+9,0,0);}
    for(int r=0;r<6;r++)for(int j=-9;j<=9;j++){F X=137+(j+.5f*(r%2))*12.2f,Y=hy-62-r*11;F e=powf((X-137)/104,2)+powf((Y-(hy-78))/54,2);if(e>.92f)continue;int d=(r+abs(j))%4==0||(abs(j)<3&&r>2);ell(X,Y,6.6f,6.2f,0,22+.2f*r,d?SCALD:SCALE,34100+r*40+j+9,-.05f*fabsf((X-137)/100),0);}
    for(int s=-1;s<=1;s+=2){ell(137+s*50,hy-84,15,12,s*.25f,31,SCALD,34500+s,-.1f,0);ell(137+s*50,hy-83,11.5f,8.8f,s*.2f,34,EYE,34510+s,.12f,0);ell(137+s*50-s*1.5f,hy-83,2.1f,8.2f,0,39,EYE,34520+s,-.9f,1);ell(137+s*50-4,hy-87,1.7f,1.5f,0,41,STAR,34530+s,.5f,1);ell(137+s*47,hy-93,21,6.2f,-s*.50f,37,SCALD,34540+s,.10f,0);ell(137+s*78,hy-66,17,4.2f,-s*.30f,30,SCALD,34545+s,-.05f,0);ell(137+s*17,hy-54,3.8f,2.8f,s*.5f,31,SCALD,34550+s,-.6f,0);ell(137+s*35,hy-62,4.6f,3.4f,s*.6f,31,MOUTH,34560+s,-.5f,0);}
  }
  // last cell of the skin: a glint
  if(f>=487&&f<504){F b=(f-487)/17.f;for(int k=0;k<8;k++){F a=k*.785f+b,R=5+26*eo(b);ell(137+cosf(a)*R,SY-1+sinf(a)*R,2.3f*(1-b)+.5f,2.3f*(1-b)+.5f,0,60,STAR,35000+k,.6f,1);}}
}
// ================================================================ outside
static struct{F x,y,vx,vy;int on;}dr[260];
static F nz2(F x,F y);
static void outside(int f){
  clr(); int e=f>=T_EX; F g=e?f-NF:f; // time relative to the loop point
  F hit=f>=11&&!e?f-11:-1; F q=hit>=0?expf(-hit*.22f):0; shx=7*q*sinf(f*2.9f);shy=7*q*cosf(f*3.3f); F zm=e?0:ez(sg(f,12,34)); cs=1.36f+1.75f*zm; cx=163+(119-163)*zm+shx; cy=292+(232-292)*zm+shy;
  // sky
  static const u8 S[7][3]={{36,20,78},{70,30,104},{124,44,116},{186,64,110},{236,98,92},{255,146,86},{255,196,112}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/(1+(cs-1)*.4f)+135,y=(j+.5f-H/2)/(1+(cs-1)*.4f)+240;F t=cl((y-10)/300,0,1)*6.6f+(BY[j&3][i&3]/16.f-.5f)*.9f;int k=(int)cl(t,0,6);memcpy(bg[j][i],S[k],3);F d=hypotf(x-196,y-222);if(d<44){static const u8 A[3]={255,240,176},B[3]={255,214,128};memcpy(bg[j][i],(d<40&&!(y>226&&((int)(y-226)%9)<(y-226)*.12f))?A:B,3);if(y>226&&((int)(y-226)%9)<(y-226)*.12f)memcpy(bg[j][i],S[k],3);}
    // clouds
    for(int c=0;c<4;c++){F X=fmodf(hs(c,1)*330+330+g*.12f*(1+c%2),330)-30,Y=44+c*36;F u=(x-X)/(46+12*c),w=(y-Y)/(5+2*(c%2));if(u*u+w*w<1+.5f*sinf(x*.21f+c)){static const u8 C[2][3]={{255,150,120},{214,86,116}};memcpy(bg[j][i],C[w>0.1f],3);}}}
  // mesas
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/(1+(cs-1)*.6f)+cx*.6f+54,y=(j+.5f-H/2)/(1+(cs-1)*.6f)+240;F h=302;F a=fabsf(x-60),b=fabsf(x-215),c=fabsf(x-140);if(a<46)h=mn(h,252+mx(0,a-34)*2.2f+3*(int)(2*hs((int)(x/7),3)));if(b<30)h=mn(h,232+mx(0,b-22)*4+3*(int)(2*hs((int)(x/6),4)));if(c<70)h=mn(h,284+mx(0,c-50)*.8f);if(y>h&&y<330)px(i,j,-40,.62f-.0042f*(y-h)*1.3f-((int)(y/6)%3==0?.10f:0)+((int)(x*.4f+hs((int)(x/4),9)*3)%3==0?-.07f:0),MESA,-3,1);}
  // sand with ripples
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F h=318+3*sinf(x*.04f);if(y>h){F d=(y-h)/160;F r=sinf(y*(.55f-.3f*d)+2.4f*sinf(x*.035f+y*.02f));F s=.74f-.26f*d+.09f*(r>.55f)-.08f*(r<-.7f);if(hs((int)x,(int)y+500)<.012f)s-=.2f;px(i,j,-30,s,SAND,-4,1);}}
  // saguaro, stones
  {F k1[2][3]={{228,330,10},{228,214,9}};F q1[40][3];spl(2,k1,40,q1);tube(40,q1,CACT,40,-20,-.05f,0);F k2[4][3]={{228,276,6},{250,274,6.5f},{254,262,6},{254,238,5.5f}};spl(4,k2,40,q1);tube(40,q1,CACT,41,-21,-.05f,0);F k3[4][3]={{228,292,6},{208,290,6},{204,280,6},{204,260,5.5f}};spl(4,k3,40,q1);tube(40,q1,CACT,42,-21,-.05f,0);ell(228,213,9,8,0,-20,CACT,40,-.05f,0);ell(254,238,5.5f,5,0,-21,CACT,41,0,0);ell(204,260,5.5f,5,0,-21,CACT,42,0,0);for(int j=0;j<26;j++)for(int s=-1;s<=1;s++)ell(228+s*4.5f,328-j*4.5f,.6f,.6f,0,-14,BELLY,40,.4f,1);}
  for(int i=0;i<9;i++){F X=hs(i,60)*270,Y=338+hs(i,61)*130;ell(X,Y,5+7*hs(i,62),3+4*hs(i,62),0,-25+Y*.01f,MESA,50+i,.08f,0);}
  // leg: shorts, thigh, calf, sock, boot
  F jolt=hit>=0?5*expf(-hit*.16f)*sinf(hit*.9f):0,wt=.8f*sinf(g*6.283f/80);
  {F k[8][3]={{96,-20,46},{95,60,43},{92,128,36},{90,166,33},{94,205,36},{96,250,33},{97,300,24},{98,330,21}};F q1[400][3];for(int i=0;i<8;i++)k[i][0]+=(jolt-2)*sinf(i*.45f)+wt*.4f;spl(8,k,400,q1);tube(400,q1,SKIN,60,0,-.02f,0);for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60){F x=(i+.5f-W/2)/cs+cx-k[3][0]+13,y=(j+.5f-H/2)/cs+cy-158;F d=x*x/150+y*y/230;if(d<1)sh[j][i]+=.10f*(1-d);if(d>1&&d<1.5f&&y>4)sh[j][i]-=.10f;F u=x-24,w=y-86;if(fabsf(u+4*sinf(w*.03f))<1.4f&&fabsf(w)<44)sh[j][i]-=.06f;}
    F s1[3][3]={{95,-30,58},{95,30,57},{94,74,55}};for(int i=0;i<3;i++)s1[i][0]+=wt*.4f;F q2[60][3];spl(3,s1,60,q2);tube(60,q2,SHORT,62,20,-.02f,0);ell(94+wt*.4f,74,55,6,0,21,SHORT,63,-.22f,0);for(int j=0;j<5;j++){F t2[12][3];for(int i=0;i<12;i++){t2[i][0]=58+j*18+i*(j&1?-.9f:.8f)+wt*.4f;t2[i][1]=70-i*(4.f+j%3);t2[i][2]=1.1f;}tube(12,t2,SHORT,62,32,-.34f,0);}
    F s2[3][3]={{97+jolt*.3f,300,26},{98,316,27},{98,340,25}};spl(3,s2,40,q2);tube(40,q2,SOCK,64,4,0,0);for(int j=0;j<7;j++)ell(98-21+j*7+jolt*.3f,312,1.,12,0,11.5f,SOCK,64,-.2f,1);ell(97+jolt*.3f,300,27,7,0,12,SOCK,65,.08f,0);
    F b1[3][3]={{98,338,29},{98,362,30},{100,392,31}};spl(3,b1,50,q2);tube(50,q2,BOOT,66,14,.02f,0);ell(98,338,30,8,0,23,BOOT,67,.12f,0);ell(70,396,46,22,.10f,16,BOOT,66,.02f,0);ell(40,402,26,17,0,17,BOOT,68,.10f,0);ell(100,398,34,20,0,16,BOOT,66,0,0);for(int x=14;x<134;x+=2)ell(x,418,3,4.5f,0,24,BOOT,69,-.45f,0);for(int x=18;x<132;x+=11)ell(x,421,3.4f,3.6f,0,25,BOOT,69,-.6f,0);
    for(int j=0;j<6;j++){F Y=346+j*8.4f;F l[8][3];for(int i=0;i<8;i++){l[i][0]=78-j*2.4f+i*4.;l[i][1]=Y+((j&1)?i*.8f:-i*.8f+5);l[i][2]=1.3f;}tube(8,l,SOCK,70+j,30,.1f,0);}}
  // shadow under the snake and boot
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;if(idb[j][i]==-4&&(powf((x-206)/66,2)+powf((y-430)/16,2)<1||powf((x-80)/72,2)+powf((y-424)/9,2)<1))sh[j][i]-=.26f;}
  // the snake. s: 0 coiled, 1 fully struck
  F s;if(e)s=0;else s=f<11?powf(sg(f,3,11),1.6f):1;if(e&&f<584)s=0;
  F br=1.2f*sinf(g*6.283f/40),chew=hit>=0?2.2f*sinf(hit*.8f)*expf(-hit*.05f):0;
  {F q1[220][3];for(int l=0;l<3;l++){F n=110;for(int i=0;i<n;i++){F a=i/(n-1)*6.283f*.98f+.6f;q1[i][0]=208+(47-9*l)*cosf(a);q1[i][1]=424-l*19+(14-2*l)*sinf(a)-br*.3f*l;q1[i][2]=12.5f-.7f*l;}
      // back half first, front half over it
      for(int h=0;h<2;h++){int a0=-1,c=0;F t[220][3];for(int i=0;i<n;i++){int fr_=sinf(i/(n-1)*6.283f*.98f+.6f)>=-.05f;if(fr_==h){if(a0<0)a0=i;memcpy(t[c++],q1[i],12);}else if(c>1){tube(c,t,SCALE,80+l*4+h+(a0>0?2:0),40+l*14+h*7,-.04f,snakepat);c=0;a0=-1;}}if(c>1)tube(c,t,SCALE,80+l*4+h,40+l*14+h*7,-.04f,snakepat);}}
    // rattle
    F rb=2.4f*sinf(g*2.1f)*(1-.5f*s);F rk[4][3]={{246,424,7},{256,400,6},{258+rb*.5f,382,5},{256+rb,366,4.6f}};spl(4,rk,40,q1);tube(40,q1,SCALE,95,90,0,snakepat);for(int j=0;j<7;j++){F t=j/6.f;ell(256+rb*(1+t*.9f)-2*t*t*3,364-j*5.4f,5.2f-.36f*j,3.5f,.1f*rb,96+j*.1f,RATT,96+j,.02f,0);}
    // neck: S curve in the air when coiled, straight when striking
    F hx0=182+br*.6f,hy0=300+br,hx1=139+chew,hy1=226+chew*.4f;F X=hx0+(hx1-hx0)*s,Y=hy0+(hy1-hy0)*s-10*sinf(s*3.14f);
    F nk[6][3]={{212,388,11.5f},{232-14*s,360-14*s,11.5f},{236-26*s,326-20*s,11},{216-14*s,300-20*s,10.2f},{X+26+4*s,Y+4+8*s,9.4f},{X+12,Y+2,9.f}};spl(6,nk,130,q1);tube(130,q1,SCALE,110,100,.02f,snakepat);
    // head, side view facing left; mouth opens while striking
    F op=s>.02f?mx(.15f,sinf(mn(1,s*1.2f)*1.57f)):0;if(hit>=0)op=.82f+.05f*sinf(hit*.9f);F up=-.10f-.55f*op,lo=.16f+.85f*op;
    #define HP(a,r_,d_) X+12-cosf(a)*(r_)-sinf(a)*(d_),Y+2+sinf(a)*(r_)*1.f*0-(-sinf(a))*(r_)*0
    F ca=cosf(up),sa=sinf(up),cb=cosf(lo),sb=sinf(lo); // local forward is -x; positive angle opens downwards
    #define U(u_,v_) X+14-(u_)*ca-(v_)*sa*(-1)*(-1)*0+(v_)*0,Y+(u_)*sa+(v_)
    #define D(u_,v_) X+14-(u_)*cb,Y+4+(u_)*sb+(v_)
    ell(X+10,Y+1,15,13,0,112,SCALE,120,0,0);
    ell(D(17,1),17,5.6f,-lo,109,BELLY,122,0,0);ell(D(15,-3),14,3.6f,-lo,112,MOUTH,123,0,0);
    ell(U(10,-2),16,11.5f,-up,114,SCALE,120,.02f,0);ell(U(23,-1),13,8.f,-up,114.5f,SCALE,120,.04f,0);ell(U(32,-.5f),6.5f,6.2f,-up,114.6f,SCALE,120,.04f,0);
    if(op>.05f){ell(U(20,6),15,4.6f,-up,113,MOUTH,124,.06f,0);
      F fx=X+14-29*ca,fy=Y+29*sa+6;F fl=26*mn(1,op*1.3f);F fa=.10f+.9f*(1-mn(1,op*1.4f));F fk[10][3];for(int j=0;j<10;j++){F t=j/9.f;fk[j][0]=fx-fl*t*sinf(.35f)*.4f+fl*t*sinf(fa)*.6f+3*t*t;fk[j][1]=fy+fl*t*cosf(fa);fk[j][2]=2.7f*(1-t)+.6f;}if(hit<0)tube(10,fk,FANG,126,118,.2f,0);else{for(int j=0;j<10;j++){F t=j/9.f;fk[j][0]=fx-12*t+chew*0;fk[j][1]=fy+13*t;fk[j][2]=2.9f*(1-t*.5f)+.5f;}tube(10,fk,FANG,126,118,.2f,0);}ell(fx,fy-1,4.6f,3.8f,0,119,GUM,127,.1f,0);}
    F ex=X+14-19*ca,ey=Y+19*sa-5;ell(ex,ey,4.6f,4.0f,0,122,SCALD,128,-.2f,0);ell(ex,ey,3.6f,3.1f,0,124,EYE,129,.2f,0);ell(ex-.3f,ey,.9f,3.f,.1f,127,EYE,130,-.9f,1);ell(ex+1,ey-4.2f,6.2f,2.f,-up+.16f,126,SCALD,131,.12f,0);ell(U(30,-2),1.3f,1.,0,122,SCALD,132,-.6f,0);ell(X+14-10*ca,Y+10*sa+1,8,2.2f,-up-.1f,121,SCALD,133,0,0);
    if(s<.02f&&((int)(g+400)%26)<9){F l=9*sinf(((int)(g+400)%26)/9.f*3.14f);for(int k=-1;k<=1;k+=2){F t[8][3];for(int j=0;j<8;j++){F u=j/7.f;t[j][0]=X+14-37*ca-l*u;t[j][1]=Y+37*sa+3+k*l*.35f*mx(0,u-.5f)+sinf(g*1.7f)*u;t[j][2]=.75f;}tube(8,t,MOUTH,134,123,.2f,0);}}
  }
  // blood
  if(f==0)memset(dr,0,sizeof dr);
  if(hit>=0){if(hit<22)for(int n=0;n<(hit<5?26:7);n++)for(int i=0;i<260;i++)if(!dr[i].on){dr[i].on=1;dr[i].x=122+ru(-3,3);dr[i].y=226+ru(-9,9);F a=ru(-2.7,.9),sp=ru(1.5,hit<5?9:5);dr[i].vx=cosf(a)*sp*.8f;dr[i].vy=sinf(a)*sp-.6f;break;}
    for(int i=0;i<260;i++)if(dr[i].on){dr[i].vy+=.34f;dr[i].x+=dr[i].vx;dr[i].y+=dr[i].vy;if(dr[i].y>470)dr[i].on=0;ell(dr[i].x,dr[i].y,1.9f+hs(i,8),1.7f+hs(i,8),0,140,RBC,200+i,.12f,0);}
    {F o=ez(sg(hit,0,5));ell(121+jolt*.5f,229,6.5f*o,12*o,.1f,20,BLOODD,170,-.05f,0);ell(122+jolt*.5f,229,4.*o,8.5f*o,.1f,22,MOUTH,171,-.45f,0);for(int k=0;k<9;k++){F a=k*.7f;ell(121+jolt*.5f+cosf(a)*6.6f*o,229+sinf(a)*12*o,2.4f*o,3.f*o,a,23,NEWC,172+k,.02f,0);}}
    for(int k=0;k<6;k++){F L=mx(0,hit-3)*(2.6f-.33f*k);F t[14][3];for(int j=0;j<14;j++){F u=j/13.f;t[j][0]=122-k*4.2f+2.*sinf(u*5+k)+jolt*.5f;t[j][1]=230+k*3+L*u;t[j][2]=2.5f-.2f*k+(j>11?.7f:0);}if(L>1)tube(14,t,RBC,180+k,24,.05f,0);}}
  if(e)for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy,d=hypotf((x-114)*1.1f,(y-229)*.72f)-nz2(x,y)*8+(BY[j&3][i&3]/16.f-.5f)*7,R=34*(1-ez(sg(f,508,540)));if(R>3){if(d<R*.45f){mt[j][i]=PURP;sh[j][i]+=.16f;}else if(d<R)mt[j][i]=YELG,sh[j][i]+=.06f;}}
  // two scars that fade: healed
  if(e){F o=1-sg(f,518,544);for(int k=0;k<2;k++)if(o>.02f)ell(112+k*9,226+k*3,3.6f*o,2.8f*o,0,14,k||1?NEWC:RBC,190+k,-.18f,0);if(f>538&&f<558){F b=(f-538)/20.f;for(int k=0;k<6;k++){F a=k*1.047f+b;ell(117+cosf(a)*(4+18*eo(b)),227+sinf(a)*(4+18*eo(b)),1.9f*(1-b)+.4f,1.9f*(1-b)+.4f,0,150,STAR,195+k,.6f,1);}}}
}
#define INS 208
#define INL 64
static F nz2(F x,F y){return .5f*sinf(x*.13f+2.1f*sinf(y*.071f))+.32f*sinf(y*.17f+1.7f*sinf(x*.11f)+1.3f)+.26f*sinf((x+y)*.29f+sinf(x*.31f))+.2f*sinf((x-y)*.37f);}
static F LK[8][3]; static F swl; // swollen leg outline
static void legat(F y,F*xc,F*r){static F q[160][3];static F key=-1;if(key!=swl){key=swl;spl(8,LK,160,q);}int b=0;F bd=1e9;for(int i=0;i<160;i++){F d=fabsf(q[i][1]-y);if(d<bd){bd=d;b=i;}}*xc=q[b][0];*r=q[b][2];}
static void swollen(int t){ // t 0..INL
  clr(); F u=t/(F)(INL-1); F sw=powf(ez(cl(u*1.08f,0,1)),1.25f); F beat=fmodf(t,13.f),th=expf(-beat*.42f)*(.35f+.65f*sw); F S=sw*(1+.035f*th)+.03f*th; swl=S+t*1e-4f;
  F q=.30f*th*sw; shx=3*q*sinf(t*2.9f); shy=3*q*cosf(t*3.7f); cs=1.62f-.20f*sw; cx=108+6*sw+shx; cy=252+shy;
  F ng=ez(sg(u,.10f,.95f)); // evening turns into night
  static const u8 S1[7][3]={{36,20,78},{70,30,104},{124,44,116},{186,64,110},{236,98,92},{255,146,86},{255,196,112}},S2[7][3]={{6,6,26},{10,10,38},{16,16,54},{24,22,70},{34,30,86},{46,38,100},{58,48,112}};
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/1.3f+135,y=(j+.5f-H/2)/1.3f+232;F k=cl((y-10)/300,0,1)*6.6f+(BY[j&3][i&3]/16.f-.5f)*.9f;int n=(int)cl(k,0,6);F sy=222+190*ng;for(int c=0;c<3;c++)bg[j][i][c]=(u8)(S1[n][c]+(S2[n][c]-S1[n][c])*ng);F d=hypotf(x-206,y-sy);if(d<40)for(int c=0;c<3;c++)bg[j][i][c]=((const u8[]){255,232,160})[c];if(ng>.4f&&hs(i,j+900)<.0045f*(ng-.3f)&&y<250)for(int c=0;c<3;c++)bg[j][i][c]=235;F md=hypotf(x-214,y-(330-210*ez(sg(u,.35f,1))));if(ng>.3f&&md<15&&hypotf(x-221,y-4-(330-210*ez(sg(u,.35f,1))))>12)for(int c=0;c<3;c++)bg[j][i][c]=((const u8[]){244,240,214})[c];}
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F x=(i+.5f-W/2)/1.2f+140,y=(j+.5f-H/2)/1.2f+240;F h=302;F a=fabsf(x-20),b=fabsf(x-222),c=fabsf(x-140);if(a<46)h=mn(h,252+mx(0,a-34)*2.2f+3*(int)(2*hs((int)(x/7),3)));if(b<34)h=mn(h,236+mx(0,b-24)*4+3*(int)(2*hs((int)(x/6),4)));if(c<70)h=mn(h,284+mx(0,c-50)*.8f);if(y>h&&y<340)px(i,j,-40,.62f-.0055f*(y-h)-((int)(y/6)%3==0?.10f:0),MESA,-3,1);
    F X=(i+.5f-W/2)/cs+cx,Y=(j+.5f-H/2)/cs+cy;F g=322+3*sinf(X*.04f);if(Y>g){F d=(Y-g)/160;F r=sinf(Y*(.55f-.3f*d)+2.4f*sinf(X*.035f+Y*.02f));px(i,j,-30,.74f-.26f*d+.09f*(r>.55f)-.08f*(r<-.7f),SAND,-4,1);}}
  F wt=.5f*sinf(t*.5f)+1.3f*th*sw*sinf(t*2.6f);
  F K0[8][3]={{96,-20,46},{95,60,43},{92,128,36},{90,166,33},{94,205,36},{96,250,33},{97,300,24},{98,330,21}},KS[8][3]={{98,-20,50},{98,60,49},{98,128,47},{100,166,50},{107,205,62},{107,250,61},{102,292,44},{98,322,25}};
  for(int i=0;i<8;i++)for(int c=0;c<3;c++)LK[i][c]=K0[i][c]+(KS[i][c]-K0[i][c])*S+(c==0?wt:0);
  F Q[420][3];spl(8,LK,420,Q);tube(420,Q,SKIN,60,0,0,0);
  // overhang: the swelling bulges over the sock
  ell(101+wt,294+6*S,20+40*S,9+15*S,0,1.5f,SKIN,60,-.02f,0);
  // colour of every skin pixel
  F Rb=6+150*powf(u,.80f)*1.15f;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++)if(idb[j][i]==60){F x=(i+.5f-W/2)/cs+cx,y=(j+.5f-H/2)/cs+cy;F xc,r;legat(y,&xc,&r);F a=asinf(cl((x-xc)/(r+.01f),-1,1)),wx=.50f;F dx=(a-wx)*r*.92f,dy=(y-229)*.80f;F n=nz2(x*1.f-xc,y);F d=hypotf(dx,dy)-n*(9+20*sw);F dt=(BY[j&3][i&3]/16.f-.5f)*7;d+=dt;F sp=hs((int)(x/1.6f)+700,(int)(y/1.6f)+90);
      F v=sh[j][i]; if(d<Rb*.42f){mt[j][i]=BLAK;v+=.10f;}else if(d<Rb*.70f){mt[j][i]=PURP;v+=.02f+(n>.35f?.07f:0);}else if(d<Rb*1.02f){mt[j][i]=INFL;}
      if(d>Rb*.45f&&d<Rb*1.15f&&sp<.085f)mt[j][i]=d<Rb*.75f?BLAK:PURP; // burst capillaries
      if(sw>.2f){F s2=powf(cl(1-fabsf((a+.62f)/.30f),0,1),2)*cl(1-fabsf(y-222)/86,0,1);v+=.34f*sw*s2;} // stretched, shiny skin
      v+=.07f*th*sw; sh[j][i]=v;}
  // dark veins crawling up and down the leg
  for(int k=0;k<13;k++){F g=cl((u-.06f-.018f*k)*2.3f,0,1);if(g<=.02f)continue;F an=.7f+k*.483f*1.f;F x=.50f,y=229;int N=(int)(46*g);F ang=an;F P2[60][3];int n=0;for(int j=0;j<N&&j<58;j++){ang+=(hs(k,j+300)-.5f)*.62f+(sinf(ang)>0?-.018f:.018f)*cosf(ang)*(cosf(ang)>0?-1:1);x+=cosf(ang)*.050f;y+=sinf(ang)*3.0f;if(y>300||y<96||fabsf(x)>1.42f)break;F xc,r;legat(y,&xc,&r);P2[n][0]=xc+sinf(x)*r;P2[n][1]=y;P2[n][2]=(1.25f-.75f*j/46)*(1+.4f*th);n++;}
    if(n>2)tube(n,P2,BLAK,60,40,-.10f,0);}
  // blisters
  F wxc,wr;legat(229,&wxc,&wr);
  for(int k=0;k<11;k++){F g=cl((u-.40f-.045f*k)*5.f,0,1);if(g<=0)continue;F e=1+1.6f*powf(g-1,3)+.6f*(g-1)*(g-1);F y=229+(hs(k,41)-.5f)*92,a=.50f+(hs(k,42)-.55f)*1.35f;if(hypotf((a-.5f)*wr,y-229)<14)y+=26;F xc,r;legat(y,&xc,&r);F z=(3.2f+4.6f*hs(k,43))*e*(1+.10f*th);ell(xc+sinf(a)*r,y,z*1.08f,z,0,44,hs(k,44)<.4f?INFL:BLIS,60+300+k,-.04f,0);ell(xc+sinf(a)*r-z*.35f,y-z*.40f,z*.26f,z*.2f,0,60,STAR,360+k,.6f,1);}
  // the two holes, still oozing
  for(int k=0;k<2;k++){F y=222+k*16,a=.47f+.07f*k;F xc,r;legat(y,&xc,&r);F X=xc+sinf(a)*r;ell(X,y,5.2f+1.5f*S,4.4f+1.3f*S,0,50,INFL,380+k,.05f,0);ell(X,y,3.f+S,2.5f+.9f*S,0,56,BLOODD,384+k,-.25f,0);F L=10+52*u+4*th;F T2[20][3];for(int j=0;j<20;j++){F w=j/19.f,yy=y+2+L*w;legat(yy,&xc,&r);T2[j][0]=xc+sinf(a)*r+1.6f*sinf(w*6+k*2);T2[j][1]=yy;T2[j][2]=1.7f-.5f*w+(j>17?1.f:0);}tube(20,T2,RBC,388+k,52,-.06f,0);}
  // sock and boot, squeezed
  F q2[60][3];F s2[3][3]={{97+wt*.4f,310,26},{98,320,27},{98,344,25}};spl(3,s2,40,q2);tube(40,q2,SOCK,64,6,0,0);for(int j=0;j<7;j++)ell(98-21+j*7,322,1.,12,0,13.5f,SOCK,64,-.2f,1);ell(97+wt*.4f,309,28+3*S,6,0,14,SOCK,65,.08f,0);
  F b1[3][3]={{98,338,29},{98,362,30},{100,392,31}};spl(3,b1,50,q2);tube(50,q2,BOOT,66,14,.02f,0);ell(98,338,30,8,0,23,BOOT,67,.12f,0);ell(70,396,46,22,.10f,16,BOOT,66,.02f,0);ell(40,402,26,17,0,17,BOOT,68,.10f,0);ell(100,398,34,20,0,16,BOOT,66,0,0);for(int j=0;j<6;j++){F Y=346+j*8.4f;F l[8][3];for(int i=0;i<8;i++){l[i][0]=78-j*2.4f+i*4.;l[i][1]=Y+((j&1)?i*.8f:-i*.8f+5);l[i][2]=1.3f;}tube(8,l,SOCK,70+j,30,.1f,0);}
  F s1[3][3]={{95,-30,58},{95,30,57},{94,74,55}};for(int i=0;i<3;i++)s1[i][0]+=wt*.4f;spl(3,s1,60,q2);tube(60,q2,SHORT,62,60,-.02f,0);ell(94+wt*.4f,74,55,6,0,61,SHORT,63,-.22f,0);
  resolve(0);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){int id=idb[j][i];if(mt[j][i]&&(id<0||(id>=62&&id<100))){F k=(id<0?.66f:.46f)*ng;static const F tc[3]={.30f,.32f,.62f};for(int c=0;c<3;c++)out[j][i][c]=(u8)(out[j][i][c]*(1-k)+out[j][i][c]*tc[c]*k);}}
}
int main(int c,char**a){
  for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  int f0=c>2?atoi(a[2]):0,f1=c>3?atoi(a[3]):NF;FILE*o=fopen(a[1],"wb");build();
  for(int f=0;f<NF&&f<f1;f++){if(f==INS)for(int t=0;t<INL;t++){swollen(t);if(f>=f0)fwrite(out,1,sizeof out,o);}int in=f>=T_IN-2&&f<T_EX;if(in)step(f);if(0){static int skip=0;(void)skip;}
    if(in)inside(f);else outside(f);F fl=(f==11?.45f:f==T_IN+5?.35f:0);resolve(fl);if(f>=f0)fwrite(out,1,sizeof out,o);
    if(f==T_AV||f==120||f==235||f==370||f==T_EX-2){int A=0,L=0;for(int i=0;i<np;i++){A+=p[i].st==ATT;L+=p[i].st==LOO;}fprintf(stderr,"f%d att %d/%d loose %d venom %d\n",f,A,nt,L,nv());}}
  fclose(o);return 0;}
