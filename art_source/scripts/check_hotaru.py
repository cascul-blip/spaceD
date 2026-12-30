"""Check the moving grille and arms against the fixed hull in the editable Blender file."""

import bpy
from mathutils.bvhtree import BVHTree


def surface(parts):
    vertices, faces = [], []
    for obj in parts:
        if obj.type != "MESH":
            continue
        offset = len(vertices)
        faces.extend(
            tuple(offset + i for i in face.vertices) for face in obj.data.polygons
        )
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
    return BVHTree.FromPolygons(vertices, faces)


scene = bpy.context.scene
hull = surface([*scene.objects["Hotaru"].children, *scene.objects["Cabin"].children])


def heights(name):
    part = scene.objects[name]
    return ((part.matrix_world @ v.co).z for v in part.data.vertices)


gap = min(heights("Bridge sill")) - max(heights("Crest"))
print(f"Cabin sill above shoulder crest: {gap:.3f} m")
if abs(gap - 0.7) > 0.03:
    raise ValueError("Cabin sill height is outside tolerance")


# Exclude the axle, which intentionally enters the hull at each end.
gate = [
    o for o in scene.objects["Ore_grille"].children if not o.name.startswith("Spindle")
]
for frame in range(32, 95):
    scene.frame_set(frame)
    if hull.overlap(surface(gate)):
        raise ValueError(f"Ore grille intersects the hull at frame {frame}")
print("Ore grille clears the hull through the opening and closing strokes")

# The new shoulder plates flank a narrow slot for each articulated arm.
for side in ("Port", "Starboard"):
    arm = scene.objects["Shoulder_" + side].children_recursive
    for frame in range(13, 95):
        scene.frame_set(frame)
        if hull.overlap(surface(arm)):
            raise ValueError(f"{side} arm intersects the hull at frame {frame}")
    print(f"{side} arm clears the hull during extension and folding")

# Test both ignition schedules, including the frames where each beam grows.
for side in ("Port", "Starboard"):
    upper = scene.objects["Upper_" + side]
    lower = scene.objects["Lower_" + side]
    cutter = scene.objects["Cutter_" + side]
    for frame in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(frame)
        hook = surface(upper.children)
        tooth = surface(lower.children)
        if hook.overlap(tooth):
            raise ValueError(f"{side} jaws intersect at frame {frame}")
        if cutter.scale.y > 0.01:
            beam = surface(cutter.children)
            if hook.overlap(beam) or tooth.overlap(beam):
                raise ValueError(f"{side} jaw obstructs cutter at frame {frame}")
    print(f"{side} jaws clear each other and the cutter")
