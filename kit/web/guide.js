// The guide: Mac or Windows, copy buttons, and a tick for every finished step (kept in this browser only)
const $$ = s => [...document.querySelectorAll(s)], keep = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k)); localStorage.setItem(k, JSON.stringify(v)); } catch { return null; } };
const film = (keep('film') || []).map(x => x.replaceAll('_', ' ')), cast = film.length ? film : ['hero', 'bedroom', 'ghost'], names = cast.map(x => 'the ' + x);
document.getElementById('ask').textContent = `Make a 40 second video: What if you never slept again? Use ${names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names.at(-1) : names[0]}. Browser way.`;

function os(name) { document.body.className = name; keep('os', name); for (const b of $$('[data-set]')) b.setAttribute('aria-pressed', b.dataset.set === name); for (const c of $$('[data-py]')) c.textContent = c.textContent.replace(/^python3?/, name === 'win' ? 'python' : 'python3'); }
for (const b of $$('[data-set]')) b.onclick = () => os(b.dataset.set); os(keep('os') || (/Win/.test(navigator.userAgent) ? 'win' : 'mac'));

for (const c of $$('.cmd')) {
  const b = document.createElement('button'), code = c.querySelector('code'); b.textContent = 'Copy'; b.setAttribute('aria-live', 'polite'); c.append(b);
  b.onclick = async () => { try { await navigator.clipboard.writeText(code.textContent); b.textContent = 'Copied'; } catch { getSelection().selectAllChildren(code); b.textContent = 'Selected'; } setTimeout(() => b.textContent = 'Copy', 1600); };
}
const steps = $$('.step'), links = $$('.rail a'); let done = new Set(keep('done') || []);
function ticks() { links.forEach((a, i) => { a.classList.toggle('done', done.has(i)); a.firstElementChild.textContent = done.has(i) ? '✓' : i + 1; a.setAttribute('aria-label', `Step ${i + 1}${done.has(i) ? ', done' : ''}`); }); document.getElementById('left').textContent = done.size === 7 ? 'All done. Well played!' : done.size ? `${done.size} of 7 done` : ''; keep('done', [...done]); }
steps.forEach((s, i) => {
  const e = document.createElement('div'), b = document.createElement('button'); e.className = 'end'; b.className = 'btn hot'; b.textContent = i < 6 ? 'Done, next step' : 'I made a film'; b.onclick = () => { done.add(i); ticks(); (steps[i + 1] || document.querySelector('.fin')).scrollIntoView(); };
  e.append(b); s.querySelector('.in').append(e);
}); ticks();
const mark = () => { let k = 0; steps.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * .4) k = i; }); links.forEach((a, i) => i === k ? a.setAttribute('aria-current', 'step') : a.removeAttribute('aria-current')); }; addEventListener('scroll', mark, { passive: true }); mark();
