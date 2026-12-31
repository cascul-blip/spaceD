"""Check detailed medium mounts and their fire paths on the reopened master."""

from math import radians, sin, cos
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
sc.frame_set(1)


def geometry(o):
    mesh = o.evaluated_get(dg).data
    return [v.co.copy() for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]


parts = {o: geometry(o) for o in sc.objects if o.type == "MESH"}


def tree(o):
    v, f = parts[o]
    mat = o.matrix_world
    return BVHTree.FromPolygons([mat @ p for p in v], f)


mounts = [name for name in "ABC" if name + " socket" in sc.objects]
assert "B" in mounts, "Expected at least the detailed B assembly"


def controls(name):
    return [
        sc.objects[name + " " + suffix]
        for suffix in (
            "traverse",
            "elevation",
            "recoil Port",
            "recoil Starboard",
            "muzzle Port",
            "muzzle Starboard",
        )
    ]


def obstruction(muzzle):
    mat = muzzle.matrix_world
    front = mat.to_3x3() @ Vector((0, 1, 0))
    for x, z in [(0, 0), (-0.96, 0), (0.96, 0), (0, 0.96), (0, -0.96)]:
        hit = sc.ray_cast(dg, mat @ Vector((x, 0.025, z)), front, distance=180)
        if hit[0]:
            return hit[4]


def require_clear(muzzle, pose):
    blocked = obstruction(muzzle)
    assert blocked is None, (pose, muzzle.name, blocked)


def test_mount(name):
    sc.frame_set(1)
    yaw, pitch, left, right, port, starboard = controls(name)
    sign = -1 if name == "C" else 1
    assert port.matrix_world.translation.x < 0 < starboard.matrix_world.translation.x
    slides = [left, right]
    muzzles = [port, starboard]
    moving = set(yaw.children_recursive) & parts.keys()
    adjacent = set()
    for other in mounts:
        if other != name and (other == "C") == (name == "C"):
            adjacent.update(set(controls(other)[0].children_recursive) & parts.keys())
    # Use current transforms for the other moving turret, even during recoil.
    fixed = {
        o: tree(o)
        for o in parts.keys() - moving - adjacent
        if o.parent != sc.objects[name + " socket"]
        and any(
            sign * ((o.matrix_world @ Vector(v)).z - yaw.matrix_world.translation.z)
            > 0.65
            for v in o.bound_box
        )
    }
    shell = {o for o in moving if o.parent == yaw}
    guns = moving - shell
    assert all(o.parent == pitch or o.parent in slides for o in guns)

    def check(pose):
        for m in muzzles:
            require_clear(m, pose)
        hull = {o: tree(o) for o in shell}
        obstacles = {**fixed, **{o: tree(o) for o in adjacent}}
        for o in moving:
            t = hull[o] if o in shell else tree(o)
            for other, b in obstacles.items():
                assert not t.overlap(b), (pose, o.name, other.name)
            if o in guns and not o.name.endswith("Trunnion"):
                for armor, b in hull.items():
                    assert not t.overlap(b), (pose, o.name, armor.name)

    def matrices():
        return [o.matrix_world.copy() for o in (yaw, pitch, *muzzles)]

    start = matrices()
    peaks = {"A": {36: 1, 52: 0}, "B": {44: 0, 60: 1}, "C": {40: 0, 56: 1}}[name]
    for f in range(1, 122):
        sc.frame_set(f)
        check(f)
        if f in peaks:
            i = peaks[f]
            assert (
                abs(slides[i].location.y + 1.27) < 0.001
                and abs(slides[1 - i].location.y) < 0.2
            )
    assert all(a == b for a, b in zip(start, matrices()))
    for a in range(-100, 101, 10):
        for e in (0, 15, 25, 35):
            yaw.rotation_euler.z = radians(a)
            pitch.rotation_euler.x = radians(e)
            bpy.context.view_layer.update()
            expected = Vector(
                (
                    -sign * sin(radians(a)) * cos(radians(e)),
                    cos(radians(a)) * cos(radians(e)),
                    sign * sin(radians(e)),
                )
            )
            assert (
                port.matrix_world.to_3x3() @ Vector((0, 1, 0)) - expected
            ).length < 0.0001, (a, e)
            check((a, e))
            if name == "C":
                # C retracts toward the keel when depressed. Test both slides at maximum travel.
                for slide in slides:
                    slide.location.y = -1.27
                    bpy.context.view_layer.update()
                    check((a, e, slide.name))
                    slide.location.y = 0
                    bpy.context.view_layer.update()
    sc.frame_set(1)
    print(
        name, "passed 121 frames, loop closure, alternating recoil and 84 aiming poses"
    )


for name in mounts:
    test_mount(name)

if "A" in mounts:
    sc.frame_set(1)
    sc.objects["A elevation"].rotation_euler.x = radians(25)
    bpy.context.view_layer.update()
    for muzzle in controls("B")[-2:]:
        blocked = obstruction(muzzle)
        assert blocked in sc.objects["A elevation"].children_recursive, (
            muzzle.name,
            blocked,
        )
        print(muzzle.name, "blocked by", blocked.name, "with A at 25 degrees")
    sc.frame_set(1)
