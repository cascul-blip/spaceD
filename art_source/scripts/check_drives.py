"""Verify drive seating, exit planes, unobstructed cores and discharge cells."""

import bpy
from math import tau, cos, sin
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()


def surface(o):
    mesh = o.evaluated_get(dg).data
    verts = [o.matrix_world @ v.co for v in mesh.vertices]
    return BVHTree.FromPolygons(verts, [p.vertices[:] for p in mesh.polygons])


for side, x in [("Port", -7.5), ("Starboard", 7.5)]:
    parts = [o for o in s.objects[side + " drive"].children if o.type == "MESH"]
    trees = {o: surface(o) for o in parts}
    exit_point = s.objects[side + " exhaust"].matrix_world.translation
    assert (exit_point - Vector((x, -90, 0))).length < 0.001
    for o in parts:
        for v in o.evaluated_get(dg).data.vertices:
            p = o.matrix_world @ v.co
            assert abs(p.x - x) < 7.5 and p.y >= -90.001, o.name
    case = next(o for o in parts if o.name.startswith("Reactor case"))
    assert any(
        trees[case].overlap(surface(o))
        for o in s.objects
        if o.name.startswith("Drive shield")
    )
    reached = {case}
    queue = [case]
    while queue:
        obj = queue.pop()
        for o in set(parts) - reached:
            if trees[obj].overlap(trees[o]):
                reached.add(o)
                queue.append(o)
    assert len(reached) == len(parts), [o.name for o in set(parts) - reached]
    for i in range(24):
        a = tau * (i + 0.5) / 24
        for r, label in [(1.25, "Chamber stop"), (2.7, "Arc")]:
            start = exit_point + Vector((r * cos(a), -1, r * sin(a)))
            hit, p, _, face, obj, _ = s.ray_cast(dg, start, Vector((0, 1, 0)))
            assert hit and obj.name.startswith(label), (i, label, obj)
            if label == "Arc":
                # An unobstructed cell must also have a lit aft face.
                mesh = obj.evaluated_get(dg).data
                material = mesh.materials[mesh.polygons[face].material_index]
                shader = material.node_tree.nodes["Principled BSDF"]
                assert shader.inputs["Emission Strength"].default_value > 0
                assert abs(p.y + 85.61) < 0.01
            else:
                assert abs(p.y + 77.05) < 0.01
    print(side, len(parts), "mesh objects seated and 48 throat and emitter rays clear")
