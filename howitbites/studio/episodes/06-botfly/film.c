#include "core.h"
#include "hand.h"
#include "stage.h"
// ================================================================ the arm, from outside
static struct{int on;F bump,tail,look,scar,hole,red,nod,fz;}Ar;static V AP,AN,AX,AY; // centre of the bump on the arm, outward, two directions along the skin
#define AXQ -15.6f
static F armr(F x){return mix(2.55f,4.3f,sg(-x,9,44))*.98f;}
static F armd(V p,int*w){int wh;F D=handd(p,&wh);*w=0;V q=hl(p);
  if(D<6&&q.x<-5){V a=sub(p,AP);F ax=dot(a,AX),ay=dot(a,AN),az=dot(a,AY);if(len(a)<11){if(Ar.bump>.01f){{F w_=ss(-12.5f,-9.2f,q.x);if(w_<1)D=mix(seg3(v(q.x,q.y*.86f,q.z*1.12f),v(-9,-.1f,0),v(-44,-.6f,0),2.55f,4.3f)*.88f,D,w_);}F g=powf((ax+.4f)*(ax+.4f)/25.f+az*az/14.f,1.15f);F hgt=Ar.bump*(1.75f*expf(-g)+.16f*vn(mul(p,.7f))*expf(-g*.6f));D=(D-hgt*ss(-3.8f,-.8f,ay))*.86f;}
      if(Ar.hole>0){F r=sqrtf(ax*ax*.72f+az*az)*(1+.10f*sinf(atan2f(az,ax)*3+1));F c=mx(r-Ar.hole*1.22f,-(ay-Ar.bump*1.45f+1.9f));D-=.20f*Ar.hole*expf(-powf(r-Ar.hole*1.46f,2)*9);F d2=smax(D,-c,.14f);if(d2>D+.02f)*w=1;D=d2;}}
    // hairs, one per cell along and around the arm
    F an=atan2f(q.y*.86f,-q.z*1.12f),R=armr(q.x);F cx=q.x/1.9f,ca=an/.34f;for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=(int)floorf(cx-.5f)+i,A=(int)floorf(ca-.5f)+j;if(hs(X,A+9)<.36f||X>-5)continue;F HL=.75f+.5f*hs(X,A+11);F hx=(X+.5f+.5f*(hs(X,A+3)-.5f))*1.9f,ha=(A+.5f+.5f*(hs(X,A+5)-.5f))*.34f;if(fabsf(ha)>1.7f)continue;F r=R/.93f;V b=v(hx,sinf(ha)*r/.93f,-cosf(ha)*r/1.06f),n=nrm(v(0,b.y,b.z));V wb=hw(b);if(len(sub(wb,AP))<4.6f*Ar.bump+.3f)continue;V t=add(b,add(mul(n,.42f),v(-1.05f*HL,.5f*(hs(X,A)-.5f)*2,0))),t2=add(t,add(mul(n,.05f),v(-1.1f*HL,.7f*(hs(X,A+1)-.5f),0)));F h=mn(seg3(q,b,t,.048f,.042f),seg3(q,t,t2,.042f,.030f))*.8f;if(h<D){D=h;*w=2;}}}
  if(Ar.tail>0){V a=sub(p,add(AP,mul(AN,Ar.bump*1.45f-2.0f)));F y=dot(a,AN),L=1.9f+3.3f*Ar.tail,u=cl(y/L,0,1);F x=dot(a,AX)-Ar.look*1.5f*u*u,z=dot(a,AY)-Ar.nod*u*u;F f=y*1.15f;f-=floorf(f);F r=mix(1.16f,.86f,u)*(1+.06f*sinf(3.1416f*f)-.09f*expf(-powf(mn(f,1-f)/.14f,2))*(u<.95f));F c=(sqrtf(x*x+z*z+(y-u*L)*(y-u*L))-r)*.74f;if(c<D){D=c;*w=3;}for(int s=-1;s<=1;s+=2){F k=len(v(x-s*.37f,y-L-.40f,z+Ar.fz*.64f))-.35f;if(k<D){D=k;*w=s<0?4:5;}}}
  return D;}
static void armm(V p,int w,V n,Hit*h){V a=sub(p,AP);F y=dot(a,AN),R=len(sub(a,mul(AN,y)));if(w==2){h->m=HAIR;h->id=20;h->sp=.4f;h->ds=.08f;return;}
  if(w==3){h->m=LARV;h->id=21;h->sp=.7f;h->rough=.2f;V b=sub(p,add(AP,mul(AN,Ar.bump*1.45f-2.0f)));F f=dot(b,AN)*1.15f;f-=floorf(f);h->ds=.04f;if(f<.10f||f>.90f){h->m=LARD;h->ds=-.03f;}return;}
  if(w>=4){V b=sub(p,add(AP,mul(AN,Ar.bump*1.45f-2.0f)));F L=1.9f+3.3f*Ar.tail;V m=v((dot(b,AX)-Ar.look*1.5f-(w==4?-.37f:.37f))/.35f,(dot(b,AN)-L-.40f)/.35f,(dot(b,AY)-Ar.nod+Ar.fz*.64f)/.35f);h->m=SPI;h->id=w+20;h->sp=1;h->rough=.08f;h->ds=.12f;F r=sqrtf(m.x*m.x+m.y*m.y);if(r<.46f&&m.z*Ar.fz<0){h->m=PUP;h->ds=0;h->id=w+30;}else if(r>.86f){h->m=SPN;h->id=w+34;}return;}
  handm(p,0,h);if(w==1){h->m=CAVW;h->id=22;h->sp=.8f;h->rough=.15f;h->ds=.02f;return;}
  h->sp=.18f;h->rough=.5f;F N=vn(mul(p,.55f));if(h->m==SKIN){h->ds+=.025f*vn(mul(p,1.9f));if(Ar.red>0){F e=R-Ar.red*5.6f-1.5f*N;F ax=dot(a,AX),az=dot(a,AY);e=sqrtf(ax*ax*.40f+az*az)-Ar.red*3.7f-.9f*N;F cr=sqrtf(ax*ax*.72f+az*az);if(cr<(1.74f+.22f*vn(mul(p,1.6f)))*Ar.hole&&Ar.hole>.3f){h->m=PUS;h->ds=-.02f;h->sp=.8f;h->rough=.12f;}else if(cr<2.8f+.6f*N&&Ar.hole>.3f&&e<0){h->m=NCAP;h->ds=.12f+.06f*N;h->sp=.6f;h->rough=.2f;}else if(e<0){h->m=INFL;h->ds+=.03f;h->sp=.45f;h->rough=.25f;}}if(Ar.scar>0){F x=dot(a,AX),z=dot(a,AY);if(fabsf(z+.2f*sinf(x*1.6f))<.24f+.07f*sinf(x*5)&&fabsf(x)<1.9f*Ar.scar){h->m=INFL;h->ds=.02f;}}}}
// ================================================================ timeline
#define NO 780
enum{s_A,s_B,s_C,s_D,s_E,s_F,s_G,s_H,s_I,s_J,s_K,s_L,s_M};
static const int ST[]={0,42,104,160,216,262,382,458,510,544,634,672,720,780};
static const int GR[]={262,286,307,325,340,353,364,373,382}; // growth beats, faster and faster
#define F_OUT 600
static int sh,FS=-1;static F FR;static F lt;static int SKY;static F TOD,GLOW;static F LAB[3];static int lab;
static int CK,CW;
static F map(V p){F D=1e9;CK=0;int w;F d;if(SC==1){D=armd(p,&w);CK=1;CW=w;if(Mq.on){d=mosq(p,&w);if(d<D){D=d;CK=3;CW=w;}}return D;}
  D=tissue(p,&w);CK=0;CW=w;for(int i=0;i<3;i++)if(Lv[i].on){d=lard(&Lv[i],p,&w);if(d<D){D=d;CK=10+i;CW=w;}}if(Mq.on){d=mosq(p,&w);if(d<D){D=d;CK=3;CW=w;}}d=tools(p,&w);if(d<D){D=d;CK=4;CW=w;}return D;}
static void mat(V p,V n,Hit*h){map(p);int K=CK,w=CW;if(K==0)tmat(p,w,n,h);else if(K==1)armm(p,w,n,h);else if(K==3)mosm(p,w,n,h);else if(K==4)toolm(p,w,n,h);else larm(&Lv[K-10],p,w,n,h);}
static void band(F s,const F(*C)[3],int n,F*c,F x,F y,F lev){s=cl(s+(BY[(int)y&3][(int)x&3]/16.f-.47f)*.55f/lev,0,.9999f);s=floorf(s*lev)/lev*(n-1);int k=(int)s;if(k>n-2)k=n-2;F t=s-k;for(int i=0;i<3;i++)c[i]=C[k][i]+(C[k+1][i]-C[k][i])*t;}
static void leafs(F x,F y,F*c,F dk){ // big blurred jungle leaves, back to front
  for(int k=0;k<22;k++){int side=k&1;F cx=side?W+30-150*hs(k,2)*hs(k,12):-30+150*hs(k,2)*hs(k,12),cy=-40+470*hs(k,3),an=(side?2.7f:.45f)+(hs(k,4)-.5f)*1.5f+.03f*sinf(FR*.05f+k),L=95+85*hs(k,5),B=20+20*hs(k,6);F X=x-cx,Y=y-cy;rot(&X,&Y,-an);X+=L*.55f;F u=X/L;if(u<0||u>1)continue;F w=B*sinf(3.1416f*powf(u,.8f));if(fabsf(Y)>w)continue;F lay=k/22.f;F v_=fabsf(Y)/w;F rib=fabsf(Y)<1.1f?1:0;F ve=fabsf(sinf((X-fabsf(Y)*1.1f)*.33f))<.13f?1:0;F s=(.22f+.55f*lay)*(1-.35f*v_)+(Y<0?.10f:0)+.16f*rib+.08f*ve;s=floorf(s*12)/12;c[0]=mix(8,96,s*s)*dk;c[1]=mix(38,196,s)*dk;c[2]=mix(44,112,s)*dk;}}
static void sky(F x,F y,V d,F*c){
  if(SKY==0||SKY==4){static const F C[5][3]={{6,30,40},{10,62,66},{24,112,96},{84,170,116},{196,228,150}};F u=(x-150)/(y+150);F r=powf(mx(0,sinf(u*13+.6f*sinf(FR*.03f))),4);band(.80f-1.05f*powf(y/420,.75f)+.22f*r*(1-y/500),C,5,c,x,y,22);leafs(x,y,c,SKY==4?.62f:.85f);if(SKY==4)for(int i=0;i<3;i++)c[i]*=.80f;}
  else if(SKY==1){ // days go by: sun, moon, stars, tree line
    static const F K[4][4][3]={{{8,10,38},{16,22,66},{30,40,96},{58,70,128}},{{70,60,130},{190,96,130},{250,150,110},{255,214,150}},{{40,120,196},{88,172,226},{150,212,238},{214,240,240}},{{54,34,98},{150,52,104},{236,104,80},{255,190,110}}};
    F t=TOD-floorf(TOD);F q=t*4;int a=((int)q)&3,b=(a+1)&3;F m=ss(.25f,.75f,q-floorf(q));F C[4][3];for(int i=0;i<4;i++)for(int j=0;j<3;j++)C[i][j]=mix(K[a][i][j],K[b][i][j],m);band(cl(y/300,0,1),C,4,c,x,y,20);
    F nt=1-ss(.10f,.26f,t)*(1-ss(.80f,.95f,t));if(nt>.3f){for(int k=0;k<40;k++){F X=hs(k,1)*W,Y=hs(k,2)*230;if(fabsf(x-X)<.9f+(k%5==0)&&fabsf(y-Y)<.9f+(k%5==0)){for(int i=0;i<3;i++)c[i]=mix(c[i],240,nt*.8f);}}}
    F sa=(t-.5f)*3.6f;F sx=W/2+sinf(sa)*165,sy=196-cosf(sa)*138;F e=hypotf(x-sx,y-sy);if(e<21){c[0]=255;c[1]=246;c[2]=206;}else if(e<34)for(int i=0;i<3;i++)c[i]=mix(c[i],i==0?255:i==1?226:170,.35f);
    F mt=t<.5f?t+1:t;F ma=(mt-1.0f)*3.6f;sx=W/2+sinf(ma)*165;sy=196-cosf(ma)*138;e=hypotf(x-sx,y-sy);if(e<16){int cr=hypotf(x-sx-5,y-sy+3)<4||hypotf(x-sx+5,y-sy-4)<3;c[0]=cr?186:226;c[1]=cr?196:234;c[2]=cr?224:252;}
    F lt_=.35f+.65f*(1-nt);for(int l=0;l<2;l++){F hy=(l?262:240)-14*fabsf(sinf(x*(l?.052f:.037f)+l*2))-9*fabsf(sinf(x*.13f+l))-4*fabsf(sinf(x*.41f+l*3));if(y>hy){c[0]=mix(l?10:22,l?30:70,lt_);c[1]=mix(l?20:36,l?84:128,lt_);c[2]=mix(l?34:54,l?66:104,lt_);}}}
  else if(SKY==2){static const F C[5][3]={{36,86,104},{60,124,138},{104,166,172},{160,206,204},{214,238,232}};F lx=x-262,ly=y-62;F g=expf(-(lx*lx+ly*ly)/(150*150));band(.30f+.62f*g-.10f*(y/H),C,5,c,x,y,20);if(fabsf(fmodf(x+13,74))<1.6f||fabsf(fmodf(y+20,96))<1.6f)for(int i=0;i<3;i++)c[i]*=.88f;
    F e=hypotf(lx,ly);if(e<74&&e>69){c[0]=70;c[1]=96;c[2]=112;}else if(e<=69){F m=e/69;c[0]=mix(228,176,m);c[1]=mix(242,206,m);c[2]=mix(246,214,m);for(int k=0;k<7;k++){F a=k*1.0472f,X=k<6?cosf(a)*41:0,Y=k<6?sinf(a)*41:0;F q=hypotf(lx-X,ly-Y);if(q<15){c[0]=c[1]=255;c[2]=q<10?255:226;}else if(q<17){c[0]=120;c[1]=150;c[2]=164;}}}if(ly<-60&&fabsf(lx)<7){c[0]=90;c[1]=118;c[2]=132;}}
  else{static const F C[5][3]={{58,150,214},{104,188,232},{160,218,240},{214,240,240},{250,250,226}};band(cl(y/520,0,1),C,5,c,x,y,20);for(int k=0;k<9;k++){F X=fmodf(hs(k,7)*520+FR*.35f,520)-80,Y=40+hs(k,8)*260,r=16+20*hs(k,9);F e=mn(hypotf(x-X,(y-Y)*1.7f)-r,mn(hypotf(x-X-r,(y-Y-4)*1.7f)-r*.8f,hypotf(x-X+r*.9f,(y-Y-5)*1.7f)-r*.7f));if(e<0&&y<Y+r*.42f){F s=e<-5?1:.86f;c[0]=mix(c[0],255*s,.85f);c[1]=mix(c[1],255*s,.85f);c[2]=mix(c[2],252,.85f);}}}}
static void fog(F t,V p,F*c){if(SC==0&&p.z<-6){F k=cl((-p.z-6)/34,0,.55f);k=floorf(k*10)/10;static const F B[4][3]={{40,96,84},{120,130,150},{120,170,176},{170,210,226}};for(int i=0;i<3;i++)c[i]=mix(c[i],B[SKY&3][i],k);}}
static void point(V p){F x,y;if(proj(p,&x,&y)){LAB[0]=x;LAB[1]=y;lab=1;}}
static void shake(F a,F t){SHX=a*sinf(t*2.9f);SHY=a*cosf(t*3.5f);}
static void hset(V X,V Z){Hd.X=nrm(X);Hd.Y=nrm(crs(Hd.X,Z));Hd.Z=crs(Hd.Y,Hd.X);}
static void fingers(F a,F b,F c){for(int i=0;i<4;i++){Hd.fl[i][0]=a+.04f*i;Hd.fl[i][1]=b+.05f*i;Hd.fl[i][2]=c;Hd.spl[i]=.10f-.07f*i;}}
static F tail0(void){return G.bump-1.35f;} // where the tail end rests, just under the air hole
static void stage(F w,F tx,F ty){SC=0;BB=6.5f;cam(v(tx*.6f+1.5f,ty+13,62),v(tx,ty,0),w,0);}
static void grown(F s){ // the maggot and its pocket at size s 0..1
  G.bump=3.2f*powf(s,1.3f);G.bw=5.2f+1.6f*s;G.hole=mix(.20f,.62f,s);G.infl=ss(.05f,.6f,s);
  Lar*l=&Lv[0];l->on=1;l->L=mix(2.3f,12.6f,s);l->R=mix(.40f,2.85f,powf(s,1.05f));l->neck=.10f*s;l->sp=ss(.12f,.4f,s);l->kk=.62f;l->A=.16f;l->ph=FR*.16f;l->hk=.5f+.5f*sinf(FR*.9f);l->o=v(0,tail0(),0);
  G.cR=l->R*1.16f+.22f;G.cL=l->L*1.0f+.35f*l->R;G.cy=l->o.y-.7f-.8f*s;}
static void armset(F t){SC=1;BB=0;memset(&Hd,0,sizeof Hd);Hd.on=1;Hd.s=1;hset(v(-.50f,.86f,.10f),v(.12f,.16f,-.98f));fingers(.10f,.16f,.10f);Hd.th=.55f;for(int i=0;i<4;i++)Hd.spl[i]=.20f-.135f*i;Hd.o=v(0,0,0);handpose();V c=hw(v(AXQ,0,0));Hd.o=mul(c,-1);handpose();V n=nrm(v(.70f,.36f,.62f));{V X=Hd.X;n=nrm(sub(n,mul(X,dot(n,X))));}Ar.fz=1;AN=n;AP=add(hw(v(AXQ,0,0)),mul(n,armr(AXQ)*.98f));AX=Hd.X;AY=crs(AX,n);if(AY.z>0){Ar.fz=-1;}LD=nrm(v(-.45f,.62f,.66f));cam(v(5,-7,56),v(.3f,.6f,2),25,0);AMB=.24f;}
static void setup(F f){FR=f;if(FS>=0)sh=FS;else{sh=0;while(f>=ST[sh+1])sh++;}F t=lt=f-ST[sh],n=ST[sh+1]-ST[sh],u=t/n;T=f;lab=0;SHX=SHY=0;SKY=0;SHAD=1;AMB=.23f;KEY=.72f;RIM=.18f;TMAX=135;
  memset(&G,0,sizeof G);memset(Lv,0,sizeof Lv);memset(&Mq,0,sizeof Mq);memset(&Tw,0,sizeof Tw);memset(&Sc,0,sizeof Sc);memset(&Sy,0,sizeof Sy);memset(&Sb,0,sizeof Sb);memset(&Fi,0,sizeof Fi);memset(Bb,0,sizeof Bb);memset(&Ar,0,sizeof Ar);G.bw=5;G.lev=-99;G.wat=-99;LD=nrm(v(-.46f,.74f,.60f));
  F jit=sinf(f*2.3f);
  switch(sh){
  case s_A:{armset(t);SKY=4;Ar.on=1;Ar.bump=1;Ar.hole=1;Ar.red=1;F k=t;F up=.55f+.45f*sinf(k*.30f+1.2f);if(k>20&&k<27)up*=.1f;Ar.tail=.15f+.95f*up;Ar.look=.8f*sinf(k*.21f+.5f);Ar.bump=1+.05f*sinf(k*.30f);F z=ez(u);cam(v(5,-7,56),v(mix(.6f,1.9f,z),mix(3.0f,1.6f,z),2),mix(21.5f,17,z),0);Ar.nod=.5f*sinf(k*.17f);break;}
  case s_B:case s_C:{F k=f-ST[1];stage(15.5f,2.5f,1.7f);SKY=0;Mq.on=1;Mq.s=1;Mq.X=v(1,0,-.10f);Mq.X=nrm(Mq.X);Mq.Y=v(0,1,0);Mq.Z=crs(Mq.X,Mq.Y);Mq.o=v(0,.02f,-.12f);
    Mq.ins=ez(sg(k,10,24));F off=ei(sg(k,102,118));Mq.ab=.10f+.90f*ez(sg(k,26,96));if(k>94){Mq.ins*=1-ez(sg(k,92,100));Mq.lift=sg(k,98,104);Mq.fl=1;Mq.o=add(Mq.o,mul(v(.35f,1,.1f),17*off+.5f*sg(k,98,104)));}
    G.hole=k>16?.10f:0;G.cy=-2.6f;if(k<=16)G.cy=9;Mq.hat=0;
    if(sh==s_C){F c=t;Lar*l=&Lv[1];l->on=c>=12;l->L=1.55f;l->R=.25f;l->neck=.05f;l->sp=1;l->kk=1.0f;l->A=.75f;l->ph=f*.55f;l->hk=.5f;V e=mw_(add(eggp(7),v(.10f,-.62f-.35f*Mq.ins,.16f)));F s=ez(sg(c,12,24)),dr=ei(sg(c,26,35));F y=mix(e.y+.9f*(1-s)-.25f,.32f,dr);F a=mix(.0f,-1.5708f,ez(sg(c,29,38)));l->a=a;l->o=v(e.x+.75f*sg(c,29,38),y,e.z+.1f);if(c<24)l->L=.3f+1.25f*s;if(c>35){l->o.y=.30f+.12f*fabsf(sinf((c-35)*.5f))*expf(-(c-35)*.12f);}
      F z=ez(sg(c,2,26));stage(mix(15.5f,10.5f,z),mix(2.5f,3.2f,z),mix(1.7f,1.2f,z));}
    break;}
  case s_D:{SKY=0;G.hole=.17f;G.cy=-2.4f;Lar*l=&Lv[1];l->on=1;l->L=1.75f;l->R=.30f;l->sp=1;l->neck=.05f;l->kk=1;l->A=.55f;l->ph=f*.5f;l->hk=.5f+.5f*sinf(f*.9f);
    F cr=sg(t,0,24),in=ez(sg(t,24,32)),go=ei(sg(t,46,55));F step=cr*5+.16f*sinf(cr*31.4f);F X=mix(5.3f,1.75f,cl(step/5,0,1));l->sq=(1-in)*1.6f;F a=mix(-1.5708f,.12f*sinf(t*.9f)*(1-go),in);l->a=a;F hx=mix(X-l->L,.02f,in),hy=mix(.30f,-.55f,in);l->o=v(hx-sinf(a)*l->L*-1*-1,hy+cosf(a)*l->L,mix(.10f,.05f,in));if(in>=1)l->A=.75f*(1-go);l->o.y-=2.3f*go+.25f*ez(sg(t,34,46));
    F z=ez(sg(t,2,30));stage(mix(10.5f,7.6f,z),mix(3.2f,.5f,z),mix(1.2f,.55f,z));break;}
  case s_E:{SKY=0;F e=ez(sg(t,0,46));Lar*l=&Lv[0];grown(.0f);F y=mix(-.35f,-1.35f,ez(sg(t,0,30)));l->o=v(.12f*sinf(t*.5f),y,0);l->L=mix(1.8f,2.3f,e);l->R=mix(.32f,.40f,e);l->A=.55f;l->ph=f*.45f;l->sq=1;G.cR*=ez(sg(t,2,24));G.cy=l->o.y-.5f;G.hole=.18f;F z=ez(sg(t,6,42));stage(mix(7.6f,22,z),mix(.5f,0,z),mix(.0f,-3.3f,z));if(t<30)shake(.6f*sinf(t*.8f),t*2);break;}
  case s_F:{SKY=1;int i=0;while(i<7&&f>=GR[i+1])i++;F a=GR[i],b=GR[i+1];F w=(f-a)/(b-a);F k=f-a;F s0=i/8.f,s1=(i+1)/8.f;F e=eo(sg(k,0,7))+.35f*expf(-k*.30f)*sinf(k*.9f)*(k<22);F s=cl(mix(s0,s1,e),0,1.03f);grown(s);TOD=w+.02f;Lv[0].A=.16f+.18f*expf(-k*.2f);Lv[0].R*=1+.06f*expf(-k*.35f)*cosf(k*1.1f);stage(22,0,-3.3f);shake(1.2f*(1+i*.25f)*expf(-k*.35f),k);
    F nt=1-ss(.10f,.26f,TOD)*(1-ss(.80f,.95f,TOD));KEY=mix(.72f,.52f,nt);AMB=mix(.23f,.20f,nt);break;}
  case s_G:{SKY=3;grown(1);F pk1=ez(sg(t,3,9))*(1-ez(sg(t,39,41))),pk2=ez(sg(t,60,64));F pk=mx(pk1,pk2);Lar*l=&Lv[0];l->o.y=tail0()+pk*3.0f-.5f*sg(t,41,43)*(1-pk2);l->A=.10f;l->tb=.75f*pk;l->tx=pk*(t<40?.50f*sinf(sg(t,10,37)*9.42f):.30f*sinf((t-60)*.55f));
    F fi=ez(sg(t,24,37)),pr=ei(sg(t,37,41)),bk=ez(sg(t,48,57));Fi.on=t>20&&t<60;Fi.t=add(v(0,2.75f,.4f),add(v(13*(1-fi)+15*bk,10*(1-fi)+11*bk,0),v(1.6f*(1-pr)+.0f,2.3f*(1-pr),0)));G.dent=1.25f*pr*(1-ez(sg(t,48,52)));G.dx=.4f;
    F z=ez(sg(t,0,14));stage(mix(22,14.5f,z),mix(0,.5f,z),mix(-3.3f,2.6f,z));if(t>=41&&t<48)shake(3*expf(-(t-41)*.5f),t);break;}
  case s_H:{SKY=2;grown(1);F m=ez(sg(t,4,24));G.jel=.02f+.98f*ez(sg(t,7,22));G.jx=mix(-3.0f,0,m);Sb.on=t<36;Sb.t=v(mix(-10,2.6f,m)+14*ei(sg(t,25,35)),2.6f+1.9f*expf(-powf(mix(-10,2.6f,m)*.22f,2))+9*ei(sg(t,25,35))-1.2f*(1-expf(-powf(mix(-10,2.6f,m)*.22f,2))),1.0f);
    F pn=ez(sg(t,20,50));Lar*l=&Lv[0];l->A=.16f+.30f*pn;l->kk=.62f+.5f*pn;l->ph=f*(.16f)+t*t*.012f*pn;l->o.y+=.9f*pn+.25f*jit*pn;l->sq=.8f*pn;for(int i=0;i<3;i++){F b=fmodf(t+i*9,27);Bb[i].on=t>18&&b>2;Bb[i].x=-.5f+.6f*i;Bb[i].y0=G.bump+.35f+b*.055f;Bb[i].r=(.18f+.02f*b)*(b<24);}
    stage(18.5f,.3f,-1.0f);shake(.8f*pn,t);break;}
  case s_I:{SKY=2;grown(1);G.jel=1-sg(t,0,5);Lar*l=&Lv[0];l->A=.22f;l->ph=f*.25f;F in=ez(sg(t,3,11)),ou=ei(sg(t,22,31));Sc.on=t<32;Sc.t=v(-.45f+.95f*ez(sg(t,12,21)),mix(12,.7f,in)+13*ou,.15f);G.cut=ez(sg(t,12,21));G.ooz=.8f*ez(sg(t,14,26));stage(15.5f,.2f,2.2f);break;}
  case s_J:{SKY=2;grown(1);G.cut=1;G.ooz=.8f*(1-ez(sg(t,10,30)));Lar*l=&Lv[0];F gr=ez(sg(t,2,12)),cl_=ez(sg(t,12,16));F pull=0;static const int PP[4]={24,34,43,50};for(int i=0;i<4;i++)pull+=ez(sg(t,PP[i]-8,PP[i]))*1.05f+eo(sg(t,PP[i],PP[i]+3))*.55f;F bot=0;for(int i=0;i<4;i++)bot+=eo(sg(t,PP[i],PP[i]+3))*.95f;F o_=t-(F_OUT-ST[s_J]);F ot=eo(sg(o_,0,6));
    F ty0=tail0()+2.2f;F top=ty0+pull+(17.8f-pull-ty0+3.2f)*ot+(o_>6?.5f*sinf(o_*.35f)*expf(-(o_-6)*.05f):0);F head=tail0()-12.6f+bot;if(o_>=0)head=mix(head,top-12.0f,eo(sg(o_,0,5)));l->o=v(.15f*jit*(t>16&&o_<0),mix(tail0()+.6f*ez(sg(t,0,9))*1.6f,top,ez(sg(t,9,16))),mix(0,.35f,ot));l->L=l->o.y-head;l->R=2.85f*sqrtf(12.6f/mx(l->L,10));l->neck=.10f+.10f*sg(pull,0,3)*(1-ot);l->A=o_<0?.10f:.42f*(.6f+.4f*expf(-o_*.03f));l->kk=o_<0?.62f:.95f;l->ph=f*(o_<0?.2f:.42f);l->hk=.5f+.5f*sinf(f*1.1f);l->sq=o_<0?.5f*sg(t,16,20):.4f;
    G.bump=3.2f+.42f*pull*(o_<0)-(o_>=0?1.3f*eo(sg(o_,0,5)):0);if(o_<0){G.cy=l->o.y-1.5f;G.cL=G.cy-head+1.0f;}else{G.cy=tail0()-1.0f;G.cL=13.4f;G.cR=3.55f-.5f*ez(sg(o_,0,20));}if(o_>=0)G.hole=.9f;
    Tw.on=1;Tw.an=-.16f;Tw.op=mix(1.5f,.62f,cl_);Tw.t=v(0,l->o.y+mix(13,.0f,gr)-.30f,.25f);Tw.t.x=l->o.x+l->tx;
    F z=ez(sg(t,14,48)),q=eo(sg(o_,-1,7));F zz=ez(sg(o_,12,30));stage(mix(mix(17,20,z),mix(23.5f,17.5f,zz),q),mix(0,.4f,q),mix(mix(1.8f,.6f,z),mix(8.6f,11.8f,zz),q));for(int i=0;i<4;i++)if(t>=PP[i])shake(3.2f*expf(-(t-PP[i])*.5f),t);if(o_>=0)shake(9*expf(-o_*.22f),t);else if(t>16)SHX+=.7f*jit;break;}
  case s_K:{SKY=2;grown(1);Lv[0].on=0;G.bump=mix(1.9f,1.5f,u);G.hole=.80f;G.cut=.6f;G.cy=.5f;G.cL=13.2f;G.cR=3.0f;F in=ez(sg(t,1,9)),ou=ei(sg(t,28,37));Sy.on=1;Sy.t=v(0,mix(16,-6.2f,in)+19*ou,0);Sy.pl=-3.0f*sg(t,9,27);F b=-12.6f,tp=1.6f;G.wat=t<8?-99:mix(b,tp,ez(sg(t,8,24)))-11*ei(sg(t,27,38));stage(21,.0f,-3.0f);if(t>8&&t<27)SHX=.5f*jit;break;}
  case s_L:{SKY=1;TOD=t*.155f;grown(1);Lv[0].on=0;F h=ez(sg(t,2,31));G.bump=1.5f*(1-h);G.hole=.75f*(1-.5f*h);G.cy=.5f-1.6f*h;G.cL=13.2f-1.6f*h;G.cR=3.0f;G.lev=mix(-13.4f,2.2f,h);G.infl=1-ez(sg(t,8,42));G.mat=ez(sg(t,26,45));G.scar=sg(t,28,34);F nt=.4f;KEY=mix(.72f,.60f,nt);stage(21,0,-3.0f);break;}
  case s_M:{armset(t);SKY=3;Ar.on=1;F b=ez(sg(t,44,58));Ar.scar=1-b;Ar.bump=b*(1+.05f*sinf((t-60)*.30f));Ar.hole=b;Ar.red=b;Ar.tail=b>.6f?(.15f+.95f*(.55f+.45f*sinf((t-60)*.30f+1.2f)))*sg(b,.6f,1):0;Ar.look=.8f*sinf((t-60)*.21f+.5f);Ar.look*=ss(.65f,1,b);if(b>.5f)SKY=4;
    F la=eo(sg(t,19,34)),aw=ei(sg(t,42,53));Mq.on=t>18&&t<53;Mq.s=.80f;Mq.Y=AN;Mq.X=nrm(add(AX,mul(AY,.35f)));Mq.X=nrm(sub(Mq.X,mul(AN,dot(Mq.X,AN))));Mq.Z=crs(Mq.X,Mq.Y);Mq.fl=la<1||aw>0?1:0;Mq.lift=(1-la)+aw;Mq.o=add(add(AP,mul(AN,.0f)),add(mul(v(14,12,8),1-la),mul(v(15,13,12),aw)));Mq.ab=.1f+.8f*ez(sg(t,34,43));
    cam(v(5,-7,56),v(.6f,3.0f,2),mix(24,21.5f,ez(sg(t,6,58))),0);Ar.nod=.5f*sinf((t-60)*.17f);break;}
  }}
static void blob(F x,F y,F r,int R_,int G_,int B_,int lite){for(int o=1;o>=0;o--)for(int w=0;w<8;w++){F a=w*.785f,R=r+o*1.4f;tri2(x,y,x+cosf(a)*R,y+sinf(a)*R,x+cosf(a+.785f)*R,y+sinf(a+.785f)*R,o?R_*.3f:R_,o?G_*.2f:G_,o?B_*.3f:B_,1);}if(r>2.6f&&lite)tri2(x-r*.5f,y-r*.6f,x,y-r*.7f,x-r*.5f,y-r*.1f,255,235,220,1);}
static void spray(F k,V o0,int n,F sc,F life,F dx,F dy,int R_,int G_,int B_){F x,y;for(int i=0;i<n;i++){F b=hs(i,81)*4,e=k-b;if(e<0||e>life)continue;V vl=v(((hs(i,85)-.5f)*2.2f+dx)*sc,((hs(i,86)-.5f)*2.0f+dy)*sc,(.1f+.7f*hs(i,87))*sc);F q=(1-powf(.88f,e))/.12f;V p=add(o0,mul(vl,q));p.y-=.006f*e*e*sc;if(!proj(p,&x,&y))continue;F r=(2.0f+6.f*powf(hs(i,88),2))*(1-sg(e,life*.6f,life))*mn(1.5f,sc+.4f);if(r>1)blob(x,y,r,R_,G_,B_,1);}}
static void rays(F x,F y,F r0,F r1,int n,F ph){for(int k=0;k<n;k++){F a=ph+k*6.2832f/n,w=.06f;tri2(x+cosf(a-w)*r1,y+sinf(a-w)*r1,x+cosf(a+w)*r1,y+sinf(a+w)*r1,x+cosf(a)*r0,y+sinf(a)*r0,255,240,170,1);}}
static void post(F f){F t=lt,x,y;
  if(sh==s_C&&t<34)for(int k=0;k<5;k++){F u=fmodf(t*.045f+k*.23f,1);if(proj(v(.6f+k*1.45f,.4f+u*2.6f,1),&x,&y)){F a=sinf(u*3.1416f)*1.2f;for(int q=0;q<3;q++)chev(x+4*sinf(t*.3f+k+q),y,-1.5708f,8,q?0:a);}}
  if(sh==s_E&&t>4&&t<34)for(int i=0;i<3;i++)spray(fmodf(t+i*5,15),v(0,-2.4f-.04f*t,.5f),4,.22f,14,0,.4f,226,92,92);
  if(sh==s_F){int i=0;while(i<7&&f>=GR[i+1])i++;F k=f-GR[i];if(k<12)spray(k,v(0,Lv[0].o.y-Lv[0].L,.8f),5+i,.30f+.05f*i,12,0,-.2f,214,40,52);}
  if(sh==s_I&&t>12&&t<24)spray(t-12,v(.2f,G.bump-.2f,.6f),10,.35f,14,.2f,.8f,206,30,44);
  if(sh==s_J){static const int PP[4]={24,34,43,50};for(int i=0;i<4;i++){F k=t-PP[i];if(k>=0&&k<10){spray(k,v(0,2.6f,1.6f),12,.5f,10,0,.8f,206,30,44);}if(k>=0&&k<3&&proj(v((i&1)?3.2f:-3.2f,-3.5f+2*i,2.5f),&x,&y))star2(x,y,30*(1-k/4));}
    F o_=f-F_OUT;if(o_>=0){spray(o_,v(0,2.5f,1.5f),70,1.25f,26,0,1.1f,206,30,44);spray(o_,v(0,2.5f,1.5f),26,1.0f,24,.1f,.9f,240,214,130);if(o_<4&&proj(v(0,3,2),&x,&y))star2(x,y,110*(1-o_/5)+10);if(o_<2)impact(0);else if(o_<4)impact(1);if(o_>12)for(int i=0;i<2;i++)spray(fmodf(o_+i*9,18),v(Lv[0].o.x,Lv[0].o.y-Lv[0].L-.6f,1),3,.25f,18,0,-1.2f,206,30,44);}}
  if(sh==s_K&&t>8&&t<30)for(int i=0;i<3;i++)spray(fmodf(t+i*6,18),v(.0f,G.bump+.1f,.8f),5,.55f,18,0,1.2f,150,214,246);
  if(sh==s_L&&t>=40)if(proj(v(0,.6f,1),&x,&y))star2(x,y-6,36*sinf(cl((t-40)/8,0,1)*3.1416f));
}
static void one(F f){setup(f);draw();post(f);}
static u8 o2[H][W][3],g2[H][W];
static const int WP_[2][4]={{34,46,s_A,s_B},{714,727,s_L,s_M}}; // circle that opens from one shot into the next
static void frame(F f){for(int k=0;k<2;k++)if(f>=WP_[k][0]&&f<WP_[k][1]){F u=(f-WP_[k][0]+.6f)/(WP_[k][1]-WP_[k][0]);FS=WP_[k][2];one(f);memcpy(o2,out,sizeof out);memcpy(g2,gl,sizeof gl);FS=WP_[k][3];one(f);FS=-1;F cx=k?180:182,cy=k?250:296,R=12+440*u*u;for(int j=0;j<H;j++)for(int i=0;i<W;i++){F e=hypotf(i-cx,j-cy)-R;if(e>5){memcpy(out[j][i],o2[j][i],3);gl[j][i]=g2[j][i];}else if(e>0){out[j][i][0]=255;out[j][i][1]=e>3.4f?120:244;out[j][i][2]=e>3.4f?90:214;gl[j][i]=60;}}return;}
  one(f);}
// output frame -> story time: the mosquito part and the growing part run a little faster
static const F WA[][2]={{0,0},{48,48},{130,150},{242,262},{346,382},{744,780}};
#define NOUT 744
static F src(F o){int i=0;while(i<4&&o>=WA[i+1][0])i++;return WA[i][1]+(o-WA[i][0])*(WA[i+1][1]-WA[i][1])/(WA[i+1][0]-WA[i][0]);}
int main(int c,char**a){for(int m=1;m<NM;m++)for(int k=0;k<7;k++){unsigned x;sscanf(HX[m][k],"%x",&x);PAL[m][k][0]=x>>16;PAL[m][k][1]=x>>8;PAL[m][k][2]=x;}
  static F L[4000];int n=0;if(c>3){char*s=strtok(a[3],",");while(s){L[n++]=atof(s);s=strtok(0,",");}}else for(n=0;n<NOUT;n++)L[n]=src(n);
  size_t fb=W*H*3,gb=W*H;u8*B=mmap(0,n*(fb+gb),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);volatile int*ix=mmap(0,4096,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);
  int J=sysconf(_SC_NPROCESSORS_ONLN);for(int j=0;j<J;j++)if(!fork()){int i;while((i=__sync_fetch_and_add(ix,1))<n){frame(L[i]);memcpy(B+i*fb,out,fb);memcpy(B+n*fb+i*gb,gl,gb);}_exit(0);}while(wait(0)>0);
  FILE*o=fopen(a[1],"wb");fwrite(B,1,n*fb,o);fclose(o);if(c>2){o=fopen(a[2],"wb");fwrite(B+n*fb,1,n*gb,o);fclose(o);}return 0;}
