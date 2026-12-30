# HAR-01 · Hotaru

[Concept sheet](../../art/hotaru.png) · [Eight-second video](turntable.mp4) · [Editable Blender model](../../../art_source/hotaru.blend) · [Animated GLB](../../../game/assets/hotaru/harvester_0.glb)

![Hotaru opening its jaws and lighting its cutters before folding up for unloading](cycle.gif)

## Inspect the motion

Open [the Godot project](../../../game/project.godot) and press F5. Press Space to stop the camera, drag to orbit and scroll to zoom. A pauses or resumes the machinery. Keys 1–4 switch detail levels without restarting the cycle. T selects Tsubame, H returns to Hotaru and R resets the view and playback.

The nominal 65 m length measures the hull with the arms straight and the jaws closed. The folded ship occupies less hangar space. The offset amber cab overlooks the central scoop. Two split covers open above the ribbed ore cassette.

| Blender frames at 16 fps | Motion |
|---|---|
| 1–13 | Arms folded and hatches shut |
| 14–38 | Shoulders swing down, elbows extend and jaws open |
| 39–76 | Port cutter lights first, starboard follows six frames later, wrists sweep down and back |
| 77–94 | Both tools close and fold toward the shoulders |
| 95–129 | Cargo covers lift for unloading, then close to restart the cycle |

![Cutter pass](perspective.png)

[Top](top.png) · [Side](side.png) · [Folded arms and open cargo covers](unload.png)

## Integration

Each GLB has one synchronized animation named `Scene`. Blender +Y maps to Godot −Z. The Shoulder, Elbow, Wrist, Upper, Lower, Cutter, Hatch and Engine nodes use the suffixes `_Port` and `_Starboard`. The four levels contain 10,524, 4,878, 1,596 and 662 triangles respectively. The inspection scene switches them manually.

This is a motion study. Cutter aim follows keyframes. Target tracking, ore transfer, a gas screen, docking with Amagi and resource accounting remain gameplay work. The last two detail levels use automated mesh reduction and need testing at fleet distances.

## Rebuild

Use Blender 4.3.2, Godot 4.7.2 and FFmpeg from the repository root. Save hand edits separately before regenerating the Blender source and GLBs.

```sh
blender -b --python-exit-code 1 -P art_source/scripts/hotaru.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py -- spin
cd docs/models/hotaru
ffmpeg -y -framerate 16 -i frames/%03d.png -vf "hqdn3d=3:2:1:1" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags faststart turntable.mp4
ffmpeg -y -i turntable.mp4 -filter_complex "fps=12,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer" -loop 0 cycle.gif
```
