# FTR-01 · Tsubame

[Design index](../../../README.md) · [Concept sheet](../../art/tsubame.png) · [Turntable](turntable.mp4) · [Blender source](../../../art_source/tsubame.blend) · [Full detail GLB](../../../game/assets/tsubame/fighter_0.glb)

![Three-quarter view of Tsubame with ivory plating, a gold canopy and swept tail](perspective.png)

## Silhouette revision

The main guns sit 1.82 m apart in two recessed channels flanking the nose. The [top view](top.png) shows the swept wingtips reaching just behind the nozzles. In the [rear view](rear.png), each tail curves around the outer side of its drive. The twin blades extend 8 m beyond the engines. Their inner edges run parallel, 5.04 m apart, while each outer edge tapers to a point on the inner edge.

## Inspect the model

For Blender alone, download the linked blend file and open it in Blender 4.3 or newer. The texture is packed. Use Material Preview for the stripes and stars. The model has separate editable parts. Save manual edits under another filename before running the generator.

For the Godot viewer, download and extract the repository ZIP or clone it. Import [game/project.godot](../../../game/project.godot) into Godot 4 and press F5. The studio scene starts rotating. Drag to orbit, scroll to zoom, press Space to toggle rotation and R to reset the framing. Keys 1–4 select the four exported detail levels for comparison.

| View | View |
|---|---|
| ![Front](front.png) | ![Rear](rear.png) |
| ![Side](side.png) | ![Top](top.png) |

## Asset notes

The fighter measures 22 m long, 14 m across and 3.53 m high. Its nose points along +Y in Blender and −Z in Godot. The origin sits near the wing roots. Six empty nodes mark the left and right muzzle, launch and exhaust positions. Use the names Gun_Port, Gun_Starboard, Missile_Port, Missile_Starboard, Engine_Port and Engine_Starboard. Emit exhaust toward local +Z in Godot.

| Viewer key | GLB | Triangles |
|---|---|---:|
| 1 | fighter_0 | 5,752 |
| 2 | fighter_1 | 2,000 |
| 3 | fighter_2 | 498 |
| 4 | fighter_3 | 98 |

This is an inspection prototype. The viewer switches levels manually. The lowest detail hulls use mesh reduction and are intended for distant views. Check transitions at tactical camera distances before setting thresholds. The amber canopy is opaque. The armor uses planar UVs, so side markings share the top projection. The ventral fins and bay housings interpret parts hidden in the reference. Flight simulation, weapon behavior and trails are still pending.

## Rebuild from the repository root

Tested with Blender 4.3.2, Godot 4.7.2 and FFmpeg. Blender includes its own Python runtime. The optional first command needs Pillow and NumPy in system Python and redraws the included 2048 × 2048 armor texture. Skip it to keep manual texture edits. The Blender script checks for obstructions along each gun and exhaust centerline. It regenerates the editable source and all four GLBs, overwriting previous outputs.

```sh
python art_source/scripts/paint.py
blender -b --python-exit-code 1 -P art_source/scripts/tsubame.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
```

The verification run should print “Verified four models and all attachment points”. It checks the imported texture width, length, triangle budgets and all six sockets at each detail level.

## Render the stills and turntable

The render script sets up a temporary Cycles studio and orbits the camera around the Blender model. The spin pass produces 96 frames. FFmpeg combines them into a six-second loop.

```sh
blender -b art_source/tsubame.blend --python-exit-code 1 -P art_source/scripts/render.py
blender -b art_source/tsubame.blend --python-exit-code 1 -P art_source/scripts/render.py -- spin
cd docs/models/tsubame
ffmpeg -framerate 16 -i frames/%03d.png -vf "hqdn3d=3:2:1:1" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags faststart turntable.mp4
```
