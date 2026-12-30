// Las bestias malditas: animaciones, maldiciones que se rompen y liberación. Cada una se describe con una ficha.
import * as THREE from 'three';
import { modelo } from './carga.js';
import { estado, vestirMalla } from './tinta.js';

export const BUEY = {
  modelo: 'jefe_buey', bucles: ['reposo', 'andar', 'trote', 'embestida', 'aturdido', 'tumbado', 'dormido', 'rendido'], sigue: { liberado: 'tumbado', aviso_embestida: 'embestida', derribado: 'rendido' }, liberado: 'liberado', molinos: 3, frente: 1,
  cuelga: [['cuelgaL', 0.8], ['cuelgaP', 0.7], ['cuelgaR', 0.8], ['cuelgaQ', 0.6], ['argolla', 0.3], ['soga', 0.65], ['flancoL', 1, 0.45], ['flancoR', 1, 0.45]],
  mueven: [['cuello', 1.3, 0.5], ['cabeza', 1.7, 0.7], ['pecho', 0.6, 0.6], ['lomo', 0.45, 0.45], ['pelvis', 0.3, 1.0], ['santuario', 1.5, 1.5]],
  parte: { pelo: { pelo: true, linea: 0.0038 }, pelofino: { pelo: true, linea: 0, sombraPropia: false }, verde: { linea: 0.0035, sombra: [0.50, 0.58, 0.62] }, flores: { linea: 0 } },
};
export const GRULLA = {
  modelo: 'jefe_grulla', bucles: ['reposo', 'guardia', 'andar', 'correr', 'dormida', 'vuelo', 'planeo', 'picado', 'clavada', 'aturdida', 'rendida'], sigue: { derribada: 'rendida', despegue: 'vuelo', alzarse: 'guardia', despertar: 'guardia', picotazo: 'guardia', doble: 'guardia', aletazo: 'guardia', giro: 'guardia', plumas: 'guardia', aterriza: 'guardia', impacto: 'guardia', grito: 'guardia', golpe: 'guardia' }, liberado: 'liberada', molinos: 0, frente: 0.4,
  cuelga: [['cascabelC', 0.35], ['cascabelL', 0.35], ['cascabelR', 0.35], ['cintaL', 0.6]],
  mueven: [['cuello1', 0.7, 0.4], ['cuello3', 1.0, 0.5], ['cabeza', 1.3, 0.8], ['pecho', 0.5, 0.5], ['cuerpo', 0.35, 0.5]],
  parte: { plumas: { pelo: true, linea: 0.0042 } },
};
export const ARMINO = {
  modelo: 'jefe_armino', bucles: ['reposo', 'guardia', 'andar', 'correr', 'dormida', 'clavada', 'rueda', 'rayo', 'aturdida', 'rendida', 'sentado'], sigue: { derribada: 'rendida', despertar: 'guardia', alzarse: 'guardia', zarpazo: 'guardia', doble: 'guardia', clavar: 'clavada', arranca: 'guardia', rueda_in: 'rueda', rueda_out: 'guardia', hundir: 'hundir', emerger: 'guardia', cadenazo: 'guardia', ventisca: 'guardia', tensa: 'rayo', frena: 'guardia', grito: 'guardia', golpe: 'guardia', liberada: 'sentado', mimo: 'sentado' }, liberado: 'liberada', molinos: 0, frente: 0.2,
  cuelga: [['orejaL', 0.25, 0.25], ['orejaR', 0.25, 0.25]], cadena: { huesos: Array.from({ length: 9 }, (_, i) => `cadena${i}`), padre: 'cola5', paso: 0.36, peso: 0.26 },
  // filo de cada hoz en reposo: talón, mitad y punta (metros, ejes del juego)
  puntas: { hozL: [[0.74, 0.66, 1.26], [0.94, 2.06, 0.20], [0.90, 1.40, -1.48]], hozR: [[-0.74, 0.66, 1.26], [-0.94, 2.06, 0.20], [-0.90, 1.40, -1.48]], cabeza: [[0, 2.95, 4.15]] },
  mueven: [['cuello1', 0.7, 0.3], ['cuello2', 0.8, 0.3], ['cabeza', 1.0, 0.4], ['pecho', 0.35, 0.3], ['lomo2', 0.25, 0.4], ['cola1', 0.4, 1.2]],
  parte: { pelaje: { pelo: true, linea: 0.0045 } },
};
const SOMBRA = [0.57, 0.55, 0.66];

// Cosa que cuelga de un hueso: un péndulo con una sola masa, siempre buscando el suelo
export class Colgante {
  constructor(hueso, largo, libertad = 1) {
    Object.assign(this, { hueso, largo, libertad }); this.base = hueso.quaternion.clone(); this.punta = null; this.vel = new THREE.Vector3();
    this.eje = new THREE.Vector3(0, 1, 0); // los huesos de Blender apuntan por su eje Y
  }
  mueve(dt, viento) {
    const h = this.hueso; h.quaternion.copy(this.base); h.updateWorldMatrix(true, false);
    const a = Colgante.a.setFromMatrixPosition(h.matrixWorld), q = Colgante.q.setFromRotationMatrix(Colgante.m.extractRotation(h.matrixWorld)), rig = Colgante.b.copy(this.eje).applyQuaternion(q);
    this.punta ??= a.clone().addScaledVector(rig, this.largo);
    this.vel.y -= 9.8 * dt; this.vel.addScaledVector(viento, dt); this.vel.multiplyScalar(Math.exp(-1.6 * dt));
    const antes = Colgante.c.copy(this.punta); this.punta.addScaledVector(this.vel, dt);
    const d = Colgante.d.copy(this.punta).sub(a).normalize(); if (this.libertad < 1) d.lerp(rig, 1 - this.libertad).normalize();
    this.punta.copy(a).addScaledVector(d, this.largo); this.vel.copy(this.punta).sub(antes).divideScalar(Math.max(dt, 1e-3)).clampLength(0, 14);
    const giro = Colgante.g.setFromUnitVectors(rig, d), padre = Colgante.p.setFromRotationMatrix(Colgante.m.extractRotation(h.parent.matrixWorld));
    h.quaternion.copy(padre.invert().multiply(giro).multiply(q));
  }
}
for (const k of ['a', 'b', 'c', 'd']) Colgante[k] = new THREE.Vector3(); for (const k of ['q', 'g', 'p']) Colgante[k] = new THREE.Quaternion(); Colgante.m = new THREE.Matrix4();

// Cadena de verdad: cada eslabón es un punto con peso que tira del siguiente y arrastra por el suelo
export class Cadena {
  constructor(huesos, d) { this.h = d.huesos.map((n) => huesos[n]); this.padre = huesos[d.padre]; this.n = this.h.length; this.l = d.paso; this.fin = d.peso; this.p = Array.from({ length: this.n + 1 }, () => new THREE.Vector3()); this.a = this.p.map((x) => x.clone()); this.lista = false; this.tira = null; this.largo = (i) => this.l + (i === this.n - 1 ? this.fin : 0); this.eje = new THREE.Vector3(0, 1, 0); this.v = 0; }
  // tira: { c, f, y } empuja hacia fuera desde c y busca la altura y
  mueve(dt) {
    const { p, a, n } = this, V = Cadena.v, o = V.setFromMatrixPosition(this.h[0].matrixWorld); if (!this.lista || o.distanceTo(p[0]) > 6) { const d = Cadena.w.copy(this.eje).applyQuaternion(Cadena.q.setFromRotationMatrix(Cadena.m.extractRotation(this.h[0].matrixWorld))); for (let i = 0; i <= n; i++) { p[i].copy(o).addScaledVector(d, i * this.l); a[i].copy(p[i]); } this.lista = true; }
    const am = Math.exp(-1.1 * dt); for (let i = 1; i <= n; i++) { const x = p[i].x, y = p[i].y, z = p[i].z, roz = p[i].y < 0.16 ? Math.exp(-5 * dt) : am; p[i].set(x + (x - a[i].x) * roz, y + (y - a[i].y) * am - 22 * dt * dt, z + (z - a[i].z) * roz); a[i].set(x, y, z); const t = this.tira; if (t) { const dx = p[i].x - t.c.x, dz = p[i].z - t.c.z, l = Math.hypot(dx, dz) || 1; p[i].x += dx / l * t.f * dt * dt; p[i].z += dz / l * t.f * dt * dt; p[i].y += (t.y - p[i].y) * Math.min(1, dt * 9); } }
    p[0].copy(o); for (let k = 0; k < 10; k++) { for (let i = 0; i < n; i++) { const L = this.largo(i), d = Cadena.w.copy(p[i + 1]).sub(p[i]), l = d.length() || 1e-3, e = (l - L) / l; if (i === 0) p[1].addScaledVector(d, -e); else { const w = i === n - 1 ? 0.15 : 0.5; p[i].addScaledVector(d, e * (1 - w)); p[i + 1].addScaledVector(d, -e * w); } } p[0].copy(o); }
    for (let i = 1; i <= n; i++) { const m = i === n ? 0.27 : 0.05; if (p[i].y < m) p[i].y = m; } this.v = p[n].distanceTo(a[n]) / Math.max(dt, 1e-3);
    // los huesos siguen a los puntos, de la cola hacia el peso
    for (let i = 0; i < n; i++) { const h = this.h[i], d = Cadena.w.copy(p[i + 1]).sub(p[i]).normalize(), Q = Cadena.q.setFromRotationMatrix(Cadena.m.extractRotation(h.parent.matrixWorld)), q = Cadena.r.copy(Q).multiply(this.base?.[i] ?? h.quaternion), y = V.copy(this.eje).applyQuaternion(q); h.quaternion.copy(Q.invert().multiply(Cadena.g.setFromUnitVectors(y, d)).multiply(q)); h.updateMatrix(); h.matrixWorld.multiplyMatrices(h.parent.matrixWorld, h.matrix); }
  }
}
for (const k of ['v', 'w']) Cadena[k] = new THREE.Vector3(); for (const k of ['q', 'r', 'g']) Cadena[k] = new THREE.Quaternion(); Cadena.m = new THREE.Matrix4();

// Cenizas que se lleva el viento
export class Cenizas {
  constructor(n = 1400) {
    this.n = n; this.i = 0; this.pos = new Float32Array(n * 3).fill(-99); this.vel = new Float32Array(n * 3); this.vida = new Float32Array(n * 2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('vida', new THREE.BufferAttribute(this.vida, 2));
    this.puntos = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uAlto: { value: 900 } },
      vertexShader: 'attribute vec2 vida; varying vec2 v; uniform float uAlto; void main(){ v=vida; vec4 p=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=uAlto*(.040+.075*vida.y)*smoothstep(0.,.25,vida.x)/-p.z; }',
      fragmentShader: 'varying vec2 v; void main(){ vec2 q=gl_PointCoord-.5; float a=v.y*6.28+v.x*5.; q=mat2(cos(a),-sin(a),sin(a),cos(a))*q; if(v.x<=0.||abs(q.x)*1.7+abs(q.y)>.42) discard; vec3 c=mix(vec3(.07,.05,.06),vec3(1.,.42,.10),smoothstep(.70,1.,v.x)*step(.45,v.y)); gl_FragColor=vec4(c,smoothstep(0.,.3,v.x)); }' }));
    this.puntos.frustumCulled = false;
  }
  suelta(p, fuerza = 1) {
    const i = this.i = (this.i + 1) % this.n, r = () => Math.random() - 0.5; this.pos.set([p.x, p.y, p.z], i * 3); this.vel.set([r() * 1.6 * fuerza, (0.5 + Math.random() * 1.6) * fuerza, r() * 1.6 * fuerza], i * 3); this.vida.set([1, Math.random()], i * 2);
  }
  mueve(dt, t, v) {
    for (let i = 0; i < this.n; i++) { if (this.vida[i * 2] <= 0) continue; const k = i * 3; this.vida[i * 2] -= dt * (0.22 + 0.2 * this.vida[i * 2 + 1]);
      this.vel[k] += (v.x * 0.9 + Math.sin(t * 2 + i) * 1.1 - this.vel[k]) * dt; this.vel[k + 1] += (0.55 + Math.cos(t * 1.7 + i * 2) * 0.7 - this.vel[k + 1]) * dt; this.vel[k + 2] += (v.z * 0.9 + Math.cos(t * 1.3 + i) * 1.1 - this.vel[k + 2]) * dt;
      for (let j = 0; j < 3; j++) this.pos[k + j] += this.vel[k + j] * dt; }
    this.puntos.geometry.attributes.position.needsUpdate = this.puntos.geometry.attributes.vida.needsUpdate = true;
  }
}

export async function crearJefe(D, avance) {
  const BUCLES = new Set(D.bucles), SIGUE = D.sigue, gltf = await modelo(D.modelo, avance), raiz = gltf.scene, comun = estado(), costra = [0, 1, 2].map(() => ({ value: 0 })), partes = {}, huesos = {}, mallas = [];
  raiz.traverse((o) => { if (o.isSkinnedMesh) mallas.push(o); if (o.isBone) huesos[o.name] = o; });
  for (const o of mallas) {
    const n = (o.name.match(/^X_([a-z]+\d?)/) ?? o.parent.name.match(/^X_([a-z]+\d?)/))[1], op = { libre: true, sombra: SOMBRA, trazo: 0.4, linea: 0.006 }; partes[n] = o;
    Object.assign(op, D.parte[n]);
    if (n.startsWith('maldicion')) op.disuelve = costra[+n.at(-1)];
    vestirMalla(o, comun, op);
  }
  // puntos fijos a un hueso (filos, hocico): se guardan en reposo y luego se leen allá donde estén
  const puntas = {}; if (D.puntas) { raiz.updateMatrixWorld(true); for (const [n, L] of Object.entries(D.puntas)) puntas[n] = L.map((v) => huesos[n].worldToLocal(new THREE.Vector3(...v))); }
  const cadena = D.cadena && new Cadena(huesos, D.cadena); if (cadena) cadena.base = cadena.h.map((h) => h.quaternion.clone());
  const mezcla = new THREE.AnimationMixer(raiz), clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mezcla.clipAction(c)])); let actual = null;
  function anima(n, paso = 0.22, vel = 1) {
    const a = clips[n]; if (a === actual && BUCLES.has(n)) { a.timeScale = vel; return a; } a.reset(); a.timeScale = vel; a.setLoop(BUCLES.has(n) ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.play(); if (actual && actual !== a) actual.crossFadeTo(a, paso); actual = a; return a;
  }
  mezcla.addEventListener('finished', (e) => { const n = e.action.getClip().name; if (n !== jefe.clip) return; /* una animación que ya se iba no manda */ if (jefe.alAcabar?.(n)) return; anima(SIGUE[n] ?? 'reposo', 0.3); });
  const cuelga = D.cuelga.map(([n, l, f]) => new Colgante(huesos[n], l, f));
  const molinos = [0, 1, 2].slice(0, D.molinos).map((i) => ({ h: huesos[`molino${i}`], base: huesos[`molino${i}`].quaternion.clone(), a: i, v: 1 + i * 0.3 })), cenizas = new Cenizas(), giro = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3();
  let libreT = -1, t = 0; const tmpS = new THREE.Vector3(), tmpP = new THREE.Vector3(), eul = new THREE.Euler(), mue = Object.fromEntries(D.mueven.map(([n]) => [n, { h: huesos[n], a: new THREE.Vector3(), v: new THREE.Vector3() }]));
  // Un punto al azar de la costra, tal como está colocada ahora mismo
  const puntoCostra = (k) => { const o = partes[`maldicion${k}`]; return o.localToWorld(o.getVertexPosition(Math.floor(Math.random() * o.geometry.attributes.position.count), p)); };
  const jefe = {
    raiz, cenizas, cadena, huesos, punta: (n, i, v) => v.copy(puntas[n][i]).applyMatrix4(huesos[n].matrixWorld), clips, partes, ficha: D, anima, mezcla, get libre() { return libreT >= 0; }, get clip() { return actual?.getClip().name; }, rotas: [false, false, false],
    romper(k) { if (jefe.rotas[k]) return; jefe.rotas[k] = true;  },
    liberar() { if (jefe.libre) return; libreT = 0; anima(D.liberado, 0.35); },
    // encaja un golpe: onda en el pelo, sacudida del cuerpo hacia el lado contrario y ascuas que saltan
    sacude(p, dir, f) { comun.uGolpe.value.set(p.x, p.y, p.z, 0); comun.uFuerza.value = Math.min(1.5, 0.55 + f * 0.35); const l = tmpS.copy(dir).applyQuaternion(giro.copy(raiz.quaternion).invert()), k = Math.min(3.2, 0.7 + f * 0.75), z = tmpP.copy(p).sub(raiz.position).applyQuaternion(giro).z; for (const [m, w] of D.mueven.map(([n, a, b]) => [mue[n], z > D.frente ? a : b])) { m.v.z += -l.x * 2.6 * k * w; m.v.x += l.z * 1.8 * k * w; m.v.y += l.x * (z > 0 ? 1.7 : -1.7) * k * w; } for (let i = 0; i < 6 + f * 9; i++) cenizas.suelta(tmpP.set(p.x + (Math.random() - 0.5) * 0.5, p.y + (Math.random() - 0.5) * 0.5, p.z + (Math.random() - 0.5) * 0.5), 1.4 + f * 0.9); },
    vela(x) { comun.uVela.value = x; }, destello(x) { comun.uFlash.value = x; }, comun,
    maldecir() { libreT = -1; raiz.position.y = 0; if (cadena) { cadena.lista = false; cadena.tira = null; } jefe.rotas.fill(false); costra.forEach((c) => (c.value = 0)); comun.uLibre.value = 0; if (partes.flores) partes.flores.morphTargetInfluences[0] = 0; anima('reposo', 0.4); },
    mueve(dt, viento) {
      dt = Math.min(dt, 0.05); t += dt; comun.uTiempo.value = t; comun.uViento.value = 0.35 + viento.length() * 0.16; for (const m of Object.values(mue)) if (m.q) m.h.quaternion.copy(m.q);
      mezcla.update(dt * (jefe.ritmo ?? 1)); comun.uHielo.value += ((jefe.hielo ?? 0) - comun.uHielo.value) * (1 - Math.exp(-dt * 5)); comun.uGolpe.value.w += dt; comun.uFlash.value *= Math.exp(-dt * 5);
      for (const m of Object.values(mue)) { m.v.addScaledVector(m.a, -130 * dt).multiplyScalar(Math.exp(-dt * 11)); m.a.addScaledVector(m.v, dt); m.a.clampLength(0, 0.42); (m.q ??= new THREE.Quaternion()).copy(m.h.quaternion); m.h.quaternion.multiply(giro.setFromEuler(eul.set(m.a.x, m.a.y, m.a.z))); }
      if (libreT >= 0) { libreT += dt; [0.4, 0.8, 1.2].forEach((s, k) => { if (libreT > s) jefe.rotas[k] = true; }); comun.uLibre.value = THREE.MathUtils.smoothstep(libreT, 1.5, 4.6); if (partes.flores) partes.flores.morphTargetInfluences[0] = THREE.MathUtils.smootherstep(libreT, 3.4, 6.2); }
      for (let k = 0; k < 3; k++) if (jefe.rotas[k] && costra[k].value < 1) { costra[k].value = Math.min(1, costra[k].value + dt * 0.55); for (let i = 0; i < 7; i++) cenizas.suelta(puntoCostra(k), 1.2); }
      raiz.updateWorldMatrix(true, true); for (const c of cuelga) c.mueve(dt, viento); if (cadena && raiz.visible && (jefe.ritmo ?? 1) > 0) { const n = Math.min(4, Math.ceil(dt / 0.009)); for (let i = 0; i < n; i++) cadena.mueve(dt / n); }
      for (const m of molinos) { m.v += (1.2 + viento.length() * 2.6 - m.v) * dt * 0.8; m.a += m.v * dt; m.h.quaternion.copy(m.base).multiply(giro.setFromAxisAngle(Y, m.a)); }
      cenizas.mueve(dt, t, viento);
    },
  };
  if (partes.flores) partes.flores.morphTargetInfluences[0] = 0; anima('reposo', 0); return jefe;
}
