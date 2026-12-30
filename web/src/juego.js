// Vaganoke: une el mundo, el guerrero, la bestia, la cámara y los menús.
import * as THREE from 'three';
import { Imagen } from './imagen.js';
import { Aire } from './aire.js';
import { Prado, Huella, uniformes, RADIO } from './prado.js';
import * as E from './entorno.js';
import { crearJefe } from './jefe.js';
import { crearProtagonista } from './protagonista.js';
import { crearCombate, VIDA } from './combate.js';
import { crearInterfaz } from './interfaz.js';
import { Sonido } from './sonido.js';
import { ajustes, oyentes } from './ajustes.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), lim = THREE.MathUtils.clamp, sua = THREE.MathUtils.smootherstep, ang = (d) => Math.atan2(Math.sin(d), Math.cos(d));

const im = new Imagen(), esc = im.escena, cam = im.camara = new THREE.PerspectiveCamera(50, 1, 0.12, 900), sonido = new Sonido(); esc.fog = new THREE.Fog(E.NIEBLA, 40, 300);
const sol = new THREE.DirectionalLight(0xffffff, Math.PI); sol.castShadow = true; Object.assign(sol.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 80 }); sol.shadow.normalBias = 0.045; esc.add(sol, sol.target, new THREE.HemisphereLight(0xcfe6ee, 0x5c7a4a, 1.0));
const huella = new Huella(im.r), aire = new Aire(esc, im.def, huella), u = uniformes(aire.campo, huella), prado = new Prado(u), cielo = E.crearCielo(u), piedras = E.crearPiedras(u), vida = new E.Vida(), bosque = E.crearBosque(u); im.dens = u.uDens; esc.add(prado.g, E.crearSuelo(u), bosque, E.crearMontes(u), cielo, piedras.g, vida.g);
// el sol rojo de la portada
const disco = new THREE.Mesh(new THREE.CircleGeometry(27, 72), new THREE.MeshBasicMaterial({ color: 0xc8281a, fog: false, transparent: true, depthWrite: false })); disco.position.set(30, 66, -190); disco.renderOrder = -4; esc.add(disco);
let jefe, prota, C, estado = 'carga', pausa = false, T = 0, te = 0, lento = 1, lentoT = 0, congela = 0, temblor = 0, zoom = 0, tinta = 0, golpeT = 0, dolor = 0, giro = Math.PI, alza = 0.2, fijo = false, arrastra = false, bloqueaR = false, correr = 0, marcas = {}, cineT = 0, proxima = null, pistaT = 0, brota = -1, dist = 4.7;
const ritmo = (k, s) => { lento = k; lentoT = s; }, INI = V(1.2, 0, 35);

// ---- avisos del guerrero y de la pelea ----
const PAPEL = '#ece2cb', AIRE = '#c9f3ee', ROJO = '#ff9a80';
function avisa(q, a, b) {
  if (q === 'golpe') { if (b || a === 'desenvaine' || a === 'palma') UI.tecnica(a); marcas.racha = Math.max(marcas.racha ?? 0, prota.racha); } if (q === 'vida') UI.tocaJefe(); if (q === 'enlace') { UI.enlaza(a, true); marcas.enlaces = (marcas.enlaces ?? 0) + 1; } if (q === 'uso') UI.usa(a); if (q === 'sinAliento') { UI.seco(); UI.aviso('Sin aliento'); } if (q === 'sinOjo') UI.aviso('El tifón aún no despierta');
  if (q === 'esquivaJusta' || q === 'desvioJusto') prota.vida = Math.min(100, prota.vida + 4); if (q === 'esquivaJusta') { marcas.esquivas = (marcas.esquivas ?? 0) + 1; ritmo(0.24, 0.55); UI.aviso('Contraviento', AIRE); UI.usa('esquiva'); } if (q === 'desvioJusto') { marcas.desvios = (marcas.desvios ?? 0) + 1; UI.aviso('Desvío perfecto', AIRE); UI.usa('bloquea'); tintazo(0.07); } if (q === 'rota') UI.aviso('Guardia rota', ROJO); if (q === 'bloqueo') UI.usa('bloquea');
  if (q === 'dano') { dolor = 1; UI.tocaHeroe(); } if (q === 'tinta') tintazo(0.09); if (q === 'tormenta') { UI.enlaza('Ojo del tifón', true); ritmo(0.55, 0.7); } if (q === 'derribo') UI.aviso('Bestia derribada', PAPEL); if (q === 'estaca') { UI.estaca(a); tintazo(0.13); UI.aviso(a ? 'La segunda estaca se quiebra' : 'La primera estaca se quiebra'); sonido.musica?.pon('pelea', a + 1); prota.vida = Math.min(100, prota.vida + 35); }
  if (q === 'despierta' && estado === 'campo') pasa('despertar'); if (q === 'rendido') { tintazo(0.16); pasa('rendido'); } if (q === 'muerte') { ritmo(0.25, 1.4); pasa('muerte'); }
}
const tintazo = (s) => { if (ajustes.destellos) golpeT = s; };
const UI = crearInterfaz({ sonido, alJugar: () => empieza(), alSeguir: (q) => { if (q) { UI.cierra(); UI.cine(false); UI.jugando(true); UI.pelea(false); estado = 'libre'; UI.objetivo(''); captura(); } else sigue(); }, alReintentar: () => funde(() => { reinicia(true); UI.cierra(); captura(); }), alSalir: () => funde(() => { alInicio(); }) });

// ---- estados ----
function funde(f) { if (proxima) return; proxima = { t: 0, f }; pausa = false; }
function limpia() { prado.marchita(); brota = -1; huella.limpia(); aire.remolinos.forEach((r) => (r.vida = 0)); aire.proyectiles.forEach((b) => (b.fin = true)); lento = 1; lentoT = 0; temblor = zoom = dolor = golpeT = 0; UI.enteras(); marcas = {}; bloqueaR = false; pulsadas.length = 0; UI.pista(''); }
function alInicio() { limpia(); C.reinicia(false); prota.reinicia(INI, Math.PI); prota.pelea = false; estado = 'inicio'; te = 0; tinta = 1; fijo = false; giro = Math.PI; alza = 0.2; UI.jugando(false); UI.pelea(false); UI.cine(false); UI.objetivo(''); UI.abre('inicio'); disco.material.opacity = 1; sonido.musica?.pon('menu'); sonido.naturaleza = true; if (document.pointerLockElement) document.exitPointerLock(); }
function empieza() { if (estado !== 'inicio') return; UI.cierra(); estado = 'intro'; te = 0; sonido.arranca(); sonido.musica?.pon('campo'); sonido.soplo(200, 2600, 2.2, 0.7, 0.6, 0.5, 0.4); captura(); }
function reinicia(enPelea) { limpia(); C.reinicia(enPelea); jefe.raiz.updateMatrixWorld(true); tinta = 0; disco.material.opacity = 0; prota.reinicia(V(0.5, 0, 15), Math.PI); prota.pelea = true; prota.gesto('guardia', { arma: true, fin: 0.05 }); giro = Math.PI; alza = 0.12; fijo = true; UI.jugando(true); UI.pelea(true); UI.cine(false); UI.objetivo(''); estado = 'pelea'; te = 0; sonido.musica?.pon('pelea', 0); sonido.naturaleza = false; }
function pasa(e) {
  estado = e; te = 0; UI.pista('');
  if (e === 'despertar') { UI.objetivo(''); UI.cine(true); ritmo(0.25, 0.7); tintazo(0.08); sonido.musica?.pon('duelo'); sonido.naturaleza = false; marcas.d1 = marcas.d2 = marcas.d3 = 0; }
  if (e === 'pelea') { UI.cine(false); UI.pelea(true); UI.jugando(true); prota.pelea = true; fijo = true; C.empieza(); sonido.musica?.pon('pelea', 0); UI.pista('{bloquea} justo a tiempo desvía el ataque. {esquiva} en el último momento te da Contraviento.'); pistaT = 7; }
  if (e === 'rendido') { UI.pelea(false); sonido.musica?.pon('nada'); setTimeout(() => estado === 'rendido' && (UI.objetivo('La maldición se resquebraja. Acércate a su frente.'), sonido.musica?.pon('calma')), 2600); }
  if (e === 'calmar') { UI.objetivo(''); UI.pista(''); UI.cine(true); fijo = false; const f = C.adelante(), p = C.local(-0.1, 0, 5.5); prota.reinicia(p, Math.atan2(-f.x, -f.z)); prota.vida = 100; prota.gesto('calmar', { arma: false, paso: 0.4, v: 0.62, fin: 4.35, corta: 99 }); marcas.c1 = marcas.c2 = marcas.c3 = 0; sonido.naturaleza = true; }
  if (e === 'muerte') { UI.pelea(false); sonido.musica?.pon('nada'); setTimeout(() => { if (estado === 'muerte') { UI.jugando(false); UI.muerte(C.fase === 0 ? 'Fíjate en el destello de sus ojos: avisa justo antes de cada ataque.' : C.fase === 1 ? 'La embestida se puede desviar. Si lo logras, la bestia cae.' : 'Las ondas del suelo se saltan, y una corriente ascendente frena su carrera.'); suelta(); } }, 2300); }
}
function pausar() { if (pausa || !['campo', 'pelea', 'rendido', 'libre', 'intro'].includes(estado)) return; pausa = true; UI.abre('pausa'); suelta(); }
function sigue() { pausa = false; UI.cierra(); captura(); }

// ---- entrada ----
const teclas = new Set(), pulsadas = [], libre = () => document.pointerLockElement === im.r.domElement; let capturable = true;
function captura() { try { const p = im.r.domElement.requestPointerLock(); p?.catch?.(() => { capturable = false; }); } catch { capturable = false; } } function suelta() { if (document.pointerLockElement) document.exitPointerLock(); teclas.clear(); bloqueaR = false; }
document.addEventListener('pointerlockchange', () => { if (!libre()) { if (!pausa && !UI.abierta && !proxima) pausar(); } else capturable = true; });
const accionDe = (c) => Object.keys(ajustes.teclas).find((k) => ajustes.teclas[k] === c), enMando = () => !pausa && !UI.abierta && ['campo', 'pelea', 'rendido', 'libre', 'despertar', 'calmar'].includes(estado);
function baja(c, e) { sonido.arranca(); if (c === 'Escape' || c === 'KeyP') { if (pausa && UI.abierta === 'pausa') sigue(); else pausar(); return; } if (!enMando()) return; const a = accionDe(c); if (!a) return; e?.preventDefault(); teclas.add(a); if (estado === 'despertar' || estado === 'calmar') { if (a === 'salta' && te > 0.6) cineT = 1; return; } if (a === 'fija') { fijo = !fijo; UI.aviso(fijo ? 'Cámara fijada' : 'Cámara libre'); } else if (a === 'caminar') { prota.camina = !prota.camina; if (prota.camina && prota.armado) prota.guarda(); } else if (a === 'bloquea') bloqueaR = true; else if (a === 'ataque' && estado === 'rendido' && marcas.cerca) pasa('calmar'); else pulsadas.push(a); }
function sube(c) { const a = accionDe(c); if (!a) return; teclas.delete(a); if (a === 'bloquea') bloqueaR = false; }
addEventListener('keydown', (e) => { if (UI.captando) return; if (e.repeat) { if (enMando()) e.preventDefault(); return; } baja(e.code, e); }); addEventListener('keyup', (e) => sube(e.code)); addEventListener('blur', () => { teclas.clear(); bloqueaR = false; if (!UI.abierta) pausar(); });
im.r.domElement.addEventListener('mousedown', (e) => { if (enMando() && !libre()) { arrastra = true; if (capturable) captura(); } baja(`Raton${e.button}`, e); }); addEventListener('mouseup', (e) => { arrastra = false; sube(`Raton${e.button}`); }); addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('mousemove', (e) => { if (!enMando() || (!libre() && !arrastra)) return; const k = 0.0006 + ajustes.sensibilidad * 0.00004; giro -= e.movementX * k; alza = lim(alza + e.movementY * k * 0.85 * (ajustes.invertir ? -1 : 1), -0.10, 1.15); });
oyentes.push(() => { sonido.volumen({ general: ajustes.general / 100, musica: ajustes.musica / 100, efectos: ajustes.efectos / 100 }); if (im.pedida !== ajustes.calidad) { im.pedida = ajustes.calidad; im.escala = 1; im.calidad(ajustes.calidad, u.uDens); } });
im.alCambiar = (N) => { sol.shadow.mapSize.set(N.som, N.som); sol.shadow.map?.dispose(); sol.shadow.map = null; u.uDens.value = N.dens; }; im.alMedir = (h) => { aire.p.m.material.uniforms.uAlto.value = h; vida.u.alto.value = h; if (jefe) jefe.cenizas.puntos.material.uniforms.uAlto.value = h; }; addEventListener('resize', () => im.medida());

// ---- cámara ----
const mover = V(), ojo = V(), foco = V(), F = V(), viento = V(), m1 = V(), m2 = V(), cp = V(), cf = V(); let fov = 50;
function camaraJuego(dt, p) {
  const b = C.blanco(p), cen = b?.centro; if (fijo && cen) { const g = Math.atan2(cen.x - p.x, cen.z - p.z), d = ang(g - giro); giro += d * (1 - Math.exp(-dt * 5.5)); const quiere = lim(0.05 + 0.62 / Math.max(b.d + 1, 2), 0.07, 0.27); alza += (quiere - alza) * (1 - Math.exp(-dt * 2.2)); }
  const cerca = fijo && b ? lim(1 - b.d / 12, 0, 1) : 0, sup = prota.accion === 'tormenta' ? 4.2 : prota.esprint ? 0.8 : 0; dist += (4.4 + cerca * 1.5 + sup + p.y * 0.14 - dist) * (1 - Math.exp(-dt * 3.5)); const der = 0.42; F.set(p.x - Math.cos(giro) * der, p.y * 0.86 + 1.42, p.z + Math.sin(giro) * der); if (fijo && cen) F.lerp(m1.set(cen.x, 2.3, cen.z), 0.20); foco.lerp(F, 1 - Math.exp(-dt * (p.y > 0.1 ? 9 : 12)));
  let D = dist; for (let i = 0; i < 9; i++) { ojo.set(foco.x - Math.sin(giro) * Math.cos(alza) * D, foco.y + Math.sin(alza) * D, foco.z - Math.cos(giro) * Math.cos(alza) * D); const l = C.linea(ojo); if (C.estado === 'libre' || Math.hypot(ojo.x - l.x, ojo.z - l.z) > 2.3 || ojo.y > 6.5) break; D -= 0.45; } const L = Math.hypot(ojo.x, ojo.z); if (L > RADIO + 1) { ojo.x *= (RADIO + 1) / L; ojo.z *= (RADIO + 1) / L; } ojo.y = Math.max(1.05, ojo.y); cp.copy(ojo); cf.copy(foco);
}
const plano = (a, b, c, d, k) => { cp.lerpVectors(a, b, k); cf.lerpVectors(c, d, k); };

function cuadro(dt) {
  T += dt; let k = dt; if (lentoT > 0) { lentoT -= dt; if (lentoT <= 0) lento = 1; } k *= lento; if (congela > 0) { congela -= dt; k = dt * 0.03; } te += dt; const p = prota.cuerpo.position, jugable = ['campo', 'pelea', 'rendido', 'libre'].includes(estado) || (estado === 'intro' && te > 1.7);
  const ad = teclas.has('adelante') - teclas.has('atras'), la = teclas.has('izquierda') - teclas.has('derecha'); mover.set(0, 0, 0); if (jugable) { mover.set(Math.sin(giro) * ad + Math.cos(giro) * la, 0, Math.cos(giro) * ad - Math.sin(giro) * la); if (mover.lengthSq()) mover.normalize(); }
  correr = teclas.has('esquiva') ? correr + dt : 0; prota.fijado = fijo; if (estado === 'rendido') { const i = pulsadas.indexOf('ataque'); if (i >= 0 && marcas.cerca) pulsadas.length = 0; } prota.mueve(k, { mover, pulsadas: jugable ? pulsadas.splice(0) : [], bloquear: jugable && bloqueaR, planear: jugable && teclas.has('salta'), correr: correr > 0.22 }); if (!jugable) pulsadas.length = 0;
  C.mueve(k, estado === 'pelea'); for (const [x, z, r] of piedras.choques) { const dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz), R = r + 0.3; if (d < R && p.y < r * 1.4) { p.x += dx / (d || 1) * (R - d); p.z += dz / (d || 1) * (R - d); } } { const L = Math.hypot(p.x, p.z), R = RADIO + 1.2; if (L > R) { p.x *= R / L; p.z *= R / L; } }
  if (prota.parada) { congela = Math.max(congela, prota.parada); prota.parada = 0; } temblor = Math.min(1.4, Math.max(temblor, prota.temblor)); prota.temblor = 0; zoom = Math.max(zoom, prota.zoom); prota.zoom = 0;
  aire.campo.en(m1.copy(jefe.raiz.position).setY(3), T, viento); jefe.mueve(k, viento.multiplyScalar(0.8));
  // ---- guion ----
  let cine = false; const S = sua;
  if (estado === 'inicio') { cine = true; const a = Math.sin(T * 0.11) * 0.35; cp.set(-0.6 + a * 0.6, 1.25 + Math.sin(T * 0.17) * 0.05, 41.4); cf.set(-4.9 + a * 0.4, 4.9, 0); tinta = 1; }
  if (estado === 'intro') { cine = true; camaraJuego(dt, p); const q = S(te, 0.2, 2.6); plano(m1.set(-0.6, 1.25, 41.4), cp.clone(), m2.set(-4.9, 4.9, 0), cf.clone(), q); tinta = 1 - S(te, 0.1, 2.9); disco.material.opacity = 1 - S(te, 0.2, 1.4); UI.jugando(te > 1.8); if (te > 2.7) { estado = 'campo'; te = 0; tinta = 0; UI.objetivo('Algo enorme duerme en mitad del prado. Acércate.'); UI.pista('{adelante}{izquierda}{atras}{derecha} para moverte. Mantén {esquiva} para correr con el viento.'); pistaT = 8; } }
  if (estado === 'campo') { const b = C.blanco(p); if (b.d < 7 && !marcas.p1) { marcas.p1 = 1; UI.objetivo('Tres estacas malditas atraviesan su lomo.'); UI.pista('Golpéalo con {ataque}'); pistaT = 99; } }
  if (estado === 'despertar') { cine = true; if (cineT) te = Math.max(te, 7.3); const c = jefe.raiz.position, f = C.adelante(), l = V(f.z, 0, -f.x), P = (a, b, h) => V(c.x + f.x * a + l.x * b, h, c.z + f.z * a + l.z * b);
    if (!marcas.d1 && te > 0.7) { marcas.d1 = 1; C.despierta(); vida.asusta(c); sonido.mugido(0.5, 0.6); const q = P(14.5, 0.6, 0); prota.reinicia(q, Math.atan2(-f.x, -f.z)); prota.gesto('guardia', { arma: true, fin: 99 }); } if (!marcas.d2 && te > 4.6) { marcas.d2 = 1; C.bramido(); UI.titulo(); } if (!marcas.d3 && te > 5.65) { marcas.d3 = 1; sonido.mugido(1, 0.62); tintazo(0.1); temblor = 1.2; for (let i = 0; i < 4; i++) aire.campo.fuente({ p: P(5 + i * 5, 0, 1), r: 6, dir: f.clone().multiplyScalar(28), vida: 1.3 }); huella.pisa(P(5, 0, 0), P(24, 0, 0), 4, { aplasta: 0.8, dir: f }); jefe.destello(2.5); }
    if (te > 5.65 && te < 6.9) temblor = Math.max(temblor, 0.5); if (te < 0.7) camaraJuego(dt, p); else if (te < 2.3) plano(P(6.6, 2.4, 1.0), P(6.2, 1.9, 1.1), P(3.4, 0.4, 1.1), P(3.4, 0.4, 1.3), S(te, 0.7, 2.3)); else if (te < 4.6) plano(P(5.5, 8.2, 1.2), P(8.0, 7.0, 1.4), P(0.5, 0, 2.2), P(0.5, 0, 3.0), S(te, 2.3, 4.6)); else plano(P(12.8, -1.5, 1.05), P(11.6, -1.3, 1.15), P(2, 0.9, 3.5), P(2, 0.9, 3.8), S(te, 4.6, 7.6));
    if (te > 7.4) { cineT = 0; giro = Math.atan2(-f.x, -f.z); prota.gesto('guardia', { arma: true, fin: 0.05 }); foco.copy(p).setY(1.4); pasa('pelea'); } }
  if (estado === 'rendido') { const q = C.local(0, 0, 5.6), d = Math.hypot(p.x - q.x, p.z - q.z); marcas.cerca = te > 2.4 && d < 3.2; UI.pista(marcas.cerca ? '{ataque} Posar la mano en su frente' : ''); pistaT = 99; }
  if (estado === 'calmar') { cine = true; if (cineT && te > 1) { te = Math.max(te, 11.6); } const c = jefe.raiz.position, f = C.adelante(), l = V(f.z, 0, -f.x), P = (a, b, h) => V(c.x + f.x * a + l.x * b, h, c.z + f.z * a + l.z * b);
    if (te > 2.5 && te < 4.4) p.copy(P(5.5 + 0.8 * S(te, 2.5, 4.3), -0.1, 0));
    if (te < 3.4) plano(P(5.7, 3.7, 1.35), P(5.7, 3.1, 1.4), P(5.2, 0, 1.25), P(5.2, 0, 1.3), S(te, 0, 3.4)); else if (te < 8) plano(P(10.5, 5.8, 1.4), P(12, 7.4, 2.6), P(2.2, 0, 2.2), P(1.5, 0, 2.6), S(te, 3.2, 8.2)); else plano(P(14, -9, 3.2), P(18, -11, 5.4), P(1, 0, 2.4), P(0, 0, 2.6), S(te, 8, 15));
    if (!marcas.c1 && te > 2.2) { marcas.c1 = 1; C.libera(); sonido.soplo(120, 1800, 3, 0.8, 0.6, 0.5, 0.5); sonido.campana(0.10, 523); aire.anillo(P(5.4, 0, 0), 0.4, 9, { n: 6, vida: 1.1, ancho: 0.4 }); aire.campo.fuente({ p: P(3, 0, 1), r: 9, empuje: 12, sube: 9, giro: 6, vida: 2.4 }); } if (!marcas.c2 && te > 5.6) { marcas.c2 = 1; prado.florece(c); brota = 0; sonido.campana(0.08, 659); sonido.campana(0.06, 784); vida.asusta(P(0, 12, 0)); }
    if (brota >= 0) for (let i = 0; i < 2; i++) if (Math.random() < dt * 26) aire.h.h[Math.floor(Math.random() * 500)].v.set(Math.random() * 3 - 1.5, 4, Math.random() * 3 - 1.5);
    if (te > 11.8 && !marcas.c3) { marcas.c3 = 1; cineT = 0; C.libre(); UI.cine(false); UI.jugando(false); const s = Math.round(C.tiempo), g = C.dano + s * 0.35 - (marcas.desvios ?? 0) * 4 - (marcas.enlaces ?? 0) * 3; UI.fin({ grado: g < 55 ? 'Tifón' : g < 105 ? 'Vendaval' : g < 170 ? 'Viento firme' : 'Brisa', filas: [['Tiempo', `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`], ['Mayor racha', `${marcas.racha ?? 0} golpes`], ['Desvíos perfectos', marcas.desvios ?? 0], ['Esquivas justas', marcas.esquivas ?? 0], ['Técnicas unidas', marcas.enlaces ?? 0], ['Daño recibido', Math.round(C.dano)]] }); suelta(); } }
  if (brota >= 0) { brota += dt * 7; if (prado.uB) prado.uB.value.z = brota; }
  if (pistaT > 0 && pistaT < 90 && (pistaT -= dt) <= 0) UI.pista('');
  if (!cine) camaraJuego(dt, p); else if (estado !== 'despertar' || te > 0.7) foco.copy(cf);
  temblor *= Math.exp(-dt * 5.5); zoom *= Math.exp(-dt * 6); dolor *= Math.exp(-dt * 1.9); const s = temblor * temblor * 0.15 * ajustes.temblor / 100 + temblor * 0.025 * ajustes.temblor / 100; cam.position.copy(cp).add(m1.set(Math.sin(T * 61) * s, Math.sin(T * 73 + 1) * s, Math.sin(T * 57 + 2) * s)); cam.lookAt(cf); cam.rotateZ(Math.sin(T * 49) * s * 0.10); const fq = (cine ? 38 : 50 + (prota.esprint ? 7 : 0)) + zoom * 8; fov += (fq - fov) * (1 - Math.exp(-dt * (cine ? 30 : 8))); if (cine && estado !== 'intro') fov = fq; cam.fov = fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  aire.mueve(k, cam, p); huella.mueve(k); prado.mueve(T, p, cam.position, cam); vida.mueve(dt, T, cam.position); cielo.userData.giro.rotation.y = T * 0.0016; m2.copy(p).lerp(jefe.raiz.position, p.distanceTo(jefe.raiz.position) < 16 ? 0.45 : cine ? 1 : 0); if (estado === 'inicio' || estado === 'intro') m2.copy(p); sol.target.position.copy(m2).setY(0); sol.position.copy(m2).addScaledVector(E.SOL, 40);
  UI.pinta(prota, C, VIDA); const U = im.u; U.T.value = T; U.tinta.value = tinta; U.empuja.value = Math.max(zoom, prota.esprint ? 0.28 : 0); golpeT -= dt; U.golpe.value = golpeT > 0 ? 1 : 0; U.dolor.value = dolor; U.vida.value = ['pelea', 'muerte'].includes(estado) ? prota.vida / 100 : 1; U.lento.value = lentoT > 0 && lento < 0.5 ? 1 : 0; if (tinta > 0) { m1.copy(p).setY(1.2).project(cam); U.foco.value.set(m1.x * 0.5 + 0.5, m1.y * 0.5 + 0.5); }
}
let velo = 1; function velos(dt) { if (proxima) { proxima.t += dt; velo = Math.min(1, velo + dt * 2.8); if (velo >= 1 && proxima.t > 0.4) { const f = proxima.f; f(); proxima = null; } } else velo = Math.max(0, velo - dt * (estado === 'inicio' ? 0.9 : 2)); im.u.velo.value = velo; }

// ---- arranque ----
try {
  const by = {}, TOTAL = 15.3e6, av = (n) => (e) => { by[n] = e.loaded; UI.carga(Math.min(0.97, Object.values(by).reduce((a, b) => a + b, 0) / TOTAL)); };
  await Promise.all([document.fonts.load('20px Pincel'), document.fonts.load('20px Kanji', '風')]).catch(() => {});
  jefe = await crearJefe(av('j')); prota = await crearProtagonista({ aire, sonido, camara: cam, golpea: (...a) => C.golpea(...a), blanco: (p) => C?.blanco(p), avisa }, av('p')); C = crearCombate({ jefe, aire, sonido, prota: () => prota, avisa, ritmo });
  esc.add(jefe.raiz, jefe.cenizas.puntos, prota.cuerpo); oyentes.forEach((f) => f()); im.medida(); alInicio(); cuadro(0.016); im.r.compile(esc, cam); im.dibuja(cam); UI.carga(1); UI.lista();
  let ant = 0; im.r.setAnimationLoop((ms) => { const real = ms - ant; ant = ms; if (window.juego.quieto) return; const dt = Math.min(0.05, real / 1000); im.vigila(real); velos(dt); if (!pausa) cuadro(dt); im.dibuja(cam); });
  window.juego = { im, prota, jefe, C, aire, cam, UI, teclas, pulsadas, huella, cuadro, velos, pasa, empieza, reinicia, dibuja: () => im.dibuja(cam), bloquea: (x) => (bloqueaR = x), vista: (g, a) => { giro = g; alza = a; }, fija: (x) => (fijo = x), get estado() { return estado; }, set te(x) { te = x; }, get te() { return te; }, get marcas() { return marcas; }, cam_: null };
} catch (e) { document.querySelector('#carga p').textContent = 'No se ha podido cargar. Recarga la página o prueba con Chrome o Edge.'; console.error(e); }
