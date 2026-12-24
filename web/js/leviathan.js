// Bodies for the three things under the open sea: what they are made of, how their bones hang, and the arms of the biggest one.
import * as T from 'three';
import * as G from './glsl.js';
import { Dinos, V_DINO } from './dino.js';
import { V as V_ARM, limb } from './curse.js';
const V3 = T.Vector3, M4 = T.Matrix4, NN = 10;
/** Wet skin. uSkin: 0 octopus, 1 anglerfish, 2 the pale one. Numbers painted on the model: 1 tooth, 2 eye, 3 inside of a mouth, 5 fin, 7 the light. */
const F_DEEP = G.COMMON + G.LIGHT + /* glsl */`in vec3 lp,wp,wn,vc; in vec2 vm; uniform float uSkin,uFlash,uLit,uPup,uHeat; uniform vec3 uEscaP,uEscaC; out vec4 o;
void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.), gn=n, V=normalize(uCam-wp); float m=vm.x, D=length(uCam-wp), fd=smoothstep(70.,12.,D); vec3 a=vc*vc, em=vec3(0.); float ro=.24, ao=vm.y, bump=0.;
 if(uSkin>1.5&&m<.5&&lp.z>1.&&length((lp.xy-vec2(sign(lp.x)*.47,11.22))/vec2(.255,.345))<1.+.05*sin(lp.y*31.+lp.x*17.)){ o=vec4(tone(fogc(vec3(.0004),wp)),1.); return; } if(m>4.5&&m<5.5){ float r=texture(tNoise,lp.zy*.5).g; o=vec4(tone(fogc((amb(n)+uSunC*.25)*vec3(.030,.028,.032)*(.4+1.6*r)+uEscaC*uLit*.004,wp)),1.); return; } vec3 w3=abs(gn); w3/=w3.x+w3.y+w3.z; vec2 qa=w3.z>.5?lp.xy:w3.x>.5?lp.zy:lp.xz; vec3 k1=texture(tNoise,lp.xy*.11+lp.z*.07).rgb, k2=texture(tNoise,qa*.42).rgb, k3=texture(tNoise,qa*1.7+.3).rgb;
 if(m<.5||m>4.5&&m<5.5){
  if(uSkin<.5){ a*=.55+.9*k2.r; a=mix(a,a*vec3(1.6,1.25,1.1),smoothstep(.55,.75,k3.g)); bump=k3.g*.022+k2.b*.08; ro=.26+.24*k3.b; float r=smoothstep(.62,.72,k2.g); a=mix(a,vec3(.33,.22,.17),r*.35); }
  else if(uSkin<1.5){ a*=.6+.8*k2.r; bump=k3.r*.035+smoothstep(.45,.6,k2.g)*.05; ro=.20+.2*k3.b; if(m>4.5){ a=vec3(.012)*(.5+1.4*smoothstep(.4,.7,k2.b)); ro=.6; } }
  else { a*=.86+.20*k2.r; bump=k3.r*.012+smoothstep(.40,.62,texture(tNoise,lp.xy*vec2(.5,.13)).g)*.05; ro=.30; a=mix(a,a*vec3(.72,.66,.72),smoothstep(.56,.74,k1.g)*.6); } }
 else if(m<1.5){ ro=.10; a*=.8+.35*k3.r; if(uSkin>.5&&uSkin<1.5) em=vc*vc*.05*(1.+3.*uLit); }
 else if(m<2.5){ ro=.03; if(uSkin<.5){ vec3 d=normalize(lp-vec3(0.,0.,-.35)); float r=length(d.xy), an=atan(d.y,d.x); float slot=length(vec2(max(abs(d.x)-.40,0.),d.y+.06*sin(d.x*4.)))-uPup*(1.-.25*smoothstep(.1,.45,abs(d.x))); vec3 ir=mix(vec3(.62,.36,.07),vec3(.88,.72,.34),texture(tNoise,vec2(an*.9,r*.35)).r)*(.55+.75*texture(tNoise,vec2(an*3.,r*.12+.4)).g); ir*=.55+.45*smoothstep(.0,.16,slot); a=mix(vec3(.001),ir,smoothstep(0.,.035,slot)); a=mix(a,vec3(.035,.010,.010),smoothstep(.72,.80,r)); em=ir*.05*smoothstep(0.,.05,slot)*(1.-smoothstep(.70,.80,r))*(1.+6.*uHeat); }
  else if(uSkin<1.5){ a=vc*vc*.7; em=vec3(.10,.13,.12)*(.3+uLit); } else { em=vec3(.75,.78,.70)*(.10+.75*uHeat); a=vec3(.5); } }
 else if(m>5.5&&m<6.5){ o=vec4(tone(fogc(vec3(.0004),wp)),1.); return; } else if(m<3.5){ ro=.12; a*=.55+.8*k2.r; bump=k3.b*.03; }
 else { em=mix(vec3(1.,.62,.20),vec3(1.,.13,.05),uHeat)*(uLit*(6.+1.2*sin(uT*9.)*sin(uT*3.7)))+vec3(.05); a=vec3(.4); }
 if(bump>0.&&fd>0.){ vec3 X=dFdx(wp),Y=dFdy(wp),r1=cross(Y,n),r2=cross(n,X); float det=dot(X,r1); vec3 g=sign(det)*(dFdx(bump)*r1+dFdy(bump)*r2); n=normalize(abs(det)*n-g*fd); }
 vec3 c=lit(a,n,ro,0.,ao*(.5+.5*smoothstep(-.9,.4,n.y)),wp,gn); float rim=pow(1.-max(dot(n,V),0.),3.); c+=amb(n)*rim*(uSkin>1.5?.25:.20); if(uSkin>1.5&&m<.5) c+=a*(uSunC*max(dot(-gn,uSun),0.)*.22+amb(-gn)*.18);
 { vec3 L=uEscaP-wp; float l=length(L); L/=max(l,.01); float t=uLit*22./(6.+l*l); c+=uEscaC*t*(a*(.25+.75*max(dot(n,L),0.))+pow(max(dot(n,normalize(L+V)),0.),40.)*.25*step(m,4.5)); }
 c+=em; c=mix(c,vec3(1.,.72,.60),uFlash*.35); o=vec4(tone(fogc(max(c,0.),wp)),1.); }`;
/** The arm shader from the idol, thicker, with darker skin and suckers pale as milk. */
const V_BIG = V_ARM.replace('uniform vec3 uSide;', 'uniform vec3 uSide; uniform float uFat;').replace('*puls;', '*puls*uFat;');
const F_BIG = G.COMMON + G.LIGHT + /* glsl */`in vec3 wp,wn; in vec2 sk; in float ty; out vec4 o; uniform float uHit;
void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.), gn=n, V=normalize(uCam-wp); float D=length(uCam-wp), fd=smoothstep(60.,8.,D); vec2 u=vec2(sk.x*.32,sk.y*.22); vec3 a=texture(tNoise,u).rgb,b=texture(tNoise,u*3.1+.3).rgb,c3=texture(tNoise,u*9.+.6).rgb; float under=smoothstep(-.25,-.85,sin(sk.x));
 vec3 al=mix(vec3(.21,.034,.036),vec3(.050,.012,.024),smoothstep(.40,.62,a.r*.6+b.g*.4)); al=mix(al,vec3(.42,.17,.11),smoothstep(.56,.74,b.r*.6+c3.g*.45)*.7); al=mix(al,vec3(.34,.21,.17),under*.75); float ro=.42+.25*b.b; float bump=c3.g*.016+b.r*.05; if(ty>.5){ al=vec3(.30,.19,.155)*(.55+.6*b.g); ro=.36; bump=0.; }
 if(bump>0.){ vec3 X=dFdx(wp),Y=dFdy(wp),r1=cross(Y,n),r2=cross(n,X); float det=dot(X,r1); vec3 g=sign(det)*(dFdx(bump)*r1+dFdy(bump)*r2); n=normalize(abs(det)*n-g*fd); }
 vec3 k=lit(al,n,ro,0.,.55+.45*smoothstep(-.8,.5,n.y),wp,gn); k*=.72; k+=amb(n)*pow(1.-max(dot(n,V),0.),5.)*.09; k=mix(k,vec3(1.,.70,.58),uHit*.45); o=vec4(tone(fogc(k,wp)),1.); }`;

/** A body on bones you pose by hand. turn[bone] adds a turn, aim[bone] sets the whole thing in the body's own space. */
export class Body {
  constructor(dn, k, skin) {
    const w = dn.w, e = this.e = dn.geo(k), n = e.J.length; this.w = w; this.B = Array.from({ length: n * 3 }, () => new T.Vector4()); this.m = w.mk(V_DINO, F_DEEP, { uB: this.B, uQ: e.q, uSkin: skin, uFlash: 0, uLit: 0, uPup: .16, uHeat: 0, uEscaP: new V3(0, -99, 0), uEscaC: new V3(1, .62, .22) }, { side: T.DoubleSide, defines: { BONES: n } });
    this.o = new T.Mesh(e.g, this.m); this.o.matrixAutoUpdate = false; this.o.frustumCulled = false; this.o.visible = false; w.scene.add(this.o); this.R = e.J.map(() => new M4()); this.P = e.J.map(() => new V3()); this.turn = {}; this.aim = {}; for (const j of e.J) this.turn[j.n] = [0, 0, 0];
  }
  set(k, v) { this.m.uniforms[k].value = v; }
  rest(n) { return this.e.J[this.e.ix[n]].b; }
  clear() { for (const k in this.turn) this.turn[k][0] = this.turn[k][1] = this.turn[k][2] = 0; this.aim = {}; }
  /** Where a point fixed to a bone (given in the resting body) is now, in the world. */
  at(n, x, y, z) { const i = this.e.ix[n], b = this.e.J[i].b; return x === undefined ? this.P[i].clone().applyMatrix4(this.o.matrix) : new V3(x, y, z).sub(b).applyMatrix4(this.R[i]).add(this.P[i]).applyMatrix4(this.o.matrix); }
  hang(M) {
    const J = this.e.J, q = this.v ||= new V3(), eu = this.eu ||= new T.Euler(0, 0, 0, 'YXZ'), r = this.r ||= new M4(); this.o.matrix.copy(M); this.o.matrixWorldNeedsUpdate = true;
    J.forEach((j, i) => { const t = this.turn[j.n], A = this.aim[j.n]; if (j.p < 0) { this.R[i].makeRotationFromEuler(eu.set(t[0], t[1], t[2], 'YXZ')); this.P[i].copy(j.b); } else { this.P[i].copy(q.copy(j.b).sub(J[j.p].b).applyMatrix4(this.R[j.p]).add(this.P[j.p])); if (A) { if (typeof A === 'function') A(this, i); else this.R[i].copy(A); } else this.R[i].multiplyMatrices(this.R[j.p], r.makeRotationFromEuler(eu.set(t[0], t[1], t[2], 'YXZ'))); } });
    J.forEach((j, i) => { const e = this.R[i].elements, b = j.b, P = this.P[i]; for (let a = 0; a < 3; a++) this.B[i * 3 + a].set(e[a], e[4 + a], e[8 + a], P.getComponent(a) - e[a] * b.x - e[4 + a] * b.y - e[8 + a] * b.z); });
  }
  /** Bends an arm so the wrist lands on `to` (in the body's space), elbow pushed toward `pole`. */
  reach(up, low, hand, to, pole) {
    const ix = this.e.ix, a = this.rest(up), b = this.rest(low), c = this.rest(hand), l1 = a.distanceTo(b), l2 = b.distanceTo(c), d1 = b.clone().sub(a).normalize(), d2 = c.clone().sub(b).normalize(); let K = null;
    this.aim[up] = (S, i) => { const s = S.P[i], v = to.clone().sub(s), D = Math.min(Math.max(v.length(), Math.abs(l1 - l2) + .05), l1 + l2 - .02); v.normalize(); const x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), n = pole.clone().addScaledVector(v, -pole.dot(v)).normalize(); K = s.clone().addScaledVector(v, x).addScaledVector(n, h); S.R[i].makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(d1, K.clone().sub(s).normalize())); S.W = s.clone().addScaledVector(v, D); };
    this.aim[low] = (S, i) => S.R[i].makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(d2, S.W.clone().sub(K).normalize())); void ix;
  }
}
export function bodies(w) { const dn = Object.assign(new Dinos(w), { d: w.A.deep }); return { lamp: new Body(dn, 'lamp', 1), pale: new Body(dn, 'pale', 2), krak: new Body(dn, 'krak', 0) }; }
export function arms(w, n) { const g = limb(); return Array.from({ length: n }, () => { const m = new T.Mesh(g, w.mk(V_BIG, F_BIG, { uNode: Array.from({ length: NN }, () => new V3()), uSide: new V3(0, 0, 1), uHit: 0, uFat: 2.7 }, { side: T.DoubleSide })); m.frustumCulled = false; m.visible = false; m.matrixAutoUpdate = false; w.scene.add(m); return m; }); }
export const NODES = NN;
