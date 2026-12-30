"""Build the Tsubame in Blender. All dimensions in metres, +Y forward, Z up."""

from pathlib import Path
from math import pi, sin, cos
import bpy
import bmesh

root = Path(__file__).resolve().parents[2]
out = root / "game/assets/tsubame"
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0


def material(name, rgb, metal=0.4, rough=0.36, light=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF").inputs
    p["Base Color"].default_value = m.diffuse_color
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = rough
    if light:
        p["Emission Color"].default_value = m.diffuse_color
        p["Emission Strength"].default_value = light
    return m


armor = material("Porcelain", (0.82, 0.76, 0.66), 0.23, 0.33)
tree = armor.node_tree
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(root / "art_source/armor.png"))
tex.image.pack()
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs[0])
navy = material("Indigo", (0.034, 0.052, 0.096))
iron = material("Titanium", (0.15, 0.18, 0.23), 0.78)
black = material("Carbon", (0.009, 0.013, 0.022))
glass = material("Amber visor", (0.43, 0.19, 0.028), 0.69, 0.145)
cyan = material("Drive", (0.012, 0.65, 1), 0.1, 0.25, 4)
lamp = material("Running lights", (1, 0.34, 0.025), 0.15, 0.25, 3)


def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    if mat == armor:
        uv = data.uv_layers.new()
        for loop in data.loops:
            x, y, z = data.vertices[loop.vertex_index].co
            # Keep the long tail blades inside the original paint sheet.
            if y < -6:
                y = -6 + (y + 6) / 2
            uv.data[loop.index].uv = (0.5 + x * 90 / 2048, 0.5 + y * 90 / 2048)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return obj


def loft(name, rings, mat, tip=None):
    n = len(rings[0])
    last = n * (len(rings) - 1)
    verts = sum(rings, [])
    faces = [tuple(range(n))]
    if tip is None:
        faces.append(tuple(range(last, last + n)))
    else:
        apex = len(verts)
        verts.append(tip)
        for i in range(n):
            faces.append((last + i, last + (i + 1) % n, apex))
    for i in range(last):
        j = i + 1 if (i + 1) % n else i + 1 - n
        faces.append((i, j, j + n, i + n))
    return mesh(name, verts, faces, mat)


def shell(name, mat, stations, side=1):
    # station: longitudinal position, inner/outer X, vertical center and half depth
    rings = []
    for y, a, b, z, h in stations:
        w = min(h * 0.58, (b - a) * 0.23)
        shape = [
            (a, z - h * 0.38),
            (a + w, z - h),
            (b - w, z - h),
            (b, z - h * 0.38),
            (b, z + h * 0.27),
            (b - w, z + h),
            (a + w, z + h),
            (a, z + h * 0.27),
        ]
        rings.append([(side * x, y, t) for x, t in shape])
    return loft(name, rings, mat)


def shaft(name, mat, x, z, profile, n=12):
    return loft(
        name,
        [
            [
                (x + r * cos(i * 2 * pi / n), y, z + r * sin(i * 2 * pi / n))
                for i in range(n)
            ]
            for y, r in profile
        ],
        mat,
    )


def socket(name, x, y, z):
    o = bpy.data.objects.new(name, None)
    o.location = (x, y, z)
    o.empty_display_type = "PLAIN_AXES"
    o.empty_display_size = 0.28
    scene.collection.objects.link(o)


shell(
    "Keel",
    navy,
    [
        (9, -0.16, 0.16, 0, 0.08),
        (6, -0.68, 0.68, 0, 0.36),
        (3, -1.6, 1.6, 0, 0.7),
        (0, -2.68, 2.68, -0.1, 0.94),
        (-3, -2.5, 2.5, -0.15, 0.76),
        (-4.6, -0.48, 0.48, -0.08, 0.33),
    ],
)
shell(
    "Lance",
    armor,
    [
        (11, -0.024, 0.024, -0.1, 0.02),
        (8, -0.62, 0.62, 0, 0.35),
        (7.2, -0.66, 0.66, 0, 0.43),
        (5.1, -0.7, 0.7, 0, 0.58),
        (3.6, -0.96, 0.96, 0, 0.66),
        (2, -0.98, 0.98, 0, 0.70),
    ],
)
shell(
    "Chin",
    armor,
    [
        (8.35, -0.44, 0.44, -0.09, 0.13),
        (7.2, -1.19, 1.19, -0.13, 0.18),
        (5.1, -1.66, 1.66, -0.15, 0.31),
        (3.3, -1.87, 1.87, -0.16, 0.38),
    ],
)
shell(
    "Crown",
    armor,
    [
        (2.5, -0.64, 0.64, 0.58, 0.23),
        (1, -1.15, 1.15, 0.65, 0.4),
        (-0.8, -1.35, 1.35, 0.58, 0.46),
        (-2.2, -0.7, 0.7, 0.53, 0.32),
        (-3.35, -0.24, 0.24, 0.4, 0.18),
    ],
)
shell(
    "Belly",
    armor,
    [
        (5, -0.55, 0.55, -0.33, 0.19),
        (0.5, -1.4, 1.4, -0.65, 0.46),
        (-2, -1, 1, -0.75, 0.42),
        (-4, -0.28, 0.28, -0.45, 0.2),
    ],
)
shaft(
    "Canopy gasket",
    black,
    0,
    0.48,
    [(6.8, 0.09), (5, 0.68), (3, 0.9), (1.7, 0.79), (0.98, 0.46)],
    16,
)
visor = shaft(
    "Canopy",
    glass,
    0,
    0.55,
    [
        (6.65, 0.08),
        (5.95, 0.43),
        (4.3, 0.83),
        (3.3, 0.94),
        (2.4, 0.91),
        (1.65, 0.69),
        (1.25, 0.26),
    ],
    24,
)
for v in visor.data.vertices:
    v.co.x *= 0.89
    v.co.z = 0.55 + (v.co.z - 0.55) * 1.35
for f in visor.data.polygons:
    f.use_smooth = True
# A narrow raised windscreen hoop and the aft cockpit bulkhead.
for y, rad in [(4.3, 0.83), (2.4, 0.91)]:
    hoop = shaft(
        "Canopy arch",
        navy,
        0,
        0.55,
        [(y + 0.04, rad + 0.018), (y - 0.04, rad + 0.018)],
        24,
    )
    for v in hoop.data.vertices:
        v.co.x *= 0.89
        v.co.z = 0.55 + (v.co.z - 0.55) * 1.35
for s, tag in [(-1, "Port"), (1, "Starboard")]:

    def panel(name, mat, stations):
        return shell(tag + " " + name, mat, stations, s)

    panel(
        "Wing core",
        navy,
        [
            (3.9, 1.4, 1.85, 0, 0.15),
            (1, 1.23, 3.18, -0.09, 0.45),
            (-2.65, 1.32, 4.91, -0.08, 0.28),
            (-6.8, 6.48, 6.79, 0, 0.07),
        ],
    )
    panel(
        "Delta",
        armor,
        [
            (4.82, 1.55, 1.65, 0.05, 0.08),
            (3.5, 1.38, 2.35, 0.1, 0.36),
            (1.2, 1.3, 3.5, 0.1, 0.52),
            (-2.6, 2, 5.16, 0.08, 0.37),
            (-4.4, 4.75, 5.9, 0.06, 0.21),
            (-7.45, 6.92, 7, 0, 0.035),
        ],
    )
    panel(
        "Shoulder",
        armor,
        [
            (2.9, 1, 1.5, 0.39, 0.26),
            (1.15, 0.94, 2.33, 0.38, 0.55),
            (-1.45, 1.55, 3.28, 0.3, 0.56),
            (-3.15, 2.46, 3.57, 0.27, 0.29),
        ],
    )
    panel(
        "Spar root",
        navy,
        [
            (0.4, 2.1, 3.06, 0, 0.42),
            (-2.3, 2.12, 3.49, -0.02, 0.69),
            (-4.6, 2.37, 3.54, -0.08, 0.64),
            (-7.35, 2.89, 3.15, 0.05, 0.16),
        ],
    )
    # A hollow arc wraps each drive. Narrow the arc aft of the nozzle
    # and lift its centerline to carry the same skin into the tail blade.
    blade_x = 2.52
    tip = (s * blade_x, -16, 0.52)
    rings = []
    for y, z, inner, outer, degrees in [
        (-1.6, -0.14, 1.17, 1.7, 54),
        (-3.4, -0.14, 1.22, 2.04, 68),
        (-5.2, -0.14, 1.18, 2.09, 66),
        (-6.3, -0.14, 1.13, 2.03, 51),
        (-7.6, 0, 1.28, 1.98, 23),
        (-10, 0.19, 1.12, 1.66, 14),
        (-13, 0.34, 1.08, 1.36, 7),
    ]:
        angles = [degrees * pi / 180 * (i / 3 - 1) for i in range(7)]
        ring = []
        for r, arc in [(outer, angles), (inner, reversed(angles))]:
            for a in arc:
                x = 1.46 + r * cos(a)
                if y <= -6.3:
                    # Keep the inside rail parallel to the keel in plan view.
                    # Only the outside edge moves inward, 10 cm per station metre.
                    low = inner * cos(angles[0])
                    fraction = (r * cos(a) - low) / (outer - low)
                    x = blade_x + fraction * (y - tip[1]) * 0.1
                height = z + (inner + (r - inner) * 0.46) * sin(a)
                ring.append((s * x, y, height))
        rings.append(ring)
    tail = loft(tag + " Swallowtail", rings, armor, tip)
    tail.data.materials.append(navy)
    # The inner surface of the drive guard is lined in indigo.
    first_strip = 1 + len(rings[0])  # root cap and tip triangles
    for face in tail.data.polygons:
        strip, edge = divmod(face.index - first_strip, len(rings[0]))
        if 0 <= strip < 5 and 7 <= edge < 13:
            face.material_index = 1
    panel(
        "Ventral fin",
        armor,
        [
            (-2.6, 2.65, 3, -0.38, 0.18),
            (-4.8, 2.89, 3.44, -0.73, 0.31),
            (-7.1, 3.25, 3.36, -1.64, 0.07),
        ],
    )
    panel(
        "Cheek",
        armor,
        [
            (7.16, 1.14, 1.22, 0.03, 0.06),
            (5.55, 1.17, 1.68, 0.18, 0.31),
            (4.9, 0.65, 1.83, 0.21, 0.39),
            (3.3, 0.87, 2.15, 0.13, 0.55),
            (1.3, 0.75, 2.19, 0.2, 0.64),
            (-1.15, 0.83, 1.73, 0.24, 0.43),
        ],
    )
    x = 1.46 * s

    def engine(name, mat, profile):
        return shaft(tag + " " + name, mat, x, -0.14, profile, 16)

    engine("Turbine", navy, [(0.1, 0.76), (-1.55, 1.16), (-4.35, 1.12), (-5.6, 0.94)])
    engine("Nozzle", iron, [(-4.8, 1.06), (-5.77, 1.01), (-5.94, 0.99), (-5.88, 0.84)])
    engine("Liner", black, [(-5.91, 0.845), (-5.97, 0.83)])
    engine("Emitter", cyan, [(-5.96, 0.71), (-6.02, 0.7)])
    engine("Hub", iron, [(-6.015, 0.49), (-6.16, 0.36)])
    engine("Core", cyan, [(-6.15, 0.325), (-6.19, 0.29)])
    for i in range(8):
        a = i * pi / 4
        shaft(
            tag + " heat exchanger",
            iron,
            x + 1.11 * cos(a),
            -0.14 + 1.11 * sin(a),
            [(-2.8, 0.046), (-4.34, 0.046)],
            5,
        )
    socket("Engine_" + tag, x, -6.21, -0.14)
    for y, r in [(-2.55, 1.17), (-4.35, 1.15), (-5.44, 1.055)]:
        engine(
            "Band",
            iron,
            [(y, r - 0.055), (y - 0.08, r), (y - 0.25, r), (y - 0.29, r - 0.05)],
        )
    for i in range(10):
        a = 2 * pi * i / 10
        shaft(
            tag + " nozzle rib",
            black,
            x + 1.01 * cos(a),
            -0.14 + 1.01 * sin(a),
            [(-5.46, 0.063), (-5.87, 0.048)],
            5,
        )
    panel(
        "Gun well",
        black,
        [
            (7.77, 0.56, 0.69, 0, 0.034),
            (7.15, 0.56, 1.17, 0, 0.085),
            (5.5, 0.57, 1.27, 0.06, 0.11),
            (4.8, 0.56, 1.22, 0.19, 0.2),
        ],
    )
    gun = s * 0.91
    shaft(
        tag + " cannon shroud",
        black,
        gun,
        0.235,
        [(4.4, 0.29), (5.4, 0.26)],
    )
    shaft(
        tag + " cannon",
        iron,
        gun,
        0.235,
        [(4.8, 0.24), (5.7, 0.235), (5.9, 0.16), (6.9, 0.142)],
    )
    shaft(tag + " bore", black, gun, 0.235, [(6.89, 0.105), (6.91, 0.105)])
    for y in [5.4, 5.68, 6.5]:
        shaft(
            tag + " barrel ring",
            navy,
            gun,
            0.235,
            [(y, 0.25 if y < 6 else 0.17), (y + 0.09, 0.25 if y < 6 else 0.17)],
        )
    socket("Gun_" + tag, gun, 6.93, 0.235)
    panel(
        "Missile bay",
        iron,
        [
            (2.4, 1.65, 2.04, -0.42, 0.09),
            (1.6, 1.58, 2.35, -0.56, 0.23),
            (-1.6, 1.77, 2.55, -0.68, 0.28),
            (-2.25, 1.98, 2.43, -0.59, 0.15),
        ],
    )
    socket("Missile_" + tag, s * 1.97, 1.7, -0.89)
    shaft(tag + " beacon", lamp, s * 3.53, 0.04, [(-4.1, 0.074), (-4.56, 0.074)], 8)
    for i in range(5):
        y = -0.58 - i * 0.185
        panel(
            "Louver",
            navy,
            [(y, 1.82, 2.55, 0.87, 0.045), (y - 0.095, 1.88, 2.59, 0.87, 0.035)],
        )


# Fit the extended profile to the 22 m fleet scale, preserving the nose datum.
def fit_length(co):
    co.y = 11 + (co.y - 11) * 22 / 27


for obj in scene.objects:
    if obj.type == "MESH":
        for vertex in obj.data.vertices:
            fit_length(vertex.co)
        obj.data.update()
    else:
        fit_length(obj.location)

# Check centerline clearance through the nose cutouts and past the guards.
depsgraph = bpy.context.evaluated_depsgraph_get()
for side in ("Port", "Starboard"):
    for part, direction in [("Gun", 1), ("Engine", -1)]:
        marker = scene.objects[f"{part}_{side}"]
        hit = scene.ray_cast(depsgraph, marker.location, (0, direction, 0))
        if hit[0]:
            raise ValueError(f"{marker.name} obstructed by {hit[4].name}")

source = root / "art_source/tsubame.blend"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.region_3d.view_distance = 32
bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True)
parts = [obj for obj in scene.objects if obj.type == "MESH"]


def include(name, level):
    if level == 3:
        return name.endswith(
            (
                "Delta",
                "Swallowtail",
                "Lance",
                "Chin",
                "Turbine",
                "Keel",
                "Canopy",
                "Emitter",
                "Spar root",
            )
        )
    if level == 2:
        return name.endswith(
            (
                "Delta",
                "Swallowtail",
                "Lance",
                "Chin",
                "Turbine",
                "Keel",
                "Canopy",
                "Emitter",
                "Spar root",
                "Ventral fin",
                "Belly",
                "Crown",
                "Shoulder",
                "Cheek",
                "Wing core",
                "Nozzle",
                "cannon",
            )
        )
    if level == 1:
        return not any(
            part in name
            for part in (
                "Louver",
                "nozzle rib",
                "heat exchanger",
                "barrel ring",
                "Canopy arch",
                "beacon",
            )
        )
    return True


for level, target in enumerate([6000, 2000, 500, 100]):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        if include(obj.name, level):
            copy = obj.copy()
            copy.data = obj.data.copy()
            scene.collection.objects.link(copy)
            copy.select_set(True)
            bpy.context.view_layer.objects.active = copy
    bpy.ops.object.join()
    ship = bpy.context.object
    ship.name = "Tsubame"
    if level:
        count = sum(len(p.vertices) - 2 for p in ship.data.polygons)
        mod = ship.modifiers.new("Simplify", "DECIMATE")
        mod.ratio = min(1, target / count)
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    # Collapse can leave duplicate faces on tiny fittings. Clean before export.
    ship.data.validate()
    ship.data.update()
    assert not ship.data.validate()
    print("BUDGET", level, sum(len(p.vertices) - 2 for p in ship.data.polygons))
    for obj in scene.objects:
        if obj.type == "EMPTY":
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"fighter_{level}.glb"),
        use_selection=True,
        export_format="GLB",
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )
    bpy.data.objects.remove(ship, do_unlink=True)
