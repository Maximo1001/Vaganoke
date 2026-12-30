// La derrota: donde cayó el guerrero queda su espada clavada, con el sombrero colgado, ante un sol enorme.
import * as THREE from 'three';
import { modelo } from './carga.js';
import { estado, pintado, tinta } from './tinta.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const LUGAR = V(1.6, 0, 31.5);
export async function crearDerrota(avance) {
  const g = await modelo('tumba', avance), raiz = g.scene, comun = estado(), mallas = []; raiz.traverse((o) => o.isMesh && mallas.push(o)); raiz.updateMatrixWorld(true); mallas.forEach((o) => { const c = new THREE.Mesh(o.geometry, tinta(o, comun, { grosor: 0.0022 })); c.position.copy(o.position); c.quaternion.copy(o.quaternion); c.scale.copy(o.scale); o.material = pintado(o.material, o, comun, {}); o.receiveShadow = true; o.parent.add(c); }); raiz.position.copy(LUGAR); raiz.rotation.y = -0.5; raiz.traverse((o) => { o.castShadow = true; o.frustumCulled = false; });
  // la hoja recoge la luz del sol: mismas caras, otro color
  const hoja = []; { const q = V(), inv = raiz.matrixWorld.clone().invert(); mallas.forEach((o) => { const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count; for (let i = 0; i < n; i += 3) { const t = [0, 1, 2].map((k) => q.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).clone().applyMatrix4(o.matrixWorld)); if (t.every((v) => v.y < 0.60)) for (const v of t) { v.applyMatrix4(inv); hoja.push(v.x, v.y, v.z); } } }); }
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(hoja, 3)); hg.computeVertexNormals(); const hm = new THREE.Mesh(hg, new THREE.MeshBasicMaterial({ color: 0xffd98f, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); hm.onBeforeRender = () => {}; raiz.add(hm);
  // tira de su bufanda, atada a la guarda
  const N = 26, geo = new THREE.PlaneGeometry(1, 1, N, 2), pos = geo.attributes.position, tela = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: 0xe0a93a, side: THREE.DoubleSide }), bor = new THREE.MeshBasicMaterial({ color: 0x17120f, side: THREE.DoubleSide }), geo2 = geo.clone(), pos2 = geo2.attributes.position; const a = new THREE.Mesh(geo, mat), b = new THREE.Mesh(geo2, bor); b.renderOrder = -1; tela.add(b, a); tela.traverse((o) => (o.frustumCulled = false)); raiz.visible = tela.visible = false;
  const pinta = (P, t, m) => { for (let i = 0; i < P.count; i++) { const u = (i % (N + 1)) / N, v = Math.floor(i / (N + 1)) / 2 - 0.5, L = 0.95 * u, w = (0.085 * (1 - u * 0.35) + m) * (u < 0.04 ? 0.5 : 1), o = Math.sin(u * 7.5 - t * 5.2) * 0.10 * u + Math.sin(u * 13 - t * 8.3) * 0.035 * u, z = Math.cos(u * 6 - t * 4.4) * 0.13 * u; P.setXYZ(i, L * (0.93 + 0.05 * Math.sin(t * 1.3)) + (u > 0.97 ? m : 0), o + v * w * (1 + 0.25 * Math.sin(u * 9 - t * 6)) + 0.10 * u * Math.sin(t * 0.9), z - (m ? 0.006 : 0)); } P.needsUpdate = true; };
  return { raiz, tela, ver(x) { raiz.visible = tela.visible = x; }, mueve(t) { comun.uTiempo.value = t; pinta(pos, t, 0); pinta(pos2, t, 0.012); tela.position.copy(LUGAR).add(V(0.02, 0.60, 0.03)); tela.rotation.y = 0.42; } };
}
