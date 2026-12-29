#ifndef OFF
#define OFF vec2(0.,900.)
#endif
// one unbroken fall: space -> Jupiter -> cloud canyon -> through the deck -> lightning below. Units km. Local frame: x east, y north, z up, camera above the origin column.
const float R=71492., PI=3.14159265;
float VF(float v){return uGeo.z>.5?1.-v:v;}
float sat(float x){return clamp(x,0.,1.);}
float rmp(float x,float a,float b,float c,float d){return c+(clamp((x-a)/(b-a),0.,1.))*(d-c);}
float hash(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float hg(float c,float g){float k=1.+g*g-2.*g*c;return (1.-g*g)/(4.*PI*k*sqrt(k));}
vec4 B(vec3 p){return textureLod(tBase,p,0.);}
vec4 Dt(vec3 p){return textureLod(tDet,p,0.);}
// ---- the map of Jupiter around the point we fall to
vec3 planet(vec3 p){ // local point (planet centre at 0,0,-R) -> unit vector in planet axes
  vec3 n=normalize(vec3(p.xy-uCam.xy,p.z+R)); float la=uGeo.x, lo=uGeo.y; vec3 U=vec3(cos(la)*cos(lo),cos(la)*sin(lo),sin(la)),E=vec3(-sin(lo),cos(lo),0.),N=cross(U,E); return n.x*E+n.y*N+n.z*U; }
vec3 mapc(vec3 p){ vec3 q=planet(p); float lon=atan(q.y,q.x), lat=asin(clamp(q.z,-1.,1.)); vec3 c=textureLod(tMap,vec2(fract(lon/(2.*PI)+1.),VF(.5-lat/PI)),0.).rgb; return pow(c,vec3(2.2)); }
// folded filaments: colour (x) and height (y) at three sizes
vec4 SW(vec2 q){ return textureLod(tSw,q,0.); }
vec2 sw3(vec2 q,vec3 k){ q+=OFF; vec4 a=SW(q/9000.),b=SW(q.yx*vec2(1.,-1.)/2900.*vec2(.8,1.25)+vec2(.37,.11)),c=SW(q/760.+vec2(.61,.23)); return vec2(.5+(a.x-.5)*.95*k.x+(b.x-.5)*.50*k.y+(c.x-.5)*.40*k.z, (a.y*9.+a.x*7.)*k.x+(b.y*4.+b.x*3.5)*k.y+(c.y*1.5+c.x*1.5)*k.z); }
vec3 pal(float t){ vec3 a=vec3(.235,.098,.045),b=vec3(.62,.285,.095),c=vec3(.86,.62,.38),d=vec3(.95,.92,.88); return t<.38?mix(a,b,smoothstep(.0,.38,t)):t<.62?mix(b,c,smoothstep(.38,.62,t)):mix(c,d,smoothstep(.62,.88,t)); }
vec3 ground(vec3 p,float dist,vec3 sun,out float rough){
  vec3 c=mapc(p); float foot=dist*2.*uRes.z/uRes.y; vec3 k=vec3(1.-smoothstep(9.,42.,foot),1.-smoothstep(3.,14.,foot),1.-smoothstep(.8,3.6,foot)); vec2 e=normalize(sun.xy); vec2 v=sw3(p.xy,k); float d1=mix(14.,5.,k.y); d1=mix(d1,1.6,k.z); vec2 v2=sw3(p.xy+e*d1,k); rough=(v.y-v2.y)/d1*2.6;
  float lum=dot(c,vec3(.3,.55,.15)); vec3 cl=pal(sat(v.x*.98+(lum-.42)*.55)); float lo=1.-smoothstep(900.,17000.,uCam.z); c=mix(c*clamp(1.+(v.x-.5)*1.5*k.x,.3,1.8),cl,lo*.90*k.x); return c; }
// ---- the clouds
float curveh(vec2 d){return dot(d,d)/(2.*R);}
vec3 weather(vec2 q){ vec2 v=sw3(q,vec3(1.)); vec4 b=B(vec3(q*vec2(1./410.,1./330.),.55)); return vec3(smoothstep(.50,.92,v.x+(b.w-.5)*.30),b.y,v.x); }
float shape(vec3 p,float h,int lod,out float tone){
  vec4 z3=B(p/vec3(230.,230.,170.)); vec3 w=weather(p.xy+(z3.xw-.5)*vec2(70.)+vec2(p.z*.35,0.)); tone=w.z; float top=mix(5.,17.,smoothstep(.25,.6,w.y))+58.*pow(w.x,1.5); float d=0.;
  vec3 q=p+vec3(uCam.w*.6,0.,uCam.w*.25);
  vec4 b=B(vec3(q.xy/92.,q.z/78.)); float bs=b.x*.72+b.y*.28;
  if(h>-13.){                                  // sunlit deck with towers
    float pr=smoothstep(-13.,-5.,h)*(1.-smoothstep(top*.35,top,h)); float cov=pr*mix(.72,.96,w.x); d=rmp(bs,1.-cov,1.-cov+.21,0.,1.)*pr; 
    float hole=smoothstep(.60,.74,B(vec3(p.xy/540.,.83)).z)*(1.-smoothstep(4.,16.,h)); d*=1.-hole*.0; }
  if(h>8.){ float x_=abs(p.x-uCam.x+7.*sin(p.y*.03)+(b.w-.5)*40.); d*=mix(1.,smoothstep(8.,24.,x_),smoothstep(8.,20.,h)); }
  if(h<6.){                                    // columns that join the decks, and the lower water clouds
    float col=smoothstep(.30,.75,weather(p.xy+vec2(260.,90.)+(z3.yz-.5)*90.).x); col=max(col,smoothstep(.56,.70,B(vec3((p.xy+(z3.xz-.5)*80.)/330.,.27)).w*.7+z3.w*.3)); float bt=-58.+26.*smoothstep(.35,.65,w.y)+10.*w.x; float pr=max(col*smoothstep(-90.,-60.,h)*(1.-smoothstep(-6.,4.,h)),(1.-smoothstep(bt-10.,bt+6.,h))); float cov=pr*.90; d=max(d,rmp(bs,1.-cov,1.-cov+.30,0.,1.)*sat(pr*1.4)); }
  if(h<-4.){ float x_=abs(p.x-uCam.x+9.*sin(p.y*.021+p.z*.05)+(b.w-.5)*58.+(Dt(p/31.).x-.5)*22.); d*=mix(1.,smoothstep(26.,50.,x_),smoothstep(-4.,-14.,h)*(1.-smoothstep(-44.,-60.,h)*0.)*smoothstep(-66.,-50.,h)); }
  if(d<=0.) return 0.;
  if(lod<2){ vec4 e=Dt(vec3(q.xy/23.,q.z/19.)+ (b.yzw-.5)*.30); float er=lod==0? e.x*.50+Dt(q/8.1+b.yzw*.22).x*.32+Dt(q/2.9).y*.18 : e.x; float nr=1.-smoothstep(20.,110.,length(p-uCam.xyz)); if(lod==0&&nr>0.) er+=(Dt(q/1.13).x-.5)*.30*nr; d=rmp(d,er*.70,1.,0.,1.); }
  return d; }
float sigma(float h){return 2.1;}
vec3 bodyc(vec3 p,float h,float tone){ // single-scatter colour: cream tops, ochre and rust below
vec3 hi=vec3(1.,.975,.93), mid=vec3(.98,.76,.50), lo=vec3(.80,.42,.20); float k=h+(tone-.55)*52.; vec3 c=mix(mid,hi,smoothstep(2.,30.,k)); c=mix(lo,c,smoothstep(-26.,4.,k)); return mix(vec3(.62,.50,.46),c,smoothstep(-64.,-34.,h)); }
float sunT(vec3 p,vec3 s){ float t=0.,o=0.,st=.8+1.0*hash(p*3.1+uCam.w),x; for(int i=0;i<7;i++){ vec3 q=p+s*(t+st*.5); float h=q.z+curveh(q.xy-uCam.xy); if(h>80.) break; o+=shape(q,h,i<3?1:2,x)*sigma(h)*st; t+=st; st*=1.75; } return o; }
// ---- air
vec3 skyc(vec3 rd,vec3 sun,float a){ float mu=dot(rd,sun), z=max(rd.z,0.); float den=exp(-max(a,0.)/34.); float tau=den*1./(z+.035); vec3 ray=vec3(.12,.25,.47)*(1.-exp(-tau*vec3(.55,.75,1.0)))*1.15; float mie=1.-exp(-den*.10/(z+.02)); vec3 c=ray*(1.-mie*.85)+vec3(.95,.74,.52)*mie; c+=den*vec3(1.,.68,.36)*(.60*pow(sat(mu),7.)+1.6*pow(sat(mu),80.)); return c; }
vec3 fogc(vec3 rd,vec3 sun,float h){ float mu=dot(rd,sun); vec3 c=mix(vec3(.60,.58,.58),vec3(.98,.80,.56),.45+.55*sat(mu)); c+=vec3(1.,.62,.30)*.55*pow(sat(mu),6.); float dk=smoothstep(-34.,2.,h); return mix(vec3(.085,.044,.032),c,dk*dk); }
float bolt(vec3 ro,vec3 rd,vec4 L,float sd,out float tb){ // distance of the ray to a jagged channel
vec3 a=L.xyz+vec3(0,0,30.); float best=1e9; tb=1e6; vec3 a0=a; for(int i=0;i<34;i++){ float k=float(i); if(i==24) a=a0; float br=i>=24?1.:0.; if(i==9) a0=a; vec3 b=a+vec3((hash(vec3(sd,k,1.))-.5)*5.6+br*2.4,(hash(vec3(sd,k,2.))-.5)*4.,-1.5-2.4*hash(vec3(sd,k,3.))); vec3 u=b-a,w=ro-a; float Bq=dot(rd,u),C=dot(u,u),D=dot(rd,w),E=dot(u,w); float dn=C-Bq*Bq; float sc=clamp((E-Bq*D)/max(dn,1e-4),0.,1.); vec3 p=a+u*sc; float t=max(dot(p-ro,rd),0.); float d=length(ro+rd*t-p)/(t*.0009+.03)*(1.+br*1.4); if(d<best){best=d;tb=t;} a=b; } return best; }
vec3 stars(vec3 rd){ vec3 d=normalize(vec3(rd.x,rd.y*cos(1.1)-rd.z*sin(1.1),rd.y*sin(1.1)+rd.z*cos(1.1))); vec3 c=textureLod(tStar,vec2(atan(d.y,d.x)/(2.*PI)+.5,VF(.5-asin(d.z)/PI)),0.).rgb; return pow(c,vec3(2.0))*.55; }
vec3 trace(vec3 ro,vec3 rd,vec3 sun,float jit){
  float a=ro.z; vec3 col=vec3(0.); float T=1.; vec3 o=vec3(0.,0.,a+R); float b=dot(o,rd); float cc=a*(2.*R+a); float ds=b*b-cc; bool hit=ds>0.&&b<0.; float tg=hit? -b-sqrt(ds) : 1e9; if(a<0.) {hit=false;tg=1e9;}
  float near_=1.-smoothstep(500.,1700.,a);                       // volume clouds fade in while we fall
  vec3 bg;
  float Hh=max(27.,min(a*.0045,420.));                          // haze scale height, thicker from far so the edge glows
  if(hit){ vec3 p=ro+rd*tg; vec3 n=normalize(vec3(p.xy-ro.xy,p.z+R)); vec3 pl=vec3(p.xy,p.z); float ndv=0.; float ro_; vec3 al=ground(pl,tg,sun,ro_); float nl=dot(n,sun); float mu=max(dot(n,-rd),0.); float li=smoothstep(-.06,.30,nl)*pow(max(nl,0.02),.72); float sh=clamp(1.-ro_*1.5*(1.-.5*nl),.30,1.9); vec3 c=al*li*2.05*sh*mix(.70,1.,pow(mu,.45)); c*=mix(vec3(1.25,.72,.42),vec3(1.),smoothstep(.0,.42,nl));
    float lim=pow(1.-mu,5.); c=mix(c,vec3(.72,.66,.62)*li*1.25,lim*.55+.0); bg=c; 
    float fz=1.-exp(-tg/ (1500.+a*16.)); fz*=1.-smoothstep(300.,3000.,a); bg=mix(bg,fogc(rd,sun,20.)*1.02,fz); }
  else { float tm=max(-b,0.); vec3 pm=o+rd*tm; float ht=length(pm)-R; float nl=dot(normalize(pm),sun); vec3 g=vec3(0.); if(ht>-1.){ float od=exp(-max(ht,0.)/Hh); g=mix(vec3(.55,.42,.34),vec3(.42,.55,.85),smoothstep(0.,2.2,ht/Hh))*od*1.5*smoothstep(-.10,.35,nl)*(b<0.?1.:0.); } vec3 st=stars(rd)*smoothstep(60.,900.,a); vec3 s=st+g; { vec3 k=skyc(rd,sun,a); bg=mix(k+st*(1.-sat(dot(k,vec3(3.)))),s,smoothstep(120.,900.,a)); } if(a<900.) bg+=vec3(1.,.82,.58)*(smoothstep(.999955,.999972,dot(rd,sun))*60.+1.1*pow(sat(dot(rd,sun)),2600.))*(a>-5.?1.:0.); if(a<=8.) bg=mix(bg,fogc(rd,sun,a),smoothstep(8.,-6.,a)); }
  // volume
  if(near_>0.){
    float H1=82., t0=0., t1=3000.; if(a>H1){ if(rd.z>-.0005&&true){ float disc=rd.z*rd.z-2.*(a-H1)/R; if(rd.z>=0.||disc<=0.) t1=-1.; else t0=(-rd.z-sqrt(disc))*R; } else { float disc=rd.z*rd.z-2.*(a-H1)/R; if(disc<=0.) t1=-1.; else t0=(-rd.z-sqrt(disc))*R; } }
    float mu=dot(rd,sun); float ph0=mix(hg(mu,.72),hg(mu,-.18),.42)*4.*PI*.26, ph1=mix(hg(mu,.40),hg(mu,-.10),.45)*4.*PI*.30, ph2=.34; vec3 acc=vec3(0.); float t=t0; float st=1.; float fogT=1.; vec3 fcol; float ttb=0.; float tone; float bd,bt; bd=bolt(ro,rd,uL1,uL2.w+3.,bt); bool bdone=uL1.w<.02;
    t+=jit*max(.9,t0*.0062); int empty=0;
    for(int i=0;i<440;i++){ if(t>t1||T<.012) break; vec3 p=ro+rd*t; float h=p.z+curveh(p.xy-ro.xy); if(h>H1+.5&&rd.z>0.) break; if(h<-96.) {T*=.0; break;}
      st=max(.42,t*.0062); if(empty>2) st*=2.2; float d=shape(p,h,t>300.?1:0,tone)*(1.-smoothstep(1500.,2800.,t));
      // thin haze between the clouds
      float hz=(.00075*exp(-max(h,0.)/26.)+.0030*smoothstep(2.,-40.,h)*step(h,2.)); float fT=exp(-hz*st);
      if(!bdone&&t>bt){ float g=exp(-bd*.8)*46.+1.3/(1.+bd*bd*.012); col+=T*uL1.w*vec3(.80,.86,1.25)*g; bdone=true; }
      vec3 amb=mix(vec3(.15,.066,.040),mix(vec3(.46,.33,.24),vec3(.36,.47,.72),sat(h/30.)),smoothstep(-26.,16.,h));
      vec3 fl=vec3(0.); for(int k=0;k<2;k++){ vec4 L=k==0?uL1:uL2; vec3 q=L.xyz-p; float r2=dot(q,q); float w_=k==0?uL1.w:uFl.x; fl+=vec3(.70,.76,1.12)*w_*(2700./(r2+260.))*exp(-sqrt(r2)*.014); }
      if(d>.004){ empty=0; float s=d*sigma(h)*mix(.75,1.35,sat(-h/50.)); float od=sunT(p,sun); vec3 al=bodyc(p,h,tone); vec3 sc=vec3(1.,.85,.64)*3.9; float pw=1.-exp(-od*1.6-d*2.2); vec3 L=sc*(ph0*exp(-od)*mix(.62,1.,pw)+ph1*.50*exp(-od*.30)*al+ph2*.23*exp(-od*.060)*al*al); L*=smoothstep(-20.,0.,h); L+=amb*al*1.05*(1.-.45*sat(d*1.3)); L+=fl*mix(vec3(1.),al,.5); float dT=exp(-s*st); col+=T*(1.-dT)*L*al*mix(1.,1.,0.); T*=dT; }
      else empty++;
      col+=T*(1.-fT)*(fogc(rd,sun,h)+fl*.55); T*=fT; t+=st; }
    vec3 v=col+T*bg; if(T<.012) v=col; col=mix(bg,v,near_); }
  else col=bg;
  return col; }
//DEEP
vec3 shade(vec2 px,float seed){ // px in full-frame pixels
  float j1=hash(vec3(px,seed)),j2=hash(vec3(px.yx,seed+7.)),j3=hash(vec3(px,seed+13.)); vec2 u=(px+vec2(j1,j2)-.5*uRes.xy)/uRes.y*2.*uRes.z; float sh=j3-.5; vec3 ro=uCam.xyz+uVel.xyz*sh*uVel.w; ro.z=max(ro.z,uCam.z<0.?-90.:-90.); vec3 rd=normalize(uF.xyz+u.x*uX.xyz-u.y*uY.xyz); float dk=dot(uD,vec4(1.)); vec3 c=vec3(0.); if(dk<.999) c+=(1.-dk)*trace(vec3(ro),rd,normalize(uSun.xyz),fract(j2*7.13+j1)); if(dk>.001) c+=deepAll(normalize(vec3(u.x,-u.y,1.)),uCam.w+sh*uVel.w,uFl.y,j1); return c; }
