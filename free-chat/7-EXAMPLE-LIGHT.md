# Example: campfire

Real shadows, lamps, people and hands that touch things. Learn the pattern, do not copy the story.

## script.json

```json
{
  "title": "The forest looked back.",
  "style": "Stick Story",
  "size": [1920, 1080],
  "length": 11.0,
  "music": "sneaky",
  "voice_id": "",
  "voice_model": "eleven_flash_v2_5",
  "lines": [
    {"id": "a1", "at": 0.4, "text": "Kofi made hot chocolate."},
    {"id": "a2", "at": 3.4, "text": "Then it got dark."},
    {"id": "a3", "at": 6.4, "text": "And the forest looked back."}
  ]
}
```

## scene.js

```js
// A small example of light and hands in the browser way: light, lamp, glow, reach, and people who act like the hero.
export default async function () {
  begin('dusk'); tint([1, 1, 1], 0);

  // moments
  const GIVE = T('a1', 'hot'), DARK = T('a2', 'dark'), LOOK = T('a3', 'looked'), SCARED = T('a3', 'back') + .35;

  // the light: evening sun, then night. fog hides the far trees
  light({ sun: [-.8, -.4, .5], lit: [1.15, .98, .82], shade: [.52, .46, .68], fog: '#F0A982', fogAt: [7, 17], range: 5 });
  light({ sun: [-.8, -.4, .5], lit: [1.15, .98, .82], shade: [.52, .46, .68], fog: '#F0A982' }, DARK - .8);
  light({ sun: [.5, -.5, .8], lit: [.36, .42, .74], shade: [.17, .19, .40], fog: '#1B2350' }, DARK + .6); sky('night', DARK + .6); sky('dusk', DARK - .8);

  // the place
  block([60, 60, .2], { at: [0, 18, -.1], color: '#5E9B62', bevel: 0 });
  const tree = (x, y, s) => { tube(.16 * s, .9 * s, { at: [x, y, .4 * s], color: '#7A5236', line: .015 }); for (let i = 0; i < 3; i++) tube((1.1 - i * .27) * s, 1.1 * s, { r2: .05, at: [x, y, (1.25 + i * .62) * s], color: '#2F7D5B', line: .015 }); };
  for (const [x, y, s] of [[-3.9, 2.6, 1.2], [-2.2, 4.4, 1.4], [-.4, 5.6, 1.5], [1.5, 4.6, 1.3], [3.6, 3.0, 1.3], [-5.4, 5.5, 1.6], [5.6, 6, 1.7], [3.2, 7.5, 1.7], [-3.4, 8, 1.8]]) tree(x, y, s);
  for (const x of [-.74, .74]) tube(.2, .8, { at: [x, .18, .2], rot: [0, 90, 0], color: '#8A5A36', line: .01 });                 // two logs to sit on

  // the fire: three glowing shapes and one lamp
  for (let i = 0; i < 8; i++) ball(.1, { at: [Math.cos(i * .785) * .36, -.35 + Math.sin(i * .785) * .32, .05], color: '#8C93AE', line: .008 });
  const fire = group('fire', ...[['#FF6A2B', .2, 0], ['#FFB02E', .14, -.05], ['#FFF0A0', .08, -.1]].map(([color, r, y]) => glow(ball(r, { color, at: [0, y, r], scale: [1, .6, 1.5] }))));
  const warm = lamp([0, -.45, .7], '#FF9A4A', 4.2, .15); fire.position.set(0, -.35, .03);
  for (let t = 0; t < EP.length; t += .12) { const n = Math.round(t / .12); key(fire, 'scale', t, [1 + .07 * Math.sin(n * 2.1), 1, 1 + .16 * Math.sin(n * 1.7)]); key(warm, 'scale', t, (t < DARK ? .15 : .95) + .04 * Math.sin(n * 2.3)); }

  // two people with poses, faces and hands
  const kofi = await use('kofi', { at: [-.74, .05, .2], turn: 34 }), maya = await use('maya', { at: [.74, .05, .2], turn: -34 }), mug = await use('face_mug', { size: 1.1 });
  for (const o of [kofi, maya]) { pose(o, 0, 'sit', 0); face(o, 0, 'happy'); }
  const MEET = GIVE + .45, from = [-.36, -.42, .74], middle = [0, -.42, .86], to = [.36, -.42, .74]; key(mug, 'location', 0, from); move(mug, GIVE, MEET, middle); move(mug, MEET + .2, MEET + .65, to);
  reach(kofi, 'hand.L', -1, MEET + .15, mug, { at: [-.09, .02, .06] });                       // his hand stays on the mug while it travels
  reach(maya, 'hand.R', MEET, EP.length + 1, mug, { at: [.02, -.03, .0], blend: .4 }); reach(maya, 'hand.L', MEET + .6, EP.length + 1, mug, { at: [.13, .03, .06], blend: .4 });       // she takes it with one hand, then with both
  look(kofi, .1, 8, -6); look(maya, .1, -14, -6); look(maya, GIVE + .9, -4, -14); face(maya, GIVE + 1, 'happy'); sfx(GIVE, 'swipe', .5); sfx(GIVE + .8, 'ding', .4);
  face(kofi, DARK, 'neutral'); face(maya, DARK + .2, 'neutral'); look(kofi, DARK + .1, -20, 16); look(maya, DARK + .2, 20, 16); sfx(DARK - .2, 'riser', .4);

  // eyes between the trees. They glow, so the night does not touch them
  [[-1.9, 2.2, .7], [-1.5, 3, 1.9], [.05, 3.2, 2.1], [0, 2.4, .8], [1.9, 2.2, .9]].forEach(([x, y, z], i) => { const e = group('eyes', ...[-.16, .16].flatMap(s => [glow(ball(.12, { color: '#FFE66B', at: [s, 0, 0] })), ball(.055, { color: INK, at: [s, -.1, 0] })])); e.position.set(x, y, z); popIn(e, LOOK + i * .14, .3, 'pop'); });
  for (const o of [kofi, maya]) { face(o, SCARED, 'surprised', .05); squash(o, SCARED, .1); } pose(kofi, SCARED, 'sit_cheer', .15); look(kofi, SCARED + .1, -50, 10); look(maya, SCARED + .1, 50, 10); shake(SCARED, .05, .4); sfx(SCARED, 'boing', .7);

  // camera
  shot(0, DARK - .7, [-.5, -4.6, 1.35], [0, 0, .95], { toEye: [.2, -3.9, 1.2], toLook: [0, 0, .92], lens: 34 });
  shot(DARK - .7, LOOK - .2, [.5, -4.9, 1.0], [0, 0, 1.05], { toEye: [-.2, -4.6, 1.05], toLook: [0, 0, 1.12], lens: 32 });
  shot(LOOK - .2, EP.length, [0, -4.4, 1.15], [0, .3, 1.15], { toEye: [0, -5.2, 1.25], toLook: [0, .3, 1.2], lens: 32 });
  captions(words('a1'), { hot: 'hot chocolate' }); captions(words('a2'), { hot: 'dark', color: BLUE }); captions(words('a3'), { hot: 'back' });
}
```
