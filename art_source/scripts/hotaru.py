"""HAR-01. Metres, +Y forward. Build editable parts, then batch by moving link."""

from pathlib import Path
from math import sin, cos, pi, radians
import bpy
import bmesh

root = Path(__file__).resolve().parents[2]
out = root / "game/assets/hotaru"
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.fps = 16
scene.frame_end = 129


def paint(name, color, metal=0.35, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = m.diffuse_color
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = 0.32
    if glow:
        p["Emission Color"].default_value = m.diffuse_color
        p["Emission Strength"].default_value = glow
    return m


ivory = paint("Porcelain", (0.83, 0.75, 0.61))
sand = paint("Warm ceramic", (0.52, 0.44, 0.34))
navy = paint("Indigo", (0.055, 0.07, 0.12))
rubber = paint("Gasket", (0.012, 0.016, 0.026))
steel = paint("Brushed steel", (0.24, 0.26, 0.3), 0.78)
yellow = paint("Safety yellow", (0.98, 0.49, 0.016))
red = paint("Fleet red", (0.62, 0.038, 0.018))
glass = paint("Bridge glass", (0.46, 0.16, 0.015), 0.6, 0.16)
lamp = paint("Amber", (1, 0.26, 0.012), 0.1, 3)
blue = paint("Ion", (0.01, 0.58, 1), 0.1, 5)
fire = paint("Plasma", (1, 0.18, 0.008), 0.1, 12)
links = []


def joint(name, pos, parent=None):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    obj.empty_display_size = 0.45
    links.append(obj)
    return obj


def prism(mat, pos, axis, depth, profile, bevel=0, name="Plate"):
    # Profile coordinates run in the other two axes, in XYZ order.
    verts = []
    for sign in (-1, 1):
        for a, b in profile:
            v = [a, b]
            v.insert(axis, sign * depth / 2)
            verts.append(v)
    n = len(profile)
    faces = [list(range(n)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    return solid(mat, pos, verts, faces, bevel, name)


def solid(mat, pos, verts, faces, bevel, name):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=1 if bevel >= 0.2 or name in ("Hook", "Mandible") else 2,
            clamp_overlap=True,
        )
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.parent = link
    obj.location = pos
    return obj


def box(mat, x, y, z, w, d, h, b=0, name="Panel"):
    a, c = w / 2, d / 2
    # Clip the corners of small service plates, lamps and grille inserts too.
    if not b:
        cut = min(a, c) * 0.32
        profile = [
            (-a + cut, -c),
            (a - cut, -c),
            (a, -c + cut),
            (a, c - cut),
            (a - cut, c),
            (-a + cut, c),
            (-a, c - cut),
            (-a, -c + cut),
        ]
        return prism(mat, (x, y, z), 2, h, profile, 0, name)
    return prism(mat, (x, y, z), 2, h, [(-a, -c), (a, -c), (a, c), (-a, c)], b, name)


def pin(mat, x, y, z, r, length, axis=0, n=24):
    return prism(
        mat,
        (x, y, z),
        axis,
        length,
        [(r * cos(i * 2 * pi / n), r * sin(i * 2 * pi / n)) for i in range(n)],
        name="Spindle",
    )


def badges(x, y, z, axis=0):
    for offset in (-0.18, 0.18):
        if axis == 0:
            box(red, x, y + offset, z, 0.045, 0.23, 1.85).rotation_euler.x = -0.46
        else:
            box(red, x + offset, y, z, 0.23, 1.85, 0.045).rotation_euler.z = -0.46


def loft(mat, rings, name):
    n = len(rings[0])
    last = (len(rings) - 1) * n
    faces = [tuple(range(n)), tuple(range(last, last + n))]
    for start in range(0, last, n):
        for i in range(n):
            a = start + i
            b = start + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    return solid(mat, (0, 0, 0), sum(rings, []), faces, 0, name)


def cab_layer(mat, name, sections):
    # A short front facet and long diagonal lights on either side of the bridge.
    rings = []
    for z, w, front, back, cut in sections:
        half = [
            (w * 0.54, front),
            (w * 0.88, front - cut * 0.56),
            (w, front - cut),
            (w, back + 1.65),
            (w - 0.62, back + 0.48),
            (w - 1.56, back),
        ]
        rings.append(
            [(x - 7.25, y, z) for x, y in half]
            + [(-x - 7.25, y, z) for x, y in reversed(half)]
        )
    loft(mat, rings, name)


def hose(x, y0, y1, z, arch, radius):
    rings = []
    for i in range(21):
        t = i / 20
        slope = 4 * arch * (1 - 2 * t) / (y1 - y0)
        scale = radius / (1 + slope * slope) ** 0.5
        rings.append(
            [
                (
                    x + radius * cos(a),
                    y0 + t * (y1 - y0) - scale * slope * sin(a),
                    z + 4 * arch * t * (1 - t) + scale * sin(a),
                )
                for a in [j * pi / 6 for j in range(12)]
            ]
        )
    obj = loft(rubber, rings, "Hydraulic hose")
    for face in obj.data.polygons:
        face.use_smooth = True
    for y in (y0, y1):
        pin(steel, x, y, z, radius * 1.65, 0.54, 2)
        pin(sand, x, y, z + 0.18, radius * 1.72, 0.08, 2)


# Longitudinal sections share the shoulder's high ridge and tucked belly.
# Each station is (Y, half-width, half-height, Z). The end rings contract
# to form sloped transitions instead of terminating in a square flange.
def casing(mat, x, stations, name):
    outline = [
        (-0.56, 1),
        (0.56, 1),
        (1, 0.22),
        (0.92, -0.34),
        (0.53, -0.94),
        (0, -1),
        (-0.53, -0.94),
        (-0.92, -0.34),
        (-1, 0.22),
    ]
    return loft(
        mat,
        [[(x + u * w, y, z + v * h) for u, v in outline] for y, w, h, z in stations],
        name,
    )


hull = link = joint("Hotaru", (0, 0, 0))
casing(
    navy,
    0,
    [
        (0.5, 10.8, 4, -0.65),
        (-4, 12, 4.65, -0.65),
        (-16, 10.5, 4.5, -0.8),
        (-23, 7.4, 3.92, -0.83),
        (-27, 4.2, 2.6, -0.75),
    ],
    "Keel",
)
casing(
    steel,
    0,
    [(4, 7, 1, -4.64), (-9, 10, 1.35, -4.52), (-23, 5, 1.14, -4.18)],
    "Ventral spine",
)
casing(
    ivory,
    0,
    [
        (-15, 6.8, 1.2, 2.95),
        (-19, 7.42, 2.35, 3.26),
        (-23.2, 6.24, 1.9, 3),
        (-26.45, 3.94, 1.3, 1),
    ],
    "Dorsal wedge",
)
for j in range(6):
    y = -16.2 - j * 0.95
    z = 4.54 + 0.35 * j if j < 3 else 5.57 - 0.19 * (j - 3)
    for side in (-1, 1):
        box(steel, side * 2.1, y, z, 4.24, 0.6, 0.46, 0.11).rotation_euler.z = (
            side * 0.2
        )
casing(rubber, 0, [(-26, 4.9, 2.97, -0.86), (-27.45, 3.84, 2.29, -0.8)], "Reactor vent")
for i in range(-2, 3):
    pin(steel, i * 1.19, -27.56, -0.82, 0.56, 0.43, 1, 6)
    pin(rubber, i * 1.19, -27.8, -0.82, 0.41, 0.1, 1, 6)

# A real recess behind the front grille leaves the entire swept volume clear.
box(rubber, 0, 0.8, 0, 16, 0.6, 10)
# Midpoint of the short (17.11 m) and extended (27.26 m) lip positions.
lip = 22.185
box(steel, 0, (lip + 0.8) / 2, -5.31, 16, lip - 0.8, 0.68, 0.15, "Ore chute")
box(navy, 0, lip, -5.17, 16, 0.52, 0.89, 0.08)
for i in range(-8, 9):
    box(yellow, i * 0.9, lip + 0.28, -5.17, 0.44, 0.08, 0.82).rotation_euler.y = 0.55
    box(steel, i * 0.9, (lip + 1) / 2, -4.82, 0.24, lip - 2, 0.29, 0.07)
    box(lamp, i * 0.9, 1.28, -2, 0.12, 0.12, 1.2)
    box(steel, i * 0.9, 1.15, -0.2, 0.25, 0.3, 8)
box(navy, 0, 5.75, 5.45, 16.6, 12.6, 0.88, 0.19, "Fixed roof")
for i in range(-5, 6):
    box(steel, i * 1.42, 5.5, 5.88, 1.33, 10.8, 0.36, 0.13)
    box(navy, i * 1.42, 6, 6.07, 1.2, 8.8, 0.16, 0.06)
for y in (1.7, 9.7):
    box(rubber, 0, y, 6.22, 15.6, 0.38, 0.23, 0.08)
for x in (-6, 6):
    box(lamp, x, 12.17, 5.41, 2, 0.25, 0.22)
    box(lamp, x, 1.32, 2, 1.4, 0.24, 0.27)
link = gate = joint("Ore_grille", (0, 11.62, 4.46), hull)
pin(steel, 0, 0, 0, 0.46, 16.7)
box(rubber, 0, -0.24, -4.56, 15.2, 0.46, 8.96, 0.18)
for i in range(-5, 6):
    x = i * 1.38
    box(navy, x, 0.12, -4.54, 1.27, 0.66, 8.88, 0.18, "Grille rib")
    box(steel, x, 0.46, -7.99, 1.1, 0.12, 0.42, 0.035)
    box(steel, x, 0.43, -1.02, 0.75, 0.14, 0.25, 0.04)
box(steel, 0, 0.04, -8.84, 15.24, 0.83, 0.44, 0.08)
for f, angle in [(1, 0), (32, 0), (53, 85), (75, 85), (94, 0), (129, 0)]:
    gate.rotation_euler.x = -radians(angle)
    gate.keyframe_insert(data_path="rotation_euler", frame=f)
link = hull

# Measure from the high point of the main shoulder to the underside of the sill.
crest_height = 7.29
sill_height = crest_height + 0.7
cab_layer(
    steel,
    "Bridge mount",
    [
        (3.4, 3.7, -0.8, -11, 2),
        (6.4, 4.63, 1.72, -10.65, 3),
        (sill_height, 3.72, 0.96, -10, 2.5),
    ],
)
cab_layer(
    navy,
    "Isolation collar",
    [
        (sill_height - 0.38, 4.13, 1.47, -10.3, 2.8),
        (sill_height + 0.12, 4.34, 1.63, -10.65, 3),
    ],
)
link = joint("Cabin", (0, 0, sill_height - 5.83), hull)
cab_layer(
    ivory,
    "Bridge sill",
    [
        (5.83, 4.32, 1.6, -10.65, 3),
        (6.57, 5.1, 2.46, -10.5, 3.2),
        (6.98, 5.03, 2.36, -10.47, 3.2),
    ],
)
cab_layer(
    navy,
    "Window seals",
    [(6.96, 4.88, 2.19, -10.32, 3.1), (7.12, 4.86, 2.05, -10.31, 3.1)],
)
cab_layer(
    glass,
    "Wraparound windshield",
    [(7.1, 4.76, 2.04, -10.19, 3.1), (9.8, 3.91, -0.65, -9.87, 2.58)],
)
cab_layer(
    navy, "Header", [(9.75, 3.98, -0.52, -9.96, 2.58), (9.92, 4.04, -0.55, -10.01, 2.6)]
)
cab_layer(
    ivory,
    "Bridge crown",
    [
        (9.86, 4.19, -0.37, -10.2, 2.72),
        (10.1, 4.12, -0.45, -10.13, 2.7),
        (10.74, 3.13, -2.69, -9.41, 1.69),
    ],
)
cab_layer(
    navy,
    "Roof inset",
    [(10.73, 2.2, -3.56, -8.68, 1.2), (10.86, 2.08, -3.83, -8.53, 1.12)],
)
for i in range(5):
    box(steel, -7.25, -7.66 + i * 0.74, 10.89, 3.37, 0.46, 0.1, 0.04)
for sign in (-1, 1):
    # Mullions join corresponding points on the two windshield profiles.
    for dx, y, dx2, y2, width in [
        (2.57, 2.04, 2.11, -0.65, 0.16),
        (4.19, 0.304, 3.44, -2.095, 0.14),
        (4.76, -1.06, 3.91, -3.23, 0.19),
        (4.76, -5.52, 3.91, -6.32, 0.16),
        (4.76, -7.77, 3.91, -7.86, 1.7),
    ]:
        rings = []
        for xx, yy, z in [(dx, y, 7.06), (dx2, y2, 9.89)]:
            rings.append(
                [
                    (-7.25 + sign * xx + u, yy + v, z)
                    for u, v in [
                        (-0.11, -width / 2),
                        (0.11, -width / 2),
                        (0.11, width / 2),
                        (-0.11, width / 2),
                    ]
                ]
            )
        loft(navy if width < 1 else ivory, rings, "Bridge frame")
    box(lamp, -7.25 + sign * 2.42, 2.43, 6.76, 0.34, 0.12, 0.14)
box(navy, -7.25, 0.68, 8.47, 0.14, 0.23, 3.9, 0.04).rotation_euler.x = 0.784
for x, h in [(-9, 3.3), (-8, 2), (-7.5, 2.5)]:
    pin(steel, x, -8, 10.75 + h / 2, 0.085, h, 2)
pin(lamp, -9, -8, 14.05, 0.14, 0.32, 2)
link = hull
box(steel, 3.6, -6, 4.3, 5, 8, 2, 0.4)
for i in range(6):
    box(navy, 3.6, -8.7 + i, 5.3, 4, 0.65, 0.36)
for s, side in [(-1, "Port"), (1, "Starboard")]:
    link = hull
    x = s * 12.35
    prism(
        steel,
        (s * 8.02, 11, 0),
        0,
        0.57,
        [(-10, -5.55), (lip - 11, -5.55), (lip - 11, -4.3), (0.5, 4.8), (-10, 4.8)],
        0.12,
    )
    for y in (3, 6, 9):
        box(lamp, s * 7.72, y, -2.96, 0.09, 1.54, 0.16)
        box(steel, s * 7.73, y, -3.26, 0.08, 2.2, 0.28)
    box(lamp, s * 7.71, 12.8, -2.96, 0.09, 2.8, 0.16)

    # The crest falls toward both ends. Leave a slot between the two cheeks
    # so that the boom can fold up without crossing the armor.
    def cheek(mat, a, b, outline, bevel, name):
        return prism(mat, (s * (a + b) / 2, 0, 0), 0, b - a, outline, bevel, name)

    chassis = cheek(
        navy,
        8.28,
        15.95,
        [
            (-8, -2.8),
            (-5, -5.3),
            (11, -5.3),
            (12, -3.8),
            (9.35, 1.3),
            (8.4, 4.7),
            (-5, 4.6),
            (-8, 2.1),
        ],
        0.38,
        "Shoulder chassis",
    )
    skirt = cheek(
        sand,
        8.39,
        16.22,
        [
            (-7, -2.2),
            (-4.32, -5.56),
            (9.84, -5.56),
            (13.47, -3.2),
            (12.8, -2.15),
            (-6, 1.23),
        ],
        0.27,
        "Chin guard",
    )
    crest = [
        (-8.12, 0.19),
        (-6.91, 4.01),
        (-3.43, 6.98),
        (3.47, crest_height),
        (7.81, 6.11),
        (13.86, 1.84),
        (13.23, -1.36),
        (10.92, -2.64),
        (-5.48, -2.26),
    ]
    cheek(ivory, 8.24, 10.85, crest, 0.31, "Inboard shoulder")
    # Cut the plates at the widest part before bending them so the ridge
    # runs continuously across the markings and their backing.
    ridge_z = 2.05
    shoulder_x = 18.46

    def fold(obj, shell=False, height=ridge_z, above=-0.54, below=0.37):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            plane_co=(0, 0, height),
            plane_no=(0, 0, 1),
            dist=1e-6,
        )
        for v in bm.verts:
            if shell and s * v.co.x < 0:
                continue
            dz = v.co.z - height
            v.co.x += s * dz * (above if dz > 0 else below)
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()

    fold(cheek(ivory, 14.48, shoulder_x, crest, 0.34, "Outboard shoulder"), shell=True)

    def applique(mat, profile, base, thickness, name):
        fold(cheek(mat, base, base + thickness, profile, 0, name))

    panel_x = shoulder_x + 0.33

    def panel_surface(profile, base, inset=1):
        return [(s * base, y * inset, 3.5 + (z - 3.5) * inset) for y, z in profile]

    shield = [
        (-6.5, 1.05),
        (-5.39, 3.94),
        (-3.16, 6.11),
        (3.34, 6.41),
        (5.94, 1.66),
        (5.46, 0.67),
        (-5.68, 0.67),
    ]
    fold(
        loft(
            navy,
            [
                panel_surface(shield, shoulder_x - 0.05),
                panel_surface(shield, shoulder_x + 0.12),
            ],
            "Shield seam",
        )
    )
    fold(
        loft(
            ivory,
            [
                panel_surface(shield, shoulder_x + 0.09, 0.98),
                panel_surface(shield, panel_x - 0.10, 0.94),
                panel_surface(shield, panel_x, 0.89),
            ],
            "Crest plate",
        )
    )
    for y in (-4.84, 4.26):
        applique(
            steel,
            [(y, 1.06), (y + 0.46, 1.06), (y + 0.46, 1.47), (y, 1.47)],
            panel_x - 0.01,
            0.052,
            "Latch",
        )
    cheek(
        ivory,
        10.72,
        14.59,
        [
            (-8.12, 0.19),
            (-6.91, 4.01),
            (-3.43, 6.98),
            (3.47, crest_height),
            (7.81, 6.11),
            (9.27, 5.08),
            (9.27, 1.2),
            (-4, -1.2),
        ],
        0.27,
        "Crest",
    )
    cheek(
        steel,
        10.76,
        14.55,
        [(7.8, 2.3), (9.8, 2.3), (9.46, 4.57), (8.34, 5.03)],
        0.16,
        "Socket lining",
    )

    # The lower return slopes inward toward the belly. Keep the inboard
    # edge fixed and seat the cooling fins on the same inclined face.
    for part in (skirt, chassis):
        fold(part, shell=True, height=-3.03, above=0, below=0.48)

    def incline(obj):
        # Apply the shear in hull space, including the cant of each fin.
        rotation = obj.rotation_euler.to_matrix()
        for v in obj.data.vertices:
            z = obj.location.z + (rotation @ v.co).z
            v.co.x += s * 0.48 * (z + 3.03)
        obj.data.update()

    vent = cheek(
        navy,
        16.18,
        16.37,
        [(-3.79, -4.9), (3.22, -4.9), (4.69, -2.31), (-4.9, -2.1)],
        0.08,
        "Heat sink",
    )
    incline(vent)
    for k in range(8):
        fin = box(steel, s * 16.39, -3.14 + k * 0.84, -3.56, 0.11, 0.32, 1.76, 0.04)
        fin.rotation_euler.x = 0.24
        incline(fin)
    incline(box(lamp, s * 16.46, -2.45, -3.54, 0.12, 0.26, 0.73))
    for y in (7.4, 8.43):
        applique(
            red,
            [(y, -1.89), (y + 0.63, -1.89), (y + 3.48, 2.3), (y + 2.85, 2.3)],
            shoulder_x - 0.012,
            0.043,
            "Fleet stripe",
        )
    for dx in (-0.54, 0.54):
        box(red, s * (12.65 + dx), 5.66, 6.742, 0.65, 4.32, 0.067).rotation_euler.x = (
            -0.265
        )
    for y, z, a in [(-3.34, 6.97, 0.045), (3.45, 7.25, 0.045)]:
        box(sand, s * 12.08, y, z, 6.85, 0.1, 0.097).rotation_euler.x = a
    for dx in (-2.9, 2.5):
        box(navy, s * (12.5 + dx), 1, 7.21, 0.56, 1.96, 0.13, 0.05).rotation_euler.x = (
            0.045
        )
        for k in range(4):
            box(
                steel,
                s * (12.5 + dx),
                0.36 + k * 0.42,
                7.28 + 0.018 * k,
                0.43,
                0.19,
                0.09,
                0.02,
            )
    for dx in (-2.66, 2.66):
        box(lamp, s * (12.48 + dx), 13.7, 0.44, 0.57, 0.23, 0.93, 0.08)
    for i in (-1, 0, 1):
        star = []
        for k in range(10):
            r = (0.72 if i == 0 else 0.54) * (1 if k % 2 == 0 else 0.43)
            star.append((r * sin(k * pi / 5), r * cos(k * pi / 5)))
        applique(
            yellow,
            [(u + 0.75 + i * 1.74, v + 3.5 - 0.45 * abs(i)) for u, v in star],
            panel_x - 0.01,
            0.09,
            "Fleet star",
        )
    x = s * 10.6
    # A tapered service trunk ties the cargo shells to the twin drives.
    casing(
        navy,
        x,
        [
            (-5, 4.2, 4.52, 0.18),
            (-10, 5.25, 5, 0),
            (-18, 4.58, 4.46, 0),
            (-22, 3.96, 3.92, 0),
            (-27, 3.35, 3.24, 0),
        ],
        "Service trunk",
    )
    for j in range(3):
        y = -9.45 - j * 4.53
        w = 5.72 - j * 0.38
        h = 5.52 - j * 0.35
        casing(
            ivory,
            x,
            [
                (y + 2.14, w - 0.5, h - 0.52, 0),
                (y + 1.14, w, h, 0.12),
                (y - 1.4, w - 0.18, h - 0.13, 0.02),
                (y - 2.14, w - 0.69, h - 0.54, -0.1),
            ],
            "Cargo shell",
        )
        casing(
            steel,
            x,
            [
                (y - 2.12, w - 0.65, h - 0.56, -0.1),
                (y - 2.48, w - 0.61, h - 0.52, -0.1),
            ],
            "Pallet lock",
        )
        # Sloping skids and recessed marker lights below each ridge.
        cheek(
            navy,
            10.6 + w - 0.52,
            10.6 + w - 0.13,
            [(y + 1.36, 0.55), (y + 0.78, -0.76), (y - 1.2, -1.36), (y - 0.89, 0.49)],
            0.08,
            "Skid",
        )
        cheek(
            lamp,
            10.6 + w - 0.15,
            10.6 + w - 0.05,
            [(y + 0.59, 0.11), (y + 0.4, -0.21), (y - 0.62, -0.42), (y - 0.5, -0.12)],
            0.02,
            "Cargo light",
        )
        prism(
            steel,
            (x, y, h - 0.1),
            2,
            0.52,
            [
                (-2.33, 0.47),
                (-1.66, 1.25),
                (1.66, 1.25),
                (2.33, 0.47),
                (2, -1.02),
                (0, -1.52),
                (-2, -1.02),
            ],
            0.08,
            "Cargo access",
        )
        for k in (-1, 0, 1):
            box(
                navy, x, y + k * 0.51, h + 0.18, 2.58, 0.26, 0.14, 0.046
            ).rotation_euler.z = (s * 0.12)
        for k in (-1, 1):
            pin(yellow, x + s * 2.35, y + k * 0.98, h + 0.16, 0.09, 1.12, 2, 8)
        pin(yellow, x + s * 2.35, y, h + 0.72, 0.105, 2.18, 1, 8)

    # External hydraulic lines, matching the arm hardware.
    for dx in (-0.44, 0.44):
        hose(x + dx, -22.9, -19.42, 4.05, 1.0, 0.15)
    pin(steel, x, -8.2, 5.84, 0.46, 0.72, 2, 10)
    pin(lamp, x, -8.2, 6.34, 0.29, 0.42, 2, 10)

    # Flared armor transitions to a stepped, recessed ion nozzle.
    casing(
        steel,
        x,
        [
            (-20.84, 4.14, 4.24, 0),
            (-23, 4.88, 4.55, 0),
            (-29.55, 4.08, 3.94, 0),
            (-31.6, 3.82, 3.53, 0),
        ],
        "Drive core",
    )
    casing(
        ivory,
        x,
        [
            (-21.61, 4.36, 4.44, 0),
            (-24.06, 5.88, 5.42, 0.32),
            (-26.46, 5.69, 5.08, 0.29),
            (-29.42, 4.48, 4.25, 0),
        ],
        "Drive mantle",
    )
    for k in (-1, 1):
        y = -25.23 + k * 0.47
        casing(
            red,
            x,
            [
                (y + 0.26, 5.86 + 0.04 * k, 5.34 + 0.07 * k, 0.31),
                (y - 0.24, 5.82 + 0.04 * k, 5.27 + 0.07 * k, 0.31),
            ],
            "Drive stripe",
        )
    # Faceted outboard guards and heat vanes.
    cheek(
        steel,
        15.62,
        16.48,
        [
            (-23.12, 0.75),
            (-24.26, 1.53),
            (-26.38, 1.21),
            (-28.12, -0.64),
            (-26.48, -1.58),
            (-24.36, -1.06),
        ],
        0.095,
        "Drive shield",
    )
    for k in range(3):
        box(
            navy, s * 16.49, -24.82 - 0.54 * k, 0, 0.14, 0.26, 1.69, 0.05
        ).rotation_euler.x = 0.49

    for y, w, h in [(-29.44, 4.55, 4.39), (-30.54, 4.27, 4.08), (-31.63, 4.06, 3.92)]:
        casing(
            navy,
            x,
            [
                (y + 0.33, w - 0.21, h - 0.21, 0),
                (y, w, h, 0),
                (y - 0.39, w - 0.05, h - 0.05, 0),
            ],
            "Cooling band",
        )
        casing(
            steel,
            x,
            [(y - 0.32, w, h, 0), (y - 0.46, w - 0.09, h - 0.09, 0)],
            "Coolant fin",
        )

    casing(
        rubber,
        x,
        [
            (-31.85, 3.83, 3.72, 0),
            (-32.5, 3.52, 3.39, 0),
            (-32.5, 3.25, 3.08, 0),
            (-32.12, 3.16, 2.99, 0),
        ],
        "Nozzle lip",
    )
    # A hollow throat leaves the emitter behind the lip.

    for i in range(-2, 3):
        z = i * 1.06
        span = 3.11 - 0.54 * abs(i)
        prism(
            blue,
            (x, -32.17, z),
            1,
            0.05,
            [
                (-span, -0.04),
                (-span + 0.41, 0.4),
                (span - 0.41, 0.4),
                (span, -0.04),
                (span - 0.5, -0.38),
                (-span + 0.5, -0.38),
            ],
            0,
            "Ion vane",
        )
    joint("Engine_" + side, (x, -32.55, 0), hull)
    for y in (-24, 1):
        pin(steel, x, y, -5.26, 1.22, 1.6, 2)
        pin(rubber, x, y, -6.1, 0.94, 0.14, 2)
        pin(blue, x, y, -6.2, 0.55, 0.11, 2)
    upper = joint("Shoulder_" + side, (s * 12.65, 11.45, 0.1), hull)
    lower = joint("Elbow_" + side, (0, 8, 0), upper)
    wrist = joint("Wrist_" + side, (0, 8, 0), lower)
    for link, w in [(upper, 2.88), (lower, 2.44)]:
        box(navy, 0, 4, 0, w - 0.8, 8, 1.92, 0.35)
        prism(
            ivory,
            (0, 0, 0),
            0,
            w,
            [
                (1, -0.42),
                (6.93, -0.42),
                (6.93, 0.62),
                (5.4, 1.49),
                (2, 1.49),
                (1, 0.91),
            ],
            0.19,
            "Boom armor",
        )
        pin(steel, 0, 0, 0, 0.66, w - 0.38)
        # Enclose the pin ends in fitted, moving armor.
        for sign in (-1, 1):
            prism(
                ivory,
                (sign * (w / 2 - 0.11), 0, 0),
                0,
                0.29,
                [
                    (-0.84, -0.39),
                    (-0.57, 0.69),
                    (0.26, 1.03),
                    (1.85, 0.84),
                    (1.88, -0.34),
                    (0.48, -0.88),
                ],
                0.1,
                "Pivot shroud",
            )
        for sign in (-1, 1):
            dx = sign * (w / 2 - 0.18)
            pin(steel, dx, 4, -0.87, 0.22, 6.64, 1)
            pin(navy, dx, 2.35, -0.87, 0.33, 3.53, 1)
            for y in (1.21, 3.63, 4.11):
                pin(sand, dx, y, -0.87, 0.36, 0.17, 1)
        for y in (3.88, 4.31):
            box(red, s * (w / 2 + 0.01), y, 0.51, 0.04, 0.25, 1.49).rotation_euler.x = (
                -0.46
            )
        hose(-0.38, 1.05, 5.75, 1.14, 1.23, 0.21)
        hose(0.26, 1.05, 5.75, 1.14, 1.04, 0.135)
        hose(0, 1, 6.85, -0.77, -1.02, 0.16)

    # A cylinder spanning the elbow follows the bisector of the two booms.
    # Its second anchor is the same distance forward on the forearm.
    link = upper
    pin(steel, s * 1.55, 6, 0, 0.36, 1.23)
    link = ram = joint("Hydraulic_" + side, (s * 1.97, 6, 0), upper)
    pin(sand, 0, 0.87, 0, 0.32, 1.74, 1)
    for y in (0.26, 1.55, 1.72):
        pin(sand, 0, y, 0, 0.36, 0.13, 1)
    pin(steel, 0, 0, 0, 0.39, 0.7)
    link = rod = joint("Rod_" + side, (0, 0, 0), ram)
    pin(steel, 0, 0.5, 0, 0.19, 1, 1)
    link = lower
    pin(steel, s * 1.64, 2, 0, 0.36, 1.23)
    pin(rubber, s * 2.27, 2, 0, 0.21, 0.11)
    link = wrist
    box(navy, 0, 1.76, 0, 2.7, 4.9, 2.64, 0.65)
    box(ivory, 0, 1.8, 0.4, 2.9, 3.82, 2.22, 0.44)
    pin(steel, 0, 0, 0, 0.64, 2.45)
    for sign in (-1, 1):
        prism(
            ivory,
            (sign * 1.32, 0, 0),
            0,
            0.27,
            [
                (-0.91, -0.46),
                (-0.6, 0.72),
                (0.66, 1.12),
                (2.2, 0.72),
                (1.9, -0.58),
                (0.31, -0.94),
            ],
            0.09,
            "Wrist guard",
        )
    pin(steel, 0, 3.9, 0, 0.99, 1.65, 1)
    pin(rubber, 0, 4.76, 0, 0.78, 0.3, 1)
    pin(lamp, 0, 4.96, 0, 0.49, 0.17, 1)
    jaws = []
    for sign in (-1, 1):
        link = joint(
            ("Upper_" if sign > 0 else "Lower_") + side, (0, 2.9, sign * 1.35), wrist
        )
        jaws.append(link)
        # Side profiles in wrist coordinates. The hook wraps around the
        # emitter, ending just above the short opposing tooth.
        if sign > 0:
            profile = [
                (-0.16, 1.07),
                (0.65, 1.07),
                (1.42, 1.79),
                (2.79, 1.33),
                (3.09, -0.23),
                (3.53, -0.33),
                (3.6, -0.23),
                (3.21, 1.98),
                (1.34, 2.76),
                (-0.17, 1.99),
            ]
            trim = [
                (0.43, 1.77),
                (1.37, 2.09),
                (2.55, 1.78),
                (2.05, 2.16),
                (1.33, 2.42),
                (0.55, 2.1),
            ]
            width = 2.66
        else:
            profile = [
                (-0.17, -1.02),
                (0.63, -1.02),
                (1.62, -1.28),
                (2.26, -1.13),
                (3.09, -0.29),
                (3.53, -0.39),
                (2.22, -1.55),
                (1.55, -1.76),
                (-0.16, -1.93),
            ]
            trim = [
                (0.44, -1.28),
                (1.55, -1.5),
                (2.05, -1.39),
                (1.71, -1.57),
                (0.5, -1.73),
            ]
            width = 2.24

        def jaw_plate(mat, outline, center, depth, bevel, name):
            part = prism(
                mat,
                (center, 0, 0),
                0,
                depth,
                [(y, z - sign * 1.35) for y, z in outline],
                bevel,
                name,
            )
            # Narrow the cutting end in plan as well as in profile.
            for v in part.data.vertices:
                v.co.x -= (center + v.co.x) * 0.16 * max(0, v.co.y - 0.75)
            part.data.update()

        jaw_plate(yellow, profile, 0, width, 0.035, "Hook" if sign > 0 else "Mandible")
        for flank in (-1, 1):
            jaw_plate(navy, trim, flank * width / 2, 0.087, 0.027, "Jaw inlay")
        pin(steel, 0, 0, 0, 0.52, width + 0.25)
        pin(rubber, 0, 0, 0, 0.34, width + 0.34)
        pin(sand, 0, 0, 0, 0.22, width + 0.38, 0, 8)
    link = beam = joint("Cutter_" + side, (0, 5.02, 0), wrist)
    pin(fire, 0, 2, 0, 0.113, 4, 1, 8)
    pin(fire, 0, 4, 0, 0.24, 0.3, 1, 8)

    def animate(obj, path, keys):
        for frame, value in keys:
            setattr(obj, path, value)
            obj.keyframe_insert(data_path=path, frame=frame)

    delay = 0 if s < 0 else 6
    poses = [
        (1, 61, -61, 0),
        (13, 61, -61, 0),
        (34, 14, -24, -10),
        (48, 6, -14, -6),
        (62, 9, -22, -15),
        (76, 7, -16, -7),
        (94, 61, -61, 0),
        (129, 61, -61, 0),
    ]
    for obj, idx in [(upper, 1), (lower, 2), (wrist, 3)]:
        animate(
            obj,
            "rotation_euler",
            [
                (p[0], (radians(p[idx] - (p[idx - 1] if idx > 1 else 0)), 0, 0))
                for p in poses
            ],
        )
    for jaw, sign in zip(jaws, (-1, 1)):
        animate(
            jaw,
            "rotation_euler",
            [
                (f, (sign * radians(a if sign > 0 else a * 0.68), 0, 0))
                for f, a in [(1, 0), (22, 0), (36, 23), (76, 23), (88, 0), (129, 0)]
            ],
        )
    animate(
        beam,
        "scale",
        [
            (f, (k, k, k))
            for f, k in [
                (1, 0.001),
                (38 + delay, 0.001),
                (40 + delay, 1),
                (68 + delay, 1),
                (70 + delay, 0.001),
                (129, 0.001),
            ]
        ],
    )
    bend = lower.animation_data.action.fcurves.find("rotation_euler", index=0)
    for frame in range(1, 130):
        half = bend.evaluate(frame) / 2
        ram.rotation_euler.x = half
        ram.keyframe_insert(data_path="rotation_euler", frame=frame)
        rod.scale.y = 4 * cos(half)
        rod.keyframe_insert(data_path="scale", frame=frame)

scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.region_3d.view_distance = 95
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "art_source/hotaru.blend"), compress=True
)
# Batch static parts relative to their shared pivot, retaining the hierarchy.
bpy.ops.object.select_all(action="DESELECT")
batches = []
for pivot in links:
    parts = [o for o in pivot.children if o.type == "MESH"]
    if not parts:
        continue
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = parts[0]
    obj.name = pivot.name + "_mesh"
    obj.select_set(False)
    batches.append(obj)

for level, ratio in enumerate([1, 0.32, 0.28, 0.32]):
    count = 0
    for obj in batches:
        if level and len(obj.data.vertices) > 36:
            bpy.context.view_layer.objects.active = obj
            mod = obj.modifiers.new("Simplify", "DECIMATE")
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier=mod.name)
            obj.data.validate()
        count += sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print("BUDGET", level, count)
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"harvester_{level}.glb"),
        export_format="GLB",
        export_animation_mode="SCENE",
        export_anim_scene_split_object=False,
        export_anim_slide_to_zero=True,
        export_frame_range=True,
        export_force_sampling=True,
    )
