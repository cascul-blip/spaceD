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
hull = surface(scene.objects["Hotaru"].children)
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
