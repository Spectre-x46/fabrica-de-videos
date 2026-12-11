// Revisión de la INTENCIÓN de los movimientos de cámara en una escena armada (render/Sxx/index.html).
// Lista cada movimiento de cada .camara (paneo, acercamiento, salto) con la frase de la voz y marca tres patrones que en el
// ep. 001 se vieron como fallas o como «recorrer una misma ilustración con la cámara»:
//   recorrido      ≥ 3 movimientos con propósito sobre la MISMA imagen de fondo en ≤ 12 s: la cámara cuenta hechos distintos
//                  paseando por un solo dibujo (CuriosaMente cambia de composición: otra ilustración, un esquema, un personaje)
//   ida_y_vuelta   dos movimientos seguidos en sentidos opuestos (en x, y o escala) con ≤ 5 s entre ellos
//   salto          un cambio instantáneo de encuadre sobre un plano que ya se estaba viendo (no es un corte a otra imagen)
// Las derivas lentas (vida, < 6 % de escala y < 60 px) no cuentan como movimiento. No juzga: entrega la lista para decidir
// si cada movimiento tiene intención o si falta un cambio de composición.
//
// Uso: node revisar_camara.cjs <dir de la escena armada> [--palabras voz.palabras.json] [--salida informe.json]
const path = require('path'), fs = require('fs'), { execSync } = require('child_process');
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));
const args = process.argv.slice(2), dir = path.resolve(args[0]);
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
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../../../../fabrica/prueba-motores/hyperframes') }).toString().trim().split('\n').pop();
const meta = fs.existsSync(path.join(dir, 'escena-meta.json')) ? JSON.parse(fs.readFileSync(path.join(dir, 'escena-meta.json'))) : { ini: 0 };
const PAL = opt('--palabras', null) ? JSON.parse(fs.readFileSync(opt('--palabras'))) : [];
const dice = (a, b) => PAL.filter((w) => w.ini - meta.ini >= a - 0.2 && w.ini - meta.ini < b + 0.3).map((w) => w.p).join(' ');

(async () => {
  const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files'] });
  const page = await b.newPage({ viewport: { width: meta.ancho || 1920, height: meta.alto || 1080 } });
  await page.goto('file://' + path.join(dir, 'index.html'));
  for (let k = 0; k < 150 && !(await page.evaluate(() => !!(window.__timelines && window.__timelines.main))); k++) await page.waitForTimeout(200);
  const dur = await page.evaluate(() => window.__timelines.main.duration());
  const movs = await page.evaluate(() => {
    const tl = window.__timelines.main, out = [];
    const cams = [...document.querySelectorAll('.camara')];
    const estado = (c) => ({ x: +gsap.getProperty(c, 'x'), y: +gsap.getProperty(c, 'y'), s: +gsap.getProperty(c, 'scale') });
    const opac = (el) => { let o = 1; for (let x = el; x && x !== document.documentElement; x = x.parentElement) o *= parseFloat(getComputedStyle(x).opacity); return o; };
    for (const tw of tl.getChildren(true, true, false)) {
      const tg = tw.targets().filter((t) => cams.includes(t)); if (!tg.length) continue;
      const c = tg[0], plano = c.closest('.plano'), fondo = c.querySelector('img.fondo, .fondo');
      const t0 = tw.startTime(), d = tw.duration();
      tl.seek(Math.max(0, t0 - 0.02), false); const A = estado(c); const visAntes = opac(plano);
      tl.seek(t0 + d + 0.001, false); const B = estado(c); const visDesp = opac(plano);
      // elementos del plano visibles al terminar el movimiento (para distinguir acumulación de recorrido)
      const vis = plano ? [...plano.querySelectorAll('.camara *')].filter((e) => e.children.length === 0 || e.classList.length).filter((e) => opac(e) > 0.6).map((e) => e.id || e.className + '@' + [...e.parentNode.children].indexOf(e)) : [];
      out.push({ plano: plano ? plano.id : '?', fondo: fondo ? (fondo.getAttribute('src') || fondo.className) : '', t0: +t0.toFixed(2), d: +d.toFixed(2), A, B, visAntes: +visAntes.toFixed(2), visDesp: +visDesp.toFixed(2), vis });
    }
    return out.sort((p, q) => p.t0 - q.t0);
  });
  await b.close();
  // clasificar
  const sig = (m) => { const ds = Math.abs(m.B.s - m.A.s) / Math.max(m.A.s, 0.01), dx = m.B.x - m.A.x, dy = m.B.y - m.A.y; return { ds, dx, dy, mag: ds > 0.06 || Math.hypot(dx, dy) > 60 }; };
  const res = [], marcas = [];
  for (const m of movs) { const s = sig(m); m.ds = +s.ds.toFixed(2); m.dx = Math.round(s.dx); m.dy = Math.round(s.dy); m.proposito = s.mag;
    m.tipo = m.d < 0.05 ? 'salto' : (s.mag ? 'movimiento' : 'deriva'); m.dice = dice(m.t0, m.t0 + Math.max(m.d, 0.6)); res.push(m); }
  // saltos sobre un plano que ya se veía (y no es la entrada del plano)
  for (const m of res) if (m.tipo === 'salto' && m.visAntes > 0.5 && m.proposito) marcas.push({ tipo: 'salto', t: m.t0, plano: m.plano, detalle: `cambio instantáneo de encuadre (escala ×${(m.B.s / m.A.s).toFixed(2)}, ${m.dx}/${m.dy} px) con el plano visible`, dice: m.dice });
  // recorridos e idas y vueltas sobre la misma imagen
  const porFondo = {};
  for (const m of res) if (m.tipo === 'movimiento' && (m.visAntes > 0.5 || m.visDesp > 0.5)) (porFondo[m.plano + '|' + m.fondo] = porFondo[m.plano + '|' + m.fondo] || []).push(m);
  for (const [k, L] of Object.entries(porFondo)) {
    for (let i = 0; i < L.length; i++) { const j = L.findIndex((x, n) => n >= i + 2 && x.t0 - L[i].t0 <= 12);
      if (j >= 0) {
        // si entre el primer y el último movimiento aparecen ≥ 2 elementos nuevos en el plano, la cámara acompaña una
        // ACUMULACIÓN (fichas que se clavan, objetos que llegan): no es recorrer una misma ilustración
        const nuevos = L[j].vis.filter((v) => !L[i].vis.includes(v)).length;
        if (nuevos >= 2) { i = j; continue; }
        marcas.push({ tipo: 'recorrido', t: L[i].t0, plano: L[i].plano, detalle: `${j - i + 1} movimientos sobre la misma imagen (${k.split('|')[1]}) en ${(L[j].t0 + L[j].d - L[i].t0).toFixed(1)} s`, dice: dice(L[i].t0, L[j].t0 + L[j].d) }); i = j; } }
    for (let i = 1; i < L.length; i++) { const p = L[i - 1], q = L[i]; if (q.t0 - (p.t0 + p.d) > 5) continue;
      if (q.vis.filter((v) => !p.vis.includes(v)).length >= 1) continue;   // vuelve para mostrar algo nuevo: tiene motivo
      const opuesto = (u, v) => Math.abs(u) > 40 && Math.abs(v) > 40 && Math.sign(u) !== Math.sign(v);
      if (opuesto(p.dx, q.dx) || opuesto(p.dy, q.dy) || (p.ds > 0.06 && q.ds > 0.06 && Math.sign(p.B.s - p.A.s) !== Math.sign(q.B.s - q.A.s)))
        marcas.push({ tipo: 'ida_y_vuelta', t: p.t0, plano: p.plano, detalle: `${p.t0}s → ${q.t0}s: sentidos opuestos`, dice: dice(p.t0, q.t0 + q.d) }); }
  }
  marcas.sort((a, b) => a.t - b.t);
  const sal = opt('--salida', path.join(dir, 'camara.json'));
  if (sourceHash() !== inputHash) throw new Error('escena_modificada_durante_qa');
  fs.writeFileSync(sal, JSON.stringify({ source_hash: inputHash, coverage: { start: 0, end: dur, sample_times: [] }, escena: path.basename(dir), movimientos: res, marcas }, null, 1));
  const n = (t) => res.filter((m) => m.tipo === t).length;
  console.log(`${path.basename(dir)}: ${n('movimiento')} movimientos, ${n('deriva')} derivas, ${n('salto')} saltos/encuadres · ${marcas.length} marcas`);
  for (const m of marcas) console.log(`  ${m.t.toFixed(1)}s (ep. ${(m.t + meta.ini).toFixed(1)}s) ${m.tipo} [${m.plano}] ${m.detalle} — «${m.dice.slice(0, 110)}»`);
})();
