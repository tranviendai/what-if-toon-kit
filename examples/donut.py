"""A donut made only with code. Three ways to run it:
  python3 kit/make.py model examples/donut.py      saves it as a model of this kit
  blender --factory-startup -P examples/donut.py   shows it in Blender
  or paste it into the Text Editor in Blender and press Run"""
import bpy, math, random
random.seed(7)
if "Cube" in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects["Cube"])
add = bpy.ops.mesh
DOUGH, PINK = (.80, .42, .16), (1, .22, .46)
SUGAR = [(1, .8, .1), (.1, .6, 1), (1, 1, 1)]

# 1. the dough ring
add.primitive_torus_add(major_radius=1,
    minor_radius=.46, major_segments=64)
dough = bpy.context.object

# 2. the icing: a wavy ring on top
add.primitive_torus_add(major_radius=1,
    minor_radius=.50, major_segments=64)
icing = bpy.context.object
for v in icing.data.vertices:
    a = math.atan2(v.co.y, v.co.x)
    drip = .04 + .10 * math.sin(a * 7)
    v.co.z = max(v.co.z, drip) + .03

# 3. sixty sprinkles
sprinkles = []
for i in range(60):
    a = random.uniform(0, 6.28)
    b = random.uniform(-.75, .75)
    r = 1 + .52 * math.sin(b)
    add.primitive_uv_sphere_add(radius=.05,
        location=(r * math.cos(a), r * math.sin(a),
                  .03 + .52 * math.cos(b)),
        rotation=(a, 1.57, b * 9))
    bpy.context.object.scale.z = 2.4
    sprinkles.append(bpy.context.object)

# 4. two flat tones: light and shade
def toon(ob, color):
    m = bpy.data.materials.new("Toon")
    nodes = m.node_tree.nodes
    link = m.node_tree.links
    nodes.clear()
    geo = nodes.new("ShaderNodeNewGeometry")
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-.4, -.5, .75)
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    dark, light = ramp.color_ramp.elements
    light.position = .38
    dark.color = [c * .62 for c in color] + [1]
    light.color = [*color, 1]
    glow = nodes.new("ShaderNodeEmission")
    out = nodes.new("ShaderNodeOutputMaterial")
    link.new(geo.outputs["Normal"], dot.inputs[0])
    link.new(dot.outputs["Value"], ramp.inputs[0])
    link.new(ramp.outputs[0], glow.inputs[0])
    link.new(glow.outputs[0], out.inputs[0])
    ob.data.materials.clear()
    ob.data.materials.append(m)

toon(dough, DOUGH)
toon(icing, PINK)
for i, s in enumerate(sprinkles):
    toon(s, SUGAR[i % 3])

# 5. the black ink line
black = bpy.data.materials.new("Ink")
black.use_backface_culling = True
black.node_tree.nodes.clear()
g = black.node_tree.nodes.new("ShaderNodeEmission")
g.inputs[0].default_value = (.01, .01, .02, 1)
o = black.node_tree.nodes.new(
    "ShaderNodeOutputMaterial")
black.node_tree.links.new(g.outputs[0], o.inputs[0])
for ob in [dough, icing] + sprinkles:
    ob.data.materials.append(black)
    ink = ob.modifiers.new("Ink", "SOLIDIFY")
    ink.thickness = .016
    if ob in (dough, icing): ink.thickness = .035
    ink.offset = 1
    ink.use_flip_normals = True
    ink.material_offset = 1

# 6. change it: "make the icing blue"
# toon(icing, (.12, .55, 1)); icing.data.materials.append(black)

# 7. change it: "add a bite"
# add.primitive_uv_sphere_add(radius=.62, location=(1.15, -1.1, .1))
# bite = bpy.context.object
# bite.hide_set(True); bite.hide_render = True
# for ob in [dough, icing]:
#     cut = ob.modifiers.new("Bite", "BOOLEAN")
#     cut.object = bite
#     ob.modifiers.move(1, 0)

# 8. save it into the kit: real size (25 cm), standing on the floor, with the shared look
if "save_model" in globals():
    import toon as kit
    colors = [DOUGH, PINK] + [SUGAR[i % 3] for i in range(len(sprinkles))]
    for ob, color in zip([dough, icing] + sprinkles, colors):
        ob.name = "ball"
        ob.modifiers.clear()
        ob.data.materials.clear()
        ob.data.materials.append(kit.toon(color))
        ob.data.shade_smooth()
        ob.location.z += .46
        ob.scale = ob.scale * .17
        ob.location = ob.location * .17
        bpy.context.view_layer.update()
        ob.data.transform(ob.matrix_world)
        ob.matrix_world.identity()
        kit.outline(ob, .0035)
    save_model(group("donut", dough, icing, *sprinkles), kind="props", line=0)
