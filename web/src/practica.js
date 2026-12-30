// Campo de práctica: el guerrero, sus técnicas de aire y el buey como blanco.
import * as THREE from 'three';
import { crearJefe } from './jefe.js';
import { crearProtagonista } from './protagonista.js';
import { Aire } from './aire.js';
import { crearHierba } from './prado.js';
import { Sonido } from './sonido.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), $ = (id) => document.getElementById(id);

const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.shadowMap.enabled = true; renderer.autoClear = false; document.body.prepend(renderer.domElement);
const escena = new THREE.Scene(), escenaDef = new THREE.Scene(), camara = new THREE.PerspectiveCamera(52, 1, 0.1, 260); escena.fog = new THREE.Fog(0xb9d2cf, 16, 46);
const cielo = new THREE.Mesh(new THREE.SphereGeometry(200, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 v; void main(){ v=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 v; void main(){ float h=v.y; vec3 c=mix(vec3(.485,.645,.623),vec3(.36,.60,.72),smoothstep(-.02,.30,h)); c=mix(c,vec3(.17,.40,.62),smoothstep(.25,.9,h)); gl_FragColor=vec4(c,1.); }' })); escena.add(cielo);
const sol = new THREE.DirectionalLight(0xffffff, Math.PI); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 60 }); sol.shadow.normalBias = 0.04; escena.add(sol, sol.target, new THREE.HemisphereLight(0xcfe6ee, 0x5c7a4a, 1.5));
const suelo = new THREE.Mesh(new THREE.CircleGeometry(120, 48).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: 0x3d6330 })); suelo.receiveShadow = true; escena.add(suelo);

// La imagen se dibuja aparte para que el aire pueda deformar lo que tiene detrás
const RT = new THREE.WebGLRenderTarget(4, 4, { samples: 4, type: THREE.HalfFloatType }), RD = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false });
const final = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { a: { value: RT.texture }, d: { value: RD.texture }, r: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 u; uniform sampler2D a,d; uniform float r; void main(){ vec2 o=clamp(texture2D(d,u).rg,-1.6,1.6)*.006, c=u-.5; o-=c*dot(c,c)*r*.16; vec3 k=texture2D(a,u+o).rgb; k=mix(k,k*vec3(1.02,1.0,.96),.5); gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}' })); final.frustumCulled = false; const escenaF = new THREE.Scene(); escenaF.add(final); const camF = new THREE.OrthographicCamera();

const aire = new Aire(escena, escenaDef), sonido = new Sonido(), hierba = crearHierba(aire.campo); escena.add(hierba.malla);
let jefe, prota, golpes = 0, congelado = 0, temblor = 0, zoom = 0; const JEFE = V(0, 0, 0), aviso = $('carga');
// ¿la esfera toca al buey? Se aproxima por una línea gruesa a lo largo del lomo
function golpea(p, r, tipo, fuerza) { if (!jefe) return false; const z = THREE.MathUtils.clamp(p.z - JEFE.z, -2.2, 4), d = Math.hypot(p.x - JEFE.x, p.z - JEFE.z - z); if (d > 1.05 + r || p.y > 5) return false; const c = V(JEFE.x, THREE.MathUtils.clamp(p.y, 1.2, 3), JEFE.z + z), h = p.clone().lerp(c, 0.35); h.y = c.y; aire.impacto(h, Math.min(2.4, 0.7 + fuerza * 0.5)); sonido.golpe(0.35 + fuerza * 0.2, 130); if (fuerza >= 1.5) { jefe.anima('golpe', 0.06); sonido.campana(0.05 + fuerza * 0.02, 560 + Math.random() * 120); } golpes++; return true; }

const tecla = new Set(), MAPA = { KeyQ: 'viento', KeyE: 'ascenso', KeyR: 'desenvaine', Space: 'salta', ShiftLeft: 'esquiva', ShiftRight: 'esquiva' }; let pulsadas = [], bloquear = false, giro = Math.PI, alza = 0.22, fijo = false, arrastra = false;
const libre = () => document.pointerLockElement === renderer.domElement;
addEventListener('keydown', (e) => { if (e.repeat) { if (e.code === 'Space') e.preventDefault(); return; } sonido.arranca(); tecla.add(e.code); if (MAPA[e.code]) { pulsadas.push(MAPA[e.code]); e.preventDefault(); } if (e.code === 'KeyF') fijo = !fijo; if (e.code === 'KeyG') ataca(); if (e.code === 'KeyH') $('ayuda').hidden ^= 1; });
addEventListener('keyup', (e) => tecla.delete(e.code)); addEventListener('blur', () => { tecla.clear(); bloquear = false; });
renderer.domElement.addEventListener('mousedown', (e) => { sonido.arranca(); if (!libre()) { arrastra = true; try { renderer.domElement.requestPointerLock()?.catch?.(() => {}); } catch { /* sin captura: se arrastra */ } } if (e.button === 0) pulsadas.push('ataque'); if (e.button === 2) bloquear = true; });
addEventListener('mouseup', (e) => { arrastra = false; if (e.button === 2) bloquear = false; }); addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('mousemove', (e) => { if (!libre() && !arrastra) return; giro -= e.movementX * 0.0026; alza = THREE.MathUtils.clamp(alza + e.movementY * 0.0021, -0.25, 1.2); });
// G: el buey da una cornada; si estás bloqueando, la desvías
function ataca() { if (!jefe || jefe.libre) return; jefe.anima('cornada', 0.15); setTimeout(() => { const d = prota.cuerpo.position.distanceTo(V(0, 0, 5.2)); if (d < 4.2) { if (prota.bloqueando) { prota.desvia(); jefe.anima('aturdido', 0.12); setTimeout(() => jefe.clip === 'aturdido' && jefe.anima('reposo', 0.4), 1900); } else prota.dano(); } }, 720); }

const mover = V(), ojo = V(), foco = V(0, 1.4, 9), F = V(), viento = V(), mira = V(); let tiempo = 0;
function cuadro(dt) {
  tiempo += dt; let k = dt; if (congelado > 0) { congelado -= dt; k = dt * 0.04; }
  const ad = (tecla.has('KeyW') || tecla.has('ArrowUp')) - (tecla.has('KeyS') || tecla.has('ArrowDown')), la = (tecla.has('KeyA') || tecla.has('ArrowLeft')) - (tecla.has('KeyD') || tecla.has('ArrowRight')); mover.set(Math.sin(giro) * ad + Math.cos(giro) * la, 0, Math.cos(giro) * ad - Math.sin(giro) * la); if (mover.lengthSq()) mover.normalize();
  prota.fijado = fijo ? V(0, 2, 2.2) : null; const p = prota.cuerpo.position;
  prota.mueve(k, { mover, pulsadas, bloquear, planear: tecla.has('Space') }); pulsadas = [];
  { const z = THREE.MathUtils.clamp(p.z, -2.4, 3.6), dx = p.x, dz = p.z - z, d = Math.hypot(dx, dz), R = 1.75; if (d < R && p.y < 3.4) { p.x += dx / (d || 1) * (R - d); p.z += dz / (d || 1) * (R - d); } }
  if (prota.parada) { congelado = prota.parada; prota.parada = 0; } temblor = Math.max(temblor, prota.temblor); prota.temblor = 0; zoom = Math.max(zoom, prota.zoom); prota.zoom = 0;
  aire.campo.en(V(0, 3, 0), tiempo, viento); jefe.mueve(k, viento.multiplyScalar(0.8)); aire.mueve(k, camara, p); hierba.mueve(tiempo, p); cielo.position.copy(camara.position);
  if (fijo) { const g = Math.atan2(-p.x, 2.2 - p.z); let d = g - giro; d = Math.atan2(Math.sin(d), Math.cos(d)); giro += d * (1 - Math.exp(-dt * 7)); }
  F.set(p.x, p.y * 0.85 + 1.45, p.z); if (fijo) F.lerp(mira.set(0, 2.6, 2.2), 0.22); foco.lerp(F, 1 - Math.exp(-dt * 11)); const D = fijo ? 5.4 : 4.3; ojo.set(foco.x - Math.sin(giro) * Math.cos(alza) * D, Math.max(0.35, foco.y + Math.sin(alza) * D), foco.z - Math.cos(giro) * Math.cos(alza) * D); temblor *= Math.exp(-dt * 7); zoom *= Math.exp(-dt * 6); const s = temblor * 0.16;
  if (window.camLibre) { camara.position.set(...window.camLibre.slice(0, 3)); camara.lookAt(...window.camLibre.slice(3)); return; }
  camara.position.copy(ojo).add(mira.set(Math.sin(tiempo * 71) * s, Math.sin(tiempo * 83 + 1) * s, Math.sin(tiempo * 67 + 2) * s)); camara.lookAt(foco); camara.fov = 52 + zoom * 9; camara.updateProjectionMatrix(); final.material.uniforms.r.value = zoom;
  sol.position.set(p.x - 9, 17, p.z + 9); sol.target.position.set(p.x, 0, p.z); $('aliento').style.setProperty('--a', prota.aliento / 100);
}
function dibuja() { renderer.setRenderTarget(RT); renderer.clear(); renderer.render(escena, camara); renderer.setRenderTarget(RD); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(escenaDef, camara); renderer.setRenderTarget(null); renderer.clear(); renderer.render(escenaF, camF); }
function medida() { const w = innerWidth, h = innerHeight, r = renderer.getPixelRatio(); renderer.setSize(w, h); RT.setSize(w * r, h * r); RD.setSize(w * r / 2, h * r / 2); camara.aspect = w / h; camara.updateProjectionMatrix(); aire.p.m.material.uniforms.uAlto.value = h * r; if (jefe) jefe.cenizas.puntos.material.uniforms.uAlto.value = h * r; } addEventListener('resize', medida);
try {
  const bytes = {}, av = (n) => (e) => { bytes[n] = e.loaded; aviso.textContent = `Llamando al viento… ${(Object.values(bytes).reduce((a, b) => a + b, 0) / 1048576).toFixed(1)} MB`; };
  [jefe, prota] = await Promise.all([crearJefe(av('j')), crearProtagonista({ aire, sonido, camara, golpea }, av('p'))]); escena.add(jefe.raiz, jefe.cenizas.puntos, prota.cuerpo); prota.cuerpo.position.set(1.2, 0, 11); prota.cuerpo.rotation.y = Math.PI; medida(); aviso.remove(); $('ayuda').hidden = false; $('aliento').hidden = false;
  let ant = 0, quieto = false; renderer.setAnimationLoop((ms) => { const dt = Math.min(0.05, (ms - ant) / 1000); ant = ms; if (quieto) return; cuadro(dt); dibuja(); });
  window.juego = { prota, jefe, aire, camara, cuadro, dibuja, renderer, tecla, pulsa: (k) => pulsadas.push(k), bloquea: (v) => (bloquear = v), ataca, vista: (g, a) => { giro = g; alza = a; }, get golpes() { return golpes; }, set quieto(v) { quieto = v; } };
} catch (e) { aviso.textContent = 'No se ha podido cargar el juego.'; console.error(e); }
