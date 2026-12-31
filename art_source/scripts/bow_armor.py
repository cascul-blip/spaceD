"""Finish Akizuki's chisel nose and stationary heavy battery surround."""

from pathlib import Path
import sys
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import (
    tools,
    materials,
    steel,
    edge,
    dark,
    black,
    amber,
    white,
    blued,
)

sys.path.pop(0)

s = bpy.context.scene
lamps = [o for o in s.objects if o.name.startswith("Socket light")]
assert len(lamps) == 2 and "13   Bow armor" not in bpy.data.collections
for o in lamps:
    bpy.data.objects.remove(o, do_unlink=True)
group = bpy.data.collections.new("13   Bow armor")
s.collection.children.link(group)
node, turn, block = tools(group)


def box(name, x, d, z, w, l, h, c, b=0.045):
    return block(name, None, x, d - 90, z, w, l, h, c, b)


def loft(name, rows, c=white, b=0.065):
    """Connect successive closed rings given as (beam offset, station, height)."""
    n = len(rows[0])
    pts = [Vector((x, 90 - d, z)) for row in rows for x, d, z in row]
    center = sum(pts, Vector()) / len(pts)
    faces = [tuple(range(n)), tuple(range(len(pts) - n, len(pts)))]
    for a in range(0, len(pts) - n, n):
        for i in range(n):
            u = a + i
            v = a + (i + 1) % n
            faces.append((u, v, v + n, u + n))
    m = bpy.data.meshes.new(name)
    m.from_pydata([v - center for v in pts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.materials.append(materials[c])
    o = node(name, None, center, m)
    mod = o.modifiers.new("Edge break", "BEVEL")
    mod.width = b
    mod.segments = 2
    mod.harden_normals = True
    o.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return o


def rail(name, rows, c=white, b=0.055):
    # Each station carries an independent top bevel on the outboard edges.
    return loft(
        name,
        [
            [
                (x - w, d, z - h),
                (x + w, d, z - h),
                (x + w, d, z - r),
                (x + w - r, d, z),
                (x - w + r, d, z),
                (x - w, d, z - r),
            ]
            for d, x, w, z, h, r in rows
        ],
        c,
        b,
    )


def slope_box(name, x, d, z, w, l, h, c, dx=0, dz=0, b=0.036):
    ob = box(name, x, d, z, w, l, h, c, b)
    for v in ob.data.vertices:
        v.co.x -= dx * v.co.y
        v.co.z -= dz * v.co.y
    ob.data.update()


# The central cap stops short of the stem, exposing a small signal recess.
rail(
    "Stem insert",
    [(5.31, 0, 0.89, -0.89, 0.67, 0.16), (10.91, 0, 1.4, 1.53, 1.27, 0.26)],
    dark,
)
slope_box("Stem signal", 0, 7.5, 0.08, 0.64, 1.04, 0.21, amber, dz=0.43)
rail(
    "Spine bedding",
    [
        (8.94, 0, 1.61, 1.24, 1.16, 0.2),
        (23, 0, 3.44, 5.94, 2.21, 0.42),
        (29, 0, 3.95, 6.56, 2.23, 0.37),
        (40.84, 0, 4.45, 6.62, 1.42, 0.4),
    ],
    dark,
)
for a, w, z, d, k, t in [
    (9.25, 1.49, 1.86, 16.32, 2.34, 4.25),
    (16.48, 2.36, 4.29, 23.45, 3.16, 6.52),
    (23.61, 3.19, 6.53, 28.78, 3.67, 7.04),
    (28.94, 3.69, 7.05, 40.35, 4.18, 7.12),
]:
    rail("Spine tile", [(a, 0, w, z, 1.05, 0.25), (d, 0, k, t, 1.06, 0.25)])
for d, x, z in [(16.4, 1.62, 4.29), (23.53, 2.36, 6.51), (28.86, 2.81, 7.03)]:
    for sign in (-1, 1):
        slope_box(
            "Spine lock",
            x * sign,
            d,
            z,
            0.41,
            0.83,
            0.17,
            edge,
            dz=0.3 if d < 23 else 0.045,
        )
# A central clasp joins the existing underside tiles between the two glands.
box("Chin clasp", 0, 34.82, -18.5, 2.75, 3.61, 0.42, edge, 0.16)
box("Clasp facing", 0, 34.82, -18.73, 2.43, 3.27, 0.22, white, 0.09)
box("Clasp catch", 0, 33.56, -18.86, 0.99, 0.28, 0.12, blued)
box("Chin socket", 0, 32.94, -17.49, 2.42, 0.52, 1.68, dark, 0.18)
box("Chin tab", 0, 32.68, -17.67, 1.98, 0.25, 1.04, steel)

paired_start = len(group.objects)
# Pair of inset galleries flanking the plated spine.
rail(
    "Prow gallery",
    [
        (13, 1.94, 0.72, 2.27, 1.34, 0.15),
        (23, 4.06, 1.81, 4.66, 2.33, 0.22),
        (30, 5.35, 2.16, 5.57, 2.33, 0.25),
        (39, 6.45, 2.62, 5.76, 2.41, 0.22),
    ],
    dark,
)
slope_box("Gallery trough", 4.41, 23.36, 4.76, 1.13, 6.45, 0.49, black, 0.168, 0.192)
for i in range(5):
    u = i - 2
    slope_box(
        "Prow lamp",
        4.41 + 0.184 * u,
        23.36 + 1.1 * u,
        5.02 + 0.211 * u,
        0.53,
        0.93,
        0.19,
        amber,
        0.168,
        0.192,
    )
for d, x, z in [(28, 5.22, 5.42), (30.16, 5.52, 5.72), (32.32, 5.76, 5.78)]:
    slope_box("Gallery rib", x, d, z, 3.11, 1.85, 0.76, steel, 0.14, 0.1, 0.11)
    slope_box("Gallery slot", x, d, z + 0.39, 1.85, 0.52, 0.16, blued, 0.14, 0.1)
rail(
    "Deck transition",
    [
        (36.63, 8.01, 0.54, 5.85, 1.43, 0.25),
        (40.62, 7.58, 2.82, 6.86, 1.46, 0.32),
        (43.42, 7.78, 2.85, 6.9, 1.33, 0.33),
    ],
)


# Chine sections follow the two slopes of the original wedge. Keep the toe flat.
def section(d, x, z, low):
    return [
        (x - 1.28, d, low + 0.13),
        (x + 0.12, d, low),
        (x + 0.12, d, z - 0.64),
        (x - 0.62, d, z),
        (x - 1.41, d, z - 0.12),
    ]


for rows in [
    [(3.44, 1.78, -2.06, -4.83), (8, 3, 0.19, -4.14), (15.3, 5.19, 1.64, -3.16)],
    [(15.41, 5.23, 1.67, -3.15), (24.9, 8.03, 3.57, -1.93)],
    [
        (25.02, 8.09, 3.6, -1.91),
        (28, 9, 4.16, -1.51),
        (36, 11.6, 4.67, -1.28),
        (39, 12.6, 5.44, -1.59),
    ],
    [(39.12, 12.64, 5.46, -1.63), (47, 15, 5.92, -2.38), (52, 16.56, 5.98, -2.54)],
]:
    loft("Chine plate", [section(*r) for r in rows])
# Inlaid side latches sit on the beam taper rather than standing off it.
for d, x, z in [
    (15.35, 5.22, -0.37),
    (24.97, 8.06, 0.24),
    (39.05, 12.6, 0.32),
    (49.31, 15.72, 3.62),
]:
    slope_box("Chine latch", x + 0.13, d, z, 0.18, 2.11, 0.48, edge, 0.307)
    slope_box("Chine key", x + 0.22, d, z, 0.12, 1.51, 0.23, white, 0.307)
slope_box("Bow panel", 10.08, 31, -0.24, 0.28, 7.95, 1.17, blued, 0.325, b=0.105)
slope_box("Bow bezel", 10.22, 31, -0.24, 0.15, 7.51, 0.87, edge, 0.325)
slope_box("Bow slit", 10.32, 31, -0.24, 0.11, 5.91, 0.47, black, 0.325)
for j in (-1, 0, 1):
    slope_box(
        "Bow indicator",
        10.39 + 0.49 * j,
        31 + 1.51 * j,
        -0.24,
        0.09,
        1.29,
        0.21,
        amber,
        0.325,
    )
# A shallow signal tray tucked up against the lower ridge.
box("Undertray", 2.64, 28.17, -6.06, 0.85, 10.39, 1.34, steel, 0.14)
box("Tray channel", 3.06, 28.17, -6.09, 0.29, 9.65, 0.86, black)
for j in range(6):
    box("Tray cell", 3.24, 24.53 + j * 1.45, -6.08, 0.14, 1.22, 0.38, amber)


# Armored angular yoke around the receiver with an exposed dark inner rail.
def yoke(name, rows, c):
    loft(
        name,
        [
            [(x - w, d, z), (x, d + 0.53, z), (x, d + l, z), (x - w, d + l, z)]
            for x, d, z, w, l in rows
        ],
        c,
        0.105,
    )


yoke(
    "Yoke liner",
    [
        (8.34, 32.7, -4.6, 4.3, 6.1),
        (10.39, 38.83, -9.1, 2.85, 6.3),
        (11.45, 43.13, -13.34, 2.62, 6.42),
        (8.21, 37.18, -18.18, 2.25, 6.51),
    ],
    dark,
)
yoke(
    "Breech frame",
    [
        (11.58, 35.74, 0.29, 2.62, 5.49),
        (13.78, 43.31, -10.17, 2.83, 5.39),
        (13.74, 45.02, -12.73, 2.78, 5.46),
        (8.68, 39.14, -19.98, 2.67, 5.53),
    ],
    white,
)
yoke(
    "Frame inset",
    [
        (11.42, 36.29, -0.72, 0.54, 1.21),
        (13.55, 43.76, -10.33, 0.54, 1.23),
        (13.53, 45.41, -12.6, 0.54, 1.21),
        (8.67, 39.65, -19.41, 0.54, 1.21),
    ],
    edge,
)
box("Receiver lintel", 5.26, 34.44, -7.87, 5.55, 3.54, 1.63, steel, 0.26)
box("Lintel reveal", 5.26, 32.67, -7.88, 4.76, 0.38, 0.96, black, 0.12)
for j in range(4):
    box("Lintel lamp", 3.78 + j * 0.99, 32.44, -7.88, 0.81, 0.18, 0.4, amber)
box("Gland shoulder", 9.38, 41.17, -11.77, 1.76, 4.6, 3.85, steel, 0.32)
box("Shoulder slit", 9.46, 38.81, -11.83, 0.83, 0.42, 2.4, black, 0.11)
box("Shoulder lamp", 9.46, 38.55, -11.83, 0.32, 0.18, 1.58, amber)
box("Shoe trim", 4.5, 33.11, -17.92, 5.39, 0.58, 0.82, edge, 0.1)
box("Shoe facing", 4.5, 32.78, -17.94, 5.02, 0.22, 0.58, white)
# Short return plates tie the transverse chin tiles to the diagonal frames.
rail(
    "Chin return",
    [
        (37.8, 6.56, 1.18, -17.63, 1.02, 0.27),
        (40.3, 6.98, 1.59, -17.59, 2.34, 0.29),
        (43.16, 7.14, 1.71, -17.42, 2.49, 0.34),
    ],
)
box("Heel clasp", 4.5, 39.67, -18.53, 1.87, 0.67, 0.24, edge)
for part in list(group.objects)[paired_start:]:
    other = part.copy()
    group.objects.link(other)
    other.location.x *= -1
    other.scale.x = -1
    other.name = part.name + " Port"


def camera(name, target, offset, width):
    cam = s.objects["Main armor"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = name
    s.objects["Main armor"].users_collection[0].objects.link(cam)
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    s.camera = cam


camera("Bow profile", (-7, 64, -5), (-90, 0, 0), 61)
camera("Gun surrounds", (0, 59, -10), (-25, 74, -19), 54)
camera("Foredeck", (0, 66, 2), (-35, 9, 81), 59)
camera("Bow armor", (0, 65, -5), (-77, 54, 27), 69)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
