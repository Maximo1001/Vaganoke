// Pelo, pañuelo, capa y faldón: cadenas de huesos con inercia, viento y choque contra el cuerpo.
import * as THREE from 'three';
const v = Array.from({ length: 8 }, () => new THREE.Vector3()), q = Array.from({ length: 4 }, () => new THREE.Quaternion());

export class Telas {
  constructor(huesos, cadenas, cuerpos, techo) {
    this.techo = techo && { h: huesos[techo.hueso], ...techo }; // el ala del sombrero: nada la atraviesa
    this.cuerpos = cuerpos.map(([a, b, r]) => ({ a: huesos[a], b: huesos[b], r, pa: new THREE.Vector3(), pb: new THREE.Vector3() })); this.nudos = [];
    for (const { nombres, largo, rigidez, peso, freno, aire, radio = 0.02, choca = [], doblez = 1.0, bajo = false, detras = false } of cadenas) nombres.forEach((n, i) => {
      const h = huesos[n], hijo = huesos[nombres[i + 1]], eje = hijo ? hijo.position.clone() : new THREE.Vector3(0, largo, 0);
      this.nudos.push({ h, base: h.quaternion.clone(), eje: eje.clone().normalize(), l: eje.length(), k: rigidez * (1 - 0.35 * i / nombres.length), g: peso, f: freno * 3, w: aire, r: radio, choca, tope: Math.cos(doblez), sen: Math.sin(doblez), bajo, detras, punta: null, vr: new THREE.Vector3(), pa: new THREE.Vector3(), fase: Math.random() * 6 });
    });
  }
  mueve(dt, t, viento) {
    const n = Math.max(1, Math.ceil(dt / 0.0125)), h = dt / n;
    for (const c of this.cuerpos) { c.pa.setFromMatrixPosition(c.a.matrixWorld); c.pb.setFromMatrixPosition(c.b.matrixWorld); }
    for (const j of this.nudos) {
      const padre = j.h.parent; j.h.updateWorldMatrix(false, false); const o = v[0].setFromMatrixPosition(j.h.matrixWorld), pq = q[0].setFromRotationMatrix(v.m.extractRotation(padre.matrixWorld)), rq = q[1].copy(pq).multiply(j.base), ideal = v[1].copy(j.eje).applyQuaternion(rq);
      if (!(j.punta?.distanceToSquared(o) < 4)) { j.punta = o.clone().addScaledVector(ideal, j.l); j.vr.set(0, 0, 0); j.pa.set(0, 0, 0); j.o = o.clone(); }
      const raf = 0.55 + 0.45 * Math.sin(t * 5.3 + j.fase) * Math.sin(t * 2.1 + j.fase * 2);
      // El anclaje avanza repartido entre los pasos; si no, la inercia lanzaría la tela hacia delante
      const paso = v[7].subVectors(o, j.o).divideScalar(n); o.copy(j.o);
      for (let s = 0; s < n; s++) {
        o.add(paso);
        const p = v[2].copy(j.punta); p.add(paso).addScaledVector(j.vr, Math.exp(-j.f * h)).addScaledVector(v[3].subVectors(j.pa, paso), 0.3); // velocidad respecto al anclaje, con solo parte de su inercia: así no da latigazos
        p.addScaledVector(ideal, j.k * 34 * h * h); p.y -= j.g * h * h; p.addScaledVector(viento, j.w * raf * h * h);
        const fija = () => p.sub(o).setLength(j.l).add(o); fija();
        for (const k of j.choca) { const c = this.cuerpos[k], ab = v[4].subVectors(c.pb, c.pa), u = THREE.MathUtils.clamp(v[5].subVectors(p, c.pa).dot(ab) / ab.lengthSq(), 0, 1), m = v[5].copy(c.pa).addScaledVector(ab, u), d = v[6].subVectors(p, m), L = d.length(), R = c.r + j.r; if (L < R && L > 1e-5) { p.addScaledVector(d, (R - L) / L); fija(); } }
        if (j.detras) { const e = v[4].setFromMatrixColumn(this.techo.guia.matrixWorld, 2).normalize(), a = v[5].subVectors(p, o).dot(e) + j.l * 0.25; if (a > 0) { p.addScaledVector(e, -a); fija(); } } // cae por la espalda, nunca hacia la cara
        if (j.bajo) { const c = v[4].setFromMatrixPosition(this.techo.h.matrixWorld), e = v[5].setFromMatrixColumn(this.techo.h.matrixWorld, 1).normalize(), d = v[6].subVectors(p, c), a = d.dot(e); if (a > this.techo.y && d.lengthSq() - a * a < this.techo.r ** 2) { p.addScaledVector(e, this.techo.y - a); fija(); } }
        // Límite de doblez: la cadena se curva, pero no se enrosca
        { const d = v[4].subVectors(p, o).divideScalar(j.l), c = d.dot(ideal); if (c < j.tope) { d.addScaledVector(ideal, -c); if (d.lengthSq() < 1e-8) d.set(ideal.y, ideal.z, ideal.x); d.normalize(); p.copy(o).addScaledVector(ideal, j.l * j.tope).addScaledVector(d, j.l * j.sen); } }
        j.vr.subVectors(p, j.punta).sub(paso).clampLength(0, j.l * 0.2); j.pa.copy(paso); j.punta.copy(p);
      }
      j.o.copy(o); const dir = v[2].subVectors(j.punta, o).normalize(); q[2].setFromUnitVectors(ideal, dir); j.h.quaternion.copy(pq.invert()).multiply(q[2]).multiply(rq); j.h.updateMatrix(); j.h.matrixWorld.multiplyMatrices(padre.matrixWorld, j.h.matrix);
    }
  }
}
v.m = new THREE.Matrix4();
