"""Detail the two aft machinery belts and ventral service bays on the stern master."""

import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import (
    tools,
    materials,
    steel,
    dark,
    black,
    edge,
    blued,
    white,
    amber,
)

sys.path.pop(0)
s = bpy.context.scene
group = bpy.data.collections.new("11   Aft hull")
s.collection.children.link(group)
node, turn, block = tools(group)

# The two round blockout lamps on each flank become inset segmented strips.
lamps = [o for o in s.objects if o.name.startswith("Running lights")]
assert len(lamps) == 4
for o in lamps:
    bpy.data.objects.remove(o, do_unlink=True)


def box(name, x, d, z, w, l, h, c, b=0.055):
    return block(name, None, x, d - 90, z, w, l, h, c, b)


def plate(name, x0, x1, outline, c=white, b=0.09):
    """Extrude a station/elevation outline outboard."""
    k = len(outline)
    vertices = [Vector((x, 90 - d, z)) for x in (x0, x1) for d, z in outline]
    center = sum(vertices, Vector()) / len(vertices)
    mesh = bpy.data.meshes.new(name)
    faces = [tuple(range(k)), tuple(range(k, 2 * k))]
    for i in range(k):
        j = (i + 1) % k
        faces.append((i, j, j + k, i + k))
    mesh.from_pydata([v - center for v in vertices], [], faces)
    mesh.materials.append(materials[c])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = node(name, None, center, mesh)
    mod = obj.modifiers.new("Edge break", "BEVEL")
    mod.width = b
    mod.segments = 2
    mod.harden_normals = True
    obj.modifiers.new("Plate normals", "WEIGHTED_NORMAL")


def strip(x, d, z, count, pitch):
    length = count * pitch
    box("Lamp surround", x, d, z, 0.27, length + 0.66, 0.99, blued, 0.12)
    box("Light well", x + 0.13, d, z, 0.13, length + 0.17, 0.62, black)
    for i in range(count):
        box(
            "Belt lamp",
            x + 0.204,
            d + (i - (count - 1) / 2) * pitch,
            z,
            0.08,
            pitch - 0.1,
            0.34,
            amber,
            0.035,
        )


# Frame the deep waist opening between the forward cheek and the aft armor.
box("Waist recess", 15.48, 110.5, 1.01, 0.43, 15.21, 6.83, dark)
for z in (-2.03, 3.96):
    box("Waist sill", 15.78, 110.5, z, 0.62, 15.35, 0.68, steel)
    box("Sill lip", 16.08, 110.5, z, 0.15, 12.62, 0.17, edge)
for d in (104.04, 116.96):
    box("Jamb", 15.84, d, 1, 0.66, 1.46, 5.78, blued, 0.13)
    box("Jamb trim", 16.18, d, 1, 0.14, 0.37, 5.35, steel)
    for z in (-0.68, 2.68):
        box("Jamb stud", 16.26, d, z, 0.11, 0.24, 0.23, edge)
for d in (107.6, 113.4):
    box("Radiator well", 15.73, d, 1, 0.25, 5.62, 5.04, black)
    for i in range(6):
        box(
            "Radiator fin", 15.89, d, -0.98 + i * 0.79, 0.32, 5.31, 0.37, steel, 0.08
        ).rotation_euler.y = 0.31
box("Radiator divider", 15.93, 110.5, 1, 0.56, 0.39, 5.75, blued)
box("Waist header", 15.21, 110.2, 5.19, 0.68, 15.08, 1.73, steel)
for d in (105.3, 109.95, 114.6):
    box("Header cover", 15.59, d, 5.22, 0.22, 4.36, 1.2, blued)
plate(
    "Waist brow", 13.94, 15.92, [(102, 6), (105.2, 9.65), (116.45, 9.65), (119.08, 6)]
)
box("Brow latch", 15.96, 108.25, 6.58, 0.19, 2.4, 0.32, edge)
# Long service channel beneath the cheek and the waist heat exchangers.
box("Lower channel", 15.54, 114.3, -6.37, 0.32, 22.6, 7.01, dark)
for d, l in ((107.7, 9.1), (117.1, 9.4), (123.6, 3.15)):
    for z in (-4.11, -9.02):
        box("Conduit cover", 15.87, d, z, 0.5, l, 1.36, steel, 0.11)
        box("Cover clasp", 16.11, d - l * 0.31, z, 0.17, 0.37, 1.04, blued)
for z in (-5.35, -7.72):
    box("Channel rail", 15.87, 114, z, 0.61, 21.67, 0.43, blued)
    for d in (105.15, 122.64):
        box("Rail clamp", 16.13, d, z, 0.24, 0.83, 0.72, edge)
box("Light carrier", 15.83, 113.95, -6.55, 0.45, 20.9, 1.74, steel)
strip(16.11, 113.92, -6.55, 13, 1.23)

# A dark upper equipment bay beneath a continuous ceramic brow.
plate(
    "Upper equipment well",
    14.39,
    15.06,
    [(118, 5.18), (118, 10.51), (141, 10.51), (141, 5.18)],
    dark,
)
for d, l in ((121.13, 5.73), (126.1, 3.84), (131.78, 7.14), (137.65, 4.21)):
    box("Upper cassette", 15.18, d, 8.16, 0.48, l, 3.49, steel, 0.17)
    box("Cassette flange", 15.44, d - l * 0.37, 8.16, 0.19, 0.37, 3.07, blued)
    box("Cassette foot", 15.31, d, 6.22, 0.46, l - 0.28, 0.64, blued)
for d in (121.62, 126.4):
    for i in range(3):
        box("Upper slot", 15.46, d, 7.54 + i * 0.55, 0.15, 2.01, 0.25, dark)
strip(15.52, 132.15, 8.17, 5, 0.92)
for a, b in ((113.5, 124.87), (125, 134.98), (135.11, 136.21)):
    plate(
        "Dorsal belt",
        13.15,
        15.66,
        [(a, 9.94), (a + 2.5 if a < 115 else a, 12.59), (b, 12.59), (b, 9.94)],
    )
plate(
    "Swept buttress",
    13.3,
    15.93,
    [(136.3, 10.12), (136.3, 12.59), (141.5, 12.59), (147.36, 5.42), (139.14, 5.42)],
)
box("Buttress lock", 15.92, 140.55, 6.59, 0.21, 2.58, 0.47, edge)
# Preserve the firing envelope around the swept barrels at stations 126–136.
for a, b in ((118, 127.7), (127.85, 139.04), (139.19, 152.29)):
    plate("Side strake", 15.45, 16.37, [(a, -2.16), (a, 3.84), (b, 3.84), (b, -2.16)])
    box("Strake rim", 16.34, (a + b) / 2, 3.5, 0.13, b - a - 0.49, 0.2, white)
    box("Strake lock", 16.39, b - 1.31, 0.05, 0.17, 2.28, 0.38, edge)
    box("Lock tongue", 16.48, b - 1.31, 0.05, 0.09, 1.47, 0.16, white, 0.025)
box("Gun recess", 15.53, 133.78, -4.66, 0.32, 16.27, 4.25, dark)
for d, l in ((128.15, 4.31), (133.55, 6.01), (139.34, 5.04)):
    box("Ammunition shield", 15.72, d, -4.46, 0.28, l, 3.06, steel, 0.12)
    box("Shield step", 15.87, d, -5.35, 0.12, l - 0.48, 0.67, blued)
    box("Shield pin", 15.89, d - l * 0.32, -4.01, 0.15, 0.36, 0.85, edge)
strip(15.89, 134, -3.94, 4, 0.85)
box("Joint liner", 14.38, 135.49, 3.55, 1.96, 1.33, 3.18, white)
box("Aft channel", 15.26, 147.42, -5.52, 0.82, 10.91, 5.67, dark)
for d, l in ((144.48, 4.69), (149.49, 4.99)):
    box("Feed housing", 15.8, d, -5.63, 0.67, l, 4.35, steel, 0.19)
    box("Feed panel", 16.12, d, -6.21, 0.29, l - 0.46, 2.07, blued)
    for i in range(3):
        box("Feed slot", 16.28, d, -6.81 + i * 0.56, 0.13, l - 1.3, 0.24, dark)
strip(16.16, 144.55, -4.38, 4, 0.78)
plate(
    "Stern joint",
    14.39,
    16.21,
    [(150.6, -7.8), (153.32, -1.59), (159.21, -1.59), (155.21, -7.8)],
)
plate(
    "Lower chine",
    12.42,
    15.41,
    [(145.62, -14.36), (148.85, -8.35), (155.66, -8.35), (151.36, -13.56)],
)
# Ventral inspection hatches and pairs of louvers flank the keel.
for d in (109, 126):
    box("Inspection seat", 7.45, d, -18.2, 5.9, 10.35, 0.84, white, 0.21)
    box("Inspection gasket", 7.45, d, -18.64, 4.32, 7.49, 0.27, dark, 0.12)
    box("Inspection lid", 7.45, d, -18.8, 4.03, 7.17, 0.26, white, 0.11)
    for offset in (-2.42, 2.42):
        for x in (5.51, 9.39):
            box("Lid catch", x, d + offset, -18.93, 0.51, 0.46, 0.19, edge)

# Follow the sloping skirt faces with flush service catches.
for d, z in ((106, -14), (116, -14), (124, -14), (134, -14), (143, -12)):
    for name, x, w, l, h, c in (
        ("Skirt fitting", 15.3, 0.2, 1.74, 0.65, edge),
        ("Catch", 15.43, 0.14, 1.24, 0.35, white),
    ):
        fitting = box(name, x, d, z, w, l, h, c, 0.045)
        for v in fitting.data.vertices:
            v.co.x += 0.5 * v.co.z
# Step the ventral armor up into the transom.
plate(
    "Keel fairing",
    4.1,
    11.86,
    [
        (134.61, -17.82),
        (136.12, -13.57),
        (150.3, -11.08),
        (150.3, -13.04),
        (143.52, -16.39),
    ],
)
# Rake the upper surfaces together so the cassette faces, lamps and locks
# follow the armor inward while retaining their station and height in profile.
for part in group.objects:
    if part.location.z < 5.5:
        continue
    for v in part.data.vertices:
        v.co.x -= 0.24 * v.co.z
    part.location.x -= 0.24 * (part.location.z - 5.5)
    part.data.update()

# Linked reflected instances keep changes to individual panels paired.
for obj in list(group.objects):
    other = obj.copy()
    group.objects.link(other)
    other.location.x *= -1
    other.scale.x = -1
    other.rotation_euler.y *= -1
    other.name = obj.name + " Port"
for d, z in ((99.18, -19.47), (105.64, -19.23), (122, -18.75), (129.1, -18.53)):
    box("Keel vent", 0, d, z, 5.84, 5.55, 0.69, black, 0.18)
    for j in range(5):
        box(
            "Keel vane", 0, d + (j - 2) * 0.99, z - 0.38, 5.39, 0.64, 0.38, steel, 0.09
        ).rotation_euler.x = 0.3
    box("Vent spine", 0, d, z - 0.54, 0.44, 5.63, 0.34, blued)

for d, z in ((101, -19.45), (125, -18.65)):
    for side in (-1, 1):
        box("Keel rail", side * 3.34, d, z, 0.84, 12.65, 0.56, blued)
        for j in range(3):
            box(
                "Keel marker",
                side * 3.34,
                d + j * 1.12,
                z - 0.29,
                0.34,
                0.91,
                0.15,
                amber,
            )


def camera(name, target, offset, width):
    cam = s.objects["Stern armor"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = name
    s.objects["Stern armor"].users_collection[0].objects.link(cam)
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    s.camera = cam


camera("Belt profile", (-12, -38, -1), (-90, 0, 0), 69)
camera("Keel bays", (0, -30, -13), (-24, -14, -80), 67)
camera("Aft machinery", (-12, -38, 1), (-86, -36, 24), 74)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
