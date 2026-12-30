from pathlib import Path
from math import radians, sin, cos
import sys
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
hotaru = "Hotaru" in bpy.context.scene.objects
out = root / "docs/models" / ("hotaru" if hotaru else "tsubame")
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 2
scene.cycles.sample_clamp_indirect = 1.5
scene.cycles.use_denoising = False
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (0.24, 0.3, 0.42)
scene.render.film_transparent = True
scene.use_nodes = True
tree = scene.node_tree
tree.nodes.clear()


def node(t):
    return tree.nodes.new("CompositorNode" + t)


layers = node("RLayers")
over = node("AlphaOver")
over.inputs[1].default_value = (0.017, 0.025, 0.047, 1)
tree.links.new(layers.outputs["Image"], over.inputs[2])
glow = node("Glare")
glow.glare_type = "FOG_GLOW"
glow.quality = "HIGH"
glow.threshold = 2
glow.size = 7
tree.links.new(over.outputs[0], glow.inputs[0])
tree.links.new(glow.outputs[0], node("Composite").inputs[0])


def aim(o, xyz):
    o.location = xyz
    o.rotation_euler = (-Vector(xyz)).to_track_quat("-Z", "Y").to_euler()


for pos, power, size, color in [
    ((8, 3, 13), 3700, 9, (1, 0.93, 0.82)),
    ((-9, -8, 6), 2800, 6, (0.55, 0.76, 1)),
    ((-3, 8, -8), 1250, 7, (0.8, 0.85, 1)),
    ((2, -10, 1), 900, 4, (1, 0.55, 0.31)),
]:
    bpy.ops.object.light_add(type="AREA")
    light = bpy.context.object
    aim(light, Vector(pos) * (3 if hotaru else 1))
    light.data.energy = power * (9 if hotaru else 1)
    light.data.size = size * (3 if hotaru else 1)
    light.data.color = color
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"


def render(name, pos, scale, w, h, target=(0, 0, 0)):
    aim(cam, pos)
    cam.location += Vector(target)
    cam.data.ortho_scale = scale
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = str(out / name)
    bpy.ops.render.render(write_still=True)


def render_claw(frame, name, w, h):
    # Follow the port wrist and isolate the arm from the chute.
    arm = set(scene.objects["Shoulder_Port"].children_recursive)
    for part in scene.objects:
        if part.type == "MESH" and part not in arm:
            part.hide_render = True
    scene.frame_set(frame)
    wrist = scene.objects["Wrist_Port"].matrix_world
    target = wrist @ Vector((0, 3.6, 0))
    render(name, (-110, 26, 13), 12.5, w, h, target)


if hotaru:
    if "claw" in sys.argv:
        scene.cycles.samples = 6
        for i in range(64):
            render_claw(2*i+1, f"claw/{i:03}", 560, 420)
    elif "chute" in sys.argv:
        scene.cycles.samples = 18
        for side in ("Port", "Starboard"):
            for part in scene.objects["Shoulder_" + side].children_recursive:
                part.hide_render = True
        render("chute", (-110, 0, 0), 72, 1440, 580, (0, 0, 4))
    elif "intake" in sys.argv:
        scene.cycles.samples = 5
        for i in range(0, 128, 2):
            scene.frame_set(i+1)
            render(f"intake/{i//2:03}", (-37, 130, 22), 57, 720, 440, (0, 0, 2))
    elif "spin" in sys.argv:
        scene.cycles.samples = 4
        for i in range(128):
            scene.frame_set(i+1)
            a = radians(-105 + i * 360 / 128)
            render(f"frames/{i:03}", (-120 * sin(a), 120 * cos(a), 57), 83, 720, 720)
    else:
        scene.cycles.samples = 18
        if "test" in sys.argv:
            scene.cycles.samples = 3
            scene.render.resolution_percentage = 50
            out = Path("/tmp")
        scene.frame_set(52)
        render("perspective", (-78, 109, 57), 81, 1500, 1000)
        render("front", (0, 130, 0), 43, 1400, 1000, (0, 0, 4))
        render("rear", (0, -130, 0), 43, 1400, 1000, (0, 0, 4))
        render("top", (0, 0, 105), 79, 1200, 1200)
        render("side", (-110, 0, 0), 79, 1440, 650, (0, 0, 4))
        scene.frame_set(26)
        render("closed", (-37, 130, 22), 57, 1400, 850, (0, 0, 2))
        scene.frame_set(111)
        render("profile", (-110, 0, 0), 72, 1440, 580, (0, 0, 4))
        render("unload", (-85, -105, 85), 76, 1400, 980)
        for frame, name in [(1, "claw_closed"), (48, "claw_open")]:
            render_claw(frame, name, 1120, 840)
elif "spin" in sys.argv:
    scene.cycles.samples = 5
    for i in range(96):
        a = radians(52 + i * 360 / 96)
        render(f"frames/{i:03}", (-40 * sin(a), 40 * cos(a), 22), 25, 720, 720)
elif "test" in sys.argv:
    render("test", (-15, 17, 14), 25, 900, 630)
else:
    cam.data.type = "PERSP"
    cam.data.lens = 56
    render("perspective", (-22, 25, 21), 25, 1600, 1120)
    cam.data.type = "ORTHO"
    render("top", (0, 0, 25), 24, 1400, 1400)
    render("side", (-25, 0, 0), 24, 1400, 500)
    render("front", (0, 25, 0), 16, 1400, 560)
    render("rear", (0, -25, 0), 16, 1400, 560)
