"""Export the static Hotaru study in a disposable background Blender session."""

from pathlib import Path

import bpy
import bmesh


def export():
    root = Path(__file__).resolve().parents[2]
    source = root / "art_source/hotaru.blend"
    if not bpy.app.background or Path(bpy.data.filepath).resolve() != source:
        raise RuntimeError("Run in background mode with art_source/hotaru.blend")

    out = root / "game/assets/hotaru"
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    parts = [o for o in bpy.context.scene.objects if o.type in {"MESH", "CURVE"}]
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    for part in bpy.context.selected_objects:
        if part.name.startswith("Return hose"):
            # Blender gives the curve caps separate perimeter vertices.
            mesh = bmesh.new()
            mesh.from_mesh(part.data)
            bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=1e-5)
            mesh.to_mesh(part.data)
            mesh.free()

    bpy.ops.object.join()
    body = bpy.context.object
    body.name = "Hotaru"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    body.data.calc_loop_triangles()
    total = len(body.data.loop_triangles)
    reduce = body.modifiers.new("Preview reduction", "DECIMATE")
    reduce.use_collapse_triangulate = True
    for level, budget in enumerate((total, 14000, 5000, 1600)):
        reduce.ratio = min(1, budget / total)
        bpy.ops.export_scene.gltf(
            filepath=str(out / f"harvester_{level}.glb"),
            use_selection=True,
            export_apply=True,
            export_animations=False,
            export_yup=True,
        )


export()
