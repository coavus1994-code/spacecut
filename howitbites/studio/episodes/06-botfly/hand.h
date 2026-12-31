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
