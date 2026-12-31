"""Check all four ACs on the reopened ship, including extreme aim and recoil."""

from math import atan, radians, sin, cos
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
meshes = {}
for o in scene.objects:
    if o.type == "MESH":
        e = o.evaluated_get(dg).data
        meshes[o] = (
            [v.co.copy() for v in e.vertices],
            [p.vertices[:] for p in e.polygons],
        )


def shape(o):
    verts, faces = meshes[o]
    return BVHTree.FromPolygons([o.matrix_world @ v for v in verts], faces)


def setup(side, station):
    tag = "AC " + ("Port" if side < 0 else "Starboard") + " " + station + " "
    yaw, pitch = [scene.objects[tag + n] for n in ("traverse", "elevation")]
    origin = yaw.matrix_world.translation
    assert (
        origin
        - Vector(
            (
                side * 16.38,
                34.9 if station == "Fore" else -45.1,
                -11.1 if station == "Fore" else -8.55,
            )
        )
    ).length < 0.001
    moving = set(pitch.children_recursive) & meshes.keys()
    # Coarse bounds around the swept volume of this mount.
    fixed = {}
    for o in meshes.keys() - moving:
        pts = [o.matrix_world @ Vector(p) for p in o.bound_box]
        if (
            max(side * p.x for p in pts) > 15.4
            and min(p.y for p in pts) < origin.y + 9
            and max(p.y for p in pts) > origin.y - 1
            and max(p.z for p in pts) > origin.z - 4
            and min(p.z for p in pts) < origin.z + 4
        ):
            fixed[o] = shape(o)
    if station == "Aft":
        skirts = [o for o in fixed if o.name.startswith("Chin skirt")]
        bands = [o for o in fixed if o.name.startswith("AC receiver")]
        assert skirts and bands
        for plate in skirts:
            for band in bands:
                assert not fixed[plate].overlap(fixed[band]), (plate.name, band.name)
    tubes = []
    for label, dz in [("Upper", 0.56), ("Lower", -0.56)]:
        tube, tip, slide = [
            scene.objects[tag + n + " " + label] for n in ("barrel", "muzzle", "recoil")
        ]
        assert tip.parent == tube.parent == slide and slide.parent == pitch
        expected = Vector((side * (16.38 + 8.1 * 0.083), origin.y + 8.1, origin.z + dz))
        assert (tip.matrix_world.translation - expected).length < 0.001
        tubes.append((tube, tip, slide))

    def check(pose):
        for tube, tip, slide in tubes:
            mat = tip.matrix_world
            direction = mat.to_3x3() @ Vector((0, 1, 0))
            assert direction.x * side > 0 and direction.y > 0
            for x, z in ((0, 0), (0.47, 0), (-0.47, 0), (0, 0.47), (0, -0.47)):
                hit = scene.ray_cast(
                    dg, mat @ Vector((x, 0.01, z)), direction, distance=180
                )
                assert not hit[0], (pose, tip.name, hit[4])
        live = {o: shape(o) for o in moving}
        for o, t in live.items():
            for other, b in fixed.items():
                if o.name.startswith("AC pivot boot") and other.name.startswith(
                    "AC receiver"
                ):
                    continue
                assert not t.overlap(b), (pose, tag, o.name, other.name)
            for tube, _, _ in tubes:
                if o != tube:
                    assert not t.overlap(live[tube]), (pose, o.name, tube.name)

    return yaw, pitch, tubes, check


mounts = [
    (side, setup(side, station)) for side in [-1, 1] for station in ("Fore", "Aft")
]
start = {o: o.matrix_world.copy() for o in scene.objects if o.name.startswith("AC ")}


def shots(slide):
    label = slide.name.replace("recoil ", "")
    frames = sorted(
        m.frame for m in scene.timeline_markers if m.name.split(".")[0] == label
    )
    assert len(frames) == 3 and frames == [frames[0] + i * 12 for i in range(3)]
    return frames


bursts = {}
for _, (_, _, tubes, _) in mounts:
    upper, lower = [t[2] for t in tubes]
    bursts[upper], bursts[lower] = shots(upper), shots(lower)
    assert bursts[upper][0] + 6 == bursts[lower][0]

for frame in range(1, 122):
    scene.frame_set(frame)
    for side, (yaw, pitch, tubes, check) in mounts:
        check(frame)
        for _, tip, slide in tubes:
            assert -0.246 <= slide.location.y <= 0.001
            if frame - 1 in bursts[slide]:
                assert abs(slide.location.y + 0.245) < 0.001
            if not any(f < frame < f + 8 for f in bursts[slide]):
                assert abs(slide.location.y) < 0.001
assert all(o.matrix_world == m for o, m in start.items())
for side, (yaw, pitch, tubes, check) in mounts:
    for theta in [atan(0.083), radians(10), radians(20), radians(30)]:
        for phi in [-12, -6, 0, 6, 12]:
            yaw.rotation_euler.z = -side * theta
            pitch.rotation_euler.x = radians(phi)
            for shift in (0, -0.245):
                for _, _, slide in tubes:
                    slide.location.y = shift
                bpy.context.view_layer.update()
                expected = Vector(
                    (
                        side * sin(theta) * cos(radians(phi)),
                        cos(theta) * cos(radians(phi)),
                        sin(radians(phi)),
                    )
                )
                assert (
                    pitch.matrix_world.to_3x3() @ Vector((0, 1, 0)) - expected
                ).length < 0.001
                check((theta, phi, shift))
    scene.frame_set(1)
print("Four twins clear at 121 frames and 160 additional aim/recoil combinations")
