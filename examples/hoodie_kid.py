"""A new character made from the hero: other colours, no scarf, and a hoodie that moves with the chest.
  python3 kit/make.py model examples/hoodie_kid.py
Because the skeleton stays, pose(), face(), look(), walk(), hold() and talk() work at once."""
import bpy
HOODIE, HOOD, TROUSERS, SKIN, CORD, TIP = '#2F6BFF', '#1D49C4', '#2B3350', '#F6F2FF', '#7FE3F2', '#C9F6FC'
kid = use('hero', shadow=False)
kid.name = kid['model'] = 'hoodie_kid'
rig = rig_of(kid)

# 1. the scarf goes
bpy.data.objects.remove(part(kid, 'Scarf_mesh'))


# 2. colours. The names stay, so colour(kid, 'Jacket', '#FF8800') still works
def named(name, color):
    m = bpy.data.materials.get(name)
    if not m: m = toon(color).copy(); m.name = name
    group_ = next(x for x in m.node_tree.nodes if x.type == 'GROUP')
    group_.inputs[0].default_value = (*rgb(color), 1); m.diffuse_color = (*rgb(color), 1); return m


for name, color in (('Jacket', HOODIE), ('Trousers', TROUSERS), ('Skin', SKIN)): named(name, color)


# 3. shapes that follow one bone, joined into one mesh
def wear(name, shapes, bone='chest', line=.012):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pb = rig.pose.bones[bone]; back = (pb.matrix @ pb.bone.matrix_local.inverted()).inverted()     # from the idle pose to the pose the skeleton was built in
    for o in shapes:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(back @ o.matrix_world)
        o.modifiers.clear(); o.data = me; o.matrix_world.identity()
    with bpy.context.temp_override(active_object=shapes[0], selected_editable_objects=shapes): bpy.ops.object.join()
    o = shapes[0]; o.name = o.data.name = name; o.parent = rig
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, 'REPLACE')
    m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rig
    return outline(o, line)


jacket, hood, cord, tip = named('Jacket', HOODIE), named('Hood', HOOD), named('Cord', CORD), named('CordTip', TIP)
wear('Hood_mesh', [
    ring(r=.20, thick=.135, color=jacket, at=(0, 0, .885), rot=(-10, 0, 0), scale=(1.12, 1, .8), seg=48),
    ball(r=.25, color=hood, at=(0, .235, .90), rot=(20, 0, 0), scale=(1.12, .62, .86))])
cords = []
for x in (-.075, .075):
    cords.append(tube(r=.012, height=.17, color=cord, at=(x, -.268, .755), rot=(-6, 0, 0), bevel=.004, seg=16))
    cords.append(tube(r=.019, height=.05, color=tip, at=(x, -.277, .655), bevel=.006, seg=16))
wear('Cords_mesh', cords, line=.007)

part(kid, 'Face').data.shape_keys.animation_data_clear()              # use() gave it a first face; the new model starts clean
save_model(kid, kind='characters', line=0)
