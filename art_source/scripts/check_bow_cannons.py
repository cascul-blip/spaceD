"""Check heavy recoil, barrel clearance and fixed firing axes in the saved master."""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()


def world(ob):
    e = ob.evaluated_get(dg)
    return BVHTree.FromPolygons(
        [e.matrix_world @ v.co for v in e.data.vertices],
        [p.vertices[:] for p in e.data.polygons],
    )


guns = []
for name, x, shot in [("Port", -4.5, 22), ("Starboard", 4.5, 68)]:
    slide = scene.objects["Heavy recoil " + name]
    tip = scene.objects["Heavy muzzle " + name]
    (barrel,) = [o for o in slide.children if o.type == "MESH"]
    assert tip.parent == slide
    guns.append((slide, tip, barrel, x, shot))

# Only the forward hull can reach a sliding tube. Its sockets remain fixed.
fixed = {
    o.name: world(o)
    for o in scene.objects
    if o.type == "MESH"
    and o not in [gun[2] for gun in guns]
    and max((o.matrix_world @ Vector(p)).y for p in o.bound_box) > 54
}
for f in range(1, 122):
    scene.frame_set(f)
    for slide, tip, barrel, x, shot in guns:
        dy = slide.location.y
        assert -2.451 <= dy <= 0.001
        if f <= shot or f >= shot + 36:
            assert abs(dy) < 0.001
        if f == shot + 3:
            assert abs(dy + 2.45) < 0.001
        origin = tip.matrix_world.translation
        assert (origin - Vector((x, 90 + dy, -13))).length < 0.001
        assert (
            abs(
                max((barrel.matrix_world @ v.co).y for v in barrel.data.vertices)
                - origin.y
            )
            < 0.001
        )
        for dx, dz in [(0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3)]:
            hit = scene.ray_cast(
                dg, origin + Vector((dx, -30, dz)), Vector((0, 1, 0)), distance=180
            )
            assert not hit[0], (f, tip.name, hit[4])
        tube = world(barrel)
        for name, ob in fixed.items():
            assert not tube.overlap(ob), (f, barrel.name, name)
scene.frame_set(1)
print(
    "Both heavy cannons clear through 121 frames, including both recoil peaks and the loop seam."
)
