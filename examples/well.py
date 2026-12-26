"""Four props for a scene at the well: stone_well, wood_bucket, rope, autumn_leaves.
  python3 kit/make.py model examples/well.py
Pull the bucket up: key(part(well, 'rope'), 'scale', t, (1, 1, .5)) makes the rope shorter, move(bucket, ...) lifts the bucket."""
import bmesh, bpy, math, random


def shape(name, make, color, at=(0, 0, 0)):
    b = bmesh.new(); make(b); bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for c in color if isinstance(color, tuple) else (color,): me.materials.append(toon(c))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = at; return o


def turned(name, profile, color, seg=48, **k):
    """A hollow round thing: the profile (radius, height) goes once around"""
    def make(b):
        R = [[b.verts.new((r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), z)) for r, z in profile] for i in range(seg)]; n = len(profile)
        for i in range(seg):
            for j in range(n): b.faces.new((R[i][j], R[(i + 1) % seg][j], R[(i + 1) % seg][(j + 1) % n], R[i][(j + 1) % n]))
    o = shape(name, make, color, **k); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40)); return o


def twist(name, z0, z1, r=.028, color='#F4E4C1', at=(0, 0, 0)):
    """Rope of three strands"""
    n = max(4, round((z1 - z0) / .02)); m = 18
    def make(b):
        R = []
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n; R.append([b.verts.new((q * math.cos(a), q * math.sin(a), z)) for a in [j * math.tau / m for j in range(m)] for q in [r * (.70 + .30 * abs(math.cos(1.5 * (a - z * 16))))]])
        for i in range(n):
            for j in range(m): b.faces.new((R[i][j], R[i][(j + 1) % m], R[i + 1][(j + 1) % m], R[i + 1][j]))
        b.faces.new(R[0]); b.faces.new(R[-1])
    o = shape(name, make, color, at); o.data.shade_smooth(); return o


# 1. the well: hollow, with water far down. The rope hangs from the beam, its origin is at the top
P = [turned('tube', [(.62, 0), (.62, .72), (.50, .72), (.50, 0)], '#C9B79C'),
     turned('tube', [(.65, .71), (.67, .73), (.67, .79), (.65, .81), (.50, .81), (.48, .79), (.48, .73), (.50, .71)], '#E3D5BC'),
     tube(r=.51, height=.02, color='#2E6E9E', at=(0, 0, .30), bevel=0)]
for i in range(26):                                             # stones in four rows, each row shifted, every one a little different
    a = (i // 4 + (i % 4) * .37) * math.tau / 6.5 + (i % 3) * .06; P.append(block((.24 + (i * 5 % 4) * .03, .06, .13), ('#B09C80', '#BBA88C')[i % 3 == 0], at=(.60 * math.cos(a), .60 * math.sin(a), .10 + (i % 4) * .165), rot=(0, 0, math.degrees(a) + 90), bevel=.02, line=.006))
for s in (-1, 1): P.append(block((.10, .10, 1.9), '#8A5A34', at=(s * .72, 0, .95), line=.012))
P += [block((1.8, .12, .12), '#7A4E2C', at=(0, 0, 1.9), line=.012), ring(r=.066, thick=.028, color='#F4E4C1', at=(0, 0, 1.9), rot=(0, 90, 0), scale=(1.15, 1.15, 1), line=.008, seg=32)]
save_model(group('stone_well', *P, twist('rope', -1.45, 0, at=(0, 0, 1.84))), line=.012)

# 2. the bucket: 0.3 m, with water and a handle that swings around its own two ends
wood = turned('tube', [(.17, 0), (.21, .30), (.185, .30), (.15, .03), (.001, .03), (.001, 0)], '#D08A4A')
hoops = [turned('ring', [(r - .01, z), (r + .008, z), (r + .012, z + .03), (r - .006, z + .03)], '#8D97A5') for r, z in ((.178, .05), (.202, .235))]
water = tube(r=.175, height=.02, color='#6FC3F0', at=(0, 0, .245), bevel=0); water.name = 'water'
handle = ring(r=.212, thick=.010, color='#8D97A5', at=(0, 0, .28), part_of=.5, seg=48); handle.name = 'handle'
handle.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
save_model(group('wood_bucket', wood, *hoops, water, handle), line=.007)

# 3. two metres of rope, tied at both ends
save_model(group('rope', twist('tube', 0, 2), *[ring(r=.024, thick=.014, color='#D9B77E', at=(0, 0, z), seg=24) for z in (.05, .08, 1.92, 1.95)]), line=.008)

# 4. leaves on the ground, about 2.6 x 2 m. Put several side by side, each with another turn
random.seed(2)
LEAF = [(0, -.075), (.035, -.05), (.062, -.008), (.030, .030), (0, .085), (-.030, .030), (-.062, -.008), (-.035, -.05)]


def scatter(b):
    for i in range(110):
        a = random.uniform(0, math.tau); d = random.random() ** .6; s = random.uniform(.8, 1.25)
        M = Matrix.Translation((1.25 * d * math.cos(a), .95 * d * math.sin(a), .03 + .03 * random.random())) @ Euler((random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(0, math.tau))).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
        lo, hi = ([b.verts.new(M @ Vector((x, y, z + abs(x) * .35))) for x, y in LEAF] for z in (0, .008)); n = len(LEAF)
        F = [lo[::-1], hi, *[(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]) for j in range(n)]]; c = random.randrange(4)
        for q in F: b.faces.new(q).material_index = c


save_model(group('autumn_leaves', shape('block', scatter, ('#F08A1E', '#E2571E', '#F6B93B', '#C9401C'))), line=.005)
