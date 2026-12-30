// Aspecto de Vaganoke: luz por capas como pintura, y línea de tinta alrededor.
import * as THREE from 'three';

const RUIDO = /* glsl */`
float hash3(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float ruido(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;

// Los modelos comprimidos guardan la posición encogida; esto devuelve cuánto miden de verdad
const escalaDe = (malla) => malla.isSkinnedMesh ? new THREE.Vector3().setFromMatrixColumn(malla.skeleton.boneInverses[0], 0).length() : 1;

// Uniformes que comparten todas las piezas de un personaje
export const estado = () => ({ uTiempo: { value: 0 }, uViento: { value: 0.35 }, uLibre: { value: 0 }, uGolpe: { value: new THREE.Vector4(0, 0, 0, 9) }, uFuerza: { value: 0 }, uVela: { value: 1 }, uFlash: { value: 0 }, uHielo: { value: 0 } });

const VERTICE = /* glsl */`
varying vec3 vReposo; uniform float uEsc, uTiempo, uViento, uLibre, uFuerza; uniform vec4 uGolpe; varying float vOnda;
#ifdef LIBRE
  attribute vec4 _libre; varying vec4 vLibre; varying float vPaso;
#endif
#ifdef PELO
  varying vec2 vHebra;
#endif`;
const MUEVE = /* glsl */`
#ifdef PELO
  vHebra = uv; { vec3 r = position*uEsc; float o = sin(uTiempo*1.9 + r.x*1.7 + r.z*1.3)*.6 + sin(uTiempo*3.7 + r.y*2.9 + r.z)*.4;
  transformed += vec3(.055*o, .012*o, .045*sin(uTiempo*1.4 + r.y*2.)) * uViento * uv.y*uv.y / uEsc; }
#endif`;
// Cada golpe recorre el pelaje como una onda desde donde ha entrado
const GOLPE = /* glsl */`
{ vec3 w=(modelMatrix*vec4(transformed,1.)).xyz; vec3 d=w-uGolpe.xyz; float l=length(d), tt=uGolpe.w, fr=tt*9.; vOnda=uFuerza*exp(-l*l*.75)*exp(-tt*10.); 
  float o=uFuerza*exp(-abs(l-fr)*1.5)*exp(-tt*4.2)*smoothstep(4.2,.5,l); transformed+=transpose(mat3(modelMatrix))*normalize(d+1e-4)*.17*o; }`;
// La ola de color sale del lomo y recorre el cuerpo
const OLA = /* glsl */`
#ifdef LIBRE
  { vec3 r = transformed; float d = length(r - vec3(0.,3.4,.9))/5.2 + ruido(r*2.6)*.14; vPaso = uLibre*1.35 - d; vLibre = _libre; }
#endif`;

export function pintado(origen, malla, comun, { sombra = [0.60, 0.50, 0.62], pincel = 0.10, pelo = false, libre = false, disuelve = null, trazo = 1 } = {}) {
  const m = new THREE.MeshLambertMaterial({ map: origen.map, vertexColors: origen.vertexColors, side: THREE.DoubleSide });
  m.defines = { ...(pelo && { PELO: 1 }), ...(libre && { LIBRE: 1 }), ...(disuelve && { DISUELVE: 1 }) };
  const esc = { value: escalaDe(malla) };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, comun, { uEsc: esc, uSombra: { value: new THREE.Vector3(...sombra) }, uDisuelve: disuelve ?? { value: 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VERTICE}\n${RUIDO}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvReposo = position*uEsc;\n${MUEVE}`)
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>\n${OLA}\n${GOLPE}`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', /* glsl */`#include <common>
varying vec3 vReposo; uniform vec3 uSombra; uniform float uDisuelve, uTiempo, uVela, uFlash, uHielo; varying float vOnda;
#ifdef LIBRE
  varying vec4 vLibre; varying float vPaso;
#endif
#ifdef PELO
  varying vec2 vHebra;
#endif
${RUIDO}`)
      .replace('#include <color_fragment>', /* glsl */`#include <color_fragment>
float luzPropia = 0., ascua = 0.;
#ifdef LIBRE
  #ifndef USE_MAP
    diffuseColor.rgb = mix(diffuseColor.rgb, vLibre.rgb, smoothstep(0.,.10,vPaso)); luzPropia = vLibre.a;
  #endif
  ascua = smoothstep(.0,.015,vPaso)*smoothstep(.07,.02,vPaso)*.8;
#endif
#ifdef PELO
  { float h = vHebra.x*7. + ruido(vReposo*3.)*3.; diffuseColor.rgb *= .80 + .30*smoothstep(.12,.55,abs(fract(h)-.5)*2.) ; }
#endif
#ifdef DISUELVE
  { float r = ruido(vReposo*5.5)*.65 + ruido(vReposo*17.)*.35, q = uDisuelve*1.12 - r; if (q > 0.) discard; ascua = max(ascua, smoothstep(-.10,-.01,q)*step(.001,uDisuelve)); }
#endif`)
      .replace('#include <opaque_fragment>', /* glsl */`
        float trazo = ruido(vReposo*vec3(38.,11.,38.)*${trazo.toFixed(2)})*.65 + ruido(vReposo*vec3(120.,34.,120.)*${trazo.toFixed(2)})*.35 - .5;
        float luz = dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb, vec3(.333)), .001);
        luz += trazo * ${(pincel * 1.8).toFixed(3)};
        vec3 nMundo = inverseTransformDirection(normal, viewMatrix);
        float relleno = dot(nMundo, normalize(vec3(-.52,.69,.50))) + trazo*.3;
        vec3 fondo = uSombra * mix(vec3(.70,.66,.76), vec3(1.), smoothstep(.02,.16,relleno));
        fondo = mix(fondo, uSombra*1.14, smoothstep(.50,.60,relleno));
        vec3 tono = mix(fondo, vec3(1.), smoothstep(.40,.46,luz));
        tono = mix(tono, vec3(1.10,1.07,.98), smoothstep(.84,.92,luz));
        outgoingLight = diffuseColor.rgb * mix(tono, vec3(1.15 + .25*sin(uTiempo*2.1 + vReposo.y*2.)) * mix(.22, 1. + uFlash*1.6, uVela), luzPropia);
        outgoingLight = mix(outgoingLight, vec3(.93,1.,.98), clamp(vOnda*1.15,0.,.82)*(.55+.45*step(0.,trazo+.12)));
        outgoingLight = mix(outgoingLight, vec3(1.,.80,.42), ascua*.85);
        if (uHielo > .01) { float h = ruido(vReposo*3.1)*.55 + ruido(vReposo*11.)*.45, q = uHielo*1.25 - h - (1.-uHielo)*.12*(1.-nMundo.y); float k = smoothstep(.0,.06,q); vec3 hi = mix(vec3(.16,.42,.55), vec3(.56,.86,.92), smoothstep(.40,.47,luz+trazo*.4)); hi = mix(hi, vec3(.94,1.,1.), smoothstep(.10,.0,abs(q-.03)) + smoothstep(.60,.68,ruido(vReposo*19.))*.6); outgoingLight = mix(outgoingLight, hi, k*.90); }
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => JSON.stringify([m.defines, pincel, trazo]);
  return m;
}

// Contorno: la misma malla, hinchada y vista por detrás. El grosor varía como un pincel.
export function tinta(malla, comun, { grosor = 0.0017, pelo = false, disuelve = null } = {}) {
  const m = new THREE.MeshBasicMaterial({ color: 0x1c1517, side: THREE.BackSide }), esc = { value: escalaDe(malla) };
  m.defines = { ...(pelo && { PELO: 1 }), ...(disuelve && { DISUELVE: 1 }) };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, comun, { uEsc: esc, uGrosor: { value: grosor }, uDisuelve: disuelve ?? { value: 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VERTICE}\nuniform float uGrosor;\n${RUIDO}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvReposo = position*uEsc;\n${MUEVE}\nvOnda=0.;\ntransformed += normalize(normal) * uGrosor / uEsc * (.55 + .9*ruido(vReposo*11.));`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vReposo; uniform float uDisuelve, uLibre;\n${RUIDO}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n#ifdef PELO\n  diffuseColor.rgb = mix(vec3(.018,.021,.032), vec3(.20,.135,.085), uLibre);\n#endif\n#ifdef DISUELVE\n  if (uDisuelve*1.12 > ruido(vReposo*5.5)*.65 + ruido(vReposo*17.)*.35) discard;\n#endif`);
  };
  m.customProgramCacheKey = () => 'tinta' + JSON.stringify(m.defines);
  return m;
}

export function vestirMalla(o, comun, op = {}) {
  o.material = pintado(o.material, o, comun, op); o.castShadow = op.sombraPropia !== false; o.receiveShadow = true; o.frustumCulled = false;
  if (op.linea === 0) return;
  const c = new THREE.SkinnedMesh(o.geometry, tinta(o, comun, { grosor: op.linea ?? 0.0017, pelo: op.pelo, disuelve: op.disuelve })); c.bind(o.skeleton, o.bindMatrix); c.frustumCulled = false;
  if (o.morphTargetInfluences) { c.morphTargetInfluences = o.morphTargetInfluences; c.morphTargetDictionary = o.morphTargetDictionary; }
  o.parent.add(c); return c;
}
export function vestir(raiz, comun = estado(), op) { const p = []; raiz.traverse((o) => { if (o.isSkinnedMesh) p.push(o); }); for (const o of p) vestirMalla(o, comun, op); return comun; }
