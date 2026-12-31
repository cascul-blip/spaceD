"""Install Akizuki's four flank twins after the heavy battery."""

import bpy, bmesh, sys
from math import radians, atan, cos
from mathutils import Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import tools, steel, edge, dark, black, amber, blued

sys.path.pop(0)
s = bpy.context.scene
s.frame_set(1)
old = bpy.data.collections["05   Bow battery"]
parts = [o for o in old.objects if o.name.startswith(("Light barrel", "Light mantlet"))]
assert len(parts) == 12 and "Heavy muzzle Port" in s.objects
for ob in parts:
    bpy.data.objects.remove(ob, do_unlink=True)
group = bpy.data.collections.new("05   Autocannons")
s.collection.children.link(group)
node, turn, block = tools(group)
toe = atan(0.083)
length = 8.1 / cos(toe)


def track(ob, i, lo, hi, home, goal, delay):
    limit = ob.constraints.new("LIMIT_ROTATION")
    limit.owner_space = "LOCAL"
    axis = "xyz"[i]
    setattr(limit, "use_limit_" + axis, True)
    setattr(limit, "min_" + axis, lo)
    setattr(limit, "max_" + axis, hi)
    for f, v in [
        (1, home),
        (6 + delay, home),
        (25 + delay, goal),
        (76 + delay, goal),
        (110 + delay, home),
        (121, home),
    ]:
        ob.rotation_euler[i] = v
        ob.keyframe_insert(data_path="rotation_euler", index=i, frame=f)


# Recess the leading shoulder of each aft skirt around the fixed receiver.
# Cut parallel to its raked leading edge so the rest of the plate stays intact.
skirts = [
    o
    for o in s.objects
    if o.name.startswith("Chin skirt") and -57 < o.matrix_world.translation.y < -50
]
assert len(skirts) == 2
for ob in skirts:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    for cut in (-57.4, -60.0):
        bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            plane_co=(0, cut, 0),
            plane_no=(0, 1, 0.48),
            dist=0.0001,
        )
    leading = [v for v in bm.verts if v.co.y + 0.48 * v.co.z > -58 and abs(v.co.x) > 15]
    assert len(leading) == 4
    for v in leading:
        v.co.x -= (1 if v.co.x > 0 else -1) * (1.62 if abs(v.co.x) > 16 else 1.65)
        v.co.z -= 1.55
        v.co.y += 0.744
    bm.transform(ob.matrix_world.inverted())
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

for side, flank in [(-1, "Port"), (1, "Starboard")]:
    for st, z, station, delay in [(57, -11.1, "Fore", 0), (137, -8.55, "Aft", 5)]:
        tag = "AC " + flank + " " + station + " "
        delay += 2 if side == 1 else 0
        base = node(tag + "socket", None, (side * 16.38, 91.9 - st, z))
        yaw = node(tag + "traverse", base, (0, 0, 0))
        pitch = node(tag + "elevation", yaw, (0, 0, 0))
        angles = sorted([-side * toe, -side * radians(30)])
        track(yaw, 2, *angles, -side * toe, -side * radians(18 + delay), delay)
        track(
            pitch,
            0,
            radians(-12),
            radians(12),
            0,
            radians(8 if st == 57 else -9),
            delay,
        )
        # The inboard half of the armored receiver seats in the machinery belt.
        block("AC seat", base, -1.28 * side, 3.6, 0, 1.9, 5.9, 2.44, dark, 0.28)
        drum = turn(
            "AC receiver",
            base,
            [
                (0, 0.025, black),
                (0, 1.28, steel),
                (0.22, 1.51, dark),
                (0.53, 1.52, steel),
                (0.64, 1.57, steel),
                (4.66, 1.57, dark),
                (4.8, 1.52, blued),
                (5.9, 1.52, steel),
                (6.5, 1.34, dark),
                (6.5, 0.025, black),
            ],
            48,
        )
        drum.location.x = -0.54 * side
        for d in (1.04, 4.32, 5.88):
            ring = turn(
                "AC receiver band",
                base,
                [
                    (d, 1.44, steel),
                    (d, 1.61, edge),
                    (d + 0.13, 1.61, blued),
                    (d + 0.19, 1.44, dark),
                ],
                48,
            )
            ring.location.x = -0.54 * side
        for n, x, d, w, l, h, m, b in [
            ("Hatch", 0.91, 2.73, 0.37, 2.92, 1.86, steel, 0.15),
            ("Recess", 1.10, 2.73, 0.07, 2.12, 0.66, dark, 0.03),
            ("Window", 1.14, 2.73, 0.04, 1.51, 0.37, black, 0.015),
        ]:
            block("AC " + n, base, x * side, d, 0, w, l, h, m, b)
        for i in (-1, 0, 1):
            block(
                "AC index",
                base,
                1.16 * side,
                2.73 + i * 0.45,
                0,
                0.05,
                0.33,
                0.22,
                amber,
                0.018,
            )
        for h in (-0.6, 0.6):
            for d in (1.61, 3.85):
                block("AC latch", base, 1.1 * side, d, h, 0.095, 0.22, 0.18, edge, 0.03)
        # Short flexible bearing crosses the receiver face. Sleeves stop before the sliding tubes.
        block("AC pivot boot", pitch, 0, -0.14, 0, 1.23, 1.04, 2.28, dark, 0.27)
        for tube, dz, phase in [("Upper", 0.56, 0), ("Lower", -0.56, 6)]:
            guide = turn(
                "AC sleeve",
                pitch,
                [
                    (-0.54, 0.416, blued),
                    (-0.54, 0.535, steel),
                    (-1.17, 0.535, dark),
                    (-1.27, 0.522, steel),
                    (-1.49, 0.522, edge),
                    (-1.56, 0.48, blued),
                    (-1.56, 0.416, black),
                ],
                40,
            )
            guide.location.z = dz
            slide = node(tag + "recoil " + tube, pitch, (0, 0, dz))
            tip = node(tag + "muzzle " + tube, slide, (0, length, 0))
            tip.empty_display_type = "ARROWS"
            turn(
                tag + "barrel " + tube,
                slide,
                [
                    (-0.98, 0.38, blued),
                    (-2.12, 0.38, edge),
                    (-2.22, 0.425, steel),
                    (-5.12, 0.425, dark),
                    (-5.2, 0.41, edge),
                    (-5.27, 0.425, steel),
                    (-6.91, 0.425, dark),
                    (-7.01, 0.425, blued),
                    (-7.09, 0.47, steel),
                    (-length + 0.09, 0.47, edge),
                    (-length, 0.436, edge),
                    (-length, 0.322, black),
                    (-length + 0.16, 0.293, black),
                    (-0.98, 0.293, dark),
                ],
                40,
            )
            keys = [(1, 0)]
            for f in range(30 + phase + delay, 66 + phase + delay, 12):
                keys.extend([(f, 0), (f + 1, -0.245), (f + 3, -0.19), (f + 8, 0)])
                s.timeline_markers.new(tag + tube, frame=f)
            for f, v in keys + [(121, 0)]:
                slide.location.y = v
                slide.keyframe_insert(data_path="location", index=1, frame=f)
s.frame_set(1)
for n, st, z in [("Forward autocannon", 57, -11.1), ("Aft autocannon", 137, -8.55)]:
    cam = s.objects["Heavy battery"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = n
    s.objects["Heavy battery"].users_collection[0].objects.link(cam)
    offset = Vector((-38, 19, -9))
    cam.location = Vector((-16.7, 92.6 - st, z)) + offset
    cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 17
s.camera = s.objects["Forward autocannon"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
