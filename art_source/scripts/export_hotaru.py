"""Export the animated Hotaru study in a disposable background Blender session."""

from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix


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

    # Batch rigid geometry per moving pivot. Keep ore fragments independent.
    batches = {}
    for obj in bpy.context.selected_objects:
        if obj.animation_data is None:
            batches.setdefault(obj.parent, []).append(obj)

    bodies = []
    for pivot, pieces in batches.items():
        bpy.ops.object.select_all(action="DESELECT")
        for piece in pieces:
            piece.select_set(True)
        body = bpy.context.view_layer.objects.active = pieces[0]
        if len(pieces) > 1:
            bpy.ops.object.join()
        body.data.transform(body.matrix_local)
        body.matrix_basis = Matrix.Identity(4)
        body.name = f"{pivot.name}_mesh" if pivot else "Hotaru"
        body.data.calc_loop_triangles()
        bodies.append(body)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type in {"MESH", "EMPTY"}:
            obj.select_set(True)
    total = sum(len(body.data.loop_triangles) for body in bodies)
    reductions = []
    for body in bodies:
        if body.name.startswith("Cutter_"):
            continue
        reduce = body.modifiers.new("Preview reduction", "DECIMATE")
        reduce.use_collapse_triangulate = True
        reductions.append(reduce)
    for level, budget in enumerate((total, 14000, 5000, 1600)):
        for reduce in reductions:
            reduce.ratio = min(1, budget / total)
        bpy.ops.export_scene.gltf(
            filepath=str(out / f"harvester_{level}.glb"),
            use_selection=True,
            export_apply=True,
            export_animations=True,
            export_animation_mode="SCENE",
            export_anim_scene_split_object=False,
            export_anim_slide_to_zero=True,
            export_frame_range=True,
            export_yup=True,
        )


export()
