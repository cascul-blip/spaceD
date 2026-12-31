"""Install inverted C in the A-stage master using the shared twin gun assembly."""

from pathlib import Path
from math import radians
import bpy
from mathutils import Vector

scene = bpy.context.scene
scene.frame_set(1)
src = bpy.data.collections["06   Turret B"]
dst = bpy.data.collections["06   Turret C"]
assert "B socket" in src.objects and {ob.name for ob in dst.objects} == {
    "C traverse",
    "C elevation",
    "Barbette.002",
    "Gunhouse.002",
    "C tube",
    *("C tube.%03d" % i for i in range(1, 6)),
}
for ob in list(dst.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

copies = {}
for original in src.objects:
    clone = original.copy()
    # A half turn about forward swaps local left and right. Keep ship-side labels.
    label = original.name.removeprefix("B ")
    if label.endswith(" Port"):
        label = label.removesuffix(" Port") + " Starboard"
    elif label.endswith(" Starboard"):
        label = label.removesuffix(" Starboard") + " Port"
    clone.name = "C " + label
    clone.animation_data_clear()
    dst.objects.link(clone)
    copies[original] = clone
for original, clone in copies.items():
    clone.parent = copies.get(original.parent)
socket = scene.objects["C socket"]
socket.location = (0, 11, -20)
socket.rotation_euler.y = radians(180)


def animate(name, path, index, keys):
    control = scene.objects["C " + name]
    for f, value in keys:
        getattr(control, path)[index] = value
        control.keyframe_insert(data_path=path, index=index, frame=f)
    control.animation_data.action.name = "C / " + name


# Inverted local axes give port traverse and downward elevation.
for name, i, deg in [("traverse", 2, -19), ("elevation", 0, 18)]:
    animate(
        name,
        "rotation_euler",
        i,
        [
            (1, 0),
            (6 + i * 2, 0),
            (30 + i, radians(deg)),
            (78 + i, radians(deg)),
            (111 + i, 0),
            (121, 0),
        ],
    )
for label, f in [("Port", 38), ("Starboard", 54)]:
    animate(
        "recoil " + label,
        "location",
        1,
        [(1, 0), (f, 0), (f + 2, -1.27), (f + 5, -1.15), (f + 17, 0), (121, 0)],
    )
    scene.timeline_markers.new("C " + label, frame=f)


scene.frame_set(1)
cam = scene.objects["Turret B"]


def camera(name, target, offset, width):
    c = cam.copy()
    c.data = cam.data.copy()
    c.name = c.data.name = name
    cam.users_collection[0].objects.link(c)
    c.location = Vector(target) + Vector(offset)
    c.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    c.data.ortho_scale = width
    return c


scene.camera = camera("Turret C", (0, 17, -24.5), (-60, 24, -16), 36)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[2] / "art_source/akizuki.blend"),
    compress=True,
)
