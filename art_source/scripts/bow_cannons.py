"""Install the fixed heavy battery in the completed A/B/C Blender master."""

import bpy, bmesh
from math import pi, cos, sin
from mathutils import Vector
from pathlib import Path

s = bpy.context.scene
s.frame_set(1)
battery = bpy.data.collections["05   Bow battery"]
old = [
    n + suffix
    for n in ("Bow barrel", "Muzzle", "Bore", "Collar", "Breech")
    for suffix in ("", ".001")
]
assert "C socket" in s.objects and all(n in battery.objects for n in old)
for n in old:
    bpy.data.objects.remove(battery.objects[n], do_unlink=True)

materials = [
    bpy.data.materials[n]
    for n in (
        "Gunmetal",
        "Secondary armor",
        "Structure",
        "Bores",
        "Glazing",
        "Ceramic",
        "Burnished barrel",
    )
]
steel, edge, dark, black, amber, white, blued = range(len(materials))


def node(name, parent, loc, data=None):
    ob = bpy.data.objects.new(name, data)
    group.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    if not data:
        ob.empty_display_size = 0.6
    return ob


def part(name, parent, vertices, faces, colors, bevel=0):
    mesh = bpy.data.meshes.new(name)
    center = sum(map(Vector, vertices), Vector()) / len(vertices)
    mesh.from_pydata([Vector(p) - center for p in vertices], [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for face, c in zip(mesh.polygons, colors):
        face.material_index = c
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    ob = node(name, parent, center, mesh)
    if bevel:
        mod = ob.modifiers.new("Edge break", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.harden_normals = True
        ob.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return ob


# Each station is measured aft from the nose. Color applies to the following strip.
def turn(name, parent, profile):
    N = 96
    verts = [
        (r * cos(2 * pi * i / N), -d, r * sin(2 * pi * i / N))
        for d, r, c in profile
        for i in range(N)
    ]
    faces = []
    colors = []
    for j, (_, _, c) in enumerate(profile):
        for i in range(N):
            k = (i + 1) % N
            a = j * N
            b = (a + N) % len(verts)
            faces.append((a + i, a + k, b + k, b + i))
            colors.append(c)
    return part(name, parent, verts, faces, colors)


def block(name, parent, x, d, z, w, l, h, c, b=0.05):
    verts = [
        (x + i * w / 2, -d + j * l / 2, z + k * h / 2)
        for i in (-1, 1)
        for j in (-1, 1)
        for k in (-1, 1)
    ]
    faces = [
        (0, 1, 3, 2),
        (4, 5, 7, 6),
        (0, 1, 5, 4),
        (2, 3, 7, 6),
        (0, 2, 6, 4),
        (1, 3, 7, 5),
    ]
    return part(name, parent, verts, faces, [c] * 6, b)


group = bpy.data.collections.new("05   Heavy cannons")
s.collection.children.link(group)
for side, label, shot in [(-1, "Port", 22), (1, "Starboard", 68)]:
    base = node("Heavy socket " + label, None, (side * 4.5, 90, -13))
    slide = node("Heavy recoil " + label, base, (0, 0, 0))
    node("Heavy muzzle " + label, slide, (0, 0, 0)).empty_display_type = "ARROWS"
    profile = [
        (0, 1.49, edge),
        (0, 1.96, steel),
        (0.09, 2.04, steel),
        (0.28, 2.04, blued),
        (0.34, 2.01, blued),
        (1.45, 2.01, edge),
        (1.56, 1.94, dark),
        (1.68, 1.94, steel),
    ]
    for d in (3.3, 9.6, 17.6, 24.7):
        profile.extend(
            [
                (d, 1.94, blued),
                (d + 0.05, 1.90, dark),
                (d + 0.17, 1.90, edge),
                (d + 0.22, 1.94, steel),
            ]
        )
    profile.extend(
        [
            (26, 1.94, edge),
            (26.12, 1.91, blued),
            (32.8, 1.91, dark),
            (32.8, 1.36, black),
            (1.1, 1.36, dark),
            (0.9, 1.36, black),
            (0.32, 1.36, steel),
            (0.10, 1.39, edge),
        ]
    )
    turn("Bow barrel", slide, profile)
    turn(
        "Heavy gland",
        base,
        [
            (29.14, 2.02, edge),
            (29.14, 2.48, steel),
            (29.43, 2.77, steel),
            (29.67, 2.77, dark),
            (29.81, 2.77, steel),
            (31.86, 2.94, edge),
            (32, 2.99, blued),
            (32.7, 2.99, dark),
            (32.7, 2.02, black),
        ],
    )
    turn(
        "Heavy receiver",
        base,
        [
            (32.5, 2.04, steel),
            (32.5, 3.33, edge),
            (32.85, 3.71, dark),
            (33.6, 3.71, steel),
            (33.82, 3.83, blued),
            (44, 3.83, dark),
            (44, 2.04, black),
        ],
    )
    for a in range(8):
        theta = a * pi / 4
        # Segmented octagonal shell and lights around the fixed bearing.
        for n, r, d, w, l, h, col in [
            ("Armor", 3.81, 38.8, 2.92, 9.65, 0.53, steel),
            ("Latch", 3.86, 33.54, 1.75, 0.65, 0.41, dark),
            ("Key", 3.86, 33.14, 1.15, 0.19, 0.20, amber if a % 2 == 0 else steel),
        ]:
            o = block(
                n,
                base,
                r * cos(theta),
                d,
                r * sin(theta),
                h,
                l,
                w,
                col,
                0.045 if n != "Armor" else 0.14,
            )
            o.rotation_euler.y = -theta
    for n, x, d, z, w, l, h, c in [
        ("Side plate", 4.09, 38.4, 0, 0.36, 7.6, 3.7, dark),
        ("Shield", 4.32, 38.3, 0, 0.32, 6.8, 3.12, steel),
        ("Lamp well", 4.49, 38, 0.10, 0.15, 4.24, 1.14, black),
        ("Lower rail", 4.51, 38.4, -1.23, 0.16, 5.7, 0.19, edge),
        ("Upper rail", 4.51, 38.4, 1.23, 0.16, 5.7, 0.19, edge),
        ("Belly shoe", -0.25, 37, -4.44, 7.91, 8.3, 1.08, dark),
        ("Chin tile", -0.36, 36.85, -5.12, 8.15, 7.54, 0.74, white),
        ("Hatch rim", 0, 36.4, -5.49, 3.36, 3.89, 0.12, dark),
        ("Service hatch", 0, 36.4, -5.57, 3.08, 3.59, 0.14, white),
    ]:
        block(n, base, x * side, d, z, w, l, h, c, min(0.24, min(w, l, h) * 0.3))
    for i in range(4):
        block(
            "Charge light",
            base,
            4.59 * side,
            36.65 + i * 0.9,
            0.1,
            0.12,
            0.68,
            0.43,
            amber,
            0.05,
        )
    for d in (35.38, 41.16):
        for z in (-0.75, 0.75):
            block("Catch", base, 4.5 * side, d, z, 0.2, 0.38, 0.38, edge)
    for frame, value in [
        (1, 0),
        (shot, 0),
        (shot + 3, -2.45),
        (shot + 7, -2.3),
        (shot + 27, -0.31),
        (shot + 36, 0),
        (121, 0),
    ]:
        slide.location.y = value
        slide.keyframe_insert(data_path="location", index=1, frame=frame)
    slide.animation_data.action.name = "Heavy / " + label
    s.timeline_markers.new("Heavy " + label, frame=shot)

s.frame_set(1)
block("Center seam", None, 0, -53, -18, 1.6, 7.35, 0.65, dark)
cam = s.objects["Turret C"].copy()
cam.data = cam.data.copy()
cam.name = cam.data.name = "Heavy battery"
s.objects["Turret C"].users_collection[0].objects.link(cam)
offset = Vector((-60, 55, -18))
cam.location = Vector((0, 70, -12)) + offset
cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
cam.data.ortho_scale = 51
s.camera = cam
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
