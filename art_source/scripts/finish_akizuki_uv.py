"""Attach and pack the OpenGL normal map and mark existing UV island borders."""

from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath) == Path("/tmp/akizuki_uv.blend")
scene = bpy.context.scene
materials = set()
for obj in scene.objects:
    if obj.type != "MESH":
        continue
    mesh = obj.data
    uv = mesh.uv_layers.active.data
    ends = {}
    for f in mesh.polygons:
        for i in f.loop_indices:
            j = f.loop_start + (i + 1 - f.loop_start) % f.loop_total
            e = mesh.loops[i].edge_index
            pair = sorted((mesh.loops[k].vertex_index, tuple(uv[k].uv)) for k in (i, j))
            if e in ends:
                mesh.edges[e].use_seam = ends.pop(e) != pair
            else:
                ends[e] = pair
    assert not ends
    materials.update(mesh.materials)

image = bpy.data.images.load(str(root / "akizuki_normal.png"))
assert tuple(image.size) == (8192, 8192)
image.colorspace_settings.name = "Non-Color"
image.pack()
for material in materials:
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    assert not shader.inputs["Normal"].is_linked
    normal = tree.nodes.new("ShaderNodeNormalMap")
    normal.space = "TANGENT"
    normal.uv_map = "Akizuki"
    normal.location = (shader.location.x - 250, shader.location.y - 450)
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.location = (shader.location.x - 600, shader.location.y - 450)
    tex.image = image
    tex.extension = "EXTEND"
    tree.links.new(tex.outputs["Color"], normal.inputs["Color"])
    tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    tree.nodes.active = tex
scene.camera = scene.objects["Overview"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "akizuki_uv.blend"), compress=True)
