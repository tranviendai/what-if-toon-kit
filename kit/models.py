"""Runs inside Blender for make.py: builds a model script, draws the small pictures, measures sizes."""
import bpy, json, math, runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import toon
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
if a[0] == 'make':
    toon.start(1, (640, 480)); runpy.run_path(a[1], init_globals=dict(vars(toon)))
elif a[0] == 'names':
    for p in a[1:]:
        with bpy.data.libraries.load(p) as (src, dst): dst.objects = src.objects; dst.actions = src.actions; have = set(src.objects)
        seen = {s.identifier[2:] for x in dst.actions for s in x.slots} | {o.animation_data.last_slot_identifier[2:] for o in dst.objects if o.animation_data}
        for n in sorted(seen - have - {''}): print(f'OLD {Path(p).name}: {n}')
        bpy.data.batch_remove([*dst.objects, *dst.actions])
else:
    def parts(o):                                            # what part() can find and move: not the skeleton, not the loose shapes
        F = toon.family(o)[1:]; N = [x.name for x in F if x.name.split('.')[0] not in ('ball', 'block', 'tube', 'ring')]; return N if len(F) > 1 and len(N) <= 9 and not any(x.type == 'ARMATURE' for x in F) else []
    meta = toon.ROOT / 'models/sizes.json'; out = {}
    for mid in a[1:]:
        kind = next((toon.ROOT / 'models').glob(f'*/{mid}.blend')).parent.name; env = kind == 'environments'
        c = toon.start(1, (384, 288), 'day' if env else 'paper'); toon.tint((1, 1, 1)); o = toon.use(mid, shadow=False); bpy.context.view_layer.update()
        P = [x.matrix_world @ Vector(v) for x in toon.family(o) if x.type == 'MESH' for v in x.bound_box]; lo = Vector(map(min, zip(*P))); hi = Vector(map(max, zip(*P))); m = (lo + hi) / 2; r = (hi - lo).length / 2
        out[mid] = dict(size=[round(v, 2) for v in hi - lo], low=round(lo.z, 2) + 0., parts=parts(o))
        views = {}
        if env and (toon.ROOT / 'models/views.json').exists(): views = json.loads((toon.ROOT / 'models/views.json').read_text())
        if mid in views: e, l, z = views[mid]; toon.shot(0, 1, e, l, to_eye=e, lens=z)
        else: d = Vector((.42, -1, .42 if not kind == 'characters' else .16)).normalized(); w = math.hypot(hi.x - lo.x, hi.y - lo.y) / 2; e = m + d * (max((hi.z - lo.z) / 2 / .23, w / .31) * (.95 if env else 1.12) + w * (.2 if env else .6)); toon.shot(0, 1, e, m, to_eye=e, lens=58)
        toon.finish(); c.frame_set(1); p = toon.ROOT / f'models/previews/{mid}.jpg'; p.parent.mkdir(exist_ok=True); c.render.image_settings.quality = 82; c.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    old = json.loads(meta.read_text()) if meta.exists() else {}; old.update(out); meta.write_text(json.dumps(old))
