// Shared GLSL. Everything is lit by one sun, a tiny sky cubemap, baked occlusion and at most two lamps.
export const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow; precision highp samplerCube; precision highp sampler3D;
uniform float uT, uLow, uFlood, uFront, uTop, uFogD, uExp, uStorm, uShOn; uniform vec3 uSun, uSunC, uSky, uGnd, uHz, uCam; uniform vec3 uLampP, uLampC, uFireP, uFireC;
uniform sampler2D tNoise, tFoam, tLace, tH; uniform sampler2DArray tOceanD, tOceanS; uniform vec3 uSeaA, uSeaB, uSeaF; uniform samplerCube tEnv; uniform sampler2DShadow tSh; uniform mat4 uShM; uniform sampler2D tW; uniform vec3 uWm; uniform mat4 uObjI; uniform mat4 uShips[3]; uniform vec4 uShipS[3]; uniform vec3 uWind; uniform float uSea; uniform float uUw,uSurf,uCave,uDen,uNight,uMoon; uniform sampler3D tCau;
float frontAt(float x){ return uFront + 9.*sin(x*.019+1.) + 4.*sin(x*.047+uT*.25) + 1.6*sin(x*.13-uT*.6); }
float groundAt(vec2 p){ return textureLod(tH,(p+vec2(320.5,340.5))/641.,0.).r; }
float seabed(vec2 p){ if(abs(p.x)<319.&&abs(p.y+20.)<319.) return groundAt(p); return textureLod(tW,(p-uWm.xy)/uWm.z,0.).r; }
// The waves are a loop: 64 pictures, 16 seconds, 128 metres across, made by tools/gen_swell.py. Steepness and foam are in the second set.
vec4 anim(sampler2DArray t, vec2 uv, float s){ float f=fract(s/16.)*64., a=floor(f); return mix(textureLod(t,vec3(uv,a),0.),textureLod(t,vec3(uv,mod(a+1.,64.)),0.),f-a); }
vec4 animS(vec2 uv, float s){ float f=fract(s/16.)*64., a=floor(f); return mix(texture(tOceanS,vec3(uv,a)),texture(tOceanS,vec3(uv,mod(a+1.,64.))),f-a); }
const mat2 R1=mat2(.848,.530,-.530,.848);
const mat2 R2=mat2(.454,-.891,.891,.454);
vec3 oceanDisp(vec2 p,float k){ vec3 a=(anim(tOceanD,(p+.5)/128.,uT).xyz*2.-1.)*5.; vec3 b=(anim(tOceanD,(R1*p+.16)/41.,uT*1.77).xyz*2.-1.)*1.25; b.xz=b.xz*R1; return (a+b)*k; }
`;
export const LIGHT = /* glsl */`
// ---- under water ----  uUw is 1 while the eye is below the surface; uSurf is the height of the surface above it.
vec3 sunIn(){ vec2 h=uSun.xz*.75; return vec3(h.x,sqrt(1.-dot(h,h)),h.y); } // sunlight after it bends at the surface
float day(){ return dot(uSunC,vec3(.34))*(.35+.65*smoothstep(.05,.5,uSun.y)); }
/** Sunlight left after the water above it. */
vec3 sunAt(float y){ if(uUw<.5) return vec3(1.); float d=max(uSurf-y,0.); return exp(-d*vec3(.085,.024,.019)-max(d-26.,0.)*.035); }
float cauAt(vec2 q,float t,float bias){ float a=texture(tCau,vec3(q,t),bias).r; return a*a*6.; }
/** The colour of open water in a direction. */
vec3 wcol(vec3 d){ vec3 c=mix(vec3(.012,.150,.232),vec3(.0025,.032,.074),smoothstep(.05,-.85,d.y)); c=mix(c,vec3(.060,.37,.47),pow(clamp(d.y*.5+.5,0.,1.),3.)*.9); float m=max(dot(d,sunIn()),0.); c+=vec3(.10,.24,.22)*pow(m,5.)*.55+vec3(.22,.34,.30)*pow(m,40.)*.35; float dp=max(uSurf-uCam.y,0.); return c*day()*.62*exp(-dp*vec3(.060,.030,.022)-max(dp-24.,0.)*.030)*(1.-.72*uCave)+vec3(.0035,.017,.030)*uCave; }
float shafts(vec3 d,float L){ vec3 s=sunIn(); float a=0.,m=min(L,26.); for(int i=0;i<6;i++){ float t=m*(float(i)+.6)/6.; vec3 p=uCam+d*t; float h=uSurf-p.y; if(h<0.) break; vec2 q=p.xz+s.xz/s.y*h; float n=textureLod(tCau,vec3(q*.030,uT*.045),4.2).r+textureLod(tCau,vec3(q.yx*.071,uT*.06+.4),3.6).r; a+=max(n-.70,0.)*1.5*exp(-h*.075)*smoothstep(0.,3.,t)*m; } return a/6.; }
vec3 sub(vec3 c,vec3 wp){ vec3 d=wp-uCam; float L=length(d); d/=L; float dep=max(uSurf-wp.y,0.); vec3 T=exp(-L*vec3(.120,.050,.043)); float mu=max(dot(d,sunIn()),0.); return c*T+wcol(d)*(1.-T*vec3(.8,1.,1.))+vec3(.20,.42,.40)*uSunC*shafts(d,L)*(.05+.16*pow(mu,3.))*(1.-.8*uCave); }
vec3 gX,gY; // world position derivatives, set first thing in main
float shadow(vec3 p, vec3 n){ if(uShOn<.5) return 1.; vec4 q=uShM*vec4(p+n*.14,1.); vec3 c=q.xyz*.5+.5; vec2 e=abs(c.xy-.5)*2.; float edge=max(e.x,e.y); if(edge>1.||c.z>1.) return 1.;
  float z=c.z-.0006, t=1./2048.; float s=texture(tSh,vec3(c.xy+vec2(-.7,-.4)*t,z))+texture(tSh,vec3(c.xy+vec2(.5,-.8)*t,z))+texture(tSh,vec3(c.xy+vec2(.7,.5)*t,z))+texture(tSh,vec3(c.xy+vec2(-.5,.8)*t,z)); return mix(s*.25,1.,smoothstep(.82,1.,edge)); }
vec3 amb(vec3 n){ return mix(uGnd,mix(uHz,uSky,smoothstep(-.1,1.,n.y)),smoothstep(-.9,.35,n.y)); }
vec3 tone(vec3 c){ c*=uExp; if(uNight>.01){ float l=dot(c,vec3(.22,.68,.10)); c=mix(c,l*vec3(.60,.92,1.42),uNight*.50*(1.-smoothstep(.03,.30,max(c.r,l)))); } c=mat3(.842,.0423,.0424,.0784,.8785,.0784,.0792,.0792,.8791)*c; c=clamp((log2(max(c,1e-6))+12.47393)/16.5,0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
  float l=dot(c,vec3(.2126,.7152,.0722)); c=l+(c-l)*1.42; c=pow(max(c,0.),vec3(1.30))*1.06; return clamp(c,0.,1.); }
vec3 fogc(vec3 c, vec3 wp){ if(uUw>.5) return sub(c,wp); vec3 d=wp-uCam; float L=length(d); d/=L; float mu=max(dot(d,uSun),0.); float f=1.-exp(-L*uFogD*(1.+2.*exp(-max(wp.y+14.,0.)*.12))); vec3 fc=uHz*.85+uSunC*(pow(mu,6.)*.22+pow(mu,24.)*.25)*(1.-uStorm*.55); return mix(c,fc,clamp(f,0.,.94)); }
vec3 envs(vec3 r, float rough){ r.y=max(r.y,.015); return textureLod(tEnv,r,rough*5.5).rgb; }
float gDay=1.;   // how much of the sun can get in here at all
vec3 lit(vec3 alb, vec3 n, float ro, float me, float ao, vec3 wp, vec3 gn){
  vec3 V=normalize(uCam-wp); float nv=max(dot(n,V),.02), nl=max(dot(n,uSun),0.); vec3 F0=mix(vec3(.04),alb,me); float sh=nl>0.?shadow(wp,gn)*gDay*(1.-uDen):0.; vec3 dif=alb*(1.-me);
  vec3 H=normalize(V+uSun); float a=max(ro*ro,.006), a2=a*a, nh=max(dot(n,H),0.), dn=nh*nh*(a2-1.)+1.; float D=a2/(3.1416*dn*dn), G=.25/mix(nl*nv*2.+1e-3,1.,a*.5+.1); vec3 F=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.);
  vec3 c=(dif*.3183+min(F*D*G,vec3(24.)))*nl*sh*uSunC*3.1;
  c+=dif*(amb(n)*(1.-.93*uDen)+vec3(.115,.062,.030)*uDen)*ao; vec3 dk=sunAt(wp.y); c*=dk*(1.-.8*uCave*uUw); c+=dif*vec3(.05,.24,.34)*uCave*uUw*ao; vec4 r=ro*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a004=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 AB=vec2(-1.04,1.04)*a004+r.zw;
  c+=envs(reflect(-V,n),ro)*(F0*AB.x+AB.y)*ao*min(ao*1.6,1.)*dk*(1.-.7*uUw)*mix(vec3(1.),vec3(.17,.095,.05),uDen);
  vec3 l=uLampP-wp; float d2=dot(l,l); float at=max(1.-d2/300.,0.); l*=inversesqrt(d2); vec3 h2=normalize(l+V); c+=(dif+F0*pow(max(dot(n,h2),0.),mix(90.,6.,ro))*(1.2-ro)*2.)*uLampC*max(dot(n,l)*.85+.15,0.)*at*at/(.35+d2*.22);
  l=uFireP-wp; d2=dot(l,l); at=max(1.-d2/170.,0.); l*=inversesqrt(d2); c+=dif*uFireC*max(dot(n,l)*.8+.2,0.)*at*at/(.5+d2*.3); return c; }
void tri(sampler2D ta, sampler2D tn, vec3 p, vec3 n, float sc, out vec3 a, out vec3 wn, out float h){ vec3 w=abs(n); w*=w; w*=w; w/=w.x+w.y+w.z; w*=step(.08,w); w/=w.x+w.y+w.z; vec3 q=p*sc, X=gX*sc, Y=gY*sc; a=vec3(0); wn=n; h=0.;
  if(w.x>0.){ vec3 t=textureGrad(tn,q.zy,X.zy,Y.zy).xyz; a+=textureGrad(ta,q.zy,X.zy,Y.zy).rgb*w.x; wn+=vec3(0.,-(t.y*2.-1.),t.x*2.-1.)*w.x; h+=t.z*w.x; }
  if(w.y>0.){ vec3 t=textureGrad(tn,q.xz,X.xz,Y.xz).xyz; a+=textureGrad(ta,q.xz,X.xz,Y.xz).rgb*w.y; wn+=vec3(t.x*2.-1.,0.,-(t.y*2.-1.))*w.y; h+=t.z*w.y; }
  if(w.z>0.){ vec3 t=textureGrad(tn,q.xy,X.xy,Y.xy).xyz; a+=textureGrad(ta,q.xy,X.xy,Y.xy).rgb*w.z; wn+=vec3(t.x*2.-1.,-(t.y*2.-1.),0.)*w.z; h+=t.z*w.z; } a*=a; wn=normalize(wn); }
float soak(vec3 p,float k){ return 1.-smoothstep(-.6,1.5,p.y+k*1.6-.8); }
vec3 caus(vec3 p,float s){ float d=s-p.y; if(d<.02) return vec3(0); if(uUw>.5){ vec3 r=sunIn(); vec2 q=p.xz+r.xz/r.y*d; float soft=clamp(d*.10,0.,1.6); float a=cauAt(q*.29,uT*.22,soft),b=cauAt(q.yx*vec2(.19,-.19)+.3,uT*.17,soft); float k=pow(a*b+.02,.62); return uSunC*vec3(1.,1.02,.94)*(k*1.35-.36)*smoothstep(0.,.5,d)*exp(-d*.035)*sunAt(p.y)*(1.-.85*uCave); } vec2 q=p.xz+uSun.xz/max(uSun.y,.2)*d; float a=texture(tFoam,q*.13+uT*.013).g,b=texture(tFoam,q.yx*.11-uT*.017).g; return uSunC*pow(min(a,b)*1.5,1.8)*exp(-d*.12)*smoothstep(0.,.3,d); }
float seaAt(vec3 p){ return (uFront>-9000.&&p.z<frontAt(p.x))?uFlood:uLow; }
`;
export const VHEAD = /* glsl */`
out vec3 wp, wn; out vec2 vuv; out vec4 vc; uniform float uUm, uCs;
out vec3 lp;
mat4 mm(){
#ifdef USE_INSTANCING
 return modelMatrix*instanceMatrix;
#else
 return modelMatrix;
#endif
}`;
export const V_SOLID = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col;
void main(){ mat4 M=mm(); vec4 w=M*vec4(position,1.); wp=w.xyz; lp=(uObjI*w).xyz; wn=normalize(mat3(M)*nrm); vuv=uv2*uUm; vc=vec4(col.rgb*uCs,col.a); gl_Position=projectionMatrix*viewMatrix*w; }`;
export const FH = COMMON + LIGHT + `in vec3 wp, wn, lp; in vec2 vuv; in vec4 vc; out vec4 o; uniform sampler2D tA, tN, tA2, tN2; uniform vec3 uTint; uniform float uScale, uCrust, uMoss, uAO, uRough, uMetal, uGlow, uRust, uIn;\n`;
export const F_ROCK = FH + /* glsl */`void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn); vec3 med=texture(tNoise,wp.xz*.05+wp.y*.031).rgb; vec3 a,na; float h; tri(tA,tN,wp,n,uScale,a,na,h); vec3 b,nb; float h2; tri(tA,tN,wp,n,uScale*.23,b,nb,h2);
 vec3 alb=a*(.4+1.15*dot(b,vec3(.8)))*uTint; vec3 nn=normalize(na+nb*.6-n*.6); float ro=.8, low=smoothstep(1.,-3.5,wp.y+med.r*4.-1.); float cr=smoothstep(.52,.72,med.g*.75+.30*low+(1.-h)*.18)*low*uCrust;
 #ifdef HQ
 if(cr>.02){ vec3 c,cn; float ch; tri(tA2,tN2,wp,n,.62,c,cn,ch); alb=mix(alb,c,cr); nn=normalize(mix(nn,cn,cr)); }
 #endif
 float al=smoothstep(.42,.75,med.r)*smoothstep(0.,.7,n.y)*low*(1.-cr); alb=mix(alb,vec3(.045,.075,.018),al*.7); float tp=smoothstep(.5,.8,n.y+(med.r-.5)*.7)*smoothstep(3.,8.,wp.y); alb=mix(alb,vec3(.11,.13,.045),tp*uMoss);
 float wet=soak(wp,med.r); alb*=mix(1.,.62,wet); ro=mix(ro,.46,wet*(1.-tp)); float ao=uIn*mix(1.,.10+.90*vc.a,uAO)*mix(.55,1.,smoothstep(.1,.6,h)); vec3 c=lit(alb,nn,ro,0.,ao,wp,n)+alb*caus(wp,seaAt(wp))*1.2; o=vec4(tone(fogc(c,wp)),1.); }`;
export const F_ICE = FH + /* glsl */`void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.),V=normalize(uCam-wp); vec3 a,na; float h; tri(tA,tN,wp,n,.35,a,na,h); n=normalize(mix(n,na,.30)); float f=pow(1.-max(dot(n,V),0.),3.), vein=smoothstep(.06,.0,abs(texture(tNoise,wp.xy*.35+wp.z*.27).r-.5)); vec3 al=mix(vec3(.10,.30,.44),vec3(.42,.66,.82),h*.6+vc.r*.35); al=mix(al,vec3(.80,.90,.97),smoothstep(.45,.85,n.y+(h-.5)*.5)*.8+vein*.35); vec3 c=lit(al,n,.16,0.,1.,wp,n); float th=max(dot(-n,uSun),0.); c+=vec3(.10,.42,.60)*(uSunC*(.10+.30*th)*(.4+vc.b)+amb(vec3(0,1,0))*.35)+textureLod(tEnv,reflect(-V,n),1.).rgb*(.05+.55*f); o=vec4(tone(fogc(c,wp)),1.); }`;
export const F_WOOD = FH + /* glsl */`#ifdef SHIP
float dry(float y){ vec3 q=(uObjI*vec4(cameraPosition,1.)).xyz; return step(1.45,y)*step(abs(q.x),4.4)*step(abs(q.z),16.6)*step(1.5,q.y); }
#endif
void main(){
 float dr=1.;
#ifdef SHIP
 dr-=dry(lp.y);
#endif
 gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 a=texture(tA,vuv).rgb; a*=a; vec3 t=texture(tN,vuv).xyz; vec3 med=texture(tNoise,lp.xz*.07+lp.y*vec2(.05,.08)).rgb; vec3 alb=a*vc.rgb*1.25;
 vec3 dx=dFdx(wp),dy=dFdy(wp); vec2 ux=dFdx(vuv),uy=dFdy(vuv); vec3 T=dx*uy.y-dy*ux.y,B=dy*ux.x-dx*uy.x; float il=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-14)); vec2 q=t.xy*2.-1.; vec3 nn=normalize(n+(T*q.x-B*q.y)*il*sign(ux.x*uy.y-uy.x*ux.y));
 float sunk=smoothstep(-6.,-13.,wp.y+med.r*4.); float cr=smoothstep(.60,.78,med.g*.72+.26*sunk+(1.-t.z)*.12)*smoothstep(-.5,-6.,wp.y)*uCrust;
 #ifdef HQ
 if(cr>.02){ vec3 c,cn; float ch; tri(tA2,tN2,wp,n,.75,c,cn,ch); alb=mix(alb,c*.9,cr); nn=normalize(mix(nn,cn,cr)); }
 #endif
 alb=mix(alb,alb*vec3(.55,.78,.36),smoothstep(.42,.72,med.r)*smoothstep(3.,-2.,wp.y)*.7*uCrust); 
 #ifdef SHIP
 float wet=(1.-smoothstep(1.9,2.9,lp.y+med.r*.6))*.95*dr; alb=mix(alb,alb*vec3(.5,.72,.42)+vec3(.0,.008,.004),smoothstep(2.3,1.4,lp.y+med.g*.8)*.8*step(.5,abs(lp.x))*dr);
 #else
 float wet=soak(wp,med.r)*.9;
 #endif
 alb*=mix(1.,.62,wet); float ro=mix(.8,.5,wet*smoothstep(.35,.6,med.b+.15)); float ao=uIn*mix(1.,.10+.90*vc.a,uAO)*mix(.6,1.,smoothstep(.1,.5,t.z));
 vec3 c=lit(alb,nn,ro,0.,ao,wp,n)+alb*caus(wp,seaAt(wp))*dr; o=vec4(tone(fogc(c,wp)),1.); }`;
export const F_PLAIN = FH + /* glsl */`void main(){ float ka=mix(1.,vc.a,uAO); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); 
#ifdef HELD
 vec3 m=texture(tNoise,vuv*vec2(.35,.9)).rgb; float w=.62+.16*m.r+.06*m.b; m=mix(vec3(.5),m,.25);
#else
 vec3 m=texture(tNoise,lp.xz*.9+lp.y*vec2(.61,.83)).rgb; float w=m.r*.6+m.b*.4;
#endif
 vec3 alb=uTint*vc.rgb*mix(.6,1.25,w); float ru=smoothstep(.42,.62,m.g*.7+m.r*.3)*uRust; alb=mix(alb,mix(vec3(.060,.026,.014),vec3(.17,.075,.034),m.b),ru);
 vec3 c=lit(alb,normalize(n+(m-.5)*.12*(1.-uGlow)),clamp(uRough+(.5-w)*.3,.06,1.),uMetal*(1.-ru),uIn*mix(.25,1.,ka),wp,n)*mix(.45,1.,ka)+alb*uGlow; o=vec4(tone(fogc(c,wp)),1.); }`;
/** Inside a hill: torchlight was worked out beforehand and sits in the vertex colours, daylight from the mouth in their alpha. */
export const F_DEN = FH + /* glsl */`void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 a,na; float h; tri(tA,tN,wp,n,uScale,a,na,h); vec3 b,nb; float h2; tri(tA,tN,wp,n,uScale*.21,b,nb,h2); vec3 m=texture(tNoise,wp.xz*.07+wp.y*.05).rgb; vec3 nn=normalize(na+nb*.5-n*.5);
 vec3 alb=a*(.45+1.1*dot(b,vec3(.7)))*uTint; float wet=smoothstep(.50,.70,m.g*.7+m.r*.3); alb*=mix(1.,.62,wet); float ro=mix(.82,.30,wet); vec3 t=vc.rgb*vc.rgb*5.6*(.93+.05*sin(uT*7.3+wp.x*.4)+.04*sin(uT*12.1+wp.z*.5)); float rel=clamp(1.+dot(nn-n,normalize(vec3(.2,1.,.3)))*.6,.45,1.55);
 gDay=smoothstep(.45,.95,vc.a); vec3 c=lit(alb,nn,ro,0.,vc.a*vc.a,wp,n)+alb*t*rel; vec3 V=normalize(uCam-wp); c+=t*pow(1.-max(dot(nn,V),0.),4.)*wet*.10; o=vec4(tone(fogc(c,wp)),1.); }`;
export const V_LEAF = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uSway,uUnder;
void main(){ mat4 M=mm(); vec4 w=M*vec4(position,1.); float tip=col.a; vec2 g=textureLod(tNoise,w.xz*.012-uT*vec2(.012,.03),0.).rg-.35; float f=sin(uT*3.1+w.x*1.7+w.z*1.3)*.25; float s=(uFront>-9000.&&w.z<frontAt(w.x))?uFlood:uLow; float wet=uUnder*smoothstep(0.,1.5,s-w.y);
 w.xyz+=vec3(g.x+f*.4,0.,g.y+f)*uSway*tip*tip*(1.-wet)+wet*tip*vec3(sin(uT*.9+w.x)*.2,.55,cos(uT*.7+w.z)*.25); wp=w.xyz; wn=normalize(mat3(M)*nrm); vuv=uv2; vc=vec4(col.rgb*uCs,tip); gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_LEAF = FH + /* glsl */`void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); float m=texture(tNoise,wp.xz*.04).r; vec3 alb=vc.rgb*mix(.75,1.25,m); float ao=mix(.35,1.,vc.a), sh=shadow(wp,n); vec3 V=normalize(wp-uCam);
 float d=dot(n,uSun); vec3 c=alb*uSunC*sh*(max(d,0.)+max(-d,0.)*vec3(.75,.85,.4)); c+=alb*amb(vec3(0,.6,0))*ao+uSunC*sh*pow(max(dot(reflect(V,n),uSun),0.),mix(40.,12.,uRough))*.12; c+=alb*uFireC*max(1.-distance(wp,uFireP)/9.,0.)*.3+alb*uLampC*max(1.-distance(wp,uLampP)/10.,0.)*.4; o=vec4(tone(fogc(c,wp)),1.); }`;
// Dune grass: ribbons that lean with gusts, part round your legs, and thin out softly with distance.
export const V_GRASS = COMMON + /* glsl */`in vec4 nrm,col,ia,ib; out vec3 wp,wn,vc; out vec2 at; uniform vec2 uGr;
void main(){ float t=col.a, c=cos(ia.w), s=sin(ia.w); float d=distance(ia.xz,uCam.xz); float far=smoothstep(uGr.x,uGr.x*.72,d); float k=ib.x*far, w=1.+smoothstep(10.,60.,d)*1.1; mat2 R=mat2(c,s,-s,c); vec3 p=vec3(position.x*w,position.y,position.z*w)*k; p.xz=R*p.xz; p.y+=dot(p.xz,ib.zw);
 float g=textureLod(tNoise,ia.xz*.011-uT*vec2(.030,.045),0.).r, f=sin(uT*2.6+ia.x*.9+ia.z*.7+t*1.6)*.05+sin(uT*4.3+ia.w*3.)*.02; vec2 wd=vec2(-.45,-.89)*(smoothstep(.32,.72,g)*.42+f); p.xz-=wd*t*t*k; p.y-=dot(wd,wd)*t*t*k*.5;
 vec2 a=ia.xz-uCam.xz; float q=length(a), ps=smoothstep(1.15,.25,q)*step(abs(uCam.y-1.7-ia.y),1.6); p.xz+=a/max(q,.05)*ps*.42*t*k; p.y*=1.-.55*ps*t;
 wp=ia.xyz+p; wn=normalize(vec3(R*nrm.xz,nrm.y)); wn=normalize(wn+vec3(-ib.z,1.,-ib.w)*.55); vec3 lo=vec3(dot(col.rgb,vec3(.45,.45,.1))); vc=mix(col.rgb,lo*vec3(1.42,1.10,.62),ib.y*.62); at=vec2(nrm.a,t); gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`;
export const F_GRASS = COMMON + LIGHT + /* glsl */`in vec3 wp,wn,vc; in vec2 at; out vec4 o; void main(){ vec3 n=normalize(wn), V=normalize(wp-uCam); if(!gl_FrontFacing) n=normalize(vec3(-n.x,n.y,-n.z)); float sh=shadow(wp,vec3(0.,1.,0.)), d=dot(n,uSun), b=pow(max(dot(V,uSun),0.),4.); float ao=mix(.16,1.,at.x*at.x*.6+at.x*.4);
 vec3 c=vc*uSunC*sh*(max(d*.75+.25,0.)*.92+vec3(.95,.95,.35)*(b*1.25+max(-d,0.)*.25)*at.y)*ao+vc*amb(vec3(n.x*.3,.85,n.z*.3))*ao*1.05; c+=uSunC*sh*pow(max(dot(reflect(V,n),uSun),0.),18.)*.05*at.y; c+=vc*uFireC*max(1.-distance(wp,uFireP)/9.,0.)*.45*ao+vc*uLampC*max(1.-distance(wp,uLampP)/10.,0.)*.4; o=vec4(tone(fogc(c,wp)),1.); }`;
// Cards of painted leaves: light comes through them from behind, and the mips keep their cover so far trees do not go bald.
export const F_FOLI = FH + /* glsl */`uniform sampler2D tLeaf; void main(){ vec4 t=texture(tLeaf,vuv); vec2 px=fwidth(vuv)*1024.; float lod=max(0.,.5*log2(max(dot(px,px)*.5,1e-6))); if(t.a*(1.+lod*.28)<.42) discard; vec3 n=normalize(wn); float m=texture(tNoise,wp.xz*.04).r; vec3 alb=t.rgb*t.rgb*vc.rgb*mix(.62,1.10,m); alb=mix(alb,alb*vec3(1.30,1.05,.75),smoothstep(.50,.72,m)*.45); alb=mix(vec3(dot(alb,vec3(.3,.6,.1))),alb,.86); float ao=clamp(vc.g,.25,1.1), sh=shadow(wp,n); vec3 V=normalize(wp-uCam);
#if defined(LAND)
 float lm=dot(alb,vec3(.3,.6,.1)), h1=texture(tNoise,floor(vuv*7.)*.137+floor(wp.xz*.7)*.031).r;
#if LAND==1
 alb=mix(alb*vec3(.55,.75,.80),vec3(.62,.72,.86),smoothstep(-.25,.45,n.y+(m-.5)*.8+(h1-.5)*.7));
#elif LAND==2
 if(h1>.40) discard; alb=vec3(lm)*vec3(.55,.42,.38);
#elif LAND==3
 alb*=vec3(.62,.82,.42);
#elif LAND==4
 if(h1>.52) discard; alb=vec3(lm)*mix(vec3(1.9,.85,.28),vec3(1.0,.62,.40),m);
#endif
#endif

 float d=dot(n,uSun), back=pow(max(dot(V,uSun),0.),3.); vec3 c=alb*uSunC*sh*(max(d*.85+.15,0.)+vec3(.80,.92,.30)*(max(-d,0.)*.38+back*.7)); c+=alb*amb(vec3(n.x*.4,.75,n.z*.4))*ao*1.1+uSunC*sh*pow(max(dot(reflect(V,n),uSun),0.),14.)*.05*t.g; c+=alb*uFireC*max(1.-distance(wp,uFireP)/9.,0.)*.3+alb*uLampC*max(1.-distance(wp,uLampP)/10.,0.)*.4; o=vec4(tone(fogc(c,wp)),1.); }`;
// Ship wood and paint. The vertex colour is the real surface colour; the texture only says where grain, chips and brush strokes go.
export const F_SHIP = FH + /* glsl */`uniform float uGhost,uChip; uniform vec4 uLiv; 
#ifdef SHIP
float dry(float y){ vec3 q=(uObjI*vec4(cameraPosition,1.)).xyz; return step(1.45,y)*step(abs(q.x),4.4)*step(abs(q.z),16.6)*step(1.5,q.y); }
#else
float dry(float y){ return 0.; }
#endif
void main(){ float dr=1.-dry(lp.y); gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 a=texture(tA,vuv).rgb, t=texture(tN,vuv).xyz; vec3 med=texture(tNoise,lp.xz*.09+lp.y*vec2(.06,.11)).rgb, fin=texture(tNoise,lp.zy*.31+lp.x*vec2(.17,.23)).rgb;
 vec3 dx=gX,dy=gY; vec2 ux=dFdx(vuv),uy=dFdy(vuv); vec3 T=dx*uy.y-dy*ux.y,B=dy*ux.x-dx*uy.x; float il=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-14)); vec2 q=t.xy*2.-1.;
 vec3 base=vc.rgb; float g=smoothstep(.12,.86,a.r); vec3 alb;
 float dk=0.;
 #ifdef PAINT
 { float l=dot(base,vec3(.3,.55,.15)); base=mix(base,uLiv.rgb*clamp(l*9.,.45,1.5),uLiv.a); }
 float chip=smoothstep(.0,.05,a.g-(.80+uChip+(med.b-.5)*.55-(1.-vc.a)*.10)); alb=base*mix(.80,1.16,a.b)*mix(.86,1.05,g); alb=mix(alb,alb*vec3(1.12,1.05,.92)+.012,smoothstep(.45,.8,med.g)*.5); vec3 raw=mix(vec3(.085,.045,.024),vec3(.30,.175,.088),g); alb=mix(alb,raw,chip); q*=mix(.45,1.1,chip); float ro=mix(.50,.78,chip);
 #else
 alb=mix(base*vec3(.40,.33,.32),base*vec3(1.34,1.28,1.12),g)*mix(.84,1.14,a.b); alb*=mix(vec3(1.10,1.,.86),vec3(.96,.99,1.02),smoothstep(.3,.7,med.g)); float ro=mix(.72,.56,g);
 #ifdef SHIP
 dk=smoothstep(.80,.96,n.y)*smoothstep(3.7,3.9,lp.y);
 if(dk>0.){ // scrubbed teak underfoot: even planks, fine grain, tar in the seams, paler where everyone walks
  float l=dot(base,vec3(.3,.55,.15)), v=clamp(l/.325,.55,1.35), fg=texture(tA,vuv*vec2(1.6,2.7)+vec2(.31,.17)).r, wear=smoothstep(3.6,.6,abs(lp.x))*smoothstep(.30,.62,med.r*.6+fin.g*.4);
  vec3 tk=mix(vec3(.33,.170,.078),vec3(.47,.285,.150),smoothstep(.70,1.25,v)); tk*=mix(.80,1.10,smoothstep(.15,.85,fg))*mix(.90,1.07,g); tk=mix(tk,vec3(.50,.36,.225)*mix(.88,1.06,fg),wear*.42); tk*=mix(.86,1.05,smoothstep(.25,.7,med.b));
  alb=mix(alb,tk,dk); q*=mix(1.,.55,dk); ro=mix(ro,.62-.14*wear,dk); }
 #endif
 #endif
 vec3 nn=normalize(n+(T*q.x-B*q.y)*il*sign(ux.x*uy.y-uy.x*ux.y)); float lum=dot(alb,vec3(.3,.55,.15)); alb=mix(alb,vec3(1.25,1.02,.74)*lum*1.12,smoothstep(.55,1.,n.y)*smoothstep(.35,.65,med.r)*.22*(1.-dk));
 float k=mix(1.,vc.a,uAO); alb*=mix(vec3(.50,.37,.31),vec3(1.),smoothstep(.0,.75,k)); alb*=mix(.90,1.08,fin.b);
 #ifdef SHIP
 float wet=(1.-smoothstep(1.9,3.0,lp.y+med.r*.7))*step(1.2,abs(lp.x)+abs(lp.z)*.1)*dr; float slime=smoothstep(2.5,1.7,lp.y+med.g*.9)*wet; alb=mix(alb,alb*vec3(.55,.80,.45)+vec3(.0,.010,.005),slime*.85); alb*=mix(1.,.62,wet); ro=mix(ro,.34,wet);
 #endif
 if(uGhost>.5){ float l=dot(alb,vec3(.33)); alb=mix(vec3(l),alb,.25)*vec3(.50,1.,.76)+vec3(.0,.02,.011)*smoothstep(.5,.7,med.g); }
 float ao=uIn*mix(.16,1.,k)*mix(.55,1.,smoothstep(.2,.75,t.z)); vec3 c=lit(alb,nn,ro,0.,ao,wp,n)+alb*caus(wp,seaAt(wp))*dr; if(uGhost>.5){ float e=pow(1.-abs(dot(nn,normalize(cameraPosition-wp))),2.2), r=abs(med.r+fin.g*.30-.70), v=(smoothstep(.055,.0,r)*.75+smoothstep(.20,.0,r)*.18)*(.55+.45*sin(uT*1.3+lp.z*.4+med.b*6.)); c+=vec3(.03,.66,.32)*(e*.14+v*.55); } o=vec4(tone(fogc(c,wp)),1.); }`;
// Flags: a rippling sheet; uv runs 0 to 1 from the mast to the fly.
export const V_FLAG = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uLen; float rip(vec2 q){ return sin(q.x*uLen*2.1-uT*6.2+q.y*1.7)*.62+sin(q.x*uLen*3.7-uT*8.7-q.y*2.6)*.27+sin(q.x*uLen*.9-uT*3.1)*.5; }
void main(){ mat4 M=mm(); vec4 w=M*vec4(position,1.); vec3 nz=normalize(M[2].xyz), nx=normalize(M[0].xyz); vec2 q=uv2; float A=.30*sqrt(q.x)*min(1.,uLen*.25), e=.02; w.xyz+=nz*rip(q)*A; w.y-=q.x*q.x*uLen*.10+q.x*sin(uT*2.3)*.06; float dd=(rip(q+vec2(e,0.))-rip(q))*A/(e*uLen); wp=w.xyz; lp=vec3(q,0.); wn=normalize(nz-nx*dd); vuv=q; vc=vec4(1.); gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_FLAG = FH + /* glsl */`uniform float uEmb,uAsp; uniform sampler2D tEmb; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 m=texture(tNoise,vuv*vec2(.8,.5)).rgb,k=texture(tNoise,vuv*vec2(3.1,2.)).rgb; float ed=smoothstep(.80,1.,vuv.x); if(k.r*.5+k.g*.3+m.b*.25<ed*.62-.02) discard; vec3 c=uTint*mix(.70,1.25,m.r*.6+k.b*.4); float th=sin(vuv.x*900.)*sin(vuv.y*600.); c*=1.+.05*th;
 if(uEmb>.5){ vec2 p=(vuv-vec2(.47,.5))*vec2(uAsp,1.)*1.12+.5; float s=all(lessThan(abs(p-.5),vec2(.5)))?texture(tEmb,p).r:0.; c=mix(c,vec3(.72,.66,.52)*mix(.72,1.05,k.r),s*.96); } else { float b=smoothstep(.02,.0,abs(vuv.y-.5)-.13); c=mix(c,vec3(.62,.43,.19)*mix(.8,1.1,k.r),b); }
 float hem=smoothstep(.975,.99,1.-min(vuv.x*2.,min(vuv.y,1.-vuv.y)*2.)); c*=1.-.35*hem; float d=dot(n,uSun), sh=shadow(wp,n); vec3 r=c*(uSunC*sh*(max(d,0.)+max(-d,0.)*.65)+amb(n)); o=vec4(tone(fogc(r,wp)),1.); }`;
export const V_CLOTH = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uWave;
void main(){ vec3 p=position; vuv=uv2*uUm; float k=uWave>.5?vuv.x:clamp(vuv.y/3.,0.,1.), t=uT*(uWave>.5?6.:1.7); mat4 M=mm(); vec4 w=M*vec4(p,1.); float d=sin(vuv.x*(uWave>.5?9.:5.)-t+vuv.y*2.)*k+sin(vuv.x*3.7+vuv.y*2.9-t*.63)*k*.6; w.xyz+=normalize(mat3(M)*vec3(0,0,1))*d*(uWave>.5?.16:.10); w.y-=uWave*vuv.x*vuv.x*.25; wp=w.xyz; wn=normalize(mat3(M)*nrm+vec3(0,0,cos(vuv.x*9.-t)*.3*k)); vc=col; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_CLOTH = FH + /* glsl */`uniform float uEmb; uniform sampler2D tEmb; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 m=texture(tNoise,vuv*.33).rgb,k=texture(tNoise,vuv*1.3).rgb; vec3 c=uTint*mix(.45,1.15,m.r*.7+k.g*.3); c=mix(c,vec3(.13,.12,.07),smoothstep(.55,.8,m.g)*.6);
 if(uEmb>.5){ c=uTint*mix(.7,1.25,m.r*.6+k.b*.4); vec2 p=(vuv-vec2(.45,.48))*vec2(1.62,1.)*1.10+.5; float e=all(lessThan(abs(p-.5),vec2(.5)))?texture(tEmb,p).r:0.; c=mix(c,vec3(.72,.66,.52)*mix(.75,1.05,k.r),e*.96); }
 float d=dot(n,uSun), sh=shadow(wp,n); vec3 r=c*(uSunC*sh*(max(d,0.)+max(-d,0.)*.7)+amb(n)); o=vec4(tone(fogc(r,wp)),1.); }`;
export const V_TERR = COMMON + `in vec3 nrm; out vec3 wp,wn; void main(){ wp=position; wn=nrm; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`;
export const F_TERR = COMMON + LIGHT + /* glsl */`in vec3 wp,wn; out vec4 o; uniform vec3 uIsle; uniform sampler2D tS1,tS2,tS3,tG1,tG2,tRA,tRN,tMask; uniform vec2 uHome;
void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn); float dist=distance(wp,uCam); if(dist<14.){ float k=dist*.03; gX*=min(1.,k/max(length(gX),1e-6)); gY*=min(1.,k/max(length(gY),1e-6)); }
 #ifdef ISLE
 vec3 m0=texture(tNoise,wp.xz*.03).rgb; float gy=wp.y+(m0.r-.5)*8.+(texture(tNoise,wp.xz*.21).g-.5)*1.8; vec3 m=vec3(0.,0.,smoothstep(4.6,7.8,gy)*smoothstep(.36,.52,texture(tNoise,wp.xz*.0085+.37).g*.62+m0.b*.38+wp.y*.0045));
 #else
 vec3 m=texture(tMask,(wp.xz+vec2(320.5,340.5))/641.).rgb;
 #endif
 vec3 big=texture(tNoise,wp.xz*.011).rgb, med=texture(tNoise,wp.xz*.062).rgb; float steep=1.-n.y; float gr=smoothstep(.35,.65,m.b+(med.r-.5)*.6); float rk=smoothstep(.30,.62,m.g*.55+steep*1.1+(med.b-.5)*.35); float sea=uUw*smoothstep(-1.,-3.,wp.y); rk=max(rk,sea*smoothstep(.09,.17,steep+(med.b-.5)*.14+(big.r-.5)*.10));
 vec3 alb=vec3(0),nn=n; float ro=.9,h=.5,ao=1.;
 if(rk<.98){
  // four scans of real ground: wind ripples, trodden sand, shelly foreshore, turf. Red and green tilt, blue height, alpha how pale.
  vec2 bw=(texture(tNoise,wp.xz*.0065+.21).rg-.5); vec2 p1=wp.xz+bw*2.4; float far=smoothstep(14.,75.,dist);
  vec4 s1=textureGrad(tS1,p1*.128,gX.xz*.128,gY.xz*.128), s2=textureGrad(tS2,wp.xz*.29+bw,gX.xz*.29,gY.xz*.29); float fore=smoothstep(2.3,1.1,wp.y+(med.g-.5)*1.4), trod=smoothstep(.56,.68,med.b*.55+big.g*.45+(s2.b-.5)*.10+m.r*.3-(s1.b-.5)*.08);
  #ifdef HOME
  trod=max(trod*.55,smoothstep(6.,2.5,distance(wp.xz,uHome)+(med.g-.5)*5.));
  #endif
  vec4 q=mix(s1,s2,trod); if(fore>.01){ vec4 s3=textureGrad(tS3,wp.xz*.37,gX.xz*.37,gY.xz*.37); q=mix(q,s3,fore*.85); } float str=mix(2.5,1.35,trod)*mix(1.,.45,fore)*mix(1.,.72,far);
  vec2 dq=q.xy*2.-1.; h=q.b; float g1=texture(tNoise,wp.xz*3.3).b; alb=mix(vec3(.60,.405,.205),vec3(.70,.515,.300),smoothstep(.30,.70,big.r*.6+med.g*.4))*(q.a*2.)*mix(1.,mix(.60,1.10,smoothstep(.12,.72,h)),.85-.55*far)*(.88+.24*g1)*.80; nn=normalize(n+vec3(dq.x,0.,-dq.y)*str+vec3(med.r-.5,0.,med.g-.5)*.22); ao=mix(.62,1.,smoothstep(.05,.6,h));
  // the tide line: dark weed, twigs and shell left in a wandering band
  float wy=wp.y+(big.b-.5)*1.3+(med.r-.5)*.5, wr=smoothstep(.16,.0,abs(wy-1.45))*smoothstep(.46,.60,texture(tNoise,wp.xz*2.1).r*.6+med.g*.4)*step(.5,1.-uUw); alb=mix(alb,mix(vec3(.055,.038,.022),vec3(.13,.095,.05),g1),wr*.62);
  if(gr>.01){ vec4 t1=textureGrad(tG1,wp.xz*.31,gX.xz*.31,gY.xz*.31), t2=textureGrad(tG2,wp.xz*.47+bw,gX.xz*.47,gY.xz*.47); float lush=smoothstep(.40,.62,big.g*.6+med.b*.4); vec3 tf=mix(t1.rgb*t1.rgb*vec3(.60,.62,.62),t2.rgb*t2.rgb*vec3(1.25,1.12,1.0),lush*.75+.10); float dry=smoothstep(.42,.66,big.r*.65+med.g*.35); float lm=dot(tf,vec3(.4,.5,.1)); tf=mix(tf,lm*vec3(1.42,1.14,.60),.30+.45*dry); tf=mix(tf*.82,mix(vec3(.150,.170,.046),vec3(.265,.215,.090),dry)*(.62+.76*med.r)*(.75+.5*t1.a),smoothstep(18.,80.,dist)*.62);
   float k=smoothstep(.32,.98,gr+(mix(t1.a,t2.a,lush)-h)*.5+(med.b-.5)*.25); k*=.45+.55*smoothstep(.55,.98,gr); alb=mix(alb,tf,k); nn=normalize(mix(nn,normalize(n+vec3(t1.a-.5,0.,t2.a-.5)*.35),k)); ro=mix(ro,.95,k); ao=mix(ao,mix(.55,1.,t1.a),k); gr=k;
  }
 }
 if(rk>.02){ vec3 a,na,b,nb; float h1,h2; tri(tRA,tRN,wp,n,.17,a,na,h1); tri(tRA,tRN,wp,n,.041,b,nb,h2); float moss=smoothstep(.55,.85,n.y+(med.r-.5)*.5)*smoothstep(6.,12.,wp.y)*.8; vec3 rc=mix(a*(.45+1.1*dot(b,vec3(.8))),vec3(.10,.12,.04),moss);
  #ifdef ISLE
  float bed=texture(tNoise,vec2(wp.y*.095+med.r*.35,wp.x*.004+wp.z*.004)).r, crk=texture(tNoise,vec2(wp.y*.31+med.g*.5,wp.z*.013+wp.x*.013)).g; rc*=mix(1.,mix(.78,1.18,smoothstep(.3,.7,bed))*mix(.74,1.10,smoothstep(.32,.55,crk)),smoothstep(.25,.6,steep)); rc=mix(rc,rc*vec3(.55,.80,.42),smoothstep(.52,.75,texture(tNoise,vec2((wp.x+wp.z)*.06,wp.y*.018)).g)*smoothstep(3.,9.,wp.y)*.75);
  #endif
 alb=mix(alb,rc,rk); nn=normalize(mix(nn,normalize(na+nb*.6-n*.6),rk)); ro=mix(ro,.82,rk); h=mix(h,h1,rk); ao=mix(ao,mix(.55,1.,h1),rk); }

 #ifdef ISLE
 alb*=mix(vec3(1.),uIsle,smoothstep(.0,3.,wp.y+2.)); 
 #endif
 vec3 hot=vec3(0.);
 #ifdef LAND
 { float dryk=smoothstep(.6,2.2,wp.y+(big.b-.5)*1.6+(med.r-.5)*.8), lum=dot(alb,vec3(.35,.5,.15)), g2=texture(tNoise,wp.xz*1.7).g;
 #if LAND==1
  float sn=dryk*smoothstep(.40,.66,n.y+(med.g-.5)*.45); vec3 d1=texture(tNoise,wp.xz*vec2(.09,.23)).rgb, d2=texture(tNoise,wp.xz*vec2(.55,1.3)).rgb; alb=mix(alb,vec3(lum)*vec3(.62,.86,1.12),dryk*.75); alb=mix(alb,mix(vec3(.62,.70,.82),vec3(.80,.84,.90),d1.g*.6+d2.r*.5)*(.86+.16*g2),sn); nn=normalize(mix(nn,normalize(n+vec3(d1.r-.5,0.,d1.b-.5)*.9+vec3(d2.r-.5,0.,d2.g-.5)*.45),sn)); if(sn>.5) h=.5; ro=mix(ro,.55,sn); ao=mix(ao,1.,sn); gr*=1.-sn; float sp=step(.86,texture(tNoise,wp.xz*9.).r)*step(.78,texture(tNoise,wp.zx*7.+uCam.xz*.05).g); hot+=vec3(.55,.75,1.)*sp*sn*smoothstep(22.,4.,dist)*.35;
 #elif LAND==2
  alb=mix(alb,vec3(lum)*mix(vec3(.17,.155,.155),vec3(.30,.20,.17),smoothstep(.45,.65,med.b)),dryk); vec3 c1=texture(tNoise,wp.xz*.041+med.rg*.10).rgb, c2=texture(tNoise,wp.zx*.11).rgb; float ck=abs(c1.r-.5)*1.3+abs(c2.g-.5)*.45, on=smoothstep(.40,.62,big.g*.7+c1.b*.35)*dryk*smoothstep(.55,.8,n.y); float cr=smoothstep(.085,.012,ck)*on; alb*=1.-.6*smoothstep(.16,.04,ck)*on; hot+=mix(vec3(1.4,.16,.02),vec3(2.6,1.05,.22),smoothstep(.4,1.,cr))*cr*(.75+.35*sin(uT*1.1+big.r*20.+wp.x*.2)); gr*=1.-dryk;
 #elif LAND==3
  float pd=smoothstep(.50,.56,texture(tNoise,wp.xz*.035+.3).g*.7+med.r*.35+.02)*smoothstep(.955,.985,n.y)*dryk; alb=mix(alb,alb*vec3(.50,.66,.34),dryk); alb=mix(alb,vec3(.030,.052,.012),pd); nn=normalize(mix(nn,vec3(0.,1.,0.)+vec3(texture(tNoise,wp.xz*.4+uT*.03).r-.5,0.,texture(tNoise,wp.zx*.4-uT*.02).g-.5)*.10,pd)); ro=mix(ro,.07,pd); ao=mix(ao,1.,pd); hot+=vec3(.10,.42,.05)*pd*smoothstep(.62,.80,texture(tNoise,wp.xz*.23+uT*.012).b)*.5;
 #elif LAND==4
  alb=mix(alb,vec3(lum)*vec3(.64,.60,.62),dryk*.72); alb*=mix(1.,.62+.5*smoothstep(.3,.6,med.g),dryk);
 #endif
 }
 #endif
 float wet=soak(wp,big.r)*(1.-gr); float uw=uUw*smoothstep(.0,.4,uSurf-wp.y); if(uw>.5){ wet=0.; float bare=1.-rk; vec2 rd=normalize(vec2(.8,.6)); float wob=texture(tNoise,wp.xz*.021).g*9.+texture(tNoise,wp.xz*.11).r*1.7; float ph=dot(wp.xz,rd)*7.5+wob; float fade=smoothstep(26.,5.,dist)*bare*smoothstep(.30,.55,big.b*.6+med.g*.4); float cr=sin(ph); float dh=cos(ph)*(1.-.45*cr); nn=normalize(nn-vec3(rd.x,0.,rd.y)*dh*.42*fade); ao*=mix(1.,.72+.28*smoothstep(-1.,.4,cr),fade); alb=mix(alb,alb*vec3(1.30,1.22,1.08)+.015,bare); alb*=mix(vec3(1.),vec3(.62,.74,.50),smoothstep(.50,.78,big.g*.5+med.b*.5)*.75); vec3 cr1=texture(tNoise,wp.xz*.13+wp.y*vec2(.17,.09)).rgb, cr2=texture(tNoise,wp.zx*.41+wp.y*vec2(.31,.23)).rgb; float ct=cr1.r*.6+cr2.g*.4; vec3 cru=mix(vec3(.20,.055,.085),vec3(.25,.17,.045),smoothstep(.42,.55,cr1.b)); cru=mix(cru,vec3(.05,.09,.035),smoothstep(.55,.66,cr2.r)); alb=mix(alb*vec3(.80,.84,.72)+vec3(.010,.014,.006),cru*(.55+.9*h),smoothstep(.50,.62,ct)*.85*rk*sea); ro=.92; } float fl=.16+.62*smoothstep(.34,.66,big.g*.6+med.r*.4)+.55*m.r-rk*.5-steep*3.; float film=smoothstep(fl+.05,fl-.10,h)*smoothstep(.6,1.,wet)*(1.-uw);
 alb=mix(alb,mix(vec3(dot(alb,vec3(.33))),alb,.58)*vec3(.30,.305,.31),wet); ro=mix(ro,.36+.12*h,wet); vec2 rip=texture(tNoise,wp.xz*.35+uT*vec2(.02,.05)).rg-texture(tNoise,wp.xz*.31-uT*vec2(.03,.02)).rg; vec3 fn=normalize(vec3(n.x*.25+rip.x*.05,1.,n.z*.25+rip.y*.05)); nn=normalize(mix(nn,fn,film)); ro=mix(ro,.06,film); alb*=mix(1.,.72,film); ao=mix(ao,1.,film);
 vec3 c=lit(alb,nn,ro,0.,ao,wp,n)+alb*caus(wp,seaAt(wp))*1.4*mix(1.,n.y*n.y,uw); if(uw<.5) c+=alb*vec3(1.,.72,.44)*(dot(uSunC,vec3(.34))*max(uSun.y,0.)*.20*(1.-rk*.6)*ao*max(n.y,0.)); c+=hot; o=vec4(tone(fogc(c,wp)),1.); }`;
export const V_SKY = `out vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.); gl_Position=vec4(p.xy,p.w*.999999,p.w); }`;
export const F_SKY = COMMON + LIGHT + /* glsl */`in vec3 d; out vec4 o; uniform vec3 uZen,uHs,uSc,uShade; uniform float uCover,uCube;
vec4 h4(vec3 p){ vec4 q=fract(vec4(p.xyzx)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
/** Three sizes of star on a slowly turning sky, thicker along a pale band. */
vec3 stars(vec3 e){ float a=uT*.0011; e.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*e.xz; vec3 c=vec3(0); float bd=dot(e,normalize(vec3(.62,.42,-.66))), band=exp(-bd*bd*13.); vec2 u=vec2(atan(e.x,e.z)*1.7,e.y*2.); float dust=texture(tNoise,u*.31).r*.6+texture(tNoise,u*.93+.2).g*.4; c+=mix(vec3(.10,.13,.22),vec3(.22,.18,.20),dust)*band*smoothstep(.30,.75,dust)*.16;
 for(int i=0;i<3;i++){ float s=i==0?52.:i==1?110.:210.; vec3 p=e*s,id=floor(p); vec4 h=h4(id+float(i)*17.); float th=i==0?.985:i==1?.972:.965-.05*band; if(h.x>th){ vec3 f=fract(p)-.5-(h.yzw-.5)*.5; float r=dot(f,f), m=(i==0?2.6:i==1?1.1:.55)*(.4+h.y); float tw=.75+.25*sin(uT*(2.+h.z*5.)+h.w*40.); c+=mix(vec3(.65,.78,1.),vec3(1.,.86,.68),h.z*h.z)*m*tw*exp(-r*(i==0?95.:60.)); } } return c; }
/** The moon, bigger than life the way the old painters had it, with its seas showing. */
vec3 moon(vec3 e,vec3 c){ float mu=dot(e,uSun); vec3 X=normalize(cross(vec3(0,1,0),uSun)),Y=cross(uSun,X); vec2 q=vec2(dot(e,X),dot(e,Y))/.040; float r=length(q); c+=vec3(.35,.48,.70)*uNight*(1.-uStorm)*(exp(-max(r-1.,0.)*.55)*.16+pow(max(mu,0.),90.)*.10); if(mu<0.||r>1.05) return c; float z=sqrt(max(1.-r*r,0.)); vec2 w=q*(1.+.25*(1.-z)); float m=texture(tNoise,w*.11+.37).r*.65+texture(tNoise,w*.33+.1).g*.35, k=texture(tNoise,w*.9).b; vec3 s=mix(vec3(.50,.55,.62),vec3(1.,.97,.88),smoothstep(.36,.62,m))*(.82+.3*k)*(.55+.45*z); return mix(c,s*1.75,smoothstep(1.03,.97,r)*uNight*(1.-uStorm*.9)); }
float dens(vec2 p,float l){ vec2 w=textureLod(tNoise,p*.043+.3,l).rg-.5; float v=textureLod(tNoise,p*.037+w*.05+uT*.0008,l).r*.60+textureLod(tNoise,p*.121+w*.06-uT*.0011,l).g*.27+textureLod(tNoise,p*.37+w*.1+uT*.0016,l).r*.15+textureLod(tNoise,p*1.13-uT*.0022,l).g*.07; return smoothstep(1.04-uCover,1.44-uCover,v); }
void main(){ vec3 e=normalize(d); if(uUw>.5&&uCube<.5){ o=vec4(tone(wcol(e)+vec3(.20,.42,.40)*uSunC*shafts(e,60.)*(.05+.16*pow(max(dot(e,sunIn()),0.),3.))),1.); return; } float y=max(e.y,0.),mu=max(dot(e,uSun),0.); vec3 c=mix(uHs,uZen,1.-exp(-y*3.6)); if(uNight>.01&&uCube<.5&&e.y>-.02) c+=stars(e)*uNight*uNight*smoothstep(-.02,.22,e.y)*(1.-uStorm); c+=vec3(0)+uSc*(pow(mu,5.)*.10+pow(mu,40.)*.22+pow(mu,500.)*1.4)*(1.-uStorm*.7);
 c+=(1.-uCube)*uSc*smoothstep(.99985,.99996,dot(e,uSun))*40.*(1.-uStorm)*(1.-uMoon); if(uMoon>.5&&uCube<.5) c=moon(e,c);
 if(e.y>.004){ vec2 p=e.xz/(e.y+.075)*1.15; float l=clamp(length(p)*.16-.5,0.,4.); vec2 sd=normalize(uSun.xz+1e-4)*mix(.5,1.,1.-uSun.y); float q=dens(p,l),sh=0.; for(int i=1;i<=3;i++) sh+=dens(p+sd*.2*float(i*i),l+.4)*(1.7-.3*float(i)); float li=exp(-sh*.8-q*.75),ed=exp(-q*3.2);
  vec3 a=mix(uShade*mix(1.15,.72,q),uSc*1.05+uShade*.35,clamp(li*1.5+.05,0.,1.)*(1.-uStorm*.7)); a+=uSc*(pow(mu,8.)*1.1+pow(mu,60.)*2.)*ed*(1.-uStorm*.5); float al=(1.-exp(-q*5.))*smoothstep(.004,.13,e.y); a=mix(a,uHs+uSc*pow(mu,6.)*.2,.75*exp(-e.y*9.)); c=mix(c,a,al); }
 else c=mix(c,uHs*.42,smoothstep(0.,-.2,e.y));
 o=uCube>.5?vec4(c,1.):vec4(tone(c),1.); }`;
export const V_SEA = COMMON + /* glsl */`uniform float uIsF; out vec3 wp; out vec2 px; out float hg,dep; void main(){ vec2 w=(modelMatrix*vec4(position,1.)).xz; float lv=uIsF>.5?uFlood:uLow, d=distance(w,uCam.xz); float g=seabed(w); float k=(smoothstep(-.4,9.,lv-g)*.94+.06)*uSea*(1.-smoothstep(400.,1400.,d)*.8); vec3 q=oceanDisp(w,k*(1.+uIsF*.25)); px=w; hg=q.y; wp=vec3(w.x,lv,w.y)+q; dep=wp.y-g; gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`;
export const F_SEA = COMMON + LIGHT + /* glsl */`uniform float uIsF,uClear; uniform vec4 uInk,uGlow,uGlowB; uniform vec3 uGlowK; in vec3 wp; in vec2 px; in float hg,dep; out vec4 o;
void main(){ if(uFront>-9000.){ float f=frontAt(wp.x); if(uIsF>.5?wp.z>f-34.:wp.z<f-6.) discard; } vec3 dv=uCam-wp; float dist=length(dv); vec3 V=dv/dist; float g=seabed(wp.xz); float th=max(wp.y-g,0.); if(th<.004) discard; float wake=0.; for(int i=0;i<3;i++){ vec4 S=uShipS[i]; if(S.w<.5) continue; vec3 q=(uShips[i]*vec4(wp,1.)).xyz; float t=clamp((q.z+17.)/34.,0.,1.), hw=S.y*(1.-pow(clamp((t-.60)/.42,0.,1.),2.3))*(1.-S.z*pow(clamp((.30-t)/.30,0.,1.),1.6))*clamp((q.y+.3)/1.5,0.,1.); if(abs(q.z)<17.&&abs(q.x)<hw-.09&&q.y<7.) discard; float sp=S.x, ed=max(abs(q.x)-hw,abs(q.z)-17.); wake=max(wake,(1.-smoothstep(0.,1.1,ed))*(.35+.5*sp)); float bk=-q.z-12.5; if(bk>0.&&bk<130.){ float ww=2.2+bk*.10; wake=max(wake,(1.-smoothstep(ww*.35,ww,abs(q.x)))*(1.-bk/130.)*sp*.85); wake=max(wake,(1.-smoothstep(0.,1.6+bk*.03,abs(abs(q.x)-2.4-bk*.30)))*(1.-bk/90.)*sp*.55); } float bw=q.z-7.5; if(bw>0.&&bw<9.) wake=max(wake,(1.-smoothstep(0.,1.8,abs(abs(q.x)-hw-.3)))*sp*.9); }
 vec4 a=animS(px/128.,uT),b=animS(R1*px/41.,uT*1.77),c3=animS(R2*px/12.7,uT*3.17); vec2 s1=(a.xy*2.-1.)*1.6, s2=((b.xy*2.-1.)*1.25*R1), s3=((c3.xy*2.-1.)*.62*R2)*(1.-smoothstep(60.,420.,dist)); vec2 r=s3*.45; float shal=smoothstep(0.,4.,th); vec2 s=(s1+s2)*uSea*mix(.25,1.,shal)+s3*mix(.5,1.1,shal);
 vec3 n=normalize(vec3(-s.x,1.,-s.y)); n=normalize(mix(n,vec3(0,1,0),smoothstep(120.,1300.,dist)*.6)); if(uUw>.5) n=-n; float nv=max(dot(n,V),.0);
 if(uUw>.5){ vec3 nn=normalize(n+vec3(-r.x,0.,-r.y)*.35); float cs=max(dot(nn,V),0.); float win=smoothstep(.58,.72,cs); vec3 rr=refract(-V,nn,1.33); if(dot(rr,rr)<.1) rr=-nn; vec3 up=envs(normalize(rr),.0)*vec3(.85,1.25,1.42)+vec3(.02,.09,.12)*day()+uSunC*pow(max(dot(normalize(rr),uSun),0.),220.)*14.+uSunC*pow(max(dot(normalize(rr),uSun),0.),18.)*.7; vec3 dn=reflect(-V,nn); vec3 tir=wcol(dn)*1.25+vec3(.05,.13,.13)*day()*pow(1.-abs(dn.y),3.); float fo=smoothstep(.55,.95,texture(tFoam,px/9.+uT*.006).r*.7+a.z*.6)*uSea; vec3 c=mix(tir,up,win); c=mix(c,vec3(.55,.75,.78)*day()*.8,fo*.35); o=vec4(tone(sub(c,wp)),mix(1.,.80,win)); return; }
 float path=th*(1.+.6*(1.-abs(V.y))); vec3 tr=exp(-path*vec3(.42,.12,.10));
 // Rare's own recipe: a deep colour, a second one where the wave is thin enough for light to come through, and that is the top of it.
 float top=smoothstep(-.7,3.1,hg)+smoothstep(.2,1.,a.z)*.30; vec2 vh=normalize(V.xz+1e-5); float face=clamp(dot(n.xz,vh)*1.5+.12,0.,1.), thr=pow(max(dot(-V.xz,normalize(uSun.xz+1e-5))*.5+.5,0.),3.); float gleam=clamp(top*(.50+.70*face+.60*thr)+face*(.26+.25*thr),0.,1.6);
 vec3 body=uSeaA*mix(.66,1.14,face)*mix(.78,1.,smoothstep(-2.8,.8,hg)); body=mix(body,uSeaB,clamp(gleam*.80,0.,1.)); body=mix(body,mix(uSeaA,uSeaB,.8),exp(-path*.30)*.8);
 // foam: solid on a crest that has just folded, then lace pulled out along the wind, then loose bubbles
 vec2 q=vec2(dot(px,vec2(.944,-.330)),dot(px,vec2(.330,.944))*.24)+s*vec2(.9,.35); vec3 l1=texture(tLace,q/17.+uT*vec2(.0011,-.0020),1.3).rgb,l2=texture(tLace,q.yx*vec2(1.6,.8)/6.1+uT*vec2(-.003,.002),.9).rgb,fr1=texture(tLace,px/3.4+s*.03).rgb,f1=texture(tFoam,px/13.+uT*vec2(.004,.006)).rgb;
 float sho=1.-smoothstep(0.,1.5,th); float lap=sho*(.55+.45*sin(th*5.-uT*1.7+f1.b*5.)); float churn=uIsF>.5?smoothstep(190.,30.,frontAt(wp.x)-wp.z):0.; float sea=uSea*mix(.12,1.,shal), old=clamp((a.z+b.z*.45-.10)*1.25*sea,0.,1.2), amt=clamp(old+lap*.9+churn*.85+wake,0.,1.25);
 float lace=l1.r*.80+l2.r*.42, fresh=smoothstep(.50,1.05,amt+(fr1.g-.62)*.42+(lace-.38)*.55*(1.-smoothstep(200.,800.,dist))), web=smoothstep(.95-amt*1.05,1.75-amt*1.0,lace+fresh*.35)*smoothstep(.02,.22,amt), fine=smoothstep(.22,.95,l1.r*.65+l2.r*.70)*.50*shal*sea*(.30+.70*smoothstep(-1.5,1.8,hg))*(1.-.5*uNight); float far=smoothstep(140.,700.,dist);
 float f=max(max(web*mix(.42,.80,fresh),fine),fresh*mix(fr1.g*.62+.30,.85,far)); f=mix(f*f*(1.6-.6*f),max(f,smoothstep(.1,1.2,amt)*(.10+.50*lace)),.35); f=max(f,smoothstep(.2,.8,fr1.b)*(1.-smoothstep(18.,70.,dist))*smoothstep(.05,.4,amt)*.9); f=mix(f,smoothstep(.22,1.1,amt)*.75+.06*sea,far)*(1.-smoothstep(500.,1500.,dist)*.55); f=clamp(f,0.,1.)*(1.-.35*uNight);
 float ik=0.; if(uInk.w>.002){ float e=length(wp.xz-uInk.xy)+(l1.g-.5)*26.; ik=uInk.w*(1.-smoothstep(uInk.z*.72,uInk.z,e)); body=mix(body,vec3(.0012,.0018,.0022),ik); f*=1.-.86*ik; }
 // a light somewhere under the surface, and the black shape of whatever is carrying it
 vec3 gl0=vec3(0.); if(uGlow.w>.002){ vec2 e=wp.xz-uGlow.xy+s*1.6; float r=dot(e,e)/(uGlow.z*uGlow.z); vec2 g2=wp.xz-uGlowB.xy+s*1.2; float al2=dot(g2,uGlowB.zw), ac=dot(g2,vec2(-uGlowB.w,uGlowB.z)); float bd=1.-smoothstep(.72,1.05,length(vec2(ac/(4.6-.18*max(-al2,0.)),(al2+1.5)/(al2>-1.5?9.:13.)))); gl0=uGlowK*uGlow.w*(exp(-r*5.)*2.2+exp(-r*.75)*.42)*(1.-.93*bd*smoothstep(.02,.25,r)); body=mix(body,vec3(.0004),bd*uGlow.w*.8); f*=1.-.5*uGlow.w*exp(-r); }
 nv=max(nv,.10); float fr=.02+.98*pow(1.-nv,5.); fr*=mix(.36,.28,smoothstep(60.,700.,dist)); vec3 rf=reflect(-V,n); rf.y=abs(rf.y)+.05; float ro=.16+.2*smoothstep(40.,900.,dist); vec3 refl=envs(rf,ro); vec3 H=normalize(V+uSun); float a2=pow(ro,4.),nh=max(dot(n,H),0.),dn=nh*nh*(a2-1.)+1.; vec3 spec=uSunC*min(a2/(3.14*dn*dn)*.25*(.02+.98*pow(1.-max(dot(V,H),0.),5.)),7.)*(1.8+9.*uNight);
 vec3 c=mix(body,refl*(1.-.55*ik),fr)+spec*(1.-.8*ik)+gl0*(1.-fr); vec3 fo=uSeaF*(.80+.20*dot(n,uSun)+.16*fr1.g); c=mix(c,mix(mix(uSeaB,uSeaF,.55),fo,smoothstep(.15,.75,f)),f); if(uNight>.01){ float gl=wake*(.35+.65*web)*.55+lap*.18*f; c+=vec3(.010,.20,.42)*gl*uNight*uNight*exp(-dist*.011); } float al=clamp(max(max(max(mix(smoothstep(.02,.50,th+(f1.r-.5)*.12),1.-exp(-path*(.32+.13*path))*.96,uClear*(1.-smoothstep(3.,11.,length(dv.xz)))),fr),f),ik),0.,1.)*smoothstep(0.,.10,th); o=vec4(tone(fogc(c,wp)),al); }`;
export const V_WALL = COMMON + /* glsl */`in vec2 xs; out float prof,lk,H,ty; out vec3 wp,wn;
const vec2 P[14]=vec2[14](vec2(-4.2,0.),vec2(-2.8,.06),vec2(-1.7,.26),vec2(-.95,.60),vec2(-.42,.90),vec2(-.02,1.02),vec2(.34,1.),vec2(.56,.86),vec2(.40,.72),vec2(.10,.58),vec2(-.02,.40),vec2(.05,.20),vec2(.32,.06),vec2(.95,-.03));
const vec2 Q[14]=vec2[14](vec2(-4.2,0.),vec2(-2.9,.05),vec2(-1.8,.18),vec2(-1.15,.40),vec2(-.75,.62),vec2(-.42,.78),vec2(-.12,.80),vec2(.12,.72),vec2(.34,.60),vec2(.52,.47),vec2(.72,.34),vec2(.95,.20),vec2(1.22,.07),vec2(1.55,-.03));
vec2 cr(vec2 a,vec2 b,vec2 c,vec2 d,float t){ return .5*(2.*b+(c-a)*t+(2.*a-5.*b+4.*c-d)*t*t+(3.*b-a-3.*c+d)*t*t*t); }
vec3 place(float x,float s,out vec3 inf){ float z0=frontAt(x); float g=max(groundAt(vec2(x,z0)),min(uLow,-18.)); float brk=smoothstep(.40,.66,textureLod(tNoise,vec2(x*.0031+uT*.008,.3),1.).r); float hv=.86+.28*textureLod(tNoise,vec2(x*.0023,uT*.012),1.).g; float top=uFlood+(uTop-uFlood)*hv,h=max(top-g,.6);
 float f=clamp(s,0.,.9999)*13.; int i=int(f); float t=f-float(i); int a=max(i-1,0),c1=i+1,d=min(i+2,13); vec2 c=mix(cr(P[a],P[i],P[c1],P[d],t),cr(Q[a],Q[i],Q[c1],Q[d],t),brk); float back=1.-smoothstep(0.,.30,s); float y=mix(g+c.y*h,max(uFlood,g)+c.y*h*.5,back); vec3 p=vec3(x,y,z0+c.x*h*.92);
 float n1=textureLod(tNoise,vec2(x*.014,s*.55-uT*.10),2.).r-.5,n2=textureLod(tNoise,vec2(x*.045,s*1.5-uT*.22),2.).g-.5,r=smoothstep(.25,.5,s)*h; p.z+=(n1*.30+n2*.13)*r*mix(.65,1.5,brk); p.y+=(n1*.10+n2*.09)*r*mix(.5,1.5,brk)*(1.-smoothstep(.85,1.,s)); if(back>0.) p+=oceanDisp(p.xz,.9)*back; inf=vec3(h,brk,top); return p; }
void main(){ vec3 i,j; float x=xs.x+floor(uCam.x/4.)*4.; vec3 p=place(x,xs.y,i),a=place(x+1.2,xs.y,j),b=place(x,xs.y+.02,j); wn=normalize(cross(b-p,a-p)); prof=xs.y; H=i.x; lk=i.y; ty=i.z; wp=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
export const F_WALL = COMMON + LIGHT + /* glsl */`in float prof,lk,H,ty; in vec3 wp,wn; out vec4 o; void main(){ vec3 n=normalize(wn),V=normalize(uCam-wp); if(dot(n,V)<0.) n=-n; float al=prof*H*3.4; vec2 fu=vec2(wp.x,al); vec2 q=vec2(wp.x*.085+.3*texture(tNoise,fu*.02).r,al*.030+uT*.20);
 vec3 a=texture(tFoam,q).rgb,b=texture(tFoam,q*vec2(3.1,2.2)+vec2(0.,uT*.16)).rgb,c=texture(tFoam,fu*.31+vec2(0.,uT*.5)).rgb; float hy=clamp(1.-(ty-wp.y)/H,0.,1.); float toe=smoothstep(.34,.02,hy)*smoothstep(.6,.8,prof),lip=smoothstep(.40,.47,prof)*smoothstep(.66,.52,prof); float amt=clamp(.16+toe+lip*.75+lk*smoothstep(.30,.52,prof)*.72,0.,1.); float f=smoothstep(1.-amt,1.42-amt,a.r*.55+b.g*.40+c.b*.28+.10);
 vec3 nn=normalize(n+vec3((b.r-.35)*.9+(c.b-.5)*.8,(c.b-.5)*.9+(b.g-.35)*.6,(a.g-.35)*.8)*mix(.30,1.,f)); float thin=smoothstep(.25,1.,hy); float thr=pow(max(dot(V,-uSun)*.5+.5,0.),5.); vec3 gl=vec3(.03,.42,.34); vec3 w=vec3(.003,.028,.034)*(.6+.5*length(uSunC))+gl*uSunC*.45*thr*thin*thin*(.45+.7*a.b)+gl*.13*thin; float fr=.02+.98*pow(1.-max(dot(nn,V),0.),5.); w=mix(w,envs(reflect(-V,nn),.15),fr*.7);
 vec3 fo=vec3(.80,.86,.88)*mix(.42,1.,smoothstep(.1,.8,c.b*.6+b.g*.4+a.r*.2))*(uSunC*max(dot(nn,uSun),0.)*.8+amb(nn)*1.25)+vec3(.78,.90,.92)*uSunC*.14*thr*(.25+thin); vec3 r=mix(w,fo,f); vec3 fg=fogc(r,wp); o=vec4(tone(mix(r,fg,.6)),1.); }`;
export const V_SPRAY = COMMON + /* glsl */`in vec4 sd; out vec2 q; out float al,sdv; uniform float uSz; void main(){ float crest=step(.5,sd.w), life=mix(1.9,1.7,crest), a=fract(uT/life+sd.x*7.31+sd.y*3.7), t=a*life; float x=(sd.x-.5)*440.+uCam.x*.0; x+=floor((uCam.x-x)/440.+.5)*440.; float z=frontAt(x),g=max(groundAt(vec2(x,z)),-18.); float h=uTop-g;
 vec3 p=crest>.5?vec3(x,uTop-1.5-sd.z,z+1.):vec3(x,g+1.+sd.z*2.,z+h*.55+sd.y*4.); vec3 v=vec3((sd.y-.5)*6.,4.+sd.z*5.,3.+sd.y*4.); p+=v*t+vec3(0.,-3.2,0.)*t*t; float s=mix(4.+4.*sd.y,2.+3.*sd.y,crest)*(.4+.8*a)*uSz; al=smoothstep(0.,.12,a)*(1.-a)*.8; q=position.xy; sdv=sd.x*17.+sd.z*5.; float r=sd.y*6.+a*1.5; vec2 k=mat2(cos(r),sin(r),-sin(r),cos(r))*position.xy*s; vec4 vp=viewMatrix*vec4(p,1.); vp.xy+=k; gl_Position=projectionMatrix*vp; al*=smoothstep(1.,4.,-vp.z); }`;
export const F_SPRAY = COMMON + LIGHT + /* glsl */`in vec2 q; in float al,sdv; out vec4 o; void main(){ float r=length(q)*2.; vec3 n=texture(tNoise,q*.34+sdv).rgb; float f=texture(tFoam,q*.5+sdv).b; float d=smoothstep(1.,.15,r+(n.r-.5)*1.1)*smoothstep(.30,.75,n.g*.8+f*.45)*al; if(d<.01) discard; vec3 c=vec3(.78,.88,.94)*(uSunC*.38+amb(vec3(0,1,0))*.9); o=vec4(tone(c),d); }`;
export const V_POOL = COMMON + `out vec3 wp; void main(){ vec4 w=modelMatrix*vec4(position,1.); wp=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_POOL = COMMON + LIGHT + /* glsl */`in vec3 wp; out vec4 o; uniform vec3 uGlowC; uniform float uCav; void main(){ float th=uCav>.5?1.2:wp.y-groundAt(wp.xz); if(th<.004) discard; vec2 r=texture(tNoise,wp.xz*.16+uT*vec2(.012,.02)).rg-texture(tNoise,wp.xz*.19-uT*vec2(.021,.013)).rg; vec3 n=normalize(vec3(r.x*.10,1.,r.y*.10)); vec3 V=normalize(uCam-wp); float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.); float path=th/max(abs(V.y),.25); float tr=exp(-path*.45); vec3 b=vec3(.012,.10,.10)*(.4+uSun.y*1.4)*length(uSunC)*.5; vec3 H=normalize(V+uSun); vec3 c; float al;
 if(uCav>.5){ float sp=pow(texture(tNoise,wp.xz*.9+r*2.).b,3.); float sw=texture(tNoise,wp.xz*.07+r*.6).r; c=uGlowC*(.05+.30*smoothstep(.35,.75,sw)+.45*sp)+vec3(.55,.75,.8)*fr*.25; al=.62+.3*fr; } else { c=mix(b,envs(reflect(-V,n),.05),fr)+uSunC*pow(max(dot(n,H),0.),900.)*8.; al=clamp(max(1.-tr*.92,fr),0.,1.)*smoothstep(0.,.05,th); } o=vec4(tone(uCav>.5?c:fogc(c,wp)),al); }`;
export const F_FLAME = COMMON + LIGHT + `in vec3 wp, wn; in vec2 vuv; in vec4 vc; out vec4 o; void main(){ vec3 V=normalize(uCam-wp); float f=pow(abs(dot(normalize(wn),V)),1.3); o=vec4(mix(vec3(1.,.28,.04),vec3(1.,.85,.5),f)*f*(.95+.1*sin(uT*17.)),f); }`;
export const F_BEAM = COMMON + `in vec3 wp, wn; in vec2 vuv; in vec4 vc; out vec4 o; uniform float uPow; void main(){ vec3 V=normalize(uCam-wp); float f=pow(abs(dot(normalize(wn),V)),2.2); float n=texture(tNoise,wp.xz*.05+vec2(uT*.01,wp.y*.03)).r; o=vec4(vec3(.62,.74,.86)*f*(.18+.22*n)*uPow*smoothstep(-13.,-9.,wp.y),1.); }`;
export const F_GLASS = COMMON + LIGHT + `in vec3 wp, wn; in vec2 vuv; in vec4 vc; out vec4 o; void main(){ vec3 V=normalize(uCam-wp),n=normalize(wn); float f=pow(1.-abs(dot(n,V)),3.); o=vec4(tone(envs(reflect(-V,n),.1)*f+vec3(.35,.2,.08)*.12),.12+f*.4); }`;
export const V_GULL = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col;
void main(){ vec4 w=modelMatrix*vec4(position,1.); vec3 c=modelMatrix[3].xyz; float sp=abs(dot(w.xyz-c,normalize(modelMatrix[0].xyz))); float ph=c.x*.05+c.z*.03; w.y+=sp*sp*.5*sin(uT*5.+ph)*smoothstep(-.3,.6,sin(uT*.35+ph)); wp=w.xyz; wn=normalize(mat3(modelMatrix)*nrm); vuv=uv2; vc=col; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const V_DEPTH = `void main(){
#ifdef USE_INSTANCING
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);
#else
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);
#endif
}`;
export const F_DEPTH = `out vec4 o; void main(){ o=vec4(1.); }`;
export const V_SAIL = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uSet,uFill;
vec3 cl(vec3 p,vec4 c){ float v=c.a, f=uSet; p.x*=mix(.97,1.,f); p.y-=v*c.r*uCs*13.*(.035+.965*f)-c.b*uCs*.0; float fl=sin(uT*2.6+p.x*.8+v*5.)*.10+sin(uT*6.+p.x*2.1-v*7.)*.03; p.z+=(c.g*uCs*5.*uFill*f+fl*v*f*(1.3-uFill)); p.y+=.55*(1.-pow(abs(uv2.x*2.-1.),2.))*v*v*f*uFill; if(f<.98) p.z+=(1.-f)*(.16*sin(uv2.x*40.)*.4+.22*sin(v*14.))*(1.-f); return p; }
void main(){ vec3 raw=(uObjI*modelMatrix*vec4(position,1.)).xyz; mat4 M=mm(); vec3 org=M[3].xyz; vec4 w0=M*vec4(position,1.); mat3 B=mat3(uObjI); vec3 ax=normalize(M[0].xyz),ay=normalize(M[1].xyz),az=normalize(M[2].xyz); vec3 p=vec3(0.),q=cl(p,col); float e=.04; vec4 cu=col; cu.a=min(1.,col.a+e); vec3 qv=cl(p,cu)-q; q/=length(uObjI[0].xyz); w0.xyz+=ax*q.x+ay*q.y+az*q.z; wp=w0.xyz; lp=raw; float bx=(uv2.x*2.-1.); wn=normalize(az*1.+ax*bx*uFill*.55*uSet+ay*clamp(qv.z/(abs(qv.y)+.02),-1.2,1.2)); vuv=uv2; vc=vec4(1.); gl_Position=projectionMatrix*viewMatrix*w0; }`;
export const F_SAIL = FH + /* glsl */`uniform float uEmb,uTorn,uSet; uniform sampler2D tEmb; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec2 u=vuv; vec3 m=texture(tNoise,u*vec2(.55,.7)).rgb,k=texture(tNoise,u*vec2(2.3,3.)).rgb,f=texture(tNoise,u*vec2(9.,2.)).rgb;
 if(uTorn>.5&&m.b+k.r*.35-smoothstep(.3,1.,u.y)*.35<.36) discard; float eb=min(u.x,1.-u.x); if(uSet>.5&&u.y>.985+.02*k.r&&k.g>.60) discard;
 // cloths sewn side by side: each a slightly different bolt, a doubled seam with stitches between
 float cw=fract(u.x*8.), id=floor(u.x*8.), h=fract(sin(id*12.99+uEmb*3.)*437.5); vec3 c=uTint*mix(.80,1.06,m.r*.55+k.g*.45)*mix(.93,1.05,h); c*=mix(vec3(1.03,1.,.95),vec3(.96,.99,1.03),h); float sd=min(cw,1.-cw); c*=1.-.30*smoothstep(.030,.012,sd)-.12*smoothstep(.075,.065,sd); float st=step(.55,fract(u.y*95.))*smoothstep(.010,.004,abs(sd-.055)); c*=1.-.40*st; c*=.97+.05*sin(u.x*1500.)*sin(u.y*1400.);
 // reef bands with their short ties, a dark bolt rope round the edge
 #ifndef JIB
 for(int i=0;i<2;i++){ float y=u.y-(i==0?.16:.31); c*=1.-.16*smoothstep(.014,.012,abs(y))+.10*smoothstep(.003,.001,abs(abs(y)-.012)); vec2 r=vec2((fract(u.x*16.)-.5)/16.,y-.018); float ti=smoothstep(.0016,.0008,abs(r.x+sin(y*160.+id)*.0006))*step(abs(r.y),.028); c=mix(c,vec3(.16,.115,.07),ti*.9); }
 float rim=min(min(eb*1.4,u.y),1.-u.y);
 #else
 eb=.5; float rim=vc.r*.55;
 #endif
 c=mix(c,vec3(.17,.12,.07),smoothstep(.011,.007,rim)); c*=1.-.14*smoothstep(.035,.030,rim);
 // salt, soot and rain: darker toward the foot and the leeches, a couple of sewn patches
 float dirt=smoothstep(.45,.85,m.g*.6+k.b*.25+.35*smoothstep(.55,1.,u.y)+.2*smoothstep(.12,.0,eb)); c=mix(c,c*vec3(.60,.50,.36),dirt*.62); c*=1.-.10*smoothstep(.45,.75,f.r);
 #ifndef JIB
 for(int i=0;i<2;i++){ vec2 q=abs(u-(i==0?vec2(.17,.70):vec2(.80,.45)))-(i==0?vec2(.045,.050):vec2(.038,.060)); float d=max(q.x,q.y); float a=smoothstep(.002,-.002,d); c=mix(c,uTint*vec3(.74,.66,.52)*mix(.85,1.1,k.r),a*.8*(1.-uEmb*step(1.5,uEmb)*.3)); c*=1.-.45*smoothstep(.003,.001,abs(d+.006))*step(.4,fract((u.x+u.y)*130.)); }
 #endif
 if(uEmb>.5){ vec2 p=(u-vec2(.5,.60))*vec2(1.72,1.05)*1.02; p+=.5; float s=all(lessThan(abs(p-.5),vec2(.5)))?texture(tEmb,p).r:0.; s*=1.-.30*smoothstep(.55,.75,k.r*.6+f.g*.4); c=mix(c,(uEmb>1.5?vec3(.70,.63,.50):vec3(.032,.026,.026))*mix(.8,1.2,k.g),s*.95); }
 float d=dot(n,uSun), sh=shadow(wp,n); vec3 r=c*(uSunC*sh*(max(d,0.)*.95+max(-d,0.)*.62*vec3(1.08,.98,.80))+amb(n)*1.05); r+=c*uLampC*max(1.-distance(wp,uLampP)/14.,0.)*.4; o=vec4(tone(fogc(r,wp)),1.); }`;

// ---- life under the sea ----
export const V_WEED = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uSway;
void main(){ mat4 M=mm(); vec4 w=M*vec4(position,1.); vec3 b=M[3].xyz; float h=w.y-b.y, t=col.a; float ph=b.x*.35+b.z*.27; float sw=sin(uT*.75+ph-h*.28)+.45*sin(uT*1.31+ph*1.7-h*.5); float sw2=cos(uT*.6+ph*1.3-h*.22); float k=uSway*t*sqrt(t); w.xz+=(vec2(.8,.6)*sw*.55+vec2(-.6,.8)*sw2*.3+vec2(.8,.6)*.45)*k; w.y-=k*.10*abs(sw); w.xz+=t*.035*vec2(sin(uT*2.3+w.y*4.+w.z*5.),cos(uT*2.1+w.y*3.7+w.x*5.)); wp=w.xyz; wn=normalize(mat3(M)*nrm); vuv=uv2; float v=fract(b.x*1.37+b.z*2.11); vc=vec4(col.rgb*mix(vec3(.80,.92,.85),vec3(1.22,1.10,1.),v),t); lp=vec3(h); gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_WEED = FH + /* glsl */`uniform sampler2D tLeaf; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 V=normalize(wp-uCam),s=sunIn(); float m=texture(tNoise,vuv*vec2(.5,.9)+wp.xz*.03).r, rib=1.-smoothstep(.0,.10,abs(vuv.x-.5)); vec3 alb=vc.rgb*mix(.65,1.35,m)*mix(1.,.72,rib*uRough);
 #ifdef CARD
 vec4 t=texture(tLeaf,vuv); vec2 px=fwidth(vuv)*1024.; float lod=max(0.,.5*log2(max(dot(px,px)*.5,1e-6))); if(t.a*(1.+lod*.28)<.42) discard; alb=t.rgb*t.rgb*vc.rgb*mix(.75,1.2,texture(tNoise,wp.xz*.09).r);
 #endif
 float ao=mix(.28,1.,smoothstep(0.,.55,vc.a)), sh=shadow(wp,n), d=dot(n,s);
 float thru=max(-d,0.)*.9+pow(max(dot(V,s),0.),3.)*1.1; vec3 c=alb*(uSunC*sh*(max(d,0.)*.9+.12)+caus(wp,seaAt(wp))/max(sunAt(wp.y),vec3(.02))*.8*(.4+.6*max(d,.0)))*ao+alb*vec3(1.5,1.35,.55)*uSunC*sh*thru*ao*.75+alb*amb(vec3(0,.7,0))*ao; c+=uSunC*sh*pow(max(dot(reflect(V,n),s),0.),22.)*.10*ao; c*=sunAt(wp.y)*(1.-.75*uCave); c+=alb*uLampC*max(1.-distance(wp,uLampP)/11.,0.)*.5; o=vec4(tone(fogc(max(c,0.),wp)),1.); }`;
// Coral. One texture carries the living surface: red polyps, green brain maze, blue the net of a sea fan.
export const F_REEF = FH + /* glsl */`uniform sampler2D tReef; uniform float uPat; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 V=normalize(uCam-wp), s=sunIn(); float D=distance(wp,uCam), h; vec3 alb=vc.rgb; alb*=alb*.35+.75; vec3 a=abs(n); vec2 q=a.y>max(a.x,a.z)?wp.xz:a.x>a.z?wp.zy:wp.xy;
 #ifdef FAN
 float net=texture(tReef,vuv*vec2(1.5,1.9)).b; float e=length(vec2((vuv.x-.5)*2.,(vuv.y-.55)*1.5)); if(mix(net,.6,smoothstep(9.,22.,D))<.38+.35*smoothstep(.82,1.02,e)) discard; h=net; alb*=.7+.5*net;
 #else
 vec3 t=texture(tReef,q*(uPat<.5?2.2:uPat<1.5?.95:1.7)).rgb; h=uPat<.5?t.r:uPat<1.5?t.g:t.r*.5+.3; float k=1.-smoothstep(6.,26.,D); alb*=mix(1.,mix(uPat<1.5&&uPat>.5?.28:.45,1.35,h),k); alb*=.82+.4*texture(tNoise,wp.xz*.23+wp.y*.11).r;
 #endif
 vec3 X=dFdx(wp),Y=dFdy(wp),r1=cross(Y,n),r2=cross(n,X); float dt=dot(X,r1); vec3 gr=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2); vec3 nn=normalize(n-gr/max(abs(dt),1e-7)*.012*(1.-smoothstep(3.,14.,D)));
 float ao=mix(.18,1.,vc.a), d=dot(nn,s), op=1.-.8*uCave; vec3 dk=sunAt(wp.y); vec3 c=alb*(uSunC*shadow(wp,n)*op*(max(d,0.)*.95+.18+max(-d,0.)*.22)*ao*dk+caus(wp,seaAt(wp))*op*max(n.y*.7+.35,0.)*ao+amb(nn)*ao*1.15*dk*(1.-.5*uCave)); c+=alb*uSunC*dk*op*.10*pow(1.-max(dot(n,V),0.),3.);
 vec3 l=uLampP-wp; float d2=dot(l,l),at=max(1.-d2/300.,0.); c+=alb*uLampC*max(dot(nn,l*inversesqrt(d2))*.8+.2,0.)*at*at/(.35+d2*.22); l=uFireP-wp; d2=dot(l,l); at=max(1.-d2/170.,0.); c+=alb*uFireC*max(dot(nn,l*inversesqrt(d2))*.7+.3,0.)*at*at/(.5+d2*.3); o=vec4(tone(fogc(max(c,0.),wp)),1.); }`;
// Reef rock. Vertex colour holds what was worked out beforehand: red = open sky above, green = coral crust, blue = sand on ledges, alpha = how enclosed.
export const F_RROCK = FH + /* glsl */`uniform sampler2D tReef; void main(){ gX=dFdx(wp); gY=dFdy(wp); float D=distance(wp,uCam); vec3 n=normalize(wn), s=sunIn(); vec3 med=texture(tNoise,wp.xz*.05+wp.y*.037).rgb, fin=texture(tNoise,wp.xz*.19+wp.y*vec2(.13,.17)).rgb; vec3 a,na,b,nb; float h,h2; tri(tA,tN,wp,n,.21,a,na,h); vec3 alb=a*vec3(1.05,1.,.92)*1.25; vec3 nn=normalize(na*1.2-n*.2); alb*=mix(.55,1.25,smoothstep(.2,.8,med.r*.6+fin.g*.5));
 float cr=smoothstep(.34,.60,vc.g*.75+(fin.r-.5)*.8+(med.g-.5)*.5); if(cr>.02){ vec3 w=abs(n); vec2 q=w.y>max(w.x,w.z)?wp.xz:w.x>w.z?wp.zy:wp.xy; vec3 t=texture(tReef,q*.62).rgb; float hue=med.b*1.3+fin.b*.5; vec3 c1=mix(vec3(.36,.075,.16),vec3(.50,.18,.05),smoothstep(.55,.75,hue)); c1=mix(c1,vec3(.20,.21,.055),smoothstep(.85,1.0,hue)); c1=mix(c1,vec3(.10,.24,.22),smoothstep(1.08,1.2,hue)); float pt=mix(t.r,t.g,step(.52,med.r)); pt=mix(pt,.6,smoothstep(9.,30.,D)); alb=mix(alb,c1*mix(.35,1.5,pt),cr*.88); nn=normalize(mix(nn,n+(na-n)*.5,cr*.6)); }
 float tf=smoothstep(.45,.75,vc.b+(fin.r-.5)*.5); alb=mix(alb,vec3(.46,.41,.30)*(.75+.5*fin.g),tf); nn=normalize(mix(nn,n,tf*.7));
 float sky=vc.r*vc.r, ao=mix(.05,1.,vc.a)*mix(.6,1.,h), op=1.-.55*uCave; vec3 dk=sunAt(wp.y); float nl=max(dot(nn,s),0.); vec3 c=alb*(uSunC*shadow(wp,n)*(nl*.95+.05)*sky*1.1*dk+caus(wp,seaAt(wp))*sky*max(n.y*.75+.3,0.)*1.2+amb(nn)*ao*(.16+.84*vc.r)*dk*op);
 vec3 V=normalize(uCam-wp), l=uLampP-wp; float d2=dot(l,l),at=max(1.-d2/300.,0.); l*=inversesqrt(d2); c+=(alb+.05*pow(max(dot(nn,normalize(l+V)),0.),18.))*uLampC*max(dot(nn,l)*.9+.1,0.)*at*at/(.35+d2*.20); l=uFireP-wp; d2=dot(l,l); at=max(1.-d2/480.,0.); l*=inversesqrt(d2); c+=alb*uFireC*max(dot(nn,l)*.8+.2,0.)*at*at/(.8+d2*.11); c+=alb*(1.+1.9*uCave)*mix(vec3(.02,.13,.19),vec3(.13,.05,.22),smoothstep(.38,.62,med.g))*(1.-vc.r)*(.35+.65*vc.a)*(.55+.45*nn.y*sign(.5-med.r)); o=vec4(tone(fogc(max(c,0.),wp)),1.); }`;
/** Living light: each part glows as strongly as its alpha says, breathing slowly. */
export const F_GLOW = FH + /* glsl */`void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); float p=.78+.22*sin(uT*1.1+wp.x*.7+wp.z*.9), f=1.-abs(dot(n,normalize(uCam-wp))); vec3 dk=sunAt(wp.y); float dim=mix(.45,1.25,max(uCave,1.-dot(dk,vec3(.33)))); vec3 c=vc.rgb*vc.rgb*(vc.a*vc.a*(1.1+1.3*f)*p*dim*1.5)+vc.rgb*(uSunC*.10+amb(n)*.25)*dk*(1.-.8*uCave); o=vec4(tone(fogc(c,wp)),1.); }`;
// Fish: photographs of real ones on their own shape. The body bends in a wave that grows toward the tail; rays and turtles beat their wings, whales go up and down.
export const V_FISH = COMMON + VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; in vec2 fi; uniform mat4 uDq; uniform float uAmp,uFreq,uK; void main(){ mat4 M=mm(); vec3 p=(uDq*vec4(position,1.)).xyz,n=nrm; float a=col.a, t=uT*uFreq*fi.y+fi.x;
 #ifdef FLAP
 float g=sin(t-a*1.3+p.z*uK), l=sin(t*.5); g*=.55+.45*smoothstep(-.4,.5,l); p.y+=(g+.12)*uAmp*a*a; p.x*=1.-.10*abs(g)*a; n.x-=sign(p.x)*g*uAmp*a*1.1/max(abs(p.x),.1); n=normalize(n);
 #elif defined(PULSE)
 float g=sin(t-p.y*2.); p.xz*=1.+g*uAmp*(.4+a)*step(-.05,p.y)+g*.10*a; p.x+=sin(uT*.9+p.y*5.+fi.x)*.10*a*step(p.y,0.); p.z+=cos(uT*.8+p.y*4.+fi.x)*.10*a*step(p.y,0.);
 #else
 float q=p.z*uK+t, w=(.10+a)*uAmp, s=cos(q)*w*uK;
 #ifdef VERT
 p.y+=sin(q)*w; n=normalize(vec3(n.x,n.y,n.z-n.y*s));
 #else
 p.x+=sin(q)*w; n=normalize(vec3(n.x,n.y,n.z-n.x*s));
 #endif
 #endif
vec4 w4=M*vec4(p,1.); wp=w4.xyz; lp=p; wn=normalize(mat3(M)*n); vuv=uv2; vc=col; gl_Position=projectionMatrix*viewMatrix*w4; }`;
export const F_FISH = FH + /* glsl */`uniform sampler2D tFish; uniform float uSheen; void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec3 V=normalize(uCam-wp),s=sunIn(); float sh=shadow(wp,n);
 #ifdef PULSE
 float rim=pow(1.-abs(dot(n,V)),1.6); vec3 c=vc.rgb*day()*(.5+1.4*rim)+vc.rgb*.12; o=vec4(tone(fogc(c,wp)),.30+.55*rim); return;
 #else
 vec3 T0=texture(tFish,vuv).rgb, alb=T0*T0*1.12; float L=dot(T0,vec3(.33)); vec3 X=dFdx(wp),Y=dFdy(wp),r1=cross(Y,n),r2=cross(n,X); float dt=dot(X,r1); vec3 gr=sign(dt)*(dFdx(L)*r1+dFdy(L)*r2); vec3 nn=normalize(n-gr/max(abs(dt),1e-7)*uSheen*.010/max(1.,distance(wp,uCam)*.5));
 float d=max(dot(nn,s),0.)*.92+.08; vec3 dk=sunAt(wp.y)*(1.-.75*uCave); vec3 c=alb*(uSunC*sh*d*dk+max(caus(wp,seaAt(wp)),-.3*uSunC*dk)*(1.-.75*uCave)*max(n.y*.8+.25,0.)*1.15+amb(nn)*1.15*dk); vec3 h=normalize(V+s); float spec=pow(max(dot(nn,h),0.),36.); c+=mix(vec3(.55),alb*2.,.4)*uSunC*sh*spec*uRough*dk+wcol(reflect(-V,nn))*uRough*(.10+.7*pow(1.-max(dot(n,V),0.),3.))*(.3+L);
 c+=alb*uLampC*max(1.-distance(wp,uLampP)/13.,0.)*(.35+.65*max(dot(nn,normalize(uLampP-wp)),0.)); o=vec4(tone(fogc(max(c,0.),wp)),1.);
 #endif
}`;
// Specks drifting in the light, and nothing else: they sell the thickness of the water.
// Lantern halos: one soft sprite per flame, so a lit port or a mate's ship shows from far off at night.
export const V_HALO = COMMON + /* glsl */`in vec4 pr; in vec3 lc; out vec2 q; out vec3 k; void main(){ vec4 v=viewMatrix*vec4(pr.xyz,1.); float L=-v.z; float s=(.55+.030*L)*pr.w; q=position.xy*2.; k=lc*smoothstep(1.2,4.,L)*exp(-L*.0016)*uNight*(.92+.08*sin(uT*9.+pr.x)); v.xy+=position.xy*s*2.; v.z+=.35; gl_Position=projectionMatrix*v; }`;
export const F_HALO = `precision highp float; in vec2 q; in vec3 k; out vec4 o; void main(){ float r=length(q); if(r>1.) discard; float f=1.-r; o=vec4(k*(f*f*f*.42+pow(f,14.)*1.6),1.); }`;
// Fireflies: they keep near you, over grass, after dark.
export const V_LBEAM = COMMON + `out vec3 wp,wn; out float k; void main(){ k=position.z/150.; vec4 w=modelMatrix*vec4(position,1.); wp=w.xyz; wn=mat3(modelMatrix)*normal; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const F_LBEAM = COMMON + `in vec3 wp,wn; in float k; out vec4 o; void main(){ vec3 V=normalize(uCam-wp); float f=pow(abs(dot(normalize(wn),V)),1.8); float n=texture(tNoise,wp.xz*.03+vec2(uT*.02,wp.y*.03)).r; o=vec4(vec3(1.,.82,.52)*f*(.5+.7*n)*uNight*.34*pow(1.-k,1.6),1.); }`;
export const V_FLY = COMMON + /* glsl */`in vec4 sd; out vec2 q; out float al; void main(){ vec3 B=vec3(46.,4.,46.); vec3 p=sd.xyz*B+vec3(sin(uT*.35+sd.w*40.)*1.6,sin(uT*.6+sd.w*23.)*.6,cos(uT*.31+sd.w*31.)*1.6); p.xz=uCam.xz+mod(p.xz-uCam.xz+B.xz*.5,B.xz)-B.xz*.5; float g=groundAt(p.xz); p.y=g+.3+sd.y*2.2+sin(uT*.6+sd.w*23.)*.3; vec4 v=viewMatrix*vec4(p,1.); float L=-v.z; float b=pow(max(sin(uT*(.7+sd.w*.6)+sd.w*61.),0.),4.); al=b*uNight*uNight*smoothstep(1.,3.,L)*smoothstep(23.,15.,length(p-uCam))*step(2.,g); v.xy+=position.xy*(.15+.02*L); q=position.xy*2.; gl_Position=projectionMatrix*v; }`;
export const F_FLY = `precision highp float; in vec2 q; in float al; out vec4 o; void main(){ float f=max(1.-length(q),0.); if(al<.01) discard; o=vec4(vec3(.62,1.,.22)*(f*f*.55+pow(f,8.)*2.)*al,1.); }`;
export const V_SPECK = COMMON + /* glsl */`in vec4 sd; out vec2 q; out float al; out vec3 wp; void main(){ vec3 B=vec3(16.,10.,16.); vec3 p=sd.xyz*B+vec3(sin(uT*.21+sd.w*40.)*.5+uT*.10,sin(uT*.17+sd.w*23.)*.4-uT*.03,cos(uT*.19+sd.w*31.)*.5+uT*.06); p=uCam+mod(p-uCam+B*.5,B)-B*.5; vec4 v=viewMatrix*vec4(p,1.); float L=-v.z; float s=mix(.004,.017,sd.w*sd.w*sd.w)*(1.+.25*L); v.xy+=position.xy*s; q=position.xy; al=smoothstep(.25,1.,L)*smoothstep(8.,4.,length(p-uCam))*step(p.y,uSurf-.2)*mix(.8,.35,sd.w); wp=p; gl_Position=projectionMatrix*v; }`;
export const F_SPECK = COMMON + LIGHT + /* glsl */`in vec2 q; in float al; in vec3 wp; out vec4 o; void main(){ float a=smoothstep(1.,.1,length(q)*2.)*al; if(a<.02) discard; vec3 r=sunIn(); float h=uSurf-wp.y; float k=textureLod(tCau,vec3((wp.xz+r.xz/r.y*h)*.05,uT*.05),2.).r; o=vec4(tone(sub(vec3(.55,.62,.55)*day()*(.35+k*1.3),wp))+vec3(.02,.55,.60)*uNight*step(.72,fract(k*7.+wp.x*.02))*.5,a*.62); }`;
