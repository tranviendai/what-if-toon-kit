// The model page: a stage in 3D (viewer in toon.js) and a picture of every model in models/index.json
import { viewer, FACES } from './toon.js';
const $ = s => document.querySelector(s), nice = id => (id[0].toUpperCase() + id.slice(1)).replaceAll('_', ' '), KIND = { characters: 'Character', props: 'Thing', environments: 'Place' }, COLOURS = { Blue: '#2F6BFF', Red: '#E8413A', Orange: '#F28A1E', Green: '#1FA37A', Purple: '#8A5BE0', Black: '#2A2C36' }, POSES = 'idle walk wave think sit hug grab drink carry cheer point crouch'.split(' ');
const get = async u => (await fetch(u)).json(), [models, views] = await Promise.all([get('models/index.json'), get('models/views.json')]), tiles = {}; let film = [], now, kind = '', v;
try { film = JSON.parse(localStorage.getItem('film') || '[]').filter(id => models.some(m => m.id === id)); } catch { }
const order = ['hoodie_kid', 'hero', 'robot']; models.sort((a, b) => (order.indexOf(a.id) + 1 || 9) - (order.indexOf(b.id) + 1 || 9) || Object.keys(KIND).indexOf(a.kind) - Object.keys(KIND).indexOf(b.kind) || a.id.localeCompare(b.id));
$('#count').textContent = models.length;

for (const m of models) {
  const b = tiles[m.id] = document.createElement('button'); b.className = 'tile'; b.innerHTML = `<img src="models/previews/${m.id}.jpg" width="384" height="288" loading="lazy" alt=""><span><em style="font-style:normal">${nice(m.id)}</em><i></i></span>`;
  b.onclick = () => { show(m.id); $('#stage').scrollIntoView(); }; $('#grid').append(b);
}
const shown = () => models.filter(m => !tiles[m.id].hidden);
function filter() { const q = $('#q').value.trim().toLowerCase().replaceAll(' ', '_'); for (const m of models) tiles[m.id].hidden = !(m.id.includes(q) && (!kind || m.kind === kind)); $('#none').hidden = shown().length > 0; }
$('#q').oninput = filter; for (const c of document.querySelectorAll('[data-k]')) c.onclick = () => { kind = c.dataset.k; for (const x of document.querySelectorAll('[data-k]')) x.setAttribute('aria-pressed', x === c); filter(); };

function drawFilm() {
  try { localStorage.setItem('film', JSON.stringify(film)); } catch { } for (const m of models) tiles[m.id].querySelector('i').textContent = film.includes(m.id) ? '✓' : '';
  $('#cast').hidden = !film.length; $('#castText').innerHTML = `In your film: <b>${film.map(nice).join(', ')}</b>`; if (now) $('#add').textContent = film.includes(now) ? 'Remove from my film' : 'Add to my film';
}
$('#add').onclick = () => { film = film.includes(now) ? film.filter(x => x !== now) : [...film, now]; drawFilm(); }; $('#clear').onclick = () => { film = []; drawFilm(); };

function chips(box, names, pick, on) { const d = $(box + ' div'); d.replaceChildren(...names.map(n => { const b = document.createElement('button'); b.className = 'chip'; b.textContent = nice(n); b.setAttribute('aria-pressed', n === on); b.onclick = () => { pick(n); for (const x of d.children) x.setAttribute('aria-pressed', x === b); }; return b; })); }
async function show(id) {
  const m = models.find(x => x.id === id), s = m.size || []; if (now) tiles[now].removeAttribute('aria-current'); now = id; tiles[id].setAttribute('aria-current', 'true');
  $('#name').textContent = nice(id); $('#info').textContent = `${KIND[m.kind]}${s.length ? `, ${s[2]} m tall` : ''}. Ask for it as "${id}".`; drawFilm(); $('#wait').hidden = false; $('#wait').textContent = 'Loading the model'; history.replaceState(null, '', '#' + id);
  try {
    if (!v) throw Error('no 3D'); const acts = await v.show(id); if (now !== id) return; $('#wait').hidden = true; for (const x of ['#poses', '#faces']) $(x).hidden = !acts;
    if (acts) { const hi = id === 'hoodie_kid' ? 'wave' : 'idle'; chips('#poses', POSES, v.pose, hi); chips('#faces', FACES.filter(f => f !== 'blink'), v.face, hi === 'wave' ? 'happy' : 'neutral'); if (hi === 'wave') { v.pose('wave'); v.face('happy'); } }
    const dye = ['hero', 'hoodie_kid'].includes(id); $('#colours').hidden = !dye; if (dye) $('#colours div').replaceChildren(...Object.entries(COLOURS).map(([n, c]) => { const b = document.createElement('button'); b.className = 'dot'; b.style.background = c; b.setAttribute('aria-label', `${n} jacket`); b.title = n; b.onclick = () => { v.colour('Jacket', c); v.colour('Hood', c); }; return b; }));
  } catch (e) { if (now === id) { console.error(e); $('#wait').textContent = v ? 'This model did not load. Check your connection and tap it again.' : 'Your browser has 3D switched off. The pictures below still work.'; } }
}
const step = d => { const l = shown().length ? shown() : models, i = l.findIndex(m => m.id === now); show(l[(i + d + l.length) % l.length].id); };
$('#prev').onclick = () => step(-1); $('#next').onclick = () => step(1); $('#in').onclick = () => v?.zoom(.8); $('#out').onclick = () => v?.zoom(1.25);
try { v = viewer($('#c'), models, views); } catch (e) { console.error(e); }
const first = location.hash.slice(1); show(models.some(m => m.id === first) ? first : 'hoodie_kid'); window.stage = v;
