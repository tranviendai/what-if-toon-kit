# Functions for scene.js, with their options

```js
key(o, path, t, value, how)
/** Ink outline around a mesh, width in metres. Works on any three.js geometry. */
outline(m, width = .008)
/** colour(hero, 'Jacket', '#4C8DF0') changes one part; colour(prop, '#FF8800') paints everything */
colour(o, nameOrColor, next)
/** repaint(robot, '#FFC93A') gives a model a new color but keeps its light and dark parts, its eyes and its screen */
repaint(o, color)
/** sky('day' | 'dusk' | 'night' | 'studio' | 'deep' | 'paper'), with a second: the sky changes then */
sky(name = 'day', t)
tint(color, t = 0)
light({ sun, lit, shade, fog, ...rest } = {}, t = 0)
/** A lamp, up to four: lamp([0, -1, 2], '#FFB45A', 3). Its scale is its power, so key(o, 'scale', t, 0.001) switches it off */
lamp(at_, color = '#FFD9A0', radius = 3, power = .6)
/** Shines by itself, not touched by shadow: glow(ball(.2, {color: '#FFE38A'})) */
glow(o, power = 1.2)
/** Bring a model: const hero = await use('hero', {at: [0, 0, 0], turn: 30, size: 1}). Parts that move: part(cup, 'mug') */
use(id, { at: at_ = [0, 0, 0], turn: turn_ = 0, size = 1, shadow } = {})
part(o, name)
// ───────── moving
move(o, t0, t1, to, { start, how } = {})
/** turn(o, t0, t1, degrees, axis): axis 0 = x, 1 = y, 2 = z (standing up) */
turn(o, t0, t1, degrees, axis = 2)
squash(o, t, amount = .2, dur = .3)
hop(o, t, height = .25, times = 1, dur = .42)
popIn(o, t, dur = .35, sound = 'pop')
hide(o, t, value = true)
show(o, t)
idle(o, t0, t1, amount = .012)
/** Take a pose at second t, moving from the last one during `blend` seconds. Poses are listed in MODELS.md */
pose(o, t, name, blend = .22, mirror = false)
/** Turn only the head, in degrees: side > 0 is its own left, up > 0 looks up. A later pose() resets it */
look(o, t, side = 0, up = 0, blend = .2)
walk(o, t0, t1, to, step = .34, carry = false)
face(o, t, name, blend = .09)
blink(o, ...times)
/** Mouth moves on words: talk(robot, words('a5')) */
talk(o, list)
reach(o, limb, t0, t1, to, { at: at_ = [0, 0, 0], blend = .25 } = {})
/** From t0 to t1 the prop stays in the hands ('both', 'L' or 'R'). Tilt it with turn(prop, t0, t1, degrees, 0) */
hold(prop, o, t0, t1, { hand = 'both', at: at_ = [0, 0, 0] } = {})
/** One camera shot: shot(t0, t1, eye, look, {toEye, toLook, lens, toLens, whip}). It always drifts a little. */
shot(t0, t1, eye, look_, { toEye, toLook, lens = 35, toLens, whip = false } = {})
shake(t, power = .12, dur = .45)
text(t0, t1, body, { x = 0, y = 0, size = .1, color = WHITE } = {})
/** ALL CAPS words; words in `hot` get the colour. Two to four words at a time read best. */
caption(t0, t1, body, { hot = '', color = YELLOW, y = EP.size[1] > EP.size[0] ? -.42 : -.70, size = .10 } = {})
/** Word-synced captions: captions(words('a1'), {hot: 'coffee'}) */
captions(list, { per = 3, ...k } = {})
// ───────── effects
sfx(t, name, volume = 1)
flash(t, dur = .12, color = WHITE, power = .85)
dust(t, at_ = [0, 0, 0], size = 1, n = 14, color = '#E9DCC3')
debris(t, at_ = [0, 0, 0], size = 1, n = 10, color = '#6B7183')
/** Rings that run outwards: flat on the ground, or with facing = true turned to the camera */
shockwave(t, at_ = [0, 0, 0], size = 3, dur = .55, color = WHITE, rings = 2, facing = false)
speedLines(t0, t1, color = WHITE, n = 34, inner = .42)
/** Circle around a model, which it follows: focusRing(1, 2, donut); or around a place: focusRing(1, 2, [.3, .1]) */
focusRing(t0, t1, target, { r = .12, color = YELLOW } = {})
/** Bouncing arrow whose tip is at x, y; angle 0 points right, 90 up */
arrow(t0, t1, x, y, { angle = 0, size = .2, color = RED } = {})
counter(t0, t1, from, to, { x = 0, y = .45, size = .16, color = YELLOW, form = v => Math.round(v).toLocaleString('en-US'), hold: rest = 1 } = {})
gauge(t0, t1, value = 1, { x = -.86, y = 0, color = RED, height = .6, label = '' } = {})
ball(r = .5, k = {})
block(size = [1, 1, 1], k = {})
tube(r = .3, height = 1, k = {})
ring(r = .5, thick = .18, k = {})
group(name, ...objs)
eyes({ at: at_ = [0, -.5, .3], gap = .16, r = .05, look: lk = [0, 0] } = {})
begin(name = 'day')
/** Second at which a line, or a word in it, is spoken. Hang everything on this. */
T(line, word)
```
