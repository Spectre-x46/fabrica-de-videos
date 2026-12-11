// Revisión automática de VISIBILIDAD y LEGIBILIDAD de todo texto en una escena armada (render/Sxx/index.html).
// Recorre la línea de tiempo cada --paso s y, para cada elemento con texto propio que se ve (opacidad efectiva ≥ 0,25 y
// revelado completo), detecta:
//   fuera_de_cuadro    parte del texto (con margen para la tinta que sobresale) queda fuera del cuadro
//   recortado          un contenedor con overflow/clip-path, o su propio revelado (clip-path), corta la tinta
//   lineas             el texto se parte en más líneas que las previstas (<br> + 1)
//   fuera_de_soporte   se sale del papel, placa o tarjeta que lo contiene (el fondo visible más cercano)
//   tapado             otra capa opaca queda encima de ≥ 2 de 5 puntos del texto
//   tinta_cortada      (píxeles) al quitar los recortes del texto y de sus contenedores la imagen cambia: algo se cortaba
//   poco_legible       (píxeles) al ocultar el texto la imagen casi no cambia: no se distingue del fondo
// No juzga la intención: entrega intervalos y una captura marcada por problema para decidir. Es general (no conoce las
// clases de cada episodio): «texto» = cualquier elemento con un nodo de texto propio no vacío.
//
// Uso: node revisar_textos.cjs <dir de la escena armada> [--paso 0.2] [--salida informe.json] [--capturas DIR]
// Requiere el Chrome de HyperFrames (npx hyperframes browser path) y Playwright (el de playwright-mcp).
const path = require('path'), fs = require('fs'), { execSync } = require('child_process');
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));

const args = process.argv.slice(2);
const dir = path.resolve(args[0]);
const crypto = require('crypto');
const inventory = path.join(dir, 'recursos-manifiesto.json');
const sourceHash = () => {
  if (!fs.existsSync(inventory)) return null;
  const bytes = fs.readFileSync(inventory), manifest = JSON.parse(bytes);
  if (!Array.isArray(manifest.archivos) || !manifest.archivos.some(x => x.path === 'index.html')) throw new Error('inventario_escena_incompleto');
  for (const item of manifest.archivos) {
    const source = path.resolve(dir, item.path);
    if (!source.startsWith(dir + path.sep) || item.path.split(/[\\/]/).some(x => x.startsWith('.env'))) throw new Error('ruta_recurso_invalida');
    if (crypto.createHash('sha256').update(fs.readFileSync(source)).digest('hex') !== item.sha256) throw new Error('recurso_escena_obsoleto');
  }
  return crypto.createHash('sha256').update(bytes).digest('hex');
};
const inputHash = sourceHash();

const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const PASO = parseFloat(opt('--paso', '0.2'));
const SAL = opt('--salida', path.join(dir, 'textos.json'));
const CAP = opt('--capturas', null);
// tamaño del cuadro (escena-meta.json de armar_escena.py; 1920×1080 por defecto, 1080×1920 en verticales)
const META = fs.existsSync(path.join(dir, 'escena-meta.json')) ? JSON.parse(fs.readFileSync(path.join(dir, 'escena-meta.json'))) : {};
const W = META.ancho || 1920, H = META.alto || 1080;
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../../../../fabrica/prueba-motores/hyperframes') }).toString().trim().split('\n').pop();

(async () => {
  const b = await chromium.launch({ executablePath: CHROME, args: ['--force-device-scale-factor=1', '--allow-file-access-from-files'] });
  const page = await b.newPage({ viewport: { width: W, height: H } });
  const avisos = [];   // animaciones cuyo objetivo no existe (GSAP «target not found»): un selector mal escrito no anima nada
  page.on('console', (m) => { if (/not found/i.test(m.text())) avisos.push(m.text()); });
  page.on('pageerror', (e) => avisos.push('error: ' + e.message));
  await page.goto('file://' + path.join(dir, 'index.html'));
  for (let k = 0; k < 150 && !(await page.evaluate(() => !!(window.__timelines && window.__timelines.main))); k++) await page.waitForTimeout(200);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const dur = await page.evaluate(() => window.__timelines.main.duration());
  const meta = fs.existsSync(path.join(dir, 'escena-meta.json')) ? JSON.parse(fs.readFileSync(path.join(dir, 'escena-meta.json'))) : { ini: 0 };

  // ── funciones en la página ──
  await page.evaluate(() => {
    const raiz = document.getElementById('raiz') || document.body;
    const textos = [];
    const tw = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
    const vistos = new Set();
    while (tw.nextNode()) {
      const n = tw.currentNode; if (!n.nodeValue.trim()) continue;
      const e = n.parentElement; if (!e || vistos.has(e) || ['SCRIPT', 'STYLE'].includes(e.tagName)) continue;
      // el elemento «texto» es el bloque más cercano que contiene el texto (sube por <b>, <i>, <span>, <small>)
      let t = e; while (['B', 'I', 'SPAN', 'SMALL', 'EM', 'STRONG'].includes(t.tagName) && t.parentElement) t = t.parentElement;
      if (vistos.has(t)) continue; vistos.add(t); textos.push(t);
    }
    window.__T = textos;
    const cs = (el) => getComputedStyle(el);
    window.__opac = (el) => { let o = 1; for (let x = el; x && x !== document.documentElement; x = x.parentElement) { const s = cs(x); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= parseFloat(s.opacity); } return o; };
    window.__desc = (el) => { const id = el.id ? '#' + el.id : ''; const cl = el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '';
      return `${el.tagName.toLowerCase()}${id}${cl} «${el.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)}»`; };
    const insetRect = (el, r) => { // rectángulo visible de un clip-path inset(...) sobre el border-box
      const m = cs(el).clipPath.match(/^inset\(([^)]*)\)/); if (!m) return null;
      const v = m[1].trim().split(/\s+/).map((s) => s.endsWith('%') ? { p: parseFloat(s) / 100 } : { x: parseFloat(s) || 0 });
      const [tp, rt, bt, lf] = v.length === 1 ? [v[0], v[0], v[0], v[0]] : v.length === 2 ? [v[0], v[1], v[0], v[1]] : v.length === 3 ? [v[0], v[1], v[2], v[1]] : v;
      const px = (x, base) => ('p' in x ? x.p * base : x.x);
      return { x0: r.left + px(lf, r.width), x1: r.right - px(rt, r.width), y0: r.top + px(tp, r.height), y1: r.bottom - px(bt, r.height) };
    };
    // revelado completo: sin clip-path, o con el recorte ya más allá de la caja (revelados con margen para la tinta)
    window.__revelado = (el) => { const r = insetRect(el, el.getBoundingClientRect()); if (!r) return true; const b = el.getBoundingClientRect(); return r.x1 >= b.right + 0.08 * b.width && r.x0 <= b.left + 2; };
    const planoDe = (x) => x.closest ? x.closest('.plano') : null;
    window.__estado = () => {
      const out = [];
      window.__T.forEach((el, i) => {
        const op = window.__opac(el); if (op < 0.25 || !window.__revelado(el)) return;
        const rg = document.createRange(); rg.selectNodeContents(el); const rs = [...rg.getClientRects()].filter((r) => r.width > 1 && r.height > 1);
        if (!rs.length) return;
        const R = { x0: Math.min(...rs.map((r) => r.left)), x1: Math.max(...rs.map((r) => r.right)), y0: Math.min(...rs.map((r) => r.top)), y1: Math.max(...rs.map((r) => r.bottom)) };
        const fs = parseFloat(cs(el).fontSize) || 20; const S = (el.getBoundingClientRect().width / el.offsetWidth) || 1; // escala por transformaciones
        const fx = 0.10 * fs * S, fy = 0.12 * fs * S;   // margen para la tinta que sobresale (cursivas, signos)
        const Rt = { x0: R.x0 - fx, x1: R.x1 + fx, y0: R.y0 - fy, y1: R.y1 + fy };
        const prob = [];
        // fuera de cuadro
        const ix = Math.max(0, Math.min(innerWidth, Rt.x1) - Math.max(0, Rt.x0)), iy = Math.max(0, Math.min(innerHeight, Rt.y1) - Math.max(0, Rt.y0));
        const area = (Rt.x1 - Rt.x0) * (Rt.y1 - Rt.y0); const dentro = area > 0 ? ix * iy / area : 0;
        if (dentro < 0.05) return;   // totalmente fuera del cuadro: no se ve (no es un corte)
        if (dentro < 0.97) prob.push(['fuera_de_cuadro', `${Math.round(100 - 100 * dentro)} % fuera`]);
        // recortado por contenedores (overflow / clip-path), incluido el propio (ya revelado, pero sin margen para la tinta)
        for (let a = el; a && a.id !== 'raiz' && a !== document.body; a = a.parentElement) {
          const s = cs(a); let C = null;
          if (s.clipPath && s.clipPath !== 'none') C = insetRect(a, a.getBoundingClientRect());
          else if (a !== el && (s.overflow !== 'visible' || s.overflowX !== 'visible')) { const q = a.getBoundingClientRect(); C = { x0: q.left, x1: q.right, y0: q.top, y1: q.bottom }; }
          if (C) { const vx = Math.max(0, Math.min(C.x1, Rt.x1) - Math.max(C.x0, Rt.x0)), vy = Math.max(0, Math.min(C.y1, Rt.y1) - Math.max(C.y0, Rt.y0));
            if (vx * vy < 0.05 * area) return; }   // su contenedor lo oculta entero: no se ve (no es un corte)
          if (C && (Rt.x0 < C.x0 - 1 || Rt.x1 > C.x1 + 1 || Rt.y0 < C.y0 - 1 || Rt.y1 > C.y1 + 1)) {
            const lado = [Rt.x0 < C.x0 - 1 && 'izq', Rt.x1 > C.x1 + 1 && 'der', Rt.y0 < C.y0 - 1 && 'arriba', Rt.y1 > C.y1 + 1 && 'abajo'].filter(Boolean).join('+');
            prob.push(['recortado', `por ${a === el ? 'su propio revelado' : window.__desc(a).split(' «')[0]} (${lado})`]); break;
          }
        }
        // líneas
        // líneas = grupos de rectángulos que se solapan en vertical (un número grande y su texto chico son una sola línea)
        const ord = [...rs].sort((p, q) => p.top - q.top); let tops = 0, fin = -1e9;
        for (const r of ord) { if (r.top > fin - 0.3 * r.height) { tops++; fin = r.bottom; } else fin = Math.max(fin, r.bottom); }
        const brs = el.querySelectorAll('br').length;
        const hijosBloque = [...el.children].filter((c) => ['block', 'flex'].includes(cs(c).display)).length;
        if (tops > brs + 1 + hijosBloque) prob.push(['lineas', `${tops} líneas (previstas ${brs + 1 + hijosBloque})`]);
        // fuera de su soporte (papel, placa, tarjeta): el ancestro posicionado con fondo propio más cercano
        for (let a = el.parentElement; a && a.id !== 'raiz'; a = a.parentElement) {
          if (a.classList.contains('plano') || a.classList.contains('camara')) break;
          const s = cs(a); const fondo = (s.backgroundImage && s.backgroundImage !== 'none') || (s.backgroundColor && !/rgba\(.*,\s*0(\.0+)?\)$/.test(s.backgroundColor) && s.backgroundColor !== 'transparent');
          if (fondo) { const q = a.getBoundingClientRect();
            if (R.x0 < q.left - 2 || R.x1 > q.right + 2 || R.y0 < q.top - 2 || R.y1 > q.bottom + 2) prob.push(['fuera_de_soporte', window.__desc(a).split(' «')[0]]);
            break; }
        }
        // tapado: capas opacas encima del texto
        const pts = [[0.5, 0.5], [0.2, 0.3], [0.8, 0.3], [0.2, 0.7], [0.8, 0.7]].map(([u, v]) => [R.x0 + u * (R.x1 - R.x0), R.y0 + v * (R.y1 - R.y0)]);
        let tap = 0, quien = null;
        pts.forEach(([x, y]) => { if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return;
          for (const X of document.elementsFromPoint(x, y)) {
            if (X === el || el.contains(X) || X.contains(el)) break;
            // detrás en el orden de pintado (antes en el documento): no tapa (el texto puede no recibir clics: pointer-events none)
            if (X.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) continue;
            const s = cs(X); if (['screen', 'overlay', 'soft-light', 'lighten', 'multiply'].includes(s.mixBlendMode)) continue;   // luces y tintas (sellos) son capas buscadas
            // fundido entre planos: el plano que entra cubre al que sale; no es un problema de composición
            const pX = planoDe(X), pE = planoDe(el);
            if (pX && pE && pX !== pE && (window.__opac(pX) < 0.98 || window.__opac(pE) < 0.98)) continue;
            if (pX && pE && pX !== pE && X.classList.contains('fondo')) continue;   // otro plano entero lo cubre (cortinilla o deslizamiento)
            if (window.__opac(X) < 0.3) continue;
            if (X.tagName === 'svg') continue;   // la raíz de un SVG de trazos no pinta; sus trazos sí (llegan como path/rect)
            const pinta = X.tagName === 'IMG' || ['path', 'rect', 'circle', 'ellipse', 'line', 'polygon'].includes(X.tagName) || (s.backgroundImage !== 'none') || !/rgba\(.*,\s*0(\.0+)?\)$/.test(s.backgroundColor) && s.backgroundColor !== 'transparent' || [...X.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim());
            if (pinta) { tap++; quien = X; break; }
          } });
        if (tap >= 2) prob.push(['tapado', window.__desc(quien)]);
        out.push({ i, desc: window.__desc(el), R: [R.x0, R.y0, R.x1, R.y1].map(Math.round), Rt: [Rt.x0, Rt.y0, Rt.x1, Rt.y1].map(Math.round), op: +op.toFixed(2), prob });
      });
      return out;
    };
    // quitar/restaurar recortes del texto y de sus contenedores (para la prueba de píxeles)
    window.__sinRecorte = (i, on) => {
      const el = window.__T[i];
      for (let a = el; a && a.id !== 'raiz'; a = a.parentElement) {
        if (on) { a.dataset.cpo = a.style.clipPath; a.dataset.ovo = a.style.overflow; a.style.clipPath = 'none'; if (a !== el && !a.classList.contains('plano')) a.style.overflow = 'visible'; }
        else { a.style.clipPath = a.dataset.cpo || ''; a.style.overflow = a.dataset.ovo || ''; }
      }
    };
    // ocultar SOLO la tinta del texto (no su papel, fondo ni sombra de caja): así la prueba no confunde la forma de una etiqueta con texto
    window.__ocultar = (i, on) => { const el = window.__T[i];
      el.style.setProperty('-webkit-text-fill-color', on ? 'transparent' : ''); el.style.textShadow = on ? 'none' : '';
      el.querySelectorAll('*').forEach((c) => { c.style.textShadow = on ? 'none' : ''; }); };
  });

  const seek = (t) => page.evaluate((t) => { window.__timelines.main.seek(t, false); }, t);
  const reg = new Map();  // clave elemento+tipo → {desc, tipo, det, tiempos[]}
  const prevR = new Map(); // posición anterior de cada texto: lo que se desplaza (paneo, salida) no se juzga como corte fijo
  const DEPENDE_DEL_MOVIMIENTO = ['fuera_de_cuadro', 'recortado', 'fuera_de_soporte'];
  const pix = new Map();  // elemento → resultado de la prueba de píxeles (una vez, en su primer momento pleno)
  const n = Math.floor(dur / PASO);
  for (let k = 0; k <= n; k++) {
    const t = +(k * PASO).toFixed(3); await seek(t);
    const est = await page.evaluate(() => window.__estado());
    for (const e of est) {
      const pr = prevR.get(e.i); prevR.set(e.i, e.R);
      const seMueve = pr && e.R.some((v, j) => Math.abs(v - pr[j]) > 3);
      for (const [tipo, det] of e.prob) {
        if (seMueve && DEPENDE_DEL_MOVIMIENTO.includes(tipo) && !det.startsWith('por su propio')) continue;
        const key = e.i + '|' + tipo; if (!reg.has(key)) reg.set(key, { desc: e.desc, tipo, det, tiempos: [], R: e.Rt }); reg.get(key).tiempos.push(t);
      }
      // prueba de píxeles: la primera vez que el texto está pleno (opacidad ≥ 0,9) y dentro del cuadro
      if (!pix.has(e.i) && e.op >= 0.9) {
        const [x0, y0, x1, y1] = e.Rt.map((v, j) => Math.max(0, Math.min(j % 2 ? H : W, v)));
        if (x1 - x0 < 4 || y1 - y0 < 4) continue;
        const pad = 24, clip = { x: Math.max(0, x0 - pad), y: Math.max(0, y0 - pad), width: Math.min(W, x1 + pad) - Math.max(0, x0 - pad), height: Math.min(H, y1 + pad) - Math.max(0, y0 - pad) };
        const A = await page.screenshot({ clip, type: 'png' });
        await page.evaluate((i) => window.__sinRecorte(i, true), e.i); const Bsr = await page.screenshot({ clip, type: 'png' });
        await page.evaluate((i) => window.__ocultar(i, true), e.i); const B0 = await page.screenshot({ clip, type: 'png' }); await page.evaluate((i) => window.__ocultar(i, false), e.i);
        await page.evaluate((i) => window.__sinRecorte(i, false), e.i);
        await page.evaluate((i) => window.__ocultar(i, true), e.i); const C = await page.screenshot({ clip, type: 'png' }); await page.evaluate((i) => window.__ocultar(i, false), e.i);
        const r = await page.evaluate(async ([a, bb, c, b0]) => {
          const load = (s) => new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.src = 'data:image/png;base64,' + s; });
          const [ia, ib, ic, i0] = await Promise.all([load(a), load(bb), load(c), load(b0)]);
          const cv = document.createElement('canvas'); cv.width = ia.width; cv.height = ia.height; const g = cv.getContext('2d');
          const px = (im) => { g.clearRect(0, 0, cv.width, cv.height); g.drawImage(im, 0, 0); return g.getImageData(0, 0, cv.width, cv.height).data; };
          const pa = px(ia), pb = px(ib), pc = px(ic), p0 = px(i0); let tinta = 0, cortada = 0, contraste = 0, N = pa.length / 4;
          for (let k = 0; k < pa.length; k += 4) {
            const L = (p) => 0.2126 * p[k] + 0.7152 * p[k + 1] + 0.0722 * p[k + 2];
            const dAC = Math.abs(L(pa) - L(pc)), dB0 = Math.abs(L(pb) - L(p0));
            if (dAC > 30) { tinta++; contraste += dAC; }
            if (dB0 > 40 && dAC < 15) cortada++;   // hay tinta del texto sin recortes, pero no con ellos: se cortaba
          }
          return { tinta: tinta / N, contraste: tinta ? contraste / tinta : 0, cortada: cortada / N };
        }, [A.toString('base64'), Bsr.toString('base64'), C.toString('base64'), B0.toString('base64')]);
        pix.set(e.i, { t, desc: e.desc, ...r, R: e.Rt });
        if (r.cortada > 0.003) { const key = e.i + '|tinta_cortada'; reg.set(key, { desc: e.desc, tipo: 'tinta_cortada', det: `${(100 * r.cortada).toFixed(1)} % de la zona tiene tinta que solo aparece sin recortes`, tiempos: [t], R: e.Rt }); }
        if (r.tinta < 0.01 || r.contraste < 28) { const key = e.i + '|poco_legible'; reg.set(key, { desc: e.desc, tipo: 'poco_legible', det: `tinta ${(100 * r.tinta).toFixed(1)} %, contraste ${r.contraste.toFixed(0)}`, tiempos: [t], R: e.Rt }); }
      }
    }
  }
  // tiempos → intervalos (huecos ≤ 1,5 pasos se unen); los problemas que duran < 0,3 s se descartan salvo los de píxeles
  const problemas = [];
  for (const p of reg.values()) {
    const iv = []; for (const t of p.tiempos) { const u = iv[iv.length - 1]; if (u && t - u[1] <= PASO * 1.5) u[1] = t; else iv.push([t, t]); }
    const largos = ['tinta_cortada', 'poco_legible'].includes(p.tipo) ? iv : iv.filter(([a, z]) => z - a >= 0.3 - 1e-6);
    if (!largos.length) continue;
    problemas.push({ tipo: p.tipo, texto: p.desc, detalle: p.det, intervalos: largos.map(([a, z]) => [a, z, +(a + meta.ini).toFixed(2)]), R: p.R });
  }
  problemas.sort((a, b) => a.intervalos[0][0] - b.intervalos[0][0]);
  // capturas marcadas (una por problema, en el centro de su primer intervalo)
  if (CAP) { fs.mkdirSync(CAP, { recursive: true });
    for (const [k, p] of problemas.entries()) {
      const [a, z] = p.intervalos[0]; await seek((a + z) / 2);
      await page.evaluate((R) => { const d = document.createElement('div'); d.id = '__marca'; Object.assign(d.style, { position: 'fixed', left: R[0] + 'px', top: R[1] + 'px', width: (R[2] - R[0]) + 'px', height: (R[3] - R[1]) + 'px', outline: '4px solid #ff2a2a', zIndex: 99999, pointerEvents: 'none' }); document.body.appendChild(d); }, p.R);
      const f = path.join(CAP, `${String(k).padStart(2, '0')}-${p.tipo}-${((a + z) / 2).toFixed(1)}s.jpg`); await page.screenshot({ path: f, type: 'jpeg', quality: 70 }); p.captura = f;
      await page.evaluate(() => document.getElementById('__marca').remove());
    } }
  if (sourceHash() !== inputHash) throw new Error('escena_modificada_durante_qa');
  fs.writeFileSync(SAL, JSON.stringify({ source_hash: inputHash, coverage: { start: 0, end: dur, sample_times: Array.from({length: n+1}, (_, k) => +(k*PASO).toFixed(3)) }, escena: path.basename(dir), dur, paso: PASO, textos_revisados: pix.size, avisos_gsap: avisos.length, problemas }, null, 1));
  console.log(`${path.basename(dir)}: ${pix.size} textos revisados · ${problemas.length} problemas · ${avisos.length} animaciones sin objetivo → ${SAL}`);
  for (const p of problemas) console.log(`  ${p.intervalos[0][0].toFixed(1)}s (ep. ${p.intervalos[0][2]}s) ${p.tipo}: ${p.texto} — ${p.detalle}`);
  await b.close();
})();
