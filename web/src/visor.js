// Visor del jefe junto al protagonista: ataques, estacas y liberación.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { modelo } from './carga.js';
import { vestir } from './tinta.js';
import { crearJefe, BUEY } from './jefe.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75)); renderer.shadowMap.enabled = true; document.body.prepend(renderer.domElement);
const escena = new THREE.Scene(); escena.background = new THREE.Color(0x97a69b);
const camara = new THREE.PerspectiveCamera(34, 1, 0.1, 200); camara.position.set(11, 4.2, 13.5);
const control = new OrbitControls(camara, renderer.domElement); control.target.set(0, 2.7, 0.6); control.enableDamping = true; control.maxPolarAngle = 1.62; control.minDistance = 2; control.maxDistance = 40;
const sol = new THREE.DirectionalLight(0xffffff, Math.PI); sol.position.set(-9, 16, 12); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 45 }); sol.shadow.normalBias = 0.04; escena.add(sol);
const suelo = new THREE.Mesh(new THREE.CircleGeometry(40, 64).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.28, color: 0x3a3550 })); suelo.receiveShadow = true; escena.add(suelo);

const aviso = document.getElementById('carga'), panel = document.getElementById('panel');
try {
  const [jefe, { scene: prota }] = await Promise.all([crearJefe(BUEY, (e) => { aviso.textContent = `Despertando al buey… ${(e.loaded / 1048576).toFixed(1)} MB`; }), modelo('protagonista')]);
  escena.add(jefe.raiz, jefe.cenizas.puntos, prota); const comunProta = vestir(prota); prota.position.set(2.4, 0.018, 6.6); prota.rotation.y = Math.PI + 0.35; aviso.remove();
  const botones = [['reposo', 'Reposo'], ['andar', 'Andar'], ['aviso_embestida', 'Embestida'], ['cornada', 'Cornada'], ['pisoton', 'Pisotón'], ['coz', 'Coz'], ['bramido', 'Bramido'], ['aturdido', 'Aturdido'], ['estaca', 'Romper estaca'], ['liberar', 'Liberar'], ['maldecir', 'Empezar de nuevo']];
  panel.hidden = false; panel.innerHTML = botones.map(([k, n]) => `<button data-x="${k}">${n}</button>`).join('');
  const pinta = () => { for (const b of panel.children) b.disabled = jefe.libre && b.dataset.x !== 'maldecir'; };
  panel.addEventListener('click', (e) => { const k = e.target.dataset.x; if (!k) return; if (k === 'liberar') jefe.liberar(); else if (k === 'maldecir') jefe.maldecir(); else if (k === 'estaca') { const i = jefe.rotas.indexOf(false); if (i === 2) jefe.liberar(); else if (i >= 0) jefe.romper(i); } else jefe.anima(k); pinta(); });
  const reloj = new THREE.Timer(), viento = new THREE.Vector3(); let quieto = false;
  const cuadro = (dt) => { const t = reloj.getElapsed(); viento.set(1.1 + Math.sin(t * 0.4) * 0.7, 0, 0.5 * Math.sin(t * 0.27)); comunProta.uTiempo.value = t; jefe.mueve(dt, viento); };
  const medida = () => { const w = innerWidth, h = innerHeight; renderer.setSize(w, h); camara.aspect = w / h; camara.updateProjectionMatrix(); jefe.cenizas.puntos.material.uniforms.uAlto.value = h * renderer.getPixelRatio(); }; addEventListener('resize', medida); medida();
  renderer.setAnimationLoop((ms) => { reloj.update(ms); if (!quieto) cuadro(reloj.getDelta()); control.update(); renderer.render(escena, camara); });
  window.visor = { dibuja: () => renderer.render(escena, camara), jefe, camara, control, renderer, cuadro, set quieto(v) { quieto = v; } };
} catch (e) { aviso.textContent = 'No se ha podido cargar el modelo.'; console.error(e); }
