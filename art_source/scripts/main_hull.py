"""Install Akizuki's main armor markings and battery galleries after the aft hull."""

import sys
from math import sin, cos, pi
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import (
    tools,
    materials,
    white,
    edge,
    steel,
    blued,
    dark,
    black,
    amber,
)

sys.path.pop(0)

s = bpy.context.scene
old = [
    o
    for o in s.objects
    if o.name.startswith(("Recognition band", "Fleet star", "Deck star"))
]
assert len(old) == 16
for obj in old:
    bpy.data.objects.remove(obj, do_unlink=True)
group = bpy.data.collections.new("12   Main armor")
s.collection.children.link(group)
node, turn, block = tools(group)


def finish(name, rgb, metal):
    m = bpy.data.materials["Insignia"].copy()
    m.name = name
    m.diffuse_color = (*rgb, 1)
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = m.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    materials.append(m)
    return len(materials) - 1


gold = finish("Fleet gold", (1, 0.53, 0.025), 0.28)
bronze = finish("Fleet gold shadow", (0.57, 0.214, 0.009), 0.34)
rim = finish("Inlay border", (0.074, 0.028, 0.012), 0.24)
red = finish("Recognition lacquer", (0.66, 0.055, 0.021), 0.18)


def box(name, x, d, z, w, l, h, c, b=0.05):
    return block(name, None, x, d - 90, z, w, l, h, c, b)


def meshpart(name, points, faces, colors):
    m = bpy.data.meshes.new(name)
    center = sum(points, Vector()) / len(points)
    m.from_pydata([p - center for p in points], [], faces)
    for mat in materials:
        m.materials.append(mat)
    for face, color in zip(m.polygons, colors):
        face.material_index = color
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    return node(name, None, center, m)


def badge(name, center, axis, up, r):
    # A raised ten-facet crown and a narrow continuous border share one mesh.
    normal = Vector(axis)
    vertical = Vector(up)
    across = vertical.cross(normal)
    verts = []
    for scale, depth in [(1, -0.1), (1, 0.024), (0.85, 0.035)]:
        for i in range(10):
            a = i * pi / 5
            v = sin(a) * across + cos(a) * vertical
            verts.append(
                Vector(center)
                + scale * r * (0.454 if i % 2 else 1) * v
                + depth * normal
            )
    verts.append(Vector(center) + 0.11 * normal)
    faces = [tuple(range(10))]
    colors = [rim]
    for i in range(10):
        j = (i + 1) % 10
        faces.extend(
            [
                (i, j, j + 10, i + 10),
                (10 + i, 10 + j, 20 + j, 20 + i),
                (20 + i, 20 + j, 30),
            ]
        )
        colors.extend([rim, rim, bronze if i % 2 else gold])
    meshpart(name, verts, faces, colors)


# Move two lower panel breaks off the markings without changing the hull section.
for obj in s.objects:
    if not obj.name.startswith("Chin skirt"):
        continue
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        if p.z > -11.99:
            continue
        foot = 90 - p.y - 0.48 * (p.z + 20)
        for old_station, new_station in ((63, 63.92), (83, 87.55), (84, 87.93)):
            if abs(foot - old_station) < 0.001:
                v.co.y -= new_station - old_station
    obj.data.update()

for d in (57.4, 62.22, 67.1):
    badge("Broadside crest", (17.5, 90 - d, 0.62), (1, 0, 0), (0, 0, 1), 2.15)
    badge("Dorsal crest", (12.66, 90 - d, 6), (0, 0, 1), (1, 0, 0), 1.71)
    badge("Ventral crest", (9.83, 90 - d + 1.04, -20), (0, 0, -1), (1, 0, 0), 1.62)


def ribbon(name, start, profile):
    # Each row gives x, z, sweep, and the offset direction at a chine.
    pts = []
    faces = []
    colors = []
    for x, z, sweep, nx, nz in profile:
        for u, h in [
            (0, -0.14),
            (0, 0.04),
            (0.14, 0.04),
            (4.32, 0.04),
            (4.46, 0.04),
            (4.46, -0.14),
        ]:
            pts.append(Vector((x + nx * h, 90 - start - sweep - u, z + nz * h)))
    faces.append(tuple(range(6)))
    colors.append(rim)
    for a in range(0, len(pts) - 6, 6):
        for j in range(6):
            i = a + j
            k = a + (j + 1) % 6
            faces.append((i, k, k + 6, i + 6))
            colors.append(red if j == 2 else rim)
    faces.append(tuple(range(len(pts) - 6, len(pts))))
    colors.append(rim)
    meshpart(name, pts, faces, colors)


for d in (67.3, 76.15):
    ribbon(
        "Cheek stripe",
        d,
        [
            (14.55, -10.95, 0, 0.42, -1),
            (17.5, -8, 2.56, 1, -0.42),
            (17.5, 4, 10.24, 1, 0.53),
            (14.5, 6, 11.53, 0.31, 1),
            (10.59, 6, 13.02, 0, 1),
        ],
    )
    ribbon(
        "Skirt stripe",
        d,
        [
            (15.3, -12, 1, 1, 0.32),
            (16.3, -14, 2.58, 1, 0),
            (13.3, -20, 3.66, 0.61, -1),
            (8.34, -20, 6.3, 0, -1),
        ],
    )

# Split the long ceramic flank with restrained panel joints and inset catches.
for d in (53.8, 93.49, 97.6):
    slope = 0.3125 if d < 55 else (-1 / 6 if d > 94 else 0)
    x = 17.5 if d < 94 else 17.5 - (d - 94) / 6
    x += min(d - 55, 0) * slope
    first = len(group.objects)
    box("Cheek joint", x, d, 0.92, 0.05, 0.105, 5.81, edge, 0.018)
    for z in (-1.62, 3.26):
        box("Seam shoe", x + 0.027, d, z, 0.095, 1.38, 0.32, edge, 0.035)
        box("Porcelain key", x + 0.067, d, z, 0.053, 1.07, 0.17, white, 0.014)
    for part in list(group.objects)[first:]:
        for v in part.data.vertices:
            v.co.x -= v.co.y * slope
        part.data.update()
for d in (58.7, 64.2, 90.6):
    box("Chine lock", 17.49, d, -6.96, 0.11, 1.8, 0.52, edge, 0.04)
    box("Lock inset", 17.55, d, -6.96, 0.08, 1.36, 0.27, white, 0.026)
for station in (54.95, 70.63, 94.06):
    for x, z, sign in [(13.51, 6, 1), (12.05, -20, -1)]:
        d = station
        if station < 55 and sign < 0:
            x, d = 11.46, 59.03
        box("Edge lock", x, d, z, 0.56, 2.27, 0.13, edge)
        box("Latch", x, d, z + sign * 0.074, 0.27, 1.83, 0.076, white, 0.025)


def light(x, d, z, n, pitch):
    box("Light trough", x, d, z, 0.31, n * pitch + 0.38, 0.72, black, 0.08)
    for i in range(n):
        box(
            "Gallery light",
            x + 0.161,
            d + (i - (n - 1) / 2) * pitch,
            z,
            0.13,
            pitch - 0.12,
            0.32,
            amber,
            0.04,
        )


# Pull the first skirt back behind the moving twins. The stepped rim sits
# outside the graphite bed but stops short of the pivot boot.
for obj in s.objects:
    if obj.name.startswith("Chin skirt") and obj.location.y > 30:
        for v in obj.data.vertices:
            p = obj.matrix_world @ v.co
            if p.z > -15 and abs(p.x) > 14:
                v.co.x -= 0.86 if p.x > 0 else -0.86
        obj.data.update()


def surround(name, outline, x0, x1, c):
    pts = [Vector((x, 90 - d, z)) for x in (x0, x1) for d, z in outline]
    n = len(outline)
    faces = [tuple(range(n)), tuple(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    part = meshpart(name, pts, faces, [c] * len(faces))
    bevel = part.modifiers.new("Chamfer", "BEVEL")
    bevel.width = 0.075
    bevel.segments = 2
    bevel.harden_normals = True
    part.modifiers.new("Normals", "WEIGHTED_NORMAL")


surround(
    "Gun pocket",
    [
        (46, -10),
        (49, -8.51),
        (61.97, -8.51),
        (64.6, -11.02),
        (61.95, -14.56),
        (47.7, -14.56),
        (46, -13.41),
    ],
    14.06,
    15.53,
    dark,
)
surround(
    "Pocket lip",
    [
        (47.46, -14.09),
        (61.63, -14.09),
        (63.67, -11.39),
        (64.89, -11.39),
        (62.06, -15.28),
        (46.24, -15.28),
    ],
    14.52,
    16.09,
    white,
)
surround(
    "Pocket crown",
    [
        (54.88, -8.04),
        (62.22, -8.04),
        (64.83, -10.87),
        (63.55, -10.87),
        (61.81, -9.12),
        (54.88, -9.12),
    ],
    15.46,
    17.44,
    white,
)
for d in (48.63, 51.53, 54.43):
    box("Pocket rib", 15.52, d, -11.65, 0.12, 0.38, 4.46, steel, 0.038)

# The lower recess remains open around the forward autocannon barrels.
box("Chine channel", 14.51, 80.12, -11.51, 1.09, 36.22, 1.59, dark)
for a, b in (
    (62.36, 69.44),
    (69.64, 78.6),
    (78.8, 85.19),
    (85.39, 91.12),
    (91.32, 97.73),
):
    d = (a + b) / 2
    box("Chine casing", 15.31, d, -11.48, 0.72, b - a, 1.33, steel, 0.14)
    box("Case lip", 15.66, d, -11.99, 0.19, b - a - 0.39, 0.16, blued)
    light(15.72, d, -11.43, 3, 0.91)
# Stepped inserts between the ends of the flank plates and the waist radiator.
box("Return housing", 15.33, 99.84, -7.47, 1.03, 6.58, 6.34, dark)
for z in (-8.94, -6.08):
    box("Return door", 15.94, 100.27, z, 0.59, 5.44, 2.61, steel, 0.17)
    for j in range(3):
        box("Return vent", 16.22, 100.27, z + (j - 1) * 0.58, 0.18, 4.39, 0.26, blued)

# Fixed platforms below A and B, clear of the rotating races.
for d, l in ((46, 6.22), (53.74, 8.85), (62.79, 8.89), (69.38, 3.92)):
    box("A coaming", 9.72, d, 6.58, 1.81, l, 1.16, dark, 0.19)
    box("A coaming face", 10.55, d, 6.6, 0.43, l - 0.24, 0.99, steel, 0.13)
    light(10.79, d, 6.6, 3 if l > 5 else 2, 1.04)
    box("A cap", 9.72, d, 7.13, 1.61, l - 0.41, 0.18, blued)
for d, l in ((74.19, 5.21), (80.3, 6.64), (87.19, 6.67), (93.19, 4.82)):
    box("B service bay", 7.71, d, 8.02, 1.65, l, 3.16, dark, 0.19)
    box("B service door", 8.57, d, 8.01, 0.63, l - 0.24, 2.79, steel, 0.17)
    box("B rail", 8.56, d, 9.41, 0.71, l - 0.29, 0.28, blued)
    light(8.98, d, 8.27, 3, 1)
    for j in (-1, 1):
        box(
            "B retaining clip", 9, d + j * (l / 2 - 0.58), 7.61, 0.43, 0.47, 1.84, blued
        )
    box("Deck grating", 9.81, d, 6.51, 1.62, l - 0.1, 0.34, blued)
    for j in range(4):
        box("Deck vane", 9.81, d + (j - 1.5) * l / 5, 6.71, 1.29, 0.31, 0.24, steel)
# Complement the ventral battery with recessed grille banks fore and aft.
for d, l in (
    (51.6, 5.8),
    (58.13, 6.7),
    (64.21, 4.95),
    (74.65, 7.58),
    (83.57, 9.77),
    (91.63, 5.9),
):
    x = 4.43 if d < 67 else 7.78
    box("Ventral gallery", x, d, -19.7, 1.28, l, 0.92, dark, 0.12)
    box("Ventral sill", x, d, -20.15, 1.08, l - 0.29, 0.32, steel, 0.1)
    for j in (-1, 0, 1):
        box("Sill light", x, d + j * 1.11, -20.31, 0.46, 0.94, 0.16, amber)
for d in (52.31, 60.2):
    box("Fore intake", 1.93, d, -19.51, 3.67, 7.28, 0.64, black)
    for j in range(6):
        box(
            "Intake blade",
            1.94,
            d + (j - 2.5) * 1.13,
            -19.9,
            3.22,
            0.62,
            0.51,
            steel,
            0.095,
        ).rotation_euler.x = 0.28

for part in list(group.objects):
    other = part.copy()
    group.objects.link(other)
    other.location.x *= -1
    other.scale.x = -1
    other.name = part.name + " Port"


def camera(name, target, offset, width):
    cam = s.objects["Aft machinery"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = name
    s.objects["Aft machinery"].users_collection[0].objects.link(cam)
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    s.camera = cam


camera("Broadside", (-14, 17, -3), (-90, 0, 0), 84)
camera("Lower battery", (0, 18, -16), (-26, 9, -85), 77)
camera("Main armor", (-9, 18, 0), (-82, 32, 38), 81)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
