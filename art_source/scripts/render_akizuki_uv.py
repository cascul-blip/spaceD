"""Verify the packed normal and render with the reviewed cameras."""

from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).resolve() == root / "akizuki_uv.blend"
scene = bpy.context.scene
meshes = [o.data for o in scene.objects if o.type == "MESH"]
assert len(meshes) == 62
tri = []
for m in meshes:
    layer = m.uv_layers.active
    assert layer.name == "Akizuki"
    uv = np.empty(len(m.loops) * 2, np.float32)
    layer.data.foreach_get("uv", uv)
    tri.extend(uv.reshape(-1, 2)[list(t.loops)] for t in m.loop_triangles)
assert np.array_equal(tri, np.load("/tmp/akizuki_uv.npy"))
materials = {mat for m in meshes for mat in m.materials}
assert len(materials) == 16
for mat in materials:
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node = shader.inputs["Normal"].links[0].from_node
    image = node.inputs["Color"].links[0].from_node.image
    assert image.packed_file and image.colorspace_settings.name == "Non-Color"
    assert tuple(image.size) == (8192, 8192) and node.space == "TANGENT"
for camera in ("Overview", "Turret B", "Twin engines", "Broadside"):
    scene.camera = scene.objects[camera]
    scene.cycles.samples = 8
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 600 if camera == "Overview" else 800
    scene.render.filepath = str(
        root.parent
        / "docs/models/akizuki"
        / ("baked-" + camera.lower().replace(" ", "-") + ".png")
    )
    bpy.ops.render.render(write_still=True)
