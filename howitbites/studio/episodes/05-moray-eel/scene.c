// HOW IT BITES 5, moray eel: everything is a solid (distance fields), lit, then drawn as pixel art. usage: scene out.rgb out.gl [f,f,f]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/wait.h>
#define W 360
#define H 640
typedef float F; typedef unsigned char u8; typedef struct{F x,y,z;}V;
#define I_ static inline __attribute__((always_inline))
I_ V v(F x,F y,F z){V a={x,y,z};return a;} I_ V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} I_ V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} I_ V mul(V a,F k){return v(a.x*k,a.y*k,a.z*k);} I_ F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} I_ F len(V a){return sqrtf(dot(a,a));} I_ V nrm(V a){return mul(a,1/(len(a)+1e-9f));} I_ V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
I_ F mn(F a,F b){return a<b?a:b;} I_ F mx(F a,F b){return a>b?a:b;} I_ F cl(F x,F a,F b){return x<a?a:x>b?b:x;} I_ F mix(F a,F b,F t){return a+(b-a)*t;}
I_ F sg(F f,F a,F b){return cl((f-a)/(b-a),0,1);} I_ F ez(F u){return u*u*(3-2*u);} I_ F eo(F u){return 1-(1-u)*(1-u)*(1-u);} I_ F ei(F u){return u*u;}
I_ F smin(F a,F b,F k){F h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;} I_ F smax(F a,F b,F k){return -smin(-a,-b,k);}
I_ void rot(F*x,F*y,F a){F c=cosf(a),s=sinf(a),X=*x;*x=c*X-s**y;*y=s*X+c**y;}
I_ F hs(int i,int k){unsigned h=i*374761393u+k*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65536.f;}
I_ F h3(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65536.f;}
static F vn(V p){F fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int X=fx,Y=fy,Z=fz;F a=ez(p.x-fx),b=ez(p.y-fy),c=ez(p.z-fz);F r[2];for(int k=0;k<2;k++){F q0=mix(h3(X,Y,Z+k),h3(X+1,Y,Z+k),a),q1=mix(h3(X,Y+1,Z+k),h3(X+1,Y+1,Z+k),a);r[k]=mix(q0,q1,b);}return mix(r[0],r[1],c)*2-1;}
static F fbm(V p){return vn(p)*.6f+vn(mul(p,2.1f))*.3f+vn(mul(p,4.3f))*.15f;}
I_ F seg3(V p,V a,V b,F ra,F rb){V pa=sub(p,a),ba=sub(b,a);F h=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);return len(sub(pa,mul(ba,h)))-mix(ra,rb,h);}
static F rcone(V p,V a,V b,F r1,F r2){V ba=sub(b,a);F l2=dot(ba,ba),rr=r1-r2,a2=l2-rr*rr,il2=1/l2;V pa=sub(p,a);F y=dot(pa,ba),z=y-l2;V x_=sub(mul(pa,l2),mul(ba,y));F x2=dot(x_,x_),y2=y*y*l2,z2=z*z*l2;F k=(rr>0?1:-1)*rr*rr*x2;if((z>0?1:-1)*a2*z2>k)return sqrtf(x2+z2)*il2-r2;if((y>0?1:-1)*a2*y2<k)return sqrtf(x2+y2)*il2-r1;return (sqrtf(x2*a2*il2)+y*rr)*il2-r1;}
I_ F ellip(V p,V r){F k0=len(v(p.x/r.x,p.y/r.y,p.z/r.z)),k1=len(v(p.x/(r.x*r.x),p.y/(r.y*r.y),p.z/(r.z*r.z)));return k0*(k0-1)/(k1+1e-9f);}
// ---------------------------------------------------------------- colours: seven steps, dark to light, blended in between
enum{M_NO,SKIN,SKCUT,DERM,FAT,FASC,MUS,VEIN,NERV,BLD,LIP,LIPC,GUM,TOOTH,SHK,SHKC,GLO,CAV,HAIR,EYW,IRIS,PUP,RBC,PLT,FIB,GRAN,NCAP,PURP,INFL,WOOD,SEAM,ROPE,NAIL,CAPI,BONE,WHT,NEWS,EELY,EELD,EELB,ROCK,COR,TEND,THR,STL,NM};
static const char*HX[NM][7]={{0},
{"4a1c22","7e3a36","b46a54","dc9870","f4c092","ffdcb4","fff2dc"},{"5a2430","94504a","c88468","ecb48c","ffd6ae","ffe9cc","fff6e6"},{"4a1230","84284a","b84a5e","de7478","f49c94","ffc2b2","ffe2d4"},{"6a3428","a4643c","d49858","eec07c","f8dca8","fff0d0","fffaec"},{"6a3a4a","a87078","d4a8a4","f0d0c8","fcead8","fff6ec","ffffff"},
{"2a0410","54091c","860f26","b42030","d63c40","ee6a5c","ffb09c"},{"140c3a","241c66","38349a","5654c8","7c84ea","acb8fa","e6ecff"},{"6a3c04","a8700c","dca020","ffcc40","ffe47c","fff4bc","ffffec"},{"30020a","5c0410","94081a","cc1424","f03834","ff7a62","ffd2c0"},{"4a0c2c","861c44","c03c60","e8647c","ff9494","ffc2b0","ffe8d6"},{"6a1c34","a83c50","d86a74","f4989a","ffbeb8","ffdcd2","fff2ec"},
{"4e1030","88264a","c04862","e87a84","ffa6a2","ffcabe","ffeadf"},{"5c4a4a","948074","ccb8a0","ece0c8","faf6e6","ffffff","ffffff"},{"140c1a","2a1c2c","483444","6c5058","947468","bc9c80","e2c8a4"},{"24101e","442232","6a3a48","8e585c","b07c78","cea49a","e8ccc0"},{"062c30","0c5450","169070","34cc84","74f49c","b8ffb8","f0ffe4"},{"12040e","26081a","420e28","641a38","8a2c4a","b04c60","d07c80"},
{"0c0608","1e100e","382018","563624","785036","9c7450","c4a07a"},{"3c3a6a","787aac","b4bade","dce2f4","f4f8ff","ffffff","ffffff"},{"043c34","0a6c54","18a478","4cd890","92f8ac","ccffc8","f4ffec"},{"020206","06060e","0c0c18","161626","2a2a40","4a4a66","8a8aa8"},{"3a0412","6e0a18","a81622","dc2c2c","f8584a","ff9478","ffd4be"},{"3a2458","64468a","9474b8","bca4dc","dccaf0","f2e8fc","ffffff"},{"6a5a3a","a89868","d8ca98","f2eac4","fffae0","ffffff","ffffff"},
{"4c0a24","8a1c38","c43c4c","ec6a68","ff9a8c","ffc6b4","ffe8dc"},{"4a0412","8c0e1c","cc2428","f44c3c","ff7e60","ffb496","ffe2d0"},{"160620","2e0c3c","4c1a5c","70307c","94509a","b87cb4","dcb0d0"},{"5a1020","942430","cc4848","f07464","ff9c84","ffc4ac","ffe6d6"},{"1c1018","34201e","523428","744a32","966440","b48452","d4a86c"},{"140a0e","22141a","342026","483034","5e4444","7a5c58","9a7c74"},{"2c1c40","503470","7850a0","a078c8","c4a4e4","e2cef4","f8f0ff"},{"8a4a58","c07c80","e8a8a4","fac8be","ffe2d8","fff2ec","ffffff"},{"3a0a2a","7a1434","b82a40","e84c48","ff7a64","ffaa90","ffdcc8"},{"5a4a5e","948298","c8bcc0","e8e0dc","f8f4ec","ffffff","ffffff"},{"8898b8","b0c0dc","d4e0f2","f0f6ff","ffffff","ffffff","ffffff"},{"6a2c30","a85850","dc9080","f8bca4","ffd8c4","ffeadc","fff8f0"},
{"3a2a08","74560c","b88c14","e8bc28","ffdc50","fff08c","fffcd8"},{"14080a","2a1210","48201a","6a3422","8c4e30","b47848","dcac78"},{"5a3a1c","9c743c","d4ac68","f4d898","fff0c4","fffae4","ffffff"},{"0c1030","1a2450","2e3c70","4a5a8c","6c80a8","98accc","c8d8ec"},{"4a0a34","8c1c50","cc3c68","f46c7c","ff9c94","ffc8b8","fff0e4"},{"5a5470","9088a8","c4bed4","e8e4f0","fbf9ff","ffffff","ffffff"},{"04304a","0a5c84","1490c0","30c4ec","7ce4ff","c4f6ff","ffffff"},{"2a3040","566074","8c98ac","c0ccd8","e8f0f6","ffffff","ffffff"}};
static u8 PAL[NM][7][3];
static void ramp(int m,F s,F*c){s=cl(s,0,.9999f)*6;int k=(int)s;F t=s-k;for(int i=0;i<3;i++)c[i]=PAL[m][k][i]+(PAL[m][k+1][i]-PAL[m][k][i])*t;}
typedef struct{int m,id;F e,sp,ds,rough;}Hit; // material, outline id, emission, gloss, shade offset
// ---------------------------------------------------------------- frame
static F T; static int SC; // local time and scene
static V ro,cu,cv,cw; static F foc; static V LD; static F SHX,SHY;
static void cam(V o,V t,F width,F roll){ro=o;cw=nrm(sub(t,o));cu=nrm(crs(cw,v(sinf(roll),cosf(roll),0)));cv=crs(cu,cw);foc=(W/2)/(width*.5f)*len(sub(t,o));} // width: how many units fit across the frame at the target
static int proj(V p,F*x,F*y){V d=sub(p,ro);F z=dot(d,cw);if(z<.1f)return 0;*x=W/2+foc*dot(d,cu)/z+SHX;*y=H/2-foc*dot(d,cv)/z+SHY;return 1;}
static F map(V p); static void mat(V p,V n,Hit*h); static void sky(F x,F y,V d,F*c); static void fog(F t,V p,F*c); static F TMAX=140; static F AMB=.20f,KEY=.72f,RIM=.20f,SPQ=1;static int SHAD=1;static F BB=0; // BB>0: nothing in front of z=BB, start there
static const u8 BY[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
static F rgb[H][W][3],glw[H][W],dep[H][W];static int idm[H][W];static u8 out[H][W][3],gl[H][W];
static F T0[H/8][W/8];
static void draw(){
  for(int j=0;j<H/8;j++)for(int i=0;i<W/8;i++){F sx=(i*8+4-W/2-SHX)/foc,sy=-(j*8+4-H/2-SHY)/foc;V d=nrm(add(cw,add(mul(cu,sx),mul(cv,sy))));F t=.5f,k=6.2f/foc;if(BB!=0&&d.z<0&&ro.z>BB)t=(ro.z-BB)/-d.z*.985f;for(int s=0;s<60;s++){F h=map(add(ro,mul(d,t)));F r=k*t;if(h<r*1.25f)break;t+=(h-r)*.9f;if(t>TMAX)break;}T0[j][i]=t;}
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F sx=(i+.5f-W/2-SHX)/foc,sy=-(j+.5f-H/2-SHY)/foc;V d=nrm(add(cw,add(mul(cu,sx),mul(cv,sy))));
    F t=T0[j/8][i/8];int hit=0;F h=1;if(t<=TMAX)for(int s=0;s<80;s++){h=map(add(ro,mul(d,t)));if(h<.0009f*t){hit=1;break;}t+=h*.92f;if(t>TMAX)break;}if(!hit&&h<.02f*t&&t<TMAX)hit=1;
    F*c=rgb[j][i];glw[j][i]=0;if(!hit){sky(i,j,d,c);idm[j][i]=0;dep[j][i]=1e6;continue;}
    V p=add(ro,mul(d,t));F e=.0012f*t+.0025f;V n=nrm(add(add(mul(v(1,-1,-1),map(add(p,v(e,-e,-e)))),mul(v(-1,-1,1),map(add(p,v(-e,-e,e))))),add(mul(v(-1,1,-1),map(add(p,v(-e,e,-e)))),mul(v(1,1,1),map(add(p,v(e,e,e)))))));
    Hit q={SKIN,1,0,.2f,0,.5f};mat(p,n,&q);F u=foc/t; // pixels per unit
    F dif=mx(0,dot(n,LD)),sh=1;if(SHAD&&dif>0){F s=.12f+2.f/u;for(int k=0;k<16;k++){F a=map(add(p,mul(LD,s)));sh=mn(sh,.5f+7*a/s*.5f);if(sh<.03f)break;s+=cl(a,.16f,3.2f);if(s>26)break;}sh=cl(sh,0,1);sh=sh*sh*(3-2*sh);}
    F ao=0,w=1;for(int k=1;k<5;k++){F s=.22f*k*k*.5f;ao+=w*mx(0,s-map(add(p,mul(n,s))))/s;w*=.62f;}ao=cl(1-.42f*ao,0,1);
    F fr=powf(1-mx(0,-dot(n,d)),3);V hv=nrm(sub(LD,d));F sp=powf(mx(0,dot(n,hv)),mix(90,14,q.rough))*q.sp*sh;
    F s=(AMB+.12f*n.y)*ao+KEY*dif*sh*(.55f+.45f*ao)+RIM*fr*ao+q.ds;s=mx(s,q.e);s=cl(s,0,1);s=s<.80f?s:.80f+(s-.80f)*.6f;s=mx(s,mn(1,s+sp*SPQ));
    s+=(BY[j&3][i&3]/16.f-.47f)*.045f;s=cl(s,0,.999f);s=(floorf(s*17)+.5f)/17;ramp(q.m,s,c);if(q.e>0)glw[j][i]=q.e;fog(t,p,c);idm[j][i]=q.id;dep[j][i]=t;}
  // outlines: where one thing ends in front of another
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F k=1;if(idm[j][i]){static const int D[4][2]={{1,0},{-1,0},{0,1},{0,-1}};for(int q=0;q<4;q++){int x=i+D[q][0],y=j+D[q][1];if(x<0||y<0||x>=W||y>=H)continue;if(dep[y][x]<dep[j][i]*.985f-.0f&&idm[y][x]!=idm[j][i])k=mn(k,.42f);else if(!idm[y][x]&&(D[q][0]>0||D[q][1]>0))k=mn(k,.5f);}}
    for(int c=0;c<3;c++)out[j][i][c]=(u8)cl(rgb[j][i][c]*k+(1-k)*(c==2?18:8),0,255);gl[j][i]=(u8)(cl(glw[j][i],0,1)*200);}
}
// flat marks on top (arrows, stars), in screen pixels
static void tri2(F x0,F y0,F x1,F y1,F x2,F y2,int r,int g,int b,F a){F A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<.5f)return;for(int j=mx(0,mn(y0,mn(y1,y2)));j<=mn(H-1,mx(y0,mx(y1,y2)));j++)for(int i=mx(0,mn(x0,mn(x1,x2)));i<=mn(W-1,mx(x0,mx(x1,x2)));i++){F X=i+.5f,Y=j+.5f,p=((x1-X)*(y2-Y)-(x2-X)*(y1-Y))/A,q=((x2-X)*(y0-Y)-(x0-X)*(y2-Y))/A,w=1-p-q;if(p<0||q<0||w<0)continue;if(BY[j&3][i&3]/16.f>=a)continue;out[j][i][0]=r;out[j][i][1]=g;out[j][i][2]=b;gl[j][i]=mx(gl[j][i],110);}}
static void chev(F x,F y,F an,F s,F a){F c=cosf(an),n=sinf(an);
#define CX(u,w_) (x+(u)*c-(w_)*n)
#define CY(u,w_) (y+(u)*n+(w_)*c)
  for(int o=1;o>=0;o--){F e=o?1.8f:0;int r=o?14:140,g=o?20:236,b=o?50:255;F u0=-s*.55f-e,u1=s*.65f+e,w1=s*.95f+e,th=s*.75f+e;for(int q=-1;q<=1;q+=2){tri2(CX(u1,0),CY(u1,0),CX(u0,q*w1),CY(u0,q*w1),CX(u0-th*.6f,q*w1*.86f),CY(u0-th*.6f,q*w1*.86f),r,g,b,a);tri2(CX(u1,0),CY(u1,0),CX(u0-th*.6f,q*w1*.86f),CY(u0-th*.6f,q*w1*.86f),CX(u1-th*1.25f,0),CY(u1-th*1.25f,0),r,g,b,a);}}}
static void star2(F x,F y,F r){for(int k=0;k<8;k++){F a=k*.7854f,l=k&1?r*.45f:r,w=r*.13f;tri2(x+cosf(a)*l,y+sinf(a)*l,x-sinf(a)*w,y+cosf(a)*w,x+sinf(a)*w,y-cosf(a)*w,255,255,255,1);}}
static void impact(int inv){for(int j=0;j<H;j++)for(int i=0;i<W;i++){int l=out[j][i][0]*3+out[j][i][1]*6+out[j][i][2];int k=l>1350?2:l>640?1:0;static const u8 A[3][3]={{20,4,16},{220,20,40},{255,244,226}};memcpy(out[j][i],A[inv?2-k:k],3);gl[j][i]=0;}}

// ================================================================ hand: poseable fingers. own axes X fingers, Y thumb side, Z palm
static struct{int on;V o,X,Y,Z;F s;F fl[4][3];F spl[4];F th;F sw,wound,bru,scar,rag,wet,sm;V AP;}Hd;static V FJ[4][4],TJ[4],WP;static F FA[4][3];
static const F FY[4]={2.95f,1.0f,-.95f,-2.75f},FX[4]={0,.45f,.1f,-.8f},FL[4][3]={{4.1f,2.6f,2.0f},{4.6f,3.0f,2.1f},{4.2f,2.8f,2.0f},{3.3f,2.1f,1.8f}},FR_[4]={1.06f,1.10f,1.04f,.92f};
static void handpose(void){for(int i=0;i<4;i++){F a=0;V p=v(FX[i],FY[i],0);FJ[i][0]=p;for(int k=0;k<3;k++){a+=Hd.fl[i][k];FA[i][k]=a;F c=cosf(a);V d=v(c*cosf(Hd.spl[i]),sinf(Hd.spl[i])*(.3f+.7f*fabsf(c)),sinf(a));p=add(p,mul(nrm(d),FL[i][k]));FJ[i][k+1]=p;}}
  static const V R0[4]={{-6.4f,2.4f,.5f},{-3.7f,5.2f,1.5f},{-1.5f,6.4f,2.3f},{.3f,6.7f,2.9f}},U0[4]={{-6.4f,2.4f,.5f},{-4.4f,5.6f,.9f},{-4.3f,8.6f,.7f},{-4.9f,10.9f,.4f}};for(int k=0;k<4;k++)TJ[k]=add(mul(R0[k],1-Hd.th),mul(U0[k],Hd.th));
  F a=FA[0][0];V m=add(mul(FJ[0][0],.14f),mul(FJ[0][1],.86f));WP=add(m,mul(v(-sinf(a),0,cosf(a)),.95f));}
static V hl(V p){V q=sub(p,Hd.o);F k=1/Hd.s;return v(dot(q,Hd.X)*k,dot(q,Hd.Y)*k,dot(q,Hd.Z)*k);}
static V hw(V q){return add(Hd.o,mul(add(add(mul(Hd.X,q.x),mul(Hd.Y,q.y)),mul(Hd.Z,q.z)),Hd.s));}
static F fing(V q,int i,F g){F r=FR_[i]*g;F d=smin(seg3(q,FJ[i][0],FJ[i][1],r*1.08f,r*.98f),seg3(q,FJ[i][1],FJ[i][2],r*1.0f,r*.92f),.35f);return smin(d,seg3(q,FJ[i][2],FJ[i][3],r*.93f,r*.80f),.3f);}
static F handd(V p,int*wh){V q=hl(p);*wh=0;F s=Hd.s;V a=v(q.x,q.y*.86f,q.z*1.12f);F b0=len(sub(q,v(-1,1.5f,1)))-13.5f;F fa=seg3(a,v(-9,-.1f,0),v(-44,-.6f,0),2.55f,4.3f)*.88f;if(b0>4)return mn(b0,fa)*s;
  F g=1+.42f*Hd.sw,g1=1+.60f*Hd.sw;F D=smin(fa,seg3(a,v(-9.5f,0,0),v(-6,0,0),2.45f,2.5f)*.88f,1);
  F pm=1e9;for(int i=0;i<4;i++)pm=smin(pm,seg3(q,v(-6.6f,FY[i]*.55f,-.1f),v(FX[i],FY[i]*(1+.10f*Hd.sw),0),1.45f*g,1.22f*g),1.1f);
  pm=smin(pm,ellip(sub(q,v(-4.6f,2.3f,1.0f)),v(2.9f*g,1.7f*g,1.45f*g)),.9f);pm=smin(pm,ellip(sub(q,v(-4.9f,-2.0f,.8f)),v(2.8f*g,1.4f*g,1.2f*g)),.9f);D=smin(D,pm,1.3f);
  F th=smin(seg3(q,TJ[0],TJ[1],1.45f*g,1.18f*g),seg3(q,TJ[1],TJ[2],1.12f*g,1.05f*g),.4f);th=smin(th,seg3(q,TJ[2],TJ[3],1.05f*g,.86f*g),.3f);D=smin(D,th,.9f);
  for(int i=0;i<4;i++){F f=fing(q,i,i==0?g1:g);D=i==0?smin(D,f,.45f):smin(D,f,.32f);}
  if(Hd.wound>0){V w=sub(q,WP);F r=len(v(w.x*.60f+w.y*.35f,w.y*1.45f-w.x*.25f,w.z*.8f));F an=atan2f(w.y,w.x);F R=r-.80f*Hd.wound*(1+.05f*sinf(an*2+1)+.20f*vn(v(q.x*1.8f+3,q.y*2.1f,1)));F lip=.10f*expf(-powf(R-.25f,2)*14);D-=lip;if(-R>D-.03f)*wh=1;D=smax(D,-R,.08f);}
  return D*s*.94f;}
static void handm(V p,int wh,Hit*h){V q=hl(p);h->m=SKIN;h->id=1;h->sp=.16f+.3f*Hd.wet+.35f*Hd.sw;h->rough=.45f;h->ds=.05f+.02f*vn(mul(q,1.5f));
  V w=sub(q,WP);F R=len(v(w.x*.60f+w.y*.35f,w.y*1.45f-w.x*.25f,w.z*.8f));
  if(wh){F e=.80f*Hd.wound-R;h->id=3;h->sp=1;h->rough=.12f;if(e<.10f){h->m=DERM;h->ds=.05f;}else{h->m=BLD;h->ds=-.02f+.05f*sinf(w.y*6);}return;}
  int bi=0;F bd=1e9;for(int i=0;i<4;i++){F f=fing(q,i,1);if(f<bd){bd=f;bi=i;}}F td=mn(seg3(q,TJ[1],TJ[2],1.1f,1.05f),seg3(q,TJ[2],TJ[3],1.05f,.86f));
  if(bd<.5f+.7f*Hd.sw&&bd<td){h->id=4+bi;for(int k=1;k<3;k++){V u=nrm(sub(FJ[bi][k+1],FJ[bi][k-1]));F x=fabsf(dot(sub(q,FJ[bi][k]),u));if(x<.10f)h->ds-=.15f;else if(x>.32f&&x<.42f)h->ds-=.07f;}
    F a=FA[bi][2];V bk=v(sinf(a),0,-cosf(a)),dr=nrm(sub(FJ[bi][3],FJ[bi][2]));V n=sub(q,FJ[bi][3]);F al=dot(n,dr),up=dot(n,bk),sd=n.y;if(up>.20f&&powf((al+.20f)/1.0f,4)+powf(sd/.68f,4)<1){h->m=NAIL;h->sp=.9f;h->rough=.1f;h->ds=al>.45f?.25f:al<-.75f?.18f:.06f;h->id=12;}}
  else if(td<.5f+.7f*Hd.sw){h->id=9;V u=nrm(sub(TJ[3],TJ[1]));F x=fabsf(dot(sub(q,TJ[2]),u));if(x<.10f)h->ds-=.15f;V dr=nrm(sub(TJ[3],TJ[2]));V n=sub(q,TJ[3]);F al=dot(n,dr);V bk=nrm(add(v(0,.05f,-1),mul(dr,.0f)));if(dot(n,bk)>.30f&&al>-1.1f&&al<.75f){h->m=NAIL;h->sp=.9f;h->rough=.1f;h->ds=.06f;h->id=12;}}
  else if(q.z>.3f&&q.x>-7&&q.x<.5f){F l1=fabsf(q.x+2.3f+.10f*(q.y-1)*(q.y-1)-.4f),l2=fabsf(len(v(q.x+3.6f,q.y-3.8f,0))-3.2f),l3=fabsf(q.x+3.6f+.35f*sinf(q.y));if((l1<.09f&&q.y<2.6f)||(l2<.09f&&q.x>-5.6f)||(l3<.07f&&q.y>-2&&q.y<2.6f))h->ds-=.14f;}
  if(Hd.bru>0){F N=fbm(mul(q,.42f));F e=len(sub(q,WP))-Hd.bru*19-N*(2+4*Hd.bru);if(e<-2.4f){if(h->m!=NAIL)h->m=PURP;h->ds+=.05f+(N>.12f?.09f:0)-(N<-.28f?.06f:0);}else if(e<0&&h->m!=NAIL)h->m=INFL;}
  if(Hd.rag>0&&q.z>.2f&&h->m!=NAIL&&bi==0&&bd<.9f){for(int i=0;i<2;i++){F Ln=(i?1.7f:3.0f)*Hd.rag,dx=-w.x-.7f,xo=w.y-(i?.42f:-.18f)-.10f*sinf(q.x*1.3f+i);F wd=.17f+.10f*expf(-powf(dx-Ln+.3f,2)*6);if(dx>-.3f&&dx<Ln&&fabsf(xo)<wd){h->m=BLD;h->sp=.9f;h->rough=.12f;h->ds=.05f;h->id=3;}}}
  if(Hd.sm>0&&h->m!=NAIL){V u=sub(q,Hd.AP);F e=len(v(u.x*.8f,u.y,u.z*.7f))-Hd.sm*(1+.35f*vn(mul(q,1.7f)));int b=e<0;for(int i=0;i<3;i++){static const F O[3]={-.45f,.1f,.5f},Q[3]={1.5f,2.6f,1.1f};F dy=-u.y,xo=u.x-O[i]*Hd.sm-.08f*sinf(q.y*2+i),L=Q[i]*Hd.sm*1.2f;if(u.z>-1.2f&&dy>0&&dy<L&&fabsf(xo)<.13f+.09f*expf(-powf(dy-L+.3f,2)*6))b=1;}if(b){h->m=BLD;h->sp=1;h->rough=.12f;h->ds=.04f;h->id=3;}}
  if(Hd.scar>0&&fabsf(R-.55f)<.12f&&h->m==SKIN)h->m=INFL;}
// ================================================================ moray, outside. own axes X forward, Y up
#define NB 9
static struct{int on;V o,X,Y,Z;F s,open,lid,smile,bulge,pup;V look;V N[NB],U[NB];F R[NB];F cheek;}E;
static void frame3(V d,V up,V*X,V*Y,V*Z){*X=nrm(d);*Z=nrm(crs(*X,up));*Y=crs(*Z,*X);}
static V bez(V a,V b,V c,V d,F t){F u=1-t;return add(add(mul(a,u*u*u),mul(b,3*u*u*t)),add(mul(c,3*u*t*t),mul(d,t*t*t)));}
static V ew(V q){return add(E.o,mul(add(add(mul(E.X,q.x),mul(E.Y,q.y)),mul(E.Z,q.z)),E.s));}
static F EB=11;static void eelpose(V o,V dir,V up,V hole,V hdir,F thin){E.o=o;frame3(dir,up,&E.X,&E.Y,&E.Z);V a=ew(v(-4,0,0)),b=ew(v(-EB,-.6f,0));F L=len(sub(a,hole));V c=add(hole,mul(nrm(hdir),L*.42f));for(int i=0;i<NB;i++){F t=i/(NB-1.f);E.N[i]=bez(a,b,c,hole,t);V q=bez(a,b,c,hole,mn(1,t+.05f)),r=bez(a,b,c,hole,mx(0,t-.05f));V X,Y,Z;frame3(sub(r,q),E.Y,&X,&Y,&Z);E.U[i]=Y;E.R[i]=E.s*mix(3.25f,3.9f,t)*(1-thin*sinf(3.1416f*mn(1,t*1.05f)));}}
static V el(V p){V q=sub(p,E.o);F k=1/E.s;return v(dot(q,E.X)*k,dot(q,E.Y)*k,dot(q,E.Z)*k);}
enum{K_BODY=20,K_FIN,K_UP,K_LO,K_TOO,K_EYE,K_LID,K_NOS,K_MOU};
static F jawh(F x){return mix(1.75f,.72f,sg(x,0,8.6f));} // half width of the jaw at x
static F eeld(V p,int*K){F D=1e9;*K=K_BODY;
#define UE(x,i) {F u_=(x);if(u_<D){D=u_;*K=i;}}
  F fin=1e9;for(int i=0;i<NB-1;i++){V a=E.N[i],b=E.N[i+1],pa=sub(p,a),ba=sub(b,a);F h=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);V w=sub(pa,mul(ba,h));F r=mix(E.R[i],E.R[i+1],h),l=len(w)-r;D=mn(D,l);V U=nrm(add(mul(E.U[i],1-h),mul(E.U[i+1],h)));F up=dot(w,U),sd=sqrtf(mx(0,dot(w,w)-up*up));{V Xd=nrm(ba);F al=dot(w,Xd);V w2=sub(w,mul(Xd,al));F u2=dot(w2,U),s2=sqrtf(mx(0,dot(w2,w2)-u2*u2));fin=mn(fin,mx(mx(s2-.30f*E.s,fabsf(al)-1.3f*E.s),mx(u2-r-1.25f*E.s,-u2)));}}
  UE(fin*.8f,K_FIN)
  V q=el(p);F bnd=len(sub(q,v(2.5f,0,0)))-10.5f;if(bnd>2.5f){F b=bnd*E.s;if(b<D){D=b;*K=K_BODY;}return D*.92f;}
  F az=fabsf(q.z);F S=E.s;
  V u=v(q.x,q.y-.25f,q.z*1.12f);F ou=E.open*.42f,ol=E.open*.62f;rot(&u.x,&u.y,-ou);F uw=smin(rcone(u,v(-3.2f,.4f,0),v(2.2f,.95f,0),3.2f,2.35f),rcone(u,v(2.2f,.95f,0),v(8.3f,.35f,0),2.35f,1.05f),.9f);uw=smax(uw,-(u.y+.02f)-mx(0,-u.x)*4,.22f);
  V l=v(q.x,q.y+.25f,q.z*1.12f);rot(&l.x,&l.y,ol);F lw=smin(rcone(l,v(-3.2f,-.6f,0),v(2.0f,-.75f,0),2.9f,1.8f),rcone(l,v(2.0f,-.75f,0),v(8.0f,-.35f,0),1.8f,.85f),.8f);lw=smax(lw,(l.y-.02f)-mx(0,-l.x)*4,.22f);
  F tl=len(v(q.x+3.2f,q.y,q.z))-3.35f-.9f*E.cheek;uw=smin(uw,tl,1.2f);lw=smin(lw,tl,1.2f);
  F cav=ellip(sub(q,v(.4f,-.1f,0)),v(2.6f,mix(.1f,2.0f,E.open),1.45f));uw=smax(uw,-cav,.3f);lw=smax(lw,-cav,.3f);
  UE(uw*S*.88f,K_UP)UE(lw*S*.88f,K_LO)if(E.open>.05f){F mo=len(sub(q,v(-1.6f,-.1f,0)))-2.3f;UE(mo*S,K_MOU)}
  // needle teeth, leaning back
  for(int j=0;j<2;j++){V t=j?l:u;F sgn=j?-1:1;F c=(t.x-1.2f)/.98f;int k=(int)floorf(c+.5f);for(int e=-1;e<=1;e++){int i=k+e;if(i<0||i>6)continue;F x=1.2f+i*.98f+(j?.45f:0),z=jawh(x)*.86f;F Ln=(1.15f+.75f*hs(i,j+3))*(i>4?1.15f:1);V b=v(x,.15f*sgn,z),tp=v(x-.62f,-Ln*sgn,z*.90f);UE(rcone(v(t.x,t.y,fabsf(t.z)),b,tp,.27f,.03f)*S*.85f,K_TOO)}
    if(!j)for(int i=0;i<3;i++){F x=3.2f+i*1.7f;UE(rcone(t,v(x,.2f,0),v(x-.7f,-1.35f,0),.27f,.03f)*S*.85f,K_TOO)}}
  V e=v(u.x-4.1f,u.y-2.15f,fabsf(u.z)-1.62f);F er=.98f+.35f*E.bulge;F ey=len(e)-er;UE(ey*S*.95f,K_EYE)if(E.lid>0){F pl=e.y-er*(1-2.05f*E.lid)+.18f*e.x;F ld=smax(len(e)-er*1.13f,-pl,.1f);UE(ld*S*.95f,K_LID)}
  UE(rcone(v(u.x,u.y,fabsf(u.z)),v(8.2f,1.0f,.55f),v(9.2f,2.0f,.75f),.30f,.24f)*S*.9f,K_NOS)
  return D*.92f;}
static F vF1,vF2;static int vI;
static void vor3(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);vF1=vF2=9;for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){F a=X+i+.15f+.7f*h3(X+i,Y+j,Z+k)-p.x,b=Y+j+.15f+.7f*h3(X+i+57,Y+j,Z+k)-p.y,c=Z+k+.15f+.7f*h3(X+i,Y+j+91,Z+k)-p.z,d=sqrtf(a*a+b*b+c*c);if(d<vF1){vF2=vF1;vF1=d;vI=X+i+7*(Y+j)+31*(Z+k);}else if(d<vF2)vF2=d;}}
static void eelskin(V q,F belly,Hit*h){vor3(mul(q,.62f));h->m=EELY;h->ds=.02f+.03f*vn(mul(q,2));if(belly>.38f+.06f*sinf(q.x*2.2f)){h->m=EELB;h->ds=0;}else if(vF2-vF1>.17f){h->m=EELD;h->ds=.06f+.05f*(vF1<.22f);}h->sp=.55f;h->rough=.22f;}
static void eelm(V p,int K,Hit*h){V q=el(p);h->id=K;switch(K){
  case K_BODY:case K_FIN:{int b=0;F bd=1e9,bh=0;for(int i=0;i<NB-1;i++){V a=E.N[i],ba=sub(E.N[i+1],a),pa=sub(p,a);F t=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);F l=len(sub(pa,mul(ba,t)));if(l<bd){bd=l;b=i;bh=t;}}V a=add(mul(E.N[b],1-bh),mul(E.N[b+1],bh));V w=mul(sub(p,a),1/E.s);F up=dot(w,E.U[b]);V X=nrm(sub(E.N[b],E.N[b+1]));V Z=crs(X,E.U[b]);F al=-4-(b+bh)*3.3f;eelskin(v(al,up,dot(w,Z)),(-up/3.3f-.45f)*1.0f,h);if(K==K_FIN){h->ds+=up>4.3f?.25f:-.03f;}h->id=K_BODY;break;}
  case K_UP:case K_LO:{V u=q;u.y+=K==K_UP?-.25f:.25f;rot(&u.x,&u.y,K==K_UP?-E.open*.42f:E.open*.62f);F in=K==K_UP?-u.y:u.y;if(in>-.16f&&u.x>-.6f&&fabsf(u.z)<jawh(u.x)*1.02f-.05f){h->m=in>-.02f||1?LIP:GUM;h->ds=-.10f+.05f*sinf(u.x*4);h->sp=.8f;h->rough=.15f;h->id=K+10;return;}if(len(sub(q,v(.4f,-.1f,0)))<2.5f&&fabsf(q.z)<1.5f&&E.open>.2f&&q.x>-1.5f){h->m=CAV;h->id=K+10;return;}
    eelskin(q,K==K_LO?.2f+.4f*(-u.y/1.6f):0,h);if(K==K_LO&&-u.y>.9f)h->m=EELB;h->id=K_BODY+(K==K_LO&&E.open>.02f);
    if(in>-.42f&&u.x>0){h->m=EELD;h->ds=-.04f;}
    if(K==K_LO||K==K_UP){V g=v(q.x+3.6f,q.y+.2f,0);if(fabsf(q.z)>1.5f&&len(g)<.62f){h->m=PUP;h->ds=0;h->id=K_BODY;}}break;}
  case K_TOO:h->m=TOOTH;h->sp=.9f;h->rough=.1f;h->ds=.10f;break;
  case K_EYE:{V u=v(q.x,q.y-.25f,q.z*1.12f);rot(&u.x,&u.y,-E.open*.42f);F sz=u.z>0?1:-1;V e=v(u.x-4.1f,u.y-2.15f,fabsf(u.z)-1.62f);V L=nrm(v(E.look.x,E.look.y,E.look.z*sz));F c=dot(nrm(e),L);h->sp=1;h->rough=.04f;h->ds=.14f;h->m=c>E.pup?PUP:c>E.pup-.22f?IRIS:EYW;if(c>E.pup)h->ds=0;h->id=c>E.pup?41:c>E.pup-.22f?42:43;break;}
  case K_LID:h->m=EELY;h->ds=-.02f;break;case K_NOS:h->m=EELY;h->ds=.12f;h->id=K_NOS;break;case K_MOU:h->m=CAV;h->ds=-.05f;h->id=K_MOU;break;}}
// ================================================================ the tendon as a loose or tight cord
static V CP[28];static int NC;static F CR=.3f;
static F cordd(V p){F d=1e9;for(int i=0;i<NC-1;i++)d=mn(d,seg3(p,CP[i],CP[i+1],CR,CR));return d;}
// ================================================================ reef
static struct{int on;V h;}Rf;
static F reef(V p,int*K){F y=p.y-Rf.h.y;*K=70;if(y>12)return y-9;V q=sub(p,Rf.h);F D=len(sub(q,v(-9,-9,-4)))-9.5f;D=smin(D,len(sub(q,v(8.5f,-10,-5)))-9.8f,3);D=smin(D,len(sub(q,v(0,-13,6)))-9.5f,3);D=smin(D,len(sub(q,v(-15,-6,-9)))-7.5f,2);D=smin(D,len(sub(q,v(16,-4,-10)))-7,2);if(D<2)D+=.8f*vn(mul(p,.42f))+.35f*vn(mul(p,1.1f));
  D=smax(D,-(seg3(q,v(0,2,0),v(-1,-14,-3),5.2f,5)),.8f);D*=.8f;
  for(int i=0;i<7;i++){static const F C[7][5]={{-12,0,2,7,1.25f},{-9.6f,-1,4,5,1.05f},{-14.5f,0,3,9,1.3f},{12.5f,1,-3,8,1.2f},{10.4f,-1,1,5.0f,1.1f},{14.6f,1,-2,6,1.2f},{-7.6f,-3,6,3.4f,.9f}};V a=v(C[i][0],C[i][1],C[i][2]);V b=v(a.x*1.07f,a.y+C[i][3],a.z);F c=seg3(q,a,b,C[i][4]*.45f,C[i][4]*1.55f)*.9f;if(c<1.5f){V t=sub(q,b);c=smax(c,t.y-C[i][4]*.35f,.2f);c=smax(c,-(len(v(t.x,(t.y-C[i][4]*.5f)*.7f,t.z))-C[i][4]*1.22f),.15f);}if(c*.95f<D){D=c*.95f;*K=71+(i%2);}}
  return D;}
// ================================================================ head of the moray cut in half: up is forward
static struct{F jo;V jp;F gape,jaw1,fl,zc,jw;}Se;
static F secd(V p,int*K){F D=1e9;*K=0;
#define US(x,i) {F u_=(x);if(u_<D){D=u_;*K=i;}}
  F o1=Se.jaw1*.20f;V a=v(p.x+3,p.y-2,p.z);rot(&a.x,&a.y,-o1);V b=v(p.x-3,p.y-2,p.z);rot(&b.x,&b.y,o1);
  F up=rcone(a,v(-2.4f,-1,0),v(-1.6f,17,0),5.2f,2.4f),lo=rcone(b,v(2.4f,-1,0),v(1.3f,15.5f,0),4.8f,2.0f);F bd=rcone(p,v(-.3f,-40,0),v(-.2f,-3,0),10.4f,8.9f);
  up=smax(up,-(a.x-.0f<0?-9:9)*0-9,.1f);F hd=smin(smin(up,bd,2.5f),smin(lo,bd,2.5f),1);
  F wob=.25f*sinf(p.y*.9f+T*.05f)+.12f*sinf(p.y*2.3f);F rt=3.5f+wob+(1.9f+Se.jw)*expf(-powf(p.y-Se.jp.y,2)/40)+Se.gape*sg(p.y,-3,14)*2.2f;F th=len(v(p.x*1.0f,0,p.z))-rt;th=mx(th,-p.y-60);F so=smax(hd,-th*.95f,.5f);
  F r=0;if(fabsf(p.z-Se.zc)<1.5f){F dd=-hd;r=.18f*sinf(p.y*1.7f+p.x)*cl(dd-1.6f,0,1)+.10f*sinf(p.x*3)*cl(dd-1.6f,0,1);}
  F cu=smax(so,p.z-Se.zc-r*.5f,.25f);US(cu*.85f,1)
  {V e=v(p.x+7.9f,p.y-9.0f,p.z-1.5f);US(len(e)-1.95f,7)}
  // back wall of the throat
  // skull and lower jaw bone, lying in the cut face
  F bz=p.z+.35f;F s1=seg3(v(a.x,a.y,bz),v(-2.2f,.5f,0),v(-1.35f,17,0),1.55f,.95f),s2=seg3(v(b.x,b.y,bz),v(2.2f,-.5f,0),v(1.15f,15.4f,0),1.45f,.85f);F sk=ellip(sub(v(a.x,a.y,bz),v(-3.4f,1.5f,0)),v(2.6f,4.6f,1.5f));s1=smin(s1,sk,1);US(s1*.85f,2)US(s2*.85f,2)
  {F y=p.y+3.4f;F k=floorf(y/3.1f);if(k>-1)k=-1;F yy=y-(k+.5f)*3.1f;V c=v(p.x+6.6f,yy,bz);F ve=smax(len(v(c.x,0,c.z))-1.45f+.22f*cosf(yy*2.0f),fabsf(yy)-1.3f,.4f);ve=mn(ve,seg3(c,v(-.8f,0,0),v(-2.9f,-1.2f,0),.45f,.15f));US(ve*.8f,2)}
  // first jaw teeth: long, curved towards the throat
  for(int j=0;j<2;j++){V t=j?b:a;F sx=j?-1:1;F c=(t.y-5.6f)/2.35f;int k=(int)floorf(c+.5f);for(int e=-1;e<=1;e++){int i=k+e;if(i<0||i>4)continue;F y=5.6f+i*2.35f+(j?-1.0f:0);F Ln=2.5f+.9f*hs(i,j+7);F x0=(j?.2f:-.2f);V m=v(x0+sx*Ln*.55f,y-.35f,-.1f),tp=v(x0+sx*Ln,y-1.35f,-.1f);F d=mn(rcone(t,v(x0-sx*.5f,y,-.1f),m,.62f,.42f),rcone(t,m,tp,.42f,.05f));US(d*.85f,3)}}
  // the second jaw: two bars with hooks, on long straps of muscle
  {V q=sub(p,Se.jp);q.x=q.x;F ax=fabsf(q.x);int sd=q.x<0;V w=v(ax,q.y,q.z+.2f);V c=v(w.x-2.55f-Se.jw,w.y+3.2f,w.z);rot(&c.x,&c.y,Se.jo);F ba=smin(rcone(c,v(0,-1.0f,0),v(.75f,3.2f,0),.95f,.85f),rcone(c,v(.75f,3.2f,0),v(.15f,7.6f,0),.85f,.45f),.6f);US(ba*.85f,4)
    for(int i=0;i<5;i++){F y=1.2f+i*1.45f;F x=.75f-.12f*i-.2f;F L=1.75f-.10f*i;V m=v(x-L*.62f,y+.05f,0),tp=v(x-L,y-.85f,0);F d=mn(rcone(c,v(x+.2f,y,0),m,.46f,.33f),rcone(c,m,tp,.33f,.04f));US(d*.85f,5)}
    F mu=seg3(w,v(2.55f+Se.jw,-4.0f,0),v(2.2f+Se.jw*.6f,-60,0),.80f+.25f*sg(-Se.jp.y,6,16),1.25f);mu=mn(mu,seg3(w,v(2.8f+Se.jw,-3.4f,0),v(3.4f+Se.jw*.8f,-9,0),.6f,.5f));US(mu*.9f,6)}
  return D;}
static void secm(V p,V n,int K,Hit*h){h->id=80+K;h->rough=.35f;h->sp=.5f;switch(K){
  case 1:{F o1=Se.jaw1*.20f;V a=v(p.x+3,p.y-2,p.z);rot(&a.x,&a.y,-o1);V b=v(p.x-3,p.y-2,p.z);rot(&b.x,&b.y,o1);F up=rcone(a,v(-2.4f,-1,0),v(-1.6f,17,0),5.2f,2.4f),lo=rcone(b,v(2.4f,-1,0),v(1.3f,15.5f,0),4.8f,2.0f),bd=rcone(p,v(-.3f,-40,0),v(-.2f,-3,0),10.4f,8.9f);F d=-smin(smin(up,bd,2.5f),smin(lo,bd,2.5f),1);d+=.12f*sinf(p.y*1.1f);
    if(n.z>.55f&&p.z>Se.zc-.9f&&p.z<Se.zc+.6f){if(d<.55f){h->m=EELD;h->id=81;h->ds=.02f;}else if(d<1.05f){h->m=EELB;h->id=82;}else if(d<1.7f){h->m=DERM;h->id=83;h->ds=.04f*sinf(d*18);}else{h->m=MUS;h->id=84;F y=p.y*.9f+1.3f*fabsf(sinf(p.x*.42f))*2;F f=sinf(y*3.1f+.6f*vn(mul(p,.8f)));h->ds=.10f*f-.02f;F g=y/2.6f;g-=floorf(g);if(g<.09f){h->m=FASC;h->ds=-.10f;}}
      F th=3.5f+.25f*sinf(p.y*.9f+T*.05f)+.12f*sinf(p.y*2.3f)+(1.9f+Se.jw)*expf(-powf(p.y-Se.jp.y,2)/40)+Se.gape*sg(p.y,-3,14)*2.2f;if(len(v(p.x,0,p.z))<th+.75f){h->m=EELB;h->ds=-.12f;h->id=85;}}
    else if(d<.4f){eelskin(p,.0f,h);h->id=81;}else{h->m=ROCK;h->id=86;h->sp=.1f;h->ds=-.16f+.03f*vn(mul(p,.7f));}break;}
  case 2:h->m=BONE;h->ds=-.20f+.04f*vn(mul(p,1.8f));h->sp=.2f;break;case 7:{F c=dot(nrm(v(p.x+7.9f,p.y-9.0f,p.z-1.5f)),nrm(v(-.10f,-.30f,1)));h->m=c>.88f?PUP:c>.66f?IRIS:EYW;h->id=c>.88f?41:c>.66f?42:43;h->sp=1;h->rough=.04f;h->ds=c>.88f?0:.12f;break;}case 8:h->m=EELY;h->ds=.05f;break;case 3:h->m=TOOTH;h->ds=.12f;h->sp=.9f;h->rough=.1f;break;case 4:h->m=EELB;h->ds=-.04f+Se.fl+.05f*vn(mul(p,1.4f));h->sp=.6f;h->rough=.2f;break;case 5:h->m=TOOTH;h->ds=.14f;h->sp=1;h->rough=.08f;break;case 6:h->m=MUS;h->ds=.08f+.08f*sinf(p.x*9+.8f*sinf(p.y*.6f));break;}}
// ================================================================ a finger cut lengthwise at z=0. right side = palm side, tip points down
static struct{F A,py,ten,fr,ru,rl,hx,hy,hon,w,st,cl_,wob,nd;int snap;}B;
#define TX 3.3f
#define WY 2.0f
static F fout(V p){F r=6.9f+.55f*expf(-powf((p.y-12)/3.2f,2))+.45f*expf(-powf((p.y+8)/3,2))-1.3f*sg(p.y,-8,-19);return seg3(v(p.x,p.y,p.z*.95f),v(0,70,0),v(0,-15.5f,0),r,r);}
static F tenx(F y){F L=B.snap?6:9.5f;F s=mx(0,1-fabsf(y-B.py)/L);s=.55f*s+.45f*s*s*(3-2*s);return TX-2.2f*ez(sg(y,-8.5f,-13.5f))+B.A*s+B.wob*sinf(y*.8f+T*1.3f)*expf(-fabsf(y-B.py)*.12f);}
static F bone(V p){V q=v(p.x+1.3f,p.y,p.z+.35f);
#define BN(y0,y1,r,e0,e1) smin(seg3(q,v(0,y0,0),v(0,y1,0),r,r),mn(len(v(q.x*.95f,(q.y-(y0)),q.z))-e0,len(v(q.x*.95f,(q.y-(y1)),q.z))-e1),1.6f)
  return mn(BN(15.4f,70,1.85f,2.75f,2.6f),mn(BN(-5.4f,9.2f,1.65f,2.35f,2.6f),smin(seg3(q,v(0,-10.6f,0),v(.1f,-17.2f,0),1.35f,1.2f),mn(len(sub(q,v(0,-10.9f,0)))-2.1f,len(v(q.x*.8f,q.y+17.8f,q.z))-1.6f),1.2f)));}
static F stitch(V p){F d=1e9;for(int i=0;i<4;i++){F g=sg(B.st,i*.8f,i*.8f+.8f);if(g<=0)continue;F y=WY-2.7f+i*1.8f,z=1.95f;for(int k=0;k<2;k++){F u=sg(g,k*.5f,k*.5f+.5f);if(u<=0)continue;V a=v(TX-1.15f,y+(k?1.5f:0),z),b=v(TX+1.15f,y+(k?0:1.5f),z);d=mn(d,seg3(p,a,add(a,mul(sub(b,a),u)),.21f,.21f));}}return d;}
static F blkd(V p,int*K){F D=1e9;*K=0;
#define UB(x,i) {F u_=(x);if(u_<D){D=u_;*K=i;}}
  F o=fout(p),d=-o;F r=0;if(p.z>-1.6f&&p.z<1.5f&&d>-.5f){if(d<.5f)r=.10f;else if(d<1.4f)r=.05f*sinf(p.y*3+d*4);else if(d<2.9f){F a=(p.y+.3f*sinf(p.x*2))/1.5f,b=(d*1.0f+.3f*sinf(p.y*1.3f))/1.5f;int X=floorf(a),Y=floorf(b);F f1=9,f2=9;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){F x=X+i+.5f+.7f*(hs(X+i+(p.x>0?90:0),Y+j)-.5f)-a,y=Y+j+.5f+.7f*(hs(X+i,Y+j+40)-.5f)-b,q=x*x+y*y;if(q<f1){f2=f1;f1=q;}else if(q<f2)f2=q;}r=.38f*sqrtf(cl(1-f1*1.6f,0,1))*cl((sqrtf(f2)-sqrtf(f1))*4,0,1);}else r=-.25f;}
  F b=smax(o,p.z-r,.2f);
  {F g=len(v((p.x-TX)*1.0f,0,p.z))-1.25f;b=smax(b,-g,.25f);} // the tunnel the tendon runs in
  if(B.w>0){V q=v((p.x-7.6f)/4.9f,(p.y-WY)/B.w,(p.z)/4.2f);F R=len(q);R+=.10f*sinf(p.y*2.6f+p.x)+.06f*sinf(p.y*5.1f);b=smax(b,-(R-1)*mn(B.w,3)*.7f,.2f);}
  UB(b*.8f,1)
  UB(bone(p)*.9f,2)
  {F x=-4.7f;V q=v(p.x-x,p.y,p.z-.05f);F e=mx(sqrtf(q.x*q.x+q.z*q.z)-.42f,-16-p.y);UB(e*.9f,3)}
  for(int k=0;k<3;k++){F x=k==0?4.95f:k==1?5.45f:-3.6f;F cut=k<2&&B.w>0?B.w*.9f+.5f-fabsf(p.y-WY):-9;F e=sqrtf(powf(p.x-x-.18f*sinf(p.y*.7f+k*2),2)+(p.z-.12f)*(p.z-.12f))-(k==2?.26f:.32f);e=mx(mx(e,cut),-14.5f-p.y);UB(e*.8f,4+k)}
  // the tendon: five twisted strands
  {F s=mx(0,1-fabsf(p.y-B.py)/9.5f);F xt=tenx(p.y),z0=.25f+.85f*s*sg(B.A,0,3);F bump=expf(-powf((p.y-B.py)/3.4f,2));F dx0=p.x-xt,dz0=p.z-z0;F bd=sqrtf(dx0*dx0+dz0*dz0)-2.2f-B.fr*2.2f;F sl=1/sqrtf(1+powf(B.A/8.5f,2)*(s>0?1.1f:0));if(bd>1.5f||p.y<-13.5f){UB(mx(bd*sl,.3f),7)}else{F th=1-.42f*B.ten*s;F q=1e9;for(int i=0;i<5;i++){F a=i*1.2566f+p.y*.42f;F rr=.60f*th+B.fr*.95f*bump*(1+.5f*hs(i,2));F e=sqrtf(powf(dx0-rr*cosf(a),2)+powf(dz0-rr*sinf(a)*.8f,2))-.47f*th*(1-.35f*B.fr*bump);
      if(B.snap){F j=(hs(i,5)-.5f)*2.2f;F g=mn(B.ru+j-p.y,p.y-B.rl-j);e=mx(e,g*.7f);}else{F ti=.12f+i*.17f;if(B.fr>ti){F g=(B.fr-ti)*7;e=mx(e,(g-fabsf(p.y-B.py-(hs(i,6)-.5f)*2))*.7f);}}q=mn(q,e);}UB(q*sl*.85f,7)}}
  // nail on the back of the finger tip
  {V q=v(p.x+6.05f-.06f*(p.y+14),p.y+14.0f,p.z);UB(smax(ellip(q,v(.75f,4.9f,5.2f)),p.z-.15f,.1f)*.7f,8)}
  if(B.hon>0){V q=v(p.x-B.hx,p.y-B.hy,p.z-.75f);F e=1e9;for(int k=-1;k<=1;k++){V w=v(q.x-(k?1.3f:0),q.y-k*5.6f,q.z);if(fabsf(w.y)>5)continue;V a=v(7.6f,2.6f,0),m=v(2.6f,1.7f,0),n=v(.35f,.75f,0),t=v(-1.0f,-1.15f,0);e=smin(e,mn(mn(rcone(w,a,m,1.45f,1.0f),rcone(w,m,n,1.0f,.62f)),rcone(w,n,t,.62f,.05f)),.01f);}UB(e*.85f,9)F g=seg3(q,v(10.6f,-60,-.2f),v(10.6f,60,-.2f),4.6f,4.6f)+.25f*sinf(p.y*.55f+1);UB(g*.9f,10)}
  if(B.st>0){UB(stitch(p)*.9f,11)}
  if(B.nd>0){F u=B.nd;V c=v(TX+3.4f-2.4f*sinf(u*12.5f),WY-1.0f+u*6.2f,3.4f);F e=1e9;for(int i=0;i<4;i++){F a=3.4f-i*.55f,b_=a-.55f;e=mn(e,seg3(sub(p,c),v(3.4f*cosf(a)+3.4f,3.4f*sinf(a),0),v(3.4f*cosf(b_)+3.4f,3.4f*sinf(b_),0),.07f+i*.08f,.15f+i*.08f));}UB(e*.9f,12)V tl=add(c,v(3.4f*cosf(1.2f)+3.4f,3.4f*sinf(1.2f),0)),q0=v(TX+1.1f,WY-2.7f+mn(3,floorf(B.st/.8f))*1.8f,2.1f),md=v((tl.x+q0.x)*.5f+1.0f,mn(tl.y,q0.y)-1.8f,2.8f);UB(mn(seg3(p,q0,md,.17f,.17f),seg3(p,md,tl,.17f,.17f))*.9f,11)}
  return D;}
static void blkm(V p,V n,int K,Hit*h){h->id=100+K;h->rough=.35f;h->sp=.5f;switch(K){
  case 1:{F d=-fout(p);F inw=0;if(B.w>0){V q=v((p.x-7.6f)/4.9f,(p.y-WY)/B.w,p.z/4.2f);inw=len(q)<1.16f;}
    if(n.z<.5f&&d<.35f&&!inw){h->m=SKIN;h->sp=.12f;h->ds=.02f+.02f*vn(mul(p,2));F c=fabsf(p.y-12)<.12f||fabsf(p.y+8)<.12f;if(c)h->ds-=.12f;h->id=101;}
    else if(d<.5f){h->m=SKCUT;h->id=113;h->ds=d<.16f?-.08f:.02f;}else if(d<1.4f){h->m=DERM;h->ds=.05f*sinf(d*9+1.2f*sinf(p.y*1.1f));h->id=114;}
    else if(d<2.9f){h->m=FAT;h->ds=.02f;h->id=115;h->sp=.7f;}else{h->m=GRAN;h->id=116;h->ds=-.10f+.05f*sinf(p.y*1.7f+.6f*sinf(p.x*2));F t=fabsf(p.x-TX);if(t<1.4f){h->ds=-.20f;h->m=DERM;}}
    if(inw&&n.z<.93f&&d>.3f){h->m=d<1.2f?DERM:MUS;h->ds-=.02f;h->sp=.9f;h->rough=.15f;}
    break;}
  case 2:{h->m=BONE;h->ds=.05f+.04f*vn(mul(p,1.6f));h->sp=.35f;F a=fabsf(p.y-12.3f),b=fabsf(p.y+8.1f);if(a<2.0f||b<1.7f){h->m=TEND;h->ds=-.06f;h->sp=.9f;h->rough=.12f;}break;}
  case 3:h->m=TEND;h->ds=-.04f;break;case 4:h->m=NCAP;h->sp=.9f;break;case 5:h->m=NERV;break;case 6:h->m=VEIN;break;
  case 7:{h->m=TEND;h->ds=.04f+.05f*sinf((p.x-tenx(p.y))*9);h->sp=.9f;h->rough=.15f;F t=B.ten*expf(-powf((p.y-B.py)/4,2));if(t>.55f&&B.fr>.15f)h->m=NAIL;break;}
  case 8:h->m=NAIL;h->sp=.9f;h->rough=.1f;h->ds=p.y<-17.3f?.2f:.08f;break;case 9:h->m=TOOTH;h->sp=1;h->rough=.08f;h->ds=.12f;break;case 10:h->m=EELB;h->sp=.5f;h->rough=.25f;h->ds=-.10f+.05f*vn(mul(p,.9f));break;case 11:h->m=THR;h->sp=.8f;h->ds=.10f;break;case 12:h->m=STL;h->sp=1;h->rough=.05f;h->ds=.10f;break;}}
// ================================================================ timeline
#define NO 720
enum{s_A,s_B,s_C,s_D,s_F,s_G,s_H,s_I,s_J,s_K,s_L,s_Z};
static const int ST[]={0,44,116,156,236,356,432,464,532,588,660,720};
#define F_BITE 12
#define F_JAW2 76
#define F_THUMB 284
#define F_SNAP 380
static int sh,FR;static F lt;static int SKY;static F LAB[3];static int lab;static int CK,HW;
static F map(V p){F D=1e9;CK=0;int k;F d;if(SC==0)return blkd(p,&CK);
  if(SC==2){D=secd(p,&CK);if(Hd.on){d=handd(p,&k);if(d<D){D=d;CK=200;HW=k;}}return D;}
  if(Hd.on){d=handd(p,&k);if(d<D){D=d;CK=200;HW=k;}}if(E.on){d=eeld(p,&k);if(d<D){D=d;CK=k;}}if(Rf.on){d=reef(p,&k);if(d<D){D=d;CK=k;}}if(NC){d=cordd(p)*.95f;if(d<D){D=d;CK=60;}}return D;}
static void mat(V p,V n,Hit*h){map(p);int K=CK,w=HW;if(K==200){handm(p,w,h);return;}if(SC==0){blkm(p,n,K,h);return;}if(SC==2){secm(p,n,K,h);return;}
  if(K==60){h->m=TEND;h->id=60;h->sp=.9f;h->rough=.15f;h->ds=.10f;return;}if(K>=70){h->id=K;h->rough=.8f;h->sp=.1f;if(K==70){h->m=ROCK;h->ds=.10f*vn(mul(p,.8f))+.05f*vn(mul(p,2.5f));if(vn(mul(p,.33f))>.28f){h->m=COR;h->ds-=.14f;}}else{h->m=K==71?COR:NERV;h->ds=.02f+.05f*sinf(p.y*3);h->sp=.3f;}return;}eelm(p,K,h);}
static void band(F s,const F(*C)[3],int n,F*c,F x,F y,F lev){s=cl(s+(BY[(int)y&3][(int)x&3]/16.f-.47f)*.8f/lev,0,.9999f);s=floorf(s*lev)/lev*(n-1);int k=(int)s;if(k>n-2)k=n-2;F t=s-k;for(int i=0;i<3;i++)c[i]=C[k][i]+(C[k+1][i]-C[k][i])*t;}
static void sky(F x,F y,V d,F*c){
  if(SKY==0){static const F C[5][3]={{6,14,48},{8,38,88},{12,78,128},{30,130,164},{110,204,206}};F e=y/H;F u=(x-250)/(y+130);F r=powf(mx(0,sinf(u*17+1.1f*sinf(FR*.0524f))),5)+.6f*powf(mx(0,sinf(u*31+2-.9f*sinf(FR*.0436f))),7);band(.60f-.58f*powf(e,.8f)+.30f*r*(1-e)*(1-e)+.10f*expf(-y/60),C,5,c,x,y,26);}
  else if(SKY==1){static const F C[6][3]={{22,18,66},{70,36,104},{150,62,118},{232,116,104},{255,186,120},{255,232,178}};band(y/H*1.02f,C,6,c,x,y,24);F q=hypotf(x-80,y-430);if(q<44){c[0]=255;c[1]=246;c[2]=214;}else if(q<64)for(int i=0;i<3;i++)c[i]=mn(255,c[i]+20);}
  else if(SKY==2){static const F C[4][3]={{6,30,44},{12,62,76},{36,116,120},{120,190,176}};F q=hypotf((x-200)/260,(y-120)/380);band(.85f-.85f*q,C,4,c,x,y,20);}
  else {static const F C[5][3]={{40,120,190},{84,176,226},{150,218,240},{214,242,240},{255,250,226}};band(y/H,C,5,c,x,y,22);F q=hypotf(x-70,y-110);if(q<34){c[0]=255;c[1]=250;c[2]=214;}for(int k=0;k<3;k++){F cx=fmodf(60+k*150+FR*.25f,440)-40,cy=120+k*150;F m=0;for(int j=0;j<4;j++)m=mx(m,1-hypotf(x-cx-j*20+30,(y-cy+(j&1)*8)*1.5f)/22);if(m>0&&y<cy+8){c[0]=c[1]=c[2]=255;}}}}
static void fog(F t,V p,F*c){if(SC!=1||SKY!=0)return;static const F B0[3]={10,52,100};F k=cl((-p.z-3)/34,0,.85f);k=floorf(k*12)/12;for(int i=0;i<3;i++)c[i]=mix(c[i],B0[i],k);}
static void point(V p){F x,y;if(proj(p,&x,&y)){LAB[0]=x;LAB[1]=y;lab=1;}}
static void shake(F a,F t){SHX=a*sinf(t*2.9f);SHY=a*cosf(t*3.5f);}
static void hset(V X,V Z){Hd.X=nrm(X);Hd.Y=nrm(crs(Hd.X,Z));Hd.Z=crs(Hd.Y,Hd.X);}
static void fingers(F i0,F i1,F i2,F o){for(int i=1;i<4;i++){Hd.fl[i][0]=o*(1.25f+.06f*i);Hd.fl[i][1]=o*(1.55f);Hd.fl[i][2]=o*1.05f;}Hd.fl[0][0]=i0;Hd.fl[0][1]=i1;Hd.fl[0][2]=i2;}
static void anchor(V loc,V w){Hd.o=v(0,0,0);V a=hw(loc);Hd.o=sub(w,a);} // put this point of the hand there
static V L3(V a,V b,F t){return add(mul(a,1-t),mul(b,t));}
#define HOLE v(-5.5f,-20,-4)
static void setup(int f){FR=f;sh=0;while(f>=ST[sh+1])sh++;F t=lt=f-ST[sh],n=ST[sh+1]-ST[sh],u=t/n;T=f;lab=0;SHX=SHY=0;SKY=0;BB=0;SHAD=1;AMB=.22f;KEY=.72f;RIM=.20f;TMAX=130;
  memset(&Hd,0,sizeof Hd);memset(&E,0,sizeof E);memset(&B,0,sizeof B);memset(&Rf,0,sizeof Rf);memset(&Se,0,sizeof Se);NC=0;CR=.30f;Hd.s=1;E.s=1;E.pup=.86f;E.look=v(.6f,.1f,.8f);LD=nrm(v(.42f,.78f,.60f));B.ru=99;B.rl=-99;B.py=WY;Rf.h=HOLE;
  F jit=sinf(f*2.3f);EB=11;
  switch(sh){
  case s_A:case s_L:{SC=1;E.on=Hd.on=Rf.on=1;F g=sh==s_A?t:t-n;F h=g-F_BITE;Hd.wet=.5f;
    F come=eo(sg(g,-46,-8));F w=h<0?0:1;F sn=h<-3?0:eo(sg(h,-3,0)); // the strike
    V dir=nrm(v(.70f,.60f+.05f*sinf(g*.12f),.30f));V tip=v(3.2f,1.8f+.35f*sinf(g*.21f)*(h<0),1.0f);
    fingers(.10f+.06f*sinf(g*.3f),.12f,.10f,1);if(h>=0){Hd.fl[0][0]=.25f;}
    hset(v(-.60f,-.78f,-.05f),v(.40f,-.30f,.62f));handpose();anchor(FJ[0][3],add(tip,mul(v(.62f,.78f,0),(1-come)*26+(h<0?.6f*sinf(g*.17f):0))));
    F back=mix(6.6f,3.4f,sn)+(h<0?1.0f*ez(sg(h,-9,-3)):0);V o=sub(tip,mul(dir,back));if(sh==s_L){F e=ez(sg(t,0,26));o=add(o,mul(v(-.5f,-.9f,0),(1-e)*9));}
    E.open=h<0?mix(.35f+.06f*sinf(g*.25f),1.0f,ez(sg(h,-9,-2))):mix(1,.17f,eo(sg(h,0,2)));if(sh==s_L)E.open*=mix(.1f,1,ez(sg(t,14,40)));E.lid=h<0?.30f*(1-sg(h,-9,-4)):.34f;E.look=h<0?v(.75f,.2f,.6f):v(.35f,.0f,.94f);
    eelpose(o,dir,v(-.6f,.8f,.12f),HOLE,v(.2f,1,.1f),0);if(h>=0){Hd.wound=0;}
    F z=eo(sg(h,-2,6));cam(v(mix(4,3,z),mix(3,4,z),50),v(mix(2.6f,3.6f,z),mix(.4f,1.6f,z),0),mix(27,18.5f,z)-(h>6?1.2f*ez(sg(h,6,32)):0),0);if(h>=0)shake(7*expf(-h*.28f),h);break;}
  case s_B:{SC=2;SKY=0;Hd.on=1;Hd.s=1.62f;BB=2.9f*0;F k=f-F_JAW2;F bite=1-.10f*sinf(t*.3f);Se.jaw1=.12f+.05f*sinf(t*.35f);
    F wind=ez(sg(t,14,26));F fly=k<0?ei(sg(k,-7,0)):1;Se.jp=v(.1f*jit*(t>12),mix(-16.5f-2.0f*wind,-.6f,fly),.2f+1.3f*sg(k,-5,0));Se.jo=k<-6?mix(-.20f,-.24f,ez(sg(t,14,26))):k<0?mix(-.24f,.36f,sg(k,-6,-2)):mix(.36f,-.13f,eo(sg(k,0,2)));
    F y1=eo(sg(f-92,0,5)),y2=eo(sg(f-106,0,5));F dn=k<0?0:3.2f*y1+3.6f*y2+.5f*(1-expf(-k*.5f));Se.jp.y-=dn;Se.gape=.0f;Se.fl=k>=0?.12f*expf(-k*.2f):0;
    F wg=.05f*sinf(t*.5f);fingers(.04f+wg,.12f,.12f,1);Hd.fl[1][0]=.06f-wg;Hd.fl[1][1]=.14f;Hd.fl[1][2]=.12f;Hd.spl[0]=.03f+(k<0?.10f+.5f*wg:0);Hd.spl[1]=-.02f-(k<0?.10f-.5f*wg:0);hset(v(0,-1,0),v(.10f,0,-1));handpose();anchor(L3(FJ[0][3],FJ[1][3],.5f),v(.15f*jit*(k>=0&&k<12),.4f-dn+(k<0?.5f*sinf(t*.23f):0),.0f));
    Se.jw=1.25f*sg(k,-7,-1);Se.zc=12*(1-ez(sg(t,3,15)));F z=ez(sg(t,6,24)),zz=eo(sg(k,-4,6));cam(v(0,mix(4,-2,z),66),v(mix(-1.5f,0,z),mix(mix(1.5f,-3.5f,z),-1.5f-dn*.7f,zz),0),mix(mix(36,25,z),16.5f,zz)+(f>=90?1.5f*eo(sg(f-90,0,8)):0),0);if(k>=0)shake(8*expf(-k*.25f)+4*expf(-mx(0,f-92)*.3f)*(f>=92)+5*expf(-mx(0,f-106)*.3f)*(f>=106),k);AMB=.26f;break;}
  case s_C:{SC=1;E.on=Hd.on=Rf.on=1;Hd.wet=.5f;F p1=ez(sg(t,2,18)),rel=eo(sg(t,27,31));F pull=p1*(1-rel)+.12f*sinf(t*1.7f)*p1*(1-rel);V tip=add(v(-1,-6,1),mul(v(.50f,.86f,0),pull*17));fingers(.25f,.10f,.10f,1);hset(v(-.50f,-.86f,-.05f),v(.40f,-.30f,.62f));handpose();anchor(FJ[0][3],tip);Hd.sm=1.0f;Hd.AP=add(FJ[0][1],v(.8f,.2f,.8f));
    V dir=nrm(v(mix(.60f,.50f,p1),.86f,.22f));E.open=.17f;E.bulge=pull;E.lid=.34f*(1-pull);E.look=v(.25f,.1f+.2f*pull,.94f);eelpose(sub(tip,mul(dir,3.4f)),dir,v(-.8f,.5f,.12f),v(-6.5f,-24,-4),v(.2f,1,.1f),.62f*mx(0,pull));Rf.h=v(-6.5f,-24,-4);cam(v(3,3,60),v(1.6f,-1.6f+4*p1*(1-rel),0),30,0);shake(1.6f*pull+(t>=31?6*expf(-(t-31)*.35f):0),t);break;}
  case s_D:{SC=0;B.hon=1;F k=t;F in=ei(sg(k,4,16)),hk=ez(sg(k,30,42)),pl=ez(sg(k,46,76));pl=pl+.02f*jit*(k>46);B.w=in>=1?mix(1.5f,3.5f,ez(sg(k,40,76))):0;
    B.A=k<46?0:pl*6.6f;B.hx=k<46?mix(mix(12.5f,3.6f,in),1.75f,hk)+.12f*jit*(k>16&&k<30):TX+B.A-.95f-.6f*sg(B.A,0,1)*0;B.hy=WY+mix(.6f,.0f,hk);B.py=WY;B.ten=pl*.5f;
    F z=ez(sg(k,14,34)),z2=ez(sg(k,44,76));cam(v(8,7,60),v(mix(mix(1.5f,3.2f,z),5.0f,z2),mix(-1.0f,2,z),0),mix(mix(33,15.5f,z),19,z2),0);if(k>=16)shake(6*expf(-(k-16)*.35f),k);else shake(0,k);if(k>=20&&k<44)point(v(TX-.2f,8.2f,1.0f));break;}
  case s_F:{SC=1;E.on=Hd.on=1;SKY=0;Rf.on=1;Rf.h=v(-7.5f,-27,-6);
    #define PUL(a) (ei(sg(f,(a)-5,(a)))*(1-ez(sg(f,(a)+3,(a)+12))))
    F p1=PUL(252),p2=PUL(268);F p3=eo(sg(f,F_THUMB-5,F_THUMB+1));F c=mx(.55f*p1,mx(.75f*p2,p3));F bob=.25f*sinf(t*.17f);
    for(int i=0;i<4;i++){F q=cl(c*(1.12f-.05f*i),0,1);Hd.fl[i][0]=mix(.12f+.04f*i,1.42f,q);Hd.fl[i][1]=mix(.22f,1.72f,q);Hd.fl[i][2]=mix(.14f,1.10f,q);Hd.spl[i]=(1-q)*(.16f-.11f*i);}
    Hd.th=mix(.0f,1,eo(sg(f,F_THUMB-3,F_THUMB+4)));Hd.wound=1;Hd.wet=.5f;hset(v(-.97f,-.05f,.12f),v(.12f,-.12f,.98f));Hd.o=v(1.9f+bob-1.4f*c,4.6f+.3f*sinf(t*.13f)-1.0f*(p1+p2)+1.0f*p3*expf(-mx(0,f-F_THUMB)*.1f),0);Hd.s=1.06f;handpose();
    F yk=ez(sg(f,340,346))+.12f*sinf(f*1.9f)*(f>=344);if(f<340)yk=0;Hd.o.x-=1.2f*yk;Hd.o.y-=1.0f*yk;F jrk=p1+p2+p3+.9f*yk;V o=v(-5.6f-.5f*jrk,-11.4f-2.0f*mn(1,jrk)+.25f*sinf(t*.2f),1.5f);V dir=nrm(v(.72f,.22f+.12f*jrk,.66f));E.open=.10f;E.lid=f>=340?.05f:f>=F_THUMB?.50f:.25f;E.bulge=.6f*mx(0,yk);if(t>78&&t<83)E.lid=1;E.look=f<F_THUMB+8?v(.60f,.62f,.5f):v(.42f,.05f,.9f);E.s=1.12f;eelpose(o,dir,v(-.12f,1,.05f),Rf.h,v(.3f,1,.1f),0);
    V fa=add(L3(FJ[0][1],FJ[0][2],.30f),v(.85f,0,.45f)),la=L3(WP,fa,ez(sg(c,.15f,.8f)));Hd.sm=.80f;Hd.AP=la;V a=hw(la),m=ew(v(6.0f,-.12f,1.15f));V mid=add(L3(a,m,.62f),v(.2f,-2.2f*(1-c)*.9f,4.2f));NC=11;for(int i=0;i<NC;i++){F s=i/(NC-1.f);CP[i]=add(add(mul(a,(1-s)*(1-s)),mul(mid,2*s*(1-s))),mul(m,s*s));}CR=.30f;
    F z=eo(sg(f,F_THUMB-2,F_THUMB+8));cam(v(0,1,60),v(mix(.4f,-.2f,z),mix(-1.5f,1.2f,z),0),mix(29,29.5f,z)-.6f*ez(sg(t,56,104)),0);if(f>=F_THUMB)shake(5*expf(-(f-F_THUMB)*.35f)+(f>=340?3.f:0),f);break;}
  case s_G:{SC=0;B.hon=1;F k=f-F_SNAP;F s=ez(sg(t,0,22));B.w=3.6f;B.py=WY;if(k<0){B.A=mix(6.6f,10.5f,s)+.15f*jit*s;B.ten=mix(.5f,1,s);B.fr=.80f*ez(sg(t,1,23));B.hx=TX+B.A-.95f;B.hy=WY;}
    else{B.snap=1;B.ten=.2f;B.fr=.9f;B.A=7.0f*expf(-k*.22f)*cosf(k*.9f);F e=eo(sg(k,0,7));B.ru=mix(WY+.8f,6.6f,e)-1.5f*sinf(mx(0,k-5)*.6f)*expf(-mx(0,k-5)*.12f)+7.5f*ez(sg(k,24,54));B.rl=mix(WY-.8f,-5.6f,e)+.7f*sinf(mx(0,k-5)*.55f)*expf(-mx(0,k-5)*.12f);B.wob=1.1f*expf(-k*.07f);B.hx=TX+9.5f+16*eo(sg(k,0,12));B.hy=WY-6*sg(k,0,12);}
    F z=ez(sg(t,0,20)),q=eo(sg(k,0,12));cam(v(8,6,46),v(mix(mix(5.0f,7.2f,z),3.2f,q),mix(2,3.4f,q)+4.0f*ez(sg(k,24,56)),0),mix(mix(19,15.5f,z),18.5f,q),0);shake(k<0?1.4f*s:10*expf(-k*.2f),t);break;}
  case s_H:{SC=1;E.on=1;Rf.on=1;Rf.h=v(-7,-23,-9);E.s=1.35f;F g=ez(sg(t,2,18));F gl=sg(t,18,26);EB=6.5f;V dir=nrm(v(.42f,.02f+.10f*sinf(t*.3f),.9f));E.open=.07f*(1-sg(t,16,20))+.02f;E.cheek=.5f*sinf(3.1416f*gl);E.lid=t<17?.18f:t<24?.85f:.42f;E.look=t<17?v(.80f,-.15f,.5f):v(.93f,.05f,.45f);eelpose(v(-3.4f,-1.0f,-2),dir,v(0,1,-.03f),Rf.h,v(.2f,1,-.4f),0);
    if(t<19){F L=15*(1-g)+.4f;V m=ew(v(7.7f,-.15f,.0f));m.z+=.9f;NC=26;for(int i=0;i<NC;i++){F s=i/(NC-1.f)*L;CP[i]=v(m.x+.3f*sinf(s*.9f-t*1.5f)*s*.28f+s*.18f,m.y-s*.95f,m.z+.5f);}CR=.42f;}
    cam(v(0,1,50),v(.6f,-2.0f,0),19-1.5f*ez(sg(t,18,30)),0);if(t>=18)shake(2*expf(-(t-18)*.3f),t);break;}
  case s_I:case s_K:{SC=1;Hd.on=1;SKY=sh==s_I?1:3;Hd.s=1.0f;hset(v(.02f,1,0),v(-.05f,.0f,1));LD=nrm(v(-.55f,.60f,.62f));F e=sh==s_I?ez(sg(t,2,34)):0,bt=.5f+.5f*sinf(t*.75f);Hd.sw=e*(1+.07f*bt);Hd.bru=sh==s_I?.10f+.46f*e:t<14?.42f*(1-sg(t,1,14)):0;Hd.wound=sh==s_I?1.15f:0;Hd.scar=sh==s_K;Hd.rag=sh==s_I?.25f+.75f*sg(t,0,34):0;
    if(sh==s_I){for(int i=1;i<4;i++){F cb=ez(sg(f,497,506))*(1-ez(sg(f,520,529)));Hd.fl[i][0]=.16f+.10f*e*bt+1.0f*cb;Hd.fl[i][1]=.20f+.1f*e+1.25f*cb;Hd.fl[i][2]=.12f+.8f*cb;Hd.spl[i]=.13f-.10f*i;}F fl=eo(sg(t,8,20));Hd.fl[0][0]=.05f;Hd.fl[0][1]=.04f;Hd.fl[0][2]=.03f;Hd.spl[0]=.10f+fl*(.62f+.10f*sinf(mx(0,t-14)*.5f)*expf(-mx(0,t-14)*.08f));Hd.th=.25f;}
    else{F c1=ez(sg(f,F_THUMB+296,F_THUMB+304)),c2=eo(sg(f,612,620));F c1b=ez(sg(f,600,608));c1=sg(f,600,612)>0?mix(c1,0,c1b)*(1-c2):c1;for(int i=0;i<4;i++){F q=i==0?mx(c1*.85f,c2):c2;Hd.fl[i][0]=mix(.10f,1.42f,q);Hd.fl[i][1]=mix(.15f,1.72f,q);Hd.fl[i][2]=mix(.10f,1.10f,q);Hd.spl[i]=(1-q)*(.16f-.11f*i);}Hd.th=mix(.15f,1,c2);
      F r=ez(sg(f,608,620));V X=nrm(v(-sinf(r*1.5f),cosf(r*1.5f),.05f));hset(X,v(0,.0f,1));}
    Hd.o=v(0,-2.5f,0);if(sh==s_K){F r=ez(sg(f,608,620));Hd.o=v(-1.6f*r,mix(-2.5f,-2.0f,r),0);}
    handpose();cam(v(0,1,60),v(.3f,-.8f,0),sh==s_I?mix(25,23,ez(u)):25,0);if(sh==s_I)shake(.8f*e*bt,t);else if(f>=618)shake(4*expf(-(f-618)*.35f),f);break;}
  case s_J:{SC=0;SKY=2;F jn=ez(sg(t,0,14));B.snap=t<30;B.py=WY;B.fr=.5f*(1-jn);B.ru=mix(9,WY-.6f,jn);B.rl=mix(-4,WY+.6f,jn);B.st=3.2f*sg(t,12,36);B.nd=t>10&&t<38?.001f+sg(t,12,36):0;F c=ez(sg(t,32,49));B.w=3.6f*(1-c);if(B.w<.06f)B.w=0;F z=ez(sg(t,2,16)),z2=ez(sg(t,34,52));cam(v(8,6,46),v(mix(mix(1.5f,3.4f,z),1.2f,z2),mix(2.4f,1.8f,z),0),mix(mix(21,13.5f,z),21,z2),0);break;}
  }}
static void line2(F x0,F y0,F x1,F y1){F dx=x1-x0,dy=y1-y0,l=hypotf(dx,dy)+.01f,nx=-dy/l,ny=dx/l;for(int o=1;o>=0;o--){F w=o?2.2f:1.f;int c=o?10:255;tri2(x0+nx*w,y0+ny*w,x0-nx*w,y0-ny*w,x1+nx*w,y1+ny*w,c,c,o?26:255,1);tri2(x0-nx*w,y0-ny*w,x1-nx*w,y1-ny*w,x1+nx*w,y1+ny*w,c,c,o?26:255,1);}for(int o=1;o>=0;o--){F r=o?5:3;for(int k=0;k<8;k++){F a=k*.785f,b=a+.785f;tri2(x1,y1,x1+cosf(a)*r,y1+sinf(a)*r,x1+cosf(b)*r,y1+sinf(b)*r,o?10:255,o?10:224,o?26:102,1);}}}
static void motes(F a){for(int k=0;k<40;k++){F z=.4f+.6f*hs(k,3);F x=fmodf(hs(k,1)*420+FR*.35f*z+6*sinf(FR*.05f+k),400)-20,y=fmodf(hs(k,2)*700-FR*.5f*z+7000,700)-30;int i=x,j=y;if(i<1||j<1||i>=W-1||j>=H-1)continue;if(idm[j][i]&&dep[j][i]<40+10*z)continue;int big=z>.85f;for(int q=0;q<(big?5:1);q++){static const int D[5][2]={{0,0},{1,0},{-1,0},{0,1},{0,-1}};u8*o=out[j+D[q][1]][i+D[q][0]];F b=(q?.35f:.75f)*a*z;o[0]=mix(o[0],150,b);o[1]=mix(o[1],240,b);o[2]=mix(o[2],230,b);}}}
static void blob(F x,F y,F r,int R_,int G_,int B_,int lite){for(int o=1;o>=0;o--)for(int w=0;w<8;w++){F a=w*.785f,R=r+o*1.4f;tri2(x,y,x+cosf(a)*R,y+sinf(a)*R,x+cosf(a+.785f)*R,y+sinf(a+.785f)*R,o?70:R_,o?4:G_,o?20:B_,1);}if(r>2.6f&&lite)tri2(x-r*.5f,y-r*.6f,x,y-r*.7f,x-r*.5f,y-r*.1f,255,190,176,1);}
// blood thrown from a point: n drops, sc size and reach, life in frames
static void spray(F k,V o0,int n,F sc,F life,F dx,F dy){F x,y;for(int i=0;i<n;i++){F b=hs(i,81)*4,e=k-b;if(e<0||e>life)continue;V vl=v(((hs(i,85)-.5f)*2.2f+dx)*sc,((hs(i,86)-.5f)*2.0f+dy)*sc,(.1f+.7f*hs(i,87))*sc);F q=(1-powf(.88f,e))/.12f;V p=add(o0,mul(vl,q));p.y-=.004f*e*e*sc;if(!proj(p,&x,&y))continue;F r=(2.2f+7.5f*powf(hs(i,88),2))*(1-sg(e,life*.6f,life))*mn(1.5f,sc+.4f);if(r>1)blob(x,y,r,232,44,52,1);}}
static void rays(F x,F y,F r0,F r1,int n,F ph){for(int k=0;k<n;k++){F a=ph+k*6.2832f/n,w=.06f;tri2(x+cosf(a-w)*r1,y+sinf(a-w)*r1,x+cosf(a+w)*r1,y+sinf(a+w)*r1,x+cosf(a)*r0,y+sinf(a)*r0,255,240,170,1);}}
static void post(int f){F t=lt,x,y;if(SKY==0&&SC==1)motes(1);
  if(sh==s_A||sh==s_L){F h=(sh==s_A?t:-99)-F_BITE;if(h>=0){V c=v(3.6f,2.4f,3);spray(h,c,70,1.15f,30,.1f,.15f);if(h<4&&proj(c,&x,&y))star2(x,y,70*(1-h/5)+8);if(h>=0&&h<2)impact(0);else if(h>=2&&h<4)impact(1);}}
  if(sh==s_B){F k=f-F_JAW2;V c=v(0,-1,3);if(k<0){for(int i=0;i<5;i++)spray(fmodf(t+i*7,22),v((i&1)?1.6f:-1.6f,10+i*1.2f,2.2f),3,.30f,20,0,-.6f);}
    else{spray(k,v(0,2.6f,3),34,1.3f,12,0,.5f);if(k<4&&proj(c,&x,&y))star2(x,y,80*(1-k/5)+8);if(k<2)impact(0);else if(k<4)impact(1);if(f>=92)spray(f-92,v(0,-2,3),14,.9f,12,0,.5f);if(f>=106)spray(f-106,v(0,-5,3),16,.9f,10,0,.5f);}
    if(k>=-6&&k<0)for(int i=0;i<8;i++){F X=60+i*34+10*hs(i,3);F L=90+120*hs(i,4);tri2(X-3.5f,640,X+3.5f,640,X,640-L-(k+6)*50,220,250,255,1);}}
  if(sh==s_C&&t>=31&&t<37)rays(150,400,60+8*(t-31),110+16*(t-31),14,.2f);
  if(sh==s_D){if(t>=16)spray(t-16,v(6.6f,WY,2.5f),34,.8f,24,.3f,.2f);if(t>=16&&t<19&&proj(v(6,WY,2),&x,&y))star2(x,y,50*(1-(t-16)/4));if(t>48)for(int i=0;i<3;i++)spray(fmodf(t+i*8,24),v(5.4f,WY+(i-1)*2.4f,2),5,.42f,22,.3f,-.3f);}
  if(sh==s_D&&t>=46&&t<76)for(int k=0;k<3;k++){F u=fmodf(t*.05f+k/3.f,1);if(proj(v(TX+2.6f+u*6,WY-7.8f,2),&x,&y))chev(x,y,0,13,sinf(u*3.1416f)*1.3f);}
  if(sh==s_F){if(f>=F_THUMB&&f<F_THUMB+16){F e=f-F_THUMB;V q=hw(TJ[3]);q.y+=1.0f;if(proj(q,&x,&y)){rays(x,y,34+e*4,58+e*7,12,.13f);}}}
  if(sh==s_G){F k=f-F_SNAP;if(k<0){for(int i=0;i<3;i++)spray(fmodf(t+i*8,24),v(5.4f,WY+(i-1)*2.4f,2),5,.42f,22,.3f,-.3f);}
    else{spray(k,v(9,WY,2.5f),80,1.3f,34,.1f,.2f);if(k<4&&proj(v(TX+8,WY,2),&x,&y))star2(x,y,110*(1-k/5)+10);if(k<2)impact(0);else if(k<4)impact(1);if(k>30)for(int i=0;i<2;i++)spray(fmodf(k+i*12,24),v(5.6f,WY+(i-.5f)*3,2),5,.35f,22,.3f,-.4f);}}
  if(sh==s_J&&t>=46){F e=(t-46)/9;star2(236,250,34*sinf(cl(e,0,1)*3.1416f));}
  if(sh==s_K&&f>=618&&f<634){F e=f-618;V q=hw(TJ[3]);q.y+=1;if(proj(q,&x,&y))rays(x,y,34+e*4,58+e*7,12,.13f);}
  if(lab)line2(180,84,LAB[0],LAB[1]);}
static void setup(int f);static void post(int f);
int main(int c,char**a){for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  static int L[4000];int n=0;if(c>3){char*s=strtok(a[3],",");while(s){L[n++]=atoi(s);s=strtok(0,",");}}else for(n=0;n<NO;n++)L[n]=n;
  size_t fb=W*H*3,gb=W*H;u8*B=mmap(0,n*(fb+gb),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);volatile int*ix=mmap(0,4096,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);
  int J=sysconf(_SC_NPROCESSORS_ONLN);for(int j=0;j<J;j++)if(!fork()){int i;while((i=__sync_fetch_and_add(ix,1))<n){setup(L[i]);draw();post(L[i]);memcpy(B+i*fb,out,fb);memcpy(B+n*fb+i*gb,gl,gb);}_exit(0);}while(wait(0)>0);
  FILE*o=fopen(a[1],"wb");fwrite(B,1,n*fb,o);fclose(o);if(c>2){o=fopen(a[2],"wb");fwrite(B+n*fb,1,n*gb,o);fclose(o);}return 0;}
