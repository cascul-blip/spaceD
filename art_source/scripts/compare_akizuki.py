"""Pair the original paintings and current renders without stretching either."""

from pathlib import Path

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

rl_config.useA85 = 0
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"
pdf = Canvas(str(doc / "orthographic-review.pdf"), pagesize=(1000, 1120))
pdf.setTitle("FF-01 Akizuki / Orthographic review")


def label(x, y, text, size=14, color="#253749"):
    pdf.setFillColor(HexColor(color))
    pdf.setFont("Helvetica-Bold", size)
    pdf.drawString(x, y, text)


for index, (view, note) in enumerate(
    [
        (
            "Port",
            "Straight prow edge and exposed collars. The lower turret extends below the original keel.",
        ),
        (
            "Bow",
            "B clears A by 2.29 m at the muzzle rim. The V above the bow guns frames both heavy barrels.",
        ),
        (
            "Starboard",
            "The rear deck is higher for forward clearance. The near heavy barrel masks its twin.",
        ),
        (
            "Dorsal",
            "Plain recessed panels flank the bridge. The gun spacing exposes both barrels beside the narrow nose.",
        ),
        (
            "Ventral",
            "The keel channel sits between split armor panels. The forward gun spacing follows this view.",
        ),
        (
            "Stern",
            "The approved side elevation sets the engine height. The lower turret adds depth below the hull.",
        ),
    ],
    1,
):
    label(40, 1068, "FF-01   /   AKIZUKI       +       " + view.upper(), 23)
    label(870, 1068, f"0{index}   /   06", 16, "#AE4026")
    end = view in ("Bow", "Stern")
    src = view.lower()
    for i, filename in enumerate(
        [
            src + "-study.png",
            "blockout-" + ("plan" if src == "dorsal" else src) + ".png",
        ]
    ):
        x = 40 + 470 * i if end else 40
        y = 80 if end else 565 - 492 * i
        w = 450 if end else 920
        h = 900 if end else 460
        label(x, y + h + 10, ["REFERENCE", "BLENDER"][i], 13, "#AE4026")
        # End views have different framing. Align by the outer armor width
        # (about 800 of 1024 source pixels, and 35 of 54 m in Blender).
        width = w * (35 / 54) / (800 / 1024) if end and i == 0 else w
        pdf.drawImage(
            str(doc / filename),
            x + (w - width) / 2,
            y,
            width,
            h,
            preserveAspectRatio=True,
        )
    label(40, 32, note)
    pdf.showPage()
pdf.save()
