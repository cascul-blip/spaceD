"""Check B's moving volumes and fire paths on the reopened master."""

from math import radians, sin, cos
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
yaw = sc.objects["B traverse"]
pitch = sc.objects["B elevation"]
slides = [sc.objects["B recoil " + s] for s in ("Port", "Starboard")]
muzzles = [sc.objects["B muzzle " + s] for s in ("Port", "Starboard")]
sc.frame_set(1)


def geometry(o):
    mesh = o.evaluated_get(dg).data
    return [v.co.copy() for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]


parts = {o: geometry(o) for o in sc.objects if o.type == "MESH"}


def tree(o):
    v, f = parts[o]
    mat = o.matrix_world
    return BVHTree.FromPolygons([mat @ p for p in v], f)


moving = set(yaw.children_recursive) & parts.keys()
fixed = {
    o: tree(o) for o in parts.keys() - moving if o.parent != sc.objects["B socket"]
}
# Avoid testing distant meshes with no possible overlap.
fixed = {
    o: t
    for o, t in fixed.items()
    if any((o.matrix_world @ Vector(v)).z > 13.5 for v in o.bound_box)
}
shell = {o for o in moving if o.parent == yaw}
guns = moving - shell
assert all(o.parent == pitch or o.parent in slides for o in guns)


def check(pose):
    for m in muzzles:
        mat = m.matrix_world
        front = mat.to_3x3() @ Vector((0, 1, 0))
        for x, z in [(0, 0), (-0.96, 0), (0.96, 0), (0, 0.96), (0, -0.96)]:
            hit = sc.ray_cast(dg, mat @ Vector((x, 0.025, z)), front, distance=180)
            assert not hit[0], (pose, m.name, hit[4])
    hull = {o: tree(o) for o in shell}
    for o in moving:
        t = hull[o] if o in shell else tree(o)
        for pother, b in fixed.items():
            assert not t.overlap(b), (pose, o.name, pother.name)
        # The axle is intentionally seated in the cheek bearings.
        if o in guns and o.name != "Trunnion":
            for armor, b in hull.items():
                assert not t.overlap(b), (pose, o.name, armor.name)


def matrices():
    return [o.matrix_world.copy() for o in (yaw, pitch, *muzzles)]


start = matrices()
for f in range(1, 122):
    sc.frame_set(f)
    check(f)
    if f in (44, 60):
        i = int(f == 60)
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
                -sin(radians(a)) * cos(radians(e)),
                cos(radians(a)) * cos(radians(e)),
                sin(radians(e)),
            )
        )
        assert (
            muzzles[0].matrix_world.to_3x3() @ Vector((0, 1, 0)) - expected
        ).length < 0.0001, (a, e)
        check((a, e))
sc.frame_set(1)
print("B passed 121 frames, loop closure, alternating recoil and 84 aiming poses")
