"""Generate the editable FF-01 blockout. Run from repo root with Blender 4.3."""

import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/models/akizuki"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0


def group(name):
    global col
    col = bpy.data.collections.new(name)
    sc.collection.children.link(col)


def paint(name, rgb, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = m.diffuse_color
    shader.inputs["Emission Color"].default_value = m.diffuse_color
    shader.inputs["Emission Strength"].default_value = glow
    return m


ivory = paint("Ceramic", (0.78, 0.69, 0.55))
grey = paint("Secondary armor", (0.4, 0.37, 0.33))
steel = paint("Gunmetal", (0.135, 0.16, 0.19))
dark = paint("Structure", (0.042, 0.055, 0.077))
black = paint("Bores", (0.009, 0.012, 0.018))
red = paint("Vermilion", (0.65, 0.053, 0.023))
gold = paint("Insignia", (0.98, 0.47, 0.034))
amber = paint("Glazing", (1, 0.32, 0.016), 1.6)
blue = paint("Drive", (0.02, 0.62, 0.93), 2)


def point(x, s, z):
    return Vector((x, 90 - s, z))


def put(name, data, loc):
    o = bpy.data.objects.new(name, data)
    col.objects.link(o)
    o.location = loc
    return o


def solid(name, verts, faces, mat, b=0.12):
    center = sum(verts, Vector()) / len(verts)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v - center for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    o = put(name, mesh, center)
    if b:
        bevel = o.modifiers.new("Edge break", "BEVEL")
        bevel.width = b
        bevel.segments = 2
    return o


def loft(name, rings, mat, b=0.12):
    n = len(rings[0])
    verts = sum(rings, [])
    faces = [list(range(n)), list(range(len(verts) - n, len(verts)))]
    for i in range(len(verts) - n):
        j = i + 1 if (i + 1) % n else i + 1 - n
        faces.append((i, j, j + n, i + n))
    return solid(name, verts, faces, mat, b)


def hull(name, rows, mat, x=0, b=0.16):
    # Sections are (station, half beam, bottom, top, chamfer).
    rings = []
    for s, w, l, h, c in rows:
        rings.append(
            [
                point(x + u, s, z)
                for u, z in [
                    (-w + c, h),
                    (w - c, h),
                    (w, h - c),
                    (w, l + c),
                    (w - c, l),
                    (-w + c, l),
                    (-w, l + c),
                    (-w, h - c),
                ]
            ]
        )
    return loft(name, rings, mat, b)


def tier(name, s, t, w, l, h, mat, rake=1, x=0):
    def rim(a, d, k, z):
        c = min(k * 0.4, (d - a) * 0.2, 2)
        return [
            point(x + u, v, z)
            for u, v in [
                (-k + c, a),
                (k - c, a),
                (k, a + c),
                (k, d - c),
                (k - c, d),
                (-k + c, d),
                (-k, d - c),
                (-k, a + c),
            ]
        ]

    return loft(
        name, [rim(s, t, w, l), rim(s + rake, t - rake * 0.6, w - rake * 0.48, h)], mat
    )


def shaft(name, a, b, r, mat, end=None):
    axis = (b - a).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    circle = [
        u * math.cos(i * math.pi / 16) + v * math.sin(i * math.pi / 16)
        for i in range(32)
    ]
    return loft(
        name,
        [[p + d * k for d in circle] for p, k in [(a, r), (b, end or r)]],
        mat,
        min(0.07, r * 0.1),
    )


def tube(name, x, s, t, z, r, m, end=None):
    return shaft(name, point(x, s, z), point(x, t, z), r, m, end)


group("01   Spine and foredeck")
hull(
    "Spine",
    [
        (22, 4, -3, 1, 1.4),
        (32, 6, -3.5, 2, 1.4),
        (37, 8, -14, 3, 2),
        (45, 10, -17, 5, 3),
        (58, 13, -17, 5, 3),
        (128, 13, -14, 6, 3),
        (154, 12, -11, 7, 3),
        (163, 12, -6, 7, 2),
    ],
    dark,
)


# A straight lower edge in profile and two rising planes when seen head-on.
# The central return drops only behind the exposed barrels.
def prow_section(s, w, top, base, rise, c):
    return [
        point(x, s, z)
        for x, z in [
            (-w + c, top),
            (w - c, top),
            (w, top - c),
            (w, base + rise),
            (0.64, base + min(rise * 0.65, 1.35)),
            (0.64, base),
            (-0.64, base),
            (-0.64, base + min(rise * 0.65, 1.35)),
            (-w, base + rise),
            (-w, top - c),
        ]
    ]


loft(
    "Beak",
    [
        prow_section(*row)
        for row in [
            (0, 0.95, -4, -5.6, 0.4, 0.24),
            (8, 3, 0, -5.6, 1.6, 1),
            (28, 9, 4, -5.6, 4.3, 2),
            (36, 11.6, 4.3, -5.6, 5, 2),
            (39, 12, 4.5, -8.35, 6.95, 2),
            (48, 14, 5.35, -10, 6, 3),
            (93, 16, 5.35, -10, 4, 3),
            (100, 14, 5, -7, 3, 2),
        ]
    ],
    ivory,
    0.09,
)
hull(
    "Dorsal trench",
    [(8, 1, -1, 0.4, 0.35), (26, 4, 1, 6, 1), (43, 8, 2, 7.1, 1), (98, 9, 2, 7, 1)],
    steel,
)
hull(
    "Prow ridge",
    [(10, 0.8, -0.5, 1, 0.3), (23, 3, 3, 5.8, 0.7), (34, 3.4, 4, 6.5, 0.7)],
    ivory,
)
tier("Forward deck", 40, 95, 10.8, 4.4, 6.44, dark, 1)
raised_seat = 12.35
tier("Raised deck", 69, 106, 8, 6, 10, steel, 3)
tier("Raised plinth", 77, 97, 7.4, 9.8, raised_seat, dark, 1.5)
tier("Ventral socket", 65, 93, 8, -20, -16, steel, 1)
hull(
    "Keel",
    [
        (36, 6, -16, -8, 2),
        (42, 10, -19.4, -9, 2),
        (85, 10, -19.4, -8, 2),
        (136, 10, -17, -6, 2),
        (156, 9, -11, -6, 2),
    ],
    steel,
)

for sign, side in [(-1, "Port"), (1, "Starboard")]:
    group("02   " + side + " armor")

    def plate(name, rows, mat=ivory):
        loft(name, [[point(sign * x, s, z) for x, z in ring] for s, ring in rows], mat)

    def cheek(w, h, l):
        return [(w - 7, h), (w - 3, h), (w, h - 2), (w, l + 3), (w - 3, l), (w - 7, l)]

    plate(
        "Forward cheek",
        [
            (25, cheek(8, 3.8, -1.8)),
            (39, cheek(12.6, 5.6, -1.6)),
            (47, cheek(15, 6, -10.8)),
            (55, cheek(17.5, 6, -11)),
            (94, cheek(17.5, 6, -11)),
            (103, cheek(16, 5, -7)),
        ],
    )
    # Follow the facets of the cheek as the bands wrap over the chine.
    for start in (66, 75):
        line = [
            (14.6, -11.04, 0),
            (17.54, -8, 2),
            (17.54, 4, 7.8),
            (14.5, 6.04, 9),
            (10.6, 6.04, 6),
        ]
        loft(
            "Recognition band",
            [
                [
                    point(sign * (x - d), start + a + u, z - d)
                    for d, u in [(0, 0), (0, 4), (0.08, 4), (0.08, 0)]
                ]
                for x, z, a in line
            ],
            red,
            0,
        )
    for s in (55, 61, 67):

        def star(x):
            return [
                point(
                    sign * x,
                    s + r * math.sin(i * math.pi / 5),
                    0.6 + r * math.cos(i * math.pi / 5),
                )
                for i in range(10)
                for r in [1.98 if i % 2 == 0 else 0.88]
            ]

        loft("Fleet star", [star(17.34), star(17.61)], gold, 0.04)
        # Repeat the insignia along the deck as shown in plan.
        loft(
            "Deck star",
            [
                [
                    point(
                        sign * (12.55 + r * math.cos(i * math.pi / 5)),
                        s + r * math.sin(i * math.pi / 5),
                        z,
                    )
                    for i in range(10)
                    for r in [1.53 if i % 2 == 0 else 0.7]
                ]
                for z in (5.85, 6.14)
            ],
            gold,
            0.03,
        )
    hull(
        "Machinery belt",
        [
            (53, 2, -14, 1, 1),
            (93, 3, -14, 3, 2),
            (145, 3, -12, 3, 2),
            (159, 2, -10, 3, 1),
        ],
        steel,
        sign * 12.6,
    )
    for a, d in [(40, 63), (64, 83), (84, 98), (100, 117), (118, 135), (136, 149)]:
        z = -20 if a < 90 else -18 if a < 135 else -16

        def skirt(t):
            w = min(16.3, 11.4 + (t - 40) * 0.22)
            return [(w - 7, z + 8), (w - 1, z + 8), (w, z + 6), (w - 3, z), (w - 8, z)]

        loft(
            "Chin skirt",
            [
                [
                    point(sign * x, s + (height - z) * 0.48, height)
                    for x, height in skirt(s)
                ]
                for s in (a, d)
            ],
            grey if a in (64, 118) else ivory,
        )
    loft(
        "Breech surround",
        [
            [
                point(sign * x, s, z)
                for x, s in [
                    (inner, edge),
                    (outer, edge + 1),
                    (outer, edge + 5),
                    (inner, edge + 5),
                ]
            ]
            for edge, z, inner, outer in [
                (37, -1, 8, 11.5),
                (44, -10.5, 11.2, 13.5),
                (46, -13, 10.7, 13),
                (40, -19.85, 5.5, 8.5),
            ]
        ],
        ivory,
    )
    # Tuck the socket beneath the center ridge, leaving the side gap open.
    hull(
        "Socket liner",
        [
            (21, 0.65, -5.7, -3.1, 0.45),
            (24, 1.1, -6.8, -3.1, 0.5),
            (32, 1.1, -6.8, -3.1, 0.5),
            (35, 1.6, -7.5, -3.1, 0.5),
        ],
        dark,
        sign * 1.35,
    )
    tube("Socket light", sign * 2.4, 23.5, 31, -6.12, 0.23, amber)
    for a, d in [(94, 116), (117, 135)]:
        tier("Belly panel", a, d, 3.9, -18.2, -14, ivory, 1.3, sign * 7.3)
    for a, d, w in [(95, 103, 16), (118, 135, 16), (136, 152, 15.9), (153, 162, 14.7)]:
        plate("Aft belt", [(s, cheek(w, 6, -5)) for s in (a, d)])
    hull(
        "Drive shield",
        [
            (141, 4.5, 4, 8, 1.4),
            (147, 6.5, 3, 10.4, 2.4),
            (159, 6.5, 3, 10, 2.5),
            (162, 6.2, 2, 8.6, 2),
        ],
        ivory,
        sign * 7.45,
    )
    for lateral in (10.9, 14.5):
        shaft(
            "Deck crossmember",
            point(sign * lateral, 101, 6.25),
            point(sign * (25.4 - lateral), 118, 6.25),
            0.38,
            steel,
        )
    tier("Truss bed", 100, 119, 2.55, 4.2, 6, dark, 0.15, sign * 12.7)
    for a, d in [(94, 102), (118, 144)]:
        tier(
            "Shoulder", a, d, 4.3, 4, 10.2 if a < 110 else 12.4, ivory, 2.6, sign * 10.5
        )
    for z in (-4, 4):
        shaft(
            "X brace",
            point(sign * 15.85, 102, z),
            point(sign * 15.85, 118, -z),
            0.52,
            grey,
        )
    for s, t, z, x in [(98, 113, -7, 15.6), (126, 134, 7.6, 14.23)]:
        tube("Running lights", sign * x, s, t, z, 0.27, amber)

hull(
    "Ventral trench",
    [
        (91, 3.3, -19.65, -16, 0.45),
        (112, 3.3, -18.6, -15, 0.45),
        (134, 3.3, -18.4, -13, 0.45),
        (143, 3.3, -15, -12, 0.45),
    ],
    dark,
)
for x in (-2.85, 2.85):
    shaft("Keel crossmember", point(x, 110, -18.75), point(-x, 123, -18.7), 0.43, grey)
for s in (95, 99, 103, 126, 129, 132):
    z = -19.63 + (s - 91) * 0.05 if s < 110 else -18.48
    shaft("Keel rib", point(-2.6, s, z), point(2.6, s, z), 0.38, steel)
group("03   Twin drives")
for x in (-7.5, 7.5):
    for s, t, r, m in [
        (154, 164, 7.35, dark),
        (163, 168, 7.4, steel),
        (168, 169, 7.3, grey),
        (169, 175, 6.8, dark),
        (175, 179, 6.35, steel),
        (179, 180, 6, dark),
        (179.80, 180, 5.1, blue),
        (179.85, 180, 3.4, black),
    ]:
        tube("Drive ring", x, s, t, 0, r, m)
    # Concentric disks sit in front of the backing plate.
    for obj in list(col.objects)[-3:-1]:
        obj.location.y += 0.10 if obj.data.materials[0] == dark else 0.04

group("04   Command tower")
tier("Citadel", 94, 143, 10, 6, 17, dark, 6)
tier("Bridge belt", 98, 139, 8.9, 13.2, 15.5, steel, 1)
tier("Aft riser", 136, 151, 6.4, 6, 12.4, steel, 2)
tier("Drive saddle", 148, 162, 5.4, 4, 9.35, grey, 2)
hull(
    "Lower transom",
    [(147, 10, -14, -6, 2.6), (154, 11, -12, -5, 3), (161, 10, -9, -4, 2)],
    grey,
)
tier("Slope", 94, 114, 7.5, 9, 17.4, ivory, 5)
tier("Lower bridge", 99, 133, 8.4, 15, 18.4, dark, 2)
tier("Lower glass", 99.6, 131, 8.3, 18.25, 19.65, amber, 0.4)
tier("Lower visor", 100, 132, 8.7, 19.6, 21.1, ivory, 1)
tier("Upper bridge", 112, 133, 5.5, 20.5, 22.7, steel, 1)
tier("Upper glass", 112.5, 131, 5.5, 22.55, 24.2, amber, 0.5)
tier("Crown", 113, 132, 6, 24, 25.6, ivory, 1.2)
shaft("Whip", point(0, 124, 25), point(0, 124, 33), 0.42, dark, 0.12)
for x in (-3.7, 3.7):
    tier("Mast seat", 129, 141, 3, 16, 21, grey, 1, x)
    a, b = point(x, 133, 20), point(x, 154, 43)
    shaft("Mast", a, b, 0.8, steel, 0.3)
    shaft("Sleeve", a, a.lerp(b, 0.32), 1.15, dark, 0.88)
    shaft("Beacon", b, b + Vector((0, 0, 0.72)), 0.58, amber)

group("05   Bow battery")
for x in (-4.5, 4.5):
    tube("Bow barrel", x, 0, 32, -13, 1.94, steel)
    tube("Muzzle", x, 0, 1.8, -13, 2.04, dark)
    tube("Bore", x, 0, 0.3, -13, 1.46, black)
    tube("Collar", x, 29, 36, -13, 2.9, dark, 3.4)
    hull(
        "Breech",
        [(33, 3.5, -17, -9, 1), (36, 4, -18, -7, 1.8), (46, 4, -18, -7, 2)],
        steel,
        x,
    )
    # Recess behind the exposed muzzle face.
    for obj in list(col.objects)[-5:-3]:
        obj.location.y -= 0.04 if obj.name.startswith("Muzzle") else 0.08
for side in (-1, 1):
    # Stacked light pairs toe out together to clear the wider forward cheeks.
    for s, z in [(57, -11.1), (137, -8.55)]:
        tube("Light mantlet", side * 15.88, s - 2, s + 5, z, 1.55, dark)
        for dz in (-0.56, 0.56):
            shaft(
                "Light barrel",
                point(side * 16.22, s, z + dz),
                point(side * 17.05, s - 10, z + dz),
                0.47,
                steel,
            )
    for s, x, z in [(35, 6, 4), (97, 11, 9), (150, 10, 10.4)]:
        tier("PD placeholder", s - 2, s + 2, 1.65, z - 0.6, z + 1, steel, 0.7, side * x)


def attach(obj, parent):
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Translation(-parent.location)


for label, s, seat, up in [
    ("A", 55, 7, 1),
    ("B", 86, raised_seat, 1),
    ("C", 79, -20, -1),
]:
    group("06   Turret " + label)
    axis = seat + up * 3.9
    yaw = put(label + " traverse", None, point(0, s, seat))
    yaw.empty_display_type = "PLAIN_AXES"
    shaft(
        "Barbette",
        point(0, s, seat - up * 0.4),
        point(0, s, seat + up * 1.5),
        5.9,
        dark,
    )
    attach(
        tier(
            "Gunhouse", s - 7, s + 6.5, 5.8, seat + up * 1.35, seat + up * 6, ivory, 2
        ),
        yaw,
    )
    pitch = put(label + " elevation", None, point(0, s - 5, axis))
    for x in (-1.75, 1.75):
        for a, b, r, m in [
            (5, 10, 1.15, dark),
            (9, 20, 0.88, steel),
            (19, 20.4, 0.96, dark),
        ]:
            attach(tube(label + " tube", x, s - b, s - a, axis, r, m), pitch)
    attach(pitch, yaw)

group("07   Review")
sc.world = bpy.data.worlds.new("Softbox")
sc.world.color = (0.46, 0.52, 0.63)
for name, loc, power in [
    ("Key", (-60, 40, 90), 2.7),
    ("Rim", (50, -90, 45), 2.0),
    ("Bounce", (-20, 40, -75), 1.25),
]:
    light = bpy.data.lights.new(name, "SUN")
    light.energy = power
    light.angle = 0.16
    lamp = put(name, light, loc)
    lamp.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"
sc.cycles.samples = 14
sc.cycles.max_bounces = 2
sc.cycles.use_denoising = False
sc.render.resolution_percentage = 100
sc.render.resolution_x = 1774
sc.render.resolution_y = 887
sc.render.film_transparent = True
sc.use_nodes = True
tree = sc.node_tree
tree.nodes.clear()
layer = tree.nodes.new("CompositorNodeRLayers")
bg = tree.nodes.new("CompositorNodeAlphaOver")
bg.inputs[1].default_value = (0.019, 0.031, 0.052, 1)
tree.links.new(layer.outputs["Image"], bg.inputs[2])
tree.links.new(bg.outputs[0], tree.nodes.new("CompositorNodeComposite").inputs[0])


def camera(name, loc, scale, ref=None, aim=(0, 0, 0)):
    data = bpy.data.cameras.new(name)
    obj = put(name, data, loc)
    obj.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if name in ("Plan", "Ventral"):
        obj.rotation_euler = (
            Matrix.Rotation(math.pi / 2 if name == "Ventral" else -math.pi / 2, 4, "Z")
            @ Matrix.Rotation(math.pi if name == "Ventral" else 0, 4, "Y")
        ).to_euler()
    data.type = "ORTHO"
    data.ortho_scale = scale
    data.sensor_fit = "HORIZONTAL"
    obj.lock_location = obj.lock_rotation = (True, True, True)
    if ref:
        data.show_background_images = True
        slot = data.background_images.new()
        slot.image = bpy.data.images.load(str(DOC / (ref + "-study.png")))
        slot.alpha = 0.42
        slot.display_depth = "FRONT"
    return obj


camera("Port", (-300, -0.10, 8.41), 185.44, "port", (0, -0.10, 8.41))
camera("Starboard", (300, 0.26, 8.5), 187.18, "starboard", (0, 0.26, 8.5))
camera("Plan", (0, -0.11, 300), 186.96, "dorsal")
camera("Ventral", (0, 0, -300), 187.18, "ventral")
camera("Bow", (0, 300, 9), 54, None, (0, 0, 9))
camera("Stern", (0, -300, 9), 54, None, (0, 0, 9))
camera("Drives", (-175, -230, 90), 190, None, (0, 0, 1))
sc.camera = camera("Overview", (-195, 186, 80), 186, None, (0, 0, 11))
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_distance = 160
        space.region_3d.view_rotation = sc.camera.rotation_euler.to_quaternion()
        space.overlay.show_overlays = False
        space.shading.color_type = "MATERIAL"
        space.shading.show_cavity = True
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(
    filepath=str(ROOT / "art_source/akizuki.blend"), compress=True
)
