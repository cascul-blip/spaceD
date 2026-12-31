"""Export actual island seams as a transparent layer for Krita."""
from pathlib import Path

import bpy
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).resolve() == root / "akizuki_uv.blend"
size = 8192
image = Image.new("LA", (size, size), (0, 0))
draw = ImageDraw.Draw(image)
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    mesh = obj.data
    uv = mesh.uv_layers["Akizuki"].data
    for face in mesh.polygons:
        for i in face.loop_indices:
            if mesh.edges[mesh.loops[i].edge_index].use_seam:
                j = face.loop_start + (i + 1 - face.loop_start) % face.loop_total
                points = [(uv[k].uv.x * size, (1 - uv[k].uv.y) * size) for k in (i, j)]
                draw.line(points, (0, 255))
assert image.getbbox()
image.save(root / "akizuki_uv_guide.png")
