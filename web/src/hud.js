// La HUD: espada (vida), tira del elemento (aliento), abanico de técnicas y soga sagrada de la bestia.
import { ajustes, nombreTecla } from './ajustes.js';
import { ORDEN, COLUMNAS } from './iconos.js';
const url = (n) => new URL(`hud/${n}.webp`, document.baseURI).href, pieza = (n) => { const i = new Image(); i.src = url(n); return i; };
const ICONOS = pieza('iconos'), FILAS = Math.ceil(ORDEN.length / COLUMNAS), $ = (s) => document.querySelector(s);
export const piezas = Promise.all([ICONOS].map((i) => i.decode().catch(() => {})));
document.documentElement.style.setProperty('--iconos', `url(${url('iconos')})`); for (const n of ['espada', 'espada_fondo', 'empunadura', 'soga', 'soga_rota', 'ofuda', 'retratos', 'aliento_aire', 'aliento_tierra', 'aliento_agua', 'aliento_fuego', 'aliento_azul']) document.documentElement.style.setProperty(`--${n}`, `url(${url(n)})`);
// un icono suelto para los menús
export const estampa = (n) => { const i = Math.max(0, ORDEN.indexOf(n)); return `<i class="estampa" style="background-position:${(i % COLUMNAS) / (COLUMNAS - 1) * 100}% ${Math.floor(i / COLUMNAS) / (FILAS - 1) * 100}%"></i>`; };
const BASE = ['esquiva', 'viento', 'ascenso', 'desenvaine', 'bloquea'], MAYOR = ['palma', 'c_viento', 'c_ascenso', 'c_desenvaine', 'bloquea'], LAGO = { viento: 1, ascenso: 1, c_viento: 1 };
const azar = (s) => () => { s = (s * 16807) % 2147483647; return (s & 0xffffff) / 0xffffff; };

// fila de sellos: cinco técnicas y la definitiva, más grande. Una unidad es una centésima del alto
export function crearAbanico() {
  const c = $('#abanico'), x = c.getContext('2d'), AN = 452, AL = 104, est = Array.from({ length: 5 }, () => ({ pop: 0, no: 0, usa: 0 })), POS = [[34, 62], [98, 56], [162, 53], [226, 55], [290, 61]], R = 27, FX = 392, FY = 50, FR = 40;
  let elem = 'aire', forma = false, cara = false, lago = false, gira = 1, k = 0, ojoV = 0, lista = 0, sucio = true, late = 0, usaV = 0, gol = 0; const cerdas = (() => { const r = azar(8); return Array.from({ length: 22 }, (_, i) => [i / 22, r(), r()]); })();
  const icono = (n, s) => { const i = ORDEN.indexOf(n); if (i < 0 || !ICONOS.naturalWidth) return; const w = ICONOS.naturalWidth / COLUMNAS, h = ICONOS.naturalHeight / FILAS; x.drawImage(ICONOS, (i % COLUMNAS) * w, Math.floor(i / COLUMNAS) * h, w, h, -s / 2, -s / 2, s, s); };
  const mide = () => { const r = Math.round(c.clientWidth * Math.min(devicePixelRatio || 1, 2)) || 600; if (Math.abs(c.width - r) > 1) { c.width = r; c.height = Math.round(r * AL / AN); } k = c.width / AN; sucio = true; }; addEventListener('resize', mide); mide();
  const tecla = (t, y, f, r) => { x.font = `700 ${t.length > 4 ? 8.6 : t.length > 2 ? 9.6 : 12}px Texto`; const w = Math.max(15, x.measureText(t).width + 8); x.fillStyle = r ? '#a8261a' : '#17120f'; x.beginPath(); x.moveTo(-w / 2 + 1, y - 7.2); x.lineTo(w / 2 - 0.4, y - 6.6); x.lineTo(w / 2 + 0.8, y + 6.4); x.lineTo(-w / 2 - 0.6, y + 7.2); x.closePath(); x.fill(); x.fillStyle = f; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t, 0, y + 0.7); };
  function pinta() {
    x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, AN, AL); const L = cara ? MAYOR : BASE;
    // pincelada seca que las une; en las formas mayores se vuelve roja
    x.strokeStyle = cara ? '#a8261a' : '#17120f'; for (const [q, a, b] of cerdas) { x.globalAlpha = 0.20 + 0.35 * a; x.lineWidth = 0.5 + b * 0.8; x.beginPath(); x.moveTo(4 + a * 26, 64 + q * 12); x.quadraticCurveTo(170, 44 + q * 13 + b * 2, 330 + b * 26 - (1 - a) * 20, 62 + q * 11); x.stroke(); } x.globalAlpha = 1;
    for (let i = 0; i < 5; i++) { const e = est[i], g = Math.min(1, Math.max(0, gira * 1.6 - i * 0.12)), sx = Math.abs(g * 2 - 1), n = L[i], pre = elem === 'agua' && lago && LAGO[n] ? 'lago' : elem; x.save(); x.translate(POS[i][0], POS[i][1] - e.pop * 7); x.scale(Math.max(0.04, sx), 1); const s = 1 + e.pop * 0.16; x.save(); x.scale(s, s); x.shadowColor = 'rgba(12,8,6,.55)'; x.shadowBlur = 5 * k; x.shadowOffsetY = 1.6 * k; if (e.no > 0.4) x.filter = 'grayscale(.85) brightness(.55)'; icono(`${pre}_${n}`, R * 2.12); x.filter = 'none'; x.shadowColor = 'transparent';
      if (e.pop > 0.02) { x.globalCompositeOperation = 'lighter'; x.globalAlpha = e.pop * 0.7; const gr = x.createRadialGradient(0, 0, 2, 0, 0, R); gr.addColorStop(0, '#fff'); gr.addColorStop(1, { aire: '#9fe0d600', tierra: '#f1b76000', agua: '#58b4e800', fuego: '#ff7a1e00' }[elem]); x.fillStyle = gr; x.beginPath(); x.arc(0, 0, R * 0.92, 0, 7); x.fill(); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; } x.restore();
      const t = nombreTecla(ajustes.teclas[i === 0 && cara ? 'ataque' : n.replace('c_', '')] ?? '').replace('Clic izq.', 'Clic').replace('Clic der.', 'Clic d.'); tecla(t, R + 3, '#efe4c9', cara); x.restore(); }
    // la definitiva: el aro se pinta de oro a medida que se carga
    x.save(); x.translate(FX, FY); const z = 1 + lista * 0.04 * Math.sin(late * 5) + usaV * 0.2; x.scale(z, z); x.shadowColor = lista ? 'rgba(200,40,20,.75)' : 'rgba(12,8,6,.55)'; x.shadowBlur = (lista ? 12 : 5) * k; if (!lista) x.filter = `grayscale(${0.75 - ojoV * 0.4}) brightness(${0.55 + ojoV * 0.25})`; icono(`${elem}_tormenta`, FR * 2.1); x.filter = 'none'; x.shadowColor = 'transparent'; x.lineCap = 'round'; if (ojoV > 0.01) for (const [q, a, b] of cerdas) { x.globalAlpha = 0.6 + 0.4 * a; x.strokeStyle = lista ? '#e0361d' : q > 0.6 ? '#f3c65a' : '#d99a2b'; x.lineWidth = 0.4 + b * 0.6; x.beginPath(); x.arc(0, 0, FR - 4.6 + q * 4.6, -1.9 + a * 0.12, -1.9 + a * 0.12 + ojoV * 6.05 * (1 - b * 0.05)); x.stroke(); } x.globalAlpha = 1; tecla(nombreTecla(ajustes.teclas.tormenta), FR + 3, '#efe4c9', lista); x.restore();
  }
  const ir = (o, q, a, v) => { const d = a - o[q]; if (Math.abs(d) < 0.004) { if (o[q] !== a) { o[q] = a; sucio = true; } return; } o[q] += d * v; sucio = true; };
  return { get cara() { return cara; }, elemento(e) { elem = e; sucio = true; }, teclas() { sucio = true; }, mide,
    usa(q) { q = q.replace('c_', ''); if (q === 'tormenta') { usaV = 1; sucio = true; return; } const i = q === 'palma' ? 0 : BASE.indexOf(q); if (i >= 0) { est[i].usa = 0.2; est[i].pop = 1; sucio = true; } },
    mueve(dt, p, costes) { const f = p.forma; if (f !== forma) { forma = f; if (gira >= 1) gira = 0; } if (gira < 1) { const g0 = gira; gira = Math.min(1, gira + dt * 5.2); if (g0 < 0.5 && gira >= 0.5) cara = forma; sucio = true; if (gira >= 1 && cara !== forma) gira = 0; } if (p.enLago !== lago) { lago = p.enLago; sucio = true; }
      const L = cara ? MAYOR : BASE; for (let i = 0; i < 5; i++) { const e = est[i]; if (e.usa > 0) e.usa -= dt; else ir(e, 'pop', 0, 1 - Math.exp(-dt * 11)); const co = L[i] === 'bloquea' || (L[i] === 'palma') ? 0 : costes[L[i]] ?? 0; ir(e, 'no', p.aliento < co ? 1 : 0, 1 - Math.exp(-dt * 14)); }
      const o = { v: ojoV }; ir(o, 'v', p.ojo / 100, 1 - Math.exp(-dt * 7)); ojoV = o.v; const li = p.ojo >= 100 ? 1 : 0; if (li !== lista) { lista = li; if (li) usaV = 0.7; sucio = true; } if (usaV > 0) { usaV = Math.max(0, usaV - dt * 3); sucio = true; } if (lista) { late += dt; gol += dt; if (gol > 0.05) { gol = 0; sucio = true; } } if (sucio) { sucio = false; pinta(); } } };
}
