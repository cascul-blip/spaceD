"""Check the detailed bridge's structure, sightline markers and mast symmetry."""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
tower = set(bpy.data.collections["04   Command tower"].objects)


def surface(o):
    mesh = o.evaluated_get(dg).data
    return BVHTree.FromPolygons(
        [o.matrix_world @ v.co for v in mesh.vertices],
        [p.vertices[:] for p in mesh.polygons],
        epsilon=0.002,
    )


def pair(label):
    parts = sorted(
        [o for o in tower if o.name.startswith(label)], key=lambda o: o.location.x
    )
    assert len(parts) == 2, label
    return parts


axis = Vector((0, -21, 23)).normalized()
lamps = zip(pair("Sensor mast"), pair("Beacon"), pair("Lamp socket"), pair("Lamp cap"))
for sign, (shaft, glass, socket, cap) in zip((-1, 1), lamps):
    center = Vector((sign * 3.7, -64, 43))
    for part in (shaft, glass, cap, socket):
        assert (part.location - center).cross(axis).length < 0.001, part.name
    assert (
        abs(
            max(
                (cap.matrix_world @ v.co).z for v in cap.evaluated_get(dg).data.vertices
            )
            - 43.72
        )
        < 0.001
    )
    assert glass.data.materials[0].name == "Amber beacon glass"
    ribs = [
        o for o in tower if o.name.startswith("Guard rib") and o.location.x * sign > 0
    ]
    hoops = [
        o for o in tower if o.name.startswith("Guard hoop") and o.location.x * sign > 0
    ]
    assert len(ribs) == 4 and len(hoops) == 2
    assert surface(socket).overlap(surface(shaft))
    for rib in ribs:
        for support in (socket, cap, *hoops):
            assert surface(rib).overlap(surface(support)), (rib.name, support.name)
    for part in ribs + hoops:
        assert not surface(part).overlap(surface(glass)), part.name
print("Both mast cages seated, eight ribs secured and lenses clear")
for level, count in [("Lower", 26), ("Upper", 16)]:
    lit = [
        o
        for o in tower
        if o.name.startswith(level + " Pane") and o.data.materials[0].name == "Glazing"
    ]
    assert len(lit) == count, (level, len(lit))

# Resolve transitive contacts to the hull. Two detached parts touching one
# another alone would pass a per-object contact count.
trees = {o: surface(o) for o in tower}
anchors = [
    surface(o)
    for o in s.objects
    if o.type == "MESH"
    and o not in tower
    and o.name.startswith(
        (
            "Shoulder",
            "Drive shield",
            "Raised deck",
            "Raised plinth",
            "Spine",
            "Machinery belt",
            "Dorsal trench",
        )
    )
]
pending = set(tower)
while pending:
    contacts = {o for o in pending if any(trees[o].overlap(t) for t in anchors)}
    assert contacts, sorted(o.name for o in pending)
    pending -= contacts
    anchors = [trees[o] for o in contacts]
for o in bpy.data.collections["05   Point defense"].objects:
    if o.type == "MESH" and "Waist" in o.name:
        t = surface(o)
        for part, b in trees.items():
            assert not t.overlap(b), (o.name, part.name)
print(
    len(tower),
    "tower components connected, 42 amber panes, mast geometry and waist mounts checked",
)


def heights(o):
    return [(o.matrix_world @ v.co).z for v in o.evaluated_get(dg).data.vertices]


roof = max(
    max(heights(o)) for o in s.objects["B traverse"].children if o.type == "MESH"
)
sill = min(min(heights(o)) for o in tower if o.name.startswith("Lower Pane"))
print("Lower window clearance above B at rest", sill - roof)
assert sill - roof > 0.35
