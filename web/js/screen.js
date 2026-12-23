// The last step of every picture. The world is drawn at whatever size the machine can keep smooth, then enlarged to the window along its edges
// instead of blurring across them. The enlarging is the method of AMD FidelityFX Super Resolution 1 (EASU), MIT licence, copyright 2021 Advanced Micro Devices.
import * as T from 'three';
const VS = 'void main(){gl_Position=vec4(position.xy,0.,1.);}';
const FS = `precision highp float;uniform sampler2D tS;uniform sampler2D tB;uniform vec2 uIn,uOut;uniform float uG,uT;out vec4 o;
vec3 P(ivec2 p){return texelFetch(tS,clamp(p,ivec2(0),ivec2(uIn)-1),0).rgb;}
float L(vec3 c){return c.b*.5+(c.r*.5+c.g);}
void S(inout vec2 d,inout float l,float w,float A,float B,float C,float D,float E){
  float x=max(abs(D-C),abs(C-B)),X=D-B;d.x+=X*w;x=clamp(abs(X)/max(x,1e-4),0.,1.);l+=x*x*w;
  float y=max(abs(E-C),abs(C-A)),Y=E-A;d.y+=Y*w;y=clamp(abs(Y)/max(y,1e-4),0.,1.);l+=y*y*w;}
void K(inout vec4 a,vec2 f,vec2 d,vec2 e,float b,float c,vec3 k){
  vec2 v=vec2(dot(f,d),f.y*d.x-f.x*d.y)*e;float q=min(dot(v,v),c),m=.4*q-1.,n=b*q-1.;m*=m;n*=n;float w=(1.5625*m-.5625)*n;a+=vec4(k,1.)*w;}
void main(){
  vec2 pp=gl_FragCoord.xy*uIn/uOut-.5,fp=floor(pp);pp-=fp;ivec2 q=ivec2(fp);
  vec3 b=P(q+ivec2(0,-1)),c=P(q+ivec2(1,-1)),e=P(q+ivec2(-1,0)),f=P(q),g=P(q+ivec2(1,0)),h=P(q+ivec2(2,0)),i=P(q+ivec2(-1,1)),j=P(q+ivec2(0,1)),k=P(q+ivec2(1,1)),l=P(q+ivec2(2,1)),n=P(q+ivec2(0,2)),r=P(q+ivec2(1,2));
  float bL=L(b),cL=L(c),eL=L(e),fL=L(f),gL=L(g),hL=L(h),iL=L(i),jL=L(j),kL=L(k),lL=L(l),nL=L(n),rL=L(r);vec2 d=vec2(0.);float s=0.;
  S(d,s,(1.-pp.x)*(1.-pp.y),bL,eL,fL,gL,jL);S(d,s,pp.x*(1.-pp.y),cL,fL,gL,hL,kL);S(d,s,(1.-pp.x)*pp.y,fL,iL,jL,kL,nL);S(d,s,pp.x*pp.y,gL,jL,kL,lL,rL);
  float z=dot(d,d);d=z<1./32768.?vec2(1.,0.):d*inversesqrt(z);s*=.5;s*=s;
  float t=1./max(abs(d.x),abs(d.y));vec2 m=vec2(1.+(t-1.)*s,1.-.5*s);float w=.5-.29*s,u=1./w;vec4 a=vec4(0.);
  K(a,vec2(0,-1)-pp,d,m,w,u,b);K(a,vec2(1,-1)-pp,d,m,w,u,c);K(a,vec2(-1,1)-pp,d,m,w,u,i);K(a,vec2(0,1)-pp,d,m,w,u,j);K(a,-pp,d,m,w,u,f);K(a,vec2(-1,0)-pp,d,m,w,u,e);
  K(a,vec2(1,1)-pp,d,m,w,u,k);K(a,vec2(2,1)-pp,d,m,w,u,l);K(a,vec2(2,0)-pp,d,m,w,u,h);K(a,vec2(1,0)-pp,d,m,w,u,g);K(a,vec2(1,2)-pp,d,m,w,u,r);K(a,vec2(0,2)-pp,d,m,w,u,n);
  vec3 C=clamp(a.rgb/a.w,min(min(f,g),min(j,k)),max(max(f,g),max(j,k)));
  // the look of the first Low Tide: light that blooms, deep skies, golden ground, darker corners
  vec2 uv=gl_FragCoord.xy/uOut,Q=uv-.5;vec3 B=texture(tB,uv).rgb;C=1.-(1.-C)*(1.-min(B*.95,1.));
  vec3 D=C*mix(.915,1.,smoothstep(.72,.97,C.g));vec3 lo=.47*pow(D/.47,vec3(1.42)),hi=1.-.53*pow((1.-D)/.53,vec3(1.30));vec3 G=mix(lo,hi,step(.47,D));float Y=dot(G,vec3(.26,.62,.12));
  G=mix(vec3(Y),G,1.16);G*=mix(vec3(1.),vec3(1.06,.985,.86),smoothstep(.10,.5,Y)*smoothstep(.98,.80,Y)*smoothstep(.02,.20,G.r-G.b));G*=1.-dot(Q,Q)*.46*smoothstep(1.02,.86,Y);
  C=mix(C*(1.-dot(Q,Q)*.2),G,uG);C+=(fract(sin(dot(gl_FragCoord.xy+uT,vec2(12.9898,78.233)))*43758.5453)-.5)*.010;o=vec4(C,1.);
}`;
const FD = `precision highp float;uniform sampler2D tS;uniform vec2 uIn,uOut;out vec4 o;void main(){vec2 s=uIn/uOut;vec3 c=vec3(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++){vec3 p=texelFetch(tS,min(ivec2((floor(gl_FragCoord.xy)+(vec2(x,y)+.5)/4.)*s),ivec2(uIn)-1),0).rgb;float m=max(p.r,max(p.g,p.b));c+=p*smoothstep(.70,.98,m)*m;}o=vec4(c/16.,1.);}`;
const FBL = `precision highp float;uniform sampler2D tS;uniform vec2 uD;out vec4 o;void main(){vec2 z=vec2(textureSize(tS,0)),u=gl_FragCoord.xy/z;vec3 c=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)*.075);c+=texture(tS,u+uD*float(i)/z).rgb*k;w+=k;}o=vec4(c/w,1.);}`;
export class Screen {
  constructor(r) {
    this.r = r; this.rt = null; this.w = this.h = this.s = 0; this.cam = new T.Camera(); this.sc = new T.Scene(); this.sc.matrixWorldAutoUpdate = false;
    this.m = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: { tS: { value: null }, uIn: { value: new T.Vector2() }, uOut: { value: new T.Vector2() }, tB: { value: null }, uG: { value: 1 }, uT: { value: 0 } }, depthTest: false, depthWrite: false });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const q = this.quad = new T.Mesh(g, this.m); q.frustumCulled = false; this.sc.add(q);
    // glow is worked out on a picture an eighth of the size, so it costs next to nothing
    const mk = (f, u) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false }), b = () => new T.WebGLRenderTarget(8, 8, { depthBuffer: false, type: T.HalfFloatType });
    this.b = [b(), b()]; this.md = mk(FD, { tS: { value: null }, uIn: this.m.uniforms.uIn, uOut: { value: new T.Vector2() } }); this.mb = mk(FBL, { tS: { value: null }, uD: { value: new T.Vector2() } }); this.m.uniforms.tB.value = this.b[0].texture;
    // how long the chip itself spends on a frame; the screen's own rhythm hides that
    const gl = this.gl = r.getContext(); this.X = gl.getExtension('EXT_disjoint_timer_query_webgl2'); this.Q = []; this.ms = [];
  }
  size(w, h, samples) { w = Math.max(2, Math.round(w)); h = Math.max(2, Math.round(h)); if (w === this.w && h === this.h && samples === this.s) return; this.rt?.dispose(); this.w = w; this.h = h; this.s = samples; this.rt = new T.WebGLRenderTarget(w, h, { samples, generateMipmaps: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.m.uniforms.tS.value = this.rt.texture; this.m.uniforms.uIn.value.set(w, h); this.md.uniforms.tS.value = this.rt.texture; for (const b of this.b) b.setSize(Math.max(2, h * .125 * w / h | 0), Math.max(2, h * .125 | 0)); this.ms.length = 0; }
  /** look: 1 is the full first-game look, less at night and under water where it would crush the dark. */
  draw(scene, cam, look = 1) {
    const r = this.r, [A, B] = this.b, q = this.quad, pass = (m, to) => { q.material = m; r.setRenderTarget(to); r.render(this.sc, this.cam); }; r.setRenderTarget(this.rt); r.render(scene, cam);
    this.md.uniforms.uOut.value.set(A.width, A.height); pass(this.md, A); const M = this.mb.uniforms, blur = (f, t, x, y) => { M.tS.value = f.texture; M.uD.value.set(x, y); pass(this.mb, t); }; blur(A, B, 1, 0); blur(B, A, 0, 1); blur(A, B, 2.6, 0); blur(B, A, 0, 2.6);
    const u = this.m.uniforms; u.uG.value = look; u.uT.value = (u.uT.value + 7.13) % 97; r.setRenderTarget(null); r.getDrawingBufferSize(u.uOut.value); pass(this.m, null);
  }
  begin() {
    if (!this.X) return; const gl = this.gl; while (this.Q.length && gl.getQueryParameter(this.Q[0], gl.QUERY_RESULT_AVAILABLE)) { const q = this.Q.shift(); if (!gl.getParameter(this.X.GPU_DISJOINT_EXT)) { const t = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; if (t > 0) this.ms.push(t); } gl.deleteQuery(q); }
    if (this.Q.length < 4) { this.q = gl.createQuery(); gl.beginQuery(this.X.TIME_ELAPSED_EXT, this.q); }
  }
  end() { if (this.q) { this.gl.endQuery(this.X.TIME_ELAPSED_EXT); this.Q.push(this.q); this.q = null; } }
  /** Typical chip time of the frames since last asked, in milliseconds, or 0 if it cannot be told. */
  took() { const a = this.ms.splice(0).sort((x, y) => x - y); return a.length > 9 ? a[a.length >> 1] : 0; }
}
