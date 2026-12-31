"""Verify bow armor seating and symmetry on the evaluated ship."""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()


def surface(o):
    mesh = o.evaluated_get(dg).data
    return BVHTree.FromPolygons(
        [o.matrix_world @ v.co for v in mesh.vertices],
        [p.vertices[:] for p in mesh.polygons],
    )


parts = bpy.data.collections["13   Bow armor"].objects
trees = {o: surface(o) for o in parts}
for o in parts:
    if o.name.endswith(" Port"):
        other = parts[o.name[:-5]]
        assert o.data == other.data and abs(o.location.x + other.location.x) < 0.001
anchors = [
    surface(o)
    for o in s.objects
    if o.type == "MESH"
    and o not in trees
    and o.name.startswith(
        (
            "Beak",
            "Dorsal trench",
            "Prow ridge",
            "Forward deck",
            "Forward cheek",
            "Socket liner",
            "Breech surround",
            "Chin skirt",
            "Belly shoe",
            "Chin tile",
            "Spine",
            "Keel",
            "Center seam",
        )
    )
]
pending = set(trees)
while pending:
    contacts = {o for o in pending if any(trees[o].overlap(t) for t in anchors)}
    assert contacts, sorted(o.name for o in pending)
    pending -= contacts
    anchors = [trees[o] for o in contacts]
print(len(trees), "bow components seated")

# Test the sight line from each lamp's intended viewing direction.
for o in parts:
    if o.name.startswith(("Tray cell", "Bow indicator", "Chine key")):
        d = Vector((1 if o.location.x > 0 else -1, 0, 0))
    elif o.name.startswith(("Stem signal", "Spine lock", "Prow lamp", "Gallery slot")):
        d = Vector((0, 0, 1))
    elif o.name.startswith(("Lintel lamp", "Shoulder lamp", "Shoe facing")):
        d = Vector((0, 1, 0))
    else:
        continue
    hit = s.ray_cast(dg, o.location + d * 60, -d)
    assert hit[4] == o, (o.name, hit[4])
print("Bow lights, locks and receiver trim visible")
