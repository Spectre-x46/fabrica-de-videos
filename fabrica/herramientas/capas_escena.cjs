// Separa una escena renderizable (render/Sxx de armar_escena.py) en capas para editarla en una línea de tiempo.
// Uso: node fabrica/herramientas/capas_escena.cjs <produccion/render/Sxx> <produccion/edicion/capas/Sxx> [--fps 30]
// Salida en <destino>:
//   planos.mp4   las imágenes con su cámara y la atmósfera (niebla, grano, viñeta, velo), sin textos ni gráficos
//   <id>-<k>.mov cada texto o grupo de gráficos solo, con fondo transparente (PNG en MOV), durante su intervalo k
//   capas.json   inventario: planos (imagen, intervalo), textos y gráficos (nombre, intervalo, archivo)
// Usa el Chrome de HyperFrames y la misma línea de tiempo GSAP (window.__timelines.main), sin red ni aleatoriedad.
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));
const path = require('path'), fs = require('fs'), { execSync, spawn } = require('child_process');
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../prueba-motores/hyperframes') }).toString().trim().split('\n').pop();

const TEXTO = '.preg, .mano, .marcador, .rotulo, .tag, .busca, .pantalla, .subs';
const ATMOS = '.fondo, .niebla, .vineta, .grano, .velo';

function ffmpeg(args) {
  const p = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', ...args], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fin = new Promise((ok, mal) => p.on('close', (c) => (c === 0 ? ok() : mal(new Error('ffmpeg ' + c)))));
  return { escribir: (buf) => new Promise((ok) => (p.stdin.write(buf) ? ok() : p.stdin.once('drain', ok))), cerrar: () => { p.stdin.end(); return fin; } };
}

let FPS = 30;
(async () => {
  const [origen, destino] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
  const i = process.argv.indexOf('--fps'); if (i > 0) FPS = +process.argv[i + 1];
  const meta = JSON.parse(fs.readFileSync(path.join(origen, 'escena-meta.json')));
  fs.mkdirSync(destino, { recursive: true });
  const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files', '--force-device-scale-factor=1'] });
  const p = await b.newPage({ viewport: { width: meta.ancho, height: meta.alto } });
  await p.goto('file://' + path.resolve(origen, 'index.html'));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.addStyleTag({ content: 'html,body,#raiz{background:transparent!important} #capa-estilo{}' });

  // Inventario: planos, textos (el elemento de texto más externo) y gráficos agrupados por clase y plano.
  const inv = await p.evaluate(({ TEXTO, ATMOS }) => {
    const raiz = document.getElementById('raiz'); let n = 0;
    const marca = (el, id) => { el.dataset.capa = id; return id; };
    const planos = [...raiz.querySelectorAll('.plano')].map((el) => ({ id: marca(el, el.id || 'plano' + n++), img: (el.querySelector('img.fondo') || {}).getAttribute?.('src') || '' }));
    const textos = [...raiz.querySelectorAll(TEXTO)].filter((el) => !el.parentElement.closest(TEXTO))
      .map((el) => ({ id: marca(el, el.id || 'texto' + n++), nombre: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 60) }));
    const grupos = {};
    [...raiz.querySelectorAll('*')].forEach((el) => {
      if (el.closest(TEXTO) || el.matches(ATMOS + ', .plano, .camara') || el.parentElement.closest('[data-capa^="g:"]')) return;
      if (el.querySelector('.plano, .camara, ' + TEXTO)) return;
      const clase = (el.getAttribute('class') || el.tagName.toLowerCase()).split(' ')[0];
      const plano = el.closest('.plano'); const g = clase + (plano ? '@' + plano.id : '');
      (grupos[g] = grupos[g] || []).push(el); el.dataset.capa = 'g:' + g;
    });
    const graficos = Object.entries(grupos).map(([g, els]) => ({ id: 'g:' + g, nombre: g.replace('@p-', ' en ') + (els.length > 1 ? ` (${els.length})` : '') }));
    return { planos, textos, graficos };
  }, { TEXTO, ATMOS });

  // Visibilidad en el tiempo: opacidad efectiva (producto hasta #raiz) de cada elemento o grupo.
  const pasos = Math.round(meta.dur * 15);
  const vis = await p.evaluate(({ pasos, dur }) => {
    const tl = window.__timelines.main; const raiz = document.getElementById('raiz');
    const ops = (el) => { let o = 1; for (let e = el; e && e !== raiz.parentElement; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
    const ids = [...new Set([...raiz.querySelectorAll('[data-capa]')].map((e) => e.dataset.capa))];
    const out = Object.fromEntries(ids.map((id) => [id, []]));
    for (let k = 0; k <= pasos; k++) {
      tl.seek((k / pasos) * dur, false);
      ids.forEach((id) => { out[id].push(Math.max(...[...raiz.querySelectorAll(`[data-capa="${CSS.escape(id)}"]`)].map(ops))); });
    }
    return out;
  }, { pasos, dur: meta.dur });
  const intervalos = (serie) => {
    const r = []; let ini = null;
    serie.forEach((o, k) => { const t = (k / pasos) * meta.dur; if (o > 0.02 && ini === null) ini = t; if (o <= 0.02 && ini !== null) { r.push([ini, t]); ini = null; } });
    if (ini !== null) r.push([ini, meta.dur]);
    return r.reduce((a, x) => (a.length && x[0] - a[a.length - 1][1] < 0.2 ? (a[a.length - 1][1] = x[1], a) : [...a, x]), [])
      .map(([a, z]) => [Math.max(0, a - 1 / 15), Math.min(meta.dur, z + 1 / 15)].map((v) => Math.round(v * 1000) / 1000));
  };
  const estilo = async (css) => p.evaluate((css) => { let s = document.getElementById('capa-css'); if (!s) { s = document.createElement('style'); s.id = 'capa-css'; document.head.appendChild(s); } s.textContent = css; }, css);
  const cdp = await p.context().newCDPSession(p);
  await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  const cuadros = async (t0, t1, enc) => {
    for (let f = Math.round(t0 * FPS); f < Math.round(t1 * FPS); f++) {
      await p.evaluate((t) => { window.__timelines.main.seek(t, false); }, f / FPS);
      const r = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
      await enc.escribir(Buffer.from(r.data, 'base64'));
    }
  };
  // 1) Planos: copia de la escena con textos y gráficos ocultos, renderizada por HyperFrames (rápido y opaco).
  const clases = [...new Set(inv.graficos.map((g) => g.id.slice(2).split('@')[0]))].map((c) => (['svg', 'div', 'span', 'img'].includes(c) ? c : '.' + c));
  const ocultar = [...TEXTO.split(', '), ...clases];
  const dirPlanos = path.join(destino, '_planos');
  fs.rmSync(dirPlanos, { recursive: true, force: true }); fs.mkdirSync(dirPlanos);
  for (const f of fs.readdirSync(origen)) if (f !== 'index.html') fs.symlinkSync(path.resolve(origen, f), path.join(dirPlanos, f));
  const html = fs.readFileSync(path.join(origen, 'index.html'), 'utf8');
  fs.writeFileSync(path.join(dirPlanos, 'index.html'), html.replace('</head>', `<style>#raiz :is(${ocultar.join(', ')}) { visibility: hidden !important }</style></head>`));
  const env = { ...process.env, DRI_PRIME: '1' }; delete env.GEMINI_API_KEY;
  execSync(`npx --no-install hyperframes render ${JSON.stringify(path.resolve(dirPlanos))} -o ${JSON.stringify(path.resolve(destino, 'planos.mp4'))} --crf 18`,
    { cwd: path.join(__dirname, '../prueba-motores/hyperframes'), env, stdio: ['ignore', 'ignore', 'inherit'] });
  fs.rmSync(dirPlanos, { recursive: true, force: true });
  let enc;
  // 2) Cada texto o grupo de gráficos, solo y con fondo transparente, en sus intervalos.
  const items = [];
  for (const [tipo, lista] of [['texto', inv.textos], ['grafico', inv.graficos]]) {
    for (const it of lista) {
      const ivs = intervalos(vis[it.id] || []);
      await estilo(`#raiz * { visibility: hidden !important } #raiz [data-capa="${it.id}"], #raiz [data-capa="${it.id}"] * { visibility: visible !important }`);
      for (const [k, [a, z]] of ivs.entries()) {
        const archivo = `${it.id.replace(/[^\w-]+/g, '_')}-${k + 1}.mov`;
        enc = ffmpeg(['-c:v', 'png', '-pix_fmt', 'rgba', path.join(destino, archivo)]);
        await cuadros(a, z, enc); await enc.cerrar();
        // La opacidad no basta (textos que se «escriben» con recorte): se recortan los cuadros sin ningún píxel visible.
        const ruta = path.join(destino, archivo);
        const ymax = execSync(`ffmpeg -v error -i ${JSON.stringify(ruta)} -vf alphaextract,signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=- -f null -`)
          .toString().split('\n').filter((l) => l.startsWith('lavfi')).map((l) => +l.split('=')[1]);
        const llenos = ymax.map((v, k) => (v > 8 ? k : -1)).filter((k) => k >= 0);
        if (!llenos.length) { fs.rmSync(ruta); continue; }
        const f0 = Math.max(0, llenos[0] - 1), f1 = Math.min(ymax.length - 1, llenos[llenos.length - 1] + 1);
        if (f0 > 0 || f1 < ymax.length - 1) {
          const tmp = ruta.replace(/\.mov$/, '.tmp.mov');
          execSync(`ffmpeg -v error -y -i ${JSON.stringify(ruta)} -vf trim=start_frame=${f0}:end_frame=${f1 + 1},setpts=PTS-STARTPTS -c:v png -pix_fmt rgba ${JSON.stringify(tmp)}`);
          fs.renameSync(tmp, ruta);
        }
        const t0 = Math.round(a * FPS) / FPS;
        items.push({ tipo, id: it.id, nombre: it.nombre, ini: +(t0 + f0 / FPS).toFixed(3), fin: +(t0 + (f1 + 1) / FPS).toFixed(3), archivo });
      }
    }
  }
  const planos = inv.planos.map((pl) => ({ ...pl, intervalos: intervalos(vis[pl.id] || []) }));
  fs.writeFileSync(path.join(destino, 'capas.json'), JSON.stringify({ escena: meta.escena, dur: meta.dur, fps: FPS, planos, items }, null, 1) + '\n');
  await b.close();
  console.log(JSON.stringify({ ok: true, escena: meta.escena, planos: planos.length, textos: items.filter((x) => x.tipo === 'texto').length, graficos: items.filter((x) => x.tipo === 'grafico').length }));
})().catch((e) => { console.error(JSON.stringify({ ok: false, error: String(e).slice(0, 300) })); process.exit(1); });
