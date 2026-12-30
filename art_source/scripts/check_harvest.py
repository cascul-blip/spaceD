"""Verify one Hotaru cycle in the editable Blender scene."""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
parts = scene.objects


def surface(objects):
    vertices, faces = [], []
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        if obj.type != "MESH":
            continue
        mesh = obj.evaluated_get(deps).data
        offset = len(vertices)
        faces.extend(tuple(v + offset for v in p.vertices) for p in mesh.polygons)
        vertices.extend(obj.matrix_world @ v.co for v in mesh.vertices)
    return BVHTree.FromPolygons(vertices, faces)


def clear(a, b, description):
    if a.overlap(b):
        raise ValueError(f"Frame {scene.frame_current} collision between {description}")


scene.frame_set(scene.frame_start)
initial = {o.name: o.matrix_world.copy() for o in scene.objects if o.animation_data}
# The spindle deliberately intersects the door at the pivot.
fixed = surface(
    [
        o
        for o in parts
        if not o.parent
        and o.type == "MESH"
        and not o.name.startswith(("Ore_", "Grille hinge"))
    ]
)
ore = [o for o in parts if o.name.startswith("Ore_") and o.type == "MESH"]
assert len(ore) == 12
for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    gate = surface(parts["Ore_grille"].children)
    clear(gate, fixed, "grille and hull")
    # Curved hoses and their moving collars are excluded from the fixed hull.
    # Check the full width of the door even when it has swung overhead.
    half_width = max(
        abs((obj.matrix_world @ Vector(corner)).x)
        for obj in parts["Ore_grille"].children
        for corner in obj.bound_box
    )
    deps = bpy.context.evaluated_depsgraph_get()
    tools = []
    for side in ("Port", "Starboard"):

        def pivot(prefix):
            return parts[f"{prefix}_{side}"]

        sign = -1 if side == "Port" else 1
        for obj in pivot("Harness").children:
            evaluated = obj.evaluated_get(deps)
            if any(
                sign * (evaluated.matrix_world @ Vector(corner)).x <= half_width
                for corner in evaluated.bound_box
            ):
                raise ValueError(f"Frame {frame}: {obj.name} enters the intake lane")

        hook = surface(pivot("Upper").children)
        tooth = surface(pivot("Lower").children)
        clear(hook, tooth, f"{side} jaws")
        beam = pivot("Cutter")
        if beam.scale.y > 0.01:
            ray = surface(beam.children)
            clear(hook, ray, f"{side} hook and beam")
            clear(tooth, ray, f"{side} tooth and beam")
        wrist = surface(
            [o for o in pivot("Wrist").children_recursive if o.parent != beam]
        )
        clear(wrist, fixed, f"{side} wrist and hull")
        tools.append(wrist)
        # Check that the three rigid 4.35 m stages stay in line and overlap.
        barrel, stage, piston = [
            pivot(n).matrix_world for n in ("Cylinder", "Sleeve", "Piston")
        ]
        axis = barrel.to_3x3() @ Vector((0, 1, 0))
        for a, b in (
            (barrel.translation, stage.translation),
            (stage.translation, piston.translation - 4.35 * axis),
        ):
            delta = b - a
            assert 0 < delta.dot(axis) < 4.35 and delta.cross(axis).length < 0.001, (
                frame,
                side,
            )
    for fragment in ore:
        if fragment.scale.x > 0.01:
            rock = surface([fragment])
            clear(rock, gate, "ore and grille")
            clear(rock, fixed, "ore and hull")
            for tool in tools:
                clear(rock, tool, "ore and wrist")
for name, start in initial.items():
    end = parts[name].matrix_world
    assert all((start[i] - end[i]).length < 1e-4 for i in range(4)), name
print("Verified clearances, telescoping stages and loop endpoints")
