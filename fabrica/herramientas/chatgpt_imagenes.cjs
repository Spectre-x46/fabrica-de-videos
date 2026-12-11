// Respaldo de gemini_imagenes.cjs: genera imágenes en ChatGPT (web, cuenta del usuario) manejando el Chromium de la caja por CDP.
// Uso: node chatgpt_imagenes.cjs <puerto-caja> <trabajos.json>   (mismo formato: slug, prompt, archivos, destino)
// Para cuando Gemini rechaza un prompt o falla (decisión del usuario, 15-10-2026). No hace clics que esperen «estabilidad»:
// adjunta con setInputFiles, escribe en el editor y envía con Enter; espera la imagen del último mensaje y la baja con fetch.
const { chromium } = require(process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright');
const fs = require('fs');
const ESPERA_MS = 300000;
(async () => {
  const [puerto, archivo] = process.argv.slice(2);
  const trabajos = JSON.parse(fs.readFileSync(archivo, 'utf8'));
  const b = await chromium.connectOverCDP('http://127.0.0.1:' + puerto);
  const ctx = b.contexts()[0];
  const page = ctx.pages().find(p => p.url().includes('chatgpt.com')) || await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {});
  for (const t of trabajos) {
    const t0 = Date.now();
    try {
      await page.goto('https://chatgpt.com/', { waitUntil: 'domcontentloaded' });
      const ED = '#prompt-textarea, div[contenteditable="true"]';
      await page.waitForSelector(ED, { timeout: 60000, state: 'attached' });
      const antes = await page.locator('[data-message-author-role="assistant"] img').count();
      if (t.archivos && t.archivos.length) {
        await page.locator('input[type=file]').first().setInputFiles(t.archivos);
        await page.waitForTimeout(4000);
      }
      await page.locator(ED).first().focus();
      await page.keyboard.insertText(t.prompt);
      await page.waitForTimeout(800);
      await page.keyboard.press('Enter');
      // espera a que aparezca una imagen generada nueva y a que termine de cargar
      let src = null;
      for (let s = 0; s < ESPERA_MS / 3000 && !src; s++) {
        await page.waitForTimeout(3000);
        const imgs = await page.$$eval('[data-message-author-role="assistant"] img, [class*="image"] img', els => els.map(e => ({ src: e.src, w: e.naturalWidth, alt: e.alt })));
        const gen = imgs.filter(i => i.w >= 512 && !i.src.startsWith('data:'));
        if (gen.length > antes) {
          await page.waitForTimeout(6000);   // la imagen se va revelando; esperar la versión final
          const imgs2 = await page.$$eval('[data-message-author-role="assistant"] img, [class*="image"] img', els => els.map(e => ({ src: e.src, w: e.naturalWidth })));
          src = imgs2.filter(i => i.w >= 512 && !i.src.startsWith('data:')).pop().src;
        }
        const txt = await page.locator('[data-message-author-role="assistant"]').last().innerText().catch(() => '');
        if (!src && s > 10 && /no puedo|can't|cannot|unable|policy|políticas/i.test(txt) && !/creando|creating/i.test(txt)) throw new Error('RECHAZADO: ' + txt.slice(0, 200));
      }
      if (!src) throw new Error('sin imagen tras ' + ESPERA_MS / 1000 + ' s');
      const b64 = await page.evaluate(async (u) => { const r = await fetch(u); const bl = await r.blob(); return await new Promise(res => { const f = new FileReader(); f.onload = () => res(f.result); f.readAsDataURL(bl); }); }, src);
      const ext = b64.startsWith('data:image/png') ? '.png' : b64.startsWith('data:image/webp') ? '.webp' : '.jpg';
      fs.writeFileSync(t.destino + ext, Buffer.from(b64.split(',')[1], 'base64'));
      console.log(JSON.stringify({ slug: t.slug, ok: true, archivo: t.destino + ext, chat: page.url(), seg: Math.round((Date.now() - t0) / 1000) }));
      console.error(`✓ ${t.slug} → ${t.destino + ext} (${Math.round((Date.now() - t0) / 1000)} s)`);
    } catch (e) {
      console.log(JSON.stringify({ slug: t.slug, ok: false, error: String(e.message || e).split('\n')[0], chat: page.url() }));
      console.error(`✗ ${t.slug}: ${String(e.message || e).split('\n')[0]}`);
    }
  }
  process.exit(0);
})();
