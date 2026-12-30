// El guerrero: movimiento, combos, técnicas de aire y qué animación toca en cada momento.
import * as THREE from 'three';
import { modelo } from './carga.js';
import { estado, vestir } from './tinta.js';
import { Telas } from './telas.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Y = V(0, 1, 0), BUCLES = new Set(['reposo', 'correr', 'guardia', 'correr_arma', 'caer', 'bloquear']), CON_VAINA = new Set(['reposo', 'correr', 'sacar', 'envainar', 'desenvaine']);
const CORRE = 5.7, SALTO = 7.4, PESO = 19;
export const COSTE = { esquiva: 10, viento: 22, ascenso: 26, desenvaine: 40 };

export async function crearProtagonista({ aire, sonido, camara, golpea }, avance) {
  const gltf = await modelo('protagonista', avance), cuerpo = new THREE.Object3D(), comun = estado(), H = {}, mezcla = new THREE.AnimationMixer(gltf.scene); cuerpo.add(gltf.scene); gltf.scene.position.y = 0.018; vestir(gltf.scene, comun); gltf.scene.traverse((o) => { if (o.isBone) H[o.name] = o; });
  const clips = Object.fromEntries(gltf.animations.map((c) => [c.name, mezcla.clipAction(c)])), dura = (n) => clips[n].getClip().duration; cuerpo.updateMatrixWorld(true);
  const lista = (b, n, s = '') => Array.from({ length: n }, (_, i) => `${b}${i + 1}${s}`), piernas = [0, 1, 2, 3];
  const telas = new Telas(H, [
    { nombres: lista('coleta', 5), largo: 0.11, rigidez: 0.16, peso: 7, freno: 2.4, aire: 3.2, radio: 0.03, choca: [4, 5], doblez: 0.62, bajo: true, detras: true },
    ...['L', 'R'].map((s) => ({ nombres: lista('mechon', 3, s), largo: 0.1, rigidez: 0.5, peso: 6, freno: 4, aire: 1.1, radio: 0.015, choca: [4], doblez: 0.5, bajo: true })),
    { nombres: lista('panuelo', 6), largo: 0.13, rigidez: 0.30, peso: 4.5, freno: 1.5, aire: 5.5, radio: 0.03, choca: [5], doblez: 1.1, bajo: true, detras: true },
    ...[0, 1, 2, 3, 4, 5, 6, 7].map((k) => ({ nombres: [`falda${k}_1`, `falda${k}_2`], largo: 0.2, rigidez: 0.9, peso: 7, freno: 6, aire: 0.9, radio: 0.05, choca: piernas })),
    ...[0, 1, 2, 3, 4].map((k) => ({ nombres: [`capa${k}_1`, `capa${k}_2`], largo: 0.14, rigidez: 1.1, peso: 5, freno: 5.5, aire: 1.0, radio: 0.03, choca: [4, 5] })),
    { nombres: lista('nudo', 3), largo: 0.12, rigidez: 0.3, peso: 8, freno: 3.5, aire: 1.2, radio: 0.02, choca: piernas },
    ...['L', 'R'].map((s) => ({ nombres: [`manga${s}`], largo: 0.15, rigidez: 0.9, peso: 8, freno: 6, aire: 0.7 })), { nombres: ['bolsa'], largo: 0.15, rigidez: 2.4, peso: 9, freno: 6, aire: 0 },
  ], [['thighL', 'shinL', 0.105], ['thighR', 'shinR', 0.105], ['shinL', 'footL', 0.075], ['shinR', 'footR', 0.075], ['spine', 'neck', 0.125], ['hips', 'spine', 0.14]], { hueso: 'head', y: 0.04, r: 0.40, guia: cuerpo });
  // La espada va fija a la mano: se mide una vez en guardia
  clips.guardia.play(); mezcla.update(0); cuerpo.updateMatrixWorld(true); const agarre = H.handR.matrixWorld.clone().invert().multiply(H.arma.matrixWorld), inv = new THREE.Matrix4(), mano = new THREE.Matrix4();
  const hojaA = H.arma.worldToLocal(cuerpo.localToWorld(V(0.165, 1.118 + 0.018, 0.150))), dirHoja = V(0.08, -0.263, -0.67).normalize().applyQuaternion(H.arma.getWorldQuaternion(new THREE.Quaternion()).invert()); clips.guardia.stop();
  // ^ la guarda coincide con el origen del hueso; la dirección se corrige abajo con la pose de reposo
  let actual = null, nombre = '', acc = null, vel = V(), suelo = true, armado = false, calma = 0, cola = null, combo = 0, aliento = 100, extra = V(), girar = 0, t = 0, previo = V(), mult = 1, invul = 0;
  const base = V(), punta = V(), frente = V(), mira = V(), tmp = V();
  function pon(n, paso = 0.1, vel_ = 1, ini = 0) { const a = clips[n]; if (nombre === n && BUCLES.has(n)) { a.timeScale = vel_; return a; } if (a === actual) { a.time = ini; a.paused = false; a.timeScale = vel_; a.play(); return a; } a.reset(); a.time = ini; a.timeScale = vel_; a.setLoop(BUCLES.has(n) ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.setEffectiveWeight(1); a.play(); if (actual) actual.crossFadeTo(a, paso); actual = a; nombre = n; return a; }
  const fwd = () => frente.set(0, 0, 1).applyQuaternion(cuerpo.quaternion);
  // acción: { n: clip, v: velocidad, corta: desde cuándo se puede encadenar, eventos: [[t, fn]], mueve: [[t0, t1, metros]] }
  function accion(o) { acc = { v: 1, paso: 0.07, ...o, t: 0, i: 0 }; acc.fin = (o.fin ?? dura(o.n)) / acc.v; pon(o.n, acc.paso, acc.v); combo = o.combo ?? 0; calma = 0; cola = null; if (o.arma !== false) armado = true; }
  const gasta = (c) => { if (aliento < c) { sonido.soplo(500, 260, 0.16, 0.12); return false; } aliento -= c; return true; };
  const encara = (m) => { if (P.fijado) girar = Math.atan2(P.fijado.x - cuerpo.position.x, P.fijado.z - cuerpo.position.z); else if (m && m.lengthSq() > 0.01) girar = Math.atan2(m.x, m.z); else return; cuerpo.rotation.y = girar; cuerpo.updateMatrixWorld(true); };
  const tajo = (k, r, f, h, p) => { fwd(); const c = cuerpo.position.clone().addScaledVector(frente, r * 0.6); c.y += h; if (golpea(c, r, k, f)) { aliento = Math.min(100, aliento + 13); P.parada = k === 3 ? 0.10 : 0.055; } };
  const ATAQUES = {
    1: () => accion({ n: 'combo1', combo: 1, v: 1.08, corta: 0.27, mueve: [[0.11, 0.23, 1.0]], eventos: [[0.13, () => { sonido.soplo(700, 2600, 0.20, 0.5); sonido.silbido(1500, 2300, 0.22); }], [0.165, () => aire.tajo(1, cuerpo)], [0.20, () => tajo(1, 1.7, 1, 1.1)]] }),
    2: () => accion({ n: 'combo2', combo: 2, v: 1.08, corta: 0.27, mueve: [[0.09, 0.2, 0.95]], eventos: [[0.10, () => { sonido.soplo(2400, 800, 0.22, 0.5); sonido.silbido(2300, 1600, 0.22); }], [0.135, () => aire.tajo(2, cuerpo)], [0.18, () => tajo(2, 1.8, 1, 1.1)]] }),
    3: () => accion({ n: 'combo3', combo: 3, v: 1.05, corta: 0.74, mueve: [[0.17, 0.5, 1.9]], eventos: [[0.16, () => { aire.soplo(cuerpo.position, 1); sonido.soplo(300, 1500, 0.5, 0.65, 0.8); }], [0.27, () => { aire.tajo(3, cuerpo); sonido.silbido(1300, 2600, 0.4, 0.13); }], [0.40, () => tajo(3, 2.7, 2, 1)], [0.52, () => { P.temblor = 0.25; sonido.golpe(0.5, 90); aire.polvareda(cuerpo.position, 14, 5, 0.5); }]] }),
  };
  const TEC = {
    ataque(m) { if (!suelo) { if (acc?.n === 'aereo') return; encara(m); accion({ n: 'aereo', eventos: [[0.11, () => { vel.y = Math.min(vel.y, -2); aire.tajo(4, cuerpo); sonido.soplo(900, 2600, 0.2, 0.5); }], [0.19, () => { tajo(4, 1.8, 1.3, 0.8); vel.y = -13; }]] }); return; } encara(m); if (!armado) return accion({ n: 'sacar', v: 1.9, corta: 0.2, eventos: [[0.17, () => { sonido.silbido(2600, 3600, 0.25, 0.12); cola ??= 'ataque'; }]] }); ATAQUES[combo % 3 + 1](); },
    esquiva(m) { if (!gasta(COSTE.esquiva)) return; const quieto = m.lengthSq() < 0.01, d = quieto ? fwd().clone().negate() : m.clone().normalize(); if (!quieto) { cuerpo.rotation.y = girar = Math.atan2(d.x, d.z); cuerpo.updateMatrixWorld(true); } invul = 0.3; const s = suelo; accion({ n: quieto ? 'esquiva_atras' : 'esquiva', arma: false, sinArma: !armado, paso: 0.04, corta: 0.26, fin: 0.38, dir: d, mueve: [[0.02, 0.25, quieto ? 3.4 : 5.2]], flota: 1, eventos: [[0.015, () => { aire.impulso(cuerpo, d); sonido.soplo(420, 1900, 0.32, 0.75, 0.8, 0.12); P.zoom = 1; }]] }); if (!s) vel.y = Math.max(vel.y, 1.5); armado = true; },
    salta() { if (!suelo) return; suelo = false; vel.y = SALTO; acc = null; armado = true; pon('salto', 0.05, 1.5); aire.soplo(cuerpo.position, 1); sonido.soplo(380, 1100, 0.28, 0.4, 0.8); nombreAire = 0.3; },
    viento(m) { if (!gasta(COSTE.viento)) return; encara(m); accion({ n: 'corte_viento', v: 1.12, corta: 0.60, flota: 1, mueve: [[0.35, 0.46, 0.8]], eventos: [[0.02, () => sonido.soplo(260, 700, 0.36, 0.4, 0.9, 0.8)], [0.05, 'carga'], [0.405, () => { sonido.soplo(600, 3000, 0.5, 0.85, 0.7, 0.06); sonido.silbido(1200, 2900, 0.6, 0.16); P.temblor = 0.14; const v = new Set(); aire.mediaLuna(cuerpo, (b) => { if (!v.size && golpea(b.p, 1.5, 5, 2.2)) { v.add(1); b.fin = true; P.parada = 0.07; aliento = Math.min(100, aliento + 6); } }); }]] }); },
    ascenso() { if (!gasta(COSTE.ascenso)) return; accion({ n: 'ascenso', v: suelo ? 1.25 : 1.9, corta: 0.78, eventos: [[0.05, () => sonido.soplo(180, 520, 0.4, 0.5, 0.8, 0.8)], [0.20, 'carga'], [0.44, () => { suelo = false; vel.y = 11.6; aire.columna(cuerpo); sonido.soplo(300, 2200, 0.9, 0.9, 0.6, 0.1); P.temblor = 0.2; P.zoom = 0.7; golpea(cuerpo.position.clone().setY(cuerpo.position.y + 1.2), 2.4, 6, 1.6); }]] }); },
    desenvaine(m) { if (!suelo || !gasta(COSTE.desenvaine)) return; encara(m); let ini, fin; accion({ n: 'desenvaine', corta: 1.3, mueve: [[0.845, 0.93, 7.0]], eventos: [[0.10, () => sonido.silbido(3200, 2400, 0.2, 0.1)], [0.34, () => sonido.golpe(0.22, 300)], [0.36, () => sonido.soplo(160, 1300, 0.5, 0.7, 1.2, 0.95)], [0.845, () => { ini = cuerpo.position.clone(); fin = ini.clone().addScaledVector(fwd(), 7); invul = 0.4; sonido.soplo(900, 4200, 0.35, 1, 0.6, 0.04); sonido.silbido(1800, 3600, 0.5, 0.2); P.zoom = 1.6; P.temblor = 0.2; }], [0.90, () => { fin = cuerpo.position.clone(); aire.relampago(cuerpo, ini, fin); }], [1.26, () => { aire.estallido(ini, fin); P.temblor = 0.5; sonido.golpe(1, 110); sonido.soplo(300, 90, 0.9, 1, 0.5, 0.05); if (golpea(ini.clone().lerp(fin, 0.5).setY(1.4), 5, 7, 3)) P.parada = 0.12; }]] }); },
    dano() { if (invul > 0) return; accion({ n: 'dano', corta: 0.4, mueve: [[0, 0.2, -1.4]], eventos: [[0, () => { P.temblor = 0.35; sonido.golpe(0.6, 140); }]] }); },
  };
  let nombreAire = 0, bloqueo = 0;
  const P = {
    cuerpo, huesos: H, telas, clips, fijado: null, temblor: 0, zoom: 0, parada: 0, get aliento() { return aliento; }, get accion() { return acc?.n ?? nombre; }, get enSuelo() { return suelo; }, get bloqueando() { return bloqueo > 0; }, dano: TEC.dano,
    desvia() { if (!(bloqueo > 0)) return; pon('desvio', 0.03); acc = { n: 'desvio', t: 0, i: 0, fin: 0.4, corta: 0.2, eventos: [], v: 1 }; aire.desvia(cuerpo); sonido.soplo(500, 2600, 0.4, 0.9, 0.8, 0.05); sonido.golpe(0.35, 220); P.temblor = 0.15; aliento = Math.min(100, aliento + 18); },
    // ordenes: { mover: dirección en el mundo, pulsadas: [técnicas], bloquear, planear }
    mueve(dt, o) {
      t += dt; comun.uTiempo.value = t; calma += dt; invul -= dt; previo.copy(cuerpo.position); const m = o.mover, corre = m.lengthSq() > 0.01;
      for (const k of o.pulsadas) { if (!acc || acc.t >= (acc.corta ?? acc.fin) / acc.v || (k === 'esquiva' && acc.n !== 'desenvaine' && acc.t > 0.08) || (k === 'ascenso' && !suelo && acc.n === 'aereo')) { cola = null; TEC[k](m); } else if (acc.t > acc.fin * 0.15) cola = k; }
      if (acc) {
        const a = acc, ant = a.t * a.v; a.t += dt; const ah = a.t * a.v;
        for (; a.i < a.eventos.length && a.eventos[a.i][0] <= ah; a.i++) { const f = a.eventos[a.i][1]; if (typeof f === 'function') f(); }
        for (const [t0, t1, L] of a.mueve ?? []) { const e = (x) => 1 - (1 - THREE.MathUtils.clamp((x - t0) / (t1 - t0), 0, 1)) ** 2, d = (e(ah) - e(ant)) * L; cuerpo.position.addScaledVector(a.dir ?? fwd(), d); }
        if (a.n === 'desenvaine' && ah > 0.36 && ah < 0.845) { H.vaina.getWorldPosition(tmp); aire.aspira(cuerpo, tmp, dt, (ah - 0.36) / 0.48); }
        if (a.n === 'corte_viento' && ah > 0.08 && ah < 0.36) { P.punta(tmp); aire.aspira(cuerpo, tmp, dt * 0.5, 0.35); }
        if (acc === a && cola && ah >= (a.corta ?? a.fin * a.v)) { const k = cola; cola = null; TEC[k](m); }
        else if (acc === a && corre && suelo && ah >= (a.corta ?? 9) + 0.05) { acc = null; } else if (acc === a && a.t >= a.fin) { acc = null; if (a.n === 'envainar') armado = false; }
      } else combo = calma > 0.45 ? 0 : combo;
      if (o.bloquear && suelo && (!acc || acc.n === 'desvio')) { if (!(bloqueo > 0)) { encara(camara.getWorldDirection(mira).setY(0)); sonido.soplo(300, 900, 0.3, 0.45, 0.9); } bloqueo += dt; armado = true; calma = 0; aliento = Math.max(0, aliento - dt * 5); aire.escudo(cuerpo, dt); if ((bloqueo % 0.34) < dt) sonido.soplo(420, 760, 0.4, 0.16, 1.4, 0.5); if (P.fijado) encara(); } else bloqueo = 0;
      const lento = bloqueo > 0 ? 0 : acc && !['envainar'].includes(acc.n) ? (suelo ? 0 : 0.4) : 1;
      tmp.copy(m).multiplyScalar(CORRE * lento); extra.lerp(tmp, 1 - Math.exp(-dt * (suelo ? 14 : 4))); cuerpo.position.addScaledVector(extra, dt);
      if (corre && lento === 1) { const g = Math.atan2(m.x, m.z); let d = g - cuerpo.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); cuerpo.rotation.y += d * (1 - Math.exp(-dt * 15)); }
      if (!suelo) {
        const planea = o.planear && vel.y < -1.2 && !acc; vel.y -= PESO * dt * (acc?.flota ? 0.25 : vel.y < 0 ? 1.15 : 0.9); if (planea) { vel.y = Math.max(vel.y, -2.1); aire.planea(cuerpo, dt); if (Math.random() < dt * 3) sonido.soplo(500, 800, 0.4, 0.14, 1, 0.5); }
        cuerpo.position.y += vel.y * dt; nombreAire -= dt; if (!acc && nombreAire <= 0) pon('caer', 0.18);
        if (cuerpo.position.y <= 0 && vel.y < 0) { cuerpo.position.y = 0; suelo = true; const f = Math.min(1.6, -vel.y / 8); vel.y = 0; aire.soplo(cuerpo.position, 0.7 + f * 0.6); sonido.golpe(0.16 + f * 0.22, 100); if (f > 0.9) P.temblor = 0.12 * f; if (!corre || acc) { acc = { n: 'aterriza', t: 0, i: 0, fin: 0.28, corta: 0.09, eventos: [], v: 1 }; pon('aterriza', 0.04); } else acc = null; }
      }
      if (!acc && suelo) { const v = extra.length() / CORRE; if (bloqueo > 0) { if (nombre === 'bloquear' || bloqueo > 0.14) pon('bloquear', 0.06); else pon('bloquea', 0.04); } else if (v > 0.25 && corre) pon(armado ? 'correr_arma' : 'correr', 0.12, 0.85 + v * 0.42); else if (armado && calma > 6) { acc = { n: 'envainar', t: 0, i: 0, fin: 1.0, corta: 0.02, eventos: [], v: 1 }; pon('envainar', 0.15); } else pon(armado ? 'guardia' : 'reposo', nombre.startsWith('correr') ? 0.16 : 0.2); }
      if (corre && suelo) { const f = actual.time / dura(nombre) * 2; if (nombre.startsWith('correr') && Math.floor(f) !== P.paso) { P.paso = Math.floor(f); sonido.soplo(900, 300, 0.09, 0.10, 0.8, 0.1); aire.polvareda(cuerpo.position, 1, 0.8, 0.22, 0.35, 0.4); } }
      aliento = Math.min(100, aliento + dt * (bloqueo > 0 ? 0 : 9)); mezcla.update(dt); cuerpo.updateMatrixWorld(true);
      if (armado && !CON_VAINA.has(nombre)) { mano.multiplyMatrices(H.handR.matrixWorld, agarre); inv.copy(H.arma.parent.matrixWorld).invert().multiply(mano).decompose(H.arma.position, H.arma.quaternion, tmp); H.arma.updateMatrixWorld(true); }
      vel.x = (cuerpo.position.x - previo.x) / Math.max(dt, 1e-3); vel.z = (cuerpo.position.z - previo.z) / Math.max(dt, 1e-3);
      aire.campo.en(tmp.copy(cuerpo.position).setY(cuerpo.position.y + 1), t, mira); mira.multiplyScalar(1.1).addScaledVector(vel, -0.6); mira.y -= vel.y * 0.2; telas.mueve(dt, t, mira.clampLength(0, 15));
      P.guarda(base); P.punta(punta); const ah = acc ? acc.t * acc.v : 0, corta = { combo1: [0.12, 0.31], combo2: [0.09, 0.29], combo3: [0.24, 0.58], aereo: [0.1, 0.3], corte_viento: [0.33, 0.58], desenvaine: [0.86, 1.05] }[acc?.n]; aire.e.mueve(dt, base.lerp(punta, 0.12), punta, !!corta && ah > corta[0] && ah < corta[1]);
    },
    guarda: (s) => s.setFromMatrixPosition(H.arma.matrixWorld), punta: (s) => s.copy(hojaDir).multiplyScalar(0.735).applyMatrix4(H.arma.matrixWorld),
  };
  // dirección de la hoja en el sistema del hueso, tomada de la pose original del modelo
  const hojaDir = V(), sk = []; gltf.scene.traverse((o) => { if (o.isSkinnedMesh && !sk.length) sk.push(o); }); { const i = sk[0].skeleton.bones.indexOf(H.arma), bi = sk[0].skeleton.boneInverses[i], ref = V(0.08, -0.263, -0.67).normalize(), r = sk[0].skeleton.bones.indexOf(H.root), m0 = bi.clone().multiply(sk[0].skeleton.boneInverses[r].clone().invert()); const reposo = new THREE.Matrix4().extractRotation(m0), raiz = new THREE.Matrix4().makeRotationX(0); const R0 = new THREE.Matrix4().extractRotation(H.root.matrix).invert(); hojaDir.copy(ref).transformDirection(R0).transformDirection(reposo); void raiz; }
  pon('reposo', 0); mezcla.update(0); return P;
}
