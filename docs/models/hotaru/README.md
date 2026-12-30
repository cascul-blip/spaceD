# HAR-01 · Hotaru

## Harvesting cycle

[MP4 preview](harvest.mp4) · [Blender source](../../../art_source/hotaru.blend) · [Animated GLB](../../../game/assets/hotaru/harvester_0.glb)

![Hotaru unfolds both arms, cuts ore and draws fragments through the front grille](harvest.gif)

Open the Godot project and press F5. H selects Hotaru, A pauses or resumes the mechanism, Space toggles camera spin and R restarts. Keys 1–4 keep the current pose and pause state while changing detail. The GLBs each contain a single eight-second clip named `Scene`.

The Blender timeline runs at 24 fps. Frame 193 matches frame 1. For a loop without a duplicate frame, render frames 1–192. Select the **Harvest** camera for a close view of the arms. The preview video uses alternate frames at 12 fps.

| Frames | Motion |
|---|---|
| 1–49 | The two arms unfold from their parked pose. Three overlapping hydraulic stages extend on each side. |
| 38–77 | The jaws open 26° above and 18° below the cutter. The grille swings 85° aft and up. |
| 58–135 | Port fires first. Starboard follows nine frames later. Both wrists sweep down and return. |
| 72–149 | Twelve fragments tumble from the beam tips through the ore chute. |
| 135–193 | The claws close, the arms fold and the grille seals after the last fragment passes. |

The cutter aim and sample ore trajectories are keyframed. Asteroid targeting, resource depletion and cargo accounting belong to gameplay. The hose harnesses follow the changing distance between their anchors.

## Phase 3 · Shoulder assembly

[Editable Blender master](../../../art_source/hotaru.blend) · [Godot preview GLB](../../../game/assets/hotaru/harvester_0.glb) · [Full ship](assembly-overview.png) · [Shoulder concept](shoulder.png)

![Layered armor on the port shoulder](assembly-shoulder.png)

Both shoulders now have separate armor plates over a structural spar, a recessed service hatch, lamps, latches, pivot rings and paired return hoses. The markings are editable geometry. The armored beam measures 28.67 m. Length is 64.99 m and height is 22 m with the mast. The cabin sill remains 0.70 m above the crest.

Edit the assembly collections directly in Blender 4.3.2. Select the **Shoulder** camera for the close-up at 1600 × 980. The mechanism is rigged. Final surface detailing and materials remain pending.

The preview exports contain 39,284, 14,548, 5,660 and 2,306 triangles. The three reduced meshes are automatic previews. Check silhouettes at play distance before using them in a fleet. Run these commands from the repository root after saving edits. The exporter batches parts by moving pivot in a separate Blender process.

```sh
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/check_harvest.py
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/export_hotaru.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
```

## Phase 2 · Blockout archive

[Compare the blockout outline with the paintings](blockout-fit.pdf)

![Hotaru blockout with arms extended](blockout-overview.png)

[Port](blockout-port.png) · [Overhead](blockout-plan.png) · [Bow](blockout-bow.png) · [Stern](blockout-stern.png) · [Aft quarter](blockout-drives.png)

In the blockout, the closed claws and extended arms give a length of 64.99 m after bevels, a beam of 28.36 m and a height of 22 m including the mast. The sill is 0.70 m above the shoulder crest. Both shoulder shells end at station 40.8. The arm axes are 8.6 m off center, following the painted plan. These dimensions supersede the preliminary sheet estimates below.

The teal contours in the comparison PDF come from the evaluated meshes. The clearest remaining differences are the squared tool tips, narrower aft cargo corners and simplified equipment above the holds. To inspect the fit in Blender, select **Port** or **Plan** under **07 Review cameras and lighting** and press **Ctrl + Numpad 0** with the pointer over the viewport. Set the output to 1774 × 887 for these two cameras. Enable viewport overlays to see the packed artwork. Adjust its opacity in Camera Data → Background Images. Return to **Overview** at 1600 × 1080 for the three-quarter view.

## Phase 1 · Reference study A

 [Six-sheet PDF](Hotaru.pdf) · [Transparent views for Blender](Hotaru-views.zip) · [Original concept](../../art/hotaru.png)

The [original painting](../../art/hotaru.png) governs the character of the ship. Use sheets 01–03 for proposed proportions and sheets 04–06 for armor layering, materials and machinery. These are hand-drafted projections for modeling. They share stations but fine details are schematic.

![Port shoulder study](shoulder.png)

## Registration in Blender

Set 1 unit to 1 m. Import each PNG as an image empty facing the viewer in orthographic mode with centered offsets. Keep the transparent padding. The long images span 72 m and the square images span 36 m at 30 pixels per meter. The origin sits midway along the 65 m length on the shoulder pivot plane. Forward is +Y, port is -X and up is +Z. With the arms extended and jaws closed, station S in meters maps to Blender Y = 32.5 − S.

| View | Look along | Screen up | Image center XYZ (m) | Width |
|---|---|---|---|---|
| [Dorsal](dorsal.png) | −Z | +X | 0, 0, 0 | 72 m |
| [Ventral](ventral.png) | +Z | −X | 0, 0, 0 | 72 m |
| [Port](port.png) | +X | +Z | 0, 0, 5 | 72 m |
| [Starboard](starboard.png) | −X | +Z | 0, 0, 5 | 72 m |
| [Bow](bow.png) | −Y | +Z | 0, 0, 5 | 36 m |
| [Stern](stern.png) | +Y | +Z | 0, 0, 5 | 36 m |

The original concept establishes the 65 m overall length. The 0.7 m sill clearance follows the design direction. Other measurements are proposals, including the 28 m beam, 22 m height with mast, and shoulder pivots at (±9, 12.5, 0). The original plan puts the pivot farther forward than the side drawing. Station 20 follows the side drawing to retain room for the actuator.

The underside, engine backs and concealed frame are interpretations. In the painted views the arm reach varies and the shoulder hinge is exposed for visibility. Follow the dimensioned views for reach and recess the hinge between cheek plates. The small source claw inset on sheet 06 shows the cutter hardware.

![Three-quarter visual studies](quarters.png)

## Painted studies · six exterior views

[Download all six paintings](Hotaru-painted.zip)

[Overhead](dorsal-study.png) · [Underside](ventral-study.png) · [Port](port-study.png) · [Starboard](starboard-study.png) · [Bow](bow-study.png) · [Stern](stern-study.png)

The overhead and port studies use the original concept with the bow to the left and the claws closed. Use the overhead for deck layout and the profile for the arm silhouette and shoulder plating. The transparent image registration table above applies only to the schematic drawings.

Use the port profile for all fore-to-aft positions, overriding the preliminary station table where they differ. Use the revised overhead for widths and lateral placement. Measure from the closed claw tips to the exhaust plane over 65 m, excluding image margins.

| Feature | Port profile (m aft) | Revised overhead (m aft) |
|---|---:|---:|
| Ore lip | 14.0 | 14.6 |
| Cabin front | 28.9 | 28.5 |
| Cabin back | 43.8 | 43.2 |
| Port shoulder back | 40.8 | 42.1 |

These are approximate readings of painted edges. Mirror the shoulder geometry at the profile position. The painted overhead gives the port shoulder a slightly longer tail than its counterpart. Use the side view for mast height and placement.

The starboard view faces right. The single port cabin appears on the right when viewed from the bow and on the left from the stern. Use the overhead for arm spacing and cabin offset, which vary slightly in the end views. The bow study shows the claws below the intake lip. Keep them just above the lip as in the port profile. The underside bracing and rear service hardware are proposed details.
