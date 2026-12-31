// ================================================================ the stage: a block of skin cut open at z=0. skin top y=0, fat, muscle. one unit = one millimetre
#define L_EP .62f
#define L_DE 3.3f
#define L_FA 15.4f
static struct{F bump,bw,hole,cR,cL,cy,lev,mat,infl,wat,jel,jx,cut,scar,dent,dx,ooz;}G;
static F vorF1,vorF2;static int vorI;
static void vor(F x,F y,F s){x/=s;y/=s;int X=floorf(x),Y=floorf(y);vorF1=vorF2=9;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){F a=X+i+.5f+.76f*(hs(X+i,Y+j+77)-.5f)-x,b=Y+j+.5f+.76f*(hs(X+i+31,Y+j+7)-.5f)-y,d=sqrtf(a*a+b*b);if(d<vorF1){vorF2=vorF1;vorF1=d;vorI=(X+i)*57+(Y+j)*131;}else if(d<vorF2)vorF2=d;}}
I_ F ss(F a,F b,F x){return ez(sg(x,a,b));}
static F dome(F x,F z){F r2=(x*x+z*z*.8f)/(G.bw*G.bw);F D=G.bump*expf(-r2*sqrtf(r2+.02f)*1.1f);if(G.dent>0){F a=x-G.dx;D-=G.dent*expf(-(a*a+z*z)/7.f);}return D;}
static F warp(V*p){{F c=mx(0,-p->z-10);p->y+=c*c*.020f;}F D=dome(p->x,p->z)*expf(mn(0,p->y)/8.f);p->y-=D;return D;}
// the pocket and its air hole
static F cavd(V p){if(G.cR<=0)return 1e9;F yc=G.cy-.57f*G.cL;V eq=v(p.x+.18f*G.cR*sinf(p.y*.55f+.6f),p.y-yc,p.z),er=v(G.cR,.45f*G.cL,G.cR*.96f);F e0=len(v(eq.x/er.x,eq.y/er.y,eq.z/er.z)),e=e0<.55f?(e0-1)*er.x:ellip(eq,er);F c=rcone(p,v(0,G.cy,0),v(0,yc+.16f*G.cL,0),G.hole*.9f,G.cR*.60f);return smin(e,c,G.cR*.5f);}
static F chan(V p){if(G.hole<=0)return 1e9;F y=p.y>G.cy?mx(0,p.y-(G.bump+2)):p.y-G.cy;F r=G.hole*(1+.10f*sinf(p.y*2.1f));F X=p.x,k=1;if(G.cut>0){k=mx(1,1+1.1f*G.cut*ss(-3,G.bump,p.y));X/=k;}return sqrtf(X*X+p.z*p.z+y*y)-r;}
static F hrad(F y){F yc=G.cy-.57f*G.cL,h=0;if(G.cR>0){F w=(y-yc)/(.45f*G.cL);h=w*w<1?G.cR*sqrtf(1-w*w):0;if(y>yc)h=mx(h,mix(G.cR*.6f,G.hole,sg(y,yc,G.cy)));}else if(y>G.cy)h=G.hole;return h*(1-G.mat);}
static F relief(F x,F d,F z,int*m,F*ds,F*sp){F r=0;int M;F s=0,g=.25f;F w=.25f*sinf(x*.5f)+.15f*sinf(x*1.3f+2);F de=L_DE+w,fa=L_FA+.45f*sinf(x*.33f+1);
  if(d<L_EP+.12f*sinf(x*3.1f)){M=SKCUT;r=.10f;s=d<.16f?-.12f:d<.34f?.05f:-.02f;}
  else if(d<de){M=DERM;r=.12f*sinf(x*2.1f+sinf(d*5+x)*1.4f)*.5f+.05f;F f=sinf(d*8+1.6f*sinf(x*1.1f)+.8f*sinf(x*2.7f));s=.055f*f;}
  else if(d<fa){M=FAT;F X=x+.35f*sinf(d*1.3f),Y=d+z*.4f+.35f*sinf(x*1.3f);vor(X,Y,2.35f);F e=vorF2-vorF1,u=cl(1-vorF1*vorF1*1.75f,0,1);int id=vorI;r=.50f*sqrtf(u)*ez(cl(e*2.6f,0,1))-.06f;s=.03f+(hs(id,3)-.5f)*.10f;g=.8f;if(e<.05f){M=FASC;s=-.02f;}else{vor(X+hs(id,5)*3,Y,.62f);F b=cl(1-vorF1*vorF1*2.2f,0,1);r+=.055f*b;s+=.06f*b-.03f;}}
  else if(d<fa+.5f){M=FASC;r=.10f;s=.06f*sinf(x*3);}
  else{M=MUS;F y=d-fa-.5f+.45f*sinf(x*.16f+.6f)+.12f*sinf(x*.7f+d);F b=y/2.3f,fb=b-floorf(b);int bi=(int)floorf(b);F e=mn(fb,1-fb);F fi=y*4.2f+.5f*sinf(x*.35f+bi*2)+.25f*sinf(x*1.1f+bi);r=.62f*sqrtf(cl(e*3.2f,0,1))-.15f+.055f*sinf(fi*3.1416f);s=.05f*sinf(fi*3.1416f)+(hs(bi,9)-.5f)*.10f;g=.55f;F st=sinf(x*2.6f+bi*1.7f+.5f*sinf(y*3));s+=st>.80f?-.05f:0;if(e<.055f){M=FASC;s=-.10f;g=.3f;}}
  if(m){*m=M;*ds=s;*sp=g;}return r;}
enum{P_T=1,P_WALL,P_VEIN,P_ART,P_NERV,P_HAIR,P_CAP,P_SEB,P_CAPV};
static V part(V q){F h=hrad(q.y);if(h>0){F a=fabsf(q.x),s=q.x<0?-1:1;if(a<h*.97f)return q;q.x-=s*h*expf(-mx(0,a-h)/(h*1.25f+.3f));}return q;}
static const F HX_[5]={-10.2f,-5.6f,4.4f,8.9f,13.0f};
static F larc(V p); // room the maggot needs
static F tissue(V p,int*k){V q=p;warp(&q);F top=q.y*.86f;V q0=q;q=part(q);F d=mx(0,-q.y);F bd,r=.62f;*k=P_T;
  if(p.z<1.5f&&top<1.5f){r=relief(q.x,d,0,0,0,0);if(G.lev>-90&&G.mat<.97f&&p.y<G.lev+.4f){F c=cavd(p);if(c<.3f)r=mix(.10f+.13f*vn(mul(p,1.5f))+.07f*vn(mul(p,3.4f)),r,mx(ss(.55f,1,G.mat),ss(-.1f,.3f,c)));}}bd=p.z<1.5f?smax(top,p.z-r,.25f):mx(top,p.z-r);if(bd>2.2f){if(q.y<0)return bd;F u=mx((q.y-5.3f)*.86f,p.z-.5f);if(u>.6f)return u;}
  {F z=p.z-.12f,zv=p.z-.42f;
    #define V_(c,id) {F u_=(c);if(u_<bd){bd=u_;*k=id;}}
    if(q.y>-5&&q.y<-.4f){F a=q.y+2.62f-.20f*sinf(q.x*1.05f);V_((sqrtf(a*a+z*z)-.17f)*.85f,P_CAP)F b=q.y+3.05f-.22f*sinf(q.x*.85f+1.4f);V_((sqrtf(b*b+z*z)-.22f)*.85f,P_CAPV)
      F c=q.x/1.65f,cf=floorf(c+.5f),X=q.x-cf*1.65f-.16f*sinf(q.y*3+cf);F ht=-1.05f-.35f*hs((int)cf,41);F y=q.y>ht?q.y-ht:q.y<-2.7f?q.y+2.7f:0;V_((sqrtf(X*X+z*z+y*y)-.085f)*.8f,((int)cf&1)?P_CAP:P_CAPV)}
    if(q.y<-2.2f){F y=q.y<-2.6f?0:q.y+2.6f;F t=sg(q.y,-15,-3);F a=q.x-7.0f-.55f*sinf(q.y*.42f+1);V_((sqrtf(a*a+zv*zv+y*y)-mix(.52f,.22f,t))*.82f,P_ART)F b=q.x-8.35f-.5f*sinf(q.y*.38f+.4f);V_((sqrtf(b*b+zv*zv+y*y)-mix(.70f,.28f,t))*.82f,P_VEIN)
      for(int s=0;s<3;s++){F A=q.y*1.3f+s*2.094f;F dx=q.x+7.6f+.5f*sinf(q.y*.35f)-.25f*cosf(A),dz=zv-.24f*sinf(A);V_((sqrtf(dx*dx+dz*dz+y*y)-.27f)*.75f,P_NERV)}
      static const F B[7][6]={{7.0f,-6.2f,4.2f,-5.1f,.26f,0},{8.3f,-8.8f,11.6f,-7.4f,.27f,1},{7.0f,-10.6f,4.6f,-12.1f,.25f,0},{-4.6f,-4.6f,-2.9f,-6.6f,.18f,1},{-10.4f,-6.1f,-12.6f,-8.6f,.22f,0},{-7.6f,-11.6f,-4.6f,-13.4f,.20f,1},{8.3f,-12.6f,11.2f,-14.2f,.26f,1}};V w=v(q.x+.22f*sinf(q.y*2.1f),q.y+.22f*sinf(q.x*1.9f),zv);for(int b=0;b<7;b++){V A=v(B[b][0],B[b][1],0),C=v(B[b][2],B[b][3],0),M=add(mul(A,.45f),mul(C,.55f)),D=add(M,v((C.y-A.y)*.55f,(A.x-C.x)*.30f,0));V_(mn(seg3(w,A,C,B[b][4],.09f),seg3(w,M,D,B[b][4]*.6f,.06f))*.8f,B[b][5]>0?P_CAPV:P_CAP)}}
  }
  for(int b=0;b<5;b++){F x=HX_[b];if(fabsf(q.x-x)>4)continue;V P=v(q.x-x,q.y,p.z-.05f);V a=v(-.55f,-3.0f,0),c1=v(0,.1f,0),c2=v(.7f,1.7f+.7f*hs(b,3),-.25f),c3=v(1.7f,3.0f+.8f*hs(b,4),-.65f);V_(mn(mn(seg3(P,a,c1,.19f,.16f),seg3(P,c1,c2,.16f,.11f)),seg3(P,c2,c3,.11f,.07f))*.8f,P_HAIR)V_(ellip(sub(P,a),v(.38f,.5f,.36f))*.9f,P_HAIR)F g=1e9;for(int i=0;i<4;i++){V o=v(.62f+.34f*(i&1),-1.35f-.42f*i,.02f);g=smin(g,len(sub(P,o))-.33f,.18f);}V_(g*.9f,P_SEB)}
  // holes
  {F h=mn(cavd(p),chan(p));if(G.lev>-90)h=mx(h,(G.lev-p.y+.30f*vn(v(p.x*1.1f,p.z*1.1f,2)))*.85f);h=mn(h,larc(p));if(h<3){F c=smax(bd,-h,.14f);if(c>bd+.02f&&-h>bd-.10f)*k=P_WALL;bd=c;}}
  for(int b=0;b<13;b++){F x=-15.f+b*2.6f+1.4f*hs(b,15),zz=-1.6f-9*hs(b,16);if(fabsf(q0.x-x)>4||q0.y<-.8f||(fabsf(x)<2.2f&&zz>-4.5f))continue;V P=v(q0.x-x,q0.y,p.z-zz);V_(mn(seg3(P,v(0,-.4f,0),v(.45f,1.5f,0),.15f,.11f),seg3(P,v(.45f,1.5f,0),v(1.3f+.5f*hs(b,17),2.7f+.8f*hs(b,18),-.4f),.11f,.07f))*.8f,P_HAIR)}
  return bd;}
static void tmat(V p,int k,V n,Hit*h){V q=p;warp(&q);V o=q;q=part(q);F d=mx(0,-q.y);h->id=10+k;h->rough=.4f;F cv=mn(cavd(p),chan(p));
  if(k==P_T||k==P_WALL){if(d<.16f&&n.y>.35f&&k==P_T){h->m=SKIN;h->sp=.14f;h->rough=.8f;h->ds=.035f*vn(mul(o,2.2f))+.02f;F e=fabsf(sinf(o.x*2.1f+1.2f*sinf(p.z*1.4f)))*fabsf(sinf(p.z*2.4f+1.1f*sinf(o.x*1.2f)));if(e<.05f)h->ds-=.08f;F R=sqrtf(p.x*p.x+p.z*p.z);if(G.infl>0){F N=1.2f*vn(mul(o,.7f));if(R<G.infl*6.2f+N){h->m=INFL;h->ds+=.02f;h->sp=.4f;}if(R<G.infl*1.9f+.5f*N){h->ds-=.08f;}}if(G.scar>0&&fabsf(p.x+.25f*sinf(p.z*1.3f))<.30f&&fabsf(p.z)<2.6f){h->m=NEWS;h->ds=.10f;}}
    else if(k==P_WALL){h->m=CAVW;h->sp=.75f;h->rough=.18f;h->ds=.08f+.07f*vn(mul(p,1.7f));if(vn(mul(p,3.1f))>.42f)h->ds+=.12f;h->id=60;if(q.y>-L_EP-.2f){h->m=SKCUT;h->ds=-.05f;}else if(G.lev>-90&&fabsf(p.y-G.lev)<.8f){h->m=GRAN;h->ds=.08f+.06f*vn(mul(p,2.4f));}else if(p.z>-.22f&&cv<.35f&&G.cR>0){h->m=MEMB;h->ds=.10f;h->id=61;}}
    else{relief(q.x,d,0,&h->m,&h->ds,&h->sp);h->rough=.35f;
      if(G.lev>-90&&cavd(p)<.05f&&p.y<G.lev+.3f){F N=.5f+.5f*vn(mul(p,.55f))+.15f*vn(mul(p,2));if(N>G.mat*1.35f-.12f){h->m=GRAN;h->ds=.03f+.05f*vn(mul(p,2.6f));h->sp=.35f;F a=fabsf(sinf(p.x*1.5f+.9f*sinf(p.y*1.1f)));if(a<.09f){h->m=NCAP;h->ds=.02f;}else if(vn(mul(p,3.3f))>.38f)h->ds-=.10f;}}
      else if(G.cR>0&&G.mat<.95f){F c=cv+.10f*vn(mul(p,1.8f));F w=.34f*mn(1,G.cR*.6f);if(c<w){h->m=MEMB;h->ds=.10f;h->sp=.5f;}else if(cavd(p)+.10f*vn(mul(p,1.8f))<w+.42f*mn(1,G.cR*.5f)&&G.infl>.05f){h->m=NCAP;h->ds=-.10f+.10f*vn(mul(p,2.6f));h->sp=.4f;}else if(c<w+2.2f*G.infl&&d>L_EP&&h->m==DERM){h->m=INFL;h->ds-=.02f;}}}
    h->id=k==P_WALL?h->id:10+(h->m==FASC?(d<L_FA-.1f?FAT:MUS):h->m);if(h->m==MEMB)h->id=61;}
  else if(k==P_VEIN||k==P_CAPV){h->m=VEIN;h->sp=.8f;h->rough=.15f;h->ds=.03f;}
  else if(k==P_ART||k==P_CAP){h->m=NCAP;h->sp=.8f;h->rough=.15f;h->ds=.02f+.05f*sinf((q.y+q.x)*1.9f+T*.35f);}
  else if(k==P_NERV){h->m=NERV;h->sp=.8f;h->rough=.2f;h->ds=.05f;}
  else if(k==P_SEB){h->m=PUS;h->sp=.6f;h->ds=.05f;}
  else{h->m=HAIR;h->sp=.6f;h->ds=.02f;h->rough=.3f;}}
// ================================================================ the maggot. tail end at o, body runs "down" (turned by a), L long, R thick
typedef struct{int on;V o;F L,R,a,A,ph,kk,hk,tb,tx,sp,neck,sq,red;}Lar;static Lar Lv[3];
#define NR 11
static V lloc(const Lar*l,V p){V q=sub(p,l->o);rot(&q.x,&q.y,-l->a);return v(q.x,-q.y,q.z);}
I_ F lben(const Lar*l,F u){return l->A*l->R*sinf(l->kk*u*6.2832f+l->ph)*(.12f+.88f*ss(.02f,.55f,u))+l->tx*l->R*(1-ss(0,.30f,u));}
I_ F lbz(const Lar*l,F u){return .35f*l->A*l->R*cosf(l->kk*u*5.f+l->ph*1.3f)*ss(.05f,.6f,u)+l->tb*l->R*(1-ss(0,.26f,u));}
static F lprof(const Lar*l,F u){F n=.18f+l->neck;F a=ss(n*.35f,n*.35f+.42f,u),b=ss(.76f,1.03f,u);return mix(.36f,1,a)*(1-.50f*b);}
static F lbody(const Lar*l,V q,F grow){F u=q.y/l->L,uc=cl(u,0,1);F dx=q.x-lben(l,uc),dz=q.z-lbz(l,uc),dy=(u-uc)*l->L;F r=l->R*lprof(l,uc);F x=uc*NR,f=x-floorf(x),g=mn(f,1-f)/.15f;r*=1+.05f*sinf(3.1416f*f)-.10f*expf(-g*g)*(uc>.03f&&uc<.98f);if(l->sq>0)r*=1+l->sq*.16f*sinf(uc*14-l->ph*2.2f);return (sqrtf(dx*dx+dz*dz+dy*dy)-r-grow)*.74f;}
static F larc(V p){F D=1e9;for(int i=0;i<3;i++){const Lar*l=&Lv[i];if(!l->on)continue;V q=lloc(l,p);F b=mx(fabsf(q.y-l->L*.5f)-l->L*.5f,sqrtf(q.x*q.x+q.z*q.z))-l->R*2.2f-1;if(b>2.5f){D=mn(D,b);continue;}D=mn(D,lbody(l,q,.10f*l->R+.05f));}return D;}
enum{L_B=0,L_SP,L_HK,L_SPI};
static F lard(const Lar*l,V p,int*w){V q=lloc(l,p);*w=0;F b=mx(fabsf(q.y-l->L*.5f)-l->L*.5f,sqrtf(q.x*q.x+q.z*q.z))-l->R*2.3f-.6f;if(b>1.5f)return b;F D=lbody(l,q,0);if(D>l->R*.9f)return D-l->R*.35f;
  F u=q.y/l->L;
  if(l->sp>0&&u>.20f&&u<.90f){F x=u*NR;int i=floorf(x);if(i>=3&&i<=8){F as=(i+.50f)/NR;F cx=lben(l,as),cz=lbz(l,as),r=l->R*lprof(l,as)*1.02f;F dx=q.x-cx,dz=q.z-cz,rh=sqrtf(dx*dx+dz*dz),ph=atan2f(dz,dx);int N=15;F c=ph*N/6.2832f+(i&1)*.5f;F fc=c-floorf(c+.5f);F tg=rh*fc*6.2832f/N;F hgt=l->R*.27f*l->sp*(i==3||i==8?.7f:1);F al=q.y-as*l->L;F s=rcone(v(rh-r,al,tg),v(-.05f*l->R,.10f*l->R,0),v(hgt,-hgt*.95f,0),l->R*.105f,l->R*.012f)*.85f;if(s<D){D=s;*w=L_SP;}}}
  {F e=lben(l,1),ez_=lbz(l,1);for(int s=-1;s<=1;s+=2){F o=.20f+.12f*l->hk;V a=v(e+s*l->R*.17f,l->L+l->R*.18f,ez_+.12f*l->R),b_=v(e+s*l->R*(o+.10f),l->L+l->R*.52f,ez_+.16f*l->R),c=v(e+s*l->R*(o-.12f),l->L+l->R*.80f,ez_+.16f*l->R);F k=mn(seg3(q,a,b_,l->R*.10f,l->R*.08f),seg3(q,b_,c,l->R*.08f,l->R*.02f))*.9f;if(k<D){D=k;*w=L_HK;}}}
  {F e=lben(l,0),ez_=lbz(l,0);for(int s=-1;s<=1;s+=2){V a=v(e+s*l->R*.150f,-l->R*.20f,ez_+.215f*l->R);F k=len(sub(q,a))-l->R*.135f;if(k<D){D=k;*w=L_SPI;}}}
  return D;}
static void larm(const Lar*l,V p,int w,V n,Hit*h){V q=lloc(l,p);h->id=300+w;F u=cl(q.y/l->L,0,1);
  if(w==L_SP||w==L_HK){h->m=SPN;h->sp=.9f;h->rough=.15f;h->ds=.05f;return;}
  if(w==L_SPI){F e=lben(l,0),ez_=lbz(l,0);F s=q.x>e?1:-1;V a=v(e+s*l->R*.150f,-l->R*.20f,ez_+.215f*l->R);V m=mul(sub(q,a),1/(l->R*.135f));h->m=SPI;h->sp=1;h->rough=.08f;h->ds=.10f;F r=sqrtf(m.x*m.x+(m.y+.35f)*(m.y+.35f));if(r<.30f||(fabsf(m.x*.8f+s*m.y*.4f)<.11f&&r<.8f)){h->m=PUP;h->ds=0;h->id=310;}else if(r>.80f){h->m=SPN;h->ds=.05f;h->id=311;}return;}
  h->m=LARV;h->sp=.65f;h->rough=.22f;h->ds=.03f+.03f*vn(mul(q,1.2f/l->R*1.4f));F x=u*NR,f=x-floorf(x),g=mn(f,1-f);if(g<.10f&&u>.03f&&u<.97f){h->m=LARD;h->ds=-.04f;}if(l->sp>0){int i=floorf(x);if(i>=3&&i<=8&&f>.36f&&f<.66f){h->m=LARD;h->ds+=.02f;}}
  F lat=(q.x-lben(l,u))/l->R;if(fabsf(lat-.10f*sinf(u*22))<.10f&&u>.32f&&u<.93f&&n.z>.3f&&h->m==LARV){h->m=LARD;h->ds=-.05f;}if(l->red>0&&h->m==LARV&&u<l->red)h->m=LIPC;}
// ================================================================ mosquito. own axes: mouth touches the skin at (0,0,0), body goes +x
static struct{int on;V o,X,Y,Z;F s,ins,ab,fl,lift,hat;}Mq;
enum{Q_T=0,Q_H,Q_EY,Q_AB,Q_W,Q_LG,Q_PR,Q_EG,Q_EGO};static int QI;
static V ml(V p){V q=sub(p,Mq.o);F k=1/Mq.s;return v(dot(q,Mq.X)*k,dot(q,Mq.Y)*k,dot(q,Mq.Z)*k);}
static V mw_(V q){return add(Mq.o,mul(add(add(mul(Mq.X,q.x),mul(Mq.Y,q.y)),mul(Mq.Z,q.z)),Mq.s));}
static V eggp(int i){int r=i%3,c=i/3;F x=4.35f+c*.40f+.2f*(r&1);return v(x,2.52f-.17f*(x-4)-(.46f+.20f*Mq.ab)*cosf((r-1)*.55f)+.02f,.46f*(r-1)*1.0f+.26f);}
static F mosq(V p,int*w){V q=ml(p);*w=0;F b=len(sub(q,v(3.2f,2.6f,0)))-6.6f;if(b>1.5f)return b*Mq.s;q.y-=0;F y0=-.35f*Mq.ins;V Q=v(q.x,q.y-y0,q.z);F D=ellip(sub(Q,v(2.55f,3.35f,0)),v(1.05f,.92f,.80f));
  #define M_(c,i) {F u_=(c);if(u_<D){D=u_;*w=i;}}
  M_(len(sub(Q,v(1.05f,2.72f,0)))-.50f,Q_H)M_(ellip(sub(v(Q.x,Q.y,fabsf(Q.z)),v(.90f,2.80f,.30f)),v(.36f,.40f,.32f)),Q_EY)
  {F f=.30f*Mq.ab;V a=v(3.35f,3.0f,0),c=v(4.9f,2.62f,0),e=v(6.9f,2.05f,0);F s=mn(rcone(Q,a,c,.44f+.35f*f,.56f+f),rcone(Q,c,e,.56f+f,.26f+.5f*f));F u=(Q.x-3.3f)/3.6f*7;s+=.05f*fabsf(sinf(u*3.1416f*.5f*2));M_(s*.9f,Q_AB)}
  for(int s=-1;s<=1;s+=2){V w_=sub(Q,v(2.7f,4.05f,s*.35f));F a=.30f+Mq.fl*(.7f+.6f*sinf(T*2.6f));rot(&w_.x,&w_.y,-.16f);rot(&w_.z,&w_.y,s*a);F t=ellip(sub(w_,v(2.5f,.10f,s*.55f)),v(2.7f,.085f,.72f));M_(t*.8f,Q_W)}
  {V z=v(Q.x,Q.y,fabsf(Q.z));static const F LG[3][9]={{2.1f,2.9f,.5f,.9f,3.9f,1.7f,-.3f,0,2.2f},{2.6f,2.8f,.5f,2.9f,4.3f,2.1f,2.2f,0,2.9f},{3.0f,2.8f,.5f,5.1f,4.9f,1.6f,6.0f,0,2.2f}};for(int i=0;i<3;i++){V a=v(LG[i][0],LG[i][1],LG[i][2]),k=v(LG[i][3],LG[i][4]-y0*.5f,LG[i][5]),f=v(LG[i][6],-y0+(Mq.lift>0?-1.6f*Mq.lift:0)+.06f,LG[i][8]);V m=add(mul(k,.45f),mul(f,.55f));M_(mn(seg3(z,a,k,.12f,.085f),mn(seg3(z,k,m,.085f,.06f),seg3(z,m,f,.06f,.045f)))*.85f,Q_LG)}
    M_(seg3(z,v(.75f,2.75f,.15f),v(-.75f,3.45f,.7f),.06f,.02f)*.85f,Q_LG)}
  M_(seg3(Q,v(.70f,2.45f,0),v(.02f,-y0+.05f,.12f),.10f,.07f)*.9f,Q_PR)if(Mq.ins>0){V t=v(-.10f,-2.72f*Mq.ins,.24f);M_(seg3(q,v(.02f,.05f,.14f),t,.055f,.035f)*.9f,Q_PR)}
  if(Q.y<2.9f&&Q.x>3.6f){for(int i=0;i<15;i++){V a=eggp(i);if(len(sub(Q,a))>D+1.f)continue;int o=i==7&&Mq.hat>0;V e=add(a,v(.10f,-.62f,.16f));F c=rcone(Q,a,e,.10f,.165f)*.9f;QI=i;M_(c,o?Q_EGO:Q_EG)}}
  return D*Mq.s*.92f;}
static void mosm(V p,int w,V n,Hit*h){V q=ml(p);h->id=400+w;h->sp=.5f;h->rough=.3f;switch(w){
  case Q_T:h->m=MSQ;h->ds=.05f+.06f*sinf(q.x*9)*(fabsf(q.z)<.6f);break;case Q_H:h->m=MSQ;h->ds=.02f;break;case Q_EY:h->m=IRIS;h->sp=1;h->rough=.05f;h->ds=-.18f+.05f*sinf(q.y*26)*sinf(q.x*26);break;
  case Q_AB:{F u=(q.x-3.3f)/3.6f*7,f=u-floorf(u);h->m=f<.26f?EYW:MSQ;h->ds=f<.26f?-.12f:.06f;if(Mq.ab>.05f&&f>=.26f&&q.y<2.95f-.12f*(q.x-4)+.45f*Mq.ab){h->m=BLD;h->ds=.02f;h->sp=.9f;}break;}
  case Q_W:{h->m=WNG;h->sp=.9f;h->rough=.1f;h->ds=.02f;F a=fabsf(sinf(q.x*2.1f+q.y*1.4f)),b=fabsf(sinf(q.z*5.f+q.x*.7f));if(a<.10f||b<.10f)h->ds=-.20f;break;}
  case Q_LG:{h->m=MSL;F f=q.y*1.1f;h->ds=.10f;if(f-floorf(f)<.22f){h->m=EYW;h->ds=-.15f;}break;}case Q_PR:h->m=MSL;h->ds=.12f;h->sp=.9f;break;
  case Q_EG:h->m=EGG;h->ds=.05f;h->sp=.8f;h->id=420+(int)(hs((int)(q.x*7),(int)(q.z*7))*3);break;case Q_EGO:h->m=EGG;h->ds=.05f;h->id=424;break;}}
// ================================================================ tools
static struct{int on;V t;F an,op;}Tw;static struct{int on;V t;}Sc;static struct{int on;V t;F pl;}Sy;static struct{int on;V t;}Sb;static struct{int on;V t;}Fi;static struct{int on;F x,y0,y1,r;}Bb[6];
enum{O_TW=0,O_SC,O_SCH,O_CAN,O_HUB,O_GLA,O_PLG,O_COT,O_STK,O_FIN,O_JEL,O_WAT,O_BUB,O_OOZ};
static F tools(V p,int*w){F D=1e9;*w=0;
  #define T_(c,i) {F u_=(c);if(u_<D){D=u_;*w=i;}}
  if(Tw.on){V q=sub(p,Tw.t);rot(&q.x,&q.y,-Tw.an);for(int s=-1;s<=1;s+=2){F o=s*(Tw.op*.5f+.06f);V a=v(o,-.15f,.25f),b=v(o+s*.55f,6,.25f),c=v(s*1.55f,17,.25f),e=v(s*.9f,30,.25f);V z=v(q.x,q.y,(q.z-.25f)*.62f+.25f);T_(mn(rcone(z,a,b,.20f,.42f),mn(rcone(z,b,c,.42f,.62f),rcone(z,c,e,.62f,.7f)))*.88f,O_TW)}}
  if(Sc.on){V q=sub(p,Sc.t);rot(&q.x,&q.y,.20f);F hw=mn(1.15f,q.y*.36f);F e1=-q.x-.10f,e2=q.x-hw*1.55f;F bl=mx(mx(e1,e2*.9f),mx(q.y-9,-q.y));bl=smax(bl,fabsf(q.z-.35f)-mx(.02f,.16f*sg(q.x,-.1f,1.0f)),.04f);T_(bl*.8f,O_SC)F hd=smax(len(v((q.x-.75f)*.9f,0,q.z-.35f))-.80f,-(q.y-8.4f),.3f);T_(hd*.9f,O_SCH)}
  if(Sy.on){V q=sub(p,Sy.t);T_(seg3(q,v(0,.35f,.3f),v(0,8,.3f),.26f,.30f),O_CAN)T_(len(sub(q,v(0,.15f,.3f)))-.52f,O_CAN)F r=len(v(q.x,0,q.z-.3f));T_(smax(r-mix(.65f,1.05f,sg(q.y,8,10)),mx(7.6f-q.y,q.y-11.2f),.2f),O_HUB)F gl=smax(r-2.6f,mx(10.6f-q.y+.45f*mx(0,r-1),q.y-40),.5f);T_(gl,O_GLA)}
  if(Sb.on){V q=sub(p,Sb.t);T_((ellip(sub(q,v(0,.2f,.2f)),v(1.15f,1.55f,1.15f))+.10f*vn(mul(q,2.2f)))*.9f,O_COT)T_(seg3(q,v(-.6f,1.2f,.2f),v(-9,16,.2f),.26f,.28f),O_STK)}
  if(Fi.on){V q=sub(p,Fi.t);F f=smin(seg3(q,v(1.45f,.75f,.4f),v(5.6f,3.6f,.6f),1.42f,1.62f),seg3(q,v(5.6f,3.6f,.6f),v(14,12,1.4f),1.62f,2.0f),.5f);T_(f*.95f,O_FIN)}
  if(G.jel>0){V q=p;warp(&q);F s=1.0f;V c=v(q.x-G.jx,q.y-.10f-.16f*sinf(q.x*1.7f+1)*G.jel,q.z);F e=ellip(c,v(3.9f*G.jel,1.75f*mn(1,G.jel*1.3f),3.0f));e=smax(e*.8f,p.z-.45f,.5f);(void)s;T_(e,O_JEL)}
  if(G.wat>-90){F c=cavd(p)+.10f;F s=p.y-G.wat-.16f*sinf(p.x*1.4f+T*.5f)-.10f*sinf(p.x*2.7f-T*.7f+p.z);F e=smax(smax(c,s,.15f),p.z-.10f,.2f);T_(e*.85f,O_WAT)}
  for(int i=0;i<6;i++)if(Bb[i].on)T_(len(sub(p,v(Bb[i].x,Bb[i].y0,.5f)))-Bb[i].r,O_BUB)
  if(G.ooz>0){F y=dome(0,0);V a=v(.2f,y-.1f,.4f);F e=smin(len(sub(p,a))-.65f*G.ooz,seg3(p,v(.55f,y-.2f,.42f),v(1.1f+1.3f*G.ooz,dome(1.1f+1.3f*G.ooz,0)-.15f,.45f),.40f*G.ooz,.30f*G.ooz),.3f);T_(e,O_OOZ)}
  return D;}
static void toolm(V p,int w,V n,Hit*h){h->id=500+w;h->sp=.9f;h->rough=.12f;switch(w){
  case O_TW:{V q=sub(p,Tw.t);rot(&q.x,&q.y,-Tw.an);h->m=STL;h->ds=.02f;if(q.y<2.6f&&sinf(q.y*11)>.2f)h->ds=-.16f;if(q.y>9&&q.y<15&&sinf(q.y*4)>.3f)h->ds=-.10f;h->id=500+(q.x>0?20:0);break;}
  case O_SC:{V q=sub(p,Sc.t);rot(&q.x,&q.y,.20f);h->m=STL;h->ds=q.x<.22f?.30f:.04f;F a=(q.x+q.y*.8f)*.8f;if(a-floorf(a)<.22f)h->ds+=.10f;break;}case O_SCH:h->m=STL;h->ds=sinf(p.y*5)>.4f?-.18f:-.06f;break;
  case O_CAN:h->m=STL;h->ds=.02f;break;case O_HUB:h->m=GLS;h->ds=.0f;break;
  case O_GLA:{V q=sub(p,Sy.t);h->m=q.y<14.0f+Sy.pl?WAT:GLS;h->ds=.06f;if(fabsf(q.y-14.0f-Sy.pl)<.5f){h->m=SPN;h->ds=.1f;}F r=q.x;if(r>.2f&&r<1.5f&&fmodf(q.y+20,1.7f)<.24f){h->m=SPN;h->ds=.05f;}if(r<-1.4f&&r>-1.9f)h->ds+=.25f;break;}
  case O_COT:h->m=COT;h->sp=.05f;h->rough=.9f;h->ds=-.10f+.08f*vn(mul(p,3));break;case O_STK:h->m=WOOD;h->sp=.3f;h->ds=.12f;break;
  case O_FIN:{V q=sub(p,Fi.t);h->m=SKIN;h->sp=.2f;h->rough=.4f;h->ds=.04f;V d=nrm(v(4.15f,2.85f,.2f));F al=dot(sub(q,v(1.45f,.75f,.4f)),d);V up=v(-.55f,.80f,.28f);F u=dot(sub(q,v(1.45f,.75f,.4f)),up),s=q.z-.4f-al*.05f-.35f;if(u>.62f&&powf((al-.05f)/1.35f,4)+powf(s/1.0f,4)<1){h->m=NAIL;h->sp=.9f;h->rough=.1f;h->ds=al<-.75f?.22f:.05f;h->id=530;}if(fabsf(al-4.6f)<.14f||fabsf(al-5.1f)<.10f)h->ds-=.12f;break;}
  case O_JEL:h->m=JEL;h->sp=1;h->rough=.06f;h->ds=.02f+.05f*sinf(p.x*2.3f+p.y*3);h->e=.42f;break;
  case O_WAT:{h->m=WAT;h->sp=.9f;h->rough=.08f;h->ds=.05f+.10f*vn(v(p.x*1.2f,p.y*1.2f+T*.12f,T*.08f));h->e=.30f;if(vn(v(p.x*2.6f,p.y*2.6f-T*.25f,3))>.45f)h->ds+=.18f;if(p.y>G.wat-.25f)h->ds+=.2f;break;}
  case O_BUB:h->m=WNG;h->sp=1;h->rough=.03f;h->ds=.05f;h->e=.35f;break;case O_OOZ:h->m=BLD;h->sp=1;h->rough=.08f;h->ds=.03f;break;}}
