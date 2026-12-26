---
name: make-model
description: Make a new 3D cartoon model with code, from a description or a picture, for the Blender way or the browser way. Use when a video needs an object, place or character that is not in MODELS.md.
---

# Make a model

First search `MODELS.md`. Changing a colour with `colour(o, '#FF8800')` is faster than building something new.

## Plan

Name the three to six big shapes that make the thing easy to recognise. Exaggerate them. Leave out small details, because the dark outline already draws a lot. Use real sizes in metres; the hero is 1.7 m tall. The model stands on z = 0 and looks towards -Y.

## Blender way

Write `examples/NAME.py`. [examples/donut.py](../../../examples/donut.py) shows the whole pattern:

```python
body = ball(r=.2, color='#FFD23F', at=(0, 0, .2), scale=(1, 1.2, .9))
beak = tube(r=.06, height=.12, color='#FF8A3D', at=(0, -.27, .27), rot=(90, 0, 0), r2=.02)
save_model(group('duck', body, beak, *eyes(at=(0, -.18, .32), gap=.07, r=.03)), kind='props')
```

Then run `python3 kit/make.py model examples/NAME.py`. It saves the model for both ways, draws `models/previews/NAME.jpg` and adds it to `MODELS.md`. Look at the picture and improve it at least once.

- Shapes: `ball`, `block`, `tube` (a cone with `r2`), `ring`, `eyes`. `line` is the outline width in `save_model`: about .004 for small things, .008 for a chair, .012 for a house.
- `kind`: `props`, `characters` or `environments`.
- The kit joins loose shapes into one. To keep a part movable, give it its own name: `lid.name = 'lid'`. Then `part(o, 'lid')` finds it.
- A new person with poses and faces: start from the hero, change colours and add clothes that follow a bone. [examples/hoodie_kid.py](../../../examples/hoodie_kid.py) shows how. Save it with `kind='characters'`.
- [examples/well.py](../../../examples/well.py) shows hollow things, a rope, scattered leaves and parts that move.
- You may use all of Blender's Python for special shapes. Give such a mesh `toon('#RRGGBB')` as its material.

## Browser way, without Blender

Save a file as `models/props/NAME.js` that returns a group:

```js
export default function () {
  const body = ball(.2, { color: '#FFD23F', at: [0, 0, .2], scale: [1, 1.2, .9], line: .006 });
  const beak = tube(.06, .12, { color: '#FF8A3D', at: [0, -.27, .27], rot: [90, 0, 0], r2: .02, line: .006 });
  return group('duck', body, beak, eyes({ at: [0, -.18, .32], gap: .07, r: .03 }));
}
```

Run `python3 kit/make.py index` so the kit knows it, then `await use('duck')`. To check it, put it in a scene and use `preview NAME --web`. These models only work in the browser way.

- Any three.js geometry works: `const m = new THREE.Mesh(geometry, toon('#FF8800'))`, then `outline(m, .006)`.
- Set `.name` on a part to move it later with `part(o, 'lid')`.

## From a picture

Describe the big shapes, the proportions and the main colours, then build your own version. Do not rebuild a protected character or a company logo.
