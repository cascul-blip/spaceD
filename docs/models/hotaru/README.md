# HAR-01 · Hotaru v1

This is the preserved mechanical prototype. See [Hotaru v2](../hotaru-v2/README.md) for the separate visual design study.

[Concept sheet](../../art/hotaru.png) · [Eight-second video](turntable.mp4) · [Editable Blender model](../../../art_source/hotaru.blend) · [Animated GLB](../../../game/assets/hotaru/harvester_0.glb)

![Front grille pivoting back and up as the cutters extend](cycle.gif)

## Inspect the motion

Open [the Godot project](../../../game/project.godot) and press F5. Press Space to stop the camera, drag to orbit and scroll to zoom. A pauses or resumes the machinery. Keys 1–4 switch detail levels without restarting the cycle. T selects Tsubame, H returns to Hotaru and R resets the view and playback.

The nominal 65 m length measures the hull with the arms straight and the jaws closed. The folded ship occupies less hangar space. The cab sits 7.25 m to port. Its sill stands 0.70 m above the shoulder crest on a sloped support. Its raked windshield meets a low, faceted roof. The shoulder armor flares to a ridge 2.05 m above the ship’s origin, then slopes inward past the vents toward the belly. The three-star panels follow the same bend. Each arm folds into a slot between the shoulder plates. Each arm pivots 12.65 m from the centerline. The upper and lower armor plates measure 2.88 m and 2.44 m across. The hydraulic cylinders extend as the elbows straighten. The looped hoses move with their respective arm sections.

![Port claw opening around the cutter and closing again](claw.gif)

The upper jaw has a peaked spine and a long, straight tooth that meets the shorter lower jaw below the beam axis. The upper jaw opens 23° and the lower jaw opens 15.64°. Both jaws open before ignition. See the [closed](claw_closed.png) and [open](claw_open.png) profiles with the rest of the ship hidden.

The 16 m wide chute projects 10.69 m forward from the upper edge of the opening. The side plates descend at 40.4° to the floor and meet the hazard-striped lip. The intake has a fixed roof and a top-hinged front grille. The bottom of the grille sweeps back into the bay and up by 85° to clear the chute.

| Blender frames at 16 fps | Motion |
|---|---|
| 1–13 | Arms folded and front grille shut |
| 14–32 | Arms reach forward and jaws start to open |
| 33–53 | Grille swings inward. Port cutter lights first, starboard follows six frames later |
| 54–75 | Grille stays overhead as the wrists sweep down and back, then the cutters go dark |
| 76–94 | Grille closes and both tools fold toward the shoulders |
| 95–129 | Arms remain folded with the intake sealed |

![Cutter pass](perspective.png)

![Side profile with folded arms showing the chute slope](profile.png)

[Front view of the shoulder flare](front.png) · [Chute profile with arms hidden](chute.png) · [Closed grille](closed.png) · [Top](top.png) · [Side](side.png) · [Rear](rear.png) · [Rear three-quarter](unload.png)

Three sloped cargo plates on each flank carry the shoulder profile aft. The engine housings flare over the red bands and taper around recessed hexagonal exhausts.

## Integration

Each GLB has one synchronized animation named `Scene`. Blender +Y maps to Godot −Z. The Shoulder, Elbow, Wrist, Upper, Lower, Cutter, Hydraulic, Rod and Engine nodes use the suffixes `_Port` and `_Starboard`. The single front gate is named `Ore_grille`. The four levels contain 56,188, 18,038, 4,898 and 1,482 triangles respectively. The inspection scene switches them manually.

This is a motion study. Cutter aim follows keyframes. Target tracking, ore transfer, a gas screen, docking with Amagi and resource accounting remain gameplay work. The last two detail levels use automated mesh reduction and need testing at fleet distances.

## Rebuild

Use Blender 4.3.2, Godot 4.7.2 and FFmpeg from the repository root. Save hand edits separately before regenerating the Blender source and GLBs.

```sh
blender -b --python-exit-code 1 -P art_source/scripts/hotaru.py
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/check_hotaru.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py -- spin
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py -- intake
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py -- chute
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/render.py -- claw
cd docs/models/hotaru
ffmpeg -y -framerate 16 -i frames/%03d.png -vf "hqdn3d=3:2:1:1" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags faststart turntable.mp4
ffmpeg -y -framerate 8 -i intake/%03d.png -filter_complex "hqdn3d=4:3:1:1,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer" -loop 0 cycle.gif
ffmpeg -y -framerate 8 -i claw/%03d.png -filter_complex "hqdn3d=4:3:1:1,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer" -loop 0 claw.gif
```
