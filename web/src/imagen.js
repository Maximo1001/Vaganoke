// De la escena a la pantalla: deformación del aire, tinta sobre papel, color y golpes de luz.
import * as THREE from 'three';
import { RUIDO2 } from './glsl.js';
const NIVEL = { alta: { px: 1.5, ms: 4, som: 2048, dens: 1 }, media: { px: 1, ms: 4, som: 2048, dens: 0.62 }, baja: { px: 0.72, ms: 0, som: 1024, dens: 0.34 } };
export class Imagen {
  constructor() {
    const r = this.r = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); r.setPixelRatio(1); r.shadowMap.enabled = true; r.autoClear = false; r.info.autoReset = false; document.body.prepend(r.domElement); this.escena = new THREE.Scene(); this.def = new THREE.Scene(); this.escala = 1; { const g = r.getContext(), d = g.getExtension('WEBGL_debug_renderer_info'), n = d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : ''; this.nivel = /RTX|GTX|Radeon(\(TM\))? (RX|Pro)|Arc\(TM\) [AB]|Apple M/i.test(n) ? 'alta' : 'media'; } // las gráficas integradas empiezan en media this.media = 14; this.cuenta = 0;
    this.RD = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }); this.u = { a: { value: null }, d: { value: this.RD.texture }, px: { value: new THREE.Vector2() }, T: { value: 0 }, tinta: { value: 0 }, foco: { value: new THREE.Vector2(0.62, 0.45) }, empuja: { value: 0 }, golpe: { value: 0 }, dolor: { value: 0 }, vida: { value: 1 }, velo: { value: 1 }, papel: { value: 0 }, asp: { value: 1.7 }, lento: { value: 0 }, ocaso: { value: 0 } };
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: this.u, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: /* glsl */`${RUIDO2}
      varying vec2 u; uniform sampler2D a,d; uniform vec2 px,foco; uniform float T,tinta,empuja,golpe,dolor,vida,velo,papel,asp,lento,ocaso;
      vec3 toma(vec2 p){ return min(texture2D(a,p).rgb,vec3(1.6)); } float lu(vec3 c){ return sqrt(dot(c,vec3(.25,.63,.12))); }
      vec3 hoja(vec2 q){ float f=fb(q*vec2(90.,130.))*.5+fb(q*vec2(8.,420.))*.25+fb(q*vec2(380.,11.))*.25; return vec3(.900,.835,.700)*(.92+.15*f)*(1.-.16*smoothstep(.35,.95,length(q-.5))); }
      void main(){
        vec2 o=clamp(texture2D(d,u).rg,-1.8,1.8)*.0085, c=u-.5; o-=c*dot(c,c)*empuja*.18; vec2 p=u+o; vec3 k=toma(p);
        // desenfoque radial con los impulsos
        if(empuja>.12){ vec3 s=k; for(int i=1;i<6;i++) s+=toma(p-c*float(i)*.010*empuja); k=mix(k,s/6.,smoothstep(.10,.55,length(c))); }
        // color: contraste suave y verdes vivos
        float l=dot(k,vec3(.25,.63,.12)); k=mix(vec3(l),k,1.10-.55*lento*.4); k=k*(1.+.14*(k-.35)); k*=mix(vec3(.93,.98,1.06),vec3(1.05,1.01,.94),smoothstep(.05,.6,l)); k*=1.-.26*smoothstep(.35,.95,length(c*vec2(1.05,1.)));
        if(ocaso>.5){ float g=dot(k,vec3(.25,.60,.15)); float vd=clamp((k.g-max(k.r,k.b))*2.6,0.,1.); k=mix(k,vec3(g*1.12,g*.96,g*.52),vd*.62); k*=mix(vec3(.80,.72,1.10),vec3(1.20,.93,.74),smoothstep(.02,.42,g)); k+=vec3(.016,.006,.020); }
        vec2 q=vec2(u.x*asp,u.y); float tin=tinta; 
        if(tin>.001||golpe>.01){
          // aguada: manchas por capas, contorno y pincel seco
          vec2 w=u+(vec2(n2(q*22.),n2(q*22.+9.))-.5)*.006; vec3 kk=toma(w+o); float L=lu(kk), e=0.; vec2 s=px*1.35; float a0=lu(toma(w+vec2(s.x,0.))),a1=lu(toma(w-vec2(s.x,0.))),a2=lu(toma(w+vec2(0.,s.y))),a3=lu(toma(w-vec2(0.,s.y))); e=abs(a0-a1)+abs(a2-a3); e=smoothstep(.13,.36,e);
          float gr=n2(q*vec2(150.,34.))*.5+n2(q*vec2(420.,90.))*.5, nu=fb(q*3.2); float t=(L-.5)*1.25+.45+(gr-.5)*.16+(nu-.5)*.12; float v=mix(.0,.13,smoothstep(.20,.27,t)); v=mix(v,.34,smoothstep(.36,.43,t)); v=mix(v,.66,smoothstep(.49,.55,t)); v=mix(v,.90,smoothstep(.61,.68,t)); v=mix(v,1.,smoothstep(.76,.84,t)); v=mix(v,1.,.80*smoothstep(.36,.05,u.y+(nu-.5)*.30+(gr-.5)*.10)); v=mix(v,1.,.82*smoothstep(.44,.06,u.x+(nu-.5)*.34)*smoothstep(.30,.50,u.y)*step(golpe,.01)); v=mix(v,.04,e*.8*mix(1.,smoothstep(.05,.40,u.x),step(golpe,.01))*smoothstep(.98,.6,L));
          vec3 pa=hoja(u), I=mix(vec3(.030,.026,.030),pa,v); float ro=smoothstep(.10,.26,kk.r-max(kk.g,kk.b)*1.25); I=mix(I,mix(vec3(.30,.020,.016),vec3(.62,.060,.035),smoothstep(.1,.5,L)),ro*.92);
          float M=1.-smoothstep(-.04,.05,(length((u-foco)*vec2(asp,1.))*.62+fb(q*4.5)*.42)-(1.-tin)*1.75); float bor=smoothstep(.0,.5,M)*smoothstep(1.,.5,M); vec3 mez=mix(I,k,M); mez=mix(mez,mez*vec3(.36,.34,.36),bor*.8); k=mix(k,mez,step(.001,tin));
          // instante de impacto: la imagen se queda en tinta un parpadeo
          float g=smoothstep(.43,.50,L+(gr-.5)*.16)*(1.-e*.9*step(L,.8)); vec3 G=mix(vec3(.02,.018,.022),pa*1.04,g); G=mix(G,vec3(.62,.05,.03),ro); k=mix(k,G,golpe);
        }
        // daño: tinta roja que entra por los bordes; con poca vida, el color se va
        float bo=smoothstep(.20,.62,length(c*vec2(.92,1.05))+(fb(q*5.+T*.05)-.5)*.34); k=mix(k,mix(vec3(.20,.008,.010),k*vec3(1.,.35,.32),.35),bo*dolor*.9); float ba=smoothstep(.34,.0,vida); k=mix(k,vec3(dot(k,vec3(.3,.6,.1)))*vec3(1.02,.98,.95),ba*.55); k=mix(k,k*vec3(.35,.30,.33),ba*bo*(.75+.15*sin(T*4.)));
        k=mix(k,hoja(u),papel); k=mix(k,vec3(.012,.011,.013),velo); gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}` })); m.frustumCulled = false; this.ef = new THREE.Scene(); this.ef.add(m); this.cf = new THREE.OrthographicCamera(); this.calidad('alta');
  }
  calidad(n, dens) { this.auto = n === 'auto'; if (this.auto) n = this.nivel; this.nivel = n; const N = NIVEL[n]; this.RT?.dispose(); this.RT = new THREE.WebGLRenderTarget(4, 4, { samples: N.ms, type: THREE.HalfFloatType }); this.u.a.value = this.RT.texture; if (dens) dens.value = N.dens; this.alCambiar?.(N); this.medida(); }
  medida() { const w = innerWidth, h = innerHeight, N = NIVEL[this.nivel], k = Math.min(devicePixelRatio, N.px) * this.escala; this.r.setPixelRatio(Math.min(devicePixelRatio, Math.max(1, N.px))); this.r.setSize(w, h); const W = this.w = Math.max(2, Math.round(w * k)), H = this.h = Math.max(2, Math.round(h * k)); this.RT.setSize(W, H); this.RD.setSize(W >> 1, H >> 1); this.u.px.value.set(1 / W, 1 / H).multiplyScalar(Math.max(1, H / 900)); this.u.asp.value = w / h; if (this.camara) { this.camara.aspect = w / h; this.camara.updateProjectionMatrix(); } this.alMedir?.(H); }
  // en automático: si la tarjeta no llega, baja la resolución poco a poco, y luego la cantidad de hierba
  vigila(ms) { if (!this.auto || ms > 1000) return; ms = Math.min(ms, 120); this.media += (ms - this.media) * 0.06; if (++this.cuenta < 50) return; if (this.media > 20.5) { this.cuenta = 0; if (this.escala > 0.72) this.escala -= 0.12; else if (this.nivel !== 'baja') { this.nivel = this.nivel === 'alta' ? 'media' : 'baja'; this.escala = 1; this.media = 15; return this.calidad('auto', this.dens); } else return; this.medida(); this.media = 15; } }
  dibuja(cam) { const r = this.r; r.info.reset(); this.antes?.(cam); r.setRenderTarget(this.RT); r.clear(); r.render(this.escena, cam); r.setRenderTarget(this.RD); r.setClearColor(0, 0); r.clear(); r.render(this.def, cam); r.setRenderTarget(null); r.render(this.ef, this.cf); }
}
