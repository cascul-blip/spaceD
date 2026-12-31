"""Verify that only Turret B received the finish. Render the saved materials."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
factory = Path(bpy.data.filepath).name == "akizuki_turret_b_factory.blend"
assert factory or Path(bpy.data.filepath).resolve() == root / "akizuki_turret_b.blend"
prefix = "factory-" if factory else "paint-"
s = bpy.context.scene
targets = [o for o in s.objects if o.name.startswith("Geometry | B ")]
assert len(targets) == 5
assert sum(len(o.data.loop_triangles) for o in targets) == 13916
material = targets[0].data.materials[0]
assert all(list(o.data.materials) == [material] for o in targets)
assert all(
    material.name not in o.data.materials
    for o in s.objects
    if o.type == "MESH" and o not in targets
)
images = [n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE"]
assert len(images) == 4 and all(i.packed_file for i in images)
assert sorted(i.size[0] for i in images) == [2048] * 3 + [8192]


def snapshot(scene):
    data = {}
    for o in scene.objects:
        if o.type != "MESH":
            continue
        m = o.data
        assert m.uv_layers.active.name == "Akizuki"
        data[o.name] = (
            [v.co[:] for v in m.vertices],
            [tuple(p.vertices) for p in m.polygons],
            [p.uv[:] for p in m.uv_layers["Akizuki"].data],
            (
                None
                if o.name.startswith("Geometry | B ")
                else [
                    (p.material_index, m.materials[p.material_index].name)
                    for p in m.polygons
                ]
            ),
        )
    return data


current = snapshot(s)
tri = []
for o in targets:
    uv = np.asarray([v.uv[:] for v in o.data.uv_layers["B Finish"].data])
    tri.extend(uv[list(t.loops)] for t in o.data.loop_triangles)
np.save("/tmp/turret_b_uv.npy", tri)


def render(label, w, h, samples):
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.cycles.samples = samples
    s.render.filepath = str(
        root.parent / "docs/models/akizuki" / (prefix + label + ".png")
    )
    bpy.ops.render.render(write_still=True)


if "recoil-only" not in sys.argv:
    s.camera = s.objects["Turret B"]
    render("turret-b", 1500, 1000, 36)
    s.camera = s.objects["Dorsal pair"]
    render("pair", 1500, 820, 18)
s.camera = s.objects["Turret B"]
s.frame_set(44)
aim = Vector((-2, 9, 17.6))
s.camera.location = aim + Vector((50, 25, 26))
s.camera.rotation_euler = (aim - s.camera.location).to_track_quat("-Z", "Y").to_euler()
s.camera.data.ortho_scale = 37
render("recoil", 1200, 800, 20)
bpy.ops.wm.open_mainfile(filepath=str(root / "akizuki_uv.blend"))
assert current == snapshot(bpy.context.scene)
print("All vertices, polygons, UV0 and other material assignments match.")
