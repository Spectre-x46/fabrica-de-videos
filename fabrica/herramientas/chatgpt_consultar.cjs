// Consulta a ChatGPT por la web, con la cuenta de la caja, para criticar un texto o un video (lectura en frío).
// Uso: node fabrica/herramientas/chatgpt_consultar.cjs $(caja-navegador puerto) "GPT-6" prompt.txt salida.md [video.mp4]
// El modelo se elige en la vista «Select model» y la potencia queda al máximo del deslizador (High).
// Probado el 02-11-2026: GPT-6 y GPT-5.6 Sol ven fotogramas de un video, pero no oyen el audio. Sus respuestas señalan
// defectos; no aprueban nada.
const { chromium } = require(process.env.HOME + '/.local/share/playwright-mcp/node_modules/playwright');
const fs=require('fs');
(async()=>{
 const [puerto,modelo,arch,sal,video]=process.argv.slice(2);
 const b=await chromium.connectOverCDP('http://127.0.0.1:'+puerto);
 const ctx=b.contexts()[0];
 const p=ctx.pages().find(x=>x.url().startsWith('https://chatgpt.com'))||await ctx.newPage();
 await p.goto('https://chatgpt.com/'); await p.waitForTimeout(4000);
 const boton=p.locator('button[aria-label="Select ChatGPT model"]');
 await boton.click(); await p.waitForTimeout(1200);
 await p.locator('[aria-label="Select model"]').first().click(); await p.waitForTimeout(1200);
 console.log('modelos',JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('[role=menuitemradio]')].map(e=>(e.innerText||'').trim().replace(/\s+/g,' ')+'#'+e.getAttribute('aria-checked')))));
 await p.locator('[role=menuitemradio]').filter({hasText:new RegExp('^\\s*'+modelo.replace(/[.]/g,'\\.'))}).first().click(); await p.waitForTimeout(1500);
 if(!(await p.locator('[data-reasoning-slider]').count())){ await boton.click(); await p.waitForTimeout(1200); }
 const sl=p.locator('[data-reasoning-slider]').first();
 await sl.focus(); for(let i=0;i<3;i++){ await p.keyboard.press('ArrowRight'); await p.waitForTimeout(500); }
 console.log('potencia',await p.evaluate(()=>(document.querySelector('[role=status]')||{}).innerText), '| etiqueta', await p.evaluate(()=>[...document.querySelectorAll('[data-effort-only]')].map(e=>e.innerText).join('/')));
 await p.keyboard.press('Escape'); await p.waitForTimeout(700);
 console.log('boton:',(await boton.innerText()).replace(/\s+/g,' '));
 if(video){ await p.locator('input[type=file]').first().setInputFiles(video); await p.waitForTimeout(15000); }
 const ed=p.locator('.ProseMirror, #prompt-textarea').first(); await ed.click();
 await p.evaluate(t=>document.execCommand('insertText',false,t),fs.readFileSync(arch,'utf8'));
 await p.waitForTimeout(1500); await p.keyboard.press('Enter');
 const lee=()=>p.evaluate(()=>(document.querySelector('main')||document.body).innerText);
 await p.waitForTimeout(12000);
 let ult='',est=0; const t0=Date.now();
 while(Date.now()-t0<540000){
  await p.waitForTimeout(5000);
  const t=await lee(); const parando=await p.locator('[data-testid=stop-button], button[aria-label*="Stop"], button[aria-label*="Detener"]').count();
  if(t===ult&&!parando){est++; if(est>=4)break;} else est=0; ult=t;
 }
 const i=ult.lastIndexOf('ChatGPT said:'); fs.writeFileSync(sal,i>=0?ult.slice(i):ult); console.log(sal,'largo',ult.length,p.url(),Math.round((Date.now()-t0)/1000)+'s');
 await b.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
