"""Verify that only the selected mounts received the finish. Render the saved materials."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
factory = Path(bpy.data.filepath).name == "akizuki_turret_b_factory.blend"
battery = Path(bpy.data.filepath).name == "akizuki_battery_factory.blend"
assert (
    battery
    or factory
    or Path(bpy.data.filepath).resolve() == root / "akizuki_turret_b.blend"
)
prefix = "factory-" if factory else "paint-"
if battery:
    prefix = "battery-"
mounts = "ABC" if battery else "B"
names = tuple(f"Geometry | {letter} " for letter in mounts)
s = bpy.context.scene
targets = [o for o in s.objects if o.name.startswith(names)]
assert len(targets) == 5 * len(mounts)
assert sum(len(o.data.loop_triangles) for o in targets) == (41108 if battery else 13916)
material = targets[0].data.materials[0]
assert all(list(o.data.materials) == [material] for o in targets)
assert all(
    material.name not in o.data.materials
    for o in s.objects
    if o.type == "MESH" and o not in targets
)
images = [n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE"]
assert len(images) == 4 and all(i.packed_file for i in images)
assert sorted(i.size[0] for i in images) == [4096 if battery else 2048] * 3 + [8192]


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
                if o.name.startswith(names)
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
    uv = np.asarray(
        [
            v.uv[:]
            for v in o.data.uv_layers["Battery Finish" if battery else "B Finish"].data
        ]
    )
    tri.extend(uv[list(t.loops)] for t in o.data.loop_triangles)
np.save("/tmp/battery_uv.npy" if battery else "/tmp/turret_b_uv.npy", tri)


def render(label, w, h, samples):
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.cycles.samples = samples
    s.render.filepath = str(
        root.parent / "docs/models/akizuki" / (prefix + label + ".png")
    )
    bpy.ops.render.render(write_still=True)


if battery:
    s.frame_set(1)
    for camera, file in [("Turret A", "a"), ("Turret C", "c"), ("Dorsal pair", "pair")]:
        s.camera = s.objects[camera]
        render(file, 1320, 820 if file != "pair" else 720, 20)
    # Look across the opposite flank at each mount's first recoil peak.
    for letter, frame, axis, aim, offset in [
        ("A", 36, "Starboard", (2, 41, 11), (58, 14, 21)),
        ("C", 40, "Port", (-2, 17, -25), (58, 34, -23)),
    ]:
        s.frame_set(frame)
        assert abs(s.objects[f"{letter} recoil {axis}"].location.y + 1.27) < 1e-4
        s.camera = s.objects["Turret " + letter]
        s.camera.location = Vector(aim) + Vector(offset)
        s.camera.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
        s.camera.data.ortho_scale = 36
        render(letter.lower() + "-recoil", 1120, 680, 14)
else:
    if "recoil-only" not in sys.argv:
        s.camera = s.objects["Turret B"]
        render("turret-b", 1500, 1000, 36)
        s.camera = s.objects["Dorsal pair"]
        render("pair", 1500, 820, 18)
    s.camera = s.objects["Turret B"]
    s.frame_set(44)
    aim = Vector((-2, 9, 17.6))
    s.camera.location = aim + Vector((50, 25, 26))
    s.camera.rotation_euler = (
        (aim - s.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.camera.data.ortho_scale = 37
    render("recoil", 1200, 800, 20)
bpy.ops.wm.open_mainfile(filepath=str(root / "akizuki_uv.blend"))
assert current == snapshot(bpy.context.scene)
print("All vertices, polygons, UV0 and other material assignments match.")
