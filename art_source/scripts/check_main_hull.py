"""Check main armor seating and symmetry on the evaluated ship."""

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


parts = bpy.data.collections["12   Main armor"].objects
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
            "Forward cheek",
            "Forward deck",
            "Raised deck",
            "Raised plinth",
            "Ventral socket",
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
print(len(plates), "main armor components seated")


for prefix in ("Broadside crest", "Dorsal crest", "Ventral crest"):
    objects = [o for o in parts if o.name.startswith(prefix)]
    assert len(objects) == 6
    support = "Chin skirt" if prefix == "Ventral crest" else "Forward cheek"
    hull = [surface(o) for o in s.objects if o.name.startswith(support)]
    for obj in objects:
        direction = (
            Vector((1 if obj.location.x > 0 else -1, 0, 0))
            if prefix == "Broadside crest"
            else Vector((0, 0, 1 if prefix == "Dorsal crest" else -1))
        )
        for v in list(obj.data.vertices)[20:]:
            point = obj.matrix_world @ v.co
            assert (
                s.ray_cast(dg, point + direction * 12, -direction)[4] == obj
            ), obj.name
        for v in list(obj.data.vertices)[10:20]:
            p = obj.matrix_world @ v.co
            assert any(t.ray_cast(p, -direction, 0.15)[0] is not None for t in hull), (
                obj.name,
                p,
            )
    print(prefix, "six crowns visible and supported")
