"""Export CV-02 Inazuma LOD 0–3 GLBs for Godot in a disposable background Blender session.

Run from the repository root:
    blender -b art_source/inazuma.blend --python-exit-code 1 -P art_source/scripts/export_inazuma.py

Produces:
    - game/assets/inazuma/corvette_0.glb (full detail)
    - game/assets/inazuma/corvette_1.glb (LOD 1)
    - game/assets/inazuma/corvette_2.glb (LOD 2)
    - game/assets/inazuma/corvette_3.glb (LOD 3)
"""

from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

# Shift Z so the central hull spine sits at origin (0, 0, 0) in Godot.
Z_OFFSET = -8.5

ATTACHMENTS = {
    "Missile_Port": (-15.2, 21.4, 7.0 + Z_OFFSET),
    "Missile_Starboard": (15.2, 21.4, 7.0 + Z_OFFSET),
    "Engine_Central": (0.0, -42.5, 13.7 + Z_OFFSET),
    "Engine_Port": (-15.2, -40.2, 7.0 + Z_OFFSET),
    "Engine_Starboard": (15.2, -40.2, 7.0 + Z_OFFSET),
}


def export() -> None:
    root = Path(__file__).resolve().parents[2]
    source = root / "art_source/inazuma.blend"
    if not bpy.app.background or Path(bpy.data.filepath).resolve() != source:
        raise RuntimeError("Run in background mode with art_source/inazuma.blend")

    out = root / "game/assets/inazuma"
    out.mkdir(parents=True, exist_ok=True)

    # Convert all ship meshes (baking bevel modifiers) and join into one rigid hull mesh.
    bpy.ops.object.select_all(action="DESELECT")
    parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not parts:
        raise RuntimeError("No mesh objects found in inazuma.blend")

    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")

    if len(bpy.context.selected_objects) > 1:
        bpy.ops.object.join()

    body = bpy.context.view_layer.objects.active
    body.data.transform(body.matrix_world)
    body.matrix_world = Matrix.Identity(4)
    body.data.transform(Matrix.Translation(Vector((0.0, 0.0, Z_OFFSET))))
    body.name = "Inazuma"
    body.data.name = "Inazuma"

    # Weld coincident vertices cleanly before decimation.
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
    bm.to_mesh(body.data)
    bm.free()

    body.data.calc_loop_triangles()
    total_tris = len(body.data.loop_triangles)
    print(f"Inazuma LOD 0 base triangles: {total_tris}")

    # Create attachment point empties for missile pod launchers and main drive nozzles.
    empties = []
    for name, loc in ATTACHMENTS.items():
        empty = bpy.data.objects.new(name, None)
        empty.empty_display_type = "PLAIN_AXES"
        empty.empty_display_size = 1.5
        empty.location = loc
        bpy.context.scene.collection.objects.link(empty)
        empties.append(empty)

    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    for empty in empties:
        empty.select_set(True)
    bpy.context.view_layer.objects.active = body

    decimate = body.modifiers.new("Preview reduction", "DECIMATE")
    decimate.use_collapse_triangulate = True

    # Four strictly decreasing detail levels (full, ~50%, ~22%, ~10%).
    ratios = (1.0, 0.50, 0.22, 0.10)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for level, ratio in enumerate(ratios):
        decimate.ratio = ratio
        depsgraph.update()
        eval_obj = body.evaluated_get(depsgraph)
        eval_mesh = eval_obj.to_mesh()
        eval_mesh.calc_loop_triangles()
        tri_count = len(eval_mesh.loop_triangles)
        eval_obj.to_mesh_clear()

        glb_path = out / f"corvette_{level}.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            use_selection=True,
            export_apply=True,
            export_animations=False,
            export_yup=True,
        )
        size_kb = glb_path.stat().st_size / 1024.0
        print(f"Exported LOD {level}: {glb_path.name} ({tri_count:,} tris, {size_kb:.1f} KB)")


if __name__ == "__main__":
    export()
