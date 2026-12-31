# Akizuki · UV layout and normal bake

[Blender model with packed map](../../../art_source/akizuki_uv.blend) · [8K normal PNG](../../../art_source/akizuki_normal.png) · [Source geometry](geometry.md)

Open the packed file in Blender and use Material Preview or Rendered mode. The normal map changes how surfaces catch light. The silhouette, turret pivots and recoil geometry come from the optimized copy.

| Geometry only | Baked normals |
|---|---|
| ![Before](game-overview.png) | ![After](baked-overview.png) |
| ![Turret B before](game-turret-b.png) | ![Turret B after](baked-turret-b.png) |
| ![Drive pair before](game-twin-engines.png) | ![Drive pair after](baked-twin-engines.png) |

[Inspect the broadside](baked-broadside.png) · [Original master](../../../art_source/akizuki.blend)

## Atlas

| UV layout | Normal preview |
|---|---|
| ![Hull in ivory, other assemblies in gold](uv-layout.png) | ![Tangent-space normal map](normal-preview.png) |

The 62 meshes share one UV layer named **Akizuki**. The layout uses 29,663 separate islands so that opposite faces, moving parts and reflected assemblies can be painted independently. The layout image is a reduced preview. For painting in Krita, place the [transparent 8K seam guide](../../../art_source/akizuki_uv_guide.png) above the paint layers and hide it before export.

- The 8,192 × 8,192 atlas uses about 13.94 pixels per meter on broad panels. Small fittings receive extra space. The UV triangles cover 42.1% of the image. Padding and rectangular packing account for much of the unused space.
- A spatial index checks all 154,908 UV triangles for interior intersections. There are no overlaps, flipped triangles, zero-area triangles or coordinates outside the unit square. Very narrow faces can still be smaller than one pixel.
- The bake transfers split normals from each matching high-detail component at frame 1. Matching the 2,542 source parts individually prevents a nearby plate or weapon from projecting onto another assembly. Blender supplies the tangent basis through a temporary triangulated mesh. The UV copy keeps the optimized faces.
- Normals use tangent space with positive green along the bitangent (OpenGL). Each material uses the shared image as Non-Color data. The baker falls back to a neutral normal for opposing or nearly perpendicular samples and extends edge colors by five pixels.
- The reopened copy matched the verified UV array and all 101 control transforms over 121 frames. At full-ship distance the difference is subtle. Look at grazing highlights along the gun housings and stepped drive rings.
- Treat this as the source texture. Test lower resolutions, mip seams, compression and memory use in Godot before choosing a runtime size. Keep colors and surface roughness on separate maps.

## Rebuild

Use Blender 4.3.2 with NumPy, Pillow and SciPy in its Python environment. Run the independent geometry check with Python, NumPy and Shapely 2. Run one build at a time. The intermediate UV model and triangle array use fixed paths under /tmp. The commands replace the UV derivative, texture and previews. Save any manual edits separately.

```bash
scripts=art_source/scripts
blender -b art_source/akizuki_game.blend --python-exit-code 1 -P "$scripts/unwrap_akizuki.py"
python "$scripts/check_akizuki_uv.py"
OPENBLAS_NUM_THREADS=1 blender -b art_source/akizuki.blend --python-exit-code 1 -P "$scripts/bake_akizuki.py"
blender -b /tmp/akizuki_uv.blend --python-exit-code 1 -P "$scripts/finish_akizuki_uv.py"
blender -b art_source/akizuki_uv.blend --python-exit-code 1 -P "$scripts/akizuki_uv_guide.py"
blender -b art_source/akizuki_uv.blend --python-exit-code 1 -P "$scripts/render_akizuki_uv.py" -P "$scripts/check_akizuki_game.py"
```
