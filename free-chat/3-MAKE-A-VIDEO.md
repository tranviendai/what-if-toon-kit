# Make a video

Read rules/STYLE.md first. Then read the example that is closest to the job:

| Example | Shows |
|---|---|
| `videos/robot-coffee/` | a short funny story, two characters, almost every function, both ways |
| `videos/campfire/` | light, shadows, fog, people, hands that touch things (browser way) |
| `videos/inside-volcano/` | a cutaway that explains how something works (browser way) |
| `videos/paper-map/` | a tall film for phones, paper layers, a line that draws itself (browser way) |

## Steps

1. **Idea.** Settle the one question the video answers, the style and the length. Ask only if you cannot guess. For more than 20 seconds use the plan-video skill first.
2. **Folder.** `python3 kit/make.py new "Title"`. It copies robot-coffee; `--from=campfire` copies another example, `--tall` makes it 1080x1920 for phones. Replace all of its lines and its scene.
3. **Script.** Write the lines in `script.json`. One line is one thought. Ids are a1, a2, ...
   - `length`: seconds. `at`: earliest start of a line. `gap`: pause after it.
   - `size`: `[1920, 1080]`. `music`: `sneaky`, `warm`, `lofi`, a file in the video folder, or `""`.
4. **Models.** Choose from `MODELS.md`. Build what is missing with the make-model skill.
5. **Draft timing.** `python3 kit/make.py voice NAME --draft`. Silent and free.
6. **Scene.** Write `scene.py` (Blender) or `scene.js` (browser). Only one of them is needed. Delete the other so nobody edits the wrong file.
7. **Preview.** `python3 kit/make.py preview NAME` and look at `out/preview.jpg`. Give your own seconds to check a moment: `preview NAME 3.1,3.3,3.5`. Add `--web` for the browser way when Blender is installed too.
8. **Voice.** Use the add-voice skill. The scene moves with the new timing. Preview again.
9. **Render.** `python3 kit/make.py render NAME` (add `--web`, or `--fast` for a half-size test).
10. **Review.** Use the review-film skill: `python3 kit/make.py look NAME`, fix, render again.

## Scene in short

Metres, Z is up, characters look towards -Y, so the camera usually stands at negative Y. Angles are degrees. Time is seconds.

| What | Blender, `scene.py` | Browser, `scene.js` |
|---|---|---|
| Start | `begin('day')` | the same, inside `export default async function () { }` |
| Bring a model | `use('cup', at=(0, 0, 0), turn=30, size=1)` | `await use('cup', {at: [0, 0, 0], turn: 30, size: 1})` |
| A moving part | `part(cup, 'mug')` | the same |
| Names with two words | `speed_lines`, `focus_ring`, `pop_in` | `speedLines`, `focusRing`, `popIn` |
| Options | `whip=True`, `lens=40` | `{whip: true, lens: 40}` as the last argument |

**When:** `T('a1', 'word')`, `T('a1')`, `end('a1')`, `words('a1')`
**Move:** `move(o, t0, t1, to)`, `turn(o, t0, t1, degrees, axis)`, `hop`, `squash`, `pop_in`, `hide`, `show`, `idle`, `key` for anything else
**Act (`hero`, `hoodie_kid`, `robot`):** `pose(o, t, 'think')`, `walk(o, t0, t1, to)`, `look(o, t, side, up)`, `face(o, t, 'happy')`, `blink`, `talk(o, words('a1'))`, `hold(prop, o, t0, t1)`
**Camera:** `shot(t0, t1, eye, look, ...)`, `shake(t)`
**Effects:** `dust`, `debris`, `shockwave`, `speed_lines`, `flash`, `focus_ring`, `arrow`, `counter`, `gauge`, `sfx(t, 'whoosh')`
**Words:** `captions(words('a1'), hot='key word')`, `text`
**Mood:** `sky(name, t)`, `tint(color, t)` with day, dusk, night, studio, deep, paper

**Change a model:** `colour(kid, 'Jacket', '#E8413A')` and `colour(kid, 'Hood', '#E8413A')` paint one part of `hero` or `hoodie_kid`: `Jacket`, `Hood`, `Trousers`, `Skin`, `Shoes`. `colour(cup, '#FFC93A')` paints a whole model in one flat color. In the browser way `repaint(robot, '#FFC93A')` changes the color but keeps light and dark parts and the face: best for the robot and for props with details. `size` in `use` makes it giant or tiny. The change is only in this video; the library stays as it is.
**Build a small thing:** `ball`, `block`, `tube`, `ring`, `eyes`, then `group('scooter', a, b, c)` to move them as one.

**Only in the Blender way:** `rain(t0, t1, at, size=(4.5, 3))` for a field of rain (half width, half depth) and `sweat(who, t)` for a drop that runs down the head.

**Only in the browser way** (example: `videos/campfire/scene.js`):

- `light()` turns on real shadows, a soft glow around bright things and a light edge. Change it over time: `light({sun: [-1, -.3, .4], lit: '#FFD9A8', shade: [.4, .4, .6]}, t)`. Fog: `light({fog: '#F0A982', fogAt: [7, 17]})`. Shadows cover about 5 metres. For a big set or a camera far away say where: `light({around: [0, 0, 2], range: 11})`. Without `light()` a scene looks as it always did.
- `lamp([x, y, z], '#FFB45A', 3, .8)` is a lamp with a reach of 3 metres, up to four. `glow(o)` lets a thing shine by itself.
- The 13 people in `MODELS.md` act like the hero: `pose`, `walk`, `look`, `face`, `blink`, `talk`, `hold`.
- `reach(o, 'hand.R', t0, t1, cup)` keeps a hand or foot on an object, a point or a moving place, whatever the pose does. Limbs: `hand.L`, `hand.R`, `foot.L`, `foot.R`. `{at: [.1, 0, 0]}` shifts the place, `{blend: .4}` makes it softer. For a foot the place is the ankle, about 0.1 m above the sole.

The functions in `kit/toon.py` and `kit/web/toon.js` have one-line explanations.

Sounds: whoosh, swipe, pop, tick, ding, sparkle, boing, hit, thud, step, drop, riser, wahwah, gulp, crunch.

## Good to know in a scene

- **`key(o, 'location' | 'rotation' | 'scale', t, value, how)`** does everything `move` and `turn` cannot. `how` belongs to the key where the movement starts: `LINEAR`, `CONSTANT`, `QUAD_OUT`, `FALL`, `BACK`, `BOUNCE`.
- **Appear later:** `hide(o, 0); show(o, t)`, or `popIn(o, t)`. `popIn(o, t, .3, '')` is silent.
- **On the screen** (`text`, `counter`, `gauge`, `arrow`): x and y run from -1 to 1, size is a part of the picture height, arrow angle 0 points right and 90 up. They stay in place while the camera moves, so show a label in a shot that hardly moves. `focusRing` follows its object. Long `text` does not shrink: keep it short.
- **Captions** sit at `y: -.70`, in a tall film at `-.42`. Aim the camera a little lower so the subject stays above them.
- **Change the sky or the light at a moment:** repeat the old one just before, or it fades from second 0: `sky('day', t); sky('dusk', t + 1)`.
- **A prop in the hands** keeps its own angle and hangs at its zero point. Build a stick with the handle at zero.
- **Ride on something:** give both objects the same `key` times. `reach` also takes a function of time: `t => [x, y, z]`.
- **A burnt, wet or golden version:** `colour` holds for the whole film. Bring the model twice and swap with `hide` and `show`.
- **Own shapes:** any three.js geometry with `new THREE.Mesh(geometry, toon('#FF8800'))`, put into `group('name', mesh)`: only then it is in the scene. For cutaways see `slab()` in `videos/inside-volcano/scene.js`; put each layer 0.03 m in front of the last.
- **Many particles:** use a fixed list or a counter, never `Math.random()`. Every picture must come out the same each time.
- **Tall films (`[1080, 1920]`):** start with `new "Title" --tall --from=paper-map`. Titles around `y: .72`, the action from `.6` to `-.3`, nothing below `-.6`. Screen sizes are parts of the height, so use about half the usual ones, and `x: -.7` for a `gauge`. The camera goes about 1.8 times further back. `captions(words('a1'), { per: 2, size: .05 })` keeps the letters one size.
- **Whip only near shots.** On a high overview the swing leaves the set.
- **End every `move` and `hop` before you put someone in another place**, or the late one drags them back.
- **`T('a1', 'word')`** finds the first time the word is said. `pose(o, t, 'point', .2, true)` points to the other side.
- **`scene.js` can import a file next to it.** `videos/paper-map/paper.js` has paper land, signs, trails and a run along a path: copy it for map films.
- The title may change later. The folder keeps the name it got from `new`.

## What usually goes wrong

- A head is cut off: move the camera back or look higher. The hero is 1.7 m tall.
- A prop sinks into the floor: look at its low value in `MODELS.md` and lift it by that much.
- A prop is hidden behind a hand or a caption: change the camera side, not the prop.
- A cup in the hands: use `hold_cup`, `grab` or `drink`, then `hold(...)`. Tilt it with `turn(mug, t0, t1, -45, axis 0)`.
- A hand does not get to the object in `reach`: the arm is too short. Bring the object or the character closer.
- A pose looks sudden: give it a longer `blend`.

## A long video

Twenty minutes in one scene is slow to draw and hard to fix. Build about ten blocks of two minutes.

1. **Plan the questions.** Write the one big question of the film. Split it into about ten small questions, one per block. Each block answers its own question and its last line opens the next one.
2. **Place the peak.** Put the biggest moment in the middle, not at the end. Then raise the stakes once more for the last third.
3. **One folder per block:** `python3 kit/make.py new "My film 01"`, `"My film 02"` and so on. Same style, same size, same voice, same hero.
4. **Keep it moving.** A new shot about every 2 seconds. That is about 60 shots per block, so plan them as a list first: line, what we see, camera.
5. **Reuse the set.** One place gives you many shots: wide, over the shoulder, close on the face, close on the hands, from above. Change the camera before you build a new place.
6. **Check cheap, fix small.** `render NAME --fast` for every block. Watch it, write down the wrong seconds, fix the scene, and render only that block again. The others stay as they are.
7. **Join:**

```bash
python3 kit/make.py join my-film my-film-01 my-film-02 my-film-03
```

   The result is `films/my-film.mp4`. All blocks get the size and loudness of the first one. `--fade=0.4` makes soft joins; hard joins keep the pace higher.
8. **Watch the whole film once.** Check the joins, repeated jokes and repeated shots.

## Plan a video

Ten minutes of planning save an hour of rendering. Write the plan into `videos/NAME/PLAN.md` and show the user the short version: the question, the first line, the peak, the ending. Then build. Wait for an answer only if they asked to approve the plan.

### 1. The question

One film answers one question that a stranger would ask. Write it in ten words or less. Then write the answer in one sentence. If the answer is boring, change the question.

### 2. The first two seconds

Write three openings of different kinds and keep the strongest:

- **Already in trouble:** "I have been awake for eleven days."
- **A fact that sounds wrong:** "Your stomach gets a new lining every few days."
- **A picture that needs an explanation:** a robot drinks your coffee and looks at you.

The picture of second 0 must work without sound. No greeting, no title card.

### 3. The lines

- One line, one thought, about 3 to 12 words. Read it aloud: if you run out of breath, cut it.
- About 2.5 words are spoken in a second. A 40 second film has about 90 words.
- Each line adds a fact, a turn or a joke. Delete lines that only repeat the picture.
- Raise the stakes in steps: small, bigger, too much, consequence.
- The last line answers the question or turns it around.

Check facts in a science or history film and keep the links in `SOURCES.md`.

### 4. The shot list

One row per shot, about one every 2 seconds:

| Line | Word it starts on | What we see | Who does what | Camera | Sound |
|---|---|---|---|---|---|
| a1 | (start) | cafe, morning | hero waits, taps the table | wide, slow push in | |
| a2 | robot | robot slides in | puts the cup down | low, from the left | ding |

Then check the list:

- Does the camera distance change from row to row? Wide, middle, close, never three the same.
- Does every character do something in every row?
- Is there one shot nobody expects? Put it at the peak.
- Is every model in `MODELS.md`? Mark the ones to build.

### 5. A film for phones

`python3 kit/make.py new "Title" --tall`. Keep faces and captions in the middle: apps put their buttons over the right edge and the lowest fifth. Tall pictures are narrow, so stack things in depth instead of side by side and stand closer.
