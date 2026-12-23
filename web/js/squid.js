// The one in the black water. Body, eyes and arms go by the giant squid (Architeuthis): two metres of mantle, plate-sized eyes, arms three metres long.
// How it hangs, arms out and then straight down, is the bigfin squid (Magnapinna) as the deep cameras filmed it. The two lights are the Dana squid's (Taningia).
import * as T from 'three';
import * as G from './glsl.js';
import { clamp, lerp, smooth } from './world.js';
const V3 = T.Vector3, N = 10, ARM = 3.1, TEN = 6.4, LIMBS = Array.from({ length: 10 }, (_, k) => k < 8 ? { a: (k + .5) / 8 * 6.2832, L: ARM * (.92 + .13 * ((k * 5) % 3) / 2), r: .098 } : { a: k === 8 ? -.35 : 3.49, L: TEN, r: .042, ten: true }), LAMPS = [1, 6];

const V = G.COMMON + G.VHEAD + /* glsl */`in vec3 nrm; in vec2 kind; uniform vec3 uNode[100], uBi[10]; uniform float uBeat, uGape; out float ty, along; out vec2 sk;
vec3 nd(int l,int i){ return uNode[l*10+clamp(i,0,9)]; }
void main(){ int l=int(kind.x+.5)-1; ty=kind.y; vec3 p=position,n=nrm; vc=vec4(1.); vuv=vec2(0.); lp=p;
 if(l<0){ along=0.; float m=smoothstep(-.35,-1.1,p.z)*smoothstep(-2.7,-1.7,p.z); p.xy*=1.+uBeat*.13*m; if(ty>.5&&ty<1.5) p.y+=sin(p.z*5.-uT*2.6)*.10*smoothstep(.12,.55,abs(p.x)); if(ty>3.5&&ty<4.5) p.y+=sign(p.y-.0)*uGape*.035; vec4 w=modelMatrix*vec4(p,1.); wp=w.xyz; wn=normalize(mat3(modelMatrix)*n); sk=vec2(atan(position.y,position.x),position.z); }
 else { float s=clamp(p.x,0.,1.); along=s; float f=s*9.; int i=int(min(f,8.999)); float t=f-float(i); vec3 a=nd(l,i-1),b=nd(l,i),c=nd(l,i+1),d=nd(l,i+2); if(i==0) a=2.*b-c; if(i==8) d=2.*c-b; float t2=t*t,t3=t2*t;
  vec3 q=(a*(1.-3.*t+3.*t2-t3)+b*(4.-6.*t2+3.*t3)+c*(1.+3.*t+3.*t2-3.*t3)+d*t3)/6., tn=normalize((a*(-1.+2.*t-t2)+b*(-4.*t+3.*t2)+c*(1.+2.*t-3.*t2)+d*t2)*.5+vec3(1e-5)); vec3 bi=uBi[l]; bi=normalize(bi-tn*dot(bi,tn)+vec3(0.,1e-4,0.)); vec3 up=cross(bi,tn); wp=q+bi*p.y+up*p.z; wn=normalize(tn*n.x+bi*n.y+up*n.z); sk=vec2(atan(p.z,p.y),s*3.); }
 gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`;
const F = G.FH + /* glsl */`in float ty, along; in vec2 sk; uniform float uMood, uHit, uLit, uFade; uniform vec3 uEye;
void main(){ vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.), V=normalize(uCam-wp), s=sunIn(); vec3 dk=sunAt(wp.y); float gl=0., ro=.5; vec3 alb;
 vec2 u=vec2(sk.x*.16,sk.y*.42); float n1=texture(tNoise,u).r, n2=texture(tNoise,u*3.7+.31).g, n3=texture(tNoise,u*11.+.7).b, dots=smoothstep(.56,.72,n3*.7+n2*.35);
 vec3 red=mix(vec3(.165,.026,.022),vec3(.060,.009,.012),dots), silver=vec3(.30,.235,.215);
 alb=mix(red,silver,smoothstep(.55,.90,n1*.75+n2*.35)*.6); alb=mix(alb,vec3(.40,.34,.31),smoothstep(.73,.82,n2*.6+n1*.5)*.6);
 float wave=.5+.5*sin(sk.y*3.-uT*mix(.7,6.,uMood)+n1*3.); alb*=mix(.62,1.25,wave*wave*mix(.5,1.,uMood)+.2);
 if(ty>1.5&&ty<2.5){ alb=vec3(.42,.34,.30); }                                   // suckers
 else if(ty>2.5&&ty<3.5){                                                       // the eye: a thin bright iris round a pupil like a hole
  float c=lp.x*sign(lp.x)*1.; vec3 q=(lp-vec3(sign(lp.x)*uEye.x,uEye.yz))/.150; float r=length(q.yz); ro=.05; float an=atan(q.z,q.y); vec3 ir=mix(vec3(.62,.50,.24),vec3(.75,.78,.72),texture(tNoise,vec2(an*.5,r*.4)).r)*(.65+.5*texture(tNoise,vec2(an*2.,.3)).g); alb=mix(vec3(.004),ir,smoothstep(.50,.54,r)); alb=mix(alb,vec3(.05,.012,.010),smoothstep(.80,.90,r)); gl=(1.-smoothstep(.46,.53,r))*.10; }
 else if(ty>3.5&&ty<4.5){ alb=vec3(.022,.014,.010); ro=.12; }                   // beak
 else if(ty>4.5){ float p=.75+.25*sin(uT*1.7+wp.x); vec3 c=vec3(.35,.95,1.)*(2.2+3.*max(dot(n,V),0.))*uLit*p+vec3(.5,.45,.4)*.05; o=vec4(tone(fogc(c,wp)),1.); return; }
 float df=max(dot(n,s),0.)*.9+.10, rim=pow(1.-max(dot(n,V),0.),3.); vec3 c=alb*(uSunC*df*dk+amb(n)*1.3*dk+max(caus(wp,seaAt(wp)),-.3*uSunC*dk)*max(n.y,0.)); vec3 h=normalize(V+s); c+=uSunC*dk*pow(max(dot(n,h),0.),40.)*(.6-ro*.6)+wcol(reflect(-V,n))*(.10+.8*rim)*(ro<.2?1.2:.55);
 vec3 Lv=uLampP-wp; float ld=length(Lv); Lv/=max(ld,.01); float la=max(1.-ld/15.,0.)*mix(.30,1.,smoothstep(.8,5.,ld)); c+=alb*uLampC*la*(.25+.75*max(dot(n,Lv),0.)); c+=uLampC*la*pow(max(dot(n,normalize(Lv+V)),0.),ro<.2?200.:26.)*(ro<.2?1.4:.35); c+=vec3(.55,.75,.60)*gl*(length(uLampC)*la*1.6+.35); c+=alb*vec3(.10,.30,.34)*uLit*.35*(.4+rim); c=mix(c,vec3(1.1,.75,.7),uHit*.55);
 o=vec4(tone(fogc(max(c,0.),wp)),1.); if(uFade<1.&&texture(tNoise,gl_FragCoord.xy/97.).r>uFade*1.4-.2) discard; }`;

function shape() {
  const P = [], M = [], K = [], I = [], v = (x, y, z, a, b, c, l, t) => { P.push(x, y, z); M.push(a, b, c); K.push(l, t); return P.length / 3 - 1; }, grid = (nu, nv, f) => { const b = P.length / 3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) f(i / nu, j / nv); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = b + j * (nu + 1) + i, c = a + nu + 1; I.push(a, a + 1, c, a + 1, c + 1, c); } };
  const mix = (l, z) => { let i = 0; while (i < l.length - 2 && z > l[i + 1][0]) i++; const a = l[i], b = l[i + 1], t = clamp((z - a[0]) / (b[0] - a[0]), 0, 1), k = t * t * (3 - 2 * t); return a[1] + (b[1] - a[1]) * k; };
  const lathe = (l, nz, sx, sy, t, y0 = 0) => { const z0 = l[0][0], z1 = l.at(-1)[0]; grid(22, nz, (u, w) => { const z = lerp(z0, z1, w), r = mix(l, z), a = u * 6.28318, dr = (mix(l, z + .01) - mix(l, z - .01)) / .02, q = Math.hypot(1, dr); v(Math.cos(a) * r * sx, Math.sin(a) * r * sy + y0, z, Math.cos(a) / q, Math.sin(a) / q, -dr / q, 0, t); }); };
  lathe([[-2.72, .004], [-2.55, .06], [-2.2, .19], [-1.7, .335], [-1.15, .40], [-.7, .395], [-.42, .37], [-.36, .345], [-.33, .27], [-.30, .22]], 44, 1, .95, 0);                    // mantle, with the lip of its collar
  lathe([[-.50, .20], [-.30, .225], [-.08, .262], [.10, .245], [.26, .205], [.42, .165], [.50, .04]], 20, 1.0, .88, 0);   // head
  lathe([[-.46, .05], [-.30, .115], [-.12, .10], [.06, .075], [.065, .05]], 8, 1, .8, 0, -.235);                          // funnel
  for (const s of [-1, 1]) { grid(12, 12, (u, w) => { const a = u * 6.28318, b = w * Math.PI, x = Math.sin(b) * Math.cos(a), y = Math.sin(b) * Math.sin(a), z = Math.cos(b); v(s * .205 + z * s * .118, .035 + x * .150, -.03 + y * .150, z * s, x, y, 0, 3); }); grid(18, 4, (u, w) => { const a = u * 6.28318, b = w * 6.28318 * .5 - .3, R = .150 + Math.cos(b) * .026; v(s * (.208 + Math.sin(b) * .055), .035 + Math.cos(a) * R, -.03 + Math.sin(a) * R, s * Math.sin(b), Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), 0, 0); }); }
  for (const s of [-1, 1]) grid(8, 14, (u, w) => { const z = lerp(-2.70, -1.72, w), e = Math.sin(Math.PI * Math.pow(w, .8)) * .50; v(s * (mix([[-2.72, .0], [-2.2, .17], [-1.7, .30]], z) + u * e), .05 * (1 - u), z - u * .06, 0, 1, 0, 0, 1); });   // fins at the tail
  for (const s of [-1, 1]) grid(8, 8, (u, w) => { const a = u * Math.PI, b = w * 1.45, r = .085 * Math.cos(b); v(Math.cos(a) * r, s * Math.sin(a) * r * .9, .44 + Math.sin(b) * .13, Math.cos(a), s * Math.sin(a), .4, 0, 4); });   // beak
  LIMBS.forEach((m, k) => {
    const R = s => m.ten ? m.r * (1 - .35 * s) * (1 + 1.5 * smooth(.86, .92, s) * smooth(1.02, .955, s)) : m.r * Math.pow(1 - s, .72) + .006, l = k + 1; grid(9, m.ten ? 60 : 44, (u, s) => { const a = u * 6.28318, r = R(s); v(s, Math.cos(a) * r, Math.sin(a) * r, .06, Math.cos(a), Math.sin(a), l, 0); });
    const n = m.ten ? 22 : 34; for (let i = 0; i < n; i++) for (const e of [-1, 1]) { const s = m.ten ? .865 + i / n * .125 : .05 + Math.pow(i / n, 1.12) * .90, r = R(s), q = m.ten ? r * .36 : r * .40, a = -Math.PI / 2 + e * .55, cb = Math.cos(a) * r * .96, cn = Math.sin(a) * r * .96, ab = Math.cos(a), an = Math.sin(a), ds = q / m.L, b0 = P.length / 3; for (const [h, w] of [[-.02, .75], [q * .75, 1], [q * .55, .62], [q * .1, .10]]) for (let j = 0; j < 7; j++) { const g = j / 7 * 6.28318, c = Math.cos(g) * w, d = Math.sin(g) * w; v(s + c * ds, cb + ab * h - an * d * q, cn + an * h + ab * d * q, c * .6, ab * .7 - an * d * .6, an * .7 + ab * d * .6, l, 2); } for (let r2 = 0; r2 < 3; r2++) for (let j = 0; j < 7; j++) { const a0 = b0 + r2 * 7 + j, a1 = b0 + r2 * 7 + (j + 1) % 7; I.push(a0, a1, a0 + 7, a1, a1 + 7, a0 + 7); } }
    if (LAMPS.includes(k)) grid(14, 10, (u, w) => { const a = u * 6.28318, b = w * Math.PI, r = Math.sin(b) * .036; v(.985 + Math.cos(b) * .020, Math.cos(a) * r, Math.sin(a) * r, Math.cos(b), Math.cos(a) * Math.sin(b), Math.sin(a) * Math.sin(b), l, 5); });
  });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('nrm', new T.Float32BufferAttribute(M, 3)); g.setAttribute('kind', new T.Float32BufferAttribute(K, 2)); g.setIndex(I); return g;
}
const DN = new V3(0, -1, 0);
export class Squid {
  constructor(w) {
    this.w = w; const node = this.node = Array.from({ length: 100 }, () => new V3()), bi = this.bi = Array.from({ length: 10 }, () => new V3(1, 0, 0)), m = this.m = w.mk(V, F, { uNode: node, uBi: bi, uBeat: 0, uGape: 0, uMood: 0, uHit: 0, uLit: 1, uFade: 1, uEye: new V3(.205, .035, -.03) }, { side: T.DoubleSide }); this.o = new T.Mesh(shape(), m); this.o.frustumCulled = false; this.o.matrixAutoUpdate = false; this.o.visible = false; w.scene.add(this.o);
    this.pos = new V3(); this.q = new T.Quaternion(); this.k = { hang: 1, go: 0, open: 0, grip: 0, limp: 0 }; this.beat = 0; this.ax = new V3(); this.tq = new T.Quaternion(); this.lamps = LAMPS.map(() => ({ p: new V3(0, -999, 0), c: new V3(.25, .8, 1).multiplyScalar(1.1) })); w.lights.push(...this.lamps); this.on = false;
  }
  hide() { if (!this.on) return; this.on = false; this.o.visible = false; for (const l of this.lamps) l.p.set(0, -999, 0); }
  /** f: where it is and what it is doing. to: whoever it is after. */
  tick(d, f, to) {
    const fresh = !this.on, K = this.k, t = this.w.time; this.on = this.o.visible = true; if (fresh) { this.pos.set(f.x, f.y, f.z); this.vel = new V3(); } const was = this.pos.clone(); this.pos.set(f.x, f.y, f.z); this.vel.lerp(this.pos.clone().sub(was).divideScalar(Math.max(d, .001)), 1 - Math.exp(-4 * d)); const sp = this.vel.length(), dead = f.hp <= 0;
    // which way the arms point: down when it waits, at you when it comes for you, behind it when it runs
    const aim = to ? to.clone().sub(this.pos).normalize() : new V3(0, 0, 1), ax = dead ? new V3(Math.sin(f.yaw) * .5, .8, Math.cos(f.yaw) * .5) : f.st === 0 ? DN.clone().addScaledVector(aim, .42).addScaledVector(new V3(Math.sin(t * .21), 0, Math.cos(t * .17)), .10) : aim; ax.normalize();
    { const z = ax, x = new V3().crossVectors(Math.abs(z.y) > .97 ? aim.clone().setY(0).normalize().cross(DN).cross(DN).negate() : new V3(0, 1, 0), z); if (x.lengthSq() < .01) x.set(1, 0, 0); x.normalize(); const y = new V3().crossVectors(z, x); this.tq.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); if (fresh) this.q.copy(this.tq); else this.q.slerp(this.tq, 1 - Math.exp(-(f.st === 0 ? 1.1 : 3.2) * d)); }
    const go = { hang: 0, go: 0, open: 0, grip: 0, limp: 0 }; go[dead ? 'limp' : f.st === 4 ? 'grip' : f.st === 2 ? 'open' : f.st === 0 && sp < 1.3 ? 'hang' : 'go'] = 1; for (const k in K) K[k] = fresh ? go[k] : lerp(K[k], go[k], 1 - Math.exp(-(k === 'hang' ? 1.2 : 3.5) * d));
    this.beat += d * (f.st === 3 ? 9 : 1.4 + sp * .5); const u = this.m.uniforms, e = (k, v, r) => { u[k].value = lerp(u[k].value, v, 1 - Math.exp(-r * d)); }; u.uBeat.value = Math.sin(this.beat) * (dead ? 0 : f.st === 3 ? 1.3 : .8); e('uGape', f.st === 4 ? .6 + .6 * Math.sin(t * 9) : f.st === 2 ? .8 : 0, 8); e('uMood', dead ? 0 : f.st ? 1 : 0, 2.5); u.uHit.value = f.flash || 0; u.uFade.value = dead ? clamp((9 - (f.t || 0)) / 2, 0, 1) : 1; const near = to ? to.distanceTo(this.pos) : 99; e('uLit', dead ? 0 : f.st === 2 ? 3.2 : f.st ? .7 : near < 11 ? .12 : 1, 5);
    const X = new V3(1, 0, 0).applyQuaternion(this.q), Y = new V3(0, 1, 0).applyQuaternion(this.q), Z = this.ax.set(0, 0, 1).applyQuaternion(this.q); this.o.matrix.compose(this.pos, this.q, new V3(1, 1, 1)); this.o.matrixWorldNeedsUpdate = true;
    const A = new V3(), D = new V3(), rad = new V3(), base = new V3(), q = new V3(), ext = f.st === 2 ? smooth(.46, .60, f.sw || 0) : 0, limpD = new V3(.12, .75, .1); LIMBS.forEach((m, k) => {
      const c = Math.cos(m.a), s = Math.sin(m.a), h = m.L / (N - 1); rad.copy(X).multiplyScalar(c).addScaledVector(Y, s); base.copy(this.pos).addScaledVector(Z, m.ten ? .40 : .36).addScaledVector(rad, m.ten ? .05 : .115); this.bi[k].copy(Z).cross(rad).normalize(); q.copy(base); const reach = m.ten && to && (ext > 0 || f.st === 4);
      for (let i = 0; i < N; i++) {
        const w = i / (N - 1), n = this.node[k * N + i]; if (i) {
          const wob = Math.sin(t * (m.ten ? .55 : .8) + k * 2.1 - w * 4.5) * (.06 + .16 * w), th = K.hang * (m.ten ? .14 + wob * .6 : 1.42 * (1 - smooth(.16, .40, w)) + wob * .5 + .05) + K.go * (.22 - .1 * w + wob * .5) + K.open * (m.ten ? .2 : 1.35 - 1.15 * w + wob) + K.grip * (m.ten ? .5 : 1.12 - 2.5 * w + wob * 1.4) + K.limp * (.5 + .5 * Math.sin(k * 1.7) + wob);
          A.copy(Z).lerp(DN, K.hang * smooth(.1, .45, w) * .92); if (K.limp > .01) A.lerp(limpD, K.limp * w * .8); if (K.go > .3 && sp > 1) A.addScaledVector(this.vel, -.10 * K.go * w); A.normalize(); D.copy(A).multiplyScalar(Math.cos(th)).addScaledVector(rad, Math.sin(th)); q.addScaledVector(D, h);
          if (reach) { const g = f.st === 4 ? 1 : ext, e2 = to.clone().addScaledVector(rad, .28).addScaledVector(Y, -.25); D.copy(base).lerp(e2, w * g + (1 - g) * w * .2).addScaledVector(rad, Math.sin(w * 3.14) * .35 * (1 - g * .4)); D.y += Math.sin(w * 6.28 + t * 9) * .08 * Math.sin(w * 3.14); D.lerp(q, 1 - g); if (fresh) n.copy(D); else n.lerp(D, 1 - Math.exp(-30 * d)); continue; }
        }
        if (fresh || !i) n.copy(q); else { n.lerp(q, 1 - Math.exp(-lerp(11, f.st === 0 ? 1.6 : 3.4, Math.sqrt(w)) * d)); const p = this.node[k * N + i - 1], L = n.distanceTo(p), mx = h * 1.12; if (L > mx) n.sub(p).multiplyScalar(mx / L).add(p); }
      }
    });
    this.lamps.forEach((l, i) => { l.p.copy(this.node[LAMPS[i] * N + N - 1]); l.c.set(.25, .8, 1).multiplyScalar(.9 * u.uLit.value); });
  }
}
