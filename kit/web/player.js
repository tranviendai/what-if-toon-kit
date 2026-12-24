// Opens a video: /kit/web/index.html?video=robot-coffee   (make.py web and make.py render --web do this for you)
import * as kit from './toon.js';
Object.assign(globalThis, kit);                                        // so scene.js can call use(), pose(), shot() ... directly
const q = new URLSearchParams(location.search), slug = q.get('video'), $ = id => document.getElementById(id), post = (u, b) => fetch(u, { method: 'POST', body: b });
try {
  await document.fonts.load('700 40px Inter'); await kit.load(slug, $('c')); await (await import(`/videos/${slug}/scene.js?${Date.now()}`)).default(); await kit.finish(q.has('record') ? 2 : 1);
  const L = kit.EP.length, fps = 30;
  if (q.has('record')) {
    await post('/sfx', JSON.stringify([...kit.SFX].sort((a, b) => a[0] - b[0]))); const scale = +(q.get('scale') || 1), want = q.get('times') ? q.get('times').split(',').map(t => Math.round(t * fps)) : Array.from({ length: Math.round(L * fps) }, (_, i) => i);
    const out = document.createElement('canvas'); out.width = Math.round($('c').width * scale / 2) * 2; out.height = Math.round($('c').height * scale / 2) * 2; const g = out.getContext('2d');
    for (const i of want) { kit.render(i / fps); g.drawImage($('c'), 0, 0, out.width, out.height); await post(`/frame/${String(i + 1).padStart(5, '0')}`, await new Promise(r => out.toBlob(r, 'image/jpeg', .95))); }
    await post('/done', 'ok');
  } else {
    let t = 0, last = 0, on = false; const show = () => { kit.render(t); $('s').value = t / L; $('t').textContent = `${t.toFixed(2)} / ${L}`; };
    $('p').onclick = () => { on = !on; last = performance.now(); $('p').textContent = on ? 'Stop' : 'Play'; if (t >= L) t = 0; }; $('s').oninput = () => { t = $('s').value * L; show(); };
    addEventListener('keydown', e => { if (e.key === ' ') { e.preventDefault(); $('p').click(); } if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { t = Math.min(L, Math.max(0, t + (e.key === 'ArrowRight' ? 1 : -1) / fps)); show(); } });
    show(); requestAnimationFrame(function loop(n) { if (on) { t += (n - last) / 1000; last = n; if (t >= L) { t = L; on = false; $('p').textContent = 'Play'; } show(); } requestAnimationFrame(loop); });
  }
} catch (e) { $('e').textContent = String(e.stack || e); if (q.has('record')) await post('/error', String(e.stack || e)); throw e; }
