"""Validate six Akizuki PD rigs, bearing seats, paired tracking and firing paths."""

import bpy
from math import radians, pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
s.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
assert not any(o.name.startswith("PD placeholder") for o in s.objects)
meshes = {}
for o in s.objects:
    if o.type == "MESH":
        m = o.evaluated_get(dg).data
        meshes[o] = (
            [v.co.copy() for v in m.vertices],
            [f.vertices[:] for f in m.polygons],
        )


def tree(o):
    points, faces = meshes[o]
    return BVHTree.FromPolygons([o.matrix_world @ v for v in points], faces)


def rig(side, station):
    tag = "PD " + ("Port" if side < 0 else "Starboard") + " " + station + " "
    base, yaw, pitch, rotor, pad = [
        s.objects[tag + n]
        for n in ("socket", "traverse", "elevation", "rotor", "pedestal")
    ]
    tips = [s.objects[tag + "muzzle " + str(i)] for i in range(1, 4)]
    assert all(t.parent == rotor for t in tips)
    assert rotor.parent == pitch and pitch.parent == yaw and yaw.parent == base
    origin = base.matrix_world.translation
    housing = set(yaw.children_recursive) & meshes.keys()
    inner = set(pitch.children_recursive) & housing
    fixed = {}
    for o in meshes:
        if o.name.startswith("PD "):
            continue
        vs = [o.matrix_world @ Vector(v) - origin for v in o.bound_box]
        if all(
            min(p[i] for p in vs) < limit and max(p[i] for p in vs) > floor
            for i, (floor, limit) in enumerate([(-3.3, 3.3), (-3.3, 3.3), (-2, 5)])
        ):
            fixed[o] = tree(o)
    assert any(tree(pad).overlap(t) for t in fixed.values()), tag + " unsupported"
    if station == "Waist":
        # Contact alone misses a pedestal overhanging the sloped leading edge.
        # The flat shoulder top is convex. Require the full bounding rectangle
        # plus 25 cm on every side to land on the same horizontal face.
        decks = [t for o, t in fixed.items() if o.name.startswith("Shoulder")]
        assert len(decks) == 1, tag
        for corner in pad.bound_box:
            if corner[2] > 0:
                continue
            x, y, z = pad.matrix_world @ Vector(corner)
            x += 0.25 if x > origin.x else -0.25
            y += 0.25 if y > origin.y else -0.25
            point, normal, _, _ = decks[0].ray_cast(
                Vector((x, y, origin.z)), Vector((0, 0, -1))
            )
            assert (
                point is not None
                and abs(normal.z) > 0.9999
                and z <= point.z <= origin.z
            ), (tag, x, y, point)

    def check(pose):
        for tip in tips:
            mat = tip.matrix_world
            for x, z in [(0, 0), (0.14, 0), (-0.14, 0), (0, 0.14), (0, -0.14)]:
                hit = s.ray_cast(
                    dg,
                    mat @ Vector((x, 0.01, z)),
                    mat.to_3x3() @ Vector((0, 1, 0)),
                    distance=180,
                )
                assert not hit[0], (pose, tip.name, hit[4])
        shell = {o: tree(o) for o in housing - inner}
        for o in housing:
            t = shell[o] if o in shell else tree(o)
            for other, b in fixed.items():
                assert not t.overlap(b), (pose, o.name, other.name)
            if o in inner and "Axle" not in o.name:
                for other, b in shell.items():
                    assert not t.overlap(b), (pose, o.name, other.name)

    return yaw, pitch, rotor, check


rigs = [rig(side, n) for side in [-1, 1] for n in ("Fore", "Waist", "Aft")]
start = {o: o.matrix_world.copy() for o in s.objects if o.name.startswith("PD ")}
previous = {}
for f in range(1, 122):
    s.frame_set(f)
    for yaw, pitch, rotor, check in rigs:
        for o, i in [(yaw, 2), (pitch, 0)]:
            a = o.rotation_euler[i]
            assert abs(a - previous.get(o, a)) * 24 <= radians(240.01), (o.name, f)
            previous[o] = a
        check(f)
for ob, m in start.items():
    assert all(
        (a - b).length < 0.0001 for a, b in zip(ob.matrix_world.row, m.row)
    ), ob.name
for yaw, pitch, rotor, check in rigs:
    assert abs(rotor.rotation_euler.y - 10 * pi) < 0.0001
for yaw, pitch, rotor, check in rigs:
    s.frame_set(1)
    lo, hi = yaw.constraints[0].min_z, yaw.constraints[0].max_z
    for i in range(7):
        yaw.rotation_euler.z = lo + (hi - lo) * i / 6
        for elev in (0, 15, 30, 45, 60, 75):
            pitch.rotation_euler.x = radians(elev)
            bpy.context.view_layer.update()
            check((i, elev))
s.frame_set(1)
print("6 PD mounts, 18 muzzles, 121 frames, 252 additional poses passed")

# A can sweep past the fore mounts with either gun. Compare forward collars
# at multiple turret headings to the whole moving PD assembly at broadside.
a = s.objects["A traverse"]
ends = [
    o
    for o in s.objects["A elevation"].children_recursive
    if o.type == "MESH"
    and max((o.matrix_world @ Vector(p)).y for p in o.bound_box) > 53
]
assert len(ends) >= 4
for flank, sign in [("Port", 1), ("Starboard", -1)]:
    yaw = s.objects["PD " + flank + " Fore traverse"]
    pitch = s.objects["PD " + flank + " Fore elevation"]
    yaw.rotation_euler.z = sign * pi
    bpy.context.view_layer.update()
    assert abs(yaw.matrix_world.to_euler().z - sign * pi / 2) < 0.0001
    forward = []
    for angle in range(8, 33):
        a.rotation_euler.z = sign * radians(angle)
        bpy.context.view_layer.update()
        forward.extend((angle, o.name, tree(o)) for o in ends)
    for elev in range(0, 76, 3):
        pitch.rotation_euler.x = radians(elev)
        bpy.context.view_layer.update()
        for o in pitch.children_recursive:
            if o.type != "MESH":
                continue
            b = tree(o)
            for angle, name, t in forward:
                assert not b.overlap(t), (flank, elev, angle, o.name, name)
    s.frame_set(1)
print("A cleared both broadside stops at 1300 combinations")

# Line of fire is distinct from mechanical contact. Preserve this
# known masking pose for synchronizing visible shots during Godot integration.
a.rotation_euler.z = radians(16)
s.objects["PD Port Fore traverse"].rotation_euler.z = radians(90)
s.objects["PD Port Fore elevation"].rotation_euler.x = radians(55)
bpy.context.view_layer.update()
m = s.objects["A muzzle Port"].matrix_world
hit = s.ray_cast(
    dg, m @ Vector((0, 0.01, 0)), m.to_3x3() @ Vector((0, 1, 0)), distance=180
)
assert hit[0] and hit[4].name.startswith("PD Port Fore")
print("Known masking pose: A port sight line meets", hit[4].name)
s.frame_set(1)
