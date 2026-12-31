"""Create a vector silhouette comparison from review_akizuki.py -- project."""

import json
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import reportlab.rl_config as config

config.useA85 = 0
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"
data = json.loads(Path("akizuki-mesh.json").read_text())
c = Canvas(str(doc / "blockout-fit.pdf"), pagesize=(1774, 1060))
c.setTitle("FF-01 Akizuki / silhouette review")
for axis, title, src, scale, x0, y0, note in [
    (
        2,
        "Port elevation",
        "port",
        1722 / 180,
        886,
        363,
        "Turret C extends below the painted keel at 79 m. The paired masts align in profile.",
    ),
    (
        0,
        "Dorsal plan",
        "dorsal",
        1708 / 180,
        886,
        443.5,
        "Both bow barrels clear the sides of the tapered prow. The masts rake directly aft.",
    ),
]:
    shapes = []
    for v, f in data.values():
        for face in f:
            p = Polygon([(x0 - v[i][1] * scale, y0 + v[i][axis] * scale) for i in face])
            if p.area > 0.00001:
                shapes.append(p.buffer(0))
    outline = unary_union(shapes).simplify(0.38)
    c.setFillColor(HexColor("#182534"))
    c.rect(0, 0, 1774, 1060, fill=1, stroke=0)
    c.drawImage(str(doc / (src + "-study.png")), 0, 74, 1774, 887)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 32)
    c.drawString(45, 1000, "FF-01    AKIZUKI   /   " + title)
    c.setFont("Helvetica", 23)
    c.drawString(45, 30, note)
    c.setFillColor(HexColor("#4DE8DB"))
    c.drawRightString(1729, 1000, "TEAL   /   BLENDER MESH OUTLINE      +      180 m")
    c.translate(0, 74)
    for sh in getattr(outline, "geoms", [outline]):
        if sh.area < 1:
            continue
        for ring in [sh.exterior, *sh.interiors]:
            path = c.beginPath()
            path.moveTo(*ring.coords[0])
            for a, b in ring.coords[1:]:
                path.lineTo(a, b)
            path.close()
            for color, w in [("#112F38", 5), ("#21F4EB", 2.7)]:
                c.setStrokeColor(HexColor(color))
                c.setLineWidth(w)
                c.drawPath(path)
    c.showPage()
c.save()
