"""Check stern plate seating and pylon dimensions on the evaluated ship."""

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


pylon = s.objects["Comms pylon"]
assert surface(pylon).overlap(surface(s.objects["Comms module"]))
verts = [pylon.matrix_world @ v.co for v in pylon.data.vertices]
assert abs(max(p.z for p in verts) - 33) < 0.001
assert max(p.x for p in verts if p.z > 32.99) > 0.47
plates = {o: surface(o) for o in bpy.data.collections["10   Stern armor"].objects}
anchors = [
    surface(o)
    for o in s.objects
    if o.name.startswith(
        (
            "Drive shield",
            "Spine",
            "Aft belt",
            "Drive saddle",
            "Lower transom",
            "Machinery belt",
        )
    )
]
pending = set(plates)
while pending:
    connected = {o for o in pending if any(plates[o].overlap(t) for t in anchors)}
    assert connected, sorted(o.name for o in pending)
    pending -= connected
    anchors = [plates[o] for o in connected]
print(len(plates), "stern components seated")
for o in bpy.data.collections["03   Twin drives"].objects:
    if o.type != "MESH":
        continue
    t = surface(o)
    for p, b in plates.items():
        assert not t.overlap(b), (o.name, p.name)
