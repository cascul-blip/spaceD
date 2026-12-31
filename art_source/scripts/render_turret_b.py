"""Render stills, orthographic review images or the five-second Turret B loop."""

import bpy
import sys
from pathlib import Path
from mathutils import Vector

s = bpy.context.scene
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"
options = sys.argv[sys.argv.index("--") + 1 :]


def render(name, w, h, samples):
    s.cycles.samples = samples
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(doc / name)
    bpy.ops.render.render(write_still=True)


if "pairs" in options:
    for view in ["Port", "Bow", "Plan", "Stern", "Ventral", "Starboard", "Overview"]:
        s.camera = s.objects[view]
        w, h = (600, 900) if view in ("Bow", "Stern") else (1200, 600)
        render(
            "assembly-" + view.lower() + ".png", w, h, 6 if view != "Overview" else 24
        )
s.camera = s.objects["Turret B"]
if "isolated" in options:
    assembly = set(bpy.data.collections["06   Turret B"].objects)
    for ob in s.objects:
        if ob.type == "MESH" and ob not in assembly:
            ob.hide_render = True
if "still" in options:
    render("turret-b.png", 1600, 800, 24)
if "clip" in options or "quick" in options:
    aim = Vector((-2, 10, 17.6))
    s.camera.location = aim + Vector((-50, 19, 21))
    s.camera.rotation_euler = (
        (aim - s.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.camera.data.ortho_scale = 33
    s.render.dither_intensity = 0
    s.render.use_persistent_data = True
    s.cycles.use_animated_seed = False
    s.cycles.max_bounces = 1
    for f in ([1, 41, 44] if "quick" in options else range(1, 121)):
        s.frame_set(f)
        render("/tmp/ak-final-%03d.png" % f, 896, 504, 4)
