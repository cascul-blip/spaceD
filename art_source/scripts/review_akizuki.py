"""Run on the reopened Akizuki blend. Optional -- render writes review views."""

from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

sc = bpy.context.scene
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"
deps = bpy.context.evaluated_depsgraph_get()
faces = {}
for o in sc.objects:
    if o.type != "MESH":
        continue
    ev = o.evaluated_get(deps)
    mesh = ev.to_mesh()
    faces[o.name] = (
        [tuple(ev.matrix_world @ v.co) for v in mesh.vertices],
        [list(p.vertices) for p in mesh.polygons],
    )
    ev.to_mesh_clear()
points = [p for v, f in faces.values() for p in v]
bounds = [(min(v), max(v)) for v in zip(*points)]
print("XYZ bounds", bounds)
assert all(abs(b - a - target) < 0.05 for (a, b), target in zip(bounds, [35.22, 180]))
for name, ends in [("Port", (25, 1747)), ("Plan", (32, 1740))]:
    cam = sc.objects[name]
    assert cam.data.background_images[0].image.packed_file
    for y, px in zip((90, -90), ends):
        assert abs(world_to_camera_view(sc, cam, Vector((0, y, 0))).x * 1774 - px) < 0.1


def profile(v):
    return sorted((round(y, 4), round(z, 4)) for x, y, z in v)


assert profile(faces["Bow barrel"][0]) == profile(faces["Bow barrel.001"][0])
# Check the evaluated light tubes against all structures except their sockets.

trees = {n: BVHTree.FromPolygons(v, f) for n, (v, f) in faces.items()}
light_count = 0
for n, tree in trees.items():
    if not n.startswith("Light barrel"):
        continue
    light_count += 1
    contacts = [
        other for other, shape in trees.items() if other != n and tree.overlap(shape)
    ]
    assert len(contacts) == 1 and contacts[0].startswith("Light mantlet"), (n, contacts)
    tube = sc.objects[n]
    # shaft() stores two rings of vertices, ordered from breech to muzzle.
    verts = tube.data.vertices
    start, origin = [
        tube.matrix_world @ (sum((v.co for v in ring), Vector()) / len(ring))
        for ring in (verts[:32], verts[32:])
    ]
    direction = (origin - start).normalized()
    lateral = direction.cross(Vector((0, 0, 1)))
    for offset in (Vector(), lateral, -lateral, Vector((0, 0, 1)), Vector((0, 0, -1))):
        hit = sc.ray_cast(
            deps, origin + direction * 0.01 + offset * 0.47, direction, distance=180
        )
        assert not hit[0], (n, hit[4])
if "AC Port Fore socket" in sc.objects:
    assert light_count == 0
    tips = [o for o in sc.objects if o.name.startswith("AC ") and " muzzle " in o.name]
    assert len(tips) == 8
    for tip in tips:
        for x, z in [(0, 0), (0.47, 0), (-0.47, 0), (0, 0.47), (0, -0.47)]:
            origin = tip.matrix_world @ Vector((x, 0.01, z))
            direction = tip.matrix_world.to_3x3() @ Vector((0, 1, 0))
            hit = sc.ray_cast(deps, origin, direction, distance=180)
            assert not hit[0], (tip.name, hit[4])
else:
    assert light_count == 8

# Compare the bottom of B's muzzle rims with the whole roof of A.
if "A socket" in sc.objects:
    roof = max(
        z
        for o in sc.objects["A traverse"].children
        if o.type == "MESH"
        for x, y, z in faces[o.name][0]
    )
else:
    roof = max(z for x, y, z in faces["Gunhouse"][0])
rim = min(
    z
    for n, (vs, _) in faces.items()
    if n.startswith("B tube")
    or (n.startswith("Barrel collar") and "B socket" in sc.objects)
    for x, y, z in vs
    if y > 23
)
print("B forward vertical clearance", rim - roof)
assert rim - roof > 2.0
# Sample the underside of the white prow separately from the ship silhouette.
# A full-width sight line across the opening catches structure between the guns.
for station in range(1, 30):
    y = 90 - station
    pos, *_ = trees["Beak"].ray_cast(Vector((0, y, -10)), Vector((0, 0, 1)))
    assert pos is not None and abs(pos.z + 5.6) < 0.02, (station, pos)
    for z in (-7.5, -9, -10.6):
        ray = sc.ray_cast(deps, Vector((-20, y, z)), Vector((1, 0, 0)), distance=40)
        assert not ray[0], (station, z, ray[4])
# Conservative bound across the complete width ahead of the turret.
if "C socket" in sc.objects:
    socket = sc.objects["C socket"].matrix_world.translation
    assert (socket - Vector((0, 11, -20))).length < 0.001
    assert abs(min(z for x, y, z in faces["Ventral socket"][0]) - socket.z) < 0.001
    for side, x in [("Port", -1.75), ("Starboard", 1.75)]:
        tip = sc.objects["C muzzle " + side].matrix_world.translation
        assert (tip - Vector((x, 31.4, -23.9))).length < 0.001
ahead = [z for x, y, z in points if y > 32]
barrel = [
    z
    for n, (vs, _) in faces.items()
    if n.startswith(("C tube", "C Barrel collar"))
    for x, y, z in vs
]
gap = min(ahead) - max(barrel)
print("C forward vertical clearance", gap)
assert gap > 2
for name in ("A", "B", "C"):
    for degrees in (-90, 0, 90):
        yaw = sc.objects[name + " traverse"]
        yaw.rotation_euler.z = degrees * 3.14159265 / 180
        bpy.context.view_layer.update()
        rays = 0
        for obj in sc.objects[name + " elevation"].children_recursive:
            direction = yaw.matrix_world.to_3x3() @ Vector((0, 1, 0))
            if name + " socket" in sc.objects:
                if not obj.name.startswith(name + " muzzle"):
                    continue
                origin = obj.matrix_world.translation + direction * 0.01
            elif obj.name.startswith(name + " tube") and obj.dimensions.y > 8:
                origin = obj.matrix_world.translation + direction * 6.1
            else:
                continue
            rays += 1
            assert not sc.ray_cast(deps, origin, direction, distance=180)[0], (
                name,
                degrees,
            )
        assert rays == 2
    yaw.rotation_euler.z = 0
    bpy.context.view_layer.update()
if "--" in sys.argv:
    options = sys.argv[sys.argv.index("--") + 1 :]
    if "project" in options:
        Path("akizuki-mesh.json").write_text(json.dumps(faces))
    if "render" in options:
        for name in (
            "Port",
            "Overview",
            "Plan",
            "Ventral",
            "Starboard",
            "Drives",
            "Bow",
            "Stern",
        ):
            sc.camera = sc.objects[name]
            sc.render.resolution_y = 887 if name not in ("Bow", "Stern") else 1440
            sc.render.resolution_x = 1774 if sc.render.resolution_y == 887 else 960
            sc.render.filepath = str(doc / ("blockout-" + name.lower() + ".png"))
            bpy.ops.render.render(write_still=True)
    if "thumbnail" in options or "render" in options:
        sc.camera = sc.objects["Overview"]
        sc.render.resolution_x = 320
        sc.render.resolution_y = 160
        sc.render.image_settings.color_mode = "BW"
        sc.render.filepath = str(doc / "blockout-thumbnail.png")
        bpy.ops.render.render(write_still=True)
