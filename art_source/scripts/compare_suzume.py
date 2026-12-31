"""Build side-by-side paired orthographic comparison sheets and teal outline overlays for Suzume.

Run from the repository root after build_suzume.py:
    python3 art_source/scripts/compare_suzume.py
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "docs" / "models" / "suzume"


def make_outline_overlay(ref_path: Path, sil_path: Path, out_path: Path, label: str) -> None:
    ref = Image.open(ref_path).convert("RGBA")
    sil = Image.open(sil_path).convert("RGBA")
    w, h = ref.size
    if sil.size != (w, h):
        sil = sil.resize((w, h), Image.NEAREST)
    alpha = sil.split()[3]
    apx = alpha.load()

    # Crisp 2px teal contour along silhouette alpha boundary
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    epx = edge.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if apx[x, y] > 128:
                if (
                    apx[x - 1, y] <= 128
                    or apx[x + 1, y] <= 128
                    or apx[x, y - 1] <= 128
                    or apx[x, y + 1] <= 128
                ):
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if 0 <= x + dx < w and 0 <= y + dy < h:
                                epx[x + dx, y + dy] = (0, 196, 180, 235)

    comp = Image.alpha_composite(ref, edge).convert("RGB")
    draw = ImageDraw.Draw(comp)
    draw.rectangle([10, 10, 310, 38], fill=(22, 26, 32))
    draw.text((18, 18), label, fill=(0, 224, 204))
    comp.save(out_path)
    print(f"Saved overlay: {out_path}")


def make_paired_sheet(out_path: Path, pairs: list[tuple[str, str, str]]) -> None:
    cw, ch = 640, 360
    pad = 12
    hdr = 32
    sheet = Image.new("RGB", (cw * 2 + pad * 3, (ch + hdr) * len(pairs) + pad * (len(pairs) + 1)), (26, 30, 38))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, ref_name, ren_name) in enumerate(pairs):
        y0 = pad + idx * (ch + hdr + pad)
        for col_idx, (col_tag, fname) in enumerate((("REFERENCE", ref_name), ("BLENDER BLOCKOUT", ren_name))):
            x0 = pad + col_idx * (cw + pad)
            draw.rectangle([x0, y0, x0 + cw, y0 + hdr], fill=(40, 46, 56))
            draw.text((x0 + 10, y0 + 10), f"{label} - {col_tag} ({fname})", fill=(242, 240, 234))

            im = Image.open(DIR / fname).convert("RGB")
            scale = min(cw / im.width, ch / im.height)
            rw, rh = int(im.width * scale), int(im.height * scale)
            cell = Image.new("RGB", (cw, ch), (18, 22, 28) if col_idx == 1 else (245, 245, 240))
            cell.paste(im.resize((rw, rh), Image.LANCZOS), ((cw - rw) // 2, (ch - rh) // 2))
            sheet.paste(cell, (x0, y0 + hdr))

    sheet.save(out_path)
    print(f"Saved paired sheet: {out_path}")


def make_grayscale_thumbnail(src_path: Path, out_path: Path) -> None:
    im = Image.open(src_path).convert("L")
    im = im.resize((320, int(320 * im.height / im.width)), Image.LANCZOS)
    im.save(out_path)
    print(f"Saved grayscale thumbnail: {out_path}")


def main() -> None:
    make_outline_overlay(DIR / "port-study.png", DIR / "sil-port.png", DIR / "overlay-port.png", "PORT: teal = Blender mesh")
    make_outline_overlay(DIR / "dorsal-study.png", DIR / "sil-plan.png", DIR / "overlay-plan.png", "DORSAL: teal = Blender mesh")

    pairs_all = [
        ("PORT", "port-study.png", "blockout-port.png"),
        ("STARBOARD", "starboard-study.png", "blockout-starboard.png"),
        ("DORSAL", "dorsal-study.png", "blockout-plan.png"),
        ("VENTRAL", "ventral-study.png", "blockout-ventral.png"),
        ("BOW", "bow-study.png", "blockout-bow.png"),
        ("STERN", "stern-study.png", "blockout-stern.png"),
    ]
    # Split into two crisp 3-row sheets for easy high-resolution visual inspection
    make_paired_sheet(DIR / "compare-profiles.png", pairs_all[:3])
    make_paired_sheet(DIR / "compare-ends.png", pairs_all[3:])
    make_paired_sheet(DIR / "compare-all.png", pairs_all)
    make_grayscale_thumbnail(DIR / "blockout-overview.png", DIR / "blockout-thumbnail.png")


if __name__ == "__main__":
    main()
