"""Compare the saved geometry copy and master controls, then optionally render."""

from pathlib import Path
import bpy
import sys
import bmesh

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
assert Path(bpy.data.filepath).resolve() in (
    root / "akizuki_game.blend",
    root / "akizuki_uv.blend",
    root / "akizuki_turret_b.blend",
    root / "akizuki_turret_b_factory.blend",
    root / "akizuki_battery_factory.blend",
    root / "akizuki_heavy_factory.blend",
    root / "akizuki_autocannon_factory.blend",
    root / "akizuki_pd_factory.blend",
)
scene.frame_set(1)
meshes = [o for o in scene.objects if o.type == "MESH"]
assert len({o.parent for o in meshes}) == len(meshes)
points = []
for o in meshes:
    assert o.matrix_world.determinant() > 0
    bm = bmesh.new()
    bm.from_mesh(o.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name
    assert bm.calc_volume(signed=True) > 0
    bm.free()
    points.extend(o.matrix_world @ v.co for v in o.data.vertices)
size = [max(a) - min(a) for a in zip(*points)]
print("Size", size)
assert all(abs(a - b) < 0.01 for a, b in zip(size, (35.22, 180, 70.275)))


def poses(s):
    controls = [o for o in s.objects if o.type == "EMPTY"]
    for frame in range(1, 122):
        s.frame_set(frame)
        yield {o.name: o.matrix_world.copy() for o in controls}


actual = list(poses(scene))
scene.frame_set(1)
if "preview" in sys.argv and Path(bpy.data.filepath).name == "akizuki_game.blend":
    for camera in (
        "Overview",
        "Port",
        "Starboard",
        "Plan",
        "Ventral",
        "Bow",
        "Stern",
        "Twin engines",
        "Turret B",
    ):
        scene.camera = scene.objects[camera]
        scene.cycles.samples = 8
        w, h = (600, 900) if camera in ("Bow", "Stern") else (1200, 600)
        if camera in ("Twin engines", "Turret B"):
            h = 800
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.filepath = str(
            root.parent
            / "docs/models/akizuki"
            / ("game-" + camera.lower().replace(" ", "-") + ".png")
        )
        bpy.ops.render.render(write_still=True)

bpy.ops.wm.open_mainfile(filepath=str(root / "akizuki.blend"))
for frame, (old, new) in enumerate(zip(poses(bpy.context.scene), actual), 1):
    assert old.keys() == new.keys()
    for name in new:
        assert all((a - b).length < 1e-4 for a, b in zip(new[name], old[name])), (
            frame,
            name,
        )
print(len(new), "controls match for 121 frames")
