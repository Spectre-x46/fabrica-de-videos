// Revisión de los textos y cajas de un vertical o escena, recorriendo la línea de tiempo cada 0,1 s (no fotogramas sueltos).
// Uso: node fabrica/herramientas/revisar_textos.cjs <carpeta con render/Xn/index.html> <Xn> [--max 6] [--min 1.2]
// Revisa cada elemento con id que no sea plano ni cámara (textos a mano, cifras, marcadores, sellos, cajas, banner):
//   salta     → visible menos de --min s (se lee como un parpadeo)
//   pegado    → visible más de --max s seguidos y atraviesa cambios de plano; el banner (#ban), más de --banner s (8)
//   con --palabras Vn/voz.palabras.json, además la SINCRONÍA imagen-voz (Felipe, 06-11-2026: «no son los mismos cortes»):
//   destiempo     → un cambio de plano cae a mitad de frase (a más de 0,5 s del comienzo de una frase o cláusula)
//   frase_quieta  → una oración de 2 s o más empieza sin que cambie nada en pantalla (ni plano ni texto) en ±0,5 s
//   --texto <guion-locucion.md> agrega las comas del guion que Whisper no transcribió
//   choca     → dos textos visibles a la vez cuyas cajas se tocan
//   fuera     → (--horizontal: largo 16:9, márgenes de 40/30 px) se sale de la zona segura del vertical (y 150-1500 px; a la derecha, 930 px bajo los 700 px, donde van los botones de la red)
// Nació del ep. 004 (06-11-2026): una caja quedó 18 s fija sobre tres escenas y textos de 0,4 s; Felipe lo vio antes que la revisión.
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));
const path = require('path'), { execSync } = require('child_process');
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../prueba-motores/hyperframes') }).toString().trim().split('\n').pop();
(async () => {
  const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
  const [dir, sid] = a.filter((x, i) => !x.startsWith('--') && !(i > 0 && a[i - 1].startsWith('--')));
  const MAX = +opt('--max', 6), MIN = +opt('--min', 1.2), BANNER = +opt('--banner', 8), FIJO = (opt('--fijo', '') || '').split(',');
  const PAL = opt('--palabras', null) ? JSON.parse(require('fs').readFileSync(opt('--palabras'))) : null;
  // --texto guion-locucion.md: las comas y puntos del GUION (Whisper a veces no las pone); se alinean palabra por palabra
  if (PAL && opt('--texto', null)) {
    const norm = (w) => w.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9ñ]/g, '');
    const toks = require('fs').readFileSync(opt('--texto'), 'utf8').split('\n').filter((l) => l.startsWith('{'))
      .map((l) => l.replace(/^\{[^}]*\}\s*/, '').replace(/\([^)]*\)/g, '')).join(' ').split(/\s+/).filter(Boolean);
    let j = 0;
    for (const w of PAL) { const n = norm(w.p); if (!n) continue;
      for (let k = j; k < Math.min(toks.length, j + 8); k++) if (norm(toks[k]) === n) { const pun = toks[k].match(/[,;:.?!…]+$/); if (pun && !/[,;:.?!…]$/.test(w.p)) w.p += pun[0][0]; j = k + 1; break; } }
  }
  const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files'] });
  const HZ = a.includes('--horizontal');   // largo 16:9: 1920×1080 y su zona segura (margen de 40 px a los lados y 30 arriba y abajo)
  const p = await b.newPage({ viewport: HZ ? { width: 1920, height: 1080 } : { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(dir, 'render', sid, 'index.html'));
  await p.waitForTimeout(1500);
  const r = await p.evaluate(({ MIN, MAX, FIJO, BANNER, PAL, HZ }) => {
    const tl = window.__timelines.main, dur = tl.duration(), raiz = document.getElementById('raiz') || document.body;
    const els = [...raiz.querySelectorAll('[id]')].filter((e) => !e.matches('.plano, .camara, .fondo, #raiz') && !e.closest('.camara') && !e.closest('.subs') && e.parentElement && !e.parentElement.closest('[id]:not(#raiz)'));
    const planos = [...raiz.querySelectorAll('.plano')];
    const vis = (e) => { let n = e, o = 1; while (n && n !== raiz) { const cs = getComputedStyle(n); o *= +cs.opacity; if (cs.display === 'none' || cs.visibility === 'hidden') return 0; n = n.parentElement; } return o; };
    const est = {}, cortes = []; let planoPrev = null;
    for (let t = 0; t <= dur + 1e-6; t += 0.1) {
      tl.seek(t, false);
      const pv = planos.filter((pl) => +getComputedStyle(pl).opacity > 0.5).map((pl) => pl.id).join('+');
      if (planoPrev !== null && pv !== planoPrev) cortes.push(+t.toFixed(1)); planoPrev = pv;
      const vistos = [];
      for (const e of els) { const v = vis(e) > 0.35; const s = est[e.id] || (est[e.id] = { tramos: [], ab: null, choques: new Set(), fuera: false });
        if (v && s.ab === null) s.ab = t; if (!v && s.ab !== null) { s.tramos.push([s.ab, t]); s.ab = null; }
        if (v) { const bb = e.getBoundingClientRect(); vistos.push([e.id, bb]);
          if (bb.width > 4 && (HZ ? (bb.left < 40 || bb.right > 1880 || bb.top < 30 || bb.bottom > 1050) : (bb.left < 60 || (bb.right > 940 && bb.bottom > 700) || bb.right > 1060 || bb.top < 140 || bb.bottom > 1510))) s.fuera = true; } }
      for (let i = 0; i < vistos.length; i++) for (let j = i + 1; j < vistos.length; j++) { const [ia, A] = vistos[i], [ib, B] = vistos[j];
        if (document.getElementById(ia).classList.contains('tach') || document.getElementById(ib).classList.contains('tach')) continue;  // el tachón cruza su texto a propósito
        if (A.width > 4 && B.width > 4 && A.left < B.right && B.left < A.right && A.top < B.bottom && B.top < A.bottom) est[ia].choques.add(ib); }
    }
    const out = [];
    for (const [id, s] of Object.entries(est)) { if (s.ab !== null) s.tramos.push([s.ab, dur]);
      for (const [x, y] of s.tramos) { const d = y - x, cruza = cortes.filter((c) => c > x + 0.3 && c < y - 0.3).length;
        const tachon = document.getElementById(id) && document.getElementById(id).classList.contains('tach');
        if (d < MIN - 0.05 && !(x < 0.05) && !(y > dur - 0.8) && !tachon) out.push({ id, tipo: 'salta', ini: +x.toFixed(1), fin: +y.toFixed(1), s: +d.toFixed(1) });
        if (id === 'ban' ? d > BANNER : d > MAX && cruza >= 1 && !FIJO.includes(id)) out.push({ id, tipo: 'pegado', ini: +x.toFixed(1), fin: +y.toFixed(1), s: +d.toFixed(1), cortes: cruza }); }
      if (s.choques.size) out.push({ id, tipo: 'choca', con: [...s.choques] });
      if (s.fuera) out.push({ id, tipo: 'fuera' }); }
    if (PAL) {
      const clausulas = [0], oraciones = [];
      let ini = PAL[0].ini;
      PAL.forEach((w, i) => { const sig = PAL[i + 1];
        if (sig && (/[,;:]$/.test(w.p) || sig.ini - w.fin > 0.25)) clausulas.push(sig.ini);
        if (/[.?!…]$/.test(w.p) || !sig) { oraciones.push([ini, w.fin]); if (sig) { ini = sig.ini; clausulas.push(sig.ini); } } });
      const aparece = Object.values(est).flatMap((s) => s.tramos.map(([x]) => x));
      for (const c of cortes) { const d = Math.min(...clausulas.map((k) => Math.abs(k - c)));
        if (d > 0.5 && c < (PAL[PAL.length - 1].fin + 0.1)) out.push({ id: 'plano', tipo: 'destiempo', t: c, lejos: +d.toFixed(1) }); }
      for (const [x, y] of oraciones) { if (y - x < 2) continue;
        if (![...cortes, ...aparece].some((c) => c >= x - 0.5 && c <= x + 0.5)) out.push({ id: 'voz', tipo: 'frase_quieta', t: +x.toFixed(1) }); }
    }
    return { dur, cortes: cortes.length, revisados: els.length, problemas: out };
  }, { MIN, MAX, FIJO, BANNER, PAL, HZ });
  await b.close();
  console.log(`${sid}: ${r.revisados} elementos, ${r.cortes} cambios de plano, ${r.problemas.length} problemas`);
  for (const x of r.problemas) console.log('  ' + JSON.stringify(x));
  process.exit(r.problemas.length ? 3 : 0);
})().catch((e) => { console.error(String(e).slice(0, 300)); process.exit(1); });
