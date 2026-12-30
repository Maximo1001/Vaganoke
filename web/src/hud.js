// La HUD: espada (vida), tira del elemento (aliento), abanico de técnicas y soga sagrada de la bestia.
import { ajustes, nombreTecla } from './ajustes.js';
import { ORDEN, COLUMNAS } from './iconos.js';
const url = (n) => new URL(`hud/${n}.webp`, document.baseURI).href, pieza = (n) => { const i = new Image(); i.src = url(n); return i; };
const LAMINAS = pieza('laminas'), ICONOS = pieza('iconos'), FILAS = Math.ceil(ORDEN.length / COLUMNAS), $ = (s) => document.querySelector(s);
export const piezas = Promise.all([LAMINAS, ICONOS].map((i) => i.decode().catch(() => {})));
document.documentElement.style.setProperty('--iconos', `url(${url('iconos')})`); for (const n of ['espada', 'espada_fondo', 'empunadura', 'soga', 'soga_rota', 'ofuda', 'retratos', 'aliento_aire', 'aliento_tierra', 'aliento_agua', 'aliento_fuego', 'aliento_azul']) document.documentElement.style.setProperty(`--${n}`, `url(${url(n)})`);
// un icono suelto para los menús
export const estampa = (n) => { const i = Math.max(0, ORDEN.indexOf(n)); return `<i class="estampa" style="background-position:${(i % COLUMNAS) / (COLUMNAS - 1) * 100}% ${Math.floor(i / COLUMNAS) / (FILAS - 1) * 100}%"></i>`; };
const BASE = ['esquiva', 'viento', 'ascenso', 'desenvaine', 'bloquea'], MAYOR = ['palma', 'c_viento', 'c_ascenso', 'c_desenvaine', 'bloquea'], LAGO = { viento: 1, ascenso: 1, c_viento: 1 };
const azar = (s) => () => { s = (s * 16807) % 2147483647; return (s & 0xffffff) / 0xffffff; };

// abanico: 1 unidad = 0,1 rem. El clavillo es el Ojo; las láminas se abren a su alrededor
export function crearAbanico() {
  const c = $('#abanico'), x = c.getContext('2d'), TAM = 198, CX = 160, CY = 160, est = Array.from({ length: 5 }, () => ({ pop: 0, no: 0, usa: 0 })), cerdas = (() => { const r = azar(8); return Array.from({ length: 26 }, (_, i) => [i / 26, r(), r()]); })();
  let elem = 'aire', forma = false, cara = false, lago = false, gira = 1, k = 0, ojo = 0, ojoV = 0, lista = 0, sucio = true, late = 0, usaV = 0, gol = 0;
  const icono = (n, s) => { const i = ORDEN.indexOf(n); if (i < 0) return; const w = ICONOS.naturalWidth / COLUMNAS, h = ICONOS.naturalHeight / FILAS; x.drawImage(ICONOS, (i % COLUMNAS) * w, Math.floor(i / COLUMNAS) * h, w, h, -s / 2, -s / 2, s, s); };
  const mide = () => { const r = c.clientWidth * Math.min(devicePixelRatio || 1, 2) || 380; if (Math.abs(c.width - r) > 1) { c.width = c.height = r; } k = c.width / TAM; sucio = true; }; addEventListener('resize', mide); mide();
  function pinta() {
    x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, TAM, TAM); const pw = LAMINAS.naturalWidth / 10, ph = LAMINAS.naturalHeight, W = 57.1276, H = 160, L = cara ? MAYOR : BASE, abre = Math.abs(gira * 2 - 1), ab = 0.10 + 0.90 * (1 - (1 - abre) ** 2.4);
    for (let i = 0; i < 5; i++) { const e = est[i], a = (-83 + i * 18.6) * ab * Math.PI / 180 - (1 - ab) * 0.72; x.save(); x.translate(CX, CY); x.rotate(a); x.translate(0, -e.pop * 9); x.shadowColor = 'rgba(15,10,8,.45)'; x.shadowBlur = 5 * k; x.shadowOffsetY = 1.5 * k; x.drawImage(LAMINAS, pw * (i + (cara ? 5 : 0)), 0, pw, ph, -W / 2, -H + 2, W, H); x.shadowColor = 'transparent';
      if (e.pop > 0.02) { x.globalAlpha = e.pop * 0.85; x.globalCompositeOperation = 'source-atop'; const g = x.createRadialGradient(0, -108, 4, 0, -108, 52); g.addColorStop(0, '#fff'); g.addColorStop(1, { aire: '#aee3dc00', tierra: '#f1b76000', agua: '#58b4d800', fuego: '#ff8a2e00' }[elem]); x.fillStyle = g; x.fillRect(-26, -152, 52, 92); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; }
      if (ab > 0.55) { const q = (ab - 0.55) / 0.45, n = L[i], pre = elem === 'agua' && lago && LAGO[n] ? 'lago' : elem; x.save(); x.translate(0, -113); x.rotate(-a * 0.86); x.globalAlpha = q * (1 - e.no * 0.68); if (e.no > 0.4) x.filter = 'grayscale(.8)'; icono(`${pre}_${n}`, 44 * (1 + e.pop * 0.18)); x.restore();
        const t = nombreTecla(ajustes.teclas[i === 0 && cara ? 'ataque' : n.replace('c_', '')] ?? '').replace('Clic izq.', 'Clic').replace('Clic der.', 'Clic d.'); x.save(); x.translate(0, -74.5); x.rotate(-a); x.globalAlpha = q; x.font = `700 ${t.length > 4 ? 7.6 : t.length > 2 ? 8.6 : 11}px Texto`; const w = Math.max(11.5, x.measureText(t).width + 6); x.fillStyle = '#17120f'; x.beginPath(); x.roundRect(-w / 2, -6.4, w, 12.8, [3, 2, 3.4, 2.2]); x.fill(); x.fillStyle = '#efe4c9'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t, 0, 0.6); x.restore(); }
      x.restore(); }
    // clavillo: laca negra, el círculo de tinta se cierra al llenarse
    x.save(); x.translate(CX, CY); const z = 1 + lista * 0.05 * Math.sin(late * 5) + usaV * 0.25; x.scale(z, z); x.shadowColor = 'rgba(15,10,8,.5)'; x.shadowBlur = 5 * k; x.fillStyle = '#17120f'; x.beginPath(); x.arc(0, 0, 33.5, 0, 7); x.fill(); x.shadowColor = 'transparent'; x.fillStyle = lista ? '#f3e6c6' : '#cdbf9f'; x.beginPath(); x.arc(0, 0, 25.4, 0, 7); x.fill();
    const arco = (v, col) => { x.strokeStyle = col; x.lineCap = 'round'; for (const [q, r1, r2] of cerdas) { x.globalAlpha = 0.55 + 0.45 * r1; x.lineWidth = 0.5 + r2 * 0.6; x.beginPath(); x.arc(0, 0, 26.6 + q * 6.4, -2 + r1 * 0.1, -2 + r1 * 0.1 + v * 6.1 * (1 - r2 * 0.05)); x.stroke(); } x.globalAlpha = 1; }; arco(1, '#3c332c'); if (ojoV > 0.01) arco(ojoV, lista ? '#e23c22' : '#e0a93a');
    x.globalAlpha = lista ? 1 : 0.36 + 0.3 * ojoV; if (!lista) x.filter = 'grayscale(.7)'; icono(`${elem}_tormenta`, 46); x.filter = 'none'; x.globalAlpha = 1; const t = nombreTecla(ajustes.teclas.tormenta); x.font = '700 11px Texto'; const w = Math.max(12, x.measureText(t).width + 6); x.fillStyle = lista ? '#b5281b' : '#17120f'; x.strokeStyle = '#efe4c9'; x.lineWidth = 0.8; x.beginPath(); x.roundRect(17 - w / 2, 18, w, 13.4, [3, 2, 3.4, 2.2]); x.fill(); x.stroke(); x.fillStyle = '#efe4c9'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t, 17, 25.3); x.restore();
  }
  const ir = (o, q, a, v) => { const d = a - o[q]; if (Math.abs(d) < 0.004) { if (o[q] !== a) { o[q] = a; sucio = true; } return; } o[q] += d * v; sucio = true; };
  return { get cara() { return cara; }, elemento(e) { elem = e; sucio = true; }, teclas() { sucio = true; }, mide,
    usa(q) { q = q.replace('c_', ''); if (q === 'tormenta') { usaV = 1; sucio = true; return; } const i = q === 'palma' ? 0 : BASE.indexOf(q); if (i >= 0) { est[i].usa = 0.2; est[i].pop = 1; sucio = true; } },
    mueve(dt, p, costes) { const f = p.forma; if (f !== forma) { forma = f; if (gira >= 1) gira = 0; } if (gira < 1) { const g0 = gira; gira = Math.min(1, gira + dt * 5.2); if (g0 < 0.5 && gira >= 0.5) cara = forma; sucio = true; if (gira >= 1 && cara !== forma) gira = 0; } if (p.enLago !== lago) { lago = p.enLago; sucio = true; }
      const L = cara ? MAYOR : BASE; for (let i = 0; i < 5; i++) { const e = est[i]; if (e.usa > 0) e.usa -= dt; else ir(e, 'pop', 0, 1 - Math.exp(-dt * 11)); const co = L[i] === 'bloquea' || (L[i] === 'palma') ? 0 : costes[L[i]] ?? 0; ir(e, 'no', p.aliento < co ? 1 : 0, 1 - Math.exp(-dt * 14)); }
      const o = { v: ojoV }; ir(o, 'v', p.ojo / 100, 1 - Math.exp(-dt * 7)); ojoV = o.v; const li = p.ojo >= 100 ? 1 : 0; if (li !== lista) { lista = li; if (li) usaV = 0.7; sucio = true; } if (usaV > 0) { usaV = Math.max(0, usaV - dt * 3); sucio = true; } if (lista) { late += dt; gol += dt; if (gol > 0.05) { gol = 0; sucio = true; } } if (sucio) { sucio = false; pinta(); } } };
}
