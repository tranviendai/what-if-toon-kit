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
