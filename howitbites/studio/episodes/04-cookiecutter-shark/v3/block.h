// ================================================================ a block of leg, cut open at z=0. skin on top (y=0), then fat, then muscle. the scoop is a ball round (0,OY,0)
#define SR 10.4f
#define OY 2.0f
#define D2R .0174533f
static struct{F suc,tip,hook,gap,pop,px,py,pa,pz,vcut,ncut,vpush,npush,mpush,headx,heady,jaw,blood,heal,skin,spr,bruise,gush,grow,head,flash;}G;
static F vorF1,vorF2;static int vorI;
static void vor(F x,F y,F s){x/=s;y/=s;int X=floorf(x),Y=floorf(y);vorF1=vorF2=9;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){F a=X+i+.5f+.72f*(hs(X+i,Y+j+77)-.5f)-x,b=Y+j+.5f+.72f*(hs(X+i+31,Y+j+7)-.5f)-y,d=sqrtf(a*a+b*b);if(d<vorF1){vorF2=vorF1;vorF1=d;vorI=(X+i)*57+(Y+j)*131;}else if(d<vorF2)vorF2=d;}}
#define L_EP .62f
#define L_DE 2.5f
#define L_FA 5.6f
static F dome(F x,F z){F r2=x*x+z*z*.8f;return G.suc*4.6f*expf(-r2*r2/(8.2f*8.2f*8.2f*8.2f));}
static F warp(V*p){{F c=mx(0,-p->z-9);p->y+=c*c*.022f;}F D=dome(p->x,p->z)*expf(mn(0,p->y)/7.f)*(p->y>0?1:1);p->y-=D;return D;}
// how far the cut face bulges, and what it is made of, at depth d
static F relief(F x,F d,F z,int*m,F*ds,F*sp){F r=0;int M;F s=0,g=.25f;F w=.25f*sinf(x*.5f)+.15f*sinf(x*1.3f+2);F de=L_DE+w,fa=L_FA+.35f*sinf(x*.33f+1);
  if(d<L_EP){M=SKCUT;r=.10f;s=d<.16f?-.10f:.02f;}
  else if(d<de){M=DERM;r=.12f*sinf(x*2.1f+sinf(d*5+x)*1.4f)*.5f+.05f;F f=sinf(d*9+1.6f*sinf(x*1.1f)+.8f*sinf(x*2.7f));s=.05f*f;}
  else if(d<fa){M=FAT;vor(x+.35f*sinf(d*2.3f),d+z*.4f+.35f*sinf(x*1.9f),1.75f);F e=vorF2-vorF1,u=cl(1-vorF1*vorF1*1.75f,0,1);r=.42f*sqrtf(u)*ez(cl(e*2.6f,0,1))-.06f;s=.05f+(hs(vorI,3)-.5f)*.08f;g=.8f;if(e<.05f){M=FASC;s=-.02f;}}
  else if(d<fa+.42f){M=FASC;r=.10f;s=.06f*sinf(x*3);}
  else{M=MUS;F y=d-fa-.42f+.45f*sinf(x*.16f+.6f)+.12f*sinf(x*.7f+d);F b=y/2.3f,fb=b-floorf(b);int bi=(int)floorf(b);F e=mn(fb,1-fb);F fi=y*4.2f+.5f*sinf(x*.35f+bi*2)+.25f*sinf(x*1.1f+bi);r=.62f*sqrtf(cl(e*3.2f,0,1))-.15f+.055f*sinf(fi*3.1416f);s=.05f*sinf(fi*3.1416f)+(hs(bi,9)-.5f)*.10f;g=.55f;F st=sinf(x*2.6f+bi*1.7f+.5f*sinf(y*3));s+=st>.80f?-.05f:0;if(e<.055f){M=FASC;s=-.10f;g=.3f;}}
  if(m){*m=M;*ds=s;*sp=g;}return r;}
static F veinx(F y){return .7f+.9f*sinf(y*.22f+.4f);} static F nervx(F y){return 7.3f-.32f*(y+5.4f)+.35f*sinf(y*.9f);}
I_ F angd(V p){F a=atan2f(p.y-OY,p.x)/D2R;if(a>95)a-=360;return a;} // 0 right, -90 down, -180 left, on to -265
// the tissue itself, in its own resting place. plug: whole ball or cut in half
enum{P_T=1,P_VEIN,P_VIN,P_NERV,P_HAIR,P_CAP,P_ART};
static F tissue(V p,int front,int cutv,int*k,F*rel){F bd;V q=p;F D=warp(&q);F top=q.y*.86f;F d=mx(0,-q.y);
  F r=0;if(front){if(p.z<1.4f&&top<1.4f){r=relief(q.x,d,0,0,0,0);*rel=r;}else r=.55f;bd=mx(top,p.z-r);}else bd=top;
  if(p.z<1.4f)bd=smax(top,front?p.z-r:-99,.25f);
  *k=P_T;
  { // vein: thick, half out of the cut face
    F x=veinx(q.y),off=0;if(G.vpush>0){F y0=-8.1f;off=-G.vpush*expf(-(q.y-y0)*(q.y-y0)/5.f);}
    if(cutv){F gp=fabsf(q.y-(OY-SR+.35f));off+=.8f*expf(-gp*gp/1.2f)*(q.y<OY-SR+.35f?-.35f:.8f);}
    F y=q.y<-1.6f?0:q.y+1.6f;F rr=mix(.86f,.44f,ez(sg(q.y,-6.f,-2.0f)));F dx=q.x-x-off;F dv=sqrtf(dx*dx+(p.z-.15f)*(p.z-.15f)+y*y)-rr;if(cutv){F in=sqrtf(dx*dx+(p.z-.15f)*(p.z-.15f))-.56f;F gp=fabsf(q.y-(OY-SR+.35f));if(gp<2.2f)dv=mx(dv,-in);dv=mx(dv,.75f+.2f*sinf(atan2f(p.z,dx)*3)-gp);if(in<dv+9&&gp<2.2f&&gp>.5f){F bl=mx(in+.02f,.75f-gp);if(bl<bd){bd=bl;*k=P_VIN;}}}
    dv*=.8f;if(dv<bd){bd=dv;*k=P_VEIN;}
    {F ax=q.x-x-1.75f-.35f*sinf(q.y*.6f)-off*.9f;F y2=q.y<-3.0f?0:q.y+3.0f;F az=sqrtf(ax*ax+(p.z-.12f)*(p.z-.12f)+y2*y2);F r=mix(.55f,.30f,ez(sg(q.y,-6,-3)));F c=az-r;if(cutv){F gp=fabsf(q.y-(OY-SR+.42f));c=mx(c,.55f+.2f*sinf(q.x*5)-gp);if(gp<1.6f){F in=az-r*.62f;c=mx(c,-in);F bl=mx(in+.02f,.7f-gp);if(bl<bd){bd=bl;*k=P_VIN;}}}c*=.8f;if(c<bd){bd=c;*k=P_ART;}
      F e1=seg3(v(q.x,q.y+.25f*sinf(q.x*2.1f),p.z-.08f),v(x+1.75f,-3.1f,0),v(5.2f,-2.3f,0),.28f,.13f)*.8f,e2=seg3(v(q.x,q.y+.2f*sinf(q.x*2.4f),p.z-.08f),v(x+1.75f,-3.1f,0),v(-2.8f,-1.2f,0),.24f,.10f)*.8f;e1=mn(e1,e2);if(e1<bd){bd=e1;*k=P_ART;}}
    // branches up under the skin
    for(int b=0;b<4;b++){static const F B[4][4]={{.4f,-3.4f,-3.6f,-1.7f},{.6f,-2.2f,4.0f,-1.6f},{-3.6f,-1.7f,-7.5f,-1.9f},{4.0f,-1.6f,8.6f,-2.0f}};F c=seg3(v(q.x,q.y+.22f*sinf(q.x*1.7f),p.z-.10f),v(B[b][0],B[b][1],0),v(B[b][2],B[b][3],0),b<2?.40f:.27f,b<2?.27f:.14f)*.85f;if(c<bd){bd=c;*k=P_CAP;}}}
  { // nerve: a bundle of yellow cords
    F x=nervx(q.y),off=0;if(G.npush>0)off=-G.npush*expf(-(q.y+5.2f)*(q.y+5.2f)/4.f);F ng=G.ncut>0?2.1f*G.ncut-fabsf(q.y+5.2f):-9;if(G.ncut>0)off+=(q.y>-5.2f?1.1f:-1.0f)*G.ncut*expf(-ng*ng*.8f);F y=q.y<-1.2f?0:q.y+1.2f;for(int s=0;s<3;s++){F a=q.y*1.1f+s*2.094f;F fr=ng>-9?expf(-ng*ng*.55f)*G.ncut:0;F dx=q.x-x-off-(.34f+.55f*fr)*cosf(a),dz=p.z-.12f-.34f*sinf(a)-.5f*fr;F c=(sqrtf(dx*dx+dz*dz+y*y)-.36f)*.72f;if(ng>-9)c=mx(c,(ng+.45f*sinf(s*2.f))*.7f);if(c<bd){bd=c;*k=P_NERV;}}
    for(int b=0;b<2;b++){F c=seg3(v(q.x+.2f*sinf(q.y*3),q.y,p.z-.1f),v(nervx(-3.2f+b),-3.2f+b,0),v(nervx(-3)+(b?2.6f:-2.4f),-.9f,0),.24f,.12f)*.8f;if(c<bd){bd=c;*k=P_NERV;}}}
  for(int b=0;b<9;b++){F x=-14.f+b*3.4f+1.2f*hs(b,5),z=b%3==0?.05f:-1.2f-5*hs(b,6);if(fabsf(q.x-x)>7)continue;F y=q.y;V a=v(x,b%3==0?-2.6f:-.4f,z),c1=v(x+.35f,1.4f,z),c2=v(x+1.8f+hs(b,7),4.6f+1.5f*hs(b,8),z-.5f);V P=v(q.x,y,p.z);F c=mn(seg3(P,a,c1,.24f,.21f),seg3(P,c1,c2,.21f,.05f))*.8f;if(b%3==0)c=mn(c,(len(sub(P,a))-.42f)*.9f);if(c<bd){bd=c;*k=P_HAIR;}}
  (void)D;return bd;}
static F lev(V p);static void tmat(V p,int k,int front,V n,Hit*h){V q=p;warp(&q);F d=mx(0,-q.y);h->id=10+k;h->rough=.4f;
  if(k==P_T){if(d<.14f&&n.y>.35f){h->m=SKIN;h->sp=.12f;h->rough=.9f;h->ds=.03f*vn(mul(p,2.2f))+.02f;F e=fabsf(sinf(q.x*2.1f+1.2f*sinf(p.z*1.4f)))*fabsf(sinf(p.z*2.4f+1.1f*sinf(q.x*1.2f)));if(e<.05f)h->ds-=.09f;}
    else{int in=G.pop>0&&fabsf(len(v(p.x,p.y-OY,p.z))-SR)<.9f&&n.z<.93f&&(G.grow<=0||p.y>lev(p)+.12f);F x=q.x;relief(x,d,0,&h->m,&h->ds,&h->sp);h->rough=.35f;if(in){F a=atan2f(p.z,p.x)*9;if(d>=L_EP){F l1=L_DE+.2f*sinf(a),l2=L_FA+.3f*sinf(a*.7f);if(d<l1){h->m=DERM;h->ds=-.10f+.05f*sinf(d*8+sinf(a));}else if(d<l2){h->m=FAT;vor(a,d*1.5f,1.7f);h->ds=-.20f-.20f*vorF1*vorF1+(vorF2-vorF1<.07f?-.10f:0);}else if(d<l2+.16f){h->m=FASC;h->ds=-.30f;}else{h->m=MUS;F w=.7f*vn(v(p.x*.35f,p.z*.6f,2))+.25f*sinf(p.x*.5f+p.z*.3f);F fi=(p.z*.95f+p.y*.55f+w)*1.5f;F e=1-fabsf(2*(fi-floorf(fi))-1);h->ds=-.21f+.17f*e+.05f*sinf(p.x*1.3f+floorf(fi)*2.f)-.012f*(d-5)*(d>5);}h->sp=.18f;h->rough=.6f;}}}
    if(G.grow>0){F R=len(v(p.x,p.y-OY,p.z)),u=lev(p)-p.y;if(R<SR+.2f&&u>-.1f){int fr=n.z>.55f&&p.z>-.9f;if(fr&&u<.42f&&G.grow<.985f){h->m=CAPI;h->ds=.24f-.3f*u;h->e=.72f*(1-u);h->sp=.4f;}else if(!fr&&R<SR-.35f&&G.grow<.90f){h->m=q.y>-L_DE+.8f?DERM:MUS;F w=.7f*vn(v(p.x*.35f,p.z*.6f,2))+.25f*sinf(p.x*.5f+p.z*.3f);F fi=(p.z*.95f+w)*1.5f;F e=1-fabsf(2*(fi-floorf(fi))-1);h->ds=(h->m==DERM?-.10f:-.12f)+.15f*e;h->sp=.12f;}else if(h->m==SKIN||h->m==SKCUT||(!fr&&G.grow>=.90f)){h->m=NEWS;h->ds=-.10f+.03f*vn(mul(p,2.f));h->sp=.1f;}}}
    h->id=10+(h->m==FASC?(d<L_FA-.1f?FAT:MUS):h->m);}
  else if(k==P_VEIN){h->m=VEIN;h->sp=.9f;h->rough=.15f;h->ds=.03f;}else if(k==P_VIN){h->m=BLD;h->sp=.9f;h->ds=.10f;h->rough=.1f;}
  else if(k==P_ART){h->m=NCAP;h->sp=.9f;h->rough=.15f;h->ds=.02f+.05f*sinf(q.y*2.2f+T*.35f);}else if(k==P_CAP){h->m=VEIN;h->sp=.7f;h->ds=.02f;}else if(k==P_NERV){h->m=NERV;h->sp=.8f;h->rough=.2f;h->ds=.05f;F u=fmodf(q.y*.5f+T*.12f+40,3.f);if(G.flash>0&&u<.5f)h->e=.95f*G.flash;}
  else{h->m=HAIR;h->sp=.6f;h->ds=.02f;h->rough=.3f;}}
// ---- everything in the block picture
enum{B_T=0,B_PLUG=40,B_JAW=80,B_TOOTH,B_HOOK,B_HEAD,B_HEADC,B_LIP,B_LIPC,B_CAV,B_TONG,B_EYE,B_BLOOD,B_DROP,B_GRAN,B_SPR,B_NSK,B_GUM_};
static F eyeR=3.4f;static V eyeC;
static V plugl(V p){V q=sub(p,v(G.px,G.py,G.pz));q.y-=OY;rot(&q.x,&q.y,-G.pa);q.y+=OY;return q;}
static F lev(V p){return mix(-8.9f,.55f,G.grow)+(1-G.grow)*.022f*(p.x*p.x+p.z*p.z)+(.22f*vn(v(p.x*1.1f,p.z*1.1f,2))+.10f*sinf(p.x*1.9f+T*.25f))*cl(3*(1-G.grow),0,1);}
static F bmap(V p,int*K,F*rel){F D=1e9;int k=0;F r=0;*K=0;*rel=0;
#define U(x,id) {F u_=(x);if(u_<D){D=u_;*K=id;}}
  F R=len(v(p.x,p.y-OY,p.z));F an=0;if(G.tip<60)an=angd(p);
  { F t=tissue(p,1,G.vcut>0,&k,&r);F gp=1e9;
    if(G.pop>0){gp=SR+.25f+.22f*vn(v(p.x*.9f,p.y*.9f,p.z*.9f))-R; if(G.pop>0&&G.grow>0)gp=mn(gp,(p.y-lev(p))*.8f);}
    else if(G.tip<60){F w=.42f*cl((an-G.tip)*.25f,0,1)*(an<92);if(w>0)gp=w-fabsf(R-SR);else gp=-1e9;} else gp=-1e9;
    if(gp>-1e8){F c=smax(t,gp,.12f);if(G.pop>0&&G.heal>0)c=t>gp?t:gp;t=c;}
    if(t<D){D=t;*K=k;*rel=r;} }
  if(G.pop>0&&G.pop<2){V q=plugl(p);F R2=len(v(q.x,q.y-OY,q.z));if(R2<SR+4){int k2;F r2;F t=tissue(q,1,G.vcut>0,&k2,&r2);t=smax(t,R2-SR+.25f+.18f*vn(mul(q,.9f)),.2f);U(t,B_PLUG+k2)}else U(R2-SR-1.5f,B_PLUG)}
  if(G.jaw>0){V q=p;if(G.pop>0){q=plugl(p);}F a=G.pop>0?angd(q):an,Rr=len(v(q.x,q.y-OY,0));F tz=q.z-.55f;F da=a-G.tip; // the curved saw
    F ar=SR*D2R;F along=da<0?-da*ar:0;F over=a>70?(a-70)*ar:0;F b=sqrtf((Rr-SR+.15f)*(Rr-SR+.15f)+along*along+over*over);F band=smax(b-.62f,fabsf(tz+1.2f)-1.5f,.3f);U(band*.85f,B_JAW)
    if(Rr<SR+4&&Rr>SR-3&&a<74){F st=8.6f,u=(a-G.tip+st*.5f)/st;int i=(int)floorf(u);if(i<0)i=0;for(int e=0;e<2;e++){int c=i+e;F ac=(G.tip+c*st)*D2R;if(ac>68*D2R)continue;V b0=v(cosf(ac)*(SR-.1f),OY+sinf(ac)*(SR-.1f),-.4f);F lead=c==0?1:0;F a2=ac-(lead?.24f:.16f);V tp=v(cosf(a2)*(SR+(lead?1.0f:2.1f)),OY+sinf(a2)*(SR+(lead?1.0f:2.1f)),.55f);U(rcone(q,b0,tp,lead?.95f:.88f,.07f)*.9f,B_TOOTH)}}}
  if(G.hook>=0&&G.head>0){V o=v(G.headx,G.heady,0);F dn=-2.5f*G.hook;V qq=sub(p,o);qq.y-=dn;F gm=seg3(v(qq.x,qq.y,qq.z*.9f),v(-11.6f,3.0f,-.1f),v(-5.6f,4.1f,-.1f),.92f,.62f);for(int i=0;i<5;i++){F s=1-.09f*i;V b0=v(-11.6f+i*1.02f,1.75f+i*.20f,.12f),tp=v(b0.x+.55f,b0.y-2.9f*s,.15f);V w=sub(qq,b0);V ax=nrm(sub(tp,b0));F L=2.9f*s,al=dot(w,ax),la=w.x*ax.y*-1+w.y*ax.x;F hw=.66f*s*(1-cl(al/L,0,1));F d1=mx(fabsf(la)-hw,mx(-al-.5f,al-L));d1=smax(d1*.88f,fabsf(w.z)-.34f*(1-.7f*cl(al/L,0,1)),.12f);U(d1*.85f,B_HOOK)}}
  if(G.head>0){V q=sub(p,v(G.headx,G.heady,0));if(q.y>-6){ // the head, cut open like the skin
    F y=mx(0,1.9f-0);(void)y;F rx=len(v(q.x,0,q.z));F lipy=q.y-1.9f;F lp=sqrtf((rx-SR-1.0f)*(rx-SR-1.0f)+lipy*lipy*.85f)-2.35f;lp+=.10f*sinf(atan2f(q.z,q.x)*22)*cl(lipy,0,1);
    F sk=ellip(sub(q,v(0,15.5f,0)),v(15.5f,15,15));F cav=ellip(sub(q,v(0,4.6f,0)),v(10.0f,9.6f,10.0f));F hd=smax(sk,-cav,.6f);lp=smax(lp,-cav+.2f,.3f);
    F hc=smax(hd,q.z-.12f*(1+.5f*vn(mul(q,.8f))),.18f),lc=smax(lp,q.z-.55f,.35f);if(G.hook>-.9f){V qq=q;qq.y+=2.5f*G.hook;F gm=seg3(qq,v(-12.4f,2.9f,-.6f),v(-8.3f,3.6f,-.5f),2.0f,1.35f);gm=smax(gm,qq.z-.35f,.3f);lc=smin(lc,gm,2.2f);}U(hc*.9f,B_HEAD)U(lc*.8f,B_LIP)
    F up=G.suc*2.0f;F tn=seg3(q,v(9.5f,9.5f+up,-3.0f),v(3.0f,9.8f+up,-1.8f),3.6f,3.2f);tn=smin(tn,seg3(q,v(3.0f,9.8f+up,-1.8f),v(-4.6f,8.8f+up*1.15f,-.8f),3.0f,1.5f),1.6f);(void)tn;
    F ey=len(sub(q,eyeC))-eyeR;U(ey,B_EYE)F ld=mx(len(sub(q,eyeC))-eyeR*1.10f,-(q.y-eyeC.y-1.1f+.35f*(q.x-eyeC.x)));U(ld,B_HEAD)}}
  if(G.blood>-90){F lv=p.y-G.blood-.28f*sinf(p.x*.8f+T*.22f)-.16f*sinf(p.x*1.7f-T*.31f+p.z);F b=smax(smax(lv,R-SR-.2f,.3f),p.z+.12f,.2f);U(b*.9f,B_BLOOD)}
  if(G.gush>0){F b=9;V s0=v(veinx(-8.6f)-.1f,-8.5f,.2f);if(p.y>-10&&fabsf(p.x)<9){for(int i=0;i<40;i++){static const F jp[5]={-1.0f,-.45f,.12f,.55f,1.05f},jh[5]={.72f,1.05f,1.25f,.95f,.70f};int jt=i%5;F w=fmodf((i/5)/8.f+T*.042f+jt*.13f,1);F h=G.gush*(1+.10f*sinf(T*.6f+jt))*jh[jt];V c=v(s0.x+(jt>2?1.7f:0)+jp[jt]*2.6f*w*(.4f+.6f*w)+.10f*sinf(w*14+T*.4f+jt),s0.y-.35f+h*(3.0f*w-2.4f*w*w),s0.z+.3f+(jt&1?1.1f:.4f)*w);F r0=mix(.46f,.20f,w)*(1-.6f*sg(w,.85f,1));b=smin(b,len(sub(p,c))-r0,mix(.60f,.42f,w));}U(b*.8f,B_DROP)}}
  if(G.flash>1){for(int i=0;i<0;i++){}}
  if(G.grow>0){ // healing: flesh comes in from the wall, vessels first
    if(R<SR+1){V pp=v(p.x+.30f*sinf(p.y*1.5f)+.12f*sinf(p.y*3.7f+1),p.y+.30f*sinf(p.x*1.3f+1),p.z);for(int i=0;i<11;i++){static const F Q[11][6]={{.7f,-8.7f,.2f,-5.6f,.34f,0},{2.4f,-8.6f,3.4f,-5.4f,.32f,.05f},{.2f,-5.6f,-3.6f,-3.2f,.25f,.3f},{.2f,-5.6f,1.0f,-2.4f,.24f,.35f},{3.4f,-5.4f,6.4f,-3.3f,.24f,.35f},{3.4f,-5.4f,3.0f,-1.8f,.22f,.4f},{-3.6f,-3.2f,-7.6f,-2.0f,.18f,.6f},{-3.6f,-3.2f,-3.2f,-1.2f,.17f,.6f},{6.4f,-3.3f,8.6f,-1.6f,.17f,.65f},{1.0f,-2.4f,-.8f,-1.0f,.16f,.65f},{-6.0f,-2.4f,-6.2f,-1.0f,.14f,.75f}};F g=sg(G.spr,Q[i][5],Q[i][5]+.35f);if(g<=0)continue;V a=v(Q[i][0],Q[i][1],.02f),b=v(mix(Q[i][0],Q[i][2],g),mix(Q[i][1],Q[i][3],g),.02f);F r1=Q[i][4];U(mx(seg3(pp,a,b,r1,mix(r1*.4f,r1*.72f,g))*.75f,lev(p)-.3f-p.y),B_SPR)}}
    }
  if(G.skin>0){F ex=mix(SR+1,-.3f,G.skin);F yy=p.y+.30f+.34f*expf(-p.x*p.x/50);F s=smax(fabsf(yy)-.40f,smax(ex-len(v(p.x,0,p.z)),len(v(p.x,0,p.z))-SR-1.2f,.3f),.35f);s=smax(s,p.z-.16f,.2f);U(s*.85f,B_NSK)}
  return D;}
static void bmat(V p,V n,Hit*h){int K;F r;bmap(p,&K,&r);
  if(K>0&&K<10){tmat(p,K,1,n,h);if(G.pop>0&&K==P_T&&h->m!=SKIN&&n.z<.5f){h->sp+=0;}}
  else if(K>=B_PLUG&&K<B_PLUG+10){V q=plugl(p);V m=n;rot(&m.x,&m.y,-G.pa);tmat(q,K-B_PLUG,1,m,h);h->id+=100;}
  else switch(K){case B_GUM_:h->m=GUM;h->id=207;h->sp=.6f;h->ds=.02f;break;case B_JAW:h->m=GUM;h->id=200;h->sp=.6f;h->ds=.04f;break;case B_TOOTH:h->m=TOOTH;h->id=201+((int)(angd(p)/4.3f)&3);h->sp=.9f;h->rough=.1f;h->ds=.08f;break;case B_HOOK:h->m=TOOTH;h->id=230+((int)((p.x+20)/1.18f)&3);h->sp=.9f;h->rough=.1f;h->ds=.06f;break;
    case B_HEAD:{F y=p.y-G.heady;h->m=SHK;h->id=210;h->sp=.25f;if(n.z>.7f&&len(v(p.x-G.headx,(y-4.6f)*1.04f,p.z))>10.0f){h->m=SHKC;h->ds=.07f*vn(v(p.x*.9f,p.y*.35f,1))-.05f;h->id=211;F sk=ellip(sub(p,v(G.headx,G.heady+15.5f,0)),v(15.5f,15,15));if(sk>-.8f){h->m=SHK;h->ds=.05f;}}else if(len(v(p.x-G.headx,(y-4.6f)*1.04f,p.z))<10.6f){h->m=CAV;h->id=212;h->ds=-.05f;h->sp=.5f;}break;}
    case B_LIP:h->m=n.z>.75f?LIPC:LIP;h->id=213;h->sp=.8f;h->rough=.15f;h->ds=.03f;break;case B_TONG:h->m=GUM;h->id=214;h->sp=.4f;h->ds=-.10f;break;
    case B_EYE:{V q=nrm(sub(sub(p,v(G.headx,G.heady,0)),eyeC));V lk=nrm(v(.30f,-.42f,1));F c=dot(q,lk);h->id=215;h->sp=1;h->rough=.05f;if(c>.90f){h->m=PUP;h->id=216;}else if(c>.72f){h->m=IRIS;h->ds=.12f;h->id=217;}else{h->m=EYW;h->ds=.12f;}break;}
    case B_BLOOD:{h->m=BLD;h->id=220;h->sp=.7f;h->rough=.1f;h->ds=-.02f;if(n.z>.6f){F x=p.x+.7f*sinf(p.y*.7f+T*.09f),y=p.y+.6f*sinf(p.x*.6f-T*.07f);vor(x,y,1.5f);F e=vorF1/.46f;if(e<1){h->m=RBC;F ring=1-fabsf(e-.62f)/.38f;h->ds=.02f+.16f*cl(ring,-.6f,1);h->id=221;}else h->ds=-.16f;}else h->ds=.06f;break;}
    case B_DROP:h->m=BLD;h->id=222;h->sp=1;h->rough=.1f;h->ds=.05f;break;case B_GRAN:{h->m=GRAN;h->id=223;h->sp=.12f;h->rough=.8f;h->ds=-.06f+.05f*vn(mul(p,2.4f));if(n.z>.6f){h->ds+=.04f*sinf(p.y*3.4f+1.2f*sinf(p.x*.8f)+.5f*sinf(p.x*2.1f));}break;}
    case B_SPR:h->m=NCAP;h->id=223;h->sp=.9f;h->rough=.1f;h->ds=.04f+.10f*sinf((p.x*.5f+p.y)*2.6f-T*.5f);break;case B_NSK:h->m=NEWS;h->id=225;h->sp=.25f;h->ds=-.14f+.04f*vn(mul(p,1.6f));break;}
  if(G.bruise>0&&(h->m==SKIN||h->m==DERM||h->m==SKCUT)){F q=len(v(p.x,0,p.z))-SR;if(q<G.bruise*9+2*vn(mul(p,.5f)))h->m=h->m==SKIN?INFL:h->m;}
}
