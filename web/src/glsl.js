// Trozos de sombreado que comparten la hierba, el suelo, los árboles y las nubes.
export const RUIDO2 = /* glsl */`
float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 x){ vec2 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return n2(p)*.55+n2(p*2.1+7.3)*.28+n2(p*4.3+3.1)*.17; }`;
// Rachas grandes que recorren el prado, y sombras de nubes que pasan por encima
export const CLIMA = /* glsl */`
uniform float uT;
float racha(vec2 b){ vec2 q=b*vec2(.052,.030)-uT*vec2(.17,.055); return smoothstep(.40,.80,fb(q)); }
float nublado(vec2 b){ return smoothstep(.56,.74,fb(b*.017-uT*vec2(.010,.004)+4.)); }`;
