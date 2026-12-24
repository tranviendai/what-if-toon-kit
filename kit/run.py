"""Runs inside Blender: builds videos/<slug>/scene.py and draws it. make.py calls this for you.
    blender -b --factory-startup -P kit/run.py -- SLUG frames A B OUT_DIR [percent]
    blender -b --factory-startup -P kit/run.py -- SLUG times 0.5,1.0,2.0 OUT_DIR [percent]
    blender --factory-startup -P kit/run.py -- SLUG open          (look at the scene in the Blender window)"""
import bpy, json, runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import toon
a = sys.argv[sys.argv.index('--') + 1:]; slug, mode = a[:2]; d = toon.ROOT / 'videos' / slug
toon.load(slug); runpy.run_path(str(d / 'scene.py'), init_globals=dict(vars(toon))); toon.finish()
(d / 'out').mkdir(exist_ok=True); c = bpy.context.scene
if mode == 'open':
    for w in bpy.context.window_manager.windows:
        for x in w.screen.areas:
            if x.type == 'VIEW_3D': x.spaces.active.shading.type = 'RENDERED'; x.spaces.active.region_3d.view_perspective = 'CAMERA'
else:
    if mode == 'times': F = [min(c.frame_end, max(1, round(float(t) * toon.FPS) + 1)) for t in a[2].split(',')]; out, rest = Path(a[3]), a[4:]
    else: F = list(range(int(a[2]), int(a[3]) + 1)); out, rest = Path(a[4]), a[5:]
    if mode == 'times' or F[0] == 1: (d / 'out/sfx.json').write_text(json.dumps(sorted(toon.SFX)))
    c.render.resolution_percentage = int(rest[0]) if rest else 100; out.mkdir(parents=True, exist_ok=True)
    for i in F:
        p = out / f'{i:05d}.jpg'
        if mode == 'frames' and p.exists() and p.stat().st_size: continue      # carry on where the last render stopped
        c.frame_set(i); tmp = out / f'part_{i:05d}.jpg'; c.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); tmp.replace(p)
