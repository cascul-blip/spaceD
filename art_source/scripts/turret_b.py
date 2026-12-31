"""Replace only Akizuki's B blockout collection in the open Blender master."""

import bpy
import bmesh
from pathlib import Path
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix

root = Path(__file__).resolve().parents[2]
doc = root / "docs/models/akizuki"
scene = bpy.context.scene
group = bpy.data.collections["06   Turret B"]
assert {o.name for o in group.objects} == {
    "B traverse",
    "B elevation",
    "Barbette.001",
    "Gunhouse.001",
    "B tube",
    *("B tube.%03d" % i for i in range(1, 6)),
}, "Use the original blockout for this targeted upgrade"
for obj in list(group.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

cer, metal, shade, iron, void, red, gold, lamp = [
    bpy.data.materials[n]
    for n in (
        "Ceramic",
        "Secondary armor",
        "Structure",
        "Gunmetal",
        "Bores",
        "Vermilion",
        "Insignia",
        "Glazing",
    )
]
base = Vector((0, 4, 12.35))
pivot = Vector((0, 4.8, 3.9))


# Geometry is authored in turret coordinates. Controls keep their local axes.
def node(name, data, parent, pos):
    ob = bpy.data.objects.new(name, data)
    group.objects.link(ob)
    ob.parent = parent
    ob.location = pos
    if not data:
        ob.empty_display_size = 0.55
    return ob


fixed = node("B socket", None, None, base)
yaw = node("B traverse", None, fixed, (0, 0, 0))
pitch = node("B elevation", None, yaw, pivot)


def part(name, verts, faces, mat, edge=0.035, parent=yaw):
    verts = [Vector(v) for v in verts]
    mid = sum(verts, Vector()) / len(verts)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v - mid for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    ob = node(name, mesh, parent, mid if parent in (fixed, yaw) else mid - pivot)
    if edge:
        mod = ob.modifiers.new("Edge break", "BEVEL")
        mod.width = edge
        mod.segments = 2
        mod.harden_normals = True
        ob.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return ob


def loft(name, rings, mat, edge=0.035, parent=yaw):
    n = len(rings[0])
    end = n * (len(rings) - 1)
    faces = [list(range(n)), list(range(end, end + n))]
    for a in range(end):
        b = a + 1 if (a + 1) % n else a - n + 1
        faces.append([a, b, b + n, a + n])
    return part(name, sum(rings, []), faces, mat, edge, parent)


def panel(name, x, y, z, w, d, h, mat, c=0.1, parent=yaw, angle=0):
    a, b = w / 2, d / 2
    c = min(c, a * 0.7, b * 0.7)
    corners = [
        (-a + c, b),
        (a - c, b),
        (a, b - c),
        (a, -b + c),
        (a - c, -b),
        (-a + c, -b),
        (-a, -b + c),
        (-a, b - c),
    ]
    return loft(
        name,
        [
            [
                (
                    x + u * cos(angle) - v * sin(angle),
                    y + v * cos(angle) + u * sin(angle),
                    k,
                )
                for u, v in corners
            ]
            for k in [z, z + h]
        ],
        mat,
        min(0.04, h * 0.22, c * 0.45),
        parent,
    )


def lathe(name, center, axis, profile, mat, parent=yaw, n=40, edge=0.018):
    # Closed radial profile allows real holes at muzzle and slide sleeve.
    matx = {
        "Z": Matrix.Identity(3),
        "Y": Matrix.Rotation(-pi / 2, 3, "X"),
        "X": Matrix.Rotation(pi / 2, 3, "Y"),
    }[axis]
    v = [
        Vector(center)
        + matx @ Vector((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z))
        for z, r in profile
        for i in range(n)
    ]
    f = []
    for i in range(len(v)):
        j = i + 1 if (i + 1) % n else i - n + 1
        f.append((i, j, (j + n) % len(v), (i + n) % len(v)))
    return part(name, v, f, mat, edge, parent)


def band(name, center, axis, a, b, r, mat, parent=yaw, inside=0.01, n=40):
    return lathe(
        name,
        center,
        axis,
        [(a, inside), (a, r), (b, r), (b, inside)],
        mat,
        parent,
        n,
        min(0.024, (b - a) / 5),
    )


def bolt(x, y, z, parent=yaw):
    band("Captive nut", (x, y, z), "Z", 0, 0.045, 0.082, iron, parent, 0.028, 8)


# Fixed segmented bearing and rotating indicator band
for z1, z2, r, m, par in [
    (-0.32, 0.56, 5.84, shade, fixed),
    (0.56, 0.69, 5.99, metal, fixed),
    (0.69, 0.83, 5.52, void, yaw),
    (0.82, 1.34, 5.71, shade, yaw),
    (1.34, 1.5, 5.86, iron, yaw),
    (1.49, 1.62, 5.43, void, yaw),
]:
    band("Race", (0, 0, 0), "Z", z1, z2, r, m, par, 3.7, 80)
for i in range(24):
    a = 2 * pi * i / 24
    loft(
        "Plinth segment",
        [
            [
                (r * cos(t), r * sin(t), z)
                for r, z in [
                    (5.76, 0.01),
                    (6.07, 0.01),
                    (6.16, 0.14),
                    (6.16, 0.51),
                    (6.04, 0.59),
                    (5.76, 0.59),
                ]
            ]
            for t in [a - 0.125, a - 0.063, a, a + 0.063, a + 0.125]
        ],
        iron,
        0.018,
        fixed,
    )
    if i % 3 == 0:
        panel(
            "Lamp bezel",
            5.71 * cos(a),
            5.71 * sin(a),
            0.87,
            0.15,
            1.23,
            0.42,
            void,
            0.04,
            yaw,
            a,
        )
        for j in [-0.32, 0, 0.32]:
            panel(
                "Index lamp",
                5.8 * cos(a) - j * sin(a),
                5.8 * sin(a) + j * cos(a),
                0.975,
                0.07,
                0.27,
                0.20,
                lamp,
                0.02,
                yaw,
                a,
            )
    else:
        panel(
            "Bearing tile",
            5.65 * cos(a),
            5.65 * sin(a),
            0.85,
            0.19,
            1.27,
            0.45,
            iron,
            0.06,
            yaw,
            a,
        )

# Shell with a genuine open throat around the tilting cradle
panel("Turntable", 0, -0.05, 1.55, 11.24, 11.9, 0.25, shade, 1.75)
panel("Rear frame", 0, -1.61, 1.85, 10.22, 8.32, 4.14, shade, 1.23)
panel("Roof seal", 0, -0.44, 5.91, 9.06, 10.08, 0.15, void, 1.03)
panel("Crown armor", 0, -0.44, 6.02, 9.15, 10.17, 0.28, cer, 1.04)
panel("Loader seal", 0, -0.76, 6.295, 4.7, 4.04, 0.054, shade, 0.55)
panel("Loader hatch", 0, -0.76, 6.34, 4.54, 3.87, 0.085, cer, 0.53)
panel("Latch well", 0, 0.73, 6.42, 1.12, 0.45, 0.026, shade, 0.09)
panel("Pull", 0, 0.72, 6.445, 0.78, 0.135, 0.075, metal, 0.035)
for side in [-1, 1]:
    for y in [-2.23, 0.66]:
        bolt(1.9 * side, y, 6.42)

    def cheek(name, stations, mat):
        return loft(
            name,
            [
                [
                    (side * x, y, z)
                    for x, z in [
                        (3.19, 1.81),
                        (5.49, 1.81),
                        (5.94, 2.38),
                        (w, h - 0.38),
                        (w - 0.45, h),
                        (3.19, h),
                    ]
                ]
                for y, w, h in stations
            ],
            mat,
            0.055,
        )

    cheek(
        "Cheek shield", [(2.95, 4.98, 6.26), (4.6, 4.98, 6.26), (7.1, 5.77, 3.18)], cer
    )
    cheek("Side armor", [(-4.45, 4.98, 6.26), (2.89, 4.98, 6.26)], cer)
    cheek("Aft bevel", [(-5.87, 4.57, 5.62), (-4.51, 4.98, 6.25)], cer)
    for y in [-2.94, 1.09]:
        loft(
            "Lower applique",
            [
                [
                    (side * x, y + u, z)
                    for u, z in [
                        (-1.78, 2.02),
                        (1.78, 2.02),
                        (1.52, 3.54),
                        (-1.52, 3.54),
                    ]
                ]
                for x in [5.49, 6.0]
            ],
            cer,
            0.062,
        )
        for u in (-1.42, 1.42):
            band(
                "Retainer",
                (0, y + u, 2.53),
                "X",
                side * 5.98,
                side * 6.04,
                0.09,
                iron,
                yaw,
                0.032,
                8,
            )
    for y in (-1.65, -0.67):
        loft(
            "Recognition stripe",
            [
                [
                    (
                        side * (5.94 - (z - 2.38) * 0.96 / 3.5 + dx),
                        y + 0.68 - 0.48 * (z - 3.56) + dy,
                        z,
                    )
                    for dx, dy in [
                        (-0.025, 0),
                        (0.028, 0),
                        (0.028, 0.51),
                        (-0.025, 0.51),
                    ]
                ]
                for z in [3.55, 5.84]
            ],
            red,
            0.005,
        )
    for y in [-4.05, 2.5, 3.39]:
        band(
            "Cheek fastener",
            (0, y, 5.48),
            "X",
            side * 5.02,
            side * 5.14,
            0.091,
            iron,
            yaw,
            0.03,
            8,
        )
    panel("Exhaust lip", side * 3.41, -3.62, 6.29, 1.62, 1.94, 0.14, metal, 0.21)
    panel("Exhaust cavity", side * 3.41, -3.62, 6.41, 1.4, 1.75, 0.065, void, 0.18)
    for k in range(5):
        panel(
            "Louver",
            side * 3.41,
            -4.25 + 0.31 * k,
            6.47,
            1.24,
            0.115,
            0.085,
            iron,
            0.04,
        )
    for y in (3.45, -4.61):
        bolt(3.6 * side, y, 6.29)
    panel("Aft grille", side * 2.38, -5.77, 2.66, 3.32, 0.14, 1.94, void, 0.04)
    for k in range(5):
        panel(
            "Aft slat",
            side * 2.38,
            -5.85,
            2.82 + 0.34 * k,
            3.14,
            0.18,
            0.12,
            iron,
            0.05,
        )

# Horizontal trunnion. Both slides share elevation but recoil independently.
band("Trunnion", pivot, "X", -3.45, 3.45, 1.78, shade, pitch)
band("Center web", pivot, "X", -0.34, 0.34, 1.92, shade, pitch)
band("Spine cap", pivot, "X", -0.24, 0.24, 1.96, iron, pitch)
for z in (3.65, 3.95, 4.25):
    panel("Index tick", 0, 6.74, z, 0.26, 0.08, 0.105, gold, 0.025, pitch)
finish = iron.copy()
finish.name = "Burnished barrel"
finish.diffuse_color = (0.064, 0.074, 0.091, 1)
shader = finish.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = finish.diffuse_color
shader.inputs["Metallic"].default_value = 0.58
shader.inputs["Roughness"].default_value = 0.32
for side, label in [(-1, "Port"), (1, "Starboard")]:
    x = side * 1.75
    band("Mantlet drum", pivot, "X", x - 1.05, x + 1.05, 1.905, shade, pitch)
    center = (x, 0, 3.9)
    for a, b, r, m in [
        (5.66, 7.35, 1.35, shade),
        (7.34, 7.62, 1.36, iron),
        (7.61, 8.15, 1.09, shade),
        (8.14, 8.29, 1.1, metal),
    ]:
        band("Guide", center, "Y", a, b, r, m, pitch, 0.91)
    for i in range(12):
        a = i * pi / 6
        band(
            "Guide nut",
            (x + 1.2 * cos(a), 0, 3.9 + 1.2 * sin(a)),
            "Y",
            7.6,
            7.69,
            0.075,
            metal,
            pitch,
            0.02,
            8,
        )
    slide = node("B recoil " + label, None, pitch, (0, 0, 0))
    band("B tube " + label, center, "Y", 6.31, 20.27, 0.854, finish, slide, 0.618, 56)
    band("Bore liner", center, "Y", 6.27, 20.335, 0.63, void, slide, 0.566, 56)
    for a, b, r, m in [
        (10, 10.21, 0.92, metal),
        (18.44, 18.7, 0.935, metal),
        (18.7, 20.19, 0.942, shade),
        (20.19, 20.4, 0.96, metal),
    ]:
        band("Barrel collar", center, "Y", a, b, r, m, slide, 0.64, 56)
    muzzle = node("B muzzle " + label, None, slide, (x, 15.6, 0))
    muzzle.empty_display_type = "ARROWS"
    muzzle.empty_display_size = 0.3
    for f, off in [
        (1, 0),
        (42 if side < 0 else 58, 0),
        (44 if side < 0 else 60, -1.27),
        (47 if side < 0 else 63, -1.15),
        (59 if side < 0 else 75, 0),
        (121, 0),
    ]:
        slide.location.y = off
        slide.keyframe_insert(data_path="location", index=1, frame=f)

scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120
for control, axis, lo, hi, keys in [
    (yaw, "z", -100, 100, [(1, 0), (9, 0), (39, 28), (77, 28), (114, 0), (121, 0)]),
    (pitch, "x", 0, 35, [(1, 0), (15, 0), (38, 15), (76, 15), (108, 0), (121, 0)]),
]:
    limit = control.constraints.new("LIMIT_ROTATION")
    limit.owner_space = "LOCAL"
    setattr(limit, "use_limit_" + axis, True)
    setattr(limit, "min_" + axis, radians(lo))
    setattr(limit, "max_" + axis, radians(hi))
    for f, degrees in keys:
        setattr(control.rotation_euler, axis, radians(degrees))
        control.keyframe_insert(
            data_path="rotation_euler", index="xyz".index(axis), frame=f
        )
for f, label in [(1, "Ready"), (42, "Port"), (58, "Starboard"), (77, "Return")]:
    scene.timeline_markers.new(label, frame=f)
scene.frame_set(1)
cam = bpy.data.cameras.new("Turret B")
camera = bpy.data.objects.new("Turret B", cam)
scene.camera.users_collection[0].objects.link(camera)
aim = base + Vector((0, 6, 3.2))
camera.location = aim + Vector((-40, 32, 14))
camera.rotation_euler = (aim - camera.location).to_track_quat("-Z", "Y").to_euler()
cam.type = "ORTHO"
cam.ortho_scale = 32
scene.camera = camera
img = bpy.data.images.load(str(doc / "turret-b-study.png"))
img.pack()
img.use_fake_user = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "art_source/akizuki.blend"), compress=True
)
