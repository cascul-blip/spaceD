"""Install A in the B-stage master, retaining B's geometry and independent actions."""

from pathlib import Path
from math import radians
import bpy
from mathutils import Vector

scene = bpy.context.scene
scene.frame_set(1)
src = bpy.data.collections["06   Turret B"]
dst = bpy.data.collections["06   Turret A"]
assert "B socket" in src.objects and {ob.name for ob in dst.objects} == {
    "A traverse",
    "A elevation",
    "Barbette",
    "Gunhouse",
    "A tube",
    *("A tube.%03d" % i for i in range(1, 6)),
}
for ob in list(dst.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

# Flatten the dark foredeck under A without moving the ivory bow or B's plinth.
deck = scene.objects["Dorsal trench"]
for v in deck.data.vertices:
    pos = deck.matrix_world @ v.co
    if pos.z > 6.9:
        v.co.z += 6.5 - pos.z
deck.data.update()

copies = {}
for original in src.objects:
    clone = original.copy()
    clone.name = "A " + original.name.removeprefix("B ")
    clone.animation_data_clear()
    dst.objects.link(clone)
    copies[original] = clone
for original, clone in copies.items():
    clone.parent = copies.get(original.parent)
scene.objects["A socket"].location = (0, 35, 6.5)


def animate(name, path, index, keys):
    control = scene.objects["A " + name]
    for f, value in keys:
        getattr(control, path)[index] = value
        control.keyframe_insert(data_path=path, index=index, frame=f)
    control.animation_data.action.name = "A / " + name


# Diverging aim demonstrates separate controls while keeping B's line of fire clear.
for name, i, deg in [("traverse", 2, -21), ("elevation", 0, 12)]:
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
for label, f in [("Starboard", 34), ("Port", 50)]:
    animate(
        "recoil " + label,
        "location",
        1,
        [(1, 0), (f, 0), (f + 2, -1.27), (f + 5, -1.15), (f + 17, 0), (121, 0)],
    )
    scene.timeline_markers.new("A " + label, frame=f)
    scene.timeline_markers[label].name = "B " + label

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


camera("Turret A", (0, 41, 10.4), (-44, 30, 17), 32)
scene.camera = camera("Dorsal pair", (0, 26, 13), (-64, 29, 28), 63)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(Path(__file__).resolve().parents[2] / "art_source/akizuki.blend"),
    compress=True,
)
