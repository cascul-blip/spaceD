"""Render a temporary, outward-reading name on both sides of the frigate."""

from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[2]
s = bpy.context.scene
assert (
    Path(bpy.data.filepath).resolve()
    == root / "art_source/akizuki_turret_b_factory.blend"
)
s.frame_set(1)


def lettering(word, font, height, top, material, tracking):
    # Use the font's visible bounds so both scripts have predictable cap heights.
    face = ImageFont.truetype(font, 240)
    canvas = Image.new("L", (4096, 420))
    pen = ImageDraw.Draw(canvas)
    x = 12
    for char in word:
        pen.text((x, 12), char, font=face, fill=255)
        x += face.getlength(char) + tracking
    mask = canvas.crop(canvas.getbbox())
    width = height * mask.width / mask.height
    if word.isascii():
        width = min(13.2, width)
    assert width <= 13.2
    with TemporaryDirectory() as folder:
        file = Path(folder) / "mask.png"
        mask.save(file)
        image = bpy.data.images.load(str(file))
        image.colorspace_settings.name = "Non-Color"
        image.pack()
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if word.isascii():
        shader.inputs["Base Color"].default_value = (0.006, 0.006, 0.006, 1)
    sampler = tree.nodes.new("ShaderNodeTexImage")
    sampler.image = image
    sampler.extension = "EXTEND"
    tree.links.new(sampler.outputs["Color"], shader.inputs["Alpha"])
    # Camera right is -Y on port and +Y on starboard.
    for side in (-1, 1):
        mesh = bpy.data.meshes.new(word)
        plane = bpy.data.objects.new(word, mesh)
        s.collection.objects.link(plane)
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mesh.from_pydata(
            [
                (
                    17.512 * side,
                    27.78 + side * width * (u - 0.5),
                    top - height * (1 - v),
                )
                for u, v in uv
            ],
            [],
            [(0, 1, 2, 3)],
        )
        layer = mesh.uv_layers.new()
        for corner, xy in zip(layer.data, uv):
            corner.uv = xy
        mesh.materials.append(material)


lettering(
    "DAUNTLESS",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    1.98,
    -1.93,
    bpy.data.materials["Recognition lacquer"].copy(),
    9,
)
lettering(
    "不屈",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    1.63,
    -4.43,
    bpy.data.materials["Recognition lacquer"].copy(),
    50,
)
s.camera = s.objects["Broadside"]
s.cycles.samples = 14
s.render.resolution_x = 1320
s.render.resolution_y = 720
for side, label in [(-1, "port"), (1, "starboard")]:
    aim = Vector((side * 17.5, 22, -1))
    s.camera.location = aim + Vector((side * 70, 16, 9))
    s.camera.rotation_euler = (
        (aim - s.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.camera.data.ortho_scale = 38
    s.render.filepath = str(root / "docs/models/akizuki" / f"name-{label}.png")
    bpy.ops.render.render(write_still=True)
