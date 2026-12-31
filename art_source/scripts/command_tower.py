"""Detail Akizuki's command tower on the corrected point-defense master."""

import sys
from pathlib import Path
from math import cos, sin, pi
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import (
    tools,
    steel,
    edge,
    dark,
    black,
    amber,
    white,
    blued,
    materials,
)

sys.path.pop(0)

s = bpy.context.scene
s.frame_set(1)
group = bpy.data.collections["04   Command tower"]
assert (
    "Lower glass" in group.objects
    and abs(s.objects["PD Port Waist socket"].location.y + 8.52) < 0.001
)
for o in list(group.objects):
    if o.name not in ("Drive saddle", "Lower transom", "Aft riser"):
        bpy.data.objects.remove(o, do_unlink=True)
node, turn, block = tools(group)


def p(x, d, z):
    return Vector((x, 90 - d, z))


def box(name, x, d, z, w, l, h, c, b=0.06):
    return block(name, None, x, d - 90, z, w, l, h, c, b)


def loft(name, rings, c, b=0.065):
    n = len(rings[0])
    verts = sum(rings, [])
    faces = [list(range(n)), list(range(len(verts) - n, len(verts)))]
    for i in range(len(verts) - n):
        j = i + 1 if (i + 1) % n else i + 1 - n
        faces.append((i, j, j + n, i + n))
    center = sum(verts, Vector()) / len(verts)
    m = bpy.data.meshes.new(name)
    m.from_pydata([v - center for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.materials.append(materials[c])
    o = node(name, None, center, m)
    if b:
        mod = o.modifiers.new("Edge break", "BEVEL")
        mod.width = b
        mod.segments = 2
        mod.harden_normals = True
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return o


def ring(z, a, d, w, k, x=0):
    return [
        p(x + u, v, z)
        for u, v in [
            (-w + k, a),
            (w - k, a),
            (w, a + k),
            (w, d - k),
            (w - k, d),
            (-w + k, d),
            (-w, d - k),
            (-w, a + k),
        ]
    ]


def deck(name, c, *levels, x=0, b=0.065):
    return loft(name, [ring(*v, x=x) for v in levels], c, b)


def shaft(name, a, b, profile, n=32):
    axis = (b - a).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    rings = [
        [
            a.lerp(b, f) + radius * (cos(2 * pi * i / n) * u + sin(2 * pi * i / n) * v)
            for i in range(n)
        ]
        for f, radius, _ in profile
    ]
    obj = loft(name, rings, profile[0][2], 0.015)
    for _, _, c in profile[1:]:
        obj.data.materials.append(materials[c])
    for face in obj.data.polygons:
        face.material_index = min(face.vertices) // n
    return obj


# The diffuser has its own material so beacon brightness never changes the bridge windows.
lens = materials[amber].copy()
lens.name = "Amber beacon glass"
shader = lens.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Strength"].default_value = 4.2
facing = lens.node_tree.nodes.new("ShaderNodeLayerWeight")
tint = lens.node_tree.nodes.new("ShaderNodeValToRGB")
tint.color_ramp.elements[0].color = (1, 0.52, 0.105, 1)
tint.color_ramp.elements[1].color = (1, 0.132, 0.009, 1)
lens.node_tree.links.new(facing.outputs["Facing"], tint.inputs["Fac"])
lens.node_tree.links.new(tint.outputs["Color"], shader.inputs["Emission Color"])


def lantern(end, axis):
    # Axial distances measured from the former spherical tip center.
    def along(distance):
        return end + axis * distance

    shaft(
        "Lamp socket",
        end,
        end + axis,
        [
            (-1.66, 0.342, steel),
            (-1.51, 0.342, blued),
            (-1.46, 0.377, steel),
            (-1.29, 0.48, dark),
            (-1.17, 0.48, edge),
            (-1.134, 0.45, blued),
            (-1.08, 0.45, dark),
        ],
        48,
    )
    glass = shaft(
        "Beacon",
        end,
        end + axis,
        [
            (-1.102, 0.306, amber),
            (-1.056, 0.327, amber),
            (0.224, 0.327, amber),
            (0.264, 0.306, amber),
        ],
        64,
    )
    for slot in glass.material_slots:
        slot.material = lens
    for face in glass.data.polygons:
        face.use_smooth = True
    shaft(
        "Lamp cap",
        end,
        end + axis,
        [
            (0.24, 0.455, blued),
            (0.295, 0.485, dark),
            (0.526, 0.485, steel),
            (0.575, 0.44, blued),
            (0.575, 0.345, steel),
            (0.563, 0.318, dark),
        ],
        64,
    )
    across = Vector((1, 0, 0))
    other = axis.cross(across)
    for i in range(4):
        ang = pi / 4 + i * pi / 2
        offset = 0.409 * (across * cos(ang) + other * sin(ang))
        shaft(
            "Guard rib",
            along(-1.11) + offset,
            along(0.268) + offset,
            [(0, 0.041, steel), (1, 0.041, steel)],
            16,
        )
    # Hollow bands encircle the ribs without cutting through the diffuser.
    for position in (-0.849, 0.011):
        hoop = turn(
            "Guard hoop",
            None,
            [
                (0.034, 0.377, dark),
                (0.034, 0.459, steel),
                (0.024, 0.466, blued),
                (-0.024, 0.466, steel),
                (-0.034, 0.459, dark),
                (-0.034, 0.377, dark),
            ],
            48,
        )
        hoop.location = along(position)
        hoop.rotation_euler = Vector((0, 1, 0)).rotation_difference(axis).to_euler()


# Taper the foot of the bridge away from the two side platforms.
deck(
    "Citadel",
    dark,
    (6, 94, 144, 9.6, 3),
    (10.25, 96.6, 141, 9.45, 3),
    (15.55, 100.5, 138, 8.2, 2),
)
deck(
    "Glacis",
    white,
    (10.08, 94.9, 103.7, 6.56, 1.52),
    (10.64, 95.1, 104, 6.64, 1.58),
    (16.94, 99.95, 108.6, 5.97, 1.32),
)
deck(
    "Glacis cap", edge, (16.86, 99.95, 108.6, 6, 1.32), (17.24, 100.25, 108.3, 5.8, 1.2)
)
deck(
    "Operations belt",
    steel,
    (14.95, 99.4, 138.8, 8.32, 2.1),
    (15.48, 99, 138.4, 8.65, 2),
    (16.19, 99.6, 137.9, 8.5, 2),
)
# Broad angled side panels and staggered service bays.
for side in (-1, 1):
    for a, d in [(102.1, 108.6), (108.88, 117.7), (118, 125.7), (126, 134.2)]:
        x = side * 8.36
        deck(
            "Trunk panel",
            steel,
            (10.65, a, d, 1.1, 0.36),
            (14.95, a + 1.64, d + 0.1, 0.81, 0.33),
            x=x,
        )
        box(
            "Trunk rail",
            side * 9.4,
            (a + d) / 2,
            11.15,
            0.28,
            d - a - 0.42,
            0.34,
            blued,
        )
        box(
            "Inspection slot",
            side * 9.28,
            (a + d) / 2 + 0.75,
            13.49,
            0.15,
            2.54,
            0.74,
            dark,
        )
        for k in (-0.58, 0, 0.58):
            box(
                "Status",
                side * 9.37,
                (a + d) / 2 + 0.75 + k,
                13.49,
                0.08,
                0.41,
                0.26,
                amber,
                0.027,
            )
    for i in range(5):
        box(
            "Intake louver",
            side * 9.45,
            104.68 + i * 0.65,
            12.24,
            0.19,
            0.37,
            0.91,
            edge,
            0.04,
        )
    deck(
        "Mast buttress",
        white,
        (11.85, 130, 142.55, 1.93, 0.6),
        (16.82, 130.62, 141.2, 1.69, 0.62),
        x=side * 7.72,
    )
    box("Buttress socket", side * 9.55, 135.85, 14.65, 0.28, 4.63, 1.08, dark, 0.12)
    box("Buttress spine", side * 9.72, 135.85, 14.65, 0.22, 3.91, 0.54, edge, 0.08)
    for j in (-1, 1):
        box(
            "Buttress keeper",
            side * 9.81,
            135.85 + j * 1.44,
            14.65,
            0.24,
            0.3,
            0.67,
            steel,
        )


# Recess individual panes into dark bands on flat and chamfered faces.
def gallery(name, a, d, w, k, z, upper):
    deck(
        name + " sill",
        blued,
        (z - 0.4, a - 0.14, d + 0.14, w + 0.14, k),
        (z + 0.06, a - 0.14, d + 0.14, w + 0.14, k),
    )
    low = ring(z, a, d, w, k)
    high = ring(z + 1.55, a - 0.25, d + 0.25, w + 0.25, k)
    loft(name + " frames", [low, high], dark)
    for i in range(8):
        j = (i + 1) % 8
        normal = (low[j] - low[i]).cross(Vector((0, 0, 1))).normalized()
        if (low[i] - p(0, (a + d) / 2, z)).dot(normal) < 0:
            normal.negate()
        length = (low[j] - low[i]).length
        count = (
            (3 if upper else 5)
            if i in (0, 4)
            else (5 if upper else 8) if i in (2, 6) else 1
        )

        def pane(t, height, offset):
            return (
                low[i].lerp(low[j], t).lerp(high[i].lerp(high[j], t), height)
                + normal * offset
            )

        for m in range(count):
            left = (m + 0.06) / count
            right = (m + 0.94) / count
            if i in (2, 6) and (m if i == 2 else count - 1 - m) >= count - 2:
                col = steel
            else:
                col = amber
            for label, c, inset, base, top, a0, a1 in [
                ("Gasket", black, 0, 0.105, 0.92, -0.04, 0.095),
                ("Pane", col, 0.12 / length, 0.22, 0.81, 0.07, 0.132),
            ]:
                loft(
                    name + " " + label,
                    [
                        [
                            pane(t, h, r)
                            for t, h in [
                                (left + inset, base),
                                (right - inset, base),
                                (right - inset, top),
                                (left + inset, top),
                            ]
                        ]
                        for r in (a0, a1)
                    ],
                    c,
                    0.038,
                )
            if col == amber and length / count > 2.4:
                for split in ([0.5] if upper else [0.34, 0.66]):
                    center = left + (right - left) * split
                    loft(
                        name + " divider",
                        [
                            [
                                pane(t, h, r)
                                for t, h in [
                                    (center - 0.047 / length, 0.18),
                                    (center + 0.047 / length, 0.18),
                                    (center + 0.047 / length, 0.86),
                                    (center - 0.047 / length, 0.86),
                                ]
                            ]
                            for r in (0.06, 0.158)
                        ],
                        steel,
                        0.014,
                    )
    deck(
        name + " shadow",
        black,
        (z + 1.48, a - 0.69, d + 0.58, w + 0.68, k + 0.22),
        (z + 1.76, a - 0.72, d + 0.65, w + 0.73, k + 0.22),
    )
    deck(
        name + " visor",
        white,
        (z + 1.7, a - 0.96, d + 0.92, w + 1, k + 0.42),
        (z + 2.04, a - 1, d + 0.94, w + 1, k + 0.42),
        (z + 3.02, a + 0.03, d + 0.1, w + 0.29, k + 0.21),
    )
    for side in [-1, 1]:
        for pos in (a + k + 1.25, (a + d) / 2, d - k - 1.25):
            box(
                "Visor clasp",
                side * (w + 0.14),
                pos,
                z + 3.01,
                0.44,
                0.74,
                0.115,
                edge,
                0.04,
            )


deck(
    "Lower bridge",
    dark,
    (15.86, 99.9, 134, 8.24, 2.5),
    (19.1, 100.64, 132.8, 7.58, 2.29),
)
# The lower gallery clears B's roof in the head-on projection.
deck(
    "Bridge stringer",
    steel,
    (17.64, 100.06, 133.82, 8.04, 2.38),
    (18.31, 100.26, 133.56, 7.98, 2.34),
)
gallery("Lower", 100.8, 131.65, 7.71, 2.42, 19.08, False)
deck(
    "Upper bridge",
    steel,
    (22.03, 111.8, 132, 5.69, 1.83),
    (22.77, 112.4, 131.4, 5.14, 1.54),
)
gallery("Upper", 112.6, 130.85, 5.04, 1.66, 22.76, True)
deck(
    "Crown panel",
    edge,
    (25.75, 115.5, 129.92, 3.8, 1.3),
    (25.95, 115.86, 129.65, 3.65, 1.29),
)
deck("Crown lid", white, (25.92, 116, 129.5, 3.47, 1.1), (26.06, 116.2, 129.28, 3.4, 1))
for side in (-1, 1):
    box("Deck hatch rim", side * 4.37, 106.5, 22.12, 2.32, 4.39, 0.17, blued, 0.08)
    box("Deck hatch", side * 4.37, 106.5, 22.23, 2.01, 4.09, 0.15, white)
    for d in (105.3, 107.7):
        box("Hinge", side * 5.32, d, 22.35, 0.37, 0.57, 0.23, steel)
    deck(
        "Aft return",
        white,
        (22.50, 125.95, 129.93, 0.46, 0.23),
        (24.65, 127.36, 131.23, 0.56, 0.24),
        x=side * 5.24,
    )
    box("Service plate", side * 8.08, 120.6, 16.96, 0.78, 4.23, 1.18, steel)
    box("Service catch", side * 8.49, 120.6, 16.98, 0.09, 1.42, 0.28, edge, 0.03)
    for d in (105, 111.8, 115.4, 125.78):
        box("Frame", side * 8.18, d, 16.98, 0.3, 0.33, 1.65, steel, 0.055)
    for j in range(4):
        box(
            "Coolant grille",
            side * 6.3,
            134.12 + j * 0.74,
            19.05,
            0.18,
            0.39,
            1.69,
            dark,
            0.055,
        )
    box("Relay rim", side * 3.7, 140.35, 19.29, 3.4, 0.32, 1.67, dark)
    box("Relay cover", side * 3.7, 140.57, 19.29, 3.04, 0.22, 1.36, steel)
    for j in (-1, 0, 1):
        box(
            "Relay status",
            side * 3.7 + j * 0.68,
            140.71,
            19.3,
            0.48,
            0.11,
            0.21,
            amber,
            0.03,
        )
    box("Mast well", side * 3.7, 135.56, 18.33, 5.13, 9.55, 5.12, steel, 0.61)
    box("Mast plinth", side * 3.7, 135.7, 20.85, 4.67, 7.89, 1.1, dark, 0.35)
    box("Bearing block", side * 3.7, 134.25, 21.34, 3.65, 4.75, 2.61, steel, 0.52)
    a = p(side * 3.7, 133, 20)
    end = p(side * 3.7, 154, 43)
    shaft(
        "Pivot",
        p(side * 3.7 - 2.1, 134.6, 21.35),
        p(side * 3.7 + 2.1, 134.6, 21.35),
        [(0, 0.84, edge), (0.06, 1.07, blued), (0.94, 1.07, edge), (1, 0.84, edge)],
    )
    shaft(
        "Sensor mast",
        a,
        end,
        [
            (0.064, 1.39, dark),
            (0.127, 1.39, edge),
            (0.143, 1.38, steel),
            (0.15, 1.12, steel),
            (0.215, 1.04, blued),
            (0.222, 1.15, edge),
            (0.237, 1.15, dark),
            (0.245, 0.94, steel),
            (0.318, 0.87, edge),
            (0.33, 0.91, dark),
            (0.342, 0.66, blued),
            (0.359, 0.54, steel),
            (0.944, 0.302, dark),
            (0.95, 0.35, edge),
        ],
    )
    lantern(end, (end - a).normalized())

deck(
    "Signal hatch",
    steel,
    (22.07, 103, 106.5, 1.62, 0.52),
    (22.34, 103.42, 106.29, 1.43, 0.43),
)
box("Hatch recess", 0, 104.8, 22.35, 1.84, 1.51, 0.11, dark)
for j in (-1, 0, 1):
    box("Hatch vane", 0, 104.8 + j * 0.41, 22.45, 1.45, 0.17, 0.13, edge, 0.025)
box("Comms base", 0, 124, 26.31, 3.23, 4.43, 0.83, dark, 0.23)
box("Comms module", 0, 124, 26.94, 2.34, 2.3, 0.92, steel, 0.17)
for i in range(5):
    box("Radiator", 0, 122.17 + i * 0.17, 26.75, 1.42, 0.095, 0.16, edge, 0.025)
shaft(
    "Whip",
    p(0, 124, 27.16),
    p(0, 124, 33),
    [(0, 0.83, edge), (0.1, 0.77, dark), (0.14, 0.4, steel), (1, 0.105, steel)],
)
box("Aft trunk", 0, 140.1, 15.11, 8.2, 5.34, 6.13, steel, 0.62)
box("Heat exchanger", 0, 142.71, 15.19, 6.9, 0.52, 4.8, dark, 0.24)
for side in [-1, 1]:
    for i in range(5):
        box(
            "Exhaust vane", side * 1.56, 143.06, 15.27 + i * 0.46, 2.72, 0.4, 0.22, edge
        )
    box("Aft marker", side * 1.25, 143.05, 13.92, 1.91, 0.19, 0.37, amber)
for title, target, offset, scale in [
    ("Beacon detail", p(3.7, 153.64, 42.61), (12, 2, 8), 4.6),
    ("Bridge", p(0, 118, 21.8), (-63, 53, 25), 62),
    ("Command tower", p(0, 122, 25.3), (-62, 42, 19), 86),
    ("Sensor masts", p(0, 137, 25), (39, -62, 23), 64),
]:
    cam = s.objects["PD Fore"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = title
    s.objects["PD Fore"].users_collection[0].objects.link(cam)
    cam.location = target + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
s.camera = s.objects["Command tower"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
