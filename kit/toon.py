"""Toon helpers for Blender 5. Units: metres and seconds. X right, Y away from the camera, Z up; characters face -Y.
    from toon import *
    start(12); street = use('town_street'); hero = use('hero')
    pose(hero, 1, 'wave'); face(hero, 1, 'happy'); shot(0, 3, eye=(0, -6, 1.5), look=(0, 0, 1), to_eye=(0, -4, 1.4))
Everything is keyframed, so the scene can be opened and changed by hand in Blender."""
import bpy, math, json, random, colorsys
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion, Euler

ROOT = Path(__file__).resolve().parents[1]
FPS = 30
S = {}                      # state of the scene being built
SFX = []                    # (second, name, volume), filled by the effects below and by sfx()
YELLOW, BLUE, RED, WHITE, INK = '#FFD23F', '#4CC9FF', '#FF5A4F', '#FFFFFF', '#15181F'


# ───────── basics
def rgb(c):
    """'#RRGGBB' -> linear colour"""
    if not isinstance(c, str): return tuple(c)[:3]
    v = [int(c.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


def f(t): return t * FPS + 1


def curves(o):
    d = o.animation_data
    if not d or not d.action: return []
    return [c for l in d.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if hasattr(d.action, 'layers') else list(d.action.fcurves)


def key(o, path, t, value=None, how=None):
    """Set a value at second t. how: None = smooth, 'LINEAR', 'CONSTANT' (jump), 'BACK' (overshoot), 'BOUNCE'"""
    if value is not None:
        if path.startswith('['): exec('o%s=value' % path, {'o': o, 'value': value})
        else: setattr(o, path, value)
    o.keyframe_insert(path, frame=f(t))
    if how: S.setdefault('how', []).append((o.id_data, o, path, f(t), how))


def start(seconds, size=(1920, 1080), sky_name='day', samples=16):
    """Empty scene. Call it first."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global FPS
    S.clear(); SFX.clear(); random.seed(1)
    c = bpy.context.scene; c.render.fps = FPS; c.frame_start = 1; c.frame_end = round(seconds * FPS); S['len'] = seconds
    c.render.resolution_x, c.render.resolution_y = size; c.render.engine = 'BLENDER_EEVEE'
    c.eevee.taa_render_samples = samples; c.eevee.taa_samples = 8
    c.view_settings.view_transform = 'Standard'; c.render.image_settings.file_format = 'JPEG'; c.render.image_settings.quality = 93
    S['size'] = size; S['tall'] = size[1] > size[0]
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); c.collection.objects.link(cam); c.camera = cam
    cam.data.clip_start = .02; cam.data.clip_end = 900; cam.rotation_mode = 'QUATERNION'; S['cam'] = cam; S['shots'] = []; S['shakes'] = []
    c.world = bpy.data.worlds.new('Sky'); sky(sky_name); return c


# ───────── materials
def toon_group():
    """The one shared look: two tones by a fixed light direction, times Tint (night, flashback)"""
    g = bpy.data.node_groups.get('Toon')
    if g: return g
    g = bpy.data.node_groups.new('Toon', 'ShaderNodeTree'); I = g.interface
    I.new_socket('Color', in_out='INPUT', socket_type='NodeSocketColor'); I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    n, l = g.nodes, g.links; a = n.new('NodeGroupInput'); z = n.new('NodeGroupOutput'); geo = n.new('ShaderNodeNewGeometry')
    dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = Vector((-.45, -.62, .64)).normalized()
    step = n.new('ShaderNodeMapRange'); step.inputs['From Min'].default_value = .02; step.inputs['From Max'].default_value = .045
    dark = n.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'; dark.inputs[0].default_value = 1; dark.inputs[7].default_value = (.60, .64, .76, 1)
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    tint = n.new('ShaderNodeRGB'); tint.name = 'Tint'; tint.outputs[0].default_value = (1, 1, 1, 1)
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; em = n.new('ShaderNodeEmission')
    l.new(geo.outputs['Normal'], dot.inputs[0]); l.new(dot.outputs['Value'], step.inputs[0]); l.new(a.outputs[0], dark.inputs[6]); l.new(step.outputs[0], mix.inputs[0])
    l.new(dark.outputs[2], mix.inputs[6]); l.new(a.outputs[0], mix.inputs[7]); l.new(mix.outputs[2], mul.inputs[6]); l.new(tint.outputs[0], mul.inputs[7])
    l.new(mul.outputs[2], em.inputs[0]); l.new(em.outputs[0], z.inputs[0]); g.use_fake_user = True; return g


def toon(color=None):
    """Toon material. color=None reads the mesh colours painted in the 'Color' attribute."""
    name = 'Toon' if color is None else 'Toon ' + (color if isinstance(color, str) else 'x'.join('%.3f' % v for v in color))
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    g = n.new('ShaderNodeGroup'); g.node_tree = toon_group(); o = n.new('ShaderNodeOutputMaterial'); l.new(g.outputs[0], o.inputs[0]); m.diffuse_color = (*(rgb(color) if color else (.8, .8, .8)), 1)
    if color is None: v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; l.new(v.outputs[0], g.inputs[0])
    else: g.inputs[0].default_value = (*rgb(color), 1)
    return m


def ink():
    """Outline: a slightly bigger shell of which only the back is drawn"""
    m = bpy.data.materials.get('Ink')
    if m: return m
    m = bpy.data.materials.new('Ink'); m.use_nodes = True; m.use_backface_culling = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    geo = n.new('ShaderNodeNewGeometry'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rgb(INK), 1); t = n.new('ShaderNodeBsdfTransparent')
    x = n.new('ShaderNodeMixShader'); o = n.new('ShaderNodeOutputMaterial'); l.new(geo.outputs['Backfacing'], x.inputs[0]); l.new(e.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    m.surface_render_method = 'DITHERED'; m.diffuse_color = (*rgb(INK), 1); return m


def outline(o, width=.008):
    if width <= 0: return o
    if ink().name not in o.data.materials: o.data.materials.append(ink())
    m = o.modifiers.get('Ink') or o.modifiers.new('Ink', 'SOLIDIFY'); m.thickness = width; m.offset = 1; m.use_flip_normals = True; m.use_rim = False
    m.material_offset = len(o.data.materials) - 1; return o


def flat(color, alpha=1., name=None):
    """Plain light-less colour for effects and text. Its strength can be faded through .fade"""
    n0 = name or 'Flat %s %.2f' % (color, alpha); m = bpy.data.materials.new(n0); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rgb(color), 1); t = n.new('ShaderNodeBsdfTransparent'); x = n.new('ShaderNodeMixShader'); x.name = 'Fade'; x.inputs[0].default_value = alpha
    o = n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; return m


def fade(mat, t, value, how=None):
    s = mat.node_tree.nodes['Fade'].inputs[0]; s.default_value = value; s.keyframe_insert('default_value', frame=f(t))
    if how: S.setdefault('how', []).append((mat.node_tree, None, 'nodes["Fade"].inputs[0].default_value', f(t), how))


def colour(o, name_or_color, new=None):
    """colour(hero, 'Jacket', '#4C8DF0') changes one part of the hero; colour(prop, '#FF8800') paints a whole model"""
    for x in family(o):
        if x.type != 'MESH': continue
        for i, m in enumerate(x.data.materials):
            if new and m and m.name.split('.')[0] == name_or_color: x.data.materials[i] = toon(new)
            elif new is None and m and m.name.startswith('Toon'): x.data.materials[i] = toon(name_or_color)


SKIES = dict(day=('#4FA9EC', '#CDEBFB'), dusk=('#5A4B9A', '#FFB27A'), night=('#0B1330', '#2C3F78'), studio=('#2A3350', '#46557F'), deep=('#050A18', '#13294F'), paper=('#E9DFC9', '#F6EFE0'))
TINTS = dict(day=(1, 1, 1), dusk=(1, .80, .68), night=(.36, .44, .74), studio=(1, 1, 1), deep=(.55, .7, 1), paper=(1, .97, .9))


def sky(name='day', t=None):
    """Sky colours. With t the sky changes at that second."""
    top, low = SKIES[name]; w = bpy.context.scene.world; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    if 'Top' not in n:
        n.clear(); c = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = -.05; r.inputs[2].default_value = .55
        a = n.new('ShaderNodeRGB'); a.name = 'Low'; b = n.new('ShaderNodeRGB'); b.name = 'Top'; m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'; g = n.new('ShaderNodeBackground'); o = n.new('ShaderNodeOutputWorld')
        l.new(c.outputs['Generated'], s.inputs[0]); l.new(s.outputs[2], r.inputs[0]); l.new(r.outputs[0], m.inputs[0]); l.new(a.outputs[0], m.inputs[6]); l.new(b.outputs[0], m.inputs[7]); l.new(m.outputs[2], g.inputs[0]); l.new(g.outputs[0], o.inputs[0])
    for q, v in (('Top', top), ('Low', low)):
        n[q].outputs[0].default_value = (*rgb(v), 1)
        if t is not None: n[q].outputs[0].keyframe_insert('default_value', frame=f(t))
    if t is None: tint(TINTS[name])


def tint(color, t=None):
    """Colour of all light: tint('#7788CC', 3) turns the world blue at second 3 (key the old value just before it)."""
    s = toon_group().nodes['Tint'].outputs[0]; s.default_value = (*(rgb(color) if isinstance(color, str) else color), 1)
    if t is not None: s.keyframe_insert('default_value', frame=f(t))


# ───────── models
def family(o): return [o, *o.children_recursive]


def index(): return json.loads((ROOT / 'models/index.json').read_text())


def use(model, at=(0, 0, 0), turn=0, size=1., name=None, shadow=None):
    """Bring a model from models/. Returns its root object. Moving parts: part(root, 'name')"""
    found = list((ROOT / 'models').glob(f'*/{model}.blend'))
    if not found: raise SystemExit(f'No model "{model}". See MODELS.md or make it with the make-model skill.')
    old_groups = set(bpy.data.node_groups); old = set(bpy.data.materials)
    with bpy.data.libraries.load(str(found[0]), link=False) as (src, dst): dst.collections = list(src.collections); dst.actions = list(src.actions)
    objs = [o for c in dst.collections for o in c.objects]
    g0 = bpy.data.node_groups.get('Toon')
    for g in set(bpy.data.node_groups) - old_groups:
        if g.name.startswith('Toon.'): g.user_remap(g0); bpy.data.node_groups.remove(g)
    for m in set(bpy.data.materials) - old:                    # share equal materials between models
        base = bpy.data.materials.get(m.name.rsplit('.', 1)[0]) if m.name[-4:-3] == '.' else None
        if base and m.name[:4] in ('Toon', 'Ink.'): m.user_remap(base); bpy.data.materials.remove(m)
    kind = found[0].parent.name; root = bpy.data.objects.new(name or model, None); root.empty_display_size = .2; root.rotation_mode = 'XYZ'
    c = bpy.context.scene.collection; c.objects.link(root)
    for o in objs:
        c.objects.link(o)
        if o.parent not in objs: o.parent = root
    root['model'] = model; root['kind'] = kind; root.location = at; root.rotation_euler[2] = math.radians(turn); root.scale = (size,) * 3
    for col in dst.collections: bpy.data.collections.remove(col)
    if any(o.type == 'ARMATURE' for o in objs):                # hero, hoodie_kid, robot: poses and faces
        acts = {a.name.split('.')[0]: a.name for a in dst.actions if a}; root['actions'] = acts
        rig = rig_of(root); (rig.animation_data or rig.animation_data_create()).action = None; _apply_pose(rig, acts['idle']); face(root, 0, 'neutral')
    if shadow if shadow is not None else kind == 'characters': _blob(root)
    return root


def part(root, name):
    for o in family(root):
        if o.name.split('.')[0] == name: return o
    raise SystemExit(f'{root.name} has no part "{name}": ' + ', '.join(o.name for o in family(root)[1:]))


def _blob(root):
    """Soft round shadow on the ground, stays on the ground during jumps"""
    b = max((abs(c[0]) for o in family(root) if o.type == 'MESH' for c in o.bound_box), default=.3); r = .34 if any(o.type == 'ARMATURE' for o in family(root)) else min(.42, max(.12, b * .62))
    o = disc('shadow', r, flat('#1A2238', .28)); o.scale.y = .6; o.parent = None; root['blob'] = o.name
    for i, p in enumerate(('location[0]', 'location[1]')):
        d = o.driver_add('location', i).driver; v = d.variables.new(); v.targets[0].id = root; v.targets[0].data_path = p; d.expression = 'var'
    o.location.z = root.location.z + .012


def disc(name, r, mat, seg=48, hole=0.):
    vs = [(math.cos(a) * q, math.sin(a) * q, 0) for q in ((r, hole) if hole else (r,)) for a in [i * math.tau / seg for i in range(seg)]]
    fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] if hole else [tuple(range(seg))]
    m = bpy.data.meshes.new(name); m.from_pydata(vs, [], fs); m.materials.append(mat); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o


# ───────── movement (works with every model)
def move(o, t0, t1, to, start=None, how=None):
    """Slide from where it is (or start) to `to` between two seconds"""
    a = Vector(start if start is not None else now(o, 'location', t0)); key(o, 'location', t0, a, how); key(o, 'location', t1, to)


def turn(o, t0, t1, degrees, axis=2):
    a = Vector(now(o, 'rotation_euler', t0)); key(o, 'rotation_euler', t0, a); a[axis] = math.radians(degrees); key(o, 'rotation_euler', t1, a)


def now(o, path, t):
    v = list(getattr(o, path))
    for c in curves(o):
        if c.data_path == path: v[c.array_index] = c.evaluate(f(t))
    return v


def hop(o, t, height=.25, times=1, dur=.42):
    """Little jumps with squash on landing"""
    for i in range(times):
        a = t + i * dur; p = now(o, 'location', a); up = (p[0], p[1], p[2] + height)
        key(o, 'location', a, p); key(o, 'location', a + dur * .45, up); key(o, 'location', a + dur * .9, p); squash(o, a + dur * .9, .10)


def squash(o, t, amount=.2, dur=.3):
    s = Vector(o.get('size0') or o.scale); o['size0'] = list(s); a = amount
    for q, k in ((0, 0), (.25, a), (.6, -a * .45), (1, 0)): key(o, 'scale', t + q * dur, (s.x * (1 + k * .6), s.y * (1 + k * .6), s.z * (1 - k)))


def pop_in(o, t, dur=.35, sound='pop'):
    """Appears with a bounce. Hidden before t."""
    s = Vector(o.scale); o['size0'] = list(s); hide(o, 0); show(o, t); key(o, 'scale', t, s * .01); key(o, 'scale', t + dur * .55, s * 1.16); key(o, 'scale', t + dur * .8, s * .95); key(o, 'scale', t + dur, s)
    if sound: sfx(t, sound)


def hide(o, t, value=True):
    for x in family(o) + ([bpy.data.objects[o['blob']]] if 'blob' in o else []):
        if t > 0 and not any(c.data_path == 'hide_render' for c in curves(x)):                # before its first moment it was the other way round
            x.hide_render = x.hide_viewport = not value; x.keyframe_insert('hide_render', frame=0); x.keyframe_insert('hide_viewport', frame=0)
        x.hide_render = x.hide_viewport = value; x.keyframe_insert('hide_render', frame=f(t)); x.keyframe_insert('hide_viewport', frame=f(t))


def show(o, t): hide(o, t, False)


def idle(o, t0, t1, amount=.012):
    """Breathing, so nothing is ever frozen. No swaying."""
    s = Vector(o.get('size0') or o.scale); o['size0'] = list(s); t = t0; k = 0
    while t < t1: key(o, 'scale', t, (s.x, s.y, s.z * (1 + amount * (k % 2)))); t += .9; k += 1
    key(o, 'scale', t1, s)


# ───────── the hero (rig with poses and faces)
POSES = 'idle walk wave think sit hug hold_cup grab drink carry cheer sit_cheer point crouch land'.split()
FACES = 'neutral smirk happy surprised sad sleepy blink'.split()


def rig_of(o): return next(x for x in family(o) if x.type == 'ARMATURE')


def _values(name):
    out = {}; a = bpy.data.actions[name]
    fc = [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if hasattr(a, 'layers') else a.fcurves
    for c in fc: out[(c.data_path, c.array_index)] = c.evaluate(1)
    return out


def _apply_pose(rig, name, t=None, mirror=False, how=None):
    V = {}
    for (p, i), v in _values(name).items():
        if p.endswith('["IK"]'):                                # 1 = the hand or foot follows its target
            b = p.split('"')[1]; b = b[:-1] + ('R' if b[-1] == 'L' else 'L') if mirror else b; pb = rig.pose.bones[b]; pb['IK'] = float(v)
            if t is not None: pb.keyframe_insert('["IK"]', frame=f(t))
            continue
        b, prop = p.split('"')[1], p.rsplit('.', 1)[1]; V.setdefault((b, prop), {})[i] = v
    for (b, prop), v in V.items():
        if prop not in ('location', 'rotation_quaternion'): continue
        if mirror:
            b = b[:-1] + ('R' if b[-1] == 'L' else 'L') if b[-2:] in ('.L', '.R') else b
            v = {i: -x if (prop == 'location' and i == 0) or (prop != 'location' and i in (2, 3)) else x for i, x in v.items()}
        pb = rig.pose.bones.get(b)
        if not pb: continue
        q = [v.get(i, d) for i, d in enumerate((0, 0, 0) if prop == 'location' else (1, 0, 0, 0))]
        if prop == 'rotation_quaternion' and t is not None and sum(x * y for x, y in zip(q, pb.rotation_quaternion)) < 0: q = [-x for x in q]
        setattr(pb, prop, q)
        if t is not None: pb.keyframe_insert(prop, frame=f(t))
    if how: S.setdefault('how', []).append((rig, None, None, f(t), how))


def pose(o, t, name, blend=.22, mirror=False):
    """Hero takes a pose at second t, moving from the last one during `blend` seconds"""
    rig = rig_of(o); acts = o['actions']
    if name not in acts: raise SystemExit(f'No pose "{name}". Poses: ' + ', '.join(POSES))
    last = o.get('pose', 'idle'); _apply_pose(rig, acts[last], max(0, t - blend), o.get('pose_m', False)); _apply_pose(rig, acts[name], t, mirror); o['pose'] = name; o['pose_m'] = mirror


def walk(o, t0, t1, to, step=.34, carry=False):
    """Walk to a point: legs swap every step, body turns to the target. carry=True keeps both hands around a cup"""
    a = Vector(now(o, 'location', t0)); b = Vector(to); d = b - a; ang = math.degrees(math.atan2(d.x, -d.y)); n = max(2, round((t1 - t0) / step)); r0 = math.degrees(now(o, 'rotation_euler', t0)[2])
    turn(o, t0 - .15, t0 + .1, ang); key(o, 'location', t0, a, 'LINEAR'); key(o, 'location', t1, b)
    for i in range(n): pose(o, t0 + (i + .5) * (t1 - t0) / n, 'carry' if carry else 'walk', (t1 - t0) / n * .98 if i else .15, bool(i % 2)); sfx(t0 + (i + .5) * (t1 - t0) / n, 'step', .5)
    pose(o, t1 + .15, 'hold_cup' if carry else 'idle'); turn(o, t1, t1 + .25, r0)


def face(o, t, name, blend=.09):
    m = part(o, 'Face').data.shape_keys.key_blocks
    if name not in m and name != 'neutral': raise SystemExit(f'No face "{name}". Faces: ' + ', '.join(FACES))
    last = o.get('face', 'neutral')
    for k in m[1:]:
        if t > 0: k.value = float(k.name == last); k.keyframe_insert('value', frame=f(max(0, t - blend)))
        k.value = float(k.name == name); k.keyframe_insert('value', frame=f(t))
    o['face'] = name


def look(o, t, side=0, up=0, blend=.2):
    """Turn only the head, in degrees: side > 0 is its own left, up > 0 looks up. A later pose() resets it"""
    rig = rig_of(o); pb = rig.pose.bones['head']; q0 = pb.rotation_quaternion.copy(); pb.keyframe_insert('rotation_quaternion', frame=f(max(0, t - blend)))
    base = Quaternion(_head(rig, o)); m = rig.data.bones['head'].matrix_local.to_3x3().inverted()
    q = Quaternion(m @ Vector((0, 0, 1)), math.radians(side)) @ Quaternion(m @ Vector((1, 0, 0)), math.radians(-up)) @ base
    pb.rotation_quaternion = -q if q.dot(q0) < 0 else q; pb.keyframe_insert('rotation_quaternion', frame=f(t))


def _head(rig, o):
    v = _values(o['actions'][o.get('pose', 'idle')]); return [v.get(('pose.bones["head"].rotation_quaternion', i), float(i == 0)) for i in range(4)]


def hold(prop, o, t0, t1, hand='both', at=(0, 0, 0)):
    """From t0 to t1 the prop stays in the hands ('both', 'L' or 'R'). at = small shift. Tilt it with turn(prop, t0, t1, degrees, axis=0)"""
    S.setdefault('holds', []).append((prop, o, t0, t1, hand, Vector(at)))


def _holds():
    c = bpy.context.scene
    for prop, o, t0, t1, hand, at in S.get('holds', []):
        rig = rig_of(o); P = []
        for i in range(math.ceil(f(t0)), math.floor(f(t1)) + 1):
            c.frame_set(i); h = [rig.matrix_world @ rig.pose.bones['middle1.' + s].head for s in ('LR' if hand == 'both' else hand)]
            w = sum(h, Vector()) / len(h) + o.matrix_world.to_3x3() @ at; P.append((i, prop.parent.matrix_world.inverted() @ w if prop.parent else w))
        for i, p in P: prop.location = p; prop.keyframe_insert('location', frame=i)
        for cu in curves(prop):
            if cu.data_path == 'location':
                for k in cu.keyframe_points:
                    if f(t0) - .5 <= k.co[0] <= f(t1) + .5: k.interpolation = 'LINEAR'


def _follow():
    c = bpy.context.scene
    for e, o, depth, t0, t1 in S.get('follow', []):
        for i in (0, 1): e.driver_remove('location', i)
        for i in range(math.floor(f(t0)), math.ceil(f(t1)) + 1):
            c.frame_set(i); p = S['cam'].matrix_world.inverted() @ o.matrix_world.translation; e.location = (p.x * depth / -p.z, p.y * depth / -p.z, -depth); e.keyframe_insert('location', frame=i)


def blink(o, *times):
    k = part(o, 'Face').data.shape_keys.key_blocks['blink']
    for t in times:
        for q, v in ((-.07, 0), (0, 1), (.05, 1), (.12, 0)): k.value = v; k.keyframe_insert('value', frame=f(t + q))


def talk(o, words):
    """Mouth moves on words: [(word, start, end), ...] from timing.json"""
    m = part(o, 'Face').data.shape_keys.key_blocks
    for w, a, b in words:
        n = max(1, round((b - a) / .13)); v = [c for c in w.upper() if c in 'AEIOU'] or ['A']
        for i in range(n):
            k = m['talk_' + {'A': 'A', 'E': 'E', 'I': 'E', 'O': 'O', 'U': 'O'}[v[min(i, len(v) - 1)]]]; c = a + (i + .5) * (b - a) / n
            for q, x in ((-.07, 0), (0, .9), (.07, 0)): k.value = x; k.keyframe_insert('value', frame=f(c + q))


# ───────── camera
def shot(t0, t1, eye, look, to_eye=None, to_look=None, lens=35, to_lens=None, whip=False):
    """One camera shot. It always drifts a little, so no picture is still. whip=True arrives with a fast pan."""
    e, l = Vector(eye), Vector(look); e2 = Vector(to_eye) if to_eye else e + (l - e) * .07; l2 = Vector(to_look) if to_look else l
    S['shots'].append(dict(t0=t0, t1=t1, e=e, l=l, e2=e2, l2=l2, z=lens, z2=to_lens or lens, whip=whip))
    if whip: sfx(max(0, t0 - .05), 'whoosh', .7)


def shake(t, power=.12, dur=.45): S['shakes'].append((t, power, dur))


def _camera():
    cam = S['cam']; sh = sorted(S['shots'], key=lambda s: s['t0']); q0 = None
    if not sh: raise SystemExit('The scene has no shot(...).')
    for i in range(round(S['len'] * FPS) + 1):
        t = i / FPS; s = [x for x in sh if x['t0'] <= t + 1e-4]; s = s[-1] if s else sh[0]; u = min(1, max(0, (t - s['t0']) / max(.01, s['t1'] - s['t0']))); u = u * u * (3 - 2 * u)
        e, l, z = s['e'].lerp(s['e2'], u), s['l'].lerp(s['l2'], u), s['z'] + (s['z2'] - s['z']) * u
        if s['whip'] and t - s['t0'] < .22: k = (1 - (t - s['t0']) / .22) ** 3; d = (l - e); l = l + d.cross(Vector((0, 0, 1))) * k * 1.3
        for a, p, d in S['shakes']:
            if a <= t < a + d: k = p * (1 - (t - a) / d) ** 2; e = e + Vector((math.sin(t * 91) * k * .5, 0, math.sin(t * 73 + 1) * k)); l = l + Vector((math.sin(t * 83 + 2) * k * .5, 0, math.sin(t * 67) * k))
        q = (l - e).to_track_quat('-Z', 'Y'); q = -q if q0 and q.dot(q0) < 0 else q; q0 = q
        cam.location = e; cam.rotation_quaternion = q; cam.data.lens = z
        for p in ('location', 'rotation_quaternion'): cam.keyframe_insert(p, frame=i + 1)
        cam.data.keyframe_insert('lens', frame=i + 1)
    for o in (cam, cam.data):
        for c in curves(o):
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'


# ───────── things fixed to the screen: x,y from -1 to 1, size as a part of the picture height
def _hud(name, x, y, size, depth):
    """Empty glued to the screen; children are drawn in units of picture height"""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); w, h = S['size']; half = (18 * w / max(w, h), 18 * h / max(w, h)); e.parent = S['cam']; e.location.z = -depth
    for path, i, k in (('location', 0, x * half[0] * depth), ('location', 1, y * half[1] * depth), *(('scale', j, 2 * half[1] * depth * size) for j in range(3))):
        d = e.driver_add(path, i).driver; v = d.variables.new(); v.targets[0].id_type = 'CAMERA'; v.targets[0].id = S['cam'].data; v.targets[0].data_path = 'lens'; d.expression = f'{k:.6f}/var'
    return e


def _font():
    p = ROOT / 'kit/font/Inter-Bold.otf'; return bpy.data.fonts.load(str(p), check_existing=True)


def text(body, color=WHITE, name='text', edge=.075, parent=None, size=1., at=(0, 0, 0)):
    """Heavy text with a dark edge. Returns an empty that holds both."""
    h = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(h); h.parent = parent; h.location = at; h.scale = (size,) * 3
    for c, off, z in ((color, .008, .002), (INK, edge, 0)):
        d = bpy.data.curves.new(name, 'FONT'); d.body = body; d.font = _font(); d.size = 1.4; d.align_x = 'CENTER'; d.align_y = 'CENTER'; d.offset = off; d.resolution_u = 4; d.space_character = .97
        d.materials.append(flat(c)); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = h; o.location.z = z
    return h


def _width(body):
    d = bpy.data.curves.new('w', 'FONT'); d.body = body; d.font = _font(); d.size = 1.4; d.space_character = .97; o = bpy.data.objects.new('w', d); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w


def _span(o, t0, t1):
    for x in family(o):
        if x.type == 'EMPTY' and not x.children: continue
        for t, v in ((-1, True), (t0, False), (t1, True)):
            if t < 0 and t0 <= 0: continue
            x.hide_render = x.hide_viewport = v; x.keyframe_insert('hide_render', frame=max(1, round(f(t)))); x.keyframe_insert('hide_viewport', frame=max(1, round(f(t))))


def _pop(h, t, s=1.):
    for q, k in ((0, .7), (.08, 1.08), (.15, 1)): key(h, 'scale', t + q, (s * k,) * 3)


def caption(t0, t1, body, hot='', color=YELLOW, y=None, size=.10):
    """ALL CAPS words on screen; words in `hot` get the colour. Two to four words at a time read best."""
    y = (-.42 if S['tall'] else -.70) if y is None else y
    body = body.upper(); hot = {w.strip('.,!?') for w in hot.upper().split()}; e = _hud('caption', 0, y, 1, .5); words = body.split(); W = [_width(w) for w in words]; gap = .30; full = sum(W) + gap * (len(W) - 1)
    room = S['size'][0] / S['size'][1] * (.74 if S['tall'] else .86); s = min(size * (1.25 if S['tall'] else 1), room / full); x = -full / 2; g = bpy.data.objects.new('caption_words', None); bpy.context.scene.collection.objects.link(g); g.parent = e
    for w, k in zip(words, W): text(w, color if w.strip('.,!?') in hot else WHITE, 'cap', parent=g, at=(x + k / 2, 0, 0)); x += k + gap
    _pop(g, t0, s); _span(e, t0, t1); return e


def captions(words, hot='', per=3, **k):
    """Word-synced captions from timing.json words [(word, start, end)]"""
    i = 0
    while i < len(words):
        n = i + 1
        while n < len(words) and n - i < per and words[n - 1][0][-1] not in '.!?,:': n += 1
        if n == len(words) - 1 and words[n - 1][0][-1] not in '.!?,:': n += 1                   # no lonely last word
        caption(words[i][1], words[n][1] if n < len(words) else min([words[n - 1][2] + .35] + [l['start'] for l in EP['timing'].values() if l['start'] >= words[n - 1][2] - .01]), ' '.join(w[0] for w in words[i:n]), hot, **k); i = n


# ───────── effects
def sfx(t, name, volume=1.): SFX.append((round(max(0, t), 3), name, volume))


def flash(t, dur=.12, color=WHITE, power=.85):
    e = _hud('flash', 0, 0, 1, .3); m = flat(color, 0); o = disc('flash', 2.2, m, 4); o.parent = e
    for q, v in ((-.04, 0), (0, power), (dur, 0)): fade(m, t + q, v)
    _span(e, t - .04, t + dur)


def dust(t, at=(0, 0, 0), size=1., n=14, color='#E9DCC3', line=.012):
    """Cartoon dust ring: puffs run outwards and shrink"""
    mat = toon(color); r = random.Random(round(t * 100))
    for i in range(n):
        a = i * math.tau / n + r.uniform(-.15, .15); s = r.uniform(.16, .30) * size; o = ball(s, color, at=at, seg=16); o.name = 'dust'; outline(o, line * size); d = r.uniform(.9, 1.5) * size
        p = Vector(at) + Vector((math.cos(a) * .2, math.sin(a) * .15, s * .5)); q = Vector(at) + Vector((math.cos(a) * d, math.sin(a) * d * .8, s * .9 + r.uniform(0, .25)))
        key(o, 'location', t, p); key(o, 'location', t + .5, q); key(o, 'scale', t, (.2,) * 3); key(o, 'scale', t + .14, (1,) * 3); key(o, 'scale', t + r.uniform(.6, .85), (.01,) * 3); _span(o, t, t + .85)


def debris(t, at=(0, 0, 0), size=1., n=10, color='#6B7183'):
    r = random.Random(round(t * 77))
    for i in range(n):
        o = block((r.uniform(.05, .13) * size,) * 3, color, bevel=.01); o.name = 'debris'; outline(o, .008); a = r.uniform(0, math.tau); d = r.uniform(.6, 1.8) * size; h = r.uniform(.6, 1.5) * size; T = r.uniform(.55, .85); A = Vector(at)
        for k in range(9): u = k / 8; key(o, 'location', t + u * T, A + Vector((math.cos(a) * d * u, math.sin(a) * d * u, .06 + 4 * h * u * (1 - u))), 'LINEAR')
        key(o, 'rotation_euler', t, (0, 0, 0)); key(o, 'rotation_euler', t + T, (r.uniform(4, 9), r.uniform(4, 9), 0)); _span(o, t, t + T + .5)


def rain(t0, t1, at=(0, 0, 0), size=(4.5, 3), n=130, height=5.2, color='#EAF5FF'):
    """Rain on a field around `at`; size = half its width and half its depth. More n is heavier rain"""
    m = flat(color, .8); r = random.Random(4); A = Vector(at)
    for i in range(n):
        o = tube(.011, .42, m, rot=(0, 2.6, 0), bevel=0, seg=8); o.name = 'rain'; p = A + Vector((r.uniform(-1, 1) * size[0], r.uniform(-1, 1) * size[1], height)); t = t0 - r.random() * .5
        while t < t1: key(o, 'location', t, p); key(o, 'location', t + .46, (p.x - .25, p.y, A.z - .3)); t += .5      # .46 of .5 s: the end and the next start never share a frame
        for c in curves(o):
            for j, k in enumerate(c.keyframe_points): k.interpolation = 'CONSTANT' if j % 2 else 'LINEAR'
        _span(o, t0, t1)


def sweat(who, t, side=1, dur=1.2):
    """A drop runs down the head of the hero, the robot or hoodie_kid. side: 1 = right in the picture, -1 = left"""
    o = ball(.028, '#7FD8FF', scale=(1, 1, 1.5), line=.007, seg=16); o.name = 'sweat'; o.parent = who; p = Vector((.19 * side, -.27, 1.50)); s = Vector(o.scale)
    key(o, 'location', t, p, 'LINEAR'); key(o, 'location', t + dur, p + Vector((.045 * side, -.04, -.14)))
    for q, k in ((0, .2), (.12, 1), (dur - .12, 1), (dur, .2)): key(o, 'scale', t + q, s * k)
    _span(o, t, t + dur)


def shockwave(t, at=(0, 0, 0), size=3., dur=.55, color=WHITE, rings=2, facing=False):
    """Rings that run outwards: flat on the ground, or facing=True turned to the camera"""
    for i in range(rings):
        m = flat(color, .9); o = disc('wave', 1, m, 64, .86); o.location = Vector(at) + Vector((0, 0, .03 + i * .01)); a = t + i * (.16 if facing else .09)
        if facing: q = o.constraints.new('COPY_ROTATION'); q.target = S['cam']
        key(o, 'scale', a, (.1,) * 3, 'QUAD_OUT'); key(o, 'scale', a + dur, (size,) * 3); fade(m, a, .9); fade(m, a + dur, 0); _span(o, a, a + dur)


def speed_lines(t0, t1, color=WHITE, n=34, inner=.42):
    """Lines rushing to the centre of the picture; new set every 2 frames"""
    r = random.Random(round(t0 * 50)); fr = 2 / FPS; k = 0; asp = S['size'][0] / S['size'][1]
    m = flat(color, .8); sets = []
    for j in range(4):
        vs, fs = [], []
        for i in range(n):
            a = r.uniform(0, math.tau); w = r.uniform(.004, .014); q = inner * r.uniform(.9, 1.35); d = Vector((math.cos(a) * asp ** .5, math.sin(a))); p = Vector((-d.y, d.x)).normalized(); b = len(vs)
            vs += [(*(d * q), 0), (*(d * 1.6 + p * w * 2), 0), (*(d * 1.6 - p * w * 2), 0)]; fs.append((b, b + 1, b + 2))
        me = bpy.data.meshes.new('lines'); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new('lines', me); bpy.context.scene.collection.objects.link(o); o.parent = _hud('lines_hud', 0, 0, 1, .4); sets.append(o)
        o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
    t = t0
    while t < t1:
        for v, q in ((False, t), (True, t + fr)): o = sets[k % 4]; o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=max(1, round(f(q)))); o.keyframe_insert('hide_viewport', frame=max(1, round(f(q))))
        t += fr; k += 1


def focus_ring(t0, t1, target, y=0, r=.12, color=YELLOW):
    """Circle on the screen around a model, which it follows, or around the place target, y"""
    follow = isinstance(target, bpy.types.Object); e = _hud('ring', 0 if follow else target, y, 1, .45)
    if follow: S.setdefault('follow', []).append((e, target, .45, t0, t1)); o = disc('ring', 1, flat(color), 64, .88); o.parent = e
    for q, k in ((0, 2.2), (.18, .92), (.28, 1)): key(o, 'scale', t0 + q, (r * k,) * 3)
    t = t0 + .5; i = 0
    while t < t1: key(o, 'scale', t, (r * (1.07 if i % 2 == 0 else 1),) * 3); t += .3; i += 1
    _span(e, t0, t1); sfx(t0, 'tick'); return e


def arrow(t0, t1, x, y, angle=0, size=.2, color=RED):
    """Bouncing arrow whose tip is at x,y; angle 0 points right, 90 up"""
    e = _hud('arrow', x, y, 1, .45); g = bpy.data.objects.new('arrow', None); bpy.context.scene.collection.objects.link(g); g.parent = e; g.rotation_euler.z = math.radians(angle)
    for c, d, z in ((INK, .05, 0), (color, 0, .002)):
        v = [(0 + d * 1.6, 0), (-.42 - d, .34 + d * 1.6), (-.42 - d, .13 + d), (-1 - d, .13 + d), (-1 - d, -.13 - d), (-.42 - d, -.13 - d), (-.42 - d, -.34 - d * 1.6)]; me = bpy.data.meshes.new('arrow'); me.from_pydata([(a, b, z) for a, b in v], [], [(0, 1, 6), (2, 3, 4, 5), (1, 2, 5, 6)]); me.materials.append(flat(c)); o = bpy.data.objects.new('arrow', me); bpy.context.scene.collection.objects.link(o); o.parent = g; o.scale = (size,) * 3
    d = Vector((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0)) * size * .25; t = t0; i = 0
    while t < t1: key(g, 'location', t, -d * (i % 2)); t += .25; i += 1
    _span(e, t0, t1); return e


def counter(t0, t1, start_value, end_value, x=0, y=.45, size=.16, color=YELLOW, form='{:,.0f}', hold=1.):
    """A number that races up and stops"""
    n = max(4, round((t1 - t0) * 12)); e = _hud('counter', x, y, size, .5)
    for i in range(n + 1): u = i / n; v = start_value + (end_value - start_value) * (1 - (1 - u) ** 3); a = t0 + u * (t1 - t0); h = text(form.format(v), color, 'num', parent=e); _span(h, a, a + (t1 - t0) / n if i < n else t1 + hold)
    sfx(t1, 'ding', .6); return e


def gauge(t0, t1, value=1., x=-.86, y=0, color=RED, height=.6, label=''):
    """Upright bar that fills to value (0..1)"""
    e = _hud('gauge', x, y, 1, .45); w = .055
    for c, s, z in ((INK, (w + .02, height + .02), 0), ('#3A4256', (w, height), .001)): o = block((s[0], s[1], .0005), flat(c), bevel=0); o.parent = e; o.location.z = z
    b = block((w, height, .0005), flat(color), bevel=0); b.parent = e; b.location.z = .002
    for t, v in ((t0, .02), (t0 + (t1 - t0) * .7, value)): key(b, 'scale', t, (1, v, 1)); key(b, 'location', t, (0, -height / 2 + height * v / 2, .002))
    if label: text(label.upper(), parent=e, size=.035, at=(0, height / 2 + .05, 0))
    _span(e, t0, t1); return e


# ───────── building new models: every call makes one shape with toon colour
def _mesh(name, make, color, at, rot, scale, line):
    import bmesh
    b = bmesh.new(); make(b); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.shade_smooth(); mat = color if isinstance(color, bpy.types.Material) else toon(color); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
    if line: outline(o, line)
    return o


def ball(r=.5, color=WHITE, at=(0, 0, 0), rot=(0, 0, 0), scale=1, line=0, seg=32):
    import bmesh
    return _mesh('ball', lambda b: bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=r), color, at, rot, scale, line)


def block(size=(1, 1, 1), color=WHITE, at=(0, 0, 0), rot=(0, 0, 0), bevel=.03, line=0):
    import bmesh
    def go(b):
        bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
        if bevel: bmesh.ops.bevel(b, geom=list(b.edges), offset=min(bevel, min(size) * .45), segments=3, affect='EDGES', profile=.6)
    o = _mesh('block', go, color, at, rot, 1, line)
    if bevel: o.modifiers.new('Normals', 'WEIGHTED_NORMAL'); o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def tube(r=.3, height=1., color=WHITE, at=(0, 0, 0), rot=(0, 0, 0), r2=None, bevel=.02, line=0, seg=40):
    """Cylinder, or cone with r2"""
    import bmesh
    def go(b):
        bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else max(r2, .001), depth=height)
        if bevel: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and any(len(x.verts) > 4 for x in e.link_faces)], offset=bevel, segments=3, affect='EDGES', profile=.6)
    o = _mesh('tube', go, color, at, rot, 1, line); o.modifiers.new('Normals', 'WEIGHTED_NORMAL'); o.modifiers.move(len(o.modifiers) - 1, 0); return o


def ring(r=.5, thick=.18, color=WHITE, at=(0, 0, 0), rot=(0, 0, 0), scale=1, line=0, seg=64, part_of=1.):
    """Torus: donuts, tyres, handles. part_of=.5 gives half a ring"""
    def go(b):
        n = max(6, round(seg * part_of)); m = 24; R = [[b.verts.new(((r + thick * math.cos(j * math.tau / m)) * math.cos(i * math.tau * part_of / n), (r + thick * math.cos(j * math.tau / m)) * math.sin(i * math.tau * part_of / n), thick * math.sin(j * math.tau / m))) for j in range(m)] for i in range(n if part_of >= 1 else n + 1)]
        for i in range(n):
            A, B = R[i], R[(i + 1) % len(R)]
            for j in range(m): b.faces.new((A[j], B[j], B[(j + 1) % m], A[(j + 1) % m]))
        if part_of < 1: b.faces.new(R[0]); b.faces.new(R[-1][::-1])
    return _mesh('ring', go, color, at, rot, scale, line)


def group(name, *objs):
    """Put shapes together under one root that use(), move(), pop_in() can handle"""
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); r['model'] = name; r['kind'] = 'props'
    for o in objs: o.parent = r
    return r


def eyes(at=(0, -.5, .3), gap=.16, r=.05, look=(0, 0)):
    """Two simple cartoon eyes, to make any object a character"""
    out = []
    for s in (-1, 1): p = Vector(at) + Vector((s * gap, 0, 0)); out += [ball(r, WHITE, p, scale=(1, .45, 1.2), line=.006), ball(r * .5, INK, p + Vector((look[0] * r, -r * .42, look[1] * r)), scale=(1, .4, 1.2))]
    return out


def save_model(root, kind='props', line=.008):
    """Save what group() made into models/ so every later video can use() it. A changed hero keeps its poses"""
    c = bpy.data.collections.new(root['model']); keep = root.location.copy(); root.location = (0, 0, 0)
    for o in root.children_recursive:
        if o.type == 'MESH' and line and 'Ink' not in o.modifiers: outline(o, line)
        c.objects.link(o)
        if o.parent == root: o.parent = None
    p = ROOT / 'models' / kind / (root['model'] + '.blend'); p.parent.mkdir(parents=True, exist_ok=True); bpy.data.libraries.write(str(p), {c, *(bpy.data.actions[a] for n, a in root.get('actions', {}).items() if n in POSES)}, compress=True, path_remap='NONE')
    for o in list(c.objects):
        if o.parent is None: o.parent = root
    bpy.data.collections.remove(c); root.location = keep; print('saved', p.relative_to(ROOT)); return p


# ───────── finish
def finish():
    """Called by the renderer after scene.py: camera, special easings"""
    if S.get('done'): return
    S['done'] = True; _camera(); _holds(); _follow()
    for owner, o, path, frame, how in S.get('how', []):
        for c in curves(owner):
            if path and not c.data_path.endswith(path): continue
            for k in c.keyframe_points:
                if abs(k.co[0] - frame) < .01:
                    if how == 'QUAD_OUT': k.interpolation = 'QUAD'; k.easing = 'EASE_OUT'
                    elif how == 'FALL': k.interpolation = 'QUAD'; k.easing = 'EASE_IN'
                    else: k.interpolation = how; k.easing = 'EASE_OUT'


# ───────── the video: script.json and voice/timing.json
EP = {}


def load(slug):
    d = ROOT / 'videos' / slug; EP.clear(); EP.update(json.loads((d / 'script.json').read_text())); p = d / 'voice/timing.json'
    if not p.exists(): raise SystemExit(f'No timing yet. Run: python3 kit/make.py voice {slug} --draft')
    EP['timing'] = {l['id']: l for l in json.loads(p.read_text())}


def begin(sky_name='day', **k): return start(EP['length'], tuple(EP.get('size', (1920, 1080))), sky_name, **k)


def words(line): return EP['timing'][line]['words']


def T(line, word=None):
    """Second at which a line, or a word in it, is spoken. Hang everything on this: a new voice then moves the pictures too."""
    if word is None: return EP['timing'][line]['start']
    for w, a, b in words(line):
        if w.lower().strip('.,!?:;"') == word.lower(): return a
    raise SystemExit(f'Line {line} has no word "{word}"')


def end(line): return EP['timing'][line]['end']
