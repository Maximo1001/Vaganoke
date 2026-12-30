// La nevada: faroles encendidos alrededor del claro, y el montículo que delata a la bestia cuando va por debajo.
import * as THREE from 'three';
import { linea } from './entorno.js';
import { RUIDO2 } from './glsl.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export class Nieve {
  constructor(piedras) {
    this.g = new THREE.Group(); this.g.visible = false; this.luces = []; this.choques = [];
    const brillo = (e, piso) => new THREE.Mesh(new THREE.PlaneGeometry(e, e), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: this.t ??= { value: 0 }, s: { value: Math.random() * 9 } }, vertexShader: piso ? 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }' : `varying vec2 u; void main(){ u=uv*2.-1.; vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.); p.xy+=position.xy; p.z+=.5; gl_Position=projectionMatrix*p; }`, fragmentShader: `${RUIDO2} varying vec2 u; uniform float t,s; void main(){ float l=length(u), f=.88+.12*n2(vec2(t*5.+s,s)); float a=${piso ? 'smoothstep(1.,.0,l); a*=a*.95; a*=.8+.35*n2(u*9.+s)' : 'pow(max(1.-l,0.),2.2)*.85'}; gl_FragColor=vec4(vec3(1.,.50,.16)*a*f,1.); }` }));
    const llama = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.92, 0.34) }), vent = new THREE.BoxGeometry(0.34, 0.30, 0.34);
    for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283 + 0.35, r = 27 + (i % 3) * 3.4, x = Math.cos(a) * r, z = Math.sin(a) * r, e = 1.5, f = new THREE.Group(), m = new THREE.Mesh(piedras.farol, piedras.mat); m.castShadow = m.receiveShadow = true; const v = new THREE.Mesh(vent, llama); v.position.y = 1.85; v.scale.set(1.35, 1, 1.35); const gorro = new THREE.Mesh(new THREE.SphereGeometry(0.62, 16, 8, 0, 6.3, 0, 1.45), new THREE.MeshLambertMaterial({ color: 0xdfe8f6, emissive: 0x33405c })); gorro.scale.y = 0.42; gorro.position.y = 2.18; const s = brillo(11, true); s.rotation.x = -Math.PI / 2; s.position.y = 0.05; const h = brillo(3.4, false); h.position.y = 1.85; f.add(m, linea(piedras.farol, 0.016), v, gorro, s, h); f.position.set(x, -0.1, z); f.rotation.y = -a; f.scale.setScalar(e); this.g.add(f); this.choques.push([x, z, 0.8]); }
    // montículo: una loma de nieve que avanza y se resquebraja
    const geo = new THREE.SphereGeometry(1, 40, 18, 0, 6.2832, 0, 1.5708), mat = new THREE.MeshLambertMaterial({ color: 0xffffff }); this.mu = { t: this.t, k: { value: 0 } };
    mat.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.mu); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vP; uniform float t,k;${RUIDO2}`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=(modelMatrix*vec4(position,1.)).xyz; float gr=n2(vP.xz*2.6)*.5+n2(vP.xz*6.)*.3; transformed*=1.+(gr-.4)*.42; transformed.y*=k;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vP;${RUIDO2}`).replace('#include <opaque_fragment>', 'float g=n2(vP.xz*3.)*.6+n2(vP.xz*8.)*.4, l=dot(normalize(vNormal),normalize(vec3(-.3,.8,.4)))*.6+g*.6; vec3 c=mix(vec3(.36,.46,.68),vec3(.64,.72,.88),smoothstep(.42,.50,l)); c=mix(c,vec3(.90,.94,.99),smoothstep(.68,.76,l)); outgoingLight=c;\n#include <opaque_fragment>'); };
    this.loma = new THREE.Mesh(geo, mat); this.loma.visible = false; this.loma.castShadow = this.loma.receiveShadow = true; this.loma.frustumCulled = false; this.g.add(this.loma);
  }
  ver(x) { this.g.visible = x; this.loma.visible = false; }
  // k: cuánto abulta (0 desaparece)
  monticulo(p, giro, k) { this.loma.visible = k > 0.01; this.loma.position.set(p.x, -0.05, p.z); this.loma.rotation.y = giro; this.loma.scale.set(1.25, 1.05, 2.3); this.mu.k.value = k; }
  mueve(t) { this.t.value = t; }
}
void V;
