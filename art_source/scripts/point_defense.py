"""Replace the six PD markers on the autocannon-stage Akizuki master."""

import bpy, sys
from math import radians, pi, cos, sin
from mathutils import Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from battery_parts import tools, steel, edge, dark, black, amber, white, blued

sys.path.pop(0)
s = bpy.context.scene
s.frame_set(1)
old = bpy.data.collections["05   Bow battery"]
markers = [o for o in old.objects if o.name.startswith("PD placeholder")]
assert len(markers) == 6 and "AC Port Fore socket" in s.objects
for o in markers:
    bpy.data.objects.remove(o, do_unlink=True)
group = bpy.data.collections.new("05   Point defense")
s.collection.children.link(group)
node, turn, block = tools(group)


# Turn a stepped profile about a local axis. Center the part on its own
# axis before rotating it so the same profile works for bearings and optics.
def lathe(label, parent, profile, axis="Y", offset=(0, 0, 0), segments=40):
    obj = turn(label, parent, [(-y, r, c) for y, r, c in profile], segments)
    if axis == "Z":
        obj.rotation_euler.x = pi / 2
    if axis == "X":
        obj.rotation_euler.z = -pi / 2
    obj.location = obj.rotation_euler.to_matrix() @ obj.location + Vector(offset)
    return obj


def build():
    base = node("socket", None, (0, 0, 0))
    lathe(
        "Seat",
        base,
        [
            (-0.08, 0.02, dark),
            (-0.08, 1.26, steel),
            (0.05, 1.26, edge),
            (0.14, 1.17, dark),
            (0.18, 1.17, black),
            (0.18, 0.02, black),
        ],
        "Z",
    )
    yaw = node("traverse", base, (0, 0, 0))
    lathe(
        "Race",
        yaw,
        [
            (0.18, 0.03, dark),
            (0.18, 1.08, blued),
            (0.26, 1.08, edge),
            (0.29, 1.08, steel),
            (0.39, 0.98, dark),
            (0.39, 0.03, black),
        ],
        "Z",
    )
    for i in range(12):
        a = i * pi / 6
        o = block(
            "Index",
            yaw,
            1.076 * sin(a),
            -1.076 * cos(a),
            0.22,
            0.115,
            0.025,
            0.047,
            amber if i % 3 == 0 else edge,
            0.008,
        )
        o.rotation_euler.z = -a
    pitch = node("elevation", yaw, (0, 0, 1.47))
    # Trunnion and paired ceramic side shields
    lathe(
        "Axle",
        pitch,
        [
            (-0.87, 0.01, steel),
            (-0.87, 0.28, steel),
            (0.87, 0.28, steel),
            (0.87, 0.01, dark),
        ],
        "X",
    )
    for side in [-1, 1]:
        block("Fork", yaw, side * 0.8, 0, 1.01, 0.35, 1.25, 1.43, steel, 0.14)
        block("Cheek", yaw, side * 0.9, 0.055, 1.26, 0.46, 1.62, 1.46, white, 0.205)
        block("Lower guard", yaw, side * 0.88, 0.02, 0.61, 0.44, 1.48, 0.35, edge, 0.11)
        for j in range(3):
            vent = block(
                "Vent",
                yaw,
                side * 1.134,
                0.46 - 0.155 * j,
                0.91,
                0.024,
                0.07,
                0.285,
                dark,
                0.011,
            )
            vent.rotation_euler.x = -0.32
        lathe(
            "Pivot cap",
            yaw,
            [
                (side * v, r, c)
                for v, r, c in [
                    (1.08, 0.018, dark),
                    (1.08, 0.358, dark),
                    (1.17, 0.358, edge),
                    (1.20, 0.294, blued),
                    (1.21, 0.225, steel),
                    (1.226, 0.182, edge),
                    (1.226, 0.018, steel),
                ]
            ],
            "X",
            (0, 0, 1.47),
        )
        block("Witness", yaw, side * 1.23, 0, 1.47, 0.018, 0.22, 0.045, amber, 0.006)
    block("Cradle", pitch, 0, 0.01, 0, 1.12, 1.28, 1.12, dark, 0.19)
    block("Sight hood", pitch, 0, 0.02, 0.62, 0.96, 0.85, 0.32, edge, 0.093)
    block("Sight bezel", pitch, 0, -0.4, 0.62, 0.82, 0.095, 0.254, black, 0.04)
    for x, r in [(-0.24, 0.064), (0, 0.102), (0.24, 0.064)]:
        lathe(
            "Optic",
            pitch,
            [
                (0.435, 0.003, black),
                (0.435, r, steel),
                (0.469, r, edge),
                (0.483, r * 0.78, amber),
                (0.483, 0.003, amber),
            ],
            offset=(x, 0, 0.62),
            segments=24,
        )
    lathe(
        "Spindle",
        pitch,
        [
            (0.51, 0.02, dark),
            (0.51, 0.54, steel),
            (0.68, 0.54, edge),
            (0.76, 0.48, black),
            (0.76, 0.02, black),
        ],
    )
    rotor = node("rotor", pitch, (0, 0, 0))
    lathe(
        "Drive",
        rotor,
        [
            (0.76, 0.01, dark),
            (0.76, 0.43, blued),
            (0.945, 0.43, edge),
            (0.99, 0.397, steel),
            (0.99, 0.01, black),
        ],
    )
    for i in range(3):
        a = i * 2 * pi / 3
        x, z = 0.238 * sin(a), 0.238 * cos(a)
        lathe(
            "Tube",
            rotor,
            [
                (0.96, 0.129, blued),
                (1.25, 0.129, steel),
                (1.28, 0.143, steel),
                (1.43, 0.143, blued),
                (1.47, 0.128, blued),
                (2.53, 0.128, steel),
                (2.57, 0.148, steel),
                (2.91, 0.148, edge),
                (2.95, 0.135, edge),
                (2.95, 0.095, black),
                (0.96, 0.095, dark),
            ],
            offset=(x, 0, z),
            segments=24,
        )
        node("muzzle " + str(i + 1), rotor, (x, 2.95, z)).empty_display_type = "ARROWS"
    for y in (1.34, 2.65):
        lathe(
            "Clamp",
            rotor,
            [
                (y, 0.37, steel),
                (y, 0.418, blued),
                (y + 0.095, 0.418, edge),
                (y + 0.13, 0.399, steel),
                (y + 0.13, 0.37, black),
            ],
        )
    for o in group.objects:
        if o.type == "EMPTY":
            o.empty_display_size = 0.2


def motion(control, axis, keys, limits=None):
    if limits:
        limit = control.constraints.new("LIMIT_ROTATION")
        limit.owner_space = "LOCAL"
        letter = "xyz"[axis]
        setattr(limit, "use_limit_" + letter, True)
        for field, value in zip(("min_", "max_"), sorted(limits)):
            setattr(limit, field + letter, radians(value))
    for frame, value in keys:
        control.rotation_euler[axis] = radians(value)
        control.keyframe_insert(data_path="rotation_euler", index=axis, frame=frame)
    control.animation_data.action.name = control.name


build()
prototype = list(group.objects)
names = {o: o.name for o in prototype}
for i, (station, d, x, height, depth, home) in enumerate(
    [
        ("Fore", 35, 6, 6.44, 1.64, 25),
        ("Waist", 98.52, 11, 10.32, 0.62, 60),
        ("Aft", 150, 10, 10.49, 0.6, 148),
    ]
):
    for side, flank in [(-1, "Port"), (1, "Starboard")]:
        tag = "PD " + flank + " " + station + " "
        copies = {}
        for o in prototype:
            new = o if not i and side == -1 else o.copy()
            if new != o:
                new.animation_data_clear()
                new.constraints.clear()
                group.objects.link(new)
            new.name = tag + names[o]
            copies[o] = new
        for o, new in copies.items():
            new.parent = copies.get(o.parent)
        base, yaw, pitch, rotor = [
            s.objects[tag + k] for k in ("socket", "traverse", "elevation", "rotor")
        ]
        base.location = (side * x, 90 - d, height)
        block(tag + "pedestal", base, 0, 0, -depth / 2, 2.74, 2.86, depth, dark, 0.19)
        delay = 2 * i + int(side > 0) * 2
        # Cover two crossing targets before returning to the parked heading.
        low, high = [(18, 90), (25, 150), (38, 170)][i]
        first, second = [(83, 37), (125, 55), (88, 152)][i]
        frames = (
            1,
            6 + delay,
            19 + delay,
            39 + delay,
            54 + delay,
            80 + delay,
            105 + delay,
            121,
        )
        motion(
            yaw,
            2,
            [
                (f, -side * v)
                for f, v in zip(
                    frames,
                    (home, home, first, first + 7, second, second + 9, home, home),
                )
            ],
            [-side * low, -side * high],
        )
        motion(
            pitch,
            0,
            list(
                zip(
                    frames, (5, 5, 26 + i * 5, 32 + i * 5, 12 + i * 2, 18 + i * 2, 5, 5)
                )
            ),
            [0, 75],
        )
        motion(
            rotor,
            1,
            [
                (1, 0),
                (19 + delay, 0),
                (39 + delay, 720),
                (54 + delay, 720),
                (80 + delay, 1800),
                (121, 1800),
            ],
        )
        for f in (19, 54):
            s.timeline_markers.new(tag + "burst", frame=f + delay)
    cam = s.objects["Forward autocannon"].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = "PD " + station
    s.objects["Forward autocannon"].users_collection[0].objects.link(cam)
    offset = Vector((-36, 6 if i == 0 else (17 if i == 1 else -10), 16))
    cam.location = (
        Vector((-x - 0.55, 90 - d + (0.44 if i != 2 else -0.45), height + 1.38))
        + offset
    )
    cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 7.55
s.frame_set(1)
s.camera = s.objects["PD Fore"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[1] / "akizuki.blend"), compress=True
)
