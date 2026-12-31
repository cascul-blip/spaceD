"""Install Akizuki's linked drive assemblies on the tower-stage master."""

import sys
from math import cos, sin, tau
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import tools, materials, dark, steel, black, blued, amber, edge

sys.path.pop(0)

s = bpy.context.scene
group = bpy.data.collections["03   Twin drives"]
assert len(group.objects) == 16 and all(
    o.name.startswith("Drive ring") for o in group.objects
)
for o in list(group.objects):
    bpy.data.objects.remove(o, do_unlink=True)

node, turn, block = tools(group)
root = node("Port drive", None, (-7.5, 90, 0))


def emitter(name, rgb, strength):
    m = bpy.data.materials["Drive"].copy()
    m.name = name
    m.diffuse_color = (*rgb, 1)
    shader = m.node_tree.nodes["Principled BSDF"]
    for op in ("Emission Color", "Base Color"):
        shader.inputs[op].default_value = m.diffuse_color
    shader.inputs["Emission Strength"].default_value = strength
    materials.append(m)
    return len(materials) - 1


ice = emitter("Drive • plasma", (0.012, 0.91, 1), 3)
teal = emitter("Drive • liner", (0.004, 0.41, 0.5), 1.2)


# Sweep a closed axial section over separated sectors. One editable mesh per row.
def sectors(name, n, span, section, steps=4, phase=0, bevel=0.025):
    verts, faces, colors = [], [], []
    k = len(section)
    for i in range(n):
        for j in range(steps + 1):
            angle = tau * ((i + phase) / n + span * (j / steps - 0.5) / 360)
            a = len(verts)
            verts.extend((r * cos(angle), -d, r * sin(angle)) for d, r, c in section)
            if j == 0:
                faces.append(tuple(reversed(range(a, a + k))))
                colors.append(dark)
            else:
                for h, (_, _, c) in enumerate(section):
                    p, q = a + h, a + (h + 1) % k
                    faces.append((p - k, q - k, q, p))
                    colors.append(c)
        faces.append(tuple(range(a, a + k)))
        colors.append(dark)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [f[::-1] for f in faces])
    for m in materials:
        mesh.materials.append(m)
    for f, c in zip(mesh.polygons, colors):
        f.material_index = c
    obj = node(name, root, (0, 0, 0), mesh)
    if bevel:
        mod = obj.modifiers.new("Chamfer", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.harden_normals = True
        obj.modifiers.new("Plate normals", "WEIGHTED_NORMAL")


def ring(name, a, b, r, base, c):
    turn(
        name,
        root,
        [
            (a, base, dark),
            (a, r - 0.09, c),
            (a + 0.09, r, c),
            (b - 0.09, r, c),
            (b, r - 0.09, dark),
            (b, base, black),
        ],
    )


def pads(name, n, width, a, b, r, base, c, phase=0):
    sectors(
        name,
        n,
        width,
        [(a, base, dark), (a, r, c), (b, r, c), (b, base, dark)],
        phase=phase,
        bevel=min(0.03, (r - base) / 5),
    )


# Load path from the armored socket through the two stepped jacket courses.
turn(
    "Reactor case",
    root,
    [
        (154, 7.12, dark),
        (163, 7.12, black),
        (163, 6.98, dark),
        (168.8, 6.98, steel),
        (169.3, 6.38, dark),
        (174, 6.38, steel),
        (174.5, 5.93, black),
        (178, 5.93, dark),
        (178, 5.1, black),
        (165, 5.1, black),
        (165, 0.02, black),
        (154, 0.02, dark),
    ],
)
pads("Socket dogs", 16, 20, 161.9, 163.65, 7.36, 6.93, steel)
pads("Socket indicators", 8, 4, 162.34, 162.88, 7.40, 7.28, amber)
ring("Forward clamp", 163.66, 164.24, 7.46, 6.9, blued)
ring("Clamp trim", 163.79, 164.02, 7.48, 7.38, edge)
sectors(
    "Coolant jackets",
    16,
    21.85,
    [
        (164.3, 6.91, dark),
        (164.3, 7.21, steel),
        (164.59, 7.39, steel),
        (167.97, 7.39, steel),
        (168.44, 7.14, dark),
        (168.44, 6.87, dark),
    ],
    8,
)
pads("Jacket catches", 16, 5, 164.62, 167.38, 7.44, 7.31, blued, 0.36)
pads("Strip wells", 4, 4.7, 164.48, 167.76, 7.46, 7.31, black)
for i in range(3):
    pads(
        "Service strip", 4, 1.8, 164.72 + i * 0.94, 165.53 + i * 0.94, 7.49, 7.41, amber
    )
ring("Expansion joint", 168.53, 169.12, 7.17, 6.5, blued)
sectors(
    "Aft shrouds",
    20,
    17.35,
    [
        (169.36, 6.32, dark),
        (169.36, 6.61, steel),
        (169.64, 6.85, steel),
        (173.49, 6.85, steel),
        (173.85, 6.54, dark),
        (173.85, 6.32, dark),
    ],
    6,
)
pads("Inspection plates", 10, 10, 170.17, 173, 6.96, 6.75, blued)
pads("Plate latches", 10, 4, 172.29, 172.65, 7, 6.91, edge)
ring("Shroud lock", 173.96, 174.64, 6.43, 5.87, steel)
ring("Bell collar", 174.77, 175.49, 6.26, 5.84, blued)
pads("Collar splines", 32, 9.8, 175.61, 177.87, 6.16, 5.87, steel)
# Flared bore, alternating vanes and recessed two-color discharge cells.
turn(
    "Bell",
    root,
    [
        (177.57, 5.78, blued),
        (178, 6.18, steel),
        (178.48, 6.18, blued),
        (178.63, 5.97, dark),
        (179.68, 5.97, steel),
        (179.87, 5.83, dark),
        (179.87, 4.49, edge),
        (179.85, 4.36, blued),
        (179.56, 4.36, black),
        (175, 3.18, dark),
        (175, 5.37, dark),
    ],
)
sectors(
    "Heat tiles",
    24,
    14.36,
    [
        (178.73, 5.91, steel),
        (178.73, 6.04, steel),
        (179.76, 6.04, edge),
        (180, 5.8, steel),
        (180, 5.17, blued),
        (179.83, 5.09, dark),
        (179.77, 5.09, dark),
    ],
    5,
    phase=0.5,
)
sectors(
    "Refractory vanes",
    32,
    4.7,
    [
        (175.22, 3.32, blued),
        (179.58, 4.45, steel),
        (179.48, 4.13, steel),
        (175.22, 2.99, dark),
    ],
    2,
)
turn(
    "Discharge bed",
    root,
    [
        (174, 3.56, dark),
        (175.28, 3.56, black),
        (175.28, 1.81, black),
        (169, 1.81, black),
        (169, 3.56, dark),
    ],
)
for name, r, R, d, c in [
    ("Outer cells", 2.33, 3.12, 175.56, teal),
    ("Arc", 2.46, 2.98, 175.61, ice),
    ("Inner cells", 1.91, 2.28, 175.45, teal),
]:
    pads(name, 24, 13.4 if c == ice else 14.1, 175.21, d, R, r, c, 0.5)
block("Chamber stop", root, 0, 166, 0, 3, 2.1, 3, black)
turn(
    "Throat liner",
    root,
    [(175.49, 1.94, blued), (175.49, 1.78, black), (172, 1.54, black), (172, 2, dark)],
)
pads("Rim inserts", 16, 5, 179.7, 179.96, 5, 4.64, black)
pads("Rim markers", 16, 2.4, 179.93, 180, 4.91, 4.73, amber)
node("Port exhaust", root, (0, -180, 0))
other = node("Starboard drive", None, (7.5, 90, 0))
for part in root.children:
    if not part.data:
        node("Starboard exhaust", other, part.location)
    if part.data:
        copy = part.copy()
        group.objects.link(copy)
        copy.parent = other
        copy.name = part.name + " R"


def camera(name, target, offset, width):
    cam = s.objects["Sensor masts"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = name
    s.objects["Sensor masts"].users_collection[0].objects.link(cam)
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    s.camera = cam


camera("Nozzle", (-7.5, -87, 0), (-4, -60, 4), 22)
camera("Engine profile", (0, -79, 0), (-65, -10, 6), 39)
camera("Twin engines", (0, -79, 1), (-25, -64, 17), 49)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
