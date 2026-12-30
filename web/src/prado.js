// El prado: hierba alta que se dobla, se aplasta y se corta. La densidad baja con la distancia y las briznas se ensanchan, así nunca se ve ralo.
import * as THREE from 'three';
import { RUIDO2, CLIMA, NIEVE } from './glsl.js';
export const RADIO = 62, LADO = 136;

// Mapa del suelo pisado: R cortado, G aplastado, BA hacia dónde
export class Huella {
  constructor(renderer, n = 1024) {
    const op = { depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.r = renderer; this.a = new THREE.WebGLRenderTarget(n, n, op); this.b = new THREE.WebGLRenderTarget(n, n, op); this.cola = []; this.t = 0; this.tex = { value: this.a.texture }; this.N = 14;
    this.u = { previo: { value: null }, sana: { value: 0 }, num: { value: 0 }, s: { value: Array.from({ length: this.N }, () => new THREE.Vector4()) }, d: { value: Array.from({ length: this.N }, () => new THREE.Vector4()) }, rr: { value: new Float32Array(this.N) } };
    this.m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: this.u, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `${RUIDO2} varying vec2 u; uniform sampler2D previo; uniform float sana,rr[${this.N}]; uniform int num; uniform vec4 s[${this.N}],d[${this.N}];
      void main(){ vec4 p=texture2D(previo,u); p.rg=max(p.rg-sana*vec2(.35,1.),0.); vec2 w=(u-.5)*${LADO}.; float bor=n2(w*3.)*.5+.6;
        for(int i=0;i<${this.N};i++){ if(i>=num) break; vec2 a=s[i].xy,b=s[i].zw-a; float t=clamp(dot(w-a,b)/max(dot(b,b),1e-4),0.,1.),l=length(w-a-b*t),k=smoothstep(rr[i],rr[i]*.55,l/bor); vec2 di=d[i].zw; if(dot(di,di)<.01) di=normalize(w-a-b*t+1e-4); p.r=max(p.r,k*d[i].x); if(k*d[i].y>=p.g-.15) p.ba=mix(p.ba,di*.5+.5,k*step(.01,d[i].y)); p.g=max(p.g,k*d[i].y); } gl_FragColor=p; }` }));
    this.e = new THREE.Scene(); this.e.add(this.m); this.m.frustumCulled = false; this.c = new THREE.OrthographicCamera(); this.limpia();
  }
  limpia() { const r = this.r, c = new THREE.Color(), al = r.getClearAlpha(); r.getClearColor(c); r.setClearColor(0x000080, 0.5); for (const x of [this.a, this.b]) { r.setRenderTarget(x); r.clear(); } r.setRenderTarget(null); r.setClearColor(c, al); this.cola.length = 0; }
  // tramo de a hasta b: corta y aplasta (0..1), hacia dir
  pisa(a, b, radio, { corta = 0, aplasta = 1, dir } = {}) { if (this.cola.length < 80) this.cola.push([a.x, a.z, b.x, b.z, radio, corta, aplasta, dir?.x ?? 0, dir?.z ?? 0]); }
  mueve(dt) {
    this.t += dt; const sana = this.t > 0.6; if (!this.cola.length && !sana) return; const q = this.cola.splice(0, this.N); this.u.num.value = q.length; q.forEach((x, i) => { this.u.s.value[i].set(x[0], x[1], x[2], x[3]); this.u.d.value[i].set(x[5], x[6], x[7], x[8]); this.u.rr.value[i] = x[4]; });
    this.u.sana.value = sana ? 0.0118 : 0; if (sana) this.t = 0; this.u.previo.value = this.a.texture; this.r.setRenderTarget(this.b); this.r.render(this.e, this.c); this.r.setRenderTarget(null); [this.a, this.b] = [this.b, this.a]; this.tex.value = this.a.texture;
  }
}

const DOBLA = /* glsl */`
uniform vec4 uP[8],uD[8]; uniform vec3 uPie; uniform sampler2D uHuella; uniform vec3 uOjo;
float gCorte, gAplasta;
// desplazamiento lateral de una brizna que nace en b
vec2 dobla(vec2 b,float az){
  vec4 h=texture2DLodEXT_(uHuella,b/${LADO}.+.5); gCorte=h.r; gAplasta=h.g; float r=racha(b);
  vec2 w=vec2(.9,.32)*(.14+.62*r)+vec2(sin(uT*2.1+b.x*.9+az*6.),cos(uT*1.8+b.y*.8+az*4.))*(.035+.05*r)+vec2(.9,.3)*sin(uT*5.5+b.x*2.+b.y+az*3.)*.05*r;
  for(int i=0;i<8;i++){ if(uP[i].w<.01) continue; vec2 d=b-uP[i].xy; float l=length(d)+.12,k=exp(-l*l/(uP[i].z*uP[i].z))*uP[i].w; w+=(uD[i].xy+d/l*uD[i].z+vec2(-d.y,d.x)/l*uD[i].w)*k*.062*(1.+.22*sin(uT*31.+az*20.)); }
  vec2 dp=b-uPie.xz; float lp=length(dp); w+=dp/(lp+.05)*smoothstep(.62,.15,lp)*smoothstep(.8,.0,uPie.y)*1.0;
  w=mix(w,(h.ba*2.-1.)*1.45,gAplasta*.92); return w; }`.replace('texture2DLodEXT_', 'texture2D');
// La luz del prado: base oscura, puntas claras, brillo que viaja con las rachas
const BRASA = 'outgoingLight+=mix(vec3(1.5,.42,.05),vec3(.10,.55,1.5),vQ.b)*smoothstep(.05,.7,vQ.g)*(.35+.65*smoothstep(.75,.05,vH.x));\n';
const LUZ = 'float lz=dot(reflectedLight.directDiffuse,vec3(.333))/max(dot(diffuseColor.rgb,vec3(.333)),.001); lz=smoothstep(.30,.5,lz)*(1.-.85*vNub); outgoingLight=diffuseColor.rgb*mix(vec3(.50,.60,.74),vec3(1.13,1.10,.98),lz);\n#include <opaque_fragment>';

export const uniformes = (campo, huella) => ({ uT: { value: 0 }, uP: { value: campo.uP }, uD: { value: campo.uD }, uPie: { value: new THREE.Vector3() }, uHuella: huella.tex, uQuema: { value: null }, uOjo: { value: new THREE.Vector3() }, uDens: { value: 1 }, uOc: { value: 0 } });

export class Prado {
  constructor(u, { porM2 = 330 } = {}) {
    this.u = u; this.g = new THREE.Group(); const L = this.L = 6, n = this.n = Math.round(L * L * porM2), o = new Float32Array(n * 4); this.porM2 = porM2;
    // matas: varias briznas nacen juntas
    let cx = 0, cz = 0, q = 0, tono = 0; for (let i = 0; i < n; i++) { if (q-- <= 0) { cx = Math.random() * L; cz = Math.random() * L; q = 2 + Math.random() * 7; tono = Math.random(); } const a = Math.random() * 6.28, r = Math.random() ** 0.7 * 0.17; o.set([(cx + Math.cos(a) * r + L) % L - L / 2, (cz + Math.sin(a) * r + L) % L - L / 2, Math.random() * 0.75 + tono * 0.25, Math.random()], i * 4); }
    // desordenadas, para que quitar las últimas aclare por igual
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); for (let k = 0; k < 4; k++) { const t = o[i * 4 + k]; o[i * 4 + k] = o[j * 4 + k]; o[j * 4 + k] = t; } }
    const at = new THREE.InstancedBufferAttribute(o, 4), id = new Float32Array(n); for (let i = 0; i < n; i++) id[i] = i / n; const ai = new THREE.InstancedBufferAttribute(id, 1);
    const hoja = (S) => { const P = [], I = []; for (let i = 0; i <= S; i++) { const y = i / S; if (i < S) P.push(-0.5, y, 0, 0.5, y, 0); else P.push(0, 1, 0); } for (let i = 0; i < S - 1; i++) { const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } I.push((S - 1) * 2, (S - 1) * 2 + 1, S * 2); const p = new THREE.Float32BufferAttribute(P, 3), nn = new THREE.Float32BufferAttribute(P.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3); return { p, nn, I }; };
    this.cerca = hoja(5); this.medio = hoja(3); this.lejos = hoja(2); const mat = this.mat = this.material(), esf = new THREE.Sphere(new THREE.Vector3(0, 0.5, 0), L * 0.78); this.losas = [];
    const N = Math.ceil(RADIO / L) + 1; for (let i = -N; i <= N; i++) for (let j = -N; j <= N; j++) { const x = i * L, z = j * L; if (Math.hypot(x, z) > RADIO + 7) continue; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('o', at); g.setAttribute('id', ai); g.boundingSphere = esf; const m = new THREE.Mesh(g, mat); m.position.set(x, 0, z); m.receiveShadow = true; m.matrixAutoUpdate = false; m.updateMatrix(); this.g.add(m); this.losas.push({ m, g, k: -1 }); }
    this.g.add(this.flores = this.crearFlores());
  }
  static densidad(d) { return Math.min(1, Math.max(0.018, (11 / Math.max(d, 0.1)) ** 1.42)); }
  mueve(t, pie, ojo, cam) {
    const u = this.u; u.uT.value = t; u.uPie.value.copy(pie); u.uOjo.value.copy(ojo); const L = this.L;
    for (const s of this.losas) { const dx = Math.max(Math.abs(s.m.position.x - ojo.x) - L / 2, 0), dz = Math.max(Math.abs(s.m.position.z - ojo.z) - L / 2, 0), d = Math.hypot(dx, dz), k = d < 11 ? 0 : d < 30 ? 1 : 2; s.g.instanceCount = Math.ceil(this.n * Prado.densidad(d) * u.uDens.value); if (k !== s.k) { s.k = k; const h = [this.cerca, this.medio, this.lejos][k]; s.g.setAttribute('position', h.p); s.g.setAttribute('normal', h.nn); s.g.setIndex(h.I); } }
  }
  material() {
    const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); m.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.u);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 o; attribute float id; uniform float uDens; varying vec4 vH; varying float vNub,vR; uniform sampler2D uQuema; varying vec3 vQ;${RUIDO2}${CLIMA}${NIEVE}${DOBLA}`)
        .replace('#include <begin_vertex>', /* glsl */`
        vec2 b=o.xy+modelMatrix[3].xy*vec2(1.,0.)+vec2(0.,modelMatrix[3].z); float dis=distance(b,uOjo.xz), den=clamp(pow(11./max(dis,.1),1.42),.018,1.)*uDens, rk=id/den, vive=smoothstep(1.,.86,rk);
        float zona=n2(b*.13+3.), zona2=n2(b*.45), borde=length(b); float espiga=step(.962,o.w)*smoothstep(.40,.6,zona)*smoothstep(38.,20.,dis);
        float alto=(.46+.46*o.z)*(.70+.55*zona+.25*zona2)*(1.+.30*espiga)*vive*smoothstep(.25,1.7,distance(vec3(b.x,.5,b.y),uOjo)); alto*=1.-smoothstep(${(RADIO + 2).toFixed(1)},${(RADIO + 6).toFixed(1)},borde)*.75;
        float ch=charca(b), junco=smoothstep(-1.8,.1,ch)*smoothstep(2.6,.5,ch)*step(.34,o.z), isla=smoothstep(.80,.88,n2(b*.42+7.))*smoothstep(2.,4.,ch)*smoothstep(13.,9.,ch)*step(.4,o.z); alto*=mix(1.-.55*smoothstep(-9.,-1.5,ch)+.95*junco*smoothstep(.45,.65,n2(b*.23+2.)),max(junco*1.5*smoothstep(.5,.7,n2(b*.23+2.)),isla*1.1),smoothstep(-.2,.6,ch)); if(nevado()>.5){ float man=smoothstep(.60,.72,n2(b*.55+11.))*smoothstep(.45,.62,n2(b*.11+5.)); alto*=man*(.55+.5*o.w); if(man<.02){ gl_Position=vec4(2.,2.,2.,1.); return; } } float y=position.y, a=o.w*37.; vec2 w=dobla(b,o.w); w+=vec2(cos(o.z*40.),sin(o.z*40.))*.30; vQ=texture2D(uQuema,b/136.+.5).rgb; alto*=1.-gCorte*(.80+.12*o.z); w*=1.-.6*gCorte; float Lw=length(w); w*=min(Lw,1.45)/(Lw+1e-4); Lw=min(Lw,1.45);
        // la brizna es un arco: su longitud se conserva al doblarse
        float th=Lw*1.02, c=y*th, sx=th<.02?y*c*.5:(1.-cos(c))/th, sy=th<.02?y:sin(c)/th; vec2 dir=w/(Lw+1e-4);
        float an=(.020+.016*o.z)*(1.-pow(y,1.7)*.96)*mix(1.,y>.7?.95:.40,espiga); an*=1.+min(pow(max(dis-9.,0.)*.062,1.12),6.);
        vec2 cara=normalize(mix(vec2(cos(a),sin(a)),normalize(vec2(uOjo.z-b.y,b.x-uOjo.x)+1e-3),smoothstep(5.,18.,dis)*.8));
        vec3 transformed=vec3(b.x-modelMatrix[3].x,0.,b.y-modelMatrix[3].z); transformed.xz+=dir*sx*alto+cara*position.x*2.*an; transformed.y=sy*alto*mix(1.,.35,gAplasta*y);
        vR=racha(b); vNub=max(nublado(b),smoothstep(${(RADIO - 6).toFixed(1)},${(RADIO + 5).toFixed(1)},borde)); vH=vec4(mix(y,.55+.45*y,gAplasta*.5),zona,o.z,Lw+espiga*2.*step(.7,y));`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vH; varying float vNub,vR; varying vec3 vQ; uniform float uOc;').replace('#include <color_fragment>', /* glsl */`
        vec3 h0=mix(vec3(.030,.090,.045),vec3(.050,.115,.040),vH.y), h1=mix(vec3(.060,.205,.055),vec3(.110,.270,.055),vH.y), h2_=mix(vec3(.170,.400,.085),vec3(.300,.500,.110),vH.y*.6+vH.z*.4);
        float y=vH.x+(vH.z-.5)*.20; diffuseColor.rgb=mix(h0,h1,smoothstep(.05,.50,y)); diffuseColor.rgb=mix(diffuseColor.rgb,h2_,smoothstep(.45,1.05,y));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.560,.700,.300),vR*smoothstep(.35,1.,vH.x)*.55*(1.-vNub)); if(vH.w>1.9) diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.54,.24),.8); if((uOc>1.5&&uOc<2.5)){ diffuseColor.rgb=mix(vec3(.50,.58,.76),mix(vec3(.30,.24,.20),vec3(.62,.52,.36),vH.y),smoothstep(.05,.40,y)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.90,.94,.98),smoothstep(.72,.95,y)*step(.35,vH.z)); } diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.050,.034,.028),vec3(.018,.015,.016),y),smoothstep(.12,.55,vQ.r)*.94);`)
        .replace('#include <opaque_fragment>', LUZ.replace('#include', BRASA + '#include')); }; return m;
  }
  // al liberar a la bestia, el prado florece a su alrededor
  florece(c) { const m = this.brote ??= this.crearFlores(5200, true); if (!m.parent) this.g.add(m); const o = m.geometry.attributes.o; for (let i = 0; i < o.count; i++) { const a = Math.random() * 6.28, r = 2.6 + Math.random() ** 0.8 * 30; o.setXYZW(i, c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, Math.random(), Math.floor(Math.random() * 4) + Math.random() * 0.98); } o.needsUpdate = true; this.uB.value.set(c.x, c.z, 0); m.visible = true; }
  marchita() { if (this.brote) this.brote.visible = false; }
  crearFlores(n = 5200, brota) {
    // cinco pétalos y un tallo; crecen en manchas
    const P = [], N = [], C = [], I = []; const pone = (x, y, z, c) => { P.push(x, y, z); N.push(0, 1, 0); C.push(c); return P.length / 3 - 1; }; for (let k = 0; k < 5; k++) { const a = k * 1.2566, c = Math.cos(a), s = Math.sin(a), b = pone(0, 1, 0, 0.5), l = pone(c * 0.6 - s * 0.36, 1.02, s * 0.6 + c * 0.36, 1), r = pone(c * 0.6 + s * 0.36, 1.02, s * 0.6 - c * 0.36, 1), t = pone(c, 0.985, s, 1); I.push(b, r, l, l, r, t); }
    const c0 = [0, 1, 2, 3].map((k) => pone(Math.cos(k * 1.57) * 0.24, 1.035, Math.sin(k * 1.57) * 0.24, 0)); I.push(c0[0], c0[1], c0[2], c0[0], c0[2], c0[3]); const t = [pone(-0.09, 0, 0, -1), pone(0.09, 0, 0, -1), pone(0, 1, 0, -1)]; I.push(...t);
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('c', new THREE.Float32BufferAttribute(C, 1)); g.setIndex(I); const o = new Float32Array(n * 4); let cx = 0, cz = 0, q = 0, tp = 0; for (let i = 0; i < n; i++) { if (q-- <= 0) { const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * RADIO; cx = Math.cos(a) * r; cz = Math.sin(a) * r; q = 8 + Math.random() * 46; tp = Math.floor(Math.random() * 4); } const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * (1.2 + q * 0.05); o.set([cx + Math.cos(a) * r, cz + Math.sin(a) * r, Math.random(), tp + Math.random() * 0.98], i * 4); }
    g.setAttribute('o', new THREE.InstancedBufferAttribute(o, 4)); g.instanceCount = n; const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); const uB = brota ? (this.uB = { value: new THREE.Vector3() }) : { value: new THREE.Vector3(0, 0, 999) }; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.u, { uB });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 o; attribute float c; uniform vec3 uB; varying vec3 vF; varying float vNub;${RUIDO2}${CLIMA}${DOBLA}`).replace('#include <begin_vertex>', /* glsl */`
        vec2 b=o.xy; ${brota ? '' : 'if((uOc>1.5&&uOc<2.5)){ gl_Position=vec4(2.,2.,2.,1.); return; }'} float flo=step(-.6,charca(b)); if(flo>.5&&${brota ? '(charca(b)<.8||o.z>.45)' : 'true'}){ gl_Position=vec4(2.,2.,2.,1.); return; } float br=smoothstep(uB.z,uB.z-3.,distance(b,uB.xy)+o.z*3.), alto=(.62+.40*o.z)*(.72+.5*n2(b*.13+3.))*br*(1.-flo*.80), dis=distance(b,uOjo.xz); vec2 w=dobla(b,o.z)*.8; alto*=1.-gCorte*.9; float Lw=min(length(w),1.3); w=normalize(w+1e-4)*Lw; float y=position.y, ta=(.034+.020*o.z)*(1.+smoothstep(8.,60.,dis)*1.8)*step(gCorte,.5)*br*${brota ? '1.75*(1.+flo*1.3)' : '1.'};
        vec3 transformed=vec3(b.x,0.,b.y)+vec3(w.x*y*y*alto*.62,alto*y*(1.-.24*Lw*Lw),w.y*y*y*alto*.62); vec3 pt=vec3(position.x,(position.y-1.)*3.,position.z)*ta; if(c>=0.){ pt.xz=mat2(cos(o.z*9.),-sin(o.z*9.),sin(o.z*9.),cos(o.z*9.))*pt.xz; pt.y+=dot(pt.xz,w)*-.5; pt.yz+=vec2(length(pt.xz)*.0,0.); transformed+=pt; } else transformed.x+=position.x*.09;
        float tp=floor(o.w); vec3 co=tp<1.?vec3(.95,.95,.90):tp<2.?vec3(.93,.80,.24):tp<3.?vec3(.52,.42,.80):vec3(.93,.93,.96); vF=c<0.?vec3(.13,.30,.07):c<.25?(tp<2.&&tp>=1.?vec3(.72,.42,.10):vec3(.95,.74,.18)):co*mix(.80,1.,c)*(.86+.22*fract(o.w*7.)); vNub=nublado(b);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vF; varying float vNub;').replace('#include <color_fragment>', 'diffuseColor.rgb=vF;').replace('#include <opaque_fragment>', LUZ); };
    const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.receiveShadow = true; return malla;
  }
}
