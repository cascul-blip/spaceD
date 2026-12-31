"""Check aft hull seating and symmetry on the evaluated ship."""

import bpy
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


parts = bpy.data.collections["11   Aft hull"].objects
for o in parts:
    if o.name.endswith(" Port"):
        source = parts[o.name[:-5]]
        assert source.data == o.data and abs(source.location.x + o.location.x) < 0.001
plates = {o: surface(o) for o in parts}
anchors = [
    surface(o)
    for o in s.objects
    if o.name.startswith(
        (
            "Aft belt",
            "Deck recess",
            "Shoulder",
            "Machinery belt",
            "Keel",
            "Ventral trench",
            "Belly panel",
            "Chin skirt",
            "Spine",
            "Drive shield",
            "Quarter guard",
        )
    )
    and o not in plates
    and o.type == "MESH"
]
pending = set(plates)
while pending:
    connected = {o for o in pending if any(plates[o].overlap(t) for t in anchors)}
    assert connected, sorted(o.name for o in pending)
    pending -= connected
    anchors = [plates[o] for o in connected]
print(len(plates), "aft hull components seated")

# Check the actual visible faces, including the mirrored side, for buried details.
from mathutils import Vector

for prefix, count in (("Belt lamp", 52), ("Inspection lid", 4), ("Keel marker", 12)):
    objects = [o for o in parts if o.name.startswith(prefix)]
    assert len(objects) == count
    for obj in objects:
        center = obj.matrix_world.translation
        outward = (
            Vector((1 if center.x > 0 else -1, 0, 0))
            if prefix == "Belt lamp"
            else Vector((0, 0, -1))
        )
        hit = s.ray_cast(dg, center + outward * 10, -outward)
        assert hit[4] == obj, (obj.name, hit[4])
    print(count, prefix, "faces visible")
