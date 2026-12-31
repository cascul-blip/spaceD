# Akizuki · Turret B material study

[Packed Blender model](../../../art_source/akizuki_turret_b.blend) · [Original painting](turret-b-study.png) · [UV master](../../../art_source/akizuki_uv.blend)

**Weathered reference** — Preserve this study for the later weathering pass. Follow the [factory finish decision](../../design/ship-art.md#factory-finish-and-future-weathering) for production. Keep the ivory panels, red stripes, mechanical detail and amber lights. Leave out edge wear, paint chips, soot and heat staining.

Open the model in Material Preview or Rendered mode. The saved camera frames the raised dorsal turret. Frame 44 shows the port barrel drawn back while the other barrel remains extended.

| Normal bake | Painted assembly |
|---|---|
| ![Original finish](baked-turret-b.png) | ![Painted turret](paint-turret-b.png) |

The warm ivory shell and red recognition stripes follow the study. The lower armor has a darker tint and the hatch carries amber lift markings. A shallow groove and a polished lip follow the plate boundaries. Small chips expose the metal underneath. The barrels have a cooler burnished finish with darker muzzle sleeves and a warm band behind the collars.

**B-02** is the approved maintenance stencil for the second dorsal mount. Its lettering faces outward on both sides. The three amber lights in each bearing recess use an emission mask.

![Both forward turrets, with the original finish on A](paint-pair.png)

![Turret B from starboard during recoil](paint-recoil.png)

## Texture files

All five moving and fixed meshes share one Blender material. The original **Akizuki** UV coordinates still sample the [8K tangent normal](../../../art_source/akizuki_normal.png). A second UV layer named **B Finish** gives the ceramic panels and stripes extra space. It uses 2,627 islands. This layout is specific to the pilot assembly. Decide the shared texture budget before applying the finish to other mounts.

| 2048 × 2048 source | Use |
|---|---|
| [Albedo](../../../art_source/turret_b/albedo.png) | sRGB paint, lettering, fittings and wear |
| [Height, roughness and metallic](../../../art_source/turret_b/height_roughness_metallic.png) | Linear data. Red controls height, green controls roughness and blue controls metallic response. |
| [Amber mask](../../../art_source/turret_b/amber.png) | Linear intensity for the bearing lights |

For Krita edits, open a PNG and save a working copy. In Blender, select the corresponding image texture in the Shader Editor and replace its packed image with the edited file. The bump and emission nodes are Blender previews. Godot export and shader verification remain separate.

The saved model retains the original vertices, polygons, ship UVs and other material assignments. All 101 controls matched the master over 121 frames. The second UV layer passed checks for overlap, flipped faces and zero area on all 13,916 turret triangles.

## Rebuild and review

Run from the repository root with Blender 4.3.2, NumPy, Pillow, SciPy and DejaVu Sans Bold. The independent overlap test uses Shapely 2 and NumPy. Rebuilding replaces the pilot file and its three maps. Keep manual changes separately.

```bash
scripts=art_source/scripts
OPENBLAS_NUM_THREADS=1 blender -b art_source/akizuki_uv.blend --python-exit-code 1 -P "$scripts/paint_turret_b.py" -- weathered
blender -b art_source/akizuki_turret_b.blend --python-exit-code 1 -P "$scripts/check_akizuki_game.py"
blender -b art_source/akizuki_turret_b.blend --python-exit-code 1 -P "$scripts/review_turret_paint.py"
python "$scripts/check_akizuki_uv.py" --turret-b
```
