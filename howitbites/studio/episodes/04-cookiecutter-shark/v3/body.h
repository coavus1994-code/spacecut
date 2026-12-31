// ================================================================ outside: the leg, the sharks
static struct{F sw,bru,hole,rot,scar,curl,lx,ly,deck,leg2,drip,ripple;}Lg;
typedef struct{V o;F yaw,pit,rol,s;F puck,smile,suc,lid,wag,pan,hat;V look;int on;}Sk;static Sk S[2];
#define HY 9.0f   // height of the bite on the calf
static V bp;static F BRad=2.75f;
static F legd(V p){F f=1+.30f*Lg.sw;F D=1e9;
#define C_(x0,y0,z0,r0,x1,y1,z1,r1,k) D=smin(D,seg3(p,v(x0,y0,z0),v(x1,y1,z1),r0,r1),k);
  if(p.y>-9){C_(.9f,34,0,5.2f*f,.7f,21,0,4.5f*f,1)C_(.7f,21,0,4.4f*f,-.4f,13,0,4.7f*f,2)C_(-.4f,13,0,4.7f*f,.5f,3,0,3.5f*f,2)C_(.5f,3,0,3.5f*f,1.0f,-9.5f,0,2.15f*(1+.38f*Lg.sw),2)D=smin(D,ellip(sub(p,v(-2.2f,11.8f,0)),v(3.9f*f,7.0f,4.3f*f)),2.2f);}
  if(p.y<=-9){C_(.5f,3,0,3.5f*f,1.0f,-9.5f,0,2.15f*(1+.38f*Lg.sw),2)}
  if(p.y<1){V q=p;q.x-=1;q.y+=9.5f;rot(&q.x,&q.y,-Lg.rot);F g=1+.34f*Lg.sw;V s=q;
#define K_(x0,y0,z0,r0,x1,y1,z1,r1,k) D=smin(D,seg3(s,v(x0,y0,z0),v(x1,y1,z1),(r0)*g,(r1)*g),k);
    K_(0,3,0,2.15f,0,-.4f,0,2.15f,1)K_(-.3f,-1.0f,0,2.0f,-1.0f,-3.0f,0,1.85f,1.2f)K_(-1.0f,-3.15f,0,1.75f,5.8f,-3.75f,.2f,1.25f,1.2f)K_(.3f,-.5f,0,2.1f,3.2f,-1.75f,.25f,1.9f,1.6f)K_(3.2f,-1.75f,.25f,1.85f,7.0f,-3.55f,1.0f,1.30f,1.3f)K_(3.2f,-2.0f,-.3f,1.6f,6.4f,-3.8f,-1.9f,1.0f,1.3f)K_(7.0f,-3.65f,1.0f,1.2f,6.2f,-3.85f,-1.9f,1.0f,1)
    D=smin(D,(len(sub(s,v(.1f,-.4f,1.75f)))-.62f*g),1.2f); // ankle bone
    F tc=Lg.curl;static const F TT[5][4]={{7.4f,1.25f,2.9f,1.02f},{7.5f,.10f,2.5f,.66f},{7.2f,-.75f,2.2f,.60f},{6.8f,-1.5f,1.9f,.56f},{6.3f,-2.15f,1.6f,.52f}};F TO=1e9;for(int i=0;i<5;i++){F l=TT[i][2],r=TT[i][3]*g;V a=v(TT[i][0]-.6f,-3.75f,TT[i][1]),b=v(TT[i][0]+l*.5f,-3.75f+l*.28f*tc*(1-0),TT[i][1]*1.05f),c=v(TT[i][0]+l*(1-.25f*tc),-3.95f-l*.32f*tc+(i?0:.1f),TT[i][1]*1.08f);TO=mn(TO,smin(seg3(s,a,b,r*.9f,r),seg3(s,b,c,r,r*.9f),.25f));}D=smin(D,TO,.35f);}
  return D;}
static V nailp(V p){V q=p;q.x-=1;q.y+=9.5f;rot(&q.x,&q.y,-Lg.rot);return q;}
static V sl(const Sk*k,V p){V q=mul(sub(p,k->o),1/k->s);rot(&q.x,&q.z,k->yaw);rot(&q.x,&q.y,-k->pit);rot(&q.y,&q.z,-k->rol);return q;} // the shark's own axes: mouth at 0, looking along +x
enum{O_LEG=1,O_NAIL,O_LEG2,O_DECK,O_HOLE,O_PIN,O_DROP,O_POST,O_ROPE,S0=20,O_BODY=0,O_EYE,O_LID,O_LIPS,O_TEE,O_MOU,O_FIN,O_HAT=60,O_CH=90};
static F fishd(const Sk*k,V p,int*K,int b0){V q=sl(k,p);F bnd=seg3(q,v(1,0,0),v(-26,0,0),6.5f,6.5f);if(bnd>3){*K=b0;return bnd*k->s;}
  F u=mx(0,-q.x-6);q.z+=k->wag*sinf(q.x*.20f+T*.35f)*u*u*.006f;F D=1e9;int id=b0;
#define UF(x,i) {F u_=(x);if(u_<D){D=u_;id=b0+(i);}}
  F bo=smin(rcone(q,v(-2.2f,.25f,0),v(-7,0,0),2.05f,3.05f),rcone(q,v(-7,0,0),v(-13.5f,.1f,0),3.05f,2.9f),1.0f);bo=smin(bo,rcone(q,v(-13.5f,.1f,0),v(-24,.5f,0),2.85f,.75f),1.2f);bo=smin(bo,ellip(sub(q,v(-1.4f,1.0f,0)),v(1.9f,1.35f,1.7f)),.9f);
  for(int s=-1;s<=1;s+=2)bo=smin(bo,len(sub(q,v(-4.1f,1.35f,s*2.35f)))-1.45f,.7f);UF(bo,O_BODY)
  F az=fabsf(q.z);V e=v(q.x+3.75f,q.y-1.45f,az-2.95f);F ey=len(e)-1.35f;UF(ey,O_EYE)if(k->lid>0){F pl=e.y-1.35f*(1-2.05f*k->lid)+.0f*e.z;F l=smax(len(e)-1.50f,-pl,.12f);UF(l,O_LID)}
  // lips: a soft ring that can push out, spread or smile
  {F a0=mix(1.25f,1.95f,k->smile)+k->suc*1.35f,b0_=mix(.62f,.62f,k->smile)+k->suc*1.9f,fw=.25f+.75f*k->puck+.3f*k->suc+.05f*k->smile;V l=v(q.x-fw+k->smile*.14f*q.z*q.z,q.y+.55f+.55f*k->smile-k->smile*.17f*q.z*q.z,q.z);F an=atan2f(l.y/b0_,l.z/a0);V c=v(0,sinf(an)*b0_,cosf(an)*a0);F r=mix(.66f,.62f,k->smile)+.12f*k->suc;r*=1-.55f*k->puck*(1-sqrtf(fabsf(sinf(an))+.02f))-.0f;r+=.22f*k->puck*fabsf(sinf(an));r+=.05f*k->suc*cosf(an*14);if(k->smile>.5f)r*=mix(.35f,.80f,sqrtf(fabsf(sinf(an))));F li=(len(sub(l,c))-r)*.72f;F nk=k->smile>.5f?9:seg3(q,v(-1.6f,-.35f,0),v(fw-.35f,-.5f,0),1.7f,a0*.80f+.1f)*.8f;UF(nk,O_BODY)UF(li,O_LIPS)
    F mo=ellip(sub(l,v(-.12f,0,0)),v(.35f,b0_*.95f,a0*.95f));UF(mo*.8f,O_MOU)if(k->smile>.5f)for(int i=-3;i<=3;i++){V b=v(fw-.05f-.03f*i*i,-1.1f-b0_*.80f+.030f*i*i,i*.45f);UF(rcone(q,b,add(b,v(.05f,.66f,0)),.22f,.03f)*.9f,O_TEE)}}
  V f=v(q.x,q.y,az);{V c=sub(f,v(-10.2f,-.9f,3.6f));rot(&c.y,&c.z,.45f+.25f*sinf(T*.3f));rot(&c.x,&c.z,.5f);UF(ellip(c,v(1.35f,.38f,2.5f))*.8f,O_FIN)}
  {V c=sub(q,v(-18.2f,2.4f,0));rot(&c.x,&c.y,-.5f);UF(ellip(c,v(1.5f,.8f,.30f))*.8f,O_FIN)c=sub(q,v(-21.3f,1.9f,0));rot(&c.x,&c.y,-.5f);UF(ellip(c,v(1.4f,.8f,.28f))*.8f,O_FIN)c=sub(q,v(-25.0f,2.1f,0));rot(&c.x,&c.y,-.9f);UF(ellip(c,v(2.9f,.95f,.30f))*.7f,O_FIN)c=sub(q,v(-25.0f,-.8f,0));rot(&c.x,&c.y,.85f);UF(ellip(c,v(2.4f,.9f,.30f))*.7f,O_FIN)}
  *K=id;return D*k->s;}
static void fishm(const Sk*k,V p,int id,Hit*h){V q=sl(k,p);h->id=60+(int)(k-S)*40+id;h->rough=.35f;h->sp=.3f;switch(id){
  case O_BODY:{F r=len(v(0,q.y,q.z))+.01f,a=q.y/r;h->m=SHK;h->ds=.05f*vn(mul(q,1.3f))+.04f;if(q.x<-8.0f&&q.x>-10.4f){h->ds=-.16f;for(int i=0;i<4;i++)if(fabsf(q.x+8.5f+i*.45f)<.09f&&a>-.5f&&a<.55f)h->ds=-.30f;}else if(a<-.24f+.05f*sinf(q.x*1.7f)&&q.x>-22&&q.x<-1.2f){h->m=GLO;vor(q.x,atan2f(q.z,-q.y)*3,.62f);h->e=.44f+.20f*(vorF1<.30f)+.05f*sinf(T*.2f+q.x*.4f);h->ds=.10f;h->id+=20;}break;}
  case O_EYE:{V e=v(q.x+3.75f,q.y-1.45f,fabsf(q.z)-2.95f);F sz=q.z>0?1:-1;V L=nrm(v(k->look.x,k->look.y,k->look.z*sz));F c=dot(nrm(e),L);h->sp=1;h->rough=.04f;h->ds=.14f;h->m=c>.86f?PUP:c>.62f?IRIS:EYW;if(c>.86f)h->ds=0;h->id+=c>.86f?21:c>.62f?22:23;break;}
  case O_LID:h->m=SHK;h->ds=.02f;break;case O_LIPS:h->m=LIP;h->sp=1;h->rough=.12f;h->ds=.05f;break;case O_TEE:h->m=TOOTH;h->ds=.1f;h->sp=.6f;break;case O_MOU:h->m=CAV;h->ds=-.06f;break;case O_FIN:h->m=SHK;h->ds=.04f+(q.x<-26?-.15f:0);break;}}
// the scoop of leg worn as a hat: the real tissue, shrunk
static struct{V o;F s,rz,rx,ry;int on;}Ht;
static V hatl(V p){V q=mul(sub(p,Ht.o),1/Ht.s);rot(&q.x,&q.z,-Ht.ry);rot(&q.x,&q.y,-Ht.rz);rot(&q.y,&q.z,-Ht.rx);return q;}
static F hatd(V p,int*K){V q=hatl(p);*K=1;F b=len(sub(q,v(0,1,0)))-14;if(b>3)return b*Ht.s;F R=len(v(q.x,q.y-OY,q.z));F tp=q.y-2.2f*(1-(q.x*q.x+q.z*q.z)/95);F d=smax(smax(tp,R-SR+.3f*vn(mul(q,.8f))+.25f*vn(mul(q,1.7f)),.35f),-(q.y+4.6f)+.5f*vn(mul(q,.9f)),.8f);
  for(int i=0;i<44;i++){F a=i*2.4f,r=9.6f*sqrtf((i+.5f)/44);F x=cosf(a)*r,z=sinf(a)*r;F y=2.1f*(1-r*r/95);F sw=.8f*sinf(T*.22f+i*.5f);V A=v(x,y-.2f,z),B=v(x*1.10f+sw*.4f+1.2f,y+2.7f,z*1.1f+.4f),C=v(x*1.22f+sw*1.6f+4.6f,y+4.0f+1.3f*hs(i,8),z*1.2f+1.4f);V M=v((A.x+2*B.x+C.x)*.25f,(A.y+2*B.y+C.y)*.25f+.2f,(A.z+2*B.z+C.z)*.25f),N1=v((A.x+B.x)*.5f-.2f,(A.y+B.y)*.5f,(A.z+B.z)*.5f),N2=v((B.x+C.x)*.5f,(B.y+C.y)*.5f+.3f,(B.z+C.z)*.5f);F c=mn(mn(seg3(q,A,N1,.40f,.37f),seg3(q,N1,M,.37f,.31f)),mn(seg3(q,M,N2,.31f,.22f),seg3(q,N2,C,.22f,.08f)))*.85f;if(c<d){d=c;*K=2;}}return d*Ht.s;}
static void hatm(V p,int k,Hit*h){V q=hatl(p);h->id=240+k;if(k==2){h->m=HAIR;h->sp=.6f;h->ds=.04f;return;}F d=2.2f*(1-(q.x*q.x+q.z*q.z)/95)-q.y;F a=atan2f(q.z,q.x)*9;h->sp=.6f;h->rough=.3f;if(d<1.9f){h->m=SKIN;h->sp=.15f;h->ds=.03f+.03f*vn(mul(q,1.2f));h->id=243;}else if(d<2.2f){h->m=SKCUT;h->id=243;}else if(d<2.9f){h->m=DERM;h->ds=.04f*sinf(d*7+sinf(a));h->id=244;}else if(d<3.25f+.15f*sinf(a*.6f)){h->m=FAT;vor(a,d*1.4f,1.7f);h->ds=.08f-.22f*vorF1*vorF1;h->id=245;}else{h->m=MUS;h->ds=.05f*sinf(a*3.2f+sinf(q.y*2))+.04f;h->id=246;}}
static F wood(V p){return 0;}
static F omap(V p,int*K){F D=1e9;*K=0;
#define UO(x,i) {F u_=(x);if(u_<D){D=u_;*K=i;}}
  if(Lg.lx<90){V q=p;q.x-=Lg.lx;q.y-=Lg.ly;F b=len(v(q.x*.8f,0,q.z))-8;if(b>4&&q.y>0)UO(b,O_LEG)else{F d=legd(q);int id=O_LEG;if(Lg.ripple>0){F r=len(sub(q,bp));d+=.16f*sinf(atan2f(q.y-bp.y,q.x-bp.x)*7+r*1.6f)*expf(-(r-3.2f)*(r-3.2f)/3)*Lg.ripple;}
      if(Lg.hole>0){F R=len(sub(q,bp))-BRad*Lg.hole-.12f*vn(mul(q,1.5f));{F a_=atan2f(q.y-bp.y,q.x-bp.x);F nk=powf(fabsf(cosf(a_*8+.4f*sinf(a_*3))),7);R-=.42f*nk*expf(-mx(0,-d)*2.2f);}F lip=.05f*expf(-powf(R-.35f,2)*5);d-=lip;if(-R>d-.05f)id=O_HOLE;d=smax(d,-R,.10f);}
      UO(d*.86f,id)if(q.y<0){V n=nailp(q);UO(ellip(sub(n,v(9.65f,-3.05f+.0f,1.36f)),v(.75f,.42f,.66f))*.8f,O_NAIL)}}}
  if(Lg.leg2>0){V q=p;q.x-=Lg.lx+Lg.leg2;q.y-=Lg.ly+3;q.z+=10;F b=len(v(q.x*.8f,0,q.z))-8;if(b>4&&q.y>0)UO(b,O_LEG2)else{F s=Lg.sw,h=Lg.rot;Lg.rot=h-.25f;F d=legd(q);Lg.rot=h;UO(d*.86f,O_LEG2)}}
  if(Lg.deck<0){F y=p.y-Lg.deck;F g=fmodf(p.x+400,4.2f)-2.1f;UO(mx(y,-0)+.12f*sg(fabsf(g),1.95f,2.1f),O_DECK)for(int i=0;i<3;i++){V q=v(p.x-(-17+i*16),p.y-Lg.deck,p.z+16);F c=mx(len(v(q.x,0,q.z))-1.0f,q.y-13);UO(c,O_POST)UO(len(v(q.x,q.y-13.8f,q.z))-1.4f,O_POST)}for(int r=0;r<2;r++){F u=fmodf(p.x+17+160,16)/16;F y0=Lg.deck+6+r*5.6f-6.0f*u*(1-u);UO((sqrtf((p.y-y0)*(p.y-y0)+(p.z+16)*(p.z+16))-.42f)*.8f,O_ROPE)}}
  for(int s=0;s<2;s++)if(S[s].on){int k;F d=fishd(S+s,p,&k,S0+s*20);UO(d,k)}
  if(Ht.on){int k;F d=hatd(p,&k);UO(d,O_HAT+k)}
  return D;}
static F leghair(V q,F a){ // strokes painted on the skin, combed down
  F u=a*5.2f,w=q.y*.62f;int X=floorf(u),Y=floorf(w);F m=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int k=((X+i)%33+33)%33*91+(Y+j)*17;if(hs(k,9)<.42f)continue;F x=X+i+.15f+.7f*hs(k,1),y=Y+j+.2f+.6f*hs(k,2);F dx=(u-x)/5.2f*4.2f,dy=(w-y)/.62f;F L=1.5f+.9f*hs(k,3);F t=(-dy)/L;if(t<0||t>1)continue;F bend=(hs(k,4)-.35f)*1.5f*t*t;F wd=.085f*(1-.6f*t);if(fabsf(dx-bend)<wd)m=1;}return m;}
static void omat(V p,V n,Hit*h){int K;omap(p,&K);h->id=K;h->rough=.6f;
  if(K==O_LEG||K==O_LEG2||K==O_HOLE){V q=p;q.x-=Lg.lx;q.y-=Lg.ly;if(K==O_LEG2){q.x-=Lg.leg2;q.y-=3;q.z+=10;}h->m=SKIN;h->sp=.10f;h->ds=.04f+.02f*vn(mul(q,1.5f));F a=atan2f(q.z,q.x+.5f);F R=len(sub(q,bp));
    if(K==O_LEG2)h->ds-=.12f;
    if(K==O_HOLE){F d=-(legd(q));h->sp=.7f;h->rough=.25f;F an=atan2f(q.y-bp.y,q.x-bp.x)*4;if(d<.22f)h->m=SKCUT;else if(d<.62f){h->m=DERM;h->ds=.04f*sinf(d*22+an);}else if(d<1.25f){h->m=FAT;vor(an*1.5f,d*3.5f,1.4f);h->ds=.02f-.20f*vorF1*vorF1;}else{h->m=MUS;F f=q.x*2.6f+.9f*vn(v(q.x*1.2f,q.y*.5f,3))+.4f*sinf(q.y*1.3f);h->ds=.08f*sinf(f*3.14f)-.03f+.06f*vn(v(q.x*2.f,q.y*.7f,1));}h->id=K+(d<.62f?0:d<1.25f?8:9);if(Lg.drip>0&&q.y<bp.y-1.0f+.25f*sinf(q.x*2)){h->m=BLD;h->id=K+10;h->ds=.02f;}return;}
    if(Lg.bru>0&&K==O_LEG){F N=fbm(mul(q,.30f));F e=R-Lg.bru*(34)-N*(2.5f+7*Lg.bru);if(e<-3.2f){h->m=PURP;h->ds=.06f+(N>.12f?.09f:0)-(N<-.28f?.07f:0);}else if(e<0){h->m=INFL;h->ds+=.02f;}else if(e<2.2f&&h3(floorf(q.x*4),floorf(q.y*4),floorf(q.z*4))<.10f)h->m=PURP;if(e<-3.2f&&e>-5&&h3(floorf(q.x*4)+9,floorf(q.y*4),floorf(q.z*4))<.10f)h->m=INFL;h->sp=.10f+.35f*Lg.sw;h->rough=.35f;}
    if(Lg.scar>0){F r=R-BRad;if(fabsf(r)<.18f)h->m=INFL;if(r<0)h->ds+=.05f;}
    if(Lg.drip>0&&q.z>0&&q.y<bp.y-BRad*.6f){for(int i=0;i<4;i++){static const F ox[4]={-1.3f,-.1f,1.0f,1.8f},ln[4]={.45f,1,.66f,.30f};F Ln=16*Lg.drip*ln[i],dy=bp.y-BRad*.7f-q.y;F w=.46f*sqrtf(cl(1-dy/Ln,0,1))*.55f+.50f*expf(-dy*.55f)+.20f*expf(-powf(dy-Ln+.9f,2)*2.2f);F xo=q.x-bp.x-ox[i]*.8f-.16f*sinf(q.y*.55f+i);if(dy<Ln&&dy>-.6f&&fabsf(xo)<w){F e=xo/w;h->m=BLD;h->sp=.9f;h->rough=.12f;h->id=K+11;h->ds=.10f-.26f*e*e+(e<-.2f&&e>-.55f?.16f:0);}}}
    if(h->m!=BLD&&q.y>-7&&(R>BRad+1.5f||(!Lg.hole&&!Lg.scar))&&leghair(q,a)){h->m=HAIR;h->ds=.10f;h->sp=0;}
    {V f=nailp(q);if(q.y<-9&&f.x>7)h->ds-=.10f*expf(-powf(fabsf(fmodf(f.z+4.06f,1.0f)-.5f)-.5f,2)*0);}
    return;}
  if(K==O_NAIL){h->m=NAIL;h->sp=.9f;h->rough=.1f;h->ds=.08f;return;}
  if(K==O_DECK){F i=floorf((p.x+400)/4.2f);h->m=WOOD;h->ds=.05f*sinf(p.x*3+1.5f*sinf(p.z*.35f+i*3)+i)+(hs((int)i,4)-.5f)*.10f+.04f;F g=fmodf(p.x+400,4.2f)-2.1f;if(fabsf(g)>1.98f)h->ds=-.35f;h->sp=.15f;return;}
  if(K==O_POST){h->m=p.y>Lg.deck+12.3f?WHT:BONE;h->ds=-.05f;return;}if(K==O_ROPE){h->m=ROPE;h->ds=.10f*sinf(p.x*4+p.y*3);return;}
  if(K>O_HAT&&K<O_HAT+3){hatm(p,K-O_HAT,h);return;}
  for(int s=0;s<2;s++)if(K>=S0+s*20&&K<S0+s*20+20){fishm(S+s,p,K-S0-s*20,h);return;}}
// ================================================================ the leaking end of the vein, straight on
static struct{F plt,net,flow,hit;}Cl;
static F rbcd(V q){F l=len(v(q.x,0,q.z));F t=len(v(l-.62f,q.y,0))-.34f;return smin(t,mx(fabsf(q.y)-.13f,l-.62f),.2f);}
static V pltc(int i,F*r){F a=i*2.39996f,q=(i+.5f)/34;F rr=3.7f*sqrtf(1-q*.985f);*r=.78f+.24f*hs(i,51);return v(cosf(a)*rr,sinf(a)*rr*.95f,.55f+.9f*(1-rr/3.8f)+.3f*hs(i,52));}
static F cmap(V p,int*K){F D=1e9;*K=0;F r=len(v(p.x,p.y,0));
  {F rel=0;if(p.z<1.2f){rel=relief(p.x*.8f+3,14-p.y*.62f+.10f*p.x,0,0,0,0)*1.1f;}else rel=.7f;F w=p.z+.6f-rel;w=smax(w,4.6f-r,.6f);UO(w*.8f,1)}
  {F tu=fabsf(r-4.35f-.12f*sinf(atan2f(p.y,p.x)*3+1))-.66f;tu=smax(tu,p.z-.95f-.30f*sinf(atan2f(p.y,p.x)*5+1),.45f);UO(tu*.9f,2)}
  {F in=smax(r-3.8f,p.z+2.6f+.2f*sinf(p.x*1.5f+T*.3f)+.2f*sinf(p.y*1.7f-T*.2f),.2f);UO(in*.8f,3)}
  F open=1-Cl.plt;
  for(int i=0;i<16;i++){F u=fmodf(i/16.f+T*.013f*Cl.flow,1);int g=(int)floorf(i/16.f+T*.013f*Cl.flow);F a=hs(i+g*16,61)*6.283f,rr=3.0f*sqrtf(hs(i+g*16,62));F zmax=mix(15,1.2f,sg(Cl.plt,.55f,.9f));F z=-3+u*(zmax+3);F sp=1+mx(0,z)*.13f;V c=v(cosf(a)*rr*sp,sinf(a)*rr*sp,z);V q=sub(p,c);F b=len(q)-1.3f;if(b>1.5f){UO(b,4);continue;}rot(&q.x,&q.y,T*.05f+i);rot(&q.y,&q.z,T*.07f*(hs(i,63)+.4f)+i*2);UO(rbcd(q)*.9f,4)}
  {F b=1e9;int n=0;for(int i=0;i<34;i++){F t0=i/34.f*.86f;F e=sg(Cl.plt,t0-.10f,t0+.05f);if(e<=0)continue;F rr;V c=pltc(i,&rr);F a=hs(i,53)*6.283f;V st=v(cosf(a)*9.5f,sinf(a)*9.5f,6+3*hs(i,54));V o=add(mul(st,1-eo(e)),mul(c,eo(e)));V q=sub(p,o);F d=len(q);if(d>rr*2+1){b=mn(b,d-rr*1.6f);continue;}F sp=0;V nq=mul(q,1/(d+.001f));for(int s=0;s<7;s++){F y=1-2*(s+.5f)/7,ra=sqrtf(1-y*y),an=s*2.4f+i;F k=nq.x*cosf(an)*ra+nq.y*y+nq.z*sinf(an)*ra;sp+=expf((k-1)*22);}{F u_=(d-rr*.80f-.62f*rr*sp)*.60f;if(u_<D){D=u_;*K=50+(i%4);}}}UO(b,5)}
  if(Cl.net>0)for(int i=0;i<26;i++){F t0=i/26.f*.7f,e=eo(sg(Cl.net,t0,t0+.3f));if(e<=0)continue;F a=i*1.17f+.4f,o=(hs(i,71)-.5f)*6.2f;V d=v(cosf(a),sinf(a),0),nn=v(-sinf(a),cosf(a),0);V A=add(mul(d,-5.6f),mul(nn,o)),B=add(mul(d,5.6f),mul(nn,o+(hs(i,72)-.5f)*2));A.z=B.z=1.0f;V E=add(A,mul(sub(B,A),e));V q=p;F rr=len(v(q.x,q.y,0));q.x+=.35f*sinf(p.y*1.1f+i*1.7f);q.y+=.35f*sinf(p.x*1.2f+i*2.3f);q.z-=1.15f*(1-rr*rr/40)+.35f*sinf(i*2.f)+Cl.hit*.8f*expf(-(q.x*q.x+q.y*q.y)/5);UO((seg3(q,A,E,.11f,.09f))*.7f,6)}
  return D;}
static void cmat(V p,V n,Hit*h){int K;cmap(p,&K);h->id=K;h->rough=.3f;if(K>=50){h->m=PLT;h->sp=.7f;h->ds=.02f+(K-52)*.03f;return;}switch(K){case 1:{F s;relief(p.x*.8f+3,14-p.y*.62f+.10f*p.x,0,&h->m,&h->ds,&s);h->ds-=.02f;if(h->m==FASC)h->ds-=.12f;h->id=1;}h->sp=.5f;break;case 2:h->m=VEIN;if(len(v(p.x,p.y,0))<4.1f&&p.z>-1)h->m=LIPC;h->sp=.9f;h->rough=.15f;h->ds=.06f;break;case 3:h->m=BLD;h->sp=.6f;h->ds=-.14f;break;case 4:h->m=RBC;h->sp=.7f;h->rough=.2f;h->ds=.04f;h->id=40+(int)(p.z*0);break;case 5:h->m=PLT;h->sp=.6f;h->ds=.02f;break;case 6:h->m=FIB;h->sp=.6f;h->ds=.10f;break;}}
