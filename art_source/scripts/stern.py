"""Fit the flat-ended bridge aerial and the armored stern to the drive master."""

from math import pi, atan
from pathlib import Path
import sys
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import (
    tools,
    materials,
    dark,
    steel,
    black,
    amber,
    edge,
    white,
    blued,
)

sys.path.pop(0)
s = bpy.context.scene

# Preserve the communications socket and the existing 33 m antenna height.
tower = bpy.data.collections["04   Command tower"]
bpy.data.objects.remove(tower.objects["Whip"], do_unlink=True)
node, turn, block = tools(tower)
pylon = turn(
    "Comms pylon",
    None,
    [
        (0, 0.82, steel),
        (0.48, 0.82, edge),
        (0.53, 0.86, edge),
        (0.72, 0.86, dark),
        (0.72, 0.63, blued),
        (1.33, 0.63, edge),
        (1.38, 0.68, edge),
        (1.53, 0.68, dark),
        (1.53, 0.44, steel),
        (5.13, 0.44, dark),
        (5.13, 0.48, blued),
        (5.45, 0.48, edge),
        (5.45, 0.51, edge),
        (5.6, 0.51, steel),
        (5.6, 0.48, steel),
        (5.84, 0.48, blued),
        (5.84, 0.01, black),
        (0, 0.01, dark),
    ],
    32,
)
pylon.rotation_euler.x = -pi / 2
pylon.location = (
    Vector((0, -34, 27.16)) + pylon.rotation_euler.to_matrix() @ pylon.location
)

armor = bpy.data.collections.new("10   Stern armor")
s.collection.children.link(armor)
node, turn, block = tools(armor)


def panel(name, side, rows, color=white, b=0.07):
    """Loft transverse armor sections at successive hull stations."""
    k = len(rows[0][1])
    verts = [(side * x, 90 - d, z) for d, row in rows for x, z in row]
    faces = [tuple(range(k)), tuple(range(len(verts) - k, len(verts)))]
    for base in range(0, len(verts) - k, k):
        for i in range(k):
            a = base + i
            j = base + (i + 1) % k
            faces.append((a, j, j + k, a + k))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(materials[color])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = node(name, None, (0, 0, 0), mesh)
    mod = obj.modifiers.new("Armor edge", "BEVEL")
    mod.width = b
    mod.segments = 2
    mod.harden_normals = True
    obj.modifiers.new("Panel normals", "WEIGHTED_NORMAL")


def box(name, x, d, z, w, l, h, c, b=0.05):
    return block(name, None, x, d - 90, z, w, l, h, c, b)


def marker(x, d, z, width):
    box("Signal bezel", x, d, z, width + 0.37, 0.33, 0.57, dark, 0.11)
    box("Signal recess", x, d + 0.15, z, width + 0.12, 0.13, 0.35, black)
    for j in (-1, 0, 1):
        box(
            "Signal cell",
            x + j * width / 3,
            d + 0.23,
            z,
            width / 3 - 0.048,
            0.09,
            0.19,
            amber,
            0.02,
        )


for side in (-1, 1):
    # Shoulder plates slope down to the high edge of the nozzle sockets.
    def shoulder(top):
        return [
            (2.15, top),
            (11.5, top),
            (16.28, top - 4.78),
            (16.28, 3.15),
            (15.1, 2.04),
            (12.33, 6.38),
            (10.84, 7.64),
            (4, 7.64),
            (1.56, 5.98),
        ]

    panel("Transom visor", side, [(153.6, shoulder(10.95)), (163.24, shoulder(9.51))])
    for x in (5.52, 10.21):
        marker(side * x, 163.31, 8.36, 2.22)

    # Flush service covers and hold-downs follow the visor's pitch.
    def cover(name, x, d, h, w, l, t, c):
        z = 10.95 - (d - 153.6) * 1.44 / 9.64 + h
        ob = box(name, side * x, d, z, w, l, t, c, min(0.12, t * 0.32))
        ob.rotation_euler.x = atan(1.44 / 9.64)

    cover("Access gasket", 8.4, 159.1, 0.03, 3.8, 3.3, 0.16, dark)
    cover("Access plate", 8.4, 159.1, 0.14, 3.55, 3.06, 0.2, white)
    for x in (7.12, 9.68):
        for d in (157.72, 160.48):
            cover("Hatch clamp", x, d, 0.23, 0.26, 0.5, 0.17, blued)
    # Outboard cheek and dark reveal around each circular engine root.
    cheek = [
        (13.2, 6.2),
        (16.08, 4.44),
        (16.08, -1.6),
        (13.13, -5.57),
        (12.72, -5.57),
        (14.35, -3.22),
        (15.04, -1.23),
        (15.04, 1.23),
        (14.31, 3.35),
        (12.45, 5.91),
    ]
    panel("Quarter guard", side, [(152.8, cheek), (162.16, cheek)])
    bezel = [
        (13.55, 4.7),
        (15.95, 4.11),
        (15.95, -1.46),
        (13, -5.4),
        (12.83, -5.39),
        (14.35, -3.22),
        (14.99, -1.23),
        (14.99, 1.23),
        (14.31, 3.35),
    ]
    panel("Socket jamb", side, [(161.8, bezel), (163.46, bezel)], dark)
    box("Jamb inset", side * 15.48, 163.5, 1.62, 0.71, 0.36, 2.76, blued)
    for j in (-1, 0, 1):
        box(
            "Jamb light", side * 15.48, 163.71, 1.62 + j * 0.62, 0.24, 0.16, 0.54, amber
        )
    for d in (153.6, 161.38):
        for z in (-0.72, 3.48):
            box("Belt latch", side * 16.1, d, z, 0.15, 0.68, 0.38, edge)

    def shoe(bottom):
        return [
            (2, -7.52),
            (10.6, -7.52),
            (14.49, -3.66),
            (14.49, -5.8),
            (10, bottom),
            (2, bottom),
        ]

    panel("Lower return", side, [(151.5, shoe(-13.1)), (162.72, shoe(-9.76))])
    box("Lower lock", side * 7.08, 162.74, -8.76, 1.51, 0.22, 0.41, edge)
    box("Lower tongue", side * 7.08, 162.89, -8.76, 1.18, 0.17, 0.24, white)

    # Paired underside service bays on the rising keel plates.
    def bay(name, d, h, w, l, t, c):
        z = -13.1 + (d - 151.5) * 3.34 / 11.22 - h
        ob = box(name, side * 6.48, d, z, w, l, t, c, 0.065)
        ob.rotation_euler.x = -atan(3.34 / 11.22)

    bay("Service surround", 157, 0.04, 5.6, 6.86, 0.23, edge)
    bay("Service seal", 157, 0.16, 5.24, 6.5, 0.13, dark)
    bay("Service door", 156.55, 0.23, 5.04, 5.31, 0.18, white)
    for j in (-1, 0, 1):
        bay("Drain louver", 159.41 + j * 0.24, 0.26, 4.31, 0.14, 0.2, steel)
    marker(side * 7.5, 162.85, -8.04, 1.85)


def key(top):
    return [(-2.06, top), (2.06, top), (1.48, 5.74), (-1.48, 5.74)]


panel("Saddle key", 1, [(151.32, key(10.95)), (163.38, key(9.65))])
box("Saddle hatch", 0, 157.52, 10.32, 2.94, 4.45, 0.25, edge).rotation_euler.x = atan(
    1.30 / 12.06
)
box("Saddle cover", 0, 157.52, 10.46, 2.7, 4.2, 0.16, white).rotation_euler.x = atan(
    1.30 / 12.06
)
panel(
    "Center web",
    1,
    [
        (162.8, [(-1.5, 6.5), (1.5, 6.5), (0.37, 1.8), (-0.37, 1.8)]),
        (163.51, [(-1.5, 6.5), (1.5, 6.5), (0.37, 1.8), (-0.37, 1.8)]),
    ],
    steel,
)
marker(0, 163.6, 4.68, 1.05)


def heel(z):
    return [
        (-2.03, z),
        (2.03, z),
        (2.03, -7.36),
        (1.48, -6.18),
        (-1.48, -6.18),
        (-2.03, -7.36),
    ]


panel("Keel cap", 1, [(151.5, heel(-13.22)), (162.95, heel(-9.84))])
box("Keel socket", 0, 162.35, -5.92, 2.4, 2.34, 1.52, dark)
marker(0, 163.56, -5.72, 1.57)


def camera(name, target, offset, width):
    cam = s.objects["Twin engines"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = name
    s.objects["Twin engines"].users_collection[0].objects.link(cam)
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    s.camera = cam


camera("Pylon", (0, -34, 29), (-30, 46, 8), 17)
camera("Transom", (0, -74, -1), (0, -90, 1), 51)
camera("Under armor", (0, -74, -2), (-38, -65, -35), 57)
camera("Stern armor", (0, -73, 2), (-46, -65, 37), 55)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
