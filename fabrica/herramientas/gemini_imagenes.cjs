// Copia del motor de 'Projectos/Creador de Contenido Digital/_motor/gemini.cjs' (2026-10-13) para la fábrica de videos.
// Cambio: con GEMINI_MODO=auto no exige el modo Pro (la cuenta de la caja no lo tiene activo).
// Genera fondos en Gemini (web, cuenta personal Pro) manejando el Chromium de la caja
// de esta sesión por CDP. Lo llama `generar.py gemini`; no se usa a mano.
//
//   node _motor/gemini.cjs <puerto-caja> <trabajos.json>
//
// trabajos.json = [{ slug, clave, aspecto, prompt, archivos: [rutas], destino,
//                   seguimientos: [{ prompt, destino }],     ← ediciones en el mismo chat
//                   tipo: 'imagen' | 'video' }]             ← 'video' (oct-2026): "Crear video" (Veo);
//                   aspecto de video: 'Vertical (9:16)' u 'Horizontal (16:9)'; la foto adjunta se anima.
// Por cada trabajo: chat nuevo → modo Pro → "Crear imagen" → relación de aspecto →
// adjuntar foto (y guía) → prompt → esperar la imagen → bajarla en tamaño completo.
//
// Los selectores son los de la interfaz de Gemini en español (validados 2026-09-29).
// Si Google cambia la interfaz, esto es lo que hay que ajustar.
const { chromium } = require(process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const ESPERA_IMAGEN_MS = 240000;
const ESPERA_VIDEO_MS = 600000;  // Veo tarda de 1 a 5 minutos
// Hora local de cada imagen (no la del fin de la tanda): sirve para cruzar el log con fondos/anteriores/.
const ahora = () => new Date().toLocaleString('sv-SE').replace(' ', 'T');

// Con la sesión cerrada, Gemini muestra una versión mínima en el idioma del navegador (inglés en la caja):
// sin cuenta ni selector de modo, y otro texto en la caja ("Enter a prompt for Gemini", "Introduce una petición…").
const CAJA_ES = /Ingresa una instrucción/;
const CAJA_OTRAS = /Introduce una petición|Enter a prompt|Ask Gemini/;

// Si la ventana de la caja queda tapada o minimizada, Chromium deja de pintar: requestAnimationFrame
// no corre, los menús de Gemini no se abren y los clics esperan "estabilidad" para siempre
// (los Timeout de getAttribute/click del 09/10-10-2026 eran esto, no un cambio de interfaz).
// Antes de cada trabajo: emular foco, traer la pestaña al frente y, si no pinta, restaurar la ventana.
async function asegurarPintado(page) {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {});
  await page.bringToFront().catch(() => {});
  const pinta = () => page.evaluate(() => new Promise(r => {
    let ok = false; requestAnimationFrame(() => { ok = true; r(true); }); setTimeout(() => { if (!ok) r(false); }, 1500);
  }));
  if (await pinta()) return;
  const { windowId, bounds } = await cdp.send('Browser.getWindowForTarget');
  if (bounds.windowState !== 'normal') await cdp.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'normal' } });
  else {
    await cdp.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'minimized' } });
    await cdp.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'normal' } });
  }
  await page.waitForTimeout(1200);
  if (!(await pinta())) throw new Error('VENTANA_SIN_PINTAR: la ventana de la caja no se dibuja; desminimizarla y reintentar.');
  console.error('  (ventana de la caja restaurada para que Gemini dibuje)');
}

async function abrirChatNuevo(page) {
  await page.goto('https://gemini.google.com/app', { waitUntil: 'domcontentloaded' });
  const caja = page.getByRole('textbox', { name: CAJA_ES });
  try {
    await caja.waitFor({ timeout: 30000 });
  } catch (e) {
    const otra = await page.getByRole('textbox', { name: CAJA_OTRAS }).count();
    const acceder = await page.getByRole('link', { name: /Acceder|Iniciar sesión|Sign in/ })
      .or(page.getByRole('button', { name: /Acceder|Iniciar sesión|Sign in/ })).count();
    if (otra || acceder) {
      throw new Error('SESION_CERRADA: Gemini no tiene la sesión de Google iniciada en la caja (se ve la versión sin cuenta). ' +
        'El Owner debe iniciar sesión una vez en la caja y reintentar. No se generó nada.');
    }
    throw e;
  }
  return caja;
}

async function modoPro(page) {
  const selector = page.getByRole('button', { name: /selector de modo/ });
  await page.waitForTimeout(1500);  // la etiqueta del modo se actualiza después de cargar
  for (let intento = 1; intento <= 3; intento++) {
    if (/Pro/.test(await selector.getAttribute('aria-label'))) return;
    await selector.click();
    const opcion = page.getByText(/^\s*\d+(\.\d+)?\s*Pro\s*$/).first();
    try {
      await opcion.click({ timeout: 5000 });
      await page.waitForTimeout(800);
    } catch {
      await page.keyboard.press('Escape');
      await page.waitForTimeout(1000);
    }
  }
  if (!/Pro/.test(await selector.getAttribute('aria-label'))) throw new Error('No pude activar el modo Pro');
}

async function herramientaImagen(page, aspecto) {
  await page.getByRole('button', { name: 'Cargas y herramientas' }).click();
  await page.getByRole('menuitemcheckbox', { name: 'Crear imagen' }).click();
  await page.getByRole('button', { name: /Relación de aspecto/ }).click();
  await page.getByRole('menuitemradio', { name: aspecto, exact: true }).click();
  const etiqueta = await page.getByRole('button', { name: /Relación de aspecto/ }).getAttribute('aria-label');
  if (!etiqueta.includes(aspecto)) throw new Error(`No pude fijar la relación ${aspecto} (quedó: ${etiqueta})`);
}

async function herramientaVideo(page, aspecto) {
  await page.getByRole('button', { name: 'Cargas y herramientas' }).click();
  await page.getByRole('menuitemcheckbox', { name: 'Crear video' }).click();
  await page.getByRole('button', { name: /Relación de aspecto/ }).click();
  await page.getByRole('menuitemradio', { name: aspecto, exact: true }).click();
  const etiqueta = await page.getByRole('button', { name: /Relación de aspecto/ }).getAttribute('aria-label');
  if (!etiqueta.includes(aspecto)) throw new Error(`No pude fijar la relación ${aspecto} (quedó: ${etiqueta})`);
}

async function adjuntar(page, archivos) {
  // En modo video hay un botón directo «Cargar archivo»; en imagen se entra por «Cargas y herramientas».
  const directo = page.getByRole('button', { name: 'Cargar archivo', exact: true });
  const usarDirecto = await directo.count();
  if (!usarDirecto) await page.getByRole('button', { name: 'Cargas y herramientas' }).click();
  // Hasta sep-2026 era un botón «Archivos»; desde oct-2026, un menuitem «Subir archivos…».
  const opcion = usarDirecto ? directo : page.getByRole('button', { name: 'Archivos', exact: true })
    .or(page.getByRole('menuitem', { name: /^Subir archivos/ }));
  // En cuentas sin Pro aparece una vez un aviso de derechos ("Creación de contenido a partir de imágenes y archivos")
  // que hay que aceptar antes de que se abra el selector de archivos (visto el 14-10-2026).
  const chooserP = page.waitForEvent('filechooser', { timeout: 30000 });
  await opcion.first().click();
  const aviso = page.getByRole('button', { name: /^Aceptar/ });
  if (await aviso.isVisible({ timeout: 2500 }).catch(() => false)) {
    await aviso.click();
    await page.waitForTimeout(800);
    if (!(await page.getByRole('button', { name: 'Archivos', exact: true }).isVisible().catch(() => false)))
      await page.getByRole('button', { name: 'Cargas y herramientas' }).click();
    await page.getByRole('button', { name: 'Archivos', exact: true }).first().click();
  }
  const chooser = await chooserP;
  await chooser.setFiles(archivos);
  // Espera a que las miniaturas terminen de subir antes de enviar.
  await page.waitForFunction(n => document.querySelectorAll('img[src^="blob:"]').length >= n, archivos.length, { timeout: 60000 });
  await page.waitForTimeout(1500);
}

// Envía el prompt y confirma que Gemini lo recibió (aparece una consulta más en el chat).
// Si la respuesta anterior sigue en curso, el botón no envía: se espera y reintenta.
async function enviar(page, prompt) {
  const caja = page.getByRole('textbox', { name: /Ingresa una instrucción/ });
  const antes = await page.locator('user-query').count();
  for (let intento = 1; intento <= 4; intento++) {
    await caja.fill(prompt);
    await page.waitForTimeout(700);
    const boton = page.getByRole('button', { name: 'Enviar mensaje' });
    if (await boton.count()) await boton.click({ timeout: 10000 }).catch(() => {});
    else await caja.press('Enter');
    try {
      await page.waitForFunction(n => document.querySelectorAll('user-query').length > n, antes, { timeout: 15000 });
      return;
    } catch { await page.waitForTimeout(5000); }
  }
  throw new Error('El mensaje no se envió a Gemini');
}

// Gemini a veces rechaza la petición con un texto ("No puedo generar ese vídeo…"). Sin esto el motor esperaba
// hasta el límite (4 min imagen / 10 min video) sin avisar (10-10-2026). Se considera rechazo si la última
// respuesta ya terminó, tiene texto de rechazo y no trae imagen ni video.
const RECHAZO = /no puedo (generar|crear|ayudarte)|prueba a describir otra idea|pol[ií]tica de (v[ií]deos|im[aá]genes|uso)|can.t (generate|create)|try describing/i;
async function rechazo(page) {
  const ultima = page.locator('model-response').last();
  if (!(await ultima.count())) return '';
  const texto = await ultima.innerText().catch(() => '');
  const media = await ultima.locator('video, generated-image img, single-image img').count();
  return (!media && RECHAZO.test(texto)) ? texto.replace(/\s+/g, ' ').slice(0, 300) : '';
}

async function esperarImagen(page, previas) {
  const t0 = Date.now();
  while (Date.now() - t0 < ESPERA_IMAGEN_MS) {
    const srcs = await page.locator('generated-image img, single-image img')
      .evaluateAll(imgs => imgs.map(i => i.getAttribute('src') || '').filter(s => s.includes('googleusercontent.com')));
    if (srcs.length > previas) return srcs[srcs.length - 1];
    const r = await rechazo(page);
    if (r) throw new Error('RECHAZADO por Gemini: ' + r);
    await page.waitForTimeout(3000);
  }
  // Sin imagen: devuelve lo que Gemini respondió en texto para entender por qué.
  const texto = await page.locator('message-content').last().innerText().catch(() => '');
  throw new Error('Gemini no entregó imagen. Respuesta: ' + texto.slice(0, 300));
}

async function esperarVideo(page) {
  const t0 = Date.now();
  while (Date.now() - t0 < ESPERA_VIDEO_MS) {
    const src = await page.locator('model-response video, message-content video, video').evaluateAll(vs =>
      vs.map(v => v.currentSrc || v.getAttribute('src') || (v.querySelector('source') || {}).src || '').filter(Boolean).pop() || '');
    if (src) return src;
    const r = await rechazo(page);
    if (r) throw new Error('RECHAZADO por Gemini: ' + r);
    if ((Date.now() - t0) % 60000 < 5000) console.error(`  … esperando video (${Math.round((Date.now() - t0) / 1000)} s)`);
    await page.waitForTimeout(5000);
  }
  const texto = await page.locator('message-content').last().innerText().catch(() => '');
  throw new Error('Gemini no entregó video. Respuesta: ' + texto.slice(0, 300));
}

async function bajarVideo(ctx, page, src, destinoSinExt) {
  let buf, tipo = 'video/mp4';
  if (src.startsWith('blob:')) {
    const b64 = await page.evaluate(async u => {
      const blob = await (await fetch(u)).blob();
      return await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(blob); });
    }, src);
    tipo = b64.slice(5, b64.indexOf(';')) || tipo;
    buf = Buffer.from(b64.split(',')[1], 'base64');
  } else {
    let r;
    for (let i = 0; i < 8; i++) {
      r = await ctx.request.get(src, { timeout: 120000 });
      if (r.ok() && (r.headers()['content-type'] || '').startsWith('video/')) break;
      await new Promise(ok => setTimeout(ok, 5000));
    }
    if (!r.ok()) throw new Error(`Descarga de video falló: ${r.status()}`);
    tipo = r.headers()['content-type'] || tipo;
    buf = await r.body();
  }
  const destino = destinoSinExt + '.' + (tipo.includes('webm') ? 'webm' : 'mp4');
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  fs.writeFileSync(destino, buf);
  return destino;
}

async function bajar(ctx, src, destinoSinExt) {
  // La interfaz no puede cargar la imagen (CORS en la caja), así que se pide por fuera
  // con las cookies de la sesión. "=s0-d-I" = original en tamaño completo.
  // Recién generada puede dar 403 unos segundos: se espera y reintenta antes de rendirse
  // (reintentar el trabajo entero gastaría otra generación).
  const base = src.replace(/=[^=\/]*$/, '');
  let r, tipo = '';
  for (let i = 0; i < 8; i++) {
    r = await ctx.request.get(base + '=s0-d-I', { timeout: 90000 });
    tipo = r.headers()['content-type'] || '';
    if (r.ok() && tipo.startsWith('image/')) break;
    await new Promise(ok => setTimeout(ok, 4000));
  }
  if (!r.ok() || !tipo.startsWith('image/')) throw new Error(`Descarga falló: ${r.status()} ${tipo}`);
  const destino = destinoSinExt + '.' + tipo.split('/')[1].replace('jpeg', 'jpg');
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  fs.writeFileSync(destino, await r.body());
  return destino;
}

(async () => {
  const [puerto, archivoTrabajos] = process.argv.slice(2);
  const trabajos = JSON.parse(fs.readFileSync(archivoTrabajos, 'utf8'));
  const browser = await chromium.connectOverCDP('http://127.0.0.1:' + puerto);
  const ctx = browser.contexts()[0];
  const page = await ctx.newPage();
  const resultados = [];
  let sesionCerrada = false;
  for (const t of trabajos) {
   if (sesionCerrada) { resultados.push({ ...t, ok: false, error: 'SESION_CERRADA: no se intentó', hora: ahora() }); continue; }
   for (let intento = 1; intento <= 2; intento++) {
    const t0 = Date.now();
    try {
      await asegurarPintado(page);
      const caja = await abrirChatNuevo(page);
      if (process.env.GEMINI_MODO !== 'auto') await modoPro(page);
      const esVideo = t.tipo === 'video';
      if (esVideo) await herramientaVideo(page, t.aspecto);
      else await herramientaImagen(page, t.aspecto);
      if (t.archivos.length) await adjuntar(page, t.archivos);
      await enviar(page, t.prompt);
      const destino = esVideo
        ? await bajarVideo(ctx, page, await esperarVideo(page), t.destino)
        : await bajar(ctx, await esperarImagen(page, 0), t.destino);
      resultados.push({ ...t, ok: true, archivo: destino, chat: page.url(), seg: Math.round((Date.now() - t0) / 1000), hora: ahora() });
      console.error(`✓ ${t.slug} ${t.clave} → ${path.basename(destino)} (${Math.round((Date.now() - t0) / 1000)} s)`);
      // Variantes: se piden en el MISMO chat para que Gemini edite la misma escena.
      for (const [i, sg] of (t.seguimientos || []).entries()) {
        const t1 = Date.now();
        try {
          await page.waitForTimeout(3000);  // deja terminar la respuesta anterior
          await enviar(page, sg.prompt);
          const src2 = await esperarImagen(page, i + 1);
          const d2 = await bajar(ctx, src2, sg.destino);
          resultados.push({ slug: t.slug, clave: t.clave + '+' + (i + 1), ok: true, archivo: d2, chat: page.url(),
                            prompt: sg.prompt, seg: Math.round((Date.now() - t1) / 1000), hora: ahora() });
          console.error(`  ✓ variante → ${path.basename(d2)} (${Math.round((Date.now() - t1) / 1000)} s)`);
        } catch (e) {
          resultados.push({ slug: t.slug, clave: t.clave + '+' + (i + 1), ok: false, error: String(e.message || e), chat: page.url(),
                            prompt: sg.prompt, hora: ahora() });
          console.error(`  ✗ variante ${i + 1}: ${String(e.message || e).split('\n')[0]}`);
        }
      }
      break;
    } catch (e) {
      console.error(`✗ ${t.slug} ${t.clave} (intento ${intento}/2): ${String(e.message || e).split('\n')[0]}`);
      if (String(e.message || e).startsWith('RECHAZADO')) {
        resultados.push({ ...t, ok: false, error: String(e.message || e), chat: page.url(), hora: ahora() });
        break;  // mismo prompt = mismo rechazo: no reintentar, cambiar el prompt
      }
      if (String(e.message || e).startsWith('SESION_CERRADA')) {
        resultados.push({ ...t, ok: false, error: String(e.message || e), chat: page.url(), hora: ahora() });
        sesionCerrada = true;
        break;
      }
      if (intento === 2) resultados.push({ ...t, ok: false, error: String(e.message || e), chat: page.url(), hora: ahora() });
    }
   }
  }
  await page.close();  // cierra solo la pestaña que abrió; el Chromium de la caja sigue vivo
  // El prompt queda en el log (sin él no se puede proponer un ajuste concreto al revisar).
  // Los seguimientos se omiten: cada variante ya trae su propio prompt en su fila.
  console.log(JSON.stringify(resultados.map(({ seguimientos, ...r }) => r)));
  process.exit(0);
})();
