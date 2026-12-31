"""Build the exterior comparison and fleet-size contact sheet from existing renders."""

from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab import rl_config
from reportlab.lib.utils import ImageReader

root = Path(__file__).resolve().parents[2] / "docs/models/akizuki"
navy = "#101b28"
ivory = "#f7f2e6"
amber = "#ffb856"


def fleet():
    board = Image.new("RGB", (1000, 830), navy)
    draw = ImageDraw.Draw(board)

    def label(x, y, s, size=16, color=ivory):
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        draw.text((x, y), s, font=font, fill=color)

    label(
        35,
        25,
        "FF-01   /   AKIZUKI                                     FLEET DISTANCE",
        23,
    )
    label(35, 80, "LENGTH", 14, amber)
    for x, name, span in [(145, "port", 185.44), (570, "plan", 186.96)]:
        label(x, 80, "PORT" if name == "port" else "DORSAL", 14, amber)
        source = Image.open(root / f"prow-{name}.png").convert("RGB")
        for y, length in [(200, 320), (350, 180), (450, 96), (523, 48)]:
            label(35, y - 10, f"{length} px")
            width = round(length * span / 180)
            tile = source.resize((width, round(width / 2)), Image.Resampling.LANCZOS)
            board.paste(tile, (x + 180 - width // 2, y - tile.height // 2))
    label(
        35,
        590,
        "SILHOUETTES    /    Equal frame sizes, independent ship scales",
        16,
        amber,
    )
    for i, name in enumerate(["akizuki", "hotaru", "kagero", "inazuma"]):
        src = (
            root.parent
            / name
            / ("prow-overview.png" if i == 0 else "assembly-overview.png")
        )
        tile = Image.open(src).convert("L")
        tile.thumbnail((220, 135), Image.Resampling.LANCZOS)
        x = 35 + 238 * i
        board.paste(tile, (x, 700 - tile.height // 2))
        label(x, 780, name.capitalize())
    board.save(root / "fleet-readability.png")


views = [
    (
        "Port",
        "The bow has a straight lower edge. Both guns share one profile, with a dark gap above the barrels.",
        "The aft masts overlap here. Check the bow view for separation.",
    ),
    (
        "Starboard",
        "The paired stripes and stars follow the flank. Vents replace the painted cross braces.",
        "Keep the vents. Use panel seams and wear to break up the large ivory plates.",
    ),
    (
        "Dorsal",
        "The profile sets the A and B pivots at 55 and 86 m from the nose, slightly aft of the painted plan.",
        "Restore surface detail between the mounts and along the bridge channels when texturing.",
    ),
    (
        "Ventral",
        "Turret C sits below the keel and its barrels point forward. The study has a busier central machinery strip.",
        "Use the dark keel strip for baked grilles and amber service lights.",
    ),
    (
        "Bow",
        "The two heavy guns separate cleanly. B clears A at rest. The flank insignia recede behind the shoulders.",
        "Keep the flank markings in place. Independent gun elevations need a firing animation check.",
    ),
    (
        "Stern",
        "The exhausts sit higher relative to the keel than in the painting. The model follows the side profiles.",
        "Keep the axes 15 m apart. Check cyan emission at distance before changing the nozzle shapes.",
    ),
    (
        "Aft",
        "The model exposes 18 m of each engine beyond the armor. The painting wraps the housings almost to the rim.",
        "The exposed jackets follow the side studies. Preserve their stepped outline in the game mesh.",
    ),
]


def comparison():
    rl_config.useA85 = False
    pdf = Canvas(str(root / "exterior-review.pdf"), pagesize=(1280, 800), invariant=1)
    pdf.setTitle("FF-01 Akizuki | Exterior review")

    def label(x, y, s, size=17, color=ivory):
        pdf.setFillColor(color)
        pdf.setFont("Helvetica-Bold", size)
        pdf.drawString(x, y, s)

    for n, (name, detail, action) in enumerate(views, 1):
        key = name.lower()
        end = key in ("bow", "stern")
        render = {"aft": "review-aft", "dorsal": "prow-plan"}.get(key, "prow-" + key)
        pdf.setFillColor(navy)
        pdf.rect(0, 0, 1280, 800, fill=1, stroke=0)
        label(40, 750, "FF-01    /    AKIZUKI      +      " + name.upper(), 24)
        label(1160, 750, f"0{n}   /   07", 16, amber)
        for i, file in enumerate([key + "-study", render]):
            x = 40 + i * 610
            label(x, 701, ["REFERENCE PAINTING", "BLENDER MASTER"][i], 14, amber)
            img = Image.open(root / (file + ".png")).convert("RGB")
            scale = min(590 / img.width, 530 / img.height)
            if end and not i:
                scale *= (35 / 54) / (800 / 1024)
            w, h = img.width * scale, img.height * scale
            data = BytesIO()
            img.save(data, "JPEG", quality=94)
            pdf.drawImage(ImageReader(data), x + (590 - w) / 2, 420 - h / 2, w, h)
        label(40, 114, detail)
        label(40, 81, action)
        label(
            40,
            32,
            (
                "Different viewpoints   /   Shape comparison only"
                if key == "aft"
                else (
                    "Approximate beam match   /   35 m shoulder span"
                    if end
                    else "Longitudinal registration   /   180 m from bow to drive exits"
                )
            ),
            14,
            amber,
        )
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    fleet()
    comparison()
