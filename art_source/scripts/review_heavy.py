"""Check the saved heavy finish against the painted battery and render matching views."""

from hashlib import sha256
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
doc = root.parent / "docs/models/akizuki"
s = bpy.context.scene
before = "before" in sys.argv
source = root / "akizuki_battery_factory.blend"
assert Path(bpy.data.filepath).resolve() == (
    source if before else root / "akizuki_heavy_factory.blend"
)
s.frame_set(1)


def snapshot(scene):
    data = {}
    for o in scene.objects:
        if o.type != "MESH":
            continue
        m = o.data
        heavy = o.name.startswith("Geometry | Heavy ")
        data[o.name] = (
            o.parent.name if o.parent else None,
            tuple(tuple(row) for row in o.matrix_world),
            [v.co[:] for v in m.vertices],
            [tuple(f.vertices) for f in m.polygons],
            {
                l.name: [p.uv[:] for p in l.data]
                for l in m.uv_layers
                if not (heavy and l.name == "Heavy Finish")
            },
            (
                None
                if heavy
                else [
                    (p.material_index, m.materials[p.material_index].name)
                    for p in m.polygons
                ]
            ),
        )
    battery = scene.objects["Geometry | B traverse"].data.materials[0]
    return data, sorted(
        sha256(n.image.packed_file.data).digest()
        for n in battery.node_tree.nodes
        if n.type == "TEX_IMAGE"
    )


if not before:
    targets = [o for o in s.objects if o.name.startswith("Geometry | Heavy ")]
    assert len(targets) == 4
    material = targets[0].data.materials[0]
    assert all(list(o.data.materials) == [material] for o in targets)
    images = [n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE"]
    assert all(i.packed_file for i in images)
    assert sorted(i.size[0] for i in images) == [2048] * 3 + [8192]
    tri = []
    for o in targets:
        m = o.data
        assert m.uv_layers.active.name == "Akizuki"
        uv = np.array([v.uv[:] for v in m.uv_layers["Heavy Finish"].data])
        tri.extend(uv[list(t.loops)] for t in m.loop_triangles)
    np.save("/tmp/heavy_uv.npy", tri)
    current = snapshot(s)


def render(label, frame, samples, w=1320):
    s.frame_set(frame)
    s.cycles.samples = samples
    s.cycles.sample_clamp_indirect = 2
    s.render.resolution_x = w
    s.render.resolution_y = round(w * 9 / 16)
    s.render.filepath = str(doc / ("bow-guns-" + label + ".png"))
    bpy.ops.render.render(write_still=True)


if "check-only" not in sys.argv:
    s.camera = s.objects["Heavy battery"]
    render("before" if before else "factory", 1, 22)
    if not before:
        render("port", 25, 14)
        aim = Vector((0, 70, -12))
        offset = Vector((60, 55, -18))
        s.camera.location = aim + offset
        s.camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        render("starboard", 71, 14)
        s.camera = s.objects["Gun surrounds"]
        render("receivers", 1, 20)
if not before:
    bpy.ops.wm.open_mainfile(filepath=str(source))
    assert current == snapshot(bpy.context.scene)
    print(
        "Geometry, parents, original UVs, other material assignments and battery texture hashes match."
    )
