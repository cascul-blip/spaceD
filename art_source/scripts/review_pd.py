"""Check the saved point-defense finish against the autocannon copy and render matching views."""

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
source = root / "akizuki_autocannon_factory.blend"
assert Path(bpy.data.filepath).resolve() == (
    source if before else root / "akizuki_pd_factory.blend"
)
s.frame_set(1)


def image_hashes(material):
    return sorted(
        sha256(n.image.packed_file.data).digest()
        for n in material.node_tree.nodes
        if n.type == "TEX_IMAGE"
    )


def snapshot(scene):
    data = {}
    for o in scene.objects:
        if o.type != "MESH":
            continue
        m = o.data
        pd = o.name.startswith("Geometry | PD ")
        data[o.name] = (
            o.parent.name if o.parent else None,
            tuple(tuple(row) for row in o.matrix_world),
            [v.co[:] for v in m.vertices],
            [tuple(f.vertices) for f in m.polygons],
            {
                l.name: [p.uv[:] for p in l.data]
                for l in m.uv_layers
                if not (pd and l.name == "PD Finish")
            },
            (
                None
                if pd
                else [
                    (p.material_index, m.materials[p.material_index].name)
                    for p in m.polygons
                ]
            ),
        )
    battery = scene.objects["Geometry | B traverse"].data.materials[0]
    heavy = scene.objects["Geometry | Heavy socket Port"].data.materials[0]
    ac = scene.objects["Geometry | AC Port Fore socket"].data.materials[0]
    return data, image_hashes(battery), image_hashes(heavy), image_hashes(ac)


if not before:
    targets = [o for o in s.objects if o.name.startswith("Geometry | PD ")]
    assert len(targets) == 24
    assert sum(len(o.data.loop_triangles) for o in targets) == 21840
    material = targets[0].data.materials[0]
    assert all(list(o.data.materials) == [material] for o in targets)
    assert all(
        material.name not in o.data.materials
        for o in s.objects
        if o.type == "MESH" and o not in targets
    )
    images = [n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE"]
    assert len(images) == 4 and all(i.packed_file for i in images)
    assert sorted(i.size[0] for i in images) == [4096] * 3 + [8192]
    tri = []
    for o in targets:
        m = o.data
        assert m.uv_layers.active.name == "Akizuki"
        uv = np.array([v.uv[:] for v in m.uv_layers["PD Finish"].data])
        tri.extend(uv[list(t.loops)] for t in m.loop_triangles)
    np.save("/tmp/pd_uv.npy", tri)
    current = snapshot(s)


def render(label, frame, samples, w=1320):
    s.frame_set(frame)
    s.cycles.samples = samples
    s.cycles.sample_clamp_indirect = 2
    s.render.resolution_x = w
    s.render.resolution_y = round(w * 9 / 16)
    s.render.filepath = str(doc / ("pd-" + label + ".png"))
    bpy.ops.render.render(write_still=True)


if "check-only" not in sys.argv:
    s.camera = s.objects["PD Fore"]
    render("fore-before" if before else "fore-factory", 1, 22)
    # Mid-burst frame 28: elevated, traversed and rotary barrels spinning.
    s.frame_set(28)
    assert abs(s.objects["PD Port Fore rotor"].rotation_euler.y) > 0.5
    render("burst-before" if before else "burst-factory", 28, 18)
    s.camera = s.objects["PD Aft"]
    render("aft-before" if before else "aft-factory", 1, 20)
    if not before:
        # Starboard waist mount during its first rotary burst (frame 31).
        s.frame_set(31)
        assert abs(s.objects["PD Starboard Waist rotor"].rotation_euler.y) > 0.5
        cam = s.objects["PD Waist"]
        s.camera = cam
        aim = Vector((11.55, 90 - 98.52 + 0.44, 10.32 + 1.38))
        offset = Vector((36, 17, 16))
        cam.location = aim + offset
        cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        render("starboard-burst", 31, 16)

if not before:
    bpy.ops.wm.open_mainfile(filepath=str(source))
    assert current == snapshot(bpy.context.scene)
    print(
        "Geometry, parents, original UVs, other material assignments and battery/heavy/autocannon texture hashes match."
    )
