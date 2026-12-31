"""Run on the reopened Akizuki blend. Optional -- render writes review views."""

from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector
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
# Conservative bound across the complete width ahead of the turret.
ahead = [z for x, y, z in points if y > 32]
barrel = [z for n, (vs, _) in faces.items() if n.startswith("C tube") for x, y, z in vs]
gap = min(ahead) - max(barrel)
print("C forward vertical clearance", gap)
assert gap > 2
for name in ("A", "B", "C"):
    for degrees in (-90, 0, 90):
        yaw = sc.objects[name + " traverse"]
        yaw.rotation_euler.z = degrees * 3.14159265 / 180
        bpy.context.view_layer.update()
        rays = 0
        for obj in sc.objects[name + " elevation"].children:
            direction = yaw.matrix_world.to_3x3() @ Vector((0, 1, 0))
            if not obj.name.startswith(name + " tube") or obj.dimensions.y < 8:
                continue
            rays += 1
            origin = obj.matrix_world.translation + direction * 6.1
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
