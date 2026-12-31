"""Read-only inventory of the evaluated Akizuki authoring model at rest."""

from collections import Counter
import sys
import bpy
import bmesh

scene = bpy.context.scene
scene.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()
counts = Counter()
cost = Counter()
materials = set()
sources = set()
for o in scene.objects:
    if o.type != "MESH" or o.hide_render:
        continue
    sources.add(o.data)
    mesh = o.evaluated_get(deps).data
    counts["objects"] += 1
    counts["mirrored"] += o.matrix_world.to_3x3().determinant() < 0
    counts["UV layers present"] += bool(mesh.uv_layers)
    counts["triangles"] += len(mesh.loop_triangles)
    cost[o.users_collection[0].name] += len(mesh.loop_triangles)
    used = {p.material_index for p in mesh.polygons}
    materials.update(mesh.materials[i].name for i in used)
    counts["material groups"] += len(used)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if any(not e.is_manifold for e in bm.edges):
        counts["nonmanifold objects"] += 1
        print("Open or nonmanifold", o.name)
    if bm.calc_volume(signed=True) < 0:
        counts["negative local volume"] += 1
        print("Check winding", o.name)
    bm.free()
print("Source meshes", len(sources), "Materials used", len(materials))
print(counts)
for name, tris in cost.most_common():
    print(name, tris)

if "render" in sys.argv:
    from pathlib import Path

    scene.camera = scene.objects["Drives"]
    scene.camera.data.ortho_scale = 150
    scene.cycles.samples = 20
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.filepath = str(
        Path(__file__).resolve().parents[2] / "docs/models/akizuki/review-aft.png"
    )
    bpy.ops.render.render(write_still=True)
