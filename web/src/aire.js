// El aire: trazos de pincel, deformación de lo que hay detrás, hojas y polvo. Todo nace de "fuentes" que también doblan la hierba.
import * as THREE from 'three';
const RUIDO2 = /* glsl */`float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 x){ vec2 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }`;
const az = (a = 1, b = 0) => b + Math.random() * (a - b), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const A = V(), B = V(), C = V(), D = V(), E = V();

// ---------- cintas: cada una es un trazo que recorre una curva y se seca ----------
class Cintas {
  constructor(max = 260, seg = 28) {
    this.max = max; this.seg = seg; this.vivas = []; const n = max * (seg + 1) * 2; this.p = new Float32Array(n * 3); this.a = new Float32Array(n * 4); this.b = new Float32Array(n * 2); const idx = [];
    for (let k = 0; k < max; k++) for (let i = 0; i < seg; i++) { const o = (k * (seg + 1) + i) * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
    const g = this.geo = new THREE.BufferGeometry(); g.setIndex(idx); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('a', new THREE.BufferAttribute(this.a, 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('b', new THREE.BufferAttribute(this.b, 2).setUsage(THREE.DynamicDrawUsage));
    const vs = 'attribute vec4 a; attribute vec2 b; varying vec4 vA; varying vec2 vB; void main(){ vA=a; vB=b; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';
    const mancha = /* glsl */`${RUIDO2} varying vec4 vA; varying vec2 vB;
      float trazo(out float filo, out float fina){ float u=vA.x,v=vA.y,t=vA.z,s=vA.w; filo=1.-abs(v); float n=n2(vec2(u*5.+s*9.,v*3.5+s*31.)); fina=n2(vec2(u*9.-t*5.,v*13.+s*17.));
        float cab=t*1.9, m=vB.y>.5?1.:smoothstep(cab,cab-.10,u)*smoothstep(cab-1.05,cab-.50,u); m*=smoothstep(0.,.10,u)*smoothstep(1.,.90,u);
        float a=smoothstep(.03,.26,filo*(.50+.95*n)-t*.62*(1.05-fina)); return a*m*vB.x; }`;
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: vs, fragmentShader: `${mancha} void main(){ float f,n; float a=trazo(f,n); if(a<.03) discard; a=mix(a,smoothstep(.30,.46,a)*.94,.6);
      vec3 c=mix(vec3(.23,.50,.52),vec3(.80,.94,.92),smoothstep(.06,.30,f+n*.12)); c=mix(c,vec3(1.),smoothstep(.34,.62,f+n*.25-.08)); gl_FragColor=vec4(c,a*(.62+.38*n)); #include <colorspace_fragment>
      }`.replace('; #include', ';\n#include') }));
    this.sombra = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: vs, fragmentShader: `${mancha} void main(){ float f,n; float a=trazo(f,n); vec2 g=vec2(dFdx(vA.y),dFdy(vA.y)); float l=length(g); g=l>0.?g/l:g; gl_FragColor=vec4(g*sin(vA.y*3.1416)*smoothstep(0.,.5,1.-abs(vA.y))*smoothstep(0.,.2,vA.x)*smoothstep(1.,.8,vA.x)*(1.-vA.z)*vB.x*min(1.,a*2.5+(vB.y>.5?1.:smoothstep(vA.z*1.9,vA.z*1.9-.2,vA.x)*smoothstep(vA.z*1.9-.95,vA.z*1.9-.4,vA.x))*.35),0.,1.); }` }));
    this.malla.frustumCulled = this.sombra.frustumCulled = false; this.malla.renderOrder = 5;
  }
  // curva(u, t, salida): punto de la curva; ancho en metros; sigue: objeto al que va pegada
  nueva(o) { if (this.vivas.length >= this.max) this.vivas.shift(); o = { vida: 0.45, ancho: 0.1, alfa: 1, retraso: 0, entero: 0, sem: Math.random(), ...o, t: -(o.retraso ?? 0) }; this.vivas.push(o); return o; }
  mueve(dt, camara) {
    const S = this.seg; let k = 0; this.vivas = this.vivas.filter((c) => (c.t += dt) < c.vida);
    for (const c of this.vivas) {
      if (c.t < 0) continue; const t = c.t / c.vida, pts = c.pts ??= Array.from({ length: S + 1 }, () => V());
      for (let i = 0; i <= S; i++) { c.curva(i / S, t, pts[i]); if (c.sigue) pts[i].applyMatrix4(c.sigue.matrixWorld); }
      for (let i = 0; i <= S; i++) {
        A.subVectors(pts[Math.min(i + 1, S)], pts[Math.max(i - 1, 0)]); if (c.lado) c.lado(i / S, B); else B.subVectors(camara.position, pts[i]).cross(A); B.normalize();
        const w = c.ancho * (typeof c.perfil === 'function' ? c.perfil(i / S) : Math.sin(Math.PI * Math.min(i / S * 0.94 + 0.03, 1)) ** 0.6) * (1 + 0.5 * t) / 2, o = (k * (S + 1) + i) * 2;
        for (let s = 0; s < 2; s++) { const z = s ? 1 : -1, j = o + s; this.p[j * 3] = pts[i].x + B.x * w * z; this.p[j * 3 + 1] = pts[i].y + B.y * w * z; this.p[j * 3 + 2] = pts[i].z + B.z * w * z; this.a[j * 4] = i / S; this.a[j * 4 + 1] = z; this.a[j * 4 + 2] = t; this.a[j * 4 + 3] = c.sem; this.b[j * 2] = c.alfa; this.b[j * 2 + 1] = c.entero; }
      }
      k++;
    }
    this.geo.setDrawRange(0, k * S * 6); for (const n of ['position', 'a', 'b']) this.geo.attributes[n].needsUpdate = true;
  }
}

// ---------- estela de la espada: superficie entre la guarda y la punta ----------
class Estela {
  constructor(max = 90) {
    this.max = max; this.h = []; this.p = new Float32Array(max * 6); this.a = new Float32Array(max * 6); const g = this.geo = new THREE.BufferGeometry(), idx = []; for (let i = 0; i < max - 1; i++) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(idx);
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('a', new THREE.BufferAttribute(this.a, 3).setUsage(THREE.DynamicDrawUsage));
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'attribute vec3 a; varying vec3 vA; void main(){ vA=a; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `${RUIDO2} varying vec3 vA; void main(){ float r=vA.y,t=vA.x; float n=n2(vec2(r*26.,vA.z*1.3))*.6+n2(vec2(r*70.,vA.z*2.6))*.4; float a=smoothstep(.10,.42,(1.-t)*(.25+.95*r)*(.55+.8*n)-t*.18); a*=smoothstep(1.,.965,r); if(a<.03) discard; float borde=smoothstep(.80,.93,r);
        vec3 c=mix(vec3(.55,.80,.80),vec3(1.),smoothstep(.30,.75,n*.7+borde)); gl_FragColor=vec4(c,a*(.42+.55*borde));\n#include <colorspace_fragment>\n}` })); this.malla.frustumCulled = false; this.malla.renderOrder = 4; this.s = 0;
  }
  mueve(dt, base, punta, activa) {
    for (const x of this.h) x.t += dt / 0.17; this.h = this.h.filter((x) => x.t < 1);
    if (activa) { const u = this.ult; if (u) { const d = u.p.distanceTo(punta), n = Math.min(10, Math.ceil(d / 0.10)); for (let i = 1; i <= n; i++) { const k = i / n, b = base.clone().lerp(u.b, 1 - k), dir = punta.clone().sub(base).normalize().lerp(u.p.clone().sub(u.b).normalize(), 1 - k).normalize(), L = punta.distanceTo(base); this.s += d / n; this.h.push({ b, p: b.clone().addScaledVector(dir, L), t: (1 - k) * dt / 0.17, s: this.s }); } } this.ult = { b: base.clone(), p: punta.clone() }; } else this.ult = null;
    while (this.h.length > this.max) this.h.shift(); this.h.forEach((x, i) => { x.b.toArray(this.p, i * 6); x.p.toArray(this.p, i * 6 + 3); this.a.set([x.t, 0, x.s, x.t, 1, x.s], i * 6); }); this.geo.setDrawRange(0, Math.max(0, this.h.length - 1) * 6); this.geo.attributes.position.needsUpdate = this.geo.attributes.a.needsUpdate = true;
  }
}

// ---------- hojas sueltas: descansan en el suelo hasta que algo las levanta ----------
class Hojas {
  constructor(n = 420, radio = 15) {
    this.n = n; this.R = radio; const g = new THREE.PlaneGeometry(0.12, 0.05, 4, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / 0.06; p.setY(i, p.getY(i) * (1 - x * x * 0.92)); p.setZ(i, 0.012 * x * x); } g.computeVertexNormals();
    this.m = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), n); this.m.frustumCulled = false; const cs = ['#7fa04e', '#5f8a44', '#a9b45a', '#d8b457', '#c98a4a', '#eee3c2']; this.h = [];
    for (let i = 0; i < n; i++) { const a = az(6.28), r = Math.sqrt(Math.random()) * radio; this.h.push({ p: V(Math.cos(a) * r, 0.05, Math.sin(a) * r), v: V(), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(az(3), az(6), az(3))), w: V(az(1, -1), az(1, -1), az(1, -1)), e: az(1.35, 0.6), g: az(2.2, 1.1), s: az(6) }); this.m.setColorAt(i, C2.set(cs[Math.floor(az(cs.length))])); }
  }
  mueve(dt, t, campo, centro) {
    this.h.forEach((o, i) => {
      campo.en(o.p, t, D); const vivo = D.lengthSq() > 7 || o.p.y > 0.09; if (vivo) { const k = 1 - Math.exp(-dt * 4.2 / o.g); o.v.lerp(D, k); o.v.y -= dt * o.g * 1.7; o.v.x += Math.sin(t * 5 + o.s) * dt * 2.2; o.v.z += Math.cos(t * 4 + o.s) * dt * 2.2; o.p.addScaledVector(o.v, dt); const g = Math.min(14, o.v.length() * 2.4 + 1) * dt; Q1.setFromAxisAngle(E.copy(o.w).normalize(), g); o.q.premultiply(Q1); if (o.p.y < 0.06) { o.p.y = 0.06; o.v.multiplyScalar(0.4); o.v.y = Math.max(o.v.y, 0); } }
      const dx = o.p.x - centro.x, dz = o.p.z - centro.z; if (dx * dx + dz * dz > this.R * this.R * 1.15) { const a = az(6.28), r = this.R * az(1, 0.55); o.p.set(centro.x + Math.cos(a) * r, 0.06, centro.z + Math.sin(a) * r); o.v.set(0, 0, 0); }
      M1.compose(o.p, o.q, E.setScalar(o.e)); this.m.setMatrixAt(i, M1);
    }); this.m.instanceMatrix.needsUpdate = true;
  }
}
const C2 = new THREE.Color(), Q1 = new THREE.Quaternion(), M1 = new THREE.Matrix4();

// ---------- polvo: borlas de aire pintadas ----------
class Polvo {
  constructor(n = 380) {
    this.n = n; this.i = 0; this.p = new Float32Array(n * 3).fill(-99); this.d = new Float32Array(n * 4); this.v = Array.from({ length: n }, () => V()); this.e = new Float32Array(n); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('d', new THREE.BufferAttribute(this.d, 4));
    this.m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uAlto: { value: 900 } }, vertexShader: 'attribute vec4 d; varying vec4 vD; uniform float uAlto; void main(){ vD=d; vec4 p=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=d.x<=0.?0.:uAlto*d.y*(1.7-.9*d.x)/-p.z; }',
      fragmentShader: `${RUIDO2} varying vec4 vD; void main(){ vec2 q=gl_PointCoord*2.-1.; float a=vD.z*6.28,l=length(q); q=mat2(cos(a),-sin(a),sin(a),cos(a))*q; float n=n2(q*2.2+vD.z*40.)*.6+n2(q*5.+vD.z*9.)*.4; float m=1.-l-(1.-n)*(.42+.55*(1.-vD.x)); if(m<.0) discard; vec3 c=mix(vec3(.62,.72,.62),vec3(.97,.98,.92),smoothstep(.0,.34,m+q.y*-.16)); gl_FragColor=vec4(c,smoothstep(0.,.10,m)*vD.w*smoothstep(0.,.35,vD.x));\n#include <colorspace_fragment>\n}` })); this.m.frustumCulled = false; this.m.renderOrder = 3;
  }
  suelta(p, v, tam = 0.4, alfa = 0.5, dur = 0.8) { const i = this.i = (this.i + 1) % this.n; p.toArray(this.p, i * 3); this.v[i].copy(v); this.d.set([1, tam * az(1.3, 0.7), Math.random(), alfa], i * 4); this.e[i] = 1 / dur; }
  mueve(dt) { for (let i = 0; i < this.n; i++) { if (this.d[i * 4] <= 0) continue; this.d[i * 4] -= dt * this.e[i]; const v = this.v[i]; v.multiplyScalar(Math.exp(-dt * 3)); v.y += dt * 0.5; this.p[i * 3] += v.x * dt; this.p[i * 3 + 1] += v.y * dt; this.p[i * 3 + 2] += v.z * dt; } this.m.geometry.attributes.position.needsUpdate = this.m.geometry.attributes.d.needsUpdate = true; }
}

// ---------- campo de viento: lo sienten las hojas y la hierba ----------
export class Campo {
  constructor() { this.f = []; this.base = V(0.9, 0, 0.3); this.uP = Array.from({ length: 8 }, () => new THREE.Vector4()); this.uD = Array.from({ length: 8 }, () => new THREE.Vector4()); }
  // empuje: hacia fuera (+) o hacia dentro (-); giro: remolino; sube: hacia arriba; dir: ráfaga recta
  fuente(o) { o = { p: V(), r: 1.5, empuje: 0, giro: 0, sube: 0, dir: null, vida: 0.4, t: 0, k: 0, ...o }; o.p = o.p.clone(); this.f.push(o); if (this.f.length > 24) this.f.shift(); return o; }
  en(p, t, s) { s.copy(this.base).multiplyScalar(0.55 + 0.45 * Math.sin(t * 0.8 + p.x * 0.3)); for (const f of this.f) { const x = p.x - f.p.x, z = p.z - f.p.z, y = p.y - f.p.y, d2 = x * x + z * z + y * y * 0.25, k = Math.exp(-d2 / (f.r * f.r)) * f.k; if (k < 0.01) continue; const l = Math.hypot(x, z) + 0.15; s.x += (x / l * f.empuje - z / l * f.giro + (f.dir?.x ?? 0)) * k; s.z += (z / l * f.empuje + x / l * f.giro + (f.dir?.z ?? 0)) * k; s.y += (f.sube + (f.dir?.y ?? 0)) * k; } return s; }
  mueve(dt) { for (const f of this.f) { f.t += dt; if (f.mov) f.p.addScaledVector(f.mov, dt); const u = f.t / f.vida; f.k = u < 0.12 ? u / 0.12 : 1 - ((u - 0.12) / 0.88) ** 1.5; } this.f = this.f.filter((f) => f.t < f.vida); const o = [...this.f].sort((a, b) => b.k * b.r - a.k * a.r); for (let i = 0; i < 8; i++) { const f = o[i]; if (f) { this.uP[i].set(f.p.x, f.p.z, f.r, f.k); this.uD[i].set(f.dir?.x ?? 0, f.dir?.z ?? 0, f.empuje, f.giro); } else this.uP[i].set(0, 0, 1, 0); } }
}

export class Aire {
  constructor(escena, escenaDef) { this.campo = new Campo(); this.c = new Cintas(); this.e = new Estela(); this.h = new Hojas(); this.p = new Polvo(); escena.add(this.c.malla, this.e.malla, this.h.m, this.p.m); escenaDef.add(this.c.sombra); this.proyectiles = []; this.t = 0; }
  mueve(dt, camara, centro) {
    this.t += dt; this.campo.mueve(dt);
    for (const b of this.proyectiles) { b.t += dt; b.p.addScaledVector(b.v, dt); b.o.position.copy(b.p); b.o.updateMatrixWorld(); if (b.f) b.f.p.copy(b.p); b.cada?.(b, dt); } this.proyectiles = this.proyectiles.filter((b) => { const s = b.t < b.vida && !b.fin; if (!s) { b.final?.(b); for (const c of b.cintas) c.vida = Math.min(c.vida, c.t + 0.18); } return s; });
    this.c.mueve(dt, camara); this.h.mueve(dt, this.t, this.campo, centro); this.p.mueve(dt);
  }
  // Arco en el plano (frente, lado) alrededor de un centro. Sirve para tajos y remolinos.
  arco({ o, centro = V(0, 1.15, 0), frente = V(0, 0, 1), lado = V(1, 0, 0), de = -1.6, a = 1.6, radio = 1.7, abre = 0.5, ancho = 0.22, n = 3, vida = 0.34, alfa = 0.95, suelto = true, sube = 0, retraso = 0, ovalo = 1 }) {
    const M = o.matrixWorld.clone(), eje = V().crossVectors(frente, lado).normalize();
    for (let i = 0; i < n; i++) { const r = radio * (1 + (i - (n - 1) / 2) * 0.13 + az(0.05, -0.05)), da = az(0.22, -0.22), y = az(0.09, -0.09) * (n > 1 ? 1 : 0), w = ancho * (i === (n >> 1) ? 1.35 : az(0.8, 0.3));
      this.c.nueva({ vida: vida * az(1.15, 0.85), ancho: w, alfa: alfa * (i === (n >> 1) ? 1 : 0.8), retraso: retraso + i * 0.012, sigue: suelto ? null : o, curva: (u, t, s) => { const g = de + da + (a - de) * u, R = r * (1 + abre * t * 0.5); s.copy(centro).addScaledVector(frente, Math.cos(g) * R * ovalo).addScaledVector(lado, Math.sin(g) * R).addScaledVector(eje, y + sube * u); if (suelto) s.applyMatrix4(M); } }); }
  }
  anillo(p, r0, r1, { n = 3, vida = 0.5, ancho = 0.22, alto = 0.08, alfa = 0.9 } = {}) { for (let i = 0; i < n; i++) { const f = az(6.28), k = az(1.1, 0.85), y = alto + i * 0.05; this.c.nueva({ vida: vida * k, ancho: ancho * az(1.2, 0.5), alfa, retraso: i * 0.03, curva: (u, t, s) => { const g = f + u * 5.6, R = r0 + (r1 * k - r0) * (1 - (1 - t) ** 2.6); s.set(p.x + Math.cos(g) * R, p.y + y + Math.sin(g * 3 + f) * 0.05 + t * 0.12, p.z + Math.sin(g) * R); } }); } }
  polvareda(p, n, fuerza, tam = 0.45, alfa = 0.5, sube = 0.5) { for (let i = 0; i < n; i++) { const a = i / n * 6.28 + az(0.5), v = V(Math.cos(a) * fuerza * az(1.1, 0.6), az(sube), Math.sin(a) * fuerza * az(1.1, 0.6)); this.p.suelta(V(p.x + v.x * 0.05, p.y + 0.12, p.z + v.z * 0.05), v, tam, alfa, az(1, 0.6)); } }
  rafaga(p, dir, largo, { n = 8, radio = 0.6, vida = 0.35, ancho = 0.09, alto = 1, alfa = 0.9 } = {}) { const d = dir.clone().normalize(), l = V(-d.z, 0, d.x); for (let i = 0; i < n; i++) { const a = az(6.28), r = radio * Math.sqrt(Math.random()), ox = Math.cos(a) * r, oy = Math.sin(a) * r * 0.9, k = az(1.1, 0.6), f = az(6), ini = az(0.25) * largo; this.c.nueva({ vida: vida * az(1.2, 0.7), ancho: ancho * az(1.5, 0.5), alfa: alfa * az(1, 0.6), retraso: az(0.06), curva: (u, t, s) => { s.copy(p).addScaledVector(d, ini + u * largo * k).addScaledVector(l, ox * (1 + 0.5 * u) + Math.sin(u * 5 + f) * 0.05); s.y += alto + oy + Math.cos(u * 4 + f) * 0.05; } }); } }
  impacto(p, fuerza = 1) {
    this.campo.fuente({ p, r: 2.2 * fuerza, empuje: 16 * fuerza, sube: 5, vida: 0.3 });
    for (let i = 0; i < 9 * fuerza; i++) { const d = V(az(1, -1), az(1, -0.5), az(1, -1)).normalize(), l = az(1.5, 0.6) * fuerza; this.c.nueva({ vida: az(0.3, 0.18), ancho: 0.10 * fuerza, curva: (u, t, s) => s.copy(p).addScaledVector(d, (0.15 + u) * l * (0.5 + t)) }); }
    for (let i = 0; i < 6; i++) this.p.suelta(p.clone().add(V(az(0.3, -0.3), az(0.3, -0.3), az(0.3, -0.3))), V(az(3, -3), az(3), az(3, -3)), 0.5 * fuerza, 0.55, 0.5);
  }
  // ---- técnicas; o es el cuerpo del protagonista (mira a +Z) ----
  tajo(k, o) {
    const p = o.position, fr = V(0, 0, 1).applyQuaternion(o.quaternion);
    if (k === 1) { this.arco({ o, lado: V(0.78, -0.62, 0), de: -1.55, a: 1.35, radio: 1.65, n: 3, centro: V(0, 1.15, 0.1) }); this.campo.fuente({ p: p.clone().addScaledVector(fr, 1), r: 1.7, dir: fr.clone().multiplyScalar(9).setY(2), vida: 0.25 }); }
    if (k === 2) { this.arco({ o, lado: V(-1, 0.06, 0), de: -1.5, a: 1.6, radio: 1.8, n: 4, centro: V(0, 1.15, 0.1), ancho: 0.24 }); this.campo.fuente({ p: p.clone().addScaledVector(fr, 1), r: 2, giro: -10, dir: fr.clone().multiplyScalar(5), vida: 0.3 }); }
    if (k === 3) { for (let i = 0; i < 3; i++) this.arco({ o, lado: V(1, 0.05 * (i - 1), 0), de: -2.4 + i * 0.5, a: 3.7, radio: 1.75 + i * 0.55, n: 3, centro: V(0, 0.95 + i * 0.16, 0.2), ancho: 0.30 - i * 0.04, vida: 0.46 + i * 0.07, retraso: i * 0.05, abre: 0.9 }); this.anillo(p, 0.6, 3.6, { n: 3, ancho: 0.30 }); this.polvareda(p, 18, 6, 0.55); this.campo.fuente({ p, r: 3.4, empuje: 9, giro: 15, sube: 5, vida: 0.6 }); }
    if (k === 4) { this.arco({ o, lado: V(0, -1, 0), de: -1.8, a: 1.3, radio: 1.7, n: 3, centro: V(0, 1.2, 0.1), ancho: 0.26 }); }
  }
  mediaLuna(o, choca) {
    const fr = V(0, 0, 1).applyQuaternion(o.quaternion), g = new THREE.Object3D(); g.quaternion.copy(o.quaternion); const p = o.position.clone().addScaledVector(fr, 0.9); p.y += 1.15; g.position.copy(p); g.updateMatrixWorld(); const lado = V(0.62, 0.78, 0), cintas = [];
    this.arco({ o, lado, de: -1.7, a: 1.5, radio: 1.7, n: 4, ancho: 0.3 });
    for (let i = 0; i < 6; i++) { const e = 1 - i * 0.09, z = -i * 0.16, f = az(6); cintas.push(this.c.nueva({ sigue: g, vida: 0.86, entero: 1, alfa: 0.98 - i * 0.11, ancho: 0.50 - i * 0.055, perfil: (u) => Math.sin(Math.PI * u) ** 0.8, curva: (u, t, s) => { const a = (u - 0.5) * 2.7, k = (0.7 + 1.0 * Math.min(1, t * 4)) * e; s.set(0, 0, (Math.cos(a) - 1) * 1.15 * k + 0.4 + z + Math.sin(t * 40 + f) * 0.015).addScaledVector(lado, Math.sin(a) * 1.45 * k); } })); }
    const f = this.campo.fuente({ p, r: 2.1, dir: fr.clone().multiplyScalar(17).setY(5), giro: 4, vida: 0.95 }); let polvo = 0;
    this.proyectiles.push({ o: g, p, v: fr.clone().multiplyScalar(21), t: 0, vida: 0.82, f, cintas, golpes: 0, cada: (b, dt) => { polvo += dt; if (polvo > 0.022) { polvo = 0; this.p.suelta(V(b.p.x + az(0.5, -0.5), 0.15, b.p.z + az(0.5, -0.5)), V(az(2, -2), az(1.2), az(2, -2)), 0.5, 0.45, 0.7); this.rafaga(V(b.p.x, 0, b.p.z), fr, -2.2, { n: 1, radio: 0.9, vida: 0.36, ancho: 0.12, alto: 1.1 }); } choca?.(b); }, final: (b) => { this.anillo(V(b.p.x, 0.5, b.p.z), 0.2, 1.8, { n: 2, vida: 0.35 }); } });
  }
  columna(o) {
    const p = o.position.clone(); p.y = 0; this.campo.fuente({ p, r: 3.0, giro: 14, sube: 20, empuje: -4, vida: 1.2 }); this.anillo(p, 0.3, 3.4, { n: 4, ancho: 0.38, vida: 0.6 }); this.polvareda(p, 24, 4.5, 0.6, 0.55, 2);
    // tres capas: núcleo que sube recto, hélice media y cinta ancha exterior
    for (let i = 0; i < 26; i++) { const c = i % 3, f = az(6.28), r = [0.45, 0.95, 1.5][c] * az(1.15, 0.85), h = [6.4, 5.2, 3.8][c] * az(1.1, 0.8), v = [1.6, 4.2, 5.2][c], sal = az(0.42), w = [0.14, 0.24, 0.36][c] * az(1.2, 0.7);
      this.c.nueva({ vida: az(0.85, 0.6), retraso: sal, ancho: w, alfa: [0.75, 0.95, 0.9][c], curva: (u, t, s) => { const a = f + u * v + t * 4.5, y = (u * 0.75 + t * 0.55) * h, R = r * (0.55 + 0.16 * y); s.set(p.x + Math.cos(a) * R, y, p.z + Math.sin(a) * R); } }); }
  }
  // Escudo: se llama mientras se mantiene el bloqueo
  escudo(o, dt) { this.ac = (this.ac ?? 0) + dt; while (this.ac > 0.026) { this.ac -= 0.026; const e = V(az(0.7, -0.7), az(0.7, -0.7), 1).normalize(), l = V(0, 1, 0).cross(e).normalize(), m = V().crossVectors(e, l), f = az(6.28), r = az(0.98, 0.42), z = Math.sqrt(Math.max(0, 1.02 - r * r)) * 0.75; this.c.nueva({ sigue: o, vida: az(0.42, 0.26), ancho: az(0.19, 0.07), alfa: az(0.95, 0.55), curva: (u, t, s) => { const a = f - u * 2.7 - t * 5.5; s.set(0.04, 1.14, 0.18).addScaledVector(l, Math.cos(a) * r).addScaledVector(m, Math.sin(a) * r).addScaledVector(e, z); } }); } const p = V(0, 0, 0.9).applyMatrix4(o.matrixWorld); if (!this.fe || this.fe.t > 0.16) this.fe = this.campo.fuente({ p, r: 1.6, giro: 9, empuje: 4, vida: 0.3 }); }
  desvia(o) { const p = V(0, 1.15, 0.8).applyMatrix4(o.matrixWorld); for (let i = 0; i < 3; i++) this.arco({ o, centro: V(0, 1.15, 0.45), frente: V(0, 1, 0.1), lado: V(1, 0, 0.1), de: i * 2, a: i * 2 + 4.6, radio: 0.7 + i * 0.3, n: 2, abre: 2.6, ancho: 0.26, vida: 0.36 }); this.impacto(p, 1.2); this.anillo(o.position, 0.5, 3, { n: 2 }); }
  impulso(o, dir) { const p = o.position.clone(); this.anillo(p, 0.2, 1.7, { n: 2, vida: 0.34 }); this.polvareda(p, 11, 3.6, 0.45); this.rafaga(p.clone().addScaledVector(dir, -0.8), dir, 3.9, { n: 11, radio: 0.62, alto: 0.85, vida: 0.38, ancho: 0.11 }); const l = V(-dir.z, 0, dir.x); for (let i = 0; i < 3; i++) { const f = i * 2.1; this.c.nueva({ vida: 0.42, ancho: 0.17, retraso: i * 0.02, curva: (u, t, s) => { const a = f + u * 6.5, R = 0.55 + 0.35 * t; s.copy(p).addScaledVector(dir, u * 3.3 - 0.4).addScaledVector(l, Math.cos(a) * R); s.y += 0.85 + Math.sin(a) * R; } }); } this.campo.fuente({ p, r: 1.9, dir: dir.clone().multiplyScalar(-10).setY(3), empuje: 5, vida: 0.35 }); this.campo.fuente({ p: p.clone().addScaledVector(dir, 1.8), r: 1.8, dir: dir.clone().multiplyScalar(12), vida: 0.3 }); }
  soplo(p, k = 1) { this.anillo(p, 0.15, 1.3 * k, { n: 2, vida: 0.34, ancho: 0.16 }); this.polvareda(p, Math.round(9 * k), 2.6 * k, 0.38); this.campo.fuente({ p, r: 1.4 * k, empuje: 9 * k, sube: 2, vida: 0.3 }); }
  // El aire entra en la vaina: espirales hacia dentro
  aspira(o, boca, dt, fuerza) { this.as = (this.as ?? 0) + dt; while (this.as > 0.017) { this.as -= 0.017; const f = az(6.28), h = az(1.3, -0.7), R = az(2.7, 1.3), g = az(3.4, 1.8), b = boca.clone(); this.c.nueva({ vida: az(0.36, 0.22), ancho: az(0.16, 0.05) * (0.7 + fuerza * 0.6), alfa: az(1, 0.6), curva: (u, t, s) => { const k = (1 - u) ** 1.35, a = f + u * g; s.set(b.x + Math.cos(a) * R * k, b.y + h * k, b.z + Math.sin(a) * R * k); } }); } if (!this.fa || this.fa.t > 0.12) this.fa = this.campo.fuente({ p: o.position, r: 3.2, empuje: -10 * fuerza, giro: 8 * fuerza, sube: 1.5, vida: 0.24 }); }
  relampago(o, ini, fin) {
    const d = fin.clone().sub(ini).setY(0), L = d.length(); d.normalize(); this.anillo(ini, 0.2, 3.4, { n: 4, ancho: 0.32 }); this.polvareda(ini, 20, 7, 0.6); this.rafaga(ini, d, L + 2.5, { n: 24, radio: 1.0, vida: 0.55, ancho: 0.15, alto: 0.95 });
    this.arco({ o, centro: V(0, 1.12, -0.2), lado: V(-1, 0.05, 0), de: -1.75, a: 1.75, radio: 3.3, n: 5, ancho: 0.30, vida: 0.42, abre: 0.25 }); for (let i = 0; i < 5; i++) this.campo.fuente({ p: ini.clone().addScaledVector(d, L * i / 4), r: 2.2, dir: d.clone().multiplyScalar(20).setY(3), empuje: 6, vida: 0.4 });
  }
  estallido(ini, fin) { const c = ini.clone().lerp(fin, 0.55), o = new THREE.Object3D(); o.position.copy(c); o.lookAt(c.clone().add(fin).sub(ini)); o.updateMatrixWorld(); for (let i = 0; i < 6; i++) { const a = i * 1.05 + az(0.4), l = V(Math.cos(a), Math.sin(a), az(0.4, -0.4)).normalize(); this.arco({ o, centro: V(az(0.8, -0.8), 1.2, az(1.6, -1.6)), frente: V(az(0.5, -0.5), 0, 1).normalize(), lado: l, de: -1.3, a: 1.3, radio: az(2.6, 1.5), n: 2, ancho: 0.22, vida: 0.34, retraso: i * 0.035 }); } this.anillo(c, 0.6, 5, { n: 5, ancho: 0.4, vida: 0.7 }); this.polvareda(c, 30, 9, 0.8, 0.6, 3); this.campo.fuente({ p: c, r: 4.2, empuje: 18, giro: 6, sube: 9, vida: 0.7 }); }
  planea(o, dt) { this.ap = (this.ap ?? 0) + dt; while (this.ap > 0.05) { this.ap -= 0.05; const f = az(6.28), r = az(0.75, 0.3); this.c.nueva({ sigue: o, vida: 0.4, ancho: az(0.14, 0.06), alfa: 0.8, curva: (u, t, s) => { const a = f + u * 3.6 + t * 3; s.set(Math.cos(a) * r * (1 + u * 0.4), -0.35 + u * 0.8 - t * 0.2, Math.sin(a) * r * (1 + u * 0.4)); } }); } }
}
