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
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel:
        bmesh.ops.bevel(
            bm, geom=list(bm.edges), offset=bevel, segments=1, clamp_overlap=True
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
    return prism(mat, (x, y, z), 2, h, [(-a, -c), (a, -c), (a, c), (-a, c)], b, name)


def pin(mat, x, y, z, r, length, axis=0, n=12):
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


hull = link = joint("Hotaru", (0, 0, 0))
box(navy, 0, -6, -0.7, 24, 33, 9, 1.5, "Keel")
for i in range(5):
    box(steel, 0, -13 - i * 1.52, 4, 11, 0.78, 0.63, 0.16)
box(steel, 0, -10, -4.65, 19, 28, 2.5, 0.7)
box(navy, 0, -22, 0, 17, 8, 8, 1)
box(ivory, 0, -21, 3.3, 14, 7, 3, 0.65)
for i in range(-3, 4):
    box(rubber, i * 1.45, -21, 4.8, 1, 4, 0.16)
    box(navy, i * 1.45, 6, 1.1, 1.34, 11, 8, 0.18, "Cassette rib")
    box(steel, i * 1.45, 11.54, 3.45, 0.88, 0.14, 0.36)
    box(navy, i * 1.45, 12.3, -4.8, 0.44, 6.7, 0.52, 0.12)
box(rubber, 0, 10.98, -1.5, 10.6, 0.38, 6)
box(steel, 0, 13.5, -5.24, 11, 7.3, 0.65, 0.16, "Ore scoop")
box(navy, 0, 17.04, -5.19, 10.8, 0.4, 0.83)
for i in range(-5, 6):
    box(yellow, i * 0.93, 17.27, -5.2, 0.45, 0.08, 0.88).rotation_euler.y = 0.55
box(rubber, 0, 5.4, 5.12, 11, 8.4, 0.28)
for i in range(-4, 5):
    box(steel, i * 1.1, 5, 5.26, 0.22, 7, 0.1)

# Raised, offset pilot house with sloped windshield and mullions.
box(steel, -4, -5, 5.05, 9, 10, 3, 0.65)
box(ivory, -4, -5, 6.28, 9.5, 10.3, 1.4, 0.32)
cab = [(-4.4, 0), (5, 0), (3, 3.8), (-4.4, 3.8)]
prism(glass, (-4, -5, 6.75), 0, 8.55, cab, 0.26, "Amber cab")
box(ivory, -4, -5.75, 10.59, 9.3, 8.35, 1.02, 0.38)
box(navy, -4, -6, 11.13, 5.3, 4, 0.36, 0.14)
for x in (-8.24, -5.5, -2.5, 0.24):
    box(navy, x, -1, 8.65, 0.24, 0.37, 4.45).rotation_euler.x = 0.484
for x in (-8.28, 0.28):
    for y in (-4, -7.8):
        box(navy, x, y, 8.49, 0.34, 0.34, 3.78)
    box(ivory, x, -8.5, 8.45, 0.52, 2, 3.86, 0.13)
for x, h in [(-7, 3.3), (-6, 2), (-5.5, 2.5)]:
    pin(steel, x, -8, 11 + h / 2, 0.085, h, 2, 8)
pin(lamp, -7, -8, 14.3, 0.14, 0.32, 2)
box(steel, 3.6, -6, 4.3, 5, 8, 2, 0.4)
for i in range(6):
    box(navy, 3.6, -8.7 + i, 5.3, 4, 0.65, 0.36)
for s, side in [(-1, "Port"), (1, "Starboard")]:
    link = hull
    x = s * 10.6
    prism(
        steel,
        (s * 5.42, 11, 0),
        0,
        0.57,
        [(-2, -5.55), (6.2, -5.55), (6.2, -4.3), (0.5, 1), (-2, 1)],
        0.12,
    )
    box(lamp, s * 3.65, 11.72, 1.15, 1.55, 0.3, 0.23)
    box(steel, x, 2, 0, 9.4, 18, 10.6, 1.35)
    for y, d in [(2.87, 10.24), (-4.38, 4)]:
        box(ivory, x, y, 0.72, 9.85, d, 11.64, 1.3, "Shoulder")
    prism(
        ivory,
        (x, 8, 0),
        0,
        9.42,
        [(-2, 1), (4.6, 1.8), (4.6, 3.1), (-1.0, 6.5), (-2, 6.5)],
        0.42,
    )
    for dx in (-0.53, 0.53):
        box(red, x + dx, 9.8, 4.87, 0.64, 5.75, 0.095).rotation_euler.x = -0.546
    for dx in (-2.94, 2.94):
        box(steel, x + dx, 5.6, 6.55, 0.62, 1.8, 0.12)
        for y in (5, 5.6, 6.2):
            box(rubber, x + dx, y, 6.63, 0.4, 0.24, 0.08)
    box(sand, x, 1.4, 6.56, 5.8, 4.2, 0.1)
    box(ivory, x, 1.4, 6.63, 5.54, 3.94, 0.12)
    box(steel, x, -0.08, 6.72, 1.52, 0.31, 0.12)
    box(navy, x, 9.7, -0.6, 8.35, 3, 6.5, 0.65)
    box(sand, x, 10, -4, 8.4, 3.6, 2.7, 0.43)
    for dx in (-2.8, 2.8):
        box(lamp, x + dx, 11.87, -4, 1, 0.16, 0.43)
    for y in (-3.8, 4):
        box(navy, s * 15.48, y, -2.38, 0.24, 4.8, 2.6, 0.1)
        for k in range(4):
            box(steel, s * 15.64, y - 1.45 + k, -2.45, 0.13, 0.43, 1.54)
    badges(s * 15.55, 6.1, 2.1)
    for i in (-1, 0, 1):
        star = []
        for k in range(10):
            r = (0.72 if i == 0 else 0.54) * (1 if k % 2 == 0 else 0.43)
            star.append((r * sin(k * pi / 5), r * cos(k * pi / 5)))
        prism(yellow, (s * 15.55, 0.75 + i * 1.74, 3.5 - 0.45 * abs(i)), 0, 0.09, star)
    # Aft equipment pallets, hand rails and twin rectangular ion drives.
    box(navy, x, -14, 0, 8.6, 16, 9, 0.85)
    for j in range(3):
        y = -9.25 - 4.9 * j
        box(ivory, x, y, -0.38, 9.45, 4.72, 7.82, 0.55, "Cargo pallet")
        box(steel, x, y, 4.4, 6.3, 4.4, 2.16, 0.38)
        box(navy, x, y, 5.46, 4.78, 3.2, 0.46, 0.15)
        box(navy, s * 15.34, y, 0, 0.15, 2.25, 1.62)
        box(lamp, s * 15.45, y, 0.15, 0.13, 0.88, 0.23)
        box(steel, x, y, -4.6, 7, 3.75, 1.3, 0.19)
    for y in (-7, -11.75, -16.65, -21):
        pin(yellow, s * 14, y, 4.69, 0.095, 2.6, 2, 6)
    pin(yellow, s * 14, -14, 6, 0.11, 14, 1, 8)
    for k in range(4):
        box(steel, x, -25.9 + k * 0.84, 4.74, 3.65, 0.44, 0.23)
    pin(steel, x, -7.6, 6, 0.49, 0.72, 2)
    pin(lamp, x, -7.6, 6.55, 0.37, 0.56, 2)
    for y in (-9.25, -14.15, -19.05):
        box(steel, s * 15.35, y, -2.22, 0.12, 3.5, 0.48)
        for k in (-1, 1):
            box(sand, s * 15.35, y + k * 1.65, 1, 0.13, 0.21, 3.1)
    box(navy, x, -26, 0, 8.3, 11.4, 8.5, 1)
    box(ivory, x, -25, 0.48, 8.85, 5.9, 8.47, 1.14)
    for y in (-22.3, -28.3, -30.3):
        box(steel, x, y, 0, 8.57, 0.64, 8.75, 0.27)
    box(rubber, x, -31.72, 0, 7.5, 1.56, 7.6, 0.64)
    for i in range(-2, 3):
        box(blue, x, -32.49, i * 1.16, 5.43, 0.02, 0.9)
    joint("Engine_" + side, (x, -32.55, 0), hull)
    for y in (-24, 1):
        pin(steel, x, y, -5.26, 1.22, 1.6, 2)
        pin(rubber, x, y, -6.1, 0.94, 0.14, 2)
        pin(blue, x, y, -6.2, 0.55, 0.11, 2)
    link = door = joint("Hatch_" + side, (s * 4.7, 5.4, 5.34), hull)
    box(navy, -s * 2.35, 0, 0.23, 4.66, 8, 0.57, 0.16, "Hatch")
    for i in range(-2, 3):
        box(steel, -s * 2.35, i * 1.53, 0.52, 4.2, 0.22, 0.22)
    pin(steel, 0, 0, 0, 0.34, 8, 1)

    # Each link is modelled about its real pin in local coordinates.
    upper = joint("Shoulder_" + side, (x, 10, 0.1), hull)
    lower = joint("Elbow_" + side, (0, 8, 0), upper)
    wrist = joint("Wrist_" + side, (0, 8, 0), lower)
    for link, w in [(upper, 5.75), (lower, 4.35)]:
        box(navy, 0, 4, 0, w - 0.8, 8, 3.25, 0.72)
        box(ivory, 0, 4, 0.68, w, 5.94, 3.69, 0.61, "Boom armor")
        pin(steel, 0, 0, 0, 2, w + 0.7)
        pin(rubber, 0, 0, 0, 1.62, w + 1)
        pin(steel, 0, 0, 0, 1.27, w + 1.3)
        pin(sand, 0, 0, 0, 0.74, w + 1.44)
        for sign in (-1, 1):
            pin(steel, sign * (w / 2 - 0.22), 4, -1.29, 0.34, 7, 1, 8)
            pin(rubber, sign * (w / 2 - 0.22), 2.1, -1.29, 0.52, 3.82, 1, 8)
        badges(s * w / 2, 4.45, 0.76)
        box(red, 0, 4, 2.55, 0.46, 3.43, 0.08).rotation_euler.z = -0.39
        for i in (-1, 1):
            pin(steel, i * 0.58, 1.5, 2.01, 0.25, 3.7, 1, 8)
    link = wrist
    box(navy, 0, 1.76, 0, 3.7, 4.9, 3.45, 0.65)
    box(ivory, 0, 1.8, 0.4, 4, 3.82, 2.81, 0.44)
    pin(rubber, 0, 0, 0, 1.69, 4.8)
    pin(steel, 0, 0, 0, 1.15, 5.08)
    pin(sand, 0, 0, 0, 0.76, 5.21)
    pin(steel, 0, 3.9, 0, 0.99, 1.65, 1)
    pin(rubber, 0, 4.76, 0, 0.78, 0.3, 1)
    pin(lamp, 0, 4.96, 0, 0.49, 0.17, 1)
    jaws = []
    for sign in (-1, 1):
        link = joint(
            ("Upper_" if sign > 0 else "Lower_") + side, (0, 2.9, sign * 1.35), wrist
        )
        jaws.append(link)
        profile = [
            (0, -0.46),
            (2.18, -0.46),
            (3.18, -1.14),
            (3.6, -0.9),
            (2.79, 0.54),
            (0, 0.84),
        ]
        prism(
            yellow,
            (0, 0, 0),
            0,
            3.56,
            [(a, b * sign) for a, b in profile],
            0.14,
            "Claw",
        )
        pin(steel, 0, 0, 0, 0.59, 3.88)
        for dx in (-0.9, 0.9):
            box(navy, dx, 1.25, sign * 0.71, 0.32, 2.38, 0.18).rotation_euler.x = (
                -sign * 0.11
            )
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
                (f, (sign * radians(a), 0, 0))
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
    animate(
        door,
        "rotation_euler",
        [
            (f, (0, s * radians(a), 0))
            for f, a in [(1, 0), (94, 0), (106, 83), (117, 83), (128, 0), (129, 0)]
        ],
    )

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

for level, ratio in enumerate([1, 0.46, 0.36, 0.37]):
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
