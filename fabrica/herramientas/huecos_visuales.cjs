// Tramos en que la voz habla y en pantalla solo se mueve la cámara (o solo hay cortes de imagen): «pura escena con zoom».
// Uso: node fabrica/herramientas/huecos_visuales.cjs <produccion/> <palabras.json> [--min 5] [--cambios 3] [--salida huecos.json]
// Lee la línea de tiempo GSAP de cada render/Sxx/index.html (armar_escena.py) y clasifica cada animación:
//   camara  → .camara, .plano (opacidad), .velo, .niebla, .grano, .vineta, .fondo (temblor, desenfoque)
//   evento  → cualquier otro elemento: textos, gráficos, partículas, barras, átomos…
//   subtitulo → .subs y sus grupos/palabras: no cuentan como gráfico (la guía de reels pide un gráfico por idea aparte de los subtítulos)
// Informa los tramos ≥ --min s sin ningún evento, con lo que dice la voz y cuántos cortes de plano hubo. No decide:
// una quietud en una pregunta o un remate puede ser buena (revision-audiovisual §5c); un mecanismo o una cifra, no.
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));
const path = require('path'), fs = require('fs'), { execSync } = require('child_process');
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../prueba-motores/hyperframes') }).toString().trim().split('\n').pop();

(async () => {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
  const [prod, palabrasRuta] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
  const MIN = +opt('--min', 5);
  const T = JSON.parse(fs.readFileSync(path.join(prod, 'tiempos.json')));
  const W = JSON.parse(fs.readFileSync(palabrasRuta));
  const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files'] });
  const informe = [], sinCambio = [];
  for (const [sid, [ini, fin]] of Object.entries(T.escenas).sort()) {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    await p.goto('file://' + path.resolve(prod, 'render', sid, 'index.html'));
    const r = await p.evaluate(() => {
      const tl = window.__timelines.main, CAM = '.camara, .plano, .velo, .niebla, .grano, .vineta, .fondo, #raiz';
      const out = [];
      tl.getChildren(true, true, false).forEach((tw) => {
        const els = (tw.targets() || []).filter((e) => e instanceof Element);
        if (!els.length) return;
        const t0 = tw.startTime(), d = tw.duration();
        const cam = els.every((e) => e.matches(CAM));
        const corte = cam && els.some((e) => e.matches('.plano')) && 'opacity' in (tw.vars || {});
        const sub = els.every((e) => e.closest('.subs'));
        out.push({ t0, t1: t0 + d, tipo: sub ? 'subtitulo' : corte ? 'corte' : cam ? 'camara' : 'evento' });
      });
      return { dur: tl.duration(), anim: out };
    });
    await p.close();
    const ev = r.anim.filter((a) => a.tipo === 'evento' && a.t0 > 0.05).map((a) => a.t0).sort((x, y) => x - y);
    const marcas = [0, ...ev, fin - ini];
    for (let k = 0; k < marcas.length - 1; k++) {
      const a = marcas[k], z = marcas[k + 1];
      if (z - a < MIN) continue;
      const voz = W.filter((w) => w.ini >= ini + a && w.ini < ini + z).map((w) => w.p).join(' ');
      if (!voz) continue;
      const cortes = r.anim.filter((x) => x.tipo === 'corte' && x.t0 > a && x.t0 < z).length;
      informe.push({ escena: sid, ini: +(ini + a).toFixed(2), fin: +(ini + z).toFixed(2), segundos: +(z - a).toFixed(1), cortes, voz });
    }
    // --cambios S: tramos de ≥ S s sin NINGÚN cambio visual que empiece (evento, corte ni movimiento de cámara): la guía pide uno cada 2-3 s
    const S = opt('--cambios', null);
    if (S) { const cm = [0, ...r.anim.filter((a) => a.tipo !== 'subtitulo' && a.t0 > 0.05 && !(a.tipo === 'camara' && a.t1 - a.t0 < 0.02)).map((a) => a.t0).sort((x, y) => x - y), fin - ini];
      for (let k = 0; k < cm.length - 1; k++) if (cm[k + 1] - cm[k] >= +S) sinCambio.push({ escena: sid, ini: +(ini + cm[k]).toFixed(2), fin: +(ini + cm[k + 1]).toFixed(2), segundos: +(cm[k + 1] - cm[k]).toFixed(1) }); }
  }
  await b.close();
  const salida = opt('--salida', null);
  if (salida) fs.writeFileSync(salida, JSON.stringify({ min: MIN, huecos: informe, sin_cambio: sinCambio }, null, 1) + '\n');
  const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  console.log(`${informe.length} tramos de ≥ ${MIN} s con voz y sin ningún evento visual (solo cámara o cortes)`);
  for (const h of informe) console.log(`${mmss(h.ini)}-${mmss(h.fin)} (${h.segundos} s, ${h.cortes} cortes) «${h.voz.slice(0, 150)}»`);
  if (opt('--cambios', null)) { console.log(`${sinCambio.length} tramos de ≥ ${opt('--cambios')} s sin ningún cambio visual (ni evento, ni corte, ni cámara)`);
    for (const h of sinCambio) console.log(`${h.ini.toFixed(1)}-${h.fin.toFixed(1)} s (${h.segundos} s)`); }
})().catch((e) => { console.error(JSON.stringify({ ok: false, error: String(e).slice(0, 300) })); process.exit(1); });
