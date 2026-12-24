// Pixel-art ray marcher for "What's inside Earth?" (v4). Every colour comes from a hand-made ramp.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define W 360
#define H 640
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(v3 a){return sqrtf(dot(a,a));}
static inline v3 nrm(v3 a){return mul(a,1.f/(len(a)+1e-9f));}
static inline float mn(float a,float b){return a<b?a:b;}
static inline float mx(float a,float b){return a>b?a:b;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float lerp(float a,float b,float t){return a+(b-a)*t;}
static inline float fr(float x){return x-floorf(x);}
static inline uint32_t hsh(int x,int y,int z){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float hf(int x,int y,int z){return (hsh(x,y,z)&0xffff)/65535.f;}
static float vn(v3 p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 #define L_(i,j,k) hf(x+i,y+j,z+k)
 return lerp(lerp(lerp(L_(0,0,0),L_(1,0,0),a),lerp(L_(0,1,0),L_(1,1,0),a),b),lerp(lerp(L_(0,0,1),L_(1,0,1),a),lerp(L_(0,1,1),L_(1,1,1),a),b),c);}
static float fbm(v3 p,int o){float s=0,a=.5f,n=0;for(int i=0;i<o;i++){s+=a*vn(p);n+=a;a*=.5f;p=V(p.x*2.03f+7.1f,p.y*2.01f+3.7f,p.z*2.02f+1.3f);}return s/n;}
static v3 ry(v3 p,float a){float c=cosf(a),s=sinf(a);return V(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}

enum{OCEAN,FOREST,DESERT,ICE,ROCK,HEAT,CRYS,BASALT,OLIV,MOON,WATERF,SMOKE,CORAL,STEEL,SAND,GRASS,NR};
#define RL 10
static const int RN[NR]={7,6,6,6,7,10,6,6,6,7,6,6,5,6,5,6};
static const uint32_t RC[NR][RL]={
 {0x080d30,0x0c1a52,0x123080,0x1a50b4,0x2a7ade,0x5cb4f4,0xc4f0ff},
 {0x0a1f2a,0x10383a,0x1a5a42,0x348446,0x74b04c,0xc4dc70},
 {0x382034,0x683838,0x9c5e3e,0xcc9250,0xecc67a,0xfcecb8},
 {0x343c70,0x5c68a4,0x93a4d8,0xc4d4f4,0xebf5ff,0xffffff},
 {0x1e1220,0x3a2030,0x5e3438,0x865040,0xae764c,0xd4a268,0xf2d09a},
 {0x180a1e,0x340f28,0x62162a,0x9a2620,0xd2421a,0xf26e1c,0xff9e2c,0xffcc48,0xfff08c,0xfffce4},
 {0x7e3a22,0xbe7428,0xeeb044,0xffdc7c,0xfff6c8,0xffffff},
 {0x10162c,0x1c2a46,0x2e4666,0x4a6a88,0x769cae,0xb8d8d8},
 {0x141a24,0x20342e,0x34563a,0x547e44,0x86aa56,0xc4d47e},
 {0x1e2036,0x3a3c54,0x5c5e78,0x84869c,0xaeb0c0,0xd6d8e2,0xffffff},
 {0x0c2458,0x12428a,0x1c6abc,0x369ee2,0x7ad6f8,0xdcfcff},
 {0x241c30,0x443648,0x6e5a66,0x9c888c,0xccbab4,0xf6ece2},
 {0x5c1230,0xa8243a,0xec4a46,0xff8468,0xffc8a4},
 {0x141a34,0x2a3658,0x4a5c86,0x7c92b8,0xb4c8e0,0xf4faff},
 {0x5a3a3c,0x92684a,0xc49a5e,0xe8c884,0xfcecb8},
 {0x0c2a30,0x14503c,0x24803e,0x54ac40,0x9cd050,0xe0f088}};
static const float BAY[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
static uint32_t ramp(int m,float L,int px,int py,float dw){int n=RN[m];float f=cl(L,0,.9999f)*n;float d=(BAY[(py&3)*4+(px&3)]+.5f)/16-.5f;int i=(int)floorf(f+d*dw);if(i<0)i=0;if(i>n-1)i=n-1;return RC[m][i];}

static uint8_t *day,*cloud,*moon,*elev,*water,*temp;static int TF,TZ=80,TX=768;
static void*ld(const char*d,const char*n,long*sz){char b[512];snprintf(b,512,"%s/%s",d,n);FILE*f=fopen(b,"rb");if(!f){fprintf(stderr,"no %s\n",b);exit(1);}fseek(f,0,2);long s=ftell(f);rewind(f);void*p=malloc(s);if(fread(p,1,s,f)!=(size_t)s)exit(1);fclose(f);if(sz)*sz=s;return p;}
void init(const char*d){long s;day=ld(d,"day.bin",0);cloud=ld(d,"cloud.bin",0);moon=ld(d,"moon.bin",0);elev=ld(d,"elev.bin",0);water=ld(d,"water.bin",0);temp=ld(d,"temp.bin",&s);TF=s/(TZ*TX);}
static float tx(const uint8_t*t,float u,float v){u=fr(u)*2048;v=cl(v,0,.9999f)*1023;int x=(int)u,y=(int)v;float a=u-x,b=v-y;int x1=(x+1)&2047,y1=y<1023?y+1:y;return (lerp(lerp(t[y*2048+x],t[y*2048+x1],a),lerp(t[y1*2048+x],t[y1*2048+x1],a),b))/255.f;}
static void ll(v3 q,float*u,float*v){*u=atan2f(q.x,q.z)/6.2831853f+.5f;*v=.5f-asinf(cl(q.y,-1,1))/3.14159265f;}
// temperature of the simulated mantle: a = angle/2pi, z = 0 bottom .. 1 top
static float Tm(float fi,float a,float z){int f0=(int)fi;float ft=fi-f0;f0=((f0%TF)+TF)%TF;int f1=(f0+1)%TF;a=fr(a)*TX;z=cl(z,0,1)*(TZ-1);int x=(int)a,y=(int)z;if(x>=TX)x=0;float p=a-x,q=z-y;int x1=(x+1)%TX,y1=y<TZ-1?y+1:y;float r[2];for(int k=0;k<2;k++){const uint8_t*t=temp+(long)(k?f1:f0)*TZ*TX;r[k]=lerp(lerp(t[y*TX+x],t[y*TX+x1],p),lerp(t[y1*TX+x],t[y1*TX+x1],p),q);}return lerp(r[0],r[1],ft)/255.f;}

// ---------------------------------------------------------------- params
static float P[64];static int SC;
#define RI .1917f
#define RO .5462f
#define RM .955f
// ================= scene 0: planet (0 wedge, 1 front cut, 2 exploded, 3 whole)
static int pid;           // piece id of the last map() call
static __thread int gid;
static inline float shell(float r,float a,float b){return mx(r-b,a-r);}
static float mapP(v3 p){int mode=(int)P[0];p=ry(p,-P[1]);float r=len(p),d=1e9f;gid=0;
 #define U(e,i) {float e_=(e);if(e_<d){d=e_;gid=i;}}
 if(mode==3||(mode==0&&P[2]>=0&&P[2]<.002f)){gid=1;return r-1.f;}
 if(mode==0){float o1=P[4],o2=P[5],o3=P[6];
  float w1=mx(mx(o1-p.x,o1-p.y),o1-p.z),w2=mx(mx(o2-p.x,o2-p.y),o2-p.z),w3=mx(mx(o3-p.x,o3-p.y),o3-p.z);
  U(mx(shell(r,RM,1.f),-w1),1) U(mx(shell(r,RO,RM),-w2),2) U(mx(shell(r,RI,RO),-w3),3) U(r-RI,4)
  if(P[2]>=0){v3 q=sub(p,mul(V(P[8],P[9],P[10]),P[2]));float s=P[3];float rq=len(q);
   float g=.004f;w1=mx(mx(o1+g-q.x,o1+g-q.y),o1+g-q.z);w2=mx(mx(o2+g-q.x,o2+g-q.y),o2+g-q.z);w3=mx(mx(o3+g-q.x,o3+g-q.y),o3+g-q.z);
   U(mx(shell(rq,RM,1.f),w1),5) v3 q2=sub(q,mul(V(P[8],P[9],P[10]),-s));float r2=len(q2);w2=mx(mx(o2+g-q2.x,o2+g-q2.y),o2+g-q2.z);U(mx(shell(r2,RO,RM),w2),6)
   v3 q3=sub(q,mul(V(P[8],P[9],P[10]),-2*s));float r3=len(q3);w3=mx(mx(o3+g-q3.x,o3+g-q3.y),o3+g-q3.z);U(mx(shell(r3,RI,RO),w3),7)}
  return d;}
 if(mode==1){float c1=p.z-P[4],c2=p.z-P[5];U(mx(shell(r,RM,1.f),c1),1) U(mx(shell(r,RO,RM),c2),2) 
  float w=mx(mx(P[6]-p.x,P[6]-p.y),P[6]-p.z);U(mx(shell(r,RI,RO),-w),3) U(r-RI,4) return d;}
 // exploded: bowls below, lids above, ball in the middle
 float e1=P[4],e2=P[5],e3=P[6];
 #define PC(off,a,b,up,i) {v3 q=V(p.x,p.y-(off),p.z);float rr=len(q);U(mx(shell(rr,a,b),(up)?-q.y:q.y),i)}
 U(r-RI,4)
 PC(-e1,RI,RO,0,3) PC(-e2,RO,RM,0,2) PC(-e3,RM,1.f,0,1) PC(e1,RI,RO,1,7) PC(e2,RO,RM,1,6) PC(e3,RM,1.f,1,5)
 return d;}
// ================= scene 1: subduction block
#define XT -.62f
#define RB .60f
#define TH 1.082f
#define SF -.16f
#define VX .32f
static void slab(float x,float y,float*s,float*d){float ex=XT+RB*sinf(TH),ey=SF-RB+RB*cosf(TH);if(x<XT&&y>SF-RB){*s=x-XT;*d=SF-y;return;}
 float rx=x-XT,ry_=y-(SF-RB);float a=atan2f(rx,ry_);if(a>=0&&a<TH&&(rx*rx+ry_*ry_)<4){*s=RB*a;*d=RB-sqrtf(rx*rx+ry_*ry_);return;}
 float px=x-ex,py=y-ey;*s=RB*TH+px*cosf(TH)-py*sinf(TH);*d=-(px*sinf(TH)+py*cosf(TH));if(a<0){*s=x-XT;*d=SF-y;}}
static float hgt(float x,float z){ // terrain height
 float sh=-.30f+.05f*sinf(z*9+1);
 if(x<sh-.02f){float s,d;float y=SF; if(x>XT){float dx=x-XT;y=SF-RB+sqrtf(mx(RB*RB-dx*dx,0));float wall=lerp(-.42f,0,ss(XT+.10f,sh,x));y=mx(y,wall);}
  return y+.012f*(vn(V(x*22,z*22,3))-.5f);}
 float in=ss(sh,sh+.12f,x);
 float m=.035f+.05f*fbm(V(x*6,z*6,1),3);
 float rid=fabsf(fbm(V(x*5+4,z*5,7),4)-.5f)*2;float mt=ss(-.12f,.10f,x)*(1-ss(.38f,.50f,x));
 m+=mt*(.17f*(1-rid)*(1-rid));
 float dv=sqrtf((x-VX)*(x-VX)+(z-P[3])*(z-P[3]));float cone=.40f*powf(mx(0,1-dv/.27f),1.1f);if(dv<.05f)cone-=.06f*(1-dv/.05f);
 m=mx(m,cone+.02f*(vn(V(x*20,z*20,5))-.5f));
 return lerp(-.05f,m,in);}
static float puffs(v3 p){float d=1e9f;float t=P[2];float pw=P[5];if(pw<=0)return d;for(int i=0;i<11;i++){float a=fr(t*.55f+i/11.f);float r=(.035f+.13f*a)*pw*(1-.55f*ss(.75f,1,a));float x=VX+.10f*a*a+.05f*sinf(i*2.4f+a*3)*a*2,y=.36f+.62f*a*pw,z=P[3]-.03f+.07f*sinf(i*1.7f)*a;float q=len(V(p.x-x,p.y-y,p.z-z))-r;float h=cl(.5f+.5f*(d-q)/.05f,0,1);d=i?lerp(d,q,h)-.05f*h*(1-h):q;}return d;}
static float mapC(v3 p){float zf=P[3];gid=1;float hh=hgt(p.x,mn(p.z,zf));float d=mx((p.y-hh)*.55f,p.z-zf);d=mx(d,-2.9f-p.y);d=mx(d,(-P[4])-p.z);
 if(p.x<-.2f){float w=mx(p.y-(.006f*sinf(p.x*30+P[2]*3)+.006f*sinf(p.z*24-P[2]*2.3f)-.004f),p.z-zf+.004f);w=mx(w,(-P[4])-p.z);w=mx(w,p.x+.2f);if(w<d-.0005f){d=w;gid=2;}}
 float q=puffs(p);if(q<d){d=q;gid=3;}
 return d;}
// ================= scene 2: outer core machine
#define NCOL 7
static const float CA[NCOL]={0.42f,2.72f,3.52f,4.18f,5.30f,5.92f,4.74f};
static float mapO(v3 p){float r=len(p),d=1e9f;float t=P[2];U(mx(mx(r-1.42f,1.02f-r),p.z-P[3]),2) U(r-.351f,4)
 for(int i=0;i<NCOL;i++){float R=i==6?.80f:.70f;float cx=R*cosf(CA[i]),cz=R*sinf(CA[i])*1.02f;float hh=sqrtf(1.02f*1.02f-R*R)-.04f;float qx=p.x-cx,qz=p.z-cz;float rho=sqrtf(qx*qx+qz*qz);if(rho>.34f){float e=mx(rho-.21f,fabsf(p.y)-hh);if(e<d){U(e,3)}continue;}
  float dir=(i&1)?-1:1;float th=atan2f(qz,qx);float tw=th*2+dir*(p.y*9.f)-dir*t*5.f;float rad=.135f+.030f*sinf(tw)+.035f*ss(.55f*hh,hh,fabsf(p.y));float e=mx((rho-rad)*.62f,fabsf(p.y)-hh);U(e,10+i)}
 return d;}
// ================= scene 3: inner core (faceted iron ball), Moon, pressure arrows
#define NF 110
static v3 FN[NF];static int fin=0;
static void finit(){for(int i=0;i<NF;i++){float y=1-2*(i+.5f)/NF,r=sqrtf(1-y*y),a=i*2.39996f+.35f*(hf(i,1,2)-.5f);y+=.05f*(hf(i,5,9)-.5f);FN[i]=nrm(V(r*cosf(a),y,r*sinf(a)));}fin=1;}
static __thread int gfac;
static float gem(v3 p,float R){float b=-1e9f;for(int i=0;i<NF;i++){float k=dot(FN[i],p);if(k>b){b=k;gfac=i;}}return b-R*.972f;}
static float mapI(v3 p){float d=1e9f;v3 q=ry(p,-P[1]);float r=len(p);if(r>1.25f){U(r-1.f,1)}else{U(gem(q,1.f),1)}
 if(P[4]<50){v3 m=sub(p,V(P[4],P[5],P[6]));U(len(m)-1.4225f,2)}
 if(P[7]>0){float sq=P[8];for(int i=0;i<6;i++){static const float AX[6][3]={{1,.25f,.35f},{-1,.25f,.35f},{.25f,1,.3f},{-.2f,-1,.35f},{.72f,-.72f,.5f},{-.75f,.72f,.4f}};v3 a=nrm(V(AX[i][0],AX[i][1],AX[i][2]));float u=dot(p,a);v3 pr=sub(p,mul(a,u));float rho=len(pr);float tip=1.06f+sq;float k=u-tip;float head=mx(rho*.80f-(k)*.62f,k-.26f);head=mx(head,-k);float shaft=mx(rho-.075f,fabsf(k-.44f)-.2f);float e=mn(head,shaft)*.8f;U(e,20)}}
 return d;}
static float map(v3 p){switch(SC){case 0:return mapP(p);case 1:return mapC(p);case 2:return mapO(p);default:return mapI(p);}}
static v3 gradn(v3 p,float e){v3 k1=V(1,-1,-1),k2=V(-1,-1,1),k3=V(-1,1,-1),k4=V(1,1,1);return nrm(add(add(mul(k1,map(add(p,mul(k1,e)))),mul(k2,map(add(p,mul(k2,e))))),add(mul(k3,map(add(p,mul(k3,e)))),mul(k4,map(add(p,mul(k4,e)))))));}
static float shadow(v3 p,v3 l,float mxd){float t=.02f,s=1;for(int i=0;i<34&&t<mxd;i++){float h=map(add(p,mul(l,t)));if(h<.0015f)return 0;s=mn(s,9*h/t);t+=cl(h,.012f,.2f);}return ss(0,1,s);}
static float ao(v3 p,v3 n,float sc){float a=0,w=1;for(int i=1;i<5;i++){float h=.03f*i*sc;a+=(h-map(add(p,mul(n,h))))*w;w*=.7f;}return cl(1-2.6f*a/sc,0,1);}

typedef struct{uint32_t c;int id;float em;}pxo;
static v3 SUN;
static pxo shP(v3 pw,v3 n,v3 rd,int id,int X,int Y){pxo o={0,id,0};float t=P[11];v3 p=ry(pw,-P[1]);v3 nl=ry(n,-P[1]);v3 sl=ry(SUN,-P[1]);v3 vd=ry(rd,-P[1]);int mode=(int)P[0];
 v3 q=p;if(mode==2){float e1=P[4],e2=P[5],e3=P[6];float of=id==3?-e1:id==2?-e2:id==1?-e3:id==7?e1:id==6?e2:id==5?e3:0;q.y-=of;}
 if(mode==0&&id>=5){v3 dr=V(P[8],P[9],P[10]);q=sub(p,mul(dr,P[2]-P[3]*(id-5)));}
 float r=len(q);v3 u=nrm(q);int L=id>=5?id-4:id;float a=L==1?RM:L==2?RO:RI,b=L==1?1.f:L==2?RM:RO;if(L==4){a=0;b=RI;}
 float dif=dot(nl,sl);float A=ao(pw,n,1.f);int outer=dot(nl,u)>.86f&&r>b-.01f,inner=dot(nl,u)<-.86f&&r<a+.01f&&L!=4;
 float rim=powf(1-cl(-dot(nl,vd),0,1),3);
 if(L==1&&outer&&mode==0&&P[15]>0){float o1=P[4];float m1=mn(mn(q.x,q.y),q.z)-o1;if(fabsf(m1)<.019f){float pol=acosf(cl(u.y,-1,1));float edge=(q.y-o1<.02f)?1.5f+fabsf(atan2f(q.x,q.z)-.785f)*0+.55f-fabsf(atan2f(q.x,q.z)-.785f)*.7f:pol;if(edge<P[14]){o.c=ramp(HEAT,cl(.99f-fabsf(m1)*20+.25f*ss(.35f,0,P[14]-edge),.4f,1),X,Y,.2f);o.em=P[15];return o;}}}
 if(L==1&&outer){float U_,V_;v3 g=u;ll(g,&U_,&V_);
  float w=tx(water,U_,V_);float e0=tx(elev,U_,V_),eu=tx(elev,U_+.0012f,V_),ev=tx(elev,U_,V_-.0022f);
  v3 te=nrm(V(u.z,0,-u.x)),tn=cross(te,u);if(tn.y<0)tn=mul(tn,-1);
  v3 nb=nrm(sub(nl,add(mul(te,(eu-e0)*3.2f),mul(tn,(ev-e0)*3.2f))));float sh=mode==3?1:shadow(pw,SUN,1.6f);
  float dl=dot(nb,sl);float term=ss(-.18f,.42f,dif)*lerp(.35f,1,sh);
  // clouds (own drift) + their shadow
  float cu=U_+t*P[12];float c=tx(cloud,cu,V_);float cs=tx(cloud,cu+.008f,V_-.008f);
  float lum;if(w>.5f){lum=.20f+.42f*term*(.55f+.45f*mx(dif,0));float hb=0;{v3 h=nrm(sub(sl,vd));hb=powf(mx(dot(nl,h),0),60)*sh;}
    float shore=tx(water,U_+.004f,V_)+tx(water,U_-.004f,V_)+tx(water,U_,V_+.006f)+tx(water,U_,V_-.006f);if(shore<3.4f)lum+=.14f*term;
    lum+=hb*.7f;if(cs>.50f)lum-=.12f*term;o.c=ramp(OCEAN,lum,X,Y,.35f);}
  else{int ix=(int)(fr(U_)*2047),iy=(int)(cl(V_,0,.999f)*1023);uint8_t*d=day+3*(iy*2048+ix);float lm=(d[0]+d[1]+d[2])/765.f;int m=DESERT;if(d[1]>d[0]*1.0f)m=FOREST;if((lm>.62f&&d[2]>d[0]*.93f)||fabsf(u.y)>.955f)m=ICE;if(m==DESERT&&lm<.33f)m=FOREST;
    float bb=lm*.55f+.12f;lum=(.16f+.95f*mx(dl,0)*term+.14f*term)*lerp(.72f,1.18f,bb);if(m==ICE)lum=.25f+.75f*mx(dl,0)*term;if(cs>.50f)lum-=.13f*term;o.c=ramp(m,lum,X,Y,.35f);}
  if(c>.47f){float cl_=.24f+.72f*term*(.4f+.6f*mx(dif,0))+.5f*(c-.62f);o.c=ramp(ICE,cl_,X,Y,.35f);}
  if(term<.10f&&w<.5f&&c<.5f){int ix=(int)(U_*2048*.7f),iy=(int)(V_*1024*.7f);if(hf(ix,iy,4)>.985f)o.c=0xffc860,o.em=.6f;}
  if(rim>.42f&&dif>-.1f){o.c=ramp(WATERF,.45f+.5f*term,X,Y,.5f);}
  return o;}
 float glow=P[7]; // core light
 if(L==4){v3 z=ry(u,t*.3f);float f=1e9f,f2=1e9f;for(int i=0;i<40;i++){float y=1-2*(i+.5f)/40,rr=sqrtf(1-y*y),an=i*2.39996f;v3 s=V(rr*cosf(an),y,rr*sinf(an));float k=1-dot(s,z);if(k<f){f2=f;f=k;gfac=i;}else if(k<f2)f2=k;}
  float li=.52f+.30f*(hf(gfac,3,1)-.5f)+.35f*mx(dot(nl,nrm(add(mul(vd,-1),V(.3f,.6f,0)))),0);if(f2-f<.010f)li-=.22f;o.c=ramp(CRYS,li,X,Y,.3f);o.em=.55f;return o;}
 if(L==3){float an=atan2f(q.z,q.x);v3 fp=outer?mul(u,1.9f):V(q.x*3.3f,q.y*3.3f,q.z*3.3f);
  v3 wq=V(fp.x+1.6f*fbm(add(fp,V(0,t*.5f,0)),3),fp.y+1.6f*fbm(add(fp,V(5,0,t*.45f)),3),fp.z+t*.35f);float f=fbm(wq,2);float st=fabsf(fr(f*3.2f+t*.18f)-.5f)*2;
  float l=.58f+.25f*st+.10f*mx(dif,0)-.12f*(1-A);if(!outer)l+=.10f*(1-ss(RI,RO,r));if(inner)l-=.12f;l-=.10f*ss(.5f,1,rim);o.c=ramp(HEAT,l,X,Y,.4f);o.em=cl((l-.55f)*2.2f,0,1);return o;}
 if(L==2){float z=(r-RO)/(RM-RO);float ang,T;float fi=P[13];v3 g1,g2;
  if(outer||inner){float U_,V_;ll(u,&U_,&V_);float n1=fbm(mul(u,7),3);float l=(inner?.40f:.24f)+.16f*(n1-.5f)+.28f*mx(dif,0)*A;if(inner)l+=.10f*glow;float vein=fabsf(fbm(mul(u,5),3)-.5f);if(vein<.018f)l+=.16f;o.c=ramp(HEAT,l,X,Y,.35f);if(vein<.018f)o.em=.3f;return o;}
  // cut face: find in-plane polar angle
  v3 an=V(fabsf(nl.x),fabsf(nl.y),fabsf(nl.z));float c0,c1,off;if(an.z>an.x&&an.z>an.y){c0=q.x;c1=q.y;off=0;}else if(an.x>an.y){c0=q.z;c1=q.y;off=.33f;}else{c0=q.x;c1=q.z;off=.61f;}
  ang=atan2f(c1,c0)/6.2831853f+off;ang+=P[16];T=Tm(fi,ang,z);float Ta=Tm(fi,ang+.0035f,z),Tr=Tm(fi,ang,z+.03f);
  float bump=(Ta-T)*(c0>0?-1.f:1.f)*.0f-(Ta-T)*1.6f+(T-Tr)*1.5f;
  float tt=T;float l=.18f+.62f*ss(.18f,.98f,tt);l+=.55f*bump;l=lerp(l,.46f,.0f);l*=lerp(.62f,1.f,A);l+=glow*.10f*(1-ss(0,.35f,z));l+=.04f*mx(dif,0);
  o.c=ramp(HEAT,cl(l,.05f,.86f),X,Y,.45f);o.em=cl((l-.62f)*2.f,0,1);
  if(tt<.30f){o.c=ramp(BASALT,.18f+1.1f*tt+.6f*bump,X,Y,.45f);o.em=0;}
  return o;}
 // crust cut / inside
 {float n1=fbm(V(q.x*26,q.y*26,q.z*26),2);float l=.42f+.30f*(n1-.5f)+.30f*mx(dif,0);l*=lerp(.6f,1,A);if(inner)l-=.12f;else if(r>.988f){float U_,V_;ll(u,&U_,&V_);if(tx(water,U_,V_)>.5f){o.c=ramp(WATERF,.45f,X,Y,.3f);return o;}o.c=ramp(GRASS,.45f,X,Y,.3f);return o;}else if(r<.965f)l-=.16f;o.c=ramp(ROCK,l,X,Y,.35f);}
 return o;}

static float strata(float x,float y,float*k){float w=y+.05f*sinf(x*3.1f+.6f)+.035f*(fbm(V(x*5,y*5,2),3)-.5f)*2;float b=w*16;*k=floorf(b);return fr(b);}
// 2D geology on the front face
static pxo geo(float x,float y,float top,int X,int Y){pxo o={0,1,0};float t=P[2];float s,d;slab(x,y,&s,&d);float v=P[7];
 float tn=P[8];
 // pod tunnel
 float tw=P[12]+.005f*sinf(y*60);if(y>P[9]&&fabsf(x-tn)<tw&&y<top+.02f){float e=fabsf(x-tn)/tw;float rib=fr(y*22+(x-tn)*3);float l=.10f+.14f*(rib<.22f)+.25f*ss(.72f,1,e);float hot=1-ss(0,.55f,y-P[9]);if(hot>0&&e>.72f){o.c=ramp(HEAT,.35f+.45f*hot,X,Y,.4f);o.em=.5f*hot;}else o.c=ramp(ROCK,l,X,Y,.2f);o.id=6;return o;}
 // 12 km hole
 if(fabsf(x-P[6])<.0065f&&y>top-.15f*P[10]&&y<top+.02f){o.c=0xfffbe0;o.em=.8f;o.id=7;return o;}
 int inslab=d>0&&d<.33f&&s<3.4f;
 float cb=x>VX-.36f&&x<VX+.36f?0:0;(void)cb;
 // magma chamber, conduit, melt blobs
 float ch=len(V((x-VX)/1.75f,(y+.33f)+.02f*sinf(x*20+t*2),0))-(.072f+.008f*sinf(t*3.1f));
 float co=mx(fabsf(x-VX-.010f*sinf(y*26+t*2))-(.017f+.03f*ss(.18f,.36f,y)),mx(-.33f-y,y-top));ch=mn(ch,co);
 for(int i=0;i<3;i++){float a=(i-1)*.10f;ch=mn(ch,mx(fabsf(x-VX-a*(1+1.1f*cl(-(y+.33f)*0,0,1))-(y+.33f)*a*2.2f)-.007f,mx(-.33f-y,y+.13f+.05f*i)));}
 float hx1=len(V((x-VX)/1.75f,(y+.33f),0))-.07f,hx2=len(V(x-VX,mn(0,y+.33f),0))-.02f;float hk=cl(.5f+.5f*(hx2-hx1)/.16f,0,1);float halo=lerp(hx2,hx1,hk)-.16f*hk*(1-hk)+.02f*(vn(V(x*16,y*16,t*.6f))-.5f);
 float mb=0;for(int i=0;i<9;i++){float a=fr(t*.23f+i/9.f+.03f*i);float bx=VX+.05f*sinf(i*2.1f+a*4)*(1-a*.6f),by=-1.12f+.80f*a;float br=.052f*(.55f+.6f*sinf(3.1416f*cl(a*1.05f,0,1)));float q=((x-bx)*(x-bx)*1.25f+(y-by)*(y-by));mb+=br*br/(q+1e-5f);}
 float melt=1-ss(.06f,.24f,len(V((x-VX)*.8f,(y+1.17f)*1.1f,0)));
 if(!inslab&&(ch<0||(mb>1.f&&y>-1.35f))){float e=ch<0?cl(-ch/.05f,0,1):cl((mb-1)*.9f,0,1);float l=.60f+.34f*e+.05f*sinf(x*40+y*30-t*6);o.c=ramp(HEAT,l,X,Y,.35f);o.em=.9f;o.id=8;return o;}
 if(inslab){float sm=s-v*t;if(d<.085f){float str=fr(sm*3.2f);float l=.46f+.10f*(vn(V(sm*30,d*40,1))-.5f)*2-1.2f*(d-.02f);if(str<.075f)l-=.22f;else if(str<.14f)l+=.12f;if(d<.014f){o.c=ramp(SAND,.45f+.25f*(vn(V(sm*40,0,4))-.5f),X,Y,.3f);if(d<.006f)o.c=ramp(SAND,.75f,X,Y,.2f);}else o.c=ramp(BASALT,l,X,Y,.35f);o.id=2;return o;}
  // chevrons show plate motion
  float l=.30f+.14f*(fbm(V(sm*9,d*9,5),3)-.5f)*2+.10f*(1-(d-.085f)/.245f);float cx=fr(sm*2.1f)/2.1f,cy=fabsf(d-.205f);float cv=cx-.17f+cy*1.0f;if(cy<.062f&&cv>0&&cv<.050f){o.c=ramp(ICE,.72f,X,Y,.1f);o.id=9;return o;}
  o.c=ramp(OLIV,l,X,Y,.35f);if(d>.318f)o.c=ramp(OLIV,.12f,X,Y,.1f);o.id=3;return o;}
 if(d>=.33f||y<-2.3f||(d>0&&s>=3.4f)){float n=fbm(V(x*3.2f+t*.05f,y*3.2f-t*.05f,6),4);float st=fabsf(fr(n*5)-.5f)*2;float l=.34f+.09f*st-.05f*y;o.c=ramp(HEAT,cl(l,.2f,.62f),X,Y,.45f);o.id=4;return o;}
 // overriding plate
 float moho=-.47f-.10f*ss(.0f,.35f,x)*(1-ss(.5f,.9f,x))+.02f*sinf(x*7);float lb=-.88f+.05f*sinf(x*4+1);
 if(y>moho){float k,f=strata(x,y,&k);float h=hf((int)k,3,8);float l=.34f+.26f*h+.16f*(f>.80f)-.16f*(f<.13f)+.14f*(vn(V(x*34,y*34,2))-.5f);
  int cxx=(int)floorf(x*26),cyy=(int)floorf(y*26);float r1=hf(cxx,cyy,31);if(r1>.86f){float qx=fr(x*26)-.5f,qy=fr(y*26)-.5f;float rr=qx*qx*(1+r1)+qy*qy*2.f;if(rr<.10f){l+=.20f+(-qx+qy)*.35f;if(r1>.985f){o.c=ramp(CORAL,.6f+(qy-qx)*.5f,X,Y,.2f);o.id=5;return o;}}}
  float dt_=top-y;if(dt_<.028f&&x>-.27f){int cone=fabsf(x-VX)<.20f;o.c=ramp(cone?SMOKE:GRASS,dt_<.012f?(cone?.55f:.72f):(cone?.25f:.42f),X,Y,.25f);o.id=5;return o;}
  float hv=ss(.15f,.02f,halo);int m=ROCK;if(hv>0){o.em=.25f*hv;o.c=ramp(HEAT,.26f+.30f*hv+.1f*(l-.4f),X,Y,.5f);if(hv>.35f)return o;}
  o.c=ramp(m,l,X,Y,.35f);if(y<moho+.02f)o.c=ramp(m,.10f,X,Y,.1f);o.id=5;return o;}
 if(y>lb){float l=.36f+.20f*(fbm(V(x*9,y*9,9),3)-.5f)*2;int cxx=(int)floorf(x*20),cyy=(int)floorf(y*20);if(hf(cxx,cyy,12)>.80f){float qx=fr(x*20)-.5f,qy=fr(y*20)-.5f;if(fabsf(qx)+fabsf(qy)<.33f)l+=.22f+(qy-qx)*.4f;}float hv=ss(.12f,.02f,halo)+ss(.35f,.9f,mb);if(hv>.3f){o.c=ramp(HEAT,.30f+.22f*hv,X,Y,.5f);o.em=.2f;return o;}o.c=ramp(OLIV,l,X,Y,.35f);if(y<lb+.018f)o.c=ramp(OLIV,.1f,X,Y,.1f);o.id=10;return o;}
 // hot wedge between the plates, with corner flow
 {float n=fbm(V(x*3+.25f*t*0,y*3+t*.10f,8),4);float st=fabsf(fr(n*6+t*.08f)-.5f)*2;float l=.40f+.10f*st+.26f*melt;o.c=ramp(HEAT,cl(l,0,.80f),X,Y,.5f);o.em=.5f*melt;
  for(int i=0;i<14;i++){float a=fr(t*.42f+i*.137f);float s0=RB*TH+.18f+.62f*hf(i,2,7);float ex=XT+RB*sinf(TH),ey=SF-RB+RB*cosf(TH);float bx=ex+(s0-RB*TH)*cosf(TH)+v*t*0,by=ey-(s0-RB*TH)*sinf(TH);bx+=.03f+.05f*a;by+=.02f+.36f*a;float br=.0135f*(1-.5f*a);float q=(x-bx)*(x-bx)+(y-by)*(y-by);if(q<br*br*1.6f&&a<.92f){o.c=q<br*br*.35f?0xeafcff:0x7ad6f8;o.id=11;o.em=.5f;return o;}}
  o.id=4;return o;}}
static pxo shC(v3 p,v3 n,v3 rd,int id,int X,int Y){pxo o={0,id,0};float zf=P[3];float dif=mx(dot(n,SUN),0);
 if(id==3){float A=ao(p,n,1.f);float l=.22f+.62f*(dot(n,SUN)*.5f+.5f)*A;float fire=ss(.55f,.36f,p.y)*P[5];if(fire>.05f&&n.y<.2f){o.c=ramp(HEAT,.35f+.35f*fire,X,Y,.5f);o.em=.4f;return o;}o.c=ramp(SMOKE,l,X,Y,.35f);o.id=20;return o;}
 if(id==4){o.c=ramp(CORAL,.35f+.6f*dif,X,Y,.1f);o.id=21;return o;}
 if(id==2){if(n.z>.8f){float s,d;float dp=-p.y;float l=.62f-1.5f*dp;l+=.05f*sinf(p.x*40+p.y*30+P[2]*2);float ray=ss(.6f,1,sinf(p.x*17+p.y*8+P[2]*.7f));l+=.10f*ray*(1-dp*3);o.c=ramp(WATERF,cl(l,.08f,.9f),X,Y,.45f);if(p.y>-.012f)o.c=0xf0ffff;o.id=22;(void)s;(void)d;return o;}
  v3 h=nrm(sub(SUN,rd));float sp=powf(mx(dot(n,h),0),24);float foam=vn(V(p.x*16+P[2]*.6f,p.z*16,2));float l=.42f+.30f*dif+.5f*sp;if(foam>.80f)l+=.25f;o.c=ramp(WATERF,l,X,Y,.35f);o.id=22;return o;}
 float hh=hgt(p.x,mn(p.z,zf));
 if(p.z>zf-.003f&&n.z>.5f){o=geo(p.x,p.y,hh,X,Y);return o;}
 float sh=shadow(p,SUN,.9f);float A=ao(p,n,.8f);float l=.14f+.80f*dif*lerp(.25f,1,sh)*lerp(.5f,1,A);
 float dv=sqrtf((p.x-VX)*(p.x-VX)+(p.z-zf)*(p.z-zf));int m=GRASS;
 if(p.y<-.02f)m=SAND;else if(p.y<.012f&&p.x<-.1f)m=SAND;else{float k=p.y+.03f*(vn(V(p.x*30,p.z*30,6))-.5f);if(k>.115f||n.y<.62f)m=ROCK,l+=.05f;if(k>.185f&&dv>.26f&&n.y>.45f)m=ICE,l+=.12f;if(dv<.34f&&p.y>.09f){m=SMOKE;l-=.18f;float a=atan2f(p.z-zf,p.x-VX);float riv=fabsf(fr(a*1.6f+.12f*sinf(dv*40)+.3f)-.5f);if(P[5]>0&&riv<.10f&&dv<.05f+.27f*P[11]){o.c=ramp(HEAT,.62f+.22f*(1-dv/.3f),X,Y,.4f);o.em=.9f;return o;}if(dv<.045f){o.c=ramp(HEAT,.86f,X,Y,.3f);o.em=1;return o;}}}
 if(m==GRASS){float f=vn(V(p.x*38,p.z*38,1));if(f>.62f)m=FOREST,l+=.02f;l+=.10f*(f-.5f);}
 o.c=ramp(m,l,X,Y,.35f);o.id=12+m;return o;}
static pxo shO(v3 p,v3 n,v3 rd,int id,int X,int Y){pxo o={0,id,0};float t=P[2];float r=len(p);v3 u=nrm(p);float A=ao(p,n,1.4f);float key=mx(dot(n,SUN),0);float core=mx(dot(n,mul(u,-1)),0)/(0.6f+r*r);
 if(id==4){v3 z=ry(u,t*.5f);float f=1e9f,f2=1e9f;int g=0;for(int i=0;i<64;i++){float y=1-2*(i+.5f)/64,rr=sqrtf(1-y*y),an=i*2.39996f;v3 s=V(rr*cosf(an),y,rr*sinf(an));float k=1-dot(s,z);if(k<f){f2=f;f=k;g=i;}else if(k<f2)f2=k;}float l=.50f+.30f*(hf(g,3,1)-.5f)+.45f*key;if(f2-f<.007f)l-=.25f;o.c=ramp(CRYS,l,X,Y,.3f);o.em=.6f;return o;}
 if(id==2){if(n.z>.8f){float z=(r-1.02f)/.8f;float a=atan2f(p.y,p.x)/6.2831853f;float T=Tm(P[13],a,z),Ta=Tm(P[13],a+.004f,z),Tr=Tm(P[13],a,z+.03f);float l=.16f+.52f*ss(.2f,1,T)-(Ta-T)*.8f+(T-Tr)*.8f;l+=.12f*(1-ss(1.02f,1.12f,r));o.c=ramp(HEAT,cl(l,.05f,.75f),X,Y,.45f);return o;}
  float f=fbm(V(u.x*4+t*.2f,u.y*7,u.z*4),4);float st=fabsf(fr(f*4+t*.12f)-.5f)*2;float l=.24f+.16f*st+.12f*core-.10f*(1-A);o.c=ramp(HEAT,l,X,Y,.45f);o.em=.1f;return o;}
 int i=id-10;if(i<0||i>=NCOL)i=0;float R=i==6?.80f:.70f;float cx=R*cosf(CA[i]),cz=R*sinf(CA[i])*1.02f;float th=atan2f(p.z-cz,p.x-cx);float dir=(i&1)?-1:1;float rd_=sinf(th*2+dir*(p.y*9.f)-dir*t*5.f);
 v3 h=nrm(sub(SUN,rd));float sp=powf(mx(dot(n,h),0),22);float l=.44f+.16f*rd_+.24f*key*A+.10f*core+.5f*sp-.14f*(1-A);float back=ss(-.2f,-.9f,p.z);l-=.12f*back;o.c=ramp(HEAT,cl(l,.12f,1),X,Y,.4f);o.em=cl((l-.6f)*2.2f,0,1);
 if((i&1)&&l<.98f){/* counter-rotating columns read slightly redder */ if(l>.2f)o.c=ramp(HEAT,cl(l-.09f,.1f,1),X,Y,.4f);}
 return o;}
static pxo shI(v3 p,v3 n,v3 rd,int id,int X,int Y){pxo o={0,id,0};float key=mx(dot(n,SUN),0);v3 h=nrm(sub(SUN,rd));
 if(id==2){v3 m=sub(p,V(P[4],P[5],P[6]));v3 u=nrm(m);float U_,V_;ll(ry(u,2.6f),&U_,&V_);float a=tx(moon,U_,V_),b=tx(moon,U_+.003f,V_-.004f);float l=.06f+.90f*key*(.45f+.75f*a)+(a-b)*1.8f*key;o.c=ramp(MOON,l,X,Y,.35f);return o;}
 if(id==20){o.c=ramp(CORAL,.30f+.65f*key,X,Y,.2f);o.id=30;return o;}
 v3 q=ry(p,-P[1]);gem(q,1.f);int g=gfac;float s2=-1e9f;for(int i=0;i<NF;i++)if(i!=g){float k=dot(FN[i],q);s2=mx(s2,k);}float e=dot(FN[g],q)-s2;v3 fn=ry(FN[g],P[1]);
 float k=mx(dot(fn,SUN),0);float sp=powf(mx(dot(fn,h),0),40);float brush=vn(V(dot(q,cross(FN[g],V(.3f,.9f,.2f)))*46,g*3.1f,1));float l=.20f+.62f*k+.12f*(hf(g,3,1)-.5f)+.9f*sp+.08f*(brush-.5f);float rim=powf(1-cl(-dot(n,rd),0,1),2.5f);l+=.35f*rim;if(e<.006f)l+=.16f;else if(e<.018f)l-=.12f;
 o.c=ramp(CRYS,l,X,Y,.3f);o.em=cl((l-.55f)*1.4f,0,1);o.id=40+(g&63);return o;}
static uint32_t mixc(uint32_t a,uint32_t b,float t){int r=(int)lerp((a>>16)&255,(b>>16)&255,t),g=(int)lerp((a>>8)&255,(b>>8)&255,t),l=(int)lerp(a&255,b&255,t);return (r<<16)|(g<<8)|l;}
static pxo bg(v3 rd,int X,int Y){pxo o={0,0,0};
 if(SC==3){float x=(X-P[20])/230.f,y=(Y-P[21])/230.f;float r=sqrtf(x*x+y*y),t=P[2];v3 q=V(x*2.2f,y*2.2f,t*.15f);float f=fbm(V(q.x+1.5f*fbm(add(q,V(t*.2f,0,3)),3),q.y+1.5f*fbm(add(q,V(9,t*.16f,0)),3),q.z),4);float st=fabsf(fr(f*3.6f+t*.05f)-.5f)*2;float l=.30f-.13f*r+.17f*st;l=lerp(l,.02f,P[9]);o.c=ramp(HEAT,cl(l,0,.70f),X,Y,.5f);o.em=0;
  if(P[9]>0){uint32_t n=0x0a0c26;float g=P[9];float hv=(BAY[(Y&3)*4+(X&3)]+.5f)/16;if(hv<g)o.c=n;}
  return o;}
 // stepped deep-space backdrop
 static const uint32_t B[5]={0x070920,0x0a0d2a,0x0f1336,0x151a44,0x1c2254};float x=(X-P[20])/P[22],y=(Y-P[21])/P[22];float r=sqrtf(x*x+y*y);float l=cl(1-r,0,1)*4.2f;float d=(BAY[(Y&3)*4+(X&3)]+.5f)/16-.5f;int i=(int)cl(floorf(l+d*.55f),0,4);o.c=B[i];
 int k=(X*7+Y*13);(void)k;uint32_t h=hsh(X,Y,77);if((h%1500)==0){o.c=(h>>12&3)==0?0xf4f8ff:0x8a94cc;}else if((hsh(X/2,Y/2,99)%5200)==0)o.c=0xb8c4f0;
 return o;}
// cam: pos3 right3 up3 fwd3 focal(px) cx cy
void render(int sc,const float*cam,const float*prm,const float*sun,uint8_t*rgb,uint8_t*ido,uint8_t*emo,float*dep,int y0,int y1){
 SC=sc;memcpy(P,prm,sizeof(P));if(!fin)finit();SUN=nrm(V(sun[0],sun[1],sun[2]));v3 ro=V(cam[0],cam[1],cam[2]),R=V(cam[3],cam[4],cam[5]),Up=V(cam[6],cam[7],cam[8]),F=V(cam[9],cam[10],cam[11]);float fo=cam[12],cx=cam[13],cy=cam[14],far=cam[15],stp=cam[16];
 for(int Y=y0;Y<y1;Y++)for(int X=0;X<W;X++){v3 rd=nrm(add(F,add(mul(R,(X+.5f-cx)/fo),mul(Up,-(Y+.5f-cy)/fo))));float t=cam[17];int hit=0;v3 p;for(int i=0;i<230;i++){p=add(ro,mul(rd,t));float d=map(p);if(d<.0006f*(1+t*.25f)){hit=1;break;}t+=d*stp;if(t>far)break;}
  int k=Y*W+X;pxo o;if(hit){map(p);int id=gid;v3 n=gradn(p,.0012f);map(p);if(sc==0)o=shP(p,n,rd,id,X,Y);else if(sc==1)o=shC(p,n,rd,id,X,Y);else if(sc==2)o=shO(p,n,rd,id,X,Y);else o=shI(p,n,rd,id,X,Y);dep[k]=t*dot(rd,F);if(o.id==0)o.id=250;}else{o=bg(rd,X,Y);dep[k]=1e6f;}
  rgb[k*3]=o.c>>16;rgb[k*3+1]=o.c>>8;rgb[k*3+2]=o.c;ido[k]=o.id;emo[k]=(uint8_t)(cl(o.em,0,1)*255);}}
