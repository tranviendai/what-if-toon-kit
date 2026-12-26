# Example: paper-map

A tall film for phones, with a paper map and a line that draws itself. Learn the pattern, do not copy the story.

## script.json

```json
{
  "title": "Why is a marathon 42.195 km?",
  "style": "Paper Atlas",
  "size": [1080, 1920],
  "length": 29.6,
  "music": "lofi",
  "voice_id": "",
  "voice_model": "eleven_flash_v2_5",
  "lines": [
    {"id": "a1", "at": 0.3, "text": "Why is a marathon 42.195 kilometers?"},
    {"id": "a2", "text": "Legend says: a Greek messenger ran from Marathon to Athens."},
    {"id": "a3", "text": "Then he dropped dead. Great advertising!"},
    {"id": "a4", "text": "So in 1896, the first Olympic marathon was about 40 kilometers."},
    {"id": "a5", "text": "In 1908, London started at Windsor Castle"},
    {"id": "a6", "text": "and finished at the royal box. 26.2 miles!"},
    {"id": "a7", "text": "In 1921, that odd number became the rule."},
    {"id": "a8", "text": "So blame the castle for those last two kilometers."}
  ]
}
```

## scene.js

```js
// The vertical example (1080 x 1920) in the style "Paper Atlas", browser way only. Four paper maps lie side by side on one table.
// paper.js has the tools: paper() cuts a layer, popUp() folds a cut-out up, trail() draws the travel line, run() follows it, say() sets vertical captions.
import { RIM, CUT_RED, GREEN, LAND, curve, shift, place, box, paper, standing, sign, stick, popUp, put, trail, run, win, say } from './paper.js';

export default async function () {
  begin('paper'); tint([1, 1, 1], 0); light({ sun: [-.75, -.45, .72], lit: [1.06, 1.02, .95], shade: [.62, .60, .70], fog: '#F3EAD7', fogAt: [24, 46], range: 11, rim: 0, bloom: .1 });

  // ── moments ──
  const JUMP = T('a1', '42.195'), LEGEND = T('a2') - .1, RAN = T('a2', 'ran') - .1, ATHENS = T('a2', 'Athens') + .2, DROP = T('a3', 'dropped') + .1, AD = T('a3', 'Great');
  const Y1896 = T('a4') - .15, RACE = T('a4', 'first'), FORTY = T('a4', 'about') + .5, Y1908 = T('a5') - .15, CASTLE = T('a5', 'Windsor') - .1, LEAVE = T('a5', 'Castle') + .4, BOX = T('a6', 'royal') - .25, MILES = T('a6', '26.2');
  const Y1921 = T('a7') - .15, STAMP = T('a7', 'became') + .1, BLAME = T('a8') - .1, LAST = T('a8', 'those') - .1, OVER = T('a8', 'kilometers') + .2;

  // ── table, maps, trees, cast ──
  const F = -22, E = 22, R = 44;                                                      // the middle of each map: finish line, England, rule book. Greece is at 0
  box('#E6D3AE', [140, 80, .2], [12, 10, -.5]); for (const [x, color] of [[F, '#A9C98C'], [0, '#8EC3CF'], [E, '#7FB9C9'], [R, '#5F86A8']]) { box(RIM, [11.1, 19.5, .2], [x, 0, -.28]); box(color, [10.4, 18.8, .2], [x, 0, -.1]); }
  const leaves = curve([[0, .35], [.42, .6], [.34, 1.1], [0, 1.4], [-.34, 1.1], [-.42, .6]]);
  for (const [x, y, size] of [[F - 3.6, 5, 1.6], [F - 2.7, 2, 1.2], [F + 3.2, 4, 1.5], [F - 3.2, -1.8, 1.3], [F + 3.4, -2.4, 1.3], [-.2, 2.2, .9], [3.1, -.4, .8], [2.2, -3, .9], [E + 3.9, 5, 1.1], [E + 3.6, -.9, .9], [E - 1.9, -.9, .9], [E + 4.2, 2, .9]]) place(x, y, [stick(.7), standing(leaves, GREEN)], x < -9 ? 0 : LAND, size);
  for (const [x, y, z, w, h] of [[F - 2.6, 9.2, 0, 5, 3.4], [F + 2.2, 9.3, 0, 6, 4.2], [-2.5, 5.4, .32, 2.6, 2.1], [-1.6, 4.4, .32, 1.9, 1.4], [-3.1, .6, .32, 2, 1.3]]) place(x, y, standing([[-w / 2, 0], [-w * .12, h], [w * .1, h * .82], [w / 2, 0]], '#86AE92'), z);
  const [hero, kofi, omar, lin, rosa, raj] = await Promise.all(['hero', 'kofi', 'omar', 'lin', 'rosa', 'raj'].map(id => use(id))); colour(hero, 'Jacket', CUT_RED);

  // ── 1: he nearly has it, and the finish hops away ──
  paper(shift(F, [...curve([[-1.7, 9], [-1.2, 3], [-1.6, -3], [-1.5, -9]], false), ...curve([[1.5, -9], [1.5, -3], [1.9, 3], [1.4, 9]], false)]), '#F0DDB0');
  const [before, after] = ['FINISH 42', '42.195 KM'].map(s => sign([s], 3.3, .95, 2.75, CUT_RED, WHITE)), miles = place(0, 0, sign(['26.2 MILES'], 1.9, .42), 2.02);
  const arch = place(F, -.4, [...[-1.5, 1.5].flatMap(x => [box(RIM, [.2, .16, 2.9], [x, .1, 1.45]), box(INK, [.6, .5, .1], [x, .1, .05])]), before, after, miles]);
  hide(before, JUMP + .1); show(after, JUMP + .1); popIn(miles, JUMP + .5); run(hero, [[F, 4.4], [F, 1]], 0, JUMP + .1); turn(hero, JUMP + .1, JUMP + .3, 0, 0); face(hero, 0, 'happy', 0);
  move(arch, JUMP, JUMP + .2, [F, -1.7, .9]); move(arch, JUMP + .2, JUMP + .4, [F, -2.9, LAND]); squash(arch, JUMP + .4, .12); sfx(JUMP, 'boing', .7); dust(JUMP + .4, [F, -2.9, LAND], .7);
  pose(hero, JUMP + .35, 'land'); face(hero, JUMP + .3, 'surprised'); pose(hero, JUMP + .95, 'cheer');

  // ── 2 and 3: the legend. He runs, he arrives, he drops ──
  paper(curve([[-4.7, 8.5], [1.4, 8.7], [3.5, 7.4], [4.1, 5.2], [3.6, .8], [3.2, -1.6], [2.9, -4.5], [2.1, -7.4], [1, -8.1], [.3, -7], [-1.2, -6.9], [-2.8, -7.3], [-4.6, -5.6], [-4.8, 0]]), '#F0D79C');
  paper(curve([[-4.2, 7.6], [-.4, 7.6], [.6, 5.6], [.4, 3], [-1.2, 1], [-2, -1.6], [-3.9, -2.4], [-4.4, 2]]), '#C7CF8E', LAND);
  popUp(place(2.5, 6.1, [sign(['MARATHON'], 2, .5, 1.75), stick(1.75)]), LEGEND + .2);
  popUp(place(-2, -4.3, [box('#EADBC0', [2.7, 1, .3], [0, .2, .15]), box('#C98F6B', [2, .1, 1.3], [0, .4, .9]), ...[-.96, -.48, 0, .48, .96].map(x => box(WHITE, [.2, .2, 1.2], [x, -.12, .9])), standing([[-1.3, 1.5], [-1.3, 1.68], [0, 2.3], [1.3, 1.68], [1.3, 1.5]], '#F5EAD6', -.14), sign(['ATHENS'], 1.7, .5, 2.6)], LAND, .9), LEGEND + .4);
  const ROUTE = [[2.3, 5.4], [2.8, 3.4], [2.1, 1.2], [.7, -.6], [.7, -2.8], [.3, -4.6]], line = trail(ROUTE, RAN, ATHENS);
  put(hero, LEGEND, [2.3, 5.4, LAND]); pose(hero, LEGEND + .4, 'wave'); face(hero, RAN, 'happy'); run(hero, ROUTE, RAN, ATHENS); win(hero, ATHENS);
  face(hero, DROP - .1, 'sleepy'); pose(hero, DROP + .3, 'idle'); turn(hero, DROP - .25, DROP - .05, -80); turn(hero, DROP, DROP + .4, -86, 0); move(hero, DROP, DROP + .4, [-.8, -5.2, .41]); sfx(DROP + .4, 'thud', .8); dust(DROP + .4, [0, -5.4, LAND], .8); shake(DROP + .4, .07);
  const ad = place(.6, -4, [sign(['RUN A', 'MARATHON!', '★★★★★'], 2.3, 1.4, 1.9, YELLOW), stick(1.9)]); popUp(ad, AD); for (const o of [ad, ...line]) hide(o, Y1896);

  // ── 4: the first Olympic marathon ──
  const arena = (x, y, size) => place(x, y, [[3, .72, .1, RIM], [2.6, .7, .16, '#D9774F'], [1.75, .56, .18, '#9CC57E']].map(([r, k, h, color]) => tube(r, h, { color, scale: [1, k, 1], at: [0, 0, h / 2] })), LAND, size); popIn(arena(1.2, -6.3, .6), Y1896 + .45);
  const RUNNERS = [[hero, 0, 0], [kofi, .7, .16], [omar, -.7, .16]], count = (t0, t1, to, form, stop) => counter(t0, t1, 0, to, { y: .60, size: .055, form, hold: stop - t1 }); trail(ROUTE, RACE, FORTY, '#2F6FB5'); count(RACE, FORTY, 40, v => `${Math.round(v)} KM`, Y1908);
  for (const [o, side, late] of RUNNERS) { put(o, Y1896, [2.4 + side, 5.2 + late, LAND]); if (side) show(o, Y1896); pose(o, Y1896, 'crouch', 0); face(o, Y1896, 'smirk', 0); squash(o, Y1896 + .5, .08); run(o, ROUTE, RACE + late, FORTY + late, side); win(o, FORTY + late); }

  // ── 5 and 6: England, seen from London towards the west (north is on the right). Two banks, and the page between them is the Thames ──
  const bank = d => curve([[5.1, 2.6 + d], [2.2, 3.1 + d], [-.6, 3.2 + d], [-3 - d, 1.6 + d], [-3.4 - d, -1.5], [-3 - d, -5], [-4 - d, -9.3]], false);
  paper(shift(E, [...bank(.5), [-5.1, -9.3], [-5.1, 9.3], [5.1, 9.3]]), '#CFE0A4'); paper(shift(E, [...bank(-.5), [5.1, -9.3]]), '#BFD892'); box('#C99A66', [1.8, 1.7, .1], [E + .75, 3.15, .21]);          // and a bridge
  const wall = (x, w, high, n, color, y) => standing([[x, 0], ...Array.from({ length: 4 * n - 2 }, (_, i) => [x + (i + 1 >> 1) * w / (2 * n - 1), high - (i >> 1) % 2 * .22]), [x + w, 0]], color, y);          // n battlements
  const stare = place(0, .5, eyes({ at: [0, 0, 0], gap: .3, r: .2, look: [-.35, -.25] }), 2.75); popIn(stare, BLAME + .25, .35, 'boing');
  const castle = place(E + .3, 6.5, [wall(-.85, 1.7, 3.6, 4, '#B9AFAA', .7), wall(-2.1, 4.2, 1.75, 8, '#D3C8BC', .35), ...[-2.4, 1.4].map(x => wall(x, 1, 2.5, 3, '#C5B9AE', .1)), standing([[0, 3.5], [0, 4.6], [.75, 4.35], [.06, 4.1], [.06, 3.5]], CUT_RED, .72), standing(curve([[-.45, .02], [-.45, .8], [0, 1.2], [.45, .8], [.45, .02]], false), '#6B5148', .22), stare]); popUp(castle, CASTLE);
  arena(E + .3, -6); place(E - .5, -3.55, [box('#7B3FA0', [2.4, .8, .7], [0, .1, .35]), ...[-1.12, 1.12].map(x => box('#E0B84A', [.1, .1, 2.5], [x, -.2, 1.25])), ...Array.from({ length: 8 }, (_, i) => box(i % 2 ? RIM : CUT_RED, [.32, 1.1, .1], [-1.12 + i * .32, 0, 2.55])), standing([[-.5, 2.6], [-.62, 3.3], [-.28, 2.96], [0, 3.45], [.28, 2.96], [.62, 3.3], [.5, 2.6]], '#FFC93A', -.1)]);          // the royal box
  [rosa, raj].forEach((o, i) => { place(E - 1 + i, -3.5, o, .86, .8); pose(o, BOX, 'wave', .2, !!i); hop(o, BOX + i * .2, .1, 3); win(o, MILES + i * .15); });
  const RUN08 = shift(E, [[.7, 4.9], [.75, 4, .26], [.8, 2.4, .26], [1.6, .9], [1.7, -1.2], [2.3, -3.6], [2.4, -5.4, .32], [.8, -7.35, .32], [-1.1, -7.1, .32], [-1.9, -5.9, .32], [-.7, -4.8, .32]]), WIN = MILES + .1;          // the third number is the height
  for (const [o, side, late] of RUNNERS) { put(o, Y1908, [E + .7 + side, 4.9, LAND]); pose(o, Y1908, 'think', 0); look(o, CASTLE + .15, 40, 25); face(o, CASTLE + .1, 'surprised'); face(o, LEAVE + .2, 'happy'); run(o, side ? RUN08.slice(0, 7) : RUN08, LEAVE + late, WIN, side); win(o, WIN); if (side) hide(o, Y1921); }
  trail(RUN08, LEAVE, WIN); count(LEAVE, WIN, 26.2, v => `${v.toFixed(1)} MILES`, Y1921); debris(WIN, [E - .7, -3.4, 1.8], 1.4, 24, YELLOW); sfx(WIN, 'sparkle');

  // ── 7: the rule. The signs lie flat ──
  const mark = place(R, .5, sign(['1921 ✓'], 1.8, .7, 0, '#1E7A4C', WHITE), .1), rule = place(R, -2.1, sign(['MARATHON', '42.195 KM', '26.2 MILES'], 5.4, 3.9), .08); box(RIM, [5.4, 3.5, .08], [R, 1.7, .08]); mark.rotation.x = rule.rotation.x = -Math.PI / 2; show(mark, STAMP);
  const stamp = group('stamp', box('#8A5A36', [1.9, .8, .3], [0, 0, .15]), box('#C99A66', [.2, .2, .7], [0, 0, .6]), ball(.2, { color: '#C99A66', at: [0, 0, .98] })); for (const [t, x, z] of [[Y1921 + .2, 0, .55], [STAMP - .15, 0, .85], [STAMP, 0, .15], [STAMP + .3, 0, .15], [STAMP + .7, 1.75, .15]]) key(stamp, 'location', t, [R + x, .5, z]);
  place(R, 1.12, lin, .12); pose(lin, 0, 'grab', 0); look(lin, Y1921 + .3, 0, -16); for (const [limb, x] of [['hand.L', .16], ['hand.R', -.16]]) reach(lin, limb, -1, STAMP + .3, stamp, { at: [x, .06, .92] }); win(lin, STAMP + .4); sfx(STAMP, 'thud', 1); shake(STAMP, .1); dust(STAMP, [R, .2, .2], .8);

  // ── 8: who is to blame ──
  put(hero, BLAME, [E - 1.2, 4.45, LAND]); pose(hero, BLAME, 'idle', 0); face(hero, BLAME, 'sad', 0); pose(hero, BLAME + .5, 'point', .2, true); hop(castle, T('a8', 'castle') + .15, .18);
  put(hero, LAST, [F, 1.2, LAND]); run(hero, [[F, 1.2], [F, -3.5]], LAST, OVER, 0, .27); face(hero, LAST, 'sleepy', 0); win(hero, OVER); hop(hero, OVER + .57); pose(hero, OVER + 1.2, 'wave'); debris(OVER, [F, -2.4, 1.8], 1.6, 24, YELLOW); sfx(OVER, 'sparkle');

  // ── camera: [start, map, eye, look, eye at the end, look at the end, whip]. Every shot ends where the next one starts ──
  // Vertical: at lens 34 you see 0.6 m of width per metre of distance. Look a little below the subject, the caption needs the space
  [[0, F, [.5, -7.4, 1.9], [0, 0, 1.3]],
  [JUMP - .02, F, [.3, -9.4, 1.9], [0, -2, 1.25], [-.4, -10.4, 2.2]],
  [LEGEND, 0, [.6, -12, 15.5], [0, -.3, 0], [1.6, -8, 12], [.7, .8, 0]],
  [RAN, 0, [2.9, -.6, 2.5], [2.5, 4.8, .7], [.9, -8, 2.7], [.6, -1.4, .7]],
  [ATHENS - .15, 0, [-.7, -13, 3], [-1, -4.6, .9]],
  [DROP - .05, 0, [-.6, -13.2, 3.8], [-.9, -4.9, .5]],
  [AD - .08, 0, [-.9, -14, 2.9], [-.6, -4.6, .9]],
  [Y1896, 0, [1.6, -1.2, 2], [2.4, 5.2, .75], , , true],
  [RACE, 0, [5.6, -4.5, 5.5], [2.7, 3, .3], [4.4, -7.5, 5], [1.7, -.2, .3]],
  [FORTY - .5, 0, [1.6, -14, 10], [.7, -4.4, 0], [1.2, -13, 6.5], [.9, -5.2, .4]],
  [Y1908, E, [0, -14, 16], [0, -2.8, 0], [0, -10, 12.5], [.2, -.6, 0]],
  [CASTLE - .05, E, [.8, -3, 2.6], [.4, 6, 1.3]],
  [LEAVE + .1, E, [3.4, -4.6, 5.2], [1, 3, .3], [3, -11, 5], [1, -3.2, .3]],
  [BOX - .1, E, [1.6, -14.8, 5.6], [0, -5.6, .8]],
  [MILES - .1, E, [.2, -14.8, 3.2], [.15, -5, 1.2]],
  [Y1921, R, [1.6, -10, 7.6], [.1, -1.9, 0], [1, -9.6, 7.6], , true],
  [STAMP + .4, R, [0, -9.4, 7], [0, -2, 0], [0, -10.4, 7.4]],
  [BLAME, E, [.2, -3, 2], [.1, 6, 1.45], , , true],
  [LAST, F, [1.6, -10, 2], [0, -2.6, 1.2], [.8, -10.2, 2]],
  [OVER, F, [0, -10.4, 1.9], [0, -3.4, 1.25]]].forEach(([t, map, eye, to, toEye, toLook, whip], i, all) => { const [a, b, c, d] = [eye, to, toEye, toLook].map(v => v && shift(map, [v])[0]); shot(t, all[i + 1]?.[0] ?? EP.length, a, b, { toEye: c, toLook: d, whip, lens: 34 }); });

  for (const [t, t1, title] of [[LEGEND, Y1896, 'LEGEND · 490 BC'], [Y1896, Y1908, '1896 · ATHENS'], [Y1908, Y1921, '1908 · LONDON'], [Y1921, BLAME, '1921 · THE RULE']]) text(t, t1, title, { y: .72, size: .036, color: YELLOW });
  for (const [id, hot, color] of [['a1', '42.195'], ['a2', 'Legend Marathon Athens'], ['a3', 'dropped dead', RED], ['a4', '40 kilometers', BLUE], ['a5', 'Windsor Castle'], ['a6', '26.2 miles'], ['a7', 'the rule', BLUE], ['a8', 'castle']]) say(id, hot, color);
}
```

## paper.js (imported by scene.js)

```js
// Paper tools for the style "Paper Atlas": copy this file next to your own scene.js. The kit's functions (block, toon, key ...) are there by themselves.
export const RIM = '#FFF8EA', CUT_RED = '#E2483D', GREEN = '#6FA06A', LAND = .16;                  // LAND: top of the first layer, where everybody runs
export const path = p => new THREE.CatmullRomCurve3(p.map(([x, y, z = LAND]) => new THREE.Vector3(x, y, z)));
export const curve = (p, closed = true) => { const c = path(p); c.closed = closed; return c.getSpacedPoints(90).map(v => [v.x, v.y]); };
export const shift = (map, p) => p.map(([x, ...rest]) => [x + map, ...rest]);                    // from the middle of a map to the table
export const place = (x, y, o, z = LAND, size = 1) => { if (Array.isArray(o)) o = group('model', ...o); o.position.set(x, y, z); o.scale.setScalar(size); return o; };
export const box = (color, size, at) => block(size, { color, at });

/** A flat layer with a white cut edge. Thinner than 0.16 m it throws no shadow */
export function paper(points, color, z = 0, thick = LAND) {
  const cut = new THREE.Shape(points.map(p => new THREE.Vector2(...p)));
  const sheet = (depth, bevelSize, c) => new THREE.Mesh(new THREE.ExtrudeGeometry(cut, { depth, bevelEnabled: bevelSize > 0, bevelSize, bevelThickness: .002, bevelSegments: 1 }), toon(c));
  return place(0, 0, [sheet(thick, 0, color), sheet(thick * .7, .06, RIM)], z);
}
/** The same, standing up. y puts one cut-out behind the other */
export const standing = (points, color, y = 0) => { const o = place(0, y, paper(points, color, 0, .07), 0); o.rotation.x = Math.PI / 2; return o; };
/** A sign with printed lines, its middle at height z */
export function sign(lines, w, h, z = 0, color = RIM, ink = INK) {
  const c = document.createElement('canvas'), g = c.getContext('2d'), row = 1024 * h / w / lines.length; c.width = 1024; c.height = row * lines.length; g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach((l, i) => { g.font = '700 100px Inter'; g.font = `700 ${Math.min(row * .8, 92000 / g.measureText(l).width)}px Inter`; g.fillText(l, 512, row * (i + .54)); });
  const map = new THREE.CanvasTexture(c), print = place(0, -.045, new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map, transparent: true })), z); map.colorSpace = THREE.SRGBColorSpace; print.rotation.x = Math.PI / 2;
  return group('sign', box(color, [w, .08, h], [0, 0, z]), print);
}
export const stick = z => box('#B98A5A', [.08, .06, z], [0, .06, z / 2]);
export function popUp(o, t) { show(o, t); key(o, 'rotation', t, [-88, 0, 0], 'BACK'); key(o, 'rotation', t + .42, [0, 0, 0]); sfx(t, 'pop', .6); }
/** At second t somebody is at a new place, without a slide */
export function put(o, t, at) { for (const [k, v] of [['location', at], ['rotation', [0, 0, 0]]]) { key(o, k, t - .002, now(o, k, t - .002)); key(o, k, t, v); } }
/** Paper dashes that appear one after the other */
export function trail(points, t0, t1, color = CUT_RED) {
  const c = path(points), n = Math.round(c.getLength() / .42);
  return Array.from({ length: n }, (_, i) => { const u = (i + .5) / n, d = c.getTangentAt(u), dash = block([.27, .15, .1], { color, at: c.getPointAt(u), rot: [0, 0, Math.atan2(d.y, d.x) * 57.3] }); popIn(dash, t0 + (t1 - t0) * u, .22, ''); return dash; });
}
/** Run along the same points; walk() only knows straight lines. side: metres beside the line */
export function run(o, points, t0, t1, side = 0, step = .2) {
  const c = path(points), n = 2 * Math.round((t1 - t0) / step); let a = 0;
  for (let i = 0; i <= n; i++) {
    const t = t0 + (t1 - t0) * i / n, p = c.getPointAt(i / n), d = c.getTangentAt(i / n), b = Math.atan2(d.x, -d.y) * 57.3; a = b + 360 * Math.round((a - b) / 360);          // always turn the short way
    key(o, 'location', t, [p.x - d.y * side, p.y + d.x * side, p.z + i % 2 * .09], 'LINEAR'); key(o, 'rotation', t, [9, 0, a], 'LINEAR'); if (i % 2) { pose(o, t, 'walk', step * .95, i % 4 > 1); sfx(t, 'step', .25); }
  }
}
export function win(o, t) { key(o, 'rotation', t + .2, [0, 0, 360 * Math.round(now(o, 'rotation', t)[2] / 360)]); pose(o, t + .2, 'cheer'); face(o, t + .1, 'happy'); hop(o, t + .15); }
/** Captions above the bottom 20 percent and at most 760 of 1080 pixels wide, so the buttons of the app cover nothing */
export function say(id, hot, color) {
  const w = words(id), g = document.createElement('canvas').getContext('2d'); g.font = '700 100px Inter';
  for (let i = 0, n; i < w.length; i = n) { let s = w[i][0]; n = i + 1; while (n < w.length && !/[.,:!?]$/.test(s) && `${s} ${w[n][0]}`.length < 13) s += ' ' + w[n++][0]; caption(w[i][1], w[n]?.[1] ?? w[n - 1][2] + .3, s, { y: -.42, size: Math.min(.05, 32 / g.measureText(s.toUpperCase()).width), hot, color }); }
}
```
