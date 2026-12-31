"""Render the point-defense and the six ship views."""

import bpy
import sys
from pathlib import Path

s = bpy.context.scene
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"


def render(camera, file, w, h, samples):
    s.camera = s.objects[camera]
    s.cycles.samples = samples
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(doc / file)
    bpy.ops.render.render(write_still=True)


if "stills" in sys.argv or "waist" in sys.argv:
    s.frame_set(1)
if "stills" in sys.argv:
    render("PD Fore", "point-defense.png", 1440, 810, 12)
    render("PD Aft", "pd-aft.png", 1200, 675, 10)
if {"stills", "waist", "platforms"}.intersection(sys.argv):
    # Show both bases and the edges of the bridge platforms in plan.
    plan = s.objects["Plan"]
    center, scale = plan.location.copy(), plan.data.ortho_scale
    rotation = plan.rotation_euler.copy()
    plan.rotation_euler = (0, 0, 0)
    plan.location.y = -6
    plan.data.ortho_scale = 34
    render("Plan", "pd-platforms.png", 1440, 720, 8)
    plan.location, plan.data.ortho_scale = center, scale
    plan.rotation_euler = rotation
if "stills" in sys.argv or "waist" in sys.argv:
    render("PD Waist", "pd-waist.png", 1200, 675, 10)
    for view in ["Port", "Starboard", "Bow", "Stern", "Plan", "Ventral"]:
        w, h = (600, 900) if view in ("Bow", "Stern") else (1200, 600)
        render(view, "pd-" + view.lower() + ".png", w, h, 6)
if "preview" in sys.argv or "clip" in sys.argv:
    s.render.dither_intensity = 0
    s.render.use_persistent_data = True
    s.cycles.use_animated_seed = False
    s.cycles.max_bounces = 1
    preview = "preview" in sys.argv
    for frame in ([1, 28, 69] if preview else range(1, 121)):
        s.frame_set(frame)
        render(
            "PD Fore",
            "/tmp/ak-pd-%03d.png" % frame,
            960,
            540,
            2 if preview else 3,
        )
