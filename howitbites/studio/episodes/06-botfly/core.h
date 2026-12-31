// HOW IT BITES 6, botfly: everything is a solid (distance fields), lit, then drawn as pixel art. usage: scene out.rgb out.gl [f,f,f]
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
enum{M_NO,SKIN,SKCUT,DERM,FAT,FASC,MUS,VEIN,NERV,BLD,LIP,LIPC,GUM,TOOTH,SHK,SHKC,GLO,CAV,HAIR,EYW,IRIS,PUP,RBC,PLT,FIB,GRAN,NCAP,PURP,INFL,WOOD,SEAM,ROPE,NAIL,CAPI,BONE,WHT,NEWS,EELY,EELD,EELB,ROCK,COR,TEND,THR,STL,LARV,LARD,SPN,MSQ,MSL,WNG,EGG,JEL,WAT,GLS,CAVW,MEMB,COT,SPI,PUS,NM};
static const char*HX[NM][7]={{0},
{"4a1c22","7e3a36","b46a54","dc9870","f4c092","ffdcb4","fff2dc"},{"5a2430","94504a","c88468","ecb48c","ffd6ae","ffe9cc","fff6e6"},{"4a1230","84284a","b84a5e","de7478","f49c94","ffc2b2","ffe2d4"},{"6a3812","a8661e","d99632","f3bf4e","fddb7e","fff0b2","fffbe2"},{"6a3a4a","a87078","d4a8a4","f0d0c8","fcead8","fff6ec","ffffff"},
{"2a0410","54091c","860f26","b42030","d63c40","ee6a5c","ffb09c"},{"140c3a","241c66","38349a","5654c8","7c84ea","acb8fa","e6ecff"},{"6a3c04","a8700c","dca020","ffcc40","ffe47c","fff4bc","ffffec"},{"30020a","5c0410","94081a","cc1424","f03834","ff7a62","ffd2c0"},{"4a0c2c","861c44","c03c60","e8647c","ff9494","ffc2b0","ffe8d6"},{"6a1c34","a83c50","d86a74","f4989a","ffbeb8","ffdcd2","fff2ec"},
{"4e1030","88264a","c04862","e87a84","ffa6a2","ffcabe","ffeadf"},{"5c4a4a","948074","ccb8a0","ece0c8","faf6e6","ffffff","ffffff"},{"140c1a","2a1c2c","483444","6c5058","947468","bc9c80","e2c8a4"},{"24101e","442232","6a3a48","8e585c","b07c78","cea49a","e8ccc0"},{"062c30","0c5450","169070","34cc84","74f49c","b8ffb8","f0ffe4"},{"12040e","26081a","420e28","641a38","8a2c4a","b04c60","d07c80"},
{"0c0608","1e100e","382018","563624","785036","9c7450","c4a07a"},{"3c3a6a","787aac","b4bade","dce2f4","f4f8ff","ffffff","ffffff"},{"043c34","0a6c54","18a478","4cd890","92f8ac","ccffc8","f4ffec"},{"020206","06060e","0c0c18","161626","2a2a40","4a4a66","8a8aa8"},{"3a0412","6e0a18","a81622","dc2c2c","f8584a","ff9478","ffd4be"},{"3a2458","64468a","9474b8","bca4dc","dccaf0","f2e8fc","ffffff"},{"6a5a3a","a89868","d8ca98","f2eac4","fffae0","ffffff","ffffff"},
{"4c0a24","8a1c38","c43c4c","ec6a68","ff9a8c","ffc6b4","ffe8dc"},{"4a0412","8c0e1c","cc2428","f44c3c","ff7e60","ffb496","ffe2d0"},{"160620","2e0c3c","4c1a5c","70307c","94509a","b87cb4","dcb0d0"},{"5a1020","942430","cc4848","f07464","ff9c84","ffc4ac","ffe6d6"},{"1c1018","34201e","523428","744a32","966440","b48452","d4a86c"},{"140a0e","22141a","342026","483034","5e4444","7a5c58","9a7c74"},{"2c1c40","503470","7850a0","a078c8","c4a4e4","e2cef4","f8f0ff"},{"8a4a58","c07c80","e8a8a4","fac8be","ffe2d8","fff2ec","ffffff"},{"3a0a2a","7a1434","b82a40","e84c48","ff7a64","ffaa90","ffdcc8"},{"5a4a5e","948298","c8bcc0","e8e0dc","f8f4ec","ffffff","ffffff"},{"8898b8","b0c0dc","d4e0f2","f0f6ff","ffffff","ffffff","ffffff"},{"6a2c30","a85850","dc9080","f8bca4","ffd8c4","ffeadc","fff8f0"},
{"3a2a08","74560c","b88c14","e8bc28","ffdc50","fff08c","fffcd8"},{"14080a","2a1210","48201a","6a3422","8c4e30","b47848","dcac78"},{"5a3a1c","9c743c","d4ac68","f4d898","fff0c4","fffae4","ffffff"},{"0c1030","1a2450","2e3c70","4a5a8c","6c80a8","98accc","c8d8ec"},{"4a0a34","8c1c50","cc3c68","f46c7c","ff9c94","ffc8b8","fff0e4"},{"5a5470","9088a8","c4bed4","e8e4f0","fbf9ff","ffffff","ffffff"},{"04304a","0a5c84","1490c0","30c4ec","7ce4ff","c4f6ff","ffffff"},{"2a3040","566074","8c98ac","c0ccd8","e8f0f6","ffffff","ffffff"},
{"5a3a28","96704a","c8a070","ecd09c","fbeac4","fff8e4","ffffff"},{"3a2018","643c26","946040","c08a60","dcb088","f0d0ac","ffe8cc"},{"0a0406","180a0a","2c1410","46241a","6a3a28","9a6040","d09868"},{"120a10","24161c","40282c","5e4040","826058","b08c78","e0c4a4"},{"080608","141014","241c20","3a2e30","5a4a48","8a7870","c0b0a0"},{"5a6c7c","869cac","b0c4d0","d4e4ec","f0faff","ffffff","ffffff"},{"6a6048","a49870","d8cca0","f4ecd0","fffcf0","ffffff","ffffff"},{"7a7048","aca478","d6d0a8","f0ecd0","fcfaec","ffffff","ffffff"},{"0a2c58","125088","2080bc","48b0e0","8cd8f6","c8f0ff","ffffff"},{"3c5a70","6c90a8","9cc0d4","c8e4f0","ecf8ff","ffffff","ffffff"},
{"1c0208","3a0610","5e0c18","861822","ac2c30","d05448","f49080"},{"5a1420","96283a","c84c54","ec7c78","ffaca0","ffd2c4","fff0e4"},{"6a6a78","9c9ca8","c8c8d0","ececf0","ffffff","ffffff","ffffff"},{"2a0c04","5a1e08","94380e","c85c1a","ee8a34","ffc070","ffe6b4"},{"6a4a10","a47c24","d4ac48","f0d078","fce8a8","fff6d0","ffffff"}};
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
  for(int j=0;j<H/8;j++)for(int i=0;i<W/8;i++){F sx=(i*8+4-W/2-SHX)/foc,sy=-(j*8+4-H/2-SHY)/foc;V d=nrm(add(cw,add(mul(cu,sx),mul(cv,sy))));F t=.5f,k=6.2f/foc;if(BB!=0&&d.z<0&&ro.z>BB)t=(ro.z-BB)/-d.z*.985f;for(int s=0;s<60;s++){F h=map(add(ro,mul(d,t)));F r=k*t;if(h<r*1.35f)break;t+=(h-r)*.68f;if(t>TMAX)break;}T0[j][i]=t>TMAX?t:t*.90f;}
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){F sx=(i+.5f-W/2-SHX)/foc,sy=-(j+.5f-H/2-SHY)/foc;V d=nrm(add(cw,add(mul(cu,sx),mul(cv,sy))));
    F t=T0[j/8][i/8];int hit=0;F h=1;if(t<=TMAX)for(int s=0;s<110;s++){h=map(add(ro,mul(d,t)));if(h<.38f*t/foc){hit=1;break;}t+=h*.92f;if(t>TMAX)break;}if(!hit&&h<.02f*t&&t<TMAX)hit=1;
    F*c=rgb[j][i];glw[j][i]=0;if(!hit){sky(i,j,d,c);idm[j][i]=0;dep[j][i]=1e6;continue;}
    V p=add(ro,mul(d,t));F e=1.05f*t/foc+.002f;V n=nrm(add(add(mul(v(1,-1,-1),map(add(p,v(e,-e,-e)))),mul(v(-1,-1,1),map(add(p,v(-e,-e,e))))),add(mul(v(-1,1,-1),map(add(p,v(-e,e,-e)))),mul(v(1,1,1),map(add(p,v(e,e,e)))))));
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
  for(int o=1;o>=0;o--){F e=o?1.8f:0;int r=o?50:255,g=o?16:170,b=o?20:70;F u0=-s*.55f-e,u1=s*.65f+e,w1=s*.95f+e,th=s*.75f+e;for(int q=-1;q<=1;q+=2){tri2(CX(u1,0),CY(u1,0),CX(u0,q*w1),CY(u0,q*w1),CX(u0-th*.6f,q*w1*.86f),CY(u0-th*.6f,q*w1*.86f),r,g,b,a);tri2(CX(u1,0),CY(u1,0),CX(u0-th*.6f,q*w1*.86f),CY(u0-th*.6f,q*w1*.86f),CX(u1-th*1.25f,0),CY(u1-th*1.25f,0),r,g,b,a);}}}
static void star2(F x,F y,F r){for(int k=0;k<8;k++){F a=k*.7854f,l=k&1?r*.45f:r,w=r*.13f;tri2(x+cosf(a)*l,y+sinf(a)*l,x-sinf(a)*w,y+cosf(a)*w,x+sinf(a)*w,y-cosf(a)*w,255,255,255,1);}}
static void impact(int inv){for(int j=0;j<H;j++)for(int i=0;i<W;i++){int l=out[j][i][0]*3+out[j][i][1]*6+out[j][i][2];int k=l>1350?2:l>640?1:0;static const u8 A[3][3]={{20,4,16},{220,20,40},{255,244,226}};memcpy(out[j][i],A[inv?2-k:k],3);gl[j][i]=0;}}
