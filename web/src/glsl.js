// Trozos de sombreado que comparten la hierba, el suelo, los árboles y las nubes.
export const RUIDO2 = /* glsl */`
float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 x){ vec2 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return n2(p)*.55+n2(p*2.1+7.3)*.28+n2(p*4.3+3.1)*.17; }`;
// Rachas grandes que recorren el prado, y sombras de nubes que pasan por encima
// 1 en la nevada, 0 en los otros lugares
export const NIEVE = 'float nevado(){ return step(1.5,uOc)*step(uOc,2.5); }';
export const CLIMA = /* glsl */`
uniform float uT;
float racha(vec2 b){ vec2 q=b*vec2(.052,.030)-uT*vec2(.17,.055); return smoothstep(.40,.80,fb(q)); }
uniform float uOc;
// metros de agua hacia dentro de la charca (negativo: tierra firme). Solo existe en el humedal
float charca(vec2 b){ float a=atan(b.y+3.,b.x); return (uOc<.5||uOc>1.5)?-50.:25.+2.6*sin(a*2.+1.)+1.9*sin(a*5.+.4)+.7*sin(a*11.)-length(b-vec2(0.,-3.)); }
float nublado(vec2 b){ return smoothstep(.56,.74,fb(b*.017-uT*vec2(.010,.004)+4.)); }`;

// El cielo, de día y al ocaso: lo usan la bóveda y el reflejo del agua
export const CIELO = /* glsl */`
vec3 cielo(vec3 d,vec3 sol,vec3 nie,float oc,float t){ float h=d.y; vec2 q=d.xz/(max(h,.0)+.22); float ci=fb(vec2(q.x*.9+q.y*.5,q.y*3.2-q.x*1.2)+t*.004), s=max(dot(d,sol),0.); vec3 c;
  if(oc<.5){ c=mix(nie*1.06,vec3(.235,.560,.760),smoothstep(.0,.26,h)); c=mix(c,vec3(.060,.270,.560),smoothstep(.18,.95,h)); c=mix(c,vec3(.93,.96,.97),smoothstep(.50,.86,ci)*smoothstep(.05,.30,h)*.55); c+=vec3(1.,.86,.60)*(pow(s,9.)*.17+pow(s,60.)*.30); return mix(c,vec3(1.35,1.30,1.12),smoothstep(.9985,.9991,s)); }
  // desierto: azul hondo arriba, polvo dorado en el horizonte y un sol enorme velado
  if(oc>2.5){ c=mix(vec3(.96,.66,.44),vec3(.90,.72,.54),smoothstep(-.02,.07,h)); c=mix(c,vec3(.36,.60,.66),smoothstep(.05,.30,h)); c=mix(c,vec3(.060,.235,.420),smoothstep(.24,.95,h)); float v=smoothstep(.52,.80,ci)*smoothstep(.05,.26,h); c=mix(c,vec3(1.,.90,.74),v*.55); c+=vec3(1.,.70,.36)*(pow(s,7.)*.24+pow(s,50.)*.30); return mix(c,vec3(1.45,1.32,1.02),smoothstep(.9945,.9952,s)); }
  // noche de nevada: luna llena con halo entre nubes que pasan
  if(oc>1.5){ c=mix(vec3(.62,.70,.86),vec3(.30,.40,.64),smoothstep(-.02,.20,h)); c=mix(c,vec3(.085,.135,.33),smoothstep(.14,.85,h)); float v=smoothstep(.42,.80,ci)*smoothstep(.0,.2,h); vec3 nu=mix(vec3(.34,.42,.62),vec3(.95,.98,1.02),pow(s,10.)); c=mix(c,nu,v*.62); vec2 e=d.xz/(abs(h)+.35)*46.; float es=step(.985,h2(floor(e)))*smoothstep(.34,.0,length(fract(e)-.5))*smoothstep(.15,.4,h)*(1.-v); c+=es*(.5+.5*sin(t*2.+h2(floor(e)+3.)*30.)); c+=vec3(.55,.68,.95)*(pow(s,14.)*.30+pow(s,90.)*.35); float lu=smoothstep(.9958,.9964,s); return mix(c,vec3(1.45,1.47,1.40)*(.86+.18*n2(d.xy*60.)),lu); }
  c=mix(vec3(.96,.47,.20),vec3(.66,.25,.24),smoothstep(-.01,.13,h)); c=mix(c,vec3(.27,.155,.30),smoothstep(.09,.34,h)); c=mix(c,vec3(.075,.085,.225),smoothstep(.28,.95,h)); float v=smoothstep(.46,.80,ci)*smoothstep(.02,.16,h); c=mix(c,mix(vec3(.95,.44,.25),vec3(.40,.20,.33),smoothstep(.10,.55,h)),v*.62); c+=vec3(1.,.50,.18)*(pow(s,6.)*.20+pow(s,40.)*.30); return mix(c,vec3(1.45,.62,.24),smoothstep(.9952,.9962,s)); }`;
