"""Runs inside Blender for make.py: turns models/*/*.blend into small .glb.gz files for the browser path (glTF, zipped).
Shapes keep Blender's numbers (Z is up, metres), so a scene uses the same positions in both paths.
Characters with a rig also carry their skeleton, their faces, and every pose as bone rotations."""
import bpy, gzip, json, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import toon
R = lambda v: [round(float(x), 5) for x in v]


class Glb:
    def __init__(self): self.j = dict(asset=dict(version='2.0', generator='What If Toon Kit'), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[]); self.b = b''
    def acc(self, a, kind, norm=False, target=None):
        c = {np.dtype('i1'): 5120, np.dtype('u1'): 5121, np.dtype('i2'): 5122, np.dtype('u2'): 5123, np.dtype('u4'): 5125, np.dtype('f4'): 5126}[a.dtype]; n = dict(SCALAR=1, VEC3=3, VEC4=4, MAT4=16)[kind]; size = a.dtype.itemsize * n; stride = -(-size // 4) * 4
        raw = a.tobytes() if stride == size or n == 1 else np.pad(a.reshape(len(a), -1), ((0, 0), (0, (stride - size) // a.dtype.itemsize))).tobytes()
        v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(raw)); self.b += raw + b'\0' * (-len(raw) % 4)
        if target: v['target'] = target
        if target == 34962 and stride != size: v['byteStride'] = stride
        self.j['bufferViews'].append(v); d = dict(bufferView=len(self.j['bufferViews']) - 1, componentType=c, count=a.size // n, type=kind)
        if norm: d['normalized'] = True
        if target == 34962 and kind == 'VEC3': d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        self.j['accessors'].append(d); return len(self.j['accessors']) - 1
    def node(self, parent=None, **k):
        self.j['nodes'].append(k); i = len(self.j['nodes']) - 1
        if parent is not None: self.j['nodes'][parent].setdefault('children', []).append(i)
        return i
    def save(self, p):
        self.j['buffers'] = [dict(byteLength=len(self.b))]; self.j['materials'] = [dict(name='Toon')]; t = json.dumps(self.j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
        raw = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(t) + 8 + len(self.b)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(self.b), 0x004E4942) + self.b; p.write_bytes(gzip.compress(raw, 9, mtime=0))


def srgb(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055)


def corners(o, me):
    """Per triangle corner: vertex, normal, colour, material"""
    me.calc_loop_triangles(); n = len(me.loop_triangles); lo = np.empty(n * 3, 'i4'); me.loop_triangles.foreach_get('loops', lo); vi = np.empty(n * 3, 'i4'); me.loop_triangles.foreach_get('vertices', vi); mi = np.empty(n, 'i4'); me.loop_triangles.foreach_get('material_index', mi); mi = np.repeat(mi, 3)
    nl = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', nl); nl = nl.reshape(-1, 3)[lo]; col = np.ones((n * 3, 3)); at = me.attributes.get('Color')
    for i, m in enumerate(me.materials):
        g = m and m.use_nodes and next((x for x in m.node_tree.nodes if x.type == 'GROUP'), None)
        if not g: continue
        if g.inputs[0].is_linked and at: q = np.empty(len(at.data) * 4, 'f4'); at.data.foreach_get('color_srgb', q); q = q.reshape(-1, 4)[:, :3]; q = q[vi if at.domain == 'POINT' else lo]; col[mi == i] = q[mi == i]
        elif not g.inputs[0].is_linked: col[mi == i] = srgb(g.inputs[0].default_value[:3])
    return vi, nl, col, mi


def mesh(g, me, sel, vi, nl, col, move, skin=None, keys=None):
    """One drawable part. Equal corners are shared. _SMOOTH is the direction the ink outline grows in."""
    vi, nl, col = vi[sel], nl[sel], col[sel]; co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) + np.asarray(move, 'f4'); sm = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('normal', sm); sm = sm.reshape(-1, 3)
    pack = np.concatenate([vi[:, None], np.round(nl * 127).astype('i4'), np.round(col * 255).astype('i4')], 1); u, inv = np.unique(pack, axis=0, return_inverse=True); inv = inv.ravel(); v = u[:, 0]; P = co[v]; A = {}; T = {}
    if skin is None and keys is None:
        lo, hi = P.min(0), P.max(0); s = float(max((hi - lo).max() / 2, 1e-6)); c = (lo + hi) / 2; A['POSITION'] = g.acc(np.round((P - c) / s * 32767).astype('i2'), 'VEC3', True, 34962); T = dict(translation=R(c), scale=[s] * 3)
    else: A['POSITION'] = g.acc(P.astype('f4'), 'VEC3', False, 34962)
    A['NORMAL'] = g.acc(u[:, 1:4].astype('i1'), 'VEC3', True, 34962); A['_SMOOTH'] = g.acc(np.round(sm[v] * 127).astype('i1'), 'VEC3', True, 34962); A['COLOR_0'] = g.acc(np.concatenate([u[:, 4:7], np.full((len(u), 1), 255)], 1).astype('u1'), 'VEC4', True, 34962)
    if skin: A['JOINTS_0'] = g.acc(skin[0][v].astype('u1'), 'VEC4', False, 34962); A['WEIGHTS_0'] = g.acc(skin[1][v].astype('u1'), 'VEC4', True, 34962)
    p = dict(attributes=A, indices=g.acc(inv.astype('u2' if len(u) < 65535 else 'u4'), 'SCALAR', False, 34963), material=0)
    if keys: p['targets'] = [dict(POSITION=g.acc((k[v]).astype('f4'), 'VEC3', False, 34962)) for k in keys.values()]
    return p, T


def bake(o):
    """The shape as Blender shows it, without outline, rig and mirror helpers. Vertex groups stay."""
    ink = o.modifiers.get('Ink'); w = ink.thickness if ink else 0
    for m in o.modifiers: m.show_viewport = m.type not in ('ARMATURE', 'CORRECTIVE_SMOOTH', 'SOLIDIFY')
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); return me, w


def export(path):
    path = Path(path); toon.start(1); root = toon.use(path.stem, shadow=False); bpy.context.view_layer.update(); g = Glb(); fam = toon.family(root)[1:]; rig = next((o for o in fam if o.type == 'ARMATURE'), None)
    top = g.node(name=path.stem, rotation=[-.70710678, 0, 0, .70710678])                       # glTF is Y up; toon.js takes this turn off again
    if rig: return rigged(path, g, top, rig, fam)
    own = [o for o in fam if o.type == 'EMPTY' or o.name.split('.')[0] not in ('ball', 'block', 'tube', 'ring')]; loose = [o for o in fam if o not in own]
    for o in own + ([loose] if loose else []):
        L = o if isinstance(o, list) else [o]; name = path.stem if o is loose else o.name.rsplit('.', 1)[0] if o.name[-4:-3] == '.' else o.name; t = (0, 0, 0) if o is loose else o.matrix_world.translation; n = g.node(top, name=name, translation=R(t))
        for x in L:
            if x.type != 'MESH': continue
            me, w = bake(x); M = x.matrix_world.copy()
            if o is loose or M.to_3x3() != M.to_3x3().Identity(3): M.translation -= toon.Vector(t); me.transform(M)
            vi, nl, col, mi = corners(x, me); s = np.array([m is None or m.name.split('.')[0] != 'Ink' for m in me.materials] or [True])[mi]
            if s.any(): p, T = mesh(g, me, s, vi, nl, col, (0, 0, 0)); g.j['meshes'].append(dict(primitives=[p])); g.node(n, mesh=len(g.j['meshes']) - 1, extras=dict(ink=round(w, 5)), **T)
    g.save(path.with_suffix('.glb.gz'))


def rigged(path, g, top, rig, fam):
    B = [b for b in rig.data.bones if b.use_deform]; up = lambda b: next((p for p in b.parent_recursive if p.use_deform), None); idx = {}; J = [b.name for b in B]
    def local(M, b): p = up(b); return (M[p.name].inverted() if p else toon.Matrix()) @ M[b.name]
    rest = {b.name: b.matrix_local for b in B}
    for b in B: l, q, _ = local(rest, b).decompose(); idx[b.name] = g.node(idx[up(b).name] if up(b) else top, name=b.name, translation=R(l), rotation=R((q.x, q.y, q.z, q.w)))
    ib = g.acc(np.array([[rest[n].inverted()[r][c] for c in range(4) for r in range(4)] for n in J], 'f4'), 'MAT4'); g.j['skins'] = [dict(joints=[idx[n] for n in J], inverseBindMatrices=ib)]
    for o in fam:
        if o.type != 'MESH': continue
        keys = None
        if o.data.shape_keys:
            K = o.data.shape_keys.key_blocks; w = 0; me = o.data; read = lambda k: np.array([d.co for d in k.data], 'f4'); base = read(K[0]); keys = {k.name: read(k) - base for k in K[1:]}
        else: me, w = bake(o)
        W = np.zeros((len(me.vertices), len(J))); gi = {i: J.index(v.name) for i, v in enumerate(o.vertex_groups) if v.name in J}
        for v in me.vertices:
            for e in v.groups:
                if e.group in gi: W[v.index, gi[e.group]] = e.weight
        j4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, j4, 1); w4 = w4 / np.maximum(w4.sum(1, keepdims=True), 1e-6); q4 = np.round(w4 * 255); q4[:, 0] += 255 - q4.sum(1); vi, nl, col, mi = corners(o, me)
        for i, m in enumerate(me.materials):
            if not m or m.name.split('.')[0] == 'Ink' or not (mi == i).any(): continue
            p, T = mesh(g, me, mi == i, vi, nl, col, (0, 0, 0), (j4, q4), keys); d = dict(primitives=[p])
            if keys: d['weights'] = [0] * len(keys); d['extras'] = dict(targetNames=list(keys))
            g.j['meshes'].append(d); g.node(top, name=m.name.split('.')[0], mesh=len(g.j['meshes']) - 1, skin=0, extras=dict(ink=round(w, 5), part=m.name.split('.')[0]))
    poses = {}; pb = rig.pose.bones; acts = rig.parent['actions'] if rig.parent else {}
    for name in toon.POSES:
        for mirror in (False, True):
            for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
            toon._apply_pose(rig, acts[name], None, mirror); rig.update_tag(); bpy.context.view_layer.update(); M = {b.name: pb[b.name].matrix.copy() for b in B}; out = []
            for b in B: l, q, _ = local(M, b).decompose(); out += [round(x, 4) for x in (q.x, q.y, q.z, q.w, *l)]
            poses[name + ('~' if mirror else '')] = out
    g.j['nodes'][top]['extras'] = dict(joints=J, poses=poses); g.save(path.with_suffix('.glb.gz'))


if __name__ == '__main__':
    for p in sys.argv[sys.argv.index('--') + 1:]: export(p); print('glb', Path(p).stem, round(Path(p).with_suffix('.glb.gz').stat().st_size / 1e6, 2), flush=True)
