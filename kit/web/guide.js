// The guide: Mac or Windows, Claude Code or the free chat, and copy buttons. The choices are kept in this browser only.
import { say } from './text.js';
const $$ = s => [...document.querySelectorAll(s)], keep = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k)); localStorage.setItem(k, JSON.stringify(v)); } catch { return null; } };
const film = keep('film') || [], cast = (film.length ? film : ['hero', 'bedroom', 'ghost']).map(x => x.replaceAll('_', ' '));
const ask = () => { document.getElementById('ask').textContent = say('ask').replace('{cast}', cast.join(', ')); }; ask(); addEventListener('words', ask);

function choose(what, names, start) {
  const set = (name, save) => {
    document.body.classList.remove(...names); document.body.classList.add(name); if (save) keep(what, name);
    for (const b of $$(`[data-${what}]`)) b.setAttribute('aria-pressed', b.dataset[what] === name);
    if (what === 'set') for (const c of $$('[data-py]')) c.textContent = c.textContent.replace(/^python3?/, name === 'win' ? 'python' : 'python3');
  };
  for (const b of $$(`[data-${what}]`)) b.onclick = () => set(b.dataset[what], true);
  const old = keep(what); set(names.includes(old) ? old : start);
}
choose('set', ['mac', 'win'], /Win/.test(navigator.userAgent) ? 'win' : 'mac'); choose('way', ['code', 'chat'], 'code');

const ICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"><rect x="8" y="8" width="12" height="13" rx="2.5"/><path d="M16 8V5.5A2.5 2.5 0 0 0 13.500 3h-7A2.500 2.500 0 0 0 4 5.500v8A2.500 2.500 0 0 0 6.500 16H8"/></svg>';
for (const c of $$('.cmd')) {
  const b = document.createElement('button'), code = c.querySelector('code'); b.innerHTML = ICON; b.setAttribute('aria-label', 'Copy'); c.append(b);
  b.onclick = async () => { try { await navigator.clipboard.writeText(code.textContent); b.innerHTML = '✓'; } catch { getSelection().selectAllChildren(code); } setTimeout(() => b.innerHTML = ICON, 1600); };
}
