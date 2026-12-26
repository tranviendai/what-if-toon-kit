# Example: inside-volcano

A cutaway that explains how something works. Learn the pattern, do not copy the story.

## script.json

```json
{
  "title": "What is inside a volcano?",
  "style": "Inside Out",
  "size": [1920, 1080],
  "length": 29.0,
  "music": "sneaky",
  "voice_id": "",
  "voice_model": "eleven_flash_v2_5",
  "lines": [
    {"id": "a1", "at": 0.2, "text": "This mountain needs to burp."},
    {"id": "a2", "at": 3.0, "text": "Cut it open. Deep below: melted rock."},
    {"id": "a3", "at": 6.6, "text": "That is magma. It can top 2,000 degrees."},
    {"id": "a4", "at": 10.2, "text": "It is lighter than solid rock, so it rises."},
    {"id": "a5", "at": 13.4, "text": "Near the top, gas bubbles grow. Like shaken soda."},
    {"id": "a6", "at": 17.2, "text": "But the pipe is plugged. Pressure builds..."},
    {"id": "a7", "at": 20.8, "text": "BOOM! Now it is called lava."},
    {"id": "a8", "at": 24.0, "text": "Lava and ash add a new layer. Marshmallow? Well done."}
  ]
}
```

## scene.js

```js
// "What is inside a volcano?" An "Inside Out" film for the browser way: one big cutaway built from simple shapes.
// The volcano is cut at y = 0 and the camera looks straight at the cut, so everything important lies flat in front of us.
// Every moment hangs on a spoken word through T('line', 'word'), so a new voice moves the pictures too.
export default async function () {
  begin('day');
  const NOON = { sun: [-.6, -.8, .75], lit: [1, 1, 1], shade: [.62, .60, .80] }, FIRE = { sun: [-.6, -.8, .75], lit: [1.12, .96, .84], shade: [.60, .48, .68] };
  light({ ...NOON, around: [0, 0, 2], range: 11 });                                             // `around` keeps the shadows on the volcano wherever the camera goes

  // ── moments ──
  const BURP = T('a1', 'needs'), CUT = T('a2', 'Cut'), DEEP = T('a2', 'Deep'), SEEN = T('a2', 'rock'), MAGMA = T('a3'), HOT = T('a3', 'top');
  const RISE = T('a4', 'solid'), HALFWAY = T('a4', 'rises') + .3, BUBBLES = T('a5', 'gas'), SODA = T('a5', 'Like'), FIZZ = T('a5', 'soda');
  const PLUG = T('a6'), STOMP = T('a6', 'plugged'), PRESS = T('a6', 'Pressure'), BOOM = T('a7', 'BOOM'), RIDE = BOOM + .75, LAVA = T('a7', 'called') + .25;
  const COOL = T('a8', 'Lava'), ASH = T('a8', 'ash'), LAND = T('a8', 'Marshmallow') - .1, WELL = T('a8', 'Well'), DONE = T('a8', 'done'), END = EP.length;

  // ── tools for this film ──
  const random = (i, k = 1) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };      // looks like chance, but is the same every time
  /** A flat plate, seen from the front. points: [x, z]. front: the y of its face, a smaller number is closer to the camera */
  const slab = (points, color, front = 0, depth = .3, line = .02) => {
    const shape = new THREE.Shape(points.map(p => new THREE.Vector2(...p)));
    const geometry = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false }).rotateX(Math.PI / 2).translate(0, front + depth, 0);
    return outline(new THREE.Mesh(geometry, toon(color)), line);
  };
  const mirror = side => [...side.map(([x, z]) => [-x, z]), ...[...side].reverse()];           // the right half of a shape -> the whole shape
  const wave = (z, n) => Array.from({ length: 41 }, (_, i) => [i - 20, z + .16 * Math.sin(i * .8 + n * 2) + .09 * Math.sin(i * 1.9 + n)]);

  // ── the landscape ──
  const GRASS = '#79C267';
  block([80, 40, .3], { at: [0, 20.02, -.15], color: GRASS, bevel: 0 });
  for (const [x, y, r] of [[-19, 30, 9], [-7, 34, 7], [12, 33, 8], [23, 29, 9]]) ball(r, { at: [x, y, -.5], color: '#A5D79A', scale: [1.3, .5, .55] });
  const tree = (x, y, s) => { tube(.13 * s, .7 * s, { at: [x, y, .35 * s], color: '#7A5236', line: .015 }); for (let i = 0; i < 2; i++) tube((.75 - i * .2) * s, 1.1 * s, { r2: .05, at: [x, y, (1.1 + i * .6) * s], color: '#3F9468', line: .015 }); };
  for (const [x, y, s] of [[-7.6, 3, 1.1], [-9.4, 5, 1.4], [-11.6, 3.4, 1.2], [8.8, 5.4, 1.3], [10.6, 3.4, 1.1], [12.6, 6, 1.5], [-5.6, 9, 1.4], [6.4, 10, 1.4]]) tree(x, y, s);
  for (const [x, z, s] of [[-7, 7.6, 2], [6.5, 8.6, 2.4], [-12, 9.6, 2.6], [13, 6.6, 2]]) { const c = await use('cloud', { at: [x, 14, z], size: s }); move(c, 0, END, [x + 1.6, 14, z]); }

  // ── the volcano ──
  const TOP = 5, VENT = 4.5, PIPE = .42;                                                       // rim, crater floor, half the width of the pipe
  const SLOPE = [[5.3, 0], [4.1, .7], [3.1, 1.8], [2.4, 3.2], [1.95, 4.7], [1.8, TOP], [.95, TOP], [.72, VENT]];             // half of its outline: [radius, height]
  /** Half of the mountain, turned around its middle: green foot, purple rock, dark burnt top */
  const half = front => [['#6DB065', SLOPE.slice(0, 2)], ['#8A76A8', SLOPE.slice(1, 4)], ['#5E4A72', [...SLOPE.slice(3), [0, VENT]]]].map(([color, line]) =>
    outline(new THREE.Mesh(new THREE.LatheGeometry(line.map(p => new THREE.Vector2(...p)), 48, front ? -Math.PI / 2 : Math.PI / 2, Math.PI).rotateX(Math.PI / 2), toon(color)), .02));
  const front = group('front', half(true), block([80, 40, .3], { at: [0, -20, -.15], color: GRASS, bevel: 0 }));
  for (const [a, h, s] of [[-40, 1.6, .3], [25, 1.1, .36], [-12, 2.4, .22], [48, 2.2, .24], [8, 3.1, .18]]) { const r = 5.0 - h * 1.05 + h * h * .1, w = a * Math.PI / 180; front.add(ball(s, { at: [Math.sin(w) * r, -Math.cos(w) * r, h], color: '#6F5C8C', scale: [1.2, 1, .8], line: .015, seg: 10 })); }
  group('back', half(false));

  // the cut: old ground below, layers of lava (dark) and ash (light) above. Each plate lies a little in front of the last one
  const section = group('section');
  ['#A8674C', '#8E5148', '#743F47', '#5A3044'].forEach((color, i) => section.add(slab([...wave(-.22 - i * 1.25, i), [20, -12], [-20, -12]], color, -.04 * i)));
  section.add(slab([...wave(-.26, 0), [20, 0], [-20, 0]], GRASS, -.05, .2, 0));
  for (const [x, z, s, color] of [[-5.4, -1, .3, '#C98B6B'], [4.9, -1.9, .36, '#B5746A'], [-6.2, -3, .42, '#9A5C62'], [6.6, -.9, .24, '#C98B6B'], [-3.6, -4.9, .4, '#7E4B5E'], [5.6, -4.2, .46, '#7E4B5E']]) section.add(ball(s, { at: [x, -.16, z], color, scale: [1.3, .2, .8], line: .015, seg: 12 }));
  ['#5E4A72', '#E3B98A', '#6B5480', '#F0CB9C', '#5E4A72', '#E3B98A'].forEach((color, i) => {
    const k = 1 - i * .13, high = 1 - i * .055; section.add(slab(mirror([...SLOPE.slice(0, 6).map(([r, z]) => [r * k + .02 * i, z * high]), ...(i ? [] : SLOPE.slice(6))]), color, -.06 - .035 * i, .3, .014));
  });
  section.add(slab(mirror([[PIPE + .1, -1.6], [PIPE + .1, 4.1], [.72, VENT]]), '#3A2238', -.28, .1));                         // the pipe, still empty

  // two more layers wait behind the cut. They have the size of the mountain and grow a little in line 8
  const crust = [['#4E3C62', 1.05, COOL], ['#F0CB9C', 1.10, ASH]].map(([color, big, t], i) => { const s = slab(mirror(SLOPE), color, .06 + .06 * i, .2); section.add(s); key(s, 'scale', t, [.97, 1, .97]); key(s, 'scale', t + .8, [big, 1, big]); hide(s, 0); show(s, t); return s; });

  // the magma chamber: a dark pocket, a glowing filling and slow lighter drops in it
  const pocket = (a, b) => Array.from({ length: 48 }, (_, i) => { const w = i / 48 * Math.PI * 2, r = 1 + .06 * Math.sin(w * 3 + 1) + .04 * Math.sin(w * 5); return [Math.cos(w) * a * r, -2.9 + Math.sin(w) * b * r]; });
  section.add(slab(pocket(3.3, 1.5), '#3A2238', -.29, .1), glow(slab(pocket(3.1, 1.32), '#FF6A2B', -.31, .1, 0), 1.05));
  for (let i = 0; i < 9; i++) {
    const drop = glow(ball(.16 + .14 * random(i), { color: i % 2 ? '#FFB02E' : '#FF8A33', scale: [1.3, .2, 1] }), 1.1), x = -2.2 + i * .55; section.add(drop);
    for (let t = 0, n = 0; t <= END; t += 1.1, n++) key(drop, 'location', t, [x + .15 * Math.sin(n + i), -.33, -2.95 + .55 * Math.sin(n * 1.3 + i * 2)]);
  }

  // Burpy, the drop of magma who goes all the way up. The column below him grows with him
  const column = glow(block([PIPE * 2, .1, 1], { color: '#FF6A2B', bevel: 0 }), 1.05); column.geometry.translate(0, 0, -.5);   // now its top is its zero point
  const face3d = eyes({ at: [0, -.26, .12], gap: .17, r: .12 }), smile = ring(.1, .025, { color: INK, at: [0, -.27, -.1], rot: [-90, 0, 0], partOf: .5 });
  const burpy = group('burpy', glow(ball(.5, { color: '#FF8A33', scale: [1, .5, 1], line: .025 }), 1.1), face3d, smile);
  const HOME = -2.7, HIGH = 3.5, path = [[0, HOME], [RISE, HOME], [HALFWAY, 1.2], [BUBBLES + .2, 2.7], [PLUG, HIGH]];
  for (let t = STOMP, n = 0; t < BOOM - .1; t += .18, n++) path.push([t, HIGH + (n % 2 ? .12 : 0)]);                            // he pushes against the plug
  path.push([BOOM, HIGH], [RIDE, 9.05], [LAVA - .05, 9.35]); for (let t = LAVA + .2, n = 0; t < COOL; t += .3, n++) path.push([t, 7.6 + (n % 2 ? .35 : -.25)]);
  path.push([COOL + .1, 7.4], [COOL + 1.2, 4.95], [END, 4.95]);
  for (const [t, z] of path) { key(burpy, 'location', t, [0, -.6, z]); key(column, 'location', t, [0, -.38, z]); key(column, 'scale', t, [1, 1, z - HOME + .1]); }
  section.add(column, burpy);
  for (const t of [.4, 1.2, 4.2, 5, 5.8, 9.1, 9.8].filter(t => t < RISE)) squash(burpy, t, .08, .6);                              // he breathes, so he never stands still
  for (const pupil of [face3d[1], face3d[3]]) { const [x, y, z] = pupil.position; for (const [t, up] of [[0, 0], [RISE - .2, 0], [RISE, .05], [BOOM, .05], [BOOM + .1, 0]]) key(pupil, 'location', t, [x, y, z + up]); }
  key(smile, 'rotation', PLUG, [-90, 0, 0]); key(smile, 'rotation', STOMP, [90, 0, 0]); key(smile, 'rotation', BOOM - .02, [90, 0, 0]); key(smile, 'rotation', BOOM + .1, [-90, 0, 0]);   // the smile turns over

  // gas bubbles in the pipe: they start small and grow on their way up
  for (let i = 0; i < 70; i++) {
    const t = BUBBLES - .8 + i * .09, x = (random(i) - .5) * .56, b = glow(ball(.13, { color: '#FFE9A8', scale: [1, .5, 1], line: .012 })); section.add(b); hide(b, 0); if (t > BOOM - .8) continue;
    key(b, 'location', t, [x, -.52, 1]); key(b, 'location', t + 1, [x * .9, -.52, 2.75]); key(b, 'scale', t, .15); key(b, 'scale', t + .9, .8 + .5 * random(i, 2)); key(b, 'scale', t + 1, .01); show(b, t); hide(b, t + 1);
  }

  // the plug: hard rock that closes the pipe. It trembles, then it flies
  const plug = tube(.62, .5, { color: '#7C7591', r2: .7, line: .025, bevel: .08, seg: 9 }), PLUG_Z = VENT - .1, STAND = .25;       // STAND: from the middle of the plug to its top
  const lift = [[0, 0]]; for (let t = PRESS, n = 0; t < BOOM - .05; t += .09, n++) lift.push([t, n % 2 ? .02 + .07 * (t - PRESS) / (BOOM - PRESS) : 0]); lift.push([BOOM, 0], [RIDE, 5.4], [LAVA, 5.8]);
  for (const [t, z] of lift) key(plug, 'location', t, [0, -.05, PLUG_Z + z]); turn(plug, RIDE, LAVA, 14, 1); hide(plug, LAVA);

  // ── the camper ──
  const kid = await use('hoodie_kid', { at: [1.38, .3, TOP], turn: -38, size: .8 });
  /** A stick with a marshmallow at its left end. Its zero point is the handle, so hold() puts that into the hands */
  const stickWith = color => group('stick', tube(.022, 1.35, { color: '#8A5A36', at: [-.6, 0, 0], rot: [0, 90, 0], line: .008 }), tube(.11, .2, { color, at: [-1.28, 0, 0], rot: [0, 90, 0], line: .012, bevel: .05 }));
  const stick = stickWith('#FFF6E8'); stick.rotation.y = -.12; hold(stick, kid, 0, SODA - .02); hide(stick, SODA);
  pose(kid, 0, 'grab', 0); face(kid, 0, 'happy');

  // ── 1: "This mountain needs to burp." ──
  look(kid, .35, 6, -12); hop(kid, BURP + .1, .3); face(kid, BURP + .1, 'surprised', .05); look(kid, BURP + .7, 10, -25); shake(BURP, .10, .7); sfx(.1, 'thud', .5); sfx(BURP, 'wahwah', .6);
  for (let i = 0; i < 4; i++) dust(BURP + i * .16, [0, -.2, TOP - .1 + i * .3], .6, 9, '#D8D2E4');
  blink(kid, BURP + 1);

  // ── 2: "Cut it open. Deep below: melted rock." ──
  hide(section, 0); show(section, CUT - .02); move(front, CUT, CUT + .7, [-30, -2, 0], { how: 'FALL' }); hide(front, CUT + .7);
  flash(CUT, .2, WHITE, .7); sfx(CUT, 'swipe'); look(kid, CUT + .1, 20, -35); sfx(DEEP - .1, 'drop', .6);
  text(SEEN, MAGMA, 'MAGMA CHAMBER', { x: .54, y: .66, size: .08 }); arrow(SEEN, MAGMA, .42, .14, { angle: 240, size: .18, color: YELLOW });

  // ── 3: "That is magma. It can top 2,000 degrees." ──
  hop(burpy, MAGMA + .15, .3, 2, .4); sfx(MAGMA + .15, 'boing', .5);
  counter(HOT, T('a3', 'degrees'), 0, 2000, { y: .66, size: .2, hold: T('a4') - T('a3', 'degrees'), form: v => Math.round(v).toLocaleString('en-US') + ' °F' });

  // ── 4: "It is lighter than solid rock, so it rises." ──
  sfx(RISE, 'riser', .5); arrow(RISE, HALFWAY, .24, .3, { angle: 90, size: .26, color: YELLOW });

  // ── 5: "Near the top, gas bubbles grow. Like shaken soda." ── the kid shows it with a bottle
  for (let i = 0; i < 6; i++) sfx(BUBBLES + i * .2, 'pop', .3);
  const soda = group('soda', tube(.13, .3, { color: '#E8413A', line: .01 }), tube(.135, .1, { color: WHITE }), tube(.13, .14, { r2: .05, at: [0, 0, .21], color: '#E8413A', line: .01 }), tube(.055, .06, { at: [0, 0, .3], color: YELLOW, line: .008 }));
  const chest = t => [1.14, -.06, TOP + .37 + (t > SODA && t < FIZZ ? .10 * Math.sin((t - SODA) * 30) : 0)];                   // the hands go up and down until the bottle bursts
  for (const [limb, side] of [['hand.L', 1], ['hand.R', -1]]) reach(kid, limb, SODA, PLUG - .05, t => { const [x, y, z] = chest(t); return [x + side * .10, y - side * .07, z]; }, { blend: .1 });
  hold(soda, kid, SODA, PLUG); hide(soda, 0); show(soda, SODA); hide(soda, PLUG); face(kid, SODA, 'smirk'); face(kid, FIZZ, 'surprised', .05); look(kid, FIZZ + .1, 0, 14);
  for (let i = 0; i < 4; i++) sfx(SODA + i * .18, 'tick', .4); sfx(FIZZ, 'whoosh', .7);
  for (let i = 0; i < 26; i++) {                                                               // the foam: up and out, then down
    const t = FIZZ + i * .025, f = ball(.05 + .05 * random(i), { color: '#FFF4E0', line: .006, seg: 12 }), dx = (random(i, 2) - .8) * .9, up = .5 + .6 * random(i, 3); hide(f, 0); show(f, t); hide(f, Math.min(t + .6, PLUG - .03));
    key(f, 'location', t, [1.14, -.06, TOP + .73], 'QUAD_OUT'); key(f, 'location', t + .25, [1.14 + dx * .6, -.12, TOP + .73 + up], 'FALL'); key(f, 'location', t + .6, [1.14 + dx, -.2, TOP + .5]);
  }

  // ── 6: "But the pipe is plugged. Pressure builds..." ── the kid stands on the worst place in the world
  walk(kid, PLUG - .02, STOMP - .1, [0, -.05, PLUG_Z + STAND], .2); face(kid, PLUG, 'neutral');
  hop(kid, STOMP, .2, 2, .34); face(kid, STOMP, 'happy'); sfx(STOMP + .3, 'thud', .6); sfx(STOMP + .64, 'thud', .6);
  for (const [t, z] of lift.slice(1)) key(kid, 'location', t + (t === PRESS ? .02 : 0), [0, -.05, PLUG_Z + STAND + z]);           // from here he moves with the plug
  look(kid, PRESS + .15, 0, -30); face(kid, PRESS + .2, 'neutral'); pose(kid, PRESS + .8, 'crouch', .3); look(kid, PRESS + 1, 0, -20); face(kid, PRESS + 1.1, 'surprised');
  gauge(PRESS, BOOM, 1, { label: 'Pressure' }); sfx(PRESS, 'riser', .6); shake(PRESS + .9, .05, 1);

  // ── 7: "BOOM! Now it is called lava." ──
  shake(BOOM, .3, 1); flash(BOOM, .2, '#FFF3C4', .8); sfx(BOOM, 'hit'); sfx(BOOM + .05, 'whoosh', .8); speedLines(BOOM + .1, LAVA, WHITE, 40, .5);
  shockwave(BOOM + .02, [0, -.8, TOP], 4, .6, WHITE, 2, true); debris(BOOM, [0, -.6, TOP], 1.6, 14, '#7C7591');
  pose(kid, BOOM + .15, 'cheer', .12); face(kid, BOOM, 'surprised', .03); look(kid, RIDE + .15, 25, -10); hide(kid, LAVA);
  sky('day', BOOM); sky('dusk', BOOM + 1.2); light(NOON, BOOM); light(FIRE, BOOM + 1.2);
  text(LAVA, COOL, 'LAVA', { x: .32, y: .62, size: .13 }); text(LAVA + .3, COOL, 'MAGMA', { x: .32, y: -.36, size: .09, color: '#FFB08A' }); sfx(LAVA, 'ding', .5);
  // glowing drops fly out and fall down on both sides
  for (let i = 0; i < 44; i++) {
    const t = BOOM + .1 + i * .075, side = i % 2 ? 1 : -1, far = side * (1.6 + 4.6 * random(i)), high = 7.4 + 2.4 * random(i, 2), y = -.8 - .5 * random(i, 3), b = glow(ball(.10 + .13 * random(i, 4), { color: i % 3 ? '#FF7A2B' : '#FFC23E', line: .015, seg: 16 }));
    hide(b, 0); show(b, t); hide(b, t + 1.35); for (let n = 0; n <= 10; n++) { const u = n / 10, fall = u < .4 ? 1 - (1 - u / .4) ** 2 : 1 - ((u - .4) / .6) ** 2; key(b, 'location', t + 1.35 * u, [far * u, y, u < .4 ? TOP + (high - TOP) * fall : high * fall], 'LINEAR'); }
  }
  // the ash cloud: grey balls that come out of the crater and swell
  for (let i = 0; i < 26; i++) {
    const t = RIDE + .1 + i * .07, w = random(i) * Math.PI * 2, r = 1 + 2.6 * random(i, 2), p = ball(.95 + .5 * random(i, 3), { color: i % 3 ? '#7D7394' : '#968CAB', line: .03, seg: 20 }), x = Math.cos(w) * r, z = 8.6 + Math.sin(w) * r * .45; hide(p, 0); show(p, t);
    key(p, 'location', t, [0, 1, TOP]); key(p, 'location', t + 1, [x, 1.6 + random(i, 4), z]); key(p, 'location', END, [x * 1.7 - 1, 2.4, z + .9]); key(p, 'scale', t, .1); key(p, 'scale', t + 1, 1); key(p, 'scale', END, .75);
  }
  // two lava streams run down the cut edges: a row of drops that appear one after the other
  const down = SLOPE.slice(0, 6).reverse(), along = u => { const k = Math.min(down.length - 2, Math.floor(u * (down.length - 1))), v = u * (down.length - 1) - k; return down[k].map((x, j) => x + (down[k + 1][j] - x) * v); };
  for (const side of [-1, 1]) for (let i = 0; i < 30; i++) { const u = i / 29, [x, z] = along(u), t = RIDE + .1 + u * 1.5, b = glow(ball(.2 + .05 * Math.sin(i * 2), { color: i % 4 ? '#FF6A2B' : '#FFA032', scale: [1.1, .7, .8], line: .012, seg: 16 })); b.position.set(side * x, -.2, z + .05); hide(b, 0); popIn(b, t, .3, ''); hide(b, COOL + .25 + u * .5); }

  // ── 8: "Lava and ash add a new layer. Marshmallow? Well done." ──
  sfx(COOL + .1, 'crunch', .4); sfx(ASH, 'swipe', .5); text(T('a8', 'add'), LAND, 'NEW LAYER', { x: .38, y: .64, size: .1, color: YELLOW }); arrow(T('a8', 'add'), LAND, -.02, .14, { angle: 225, size: .2, color: YELLOW });
  const HOLE = [7.1, .9, 0], ashy = await use('hoodie_kid', { at: HOLE, turn: -20, size: .8 }); for (const p of ['Jacket', 'Hood', 'Trousers', 'Shoes']) colour(ashy, p, p === 'Trousers' ? '#8F8A9C' : '#B9B4C2'); colour(ashy, 'Skin', '#DEDAE2');
  const toast = stickWith('#2E2428'); toast.rotation.y = .30; hold(toast, ashy, 0, END + 1); for (const o of [ashy, toast]) { hide(o, 0); show(o, LAND - .02); }
  key(ashy, 'location', LAND, [7.1, .9, 3.2], 'FALL'); key(ashy, 'location', LAND + .32, HOLE); squash(ashy, LAND + .32, .22, .4); dust(LAND + .32, HOLE, .8, 14, '#CFC9D8'); shake(LAND + .32, .06, .3); sfx(LAND + .32, 'thud');
  pose(ashy, 0, 'cheer', 0); pose(ashy, LAND + .4, 'grab', .2); face(ashy, 0, 'surprised'); face(ashy, LAND + .75, 'neutral'); blink(ashy, LAND + .7, WELL + .1, DONE + 1.1); look(ashy, WELL, 30, 4); face(ashy, DONE, 'happy'); hop(ashy, DONE + .1, .12); look(ashy, DONE + .5, 6, 2);
  sfx(DONE + .1, 'ding', .6); for (let i = 0; i < 3; i++) dust(WELL + i * .55, [5.6, .5, 1.15], .13, 5, '#8F8A9C');           // the marshmallow still smokes
  hop(burpy, DONE + .2, .25, 2, .4);

  // ── camera: a new picture about every two seconds, always straight at the cut ──
  shot(0, BURP, [.2, -8.6, 6.2], [.55, 0, 5.4], { toEye: [.2, -9.4, 6.1], toLook: [.4, 0, 5.1], lens: 34 });
  shot(BURP, CUT, [.2, -10, 6], [.4, 0, 5], { toEye: [.1, -15, 5.2], toLook: [0, 0, 3.6], lens: 34 });
  shot(CUT, DEEP, [0, -17, 4], [0, 0, 3], { toEye: [0, -16, 3.2], toLook: [0, 0, 1.8], lens: 32 });
  shot(DEEP, SEEN, [0, -15, 2], [0, 0, .5], { toEye: [0, -10.5, -2.6], toLook: [0, 0, -3.1], lens: 36 });
  shot(SEEN, MAGMA, [0, -10.5, -2.6], [0, 0, -3.1], { toEye: [0, -9.6, -2.6], toLook: [0, 0, -3], lens: 36 });
  shot(MAGMA, HOT, [.6, -4.8, -2.3], [0, 0, -2.75], { toEye: [.3, -4.2, -2.4], lens: 36 });
  shot(HOT, T('a4'), [0, -8.4, -2.4], [0, 0, -2.7], { toEye: [0, -9.6, -2.4], toLook: [0, 0, -2.7], lens: 36 });
  shot(T('a4'), RISE, [-1.4, -6.6, -2.6], [0, 0, -3], { toEye: [-.9, -6, -2.6], lens: 34 });
  shot(RISE, T('a5'), [0, -9, -1.2], [0, 0, -1.4], { toEye: [0, -9, 1.6], toLook: [0, 0, 1.3], lens: 32 });
  shot(T('a5'), SODA, [0, -7, 2.6], [0, 0, 2.6], { toEye: [0, -4.8, 2.6], toLook: [0, 0, 2.5], lens: 36 });
  shot(SODA, PLUG, [.5, -3.9, 5.9], [1.1, 0, 5.75], { toEye: [.6, -4.4, 6], toLook: [1.1, 0, 5.85], lens: 34, whip: true });
  shot(PLUG, PRESS, [.4, -8.2, 4.8], [.2, 0, 4.2], { toEye: [0, -8.2, 4.7], toLook: [0, 0, 4.2], lens: 34 });
  shot(PRESS, BOOM, [0, -7.4, 4.6], [0, 0, 4], { toEye: [0, -6.2, 4.6], toLook: [0, 0, 4.1], lens: 32 });
  shot(BOOM, RIDE, [0, -13, 5], [0, 0, 5.6], { toEye: [0, -15, 5.6], toLook: [0, 0, 6.8], lens: 30 });
  shot(RIDE, LAVA, [.4, -7.8, 10], [0, 0, 9.8], { toEye: [-.2, -7, 10.4], toLook: [0, 0, 10.1], lens: 32 });
  shot(LAVA, COOL, [0, -21, 4.6], [0, 0, 4.4], { toEye: [0, -18, 4.6], toLook: [0, 0, 4.2], lens: 32 });
  shot(COOL, LAND, [3.4, -11, 3.4], [2.6, 0, 3], { toEye: [3.4, -8.6, 3.2], toLook: [3, 0, 2.8], lens: 34 });
  shot(LAND, WELL, [6.4, -6.6, 1.7], [6.2, 0, 1.3], { toEye: [6.4, -5.6, 1.5], toLook: [6.4, 0, 1.05], lens: 34, whip: true });
  shot(WELL, DONE + .6, [6.6, -3.2, 1.25], [6.6, .9, .85], { toEye: [6.6, -2.7, 1.25], lens: 34 });
  shot(DONE + .6, END, [4.2, -12, 3], [3.5, 0, 2.7], { toEye: [3.9, -13.2, 3.2], toLook: [3.3, 0, 2.9], lens: 34 });

  for (const [id, hot, color] of [['a1', 'burp', YELLOW], ['a2', 'melted rock', YELLOW], ['a3', 'magma 2,000 degrees', YELLOW], ['a4', 'rises', BLUE], ['a5', 'bubbles soda', BLUE], ['a6', 'plugged pressure', RED], ['a7', 'boom lava', RED], ['a8', 'layer done', YELLOW]]) captions(words(id), { hot, color });
}
```
