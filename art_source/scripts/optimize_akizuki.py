"""Make the near-camera geometry copy from the editable Akizuki master."""

from collections import defaultdict
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
assert Path(bpy.data.filepath).resolve() == root / "akizuki.blend"
scene.frame_set(1)
parts = [o for o in scene.objects if o.type == "MESH"]
assert all(
    not (o.animation_data or o.children or o.hide_render or o.constraints)
    for o in parts
)


def thin_rings(mesh):
    """Resample closed lathes only. Verify the exact grid before changing indices."""
    count = len(mesh.vertices)
    if count < 64 or count != len(mesh.polygons):
        return
    neighbors = sorted(sum(e.vertices) for e in mesh.edges if 0 in e.vertices)
    if len(neighbors) != 4:
        return
    n = neighbors[2]
    if n < 24 or n % 2 or count % n or neighbors != [1, n - 1, n, count - n]:
        return

    def cell(i):
        j = i + 1 if (i + 1) % n else i + 1 - n
        return frozenset((i, j, (j + n) % count, (i + n) % count))

    cells = {cell(i): i for i in range(count)}
    if {frozenset(p.vertices) for p in mesh.polygons} != cells.keys():
        return
    step = 3 if n in (48, 60, 72) else 2
    # Keep the profile stations, winding and both sides of hollow tubes.
    verts = [v.co.copy() for v in mesh.vertices][::step]
    faces = []
    colors = []
    for p in mesh.polygons:
        start = cells[frozenset(p.vertices)] % n
        if start % step:
            continue
        indices = []
        for v in p.vertices:
            ring, offset = divmod(v, n)
            if offset != start:
                offset = (start + step) % n
            indices.append((ring * n + offset) // step)
        faces.append(indices)
        colors.append(p.material_index)
    assert len(faces) == len(verts)
    mesh.clear_geometry()
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("material_index", colors)
    mesh.update()
    mesh.set_sharp_from_angle(angle=0.65)
    for p in mesh.polygons:
        p.use_smooth = True


for mesh in {o.data for o in parts}:
    thin_rings(mesh)
for o in parts:
    # These mating edges need their full bevel for autocannon and drive clearance.
    if o.name.startswith(("Chin skirt", "AC receiver", "Center web")):
        continue
    for mod in list(o.modifiers):
        if mod.type == "BEVEL" and mod.width >= 0.18:
            mod.segments = 1
        else:
            o.modifiers.remove(mod)
bpy.context.view_layer.update()


def batch(parent, objects, deps):
    name = "Geometry | " + (parent.name if parent else "Hull")
    local = parent.matrix_world.inverted() if parent else Matrix.Identity(4)
    vertices, faces, slots, smooth = [], [], [], []
    materials = []
    for o in objects:
        transform = local @ o.matrix_world
        reverse = transform.determinant() < 0
        source = o.evaluated_get(deps).data
        offset = len(vertices)
        vertices.extend(transform @ v.co for v in source.vertices)
        for p in source.polygons:
            mat = source.materials[p.material_index].original
            if mat not in materials:
                materials.append(mat)
            slots.append(materials.index(mat))
            face = [offset + i for i in p.vertices]
            faces.append(face[::-1] if reverse else face)
            smooth.append(p.use_smooth)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", slots)
    mesh.polygons.foreach_set("use_smooth", smooth)
    mesh.update()
    mesh.set_sharp_from_angle(angle=0.65)
    assert not mesh.validate(verbose=True)
    return mesh


if "check" not in sys.argv:
    groups = defaultdict(list)
    for o in parts:
        groups[o.parent].append(o)
    deps = bpy.context.evaluated_depsgraph_get()
    meshes = {p: batch(p, g, deps) for p, g in groups.items()}
    collection = bpy.data.collections.new("Game geometry")
    scene.collection.children.link(collection)
    for parent, mesh in meshes.items():
        obj = bpy.data.objects.new(mesh.name, mesh)
        collection.objects.link(obj)
        obj.parent = parent
    for part in parts:
        bpy.data.objects.remove(part, do_unlink=True)
    scene.camera = scene.objects["Overview"]
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(root / "akizuki_game.blend"), compress=True
    )
