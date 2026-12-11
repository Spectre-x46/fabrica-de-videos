// Uso: pegar como función en mcp__playwright__browser_run_code_unsafe. Requiere servidor_guardado.py corriendo.
async (page) => {
  const id = 'VIDEO_ID', tag = 'cm_XXXX', prefLang = 'es'; // tag: <canal>_<4 primeros chars del id>
  const out = '/home/neo/VideosAutomatizados/investigacion-fabrica-videos/03-fichas-audiovisuales/frames/';
  const got = [];
  const handler = async r => { if (/timedtext/.test(r.url())) { try { const b = await r.body(); got.push({url:r.url(), body: b.toString('utf8'), status:r.status()}); } catch(e) { got.push({url:r.url(), body:'', status:'ERR'}); } } };
  page.on('response', handler);
  await page.goto('https://www.youtube.com/watch?v='+id, {waitUntil:'domcontentloaded'});
  await page.waitForSelector('video', {timeout: 20000});
  const waitNoAd = async () => { const log=[]; for (let i=0;i<40;i++){ const st = await page.evaluate(() => { const p=document.querySelector('#movie_player'); const ad = p && p.classList.contains('ad-showing'); const v=document.querySelector('video'); if (ad) { v.muted=true; if (v.paused) v.play(); const b=document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern'); if (b) { b.click(); return 'ad+skip'; } return 'ad'; } return 'ok'; }); log.push(st); if (st==='ok') break; await page.waitForTimeout(1500);} return log; };
  const adlog = await waitNoAd();
  await page.evaluate(async (L) => { const v=document.querySelector('video'); v.muted=true; const p=document.querySelector('#movie_player'); try { p.loadModule('captions'); p.setOption('captions','track',{languageCode:L}); } catch(e){} v.currentTime=10; v.play(); }, prefLang);
  for (let i=0;i<10;i++) { await page.waitForTimeout(2000); if (got.some(x=>x.body.length>50 && !/tlang=/.test(x.url))) break; if (i===4) { await page.evaluate(() => { const p=document.querySelector('#movie_player'); try { p.unloadModule('captions'); p.loadModule('captions'); } catch(e){} }); } }
  const dur = await page.evaluate(() => { const v=document.querySelector('video'); v.pause(); return v.duration; });
  page.off('response', handler);
  let capsum = 'NO_TIMEDTEXT';
  const info = got.map(g => `${(g.url.match(/[?&]lang=([^&]+)/)||[])[1]}${/kind=asr/.test(g.url)?'(asr)':''}${/tlang=/.test(g.url)?'->'+(g.url.match(/tlang=([^&]+)/)||[])[1]:''}:${g.status}:${g.body.length}`).join('|');
  const cands = got.filter(x=>!/tlang=/.test(x.url) && x.body.length>50).sort((a,b)=>(/kind=asr/.test(a.url)?1:0)-(/kind=asr/.test(b.url)?1:0) || b.body.length-a.body.length);
  const g = cands.find(x=>new RegExp('lang='+prefLang).test(x.url)) || cands[0];
  if (g) {
    const ts = s => `${Math.floor(s/60)}:${(s%60).toFixed(1).padStart(4,'0')}`; let lines=[];
    const fmt = (g.url.match(/[?&]fmt=([^&]+)/)||[])[1];
    if (fmt==='json3') { const j=JSON.parse(g.body); lines=(j.events||[]).filter(e=>e.segs).map(e=>`${ts(e.tStartMs/1000)}\t${e.segs.map(x=>x.utf8).join('').replace(/\n/g,' ').trim()}`); }
    else { const re=/<p[^>]*\bt="(\d+)"[^>]*>([\s\S]*?)<\/p>/g; let m; while((m=re.exec(g.body))){ const t=m[2].replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/&quot;/g,'"').replace(/\n/g,' ').trim(); if(t) lines.push(`${ts(+m[1]/1000)}\t${t}`);} }
    lines = lines.filter(l=>!l.endsWith('\t'));
    const kind=/kind=asr/.test(g.url)?'auto(asr)':'manual'; const lang=(g.url.match(/[?&]lang=([^&]+)/)||[])[1];
    const header = `# ${id} | pista: ${lang} ${kind} (fmt ${fmt}) | capturado ${new Date().toISOString().slice(0,10)} | fuente: respuesta de subtítulos recibida por el reproductor de YouTube\n`;
    let saved='NOT_SAVED'; try { const r = await page.request.post('http://127.0.0.1:8765/save?name='+encodeURIComponent(`${tag.split('_')[0]}_${id}.tsv`), {data: header + lines.join('\n') + '\n', timeout: 8000}); saved = await r.text(); } catch(e) { saved='SAVE_ERR '+String(e).slice(0,80); }
    capsum = `USED ${lang} ${kind} n=${lines.length} ${saved}\n` + (saved.startsWith('saved') ? lines.slice(0,3).join('\n') : lines.join('\n'));
  }
  const step = dur < 200 ? 15 : 30;
  const times = [0,5,15,30]; for (let t=30+step; t<dur-15; t+=step) times.push(t); times.push(Math.floor(dur-6));
  for (const t of times) {
    await waitNoAd();
    await page.evaluate(async (t) => { const v=document.querySelector('video'); await new Promise(r=>{ v.addEventListener('seeked',r,{once:true}); v.currentTime=t; }); v.pause(); }, t);
    await page.waitForTimeout(350);
    const box = await (await page.$('video')).boundingBox();
    await page.screenshot({ path: `${out}${tag}_t${String(t).padStart(3,'0')}.png`, clip: box });
  }
  return `adlog=${adlog.join(',')} DUR=${dur.toFixed(1)} FRAMES=${times.join(',')} tracks=${info}\n` + capsum;
}
