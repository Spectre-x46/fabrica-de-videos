// Captura páginas HTML locales como PNG (portadas, avatar, banner, tarjetas). Usa el Chrome de HyperFrames, sin red.
// Uso: node fabrica/herramientas/capturar_html.cjs <ancho> <alto> <a.html> [b.html …]   → a.png al lado de cada HTML
//      CAPTURA_TRANSPARENTE=1 para fondo transparente (marca de agua, avatar recortado)
//      ESCALA=3 multiplica la resolución (portadas: 1280×720 de diseño → 3840×2160, lo recomendado por YouTube en 11-2026)
const { chromium } = require(process.env.PRODUCTOR_PLAYWRIGHT || (process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright'));
const path = require('path'), { execSync } = require('child_process');
const CHROME = process.env.HF_CHROME || execSync('npx --no-install hyperframes browser path', { cwd: path.join(__dirname, '../prueba-motores/hyperframes') }).toString().trim().split('\n').pop();
(async () => {
  const [w, h, ...files] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(process.env.ESCALA || 1) });
  for (const f of files) {
    await p.goto('file://' + path.resolve(f)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: f.replace(/\.html$/, '.png'), omitBackground: !!process.env.CAPTURA_TRANSPARENTE });
    console.log('ok', f.replace(/\.html$/, '.png'));
  }
  await b.close();
})();
