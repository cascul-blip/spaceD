# FF-01 Akizuki · Whole-ship review

**Recommendation — keep the exterior geometry.** The six orthographic comparisons and an independent visual review found no missing major assembly or silhouette defect that warrants another modeling pass. The biggest remaining difference is the distribution of light and dark detail across the armor. Preserve the [editable master](../../../art_source/akizuki.blend) at revision 85a8a01 as the source for baking.

[Seven paired views (PDF)](exterior-review.pdf) · [Forward quarter](prow-overview.png) · [Aft quarter](review-aft.png) · [Assembly checks](README.md)

## Where the studies differ

| View | Evidence and decision |
| --- | --- |
| [Port](prow-port.png) | The straight nose edge and open gap above the barrels match the profile. Both heavy guns align. The two painted mast tips merge in projection because the model places both at the same station. |
| [Starboard](prow-starboard.png) | The shoulder carries vents in place of the painting’s crossed braces. Keep the clean silhouette. Use seams and subtle wear on the surrounding plates. |
| [Dorsal](prow-plan.png) | A and B sit 55 and 86 m from the bow, 4 and 5 m aft of the plan estimates. Keep the side profile’s deck steps. Add baked detail on the deck between the guns and in the bridge channels. |
| [Ventral](prow-ventral.png) | C projects below the keel as intended. The machinery strip has longer plain sections than in the painting. Break them up with grilles and sparse amber indicators. |
| [Bow](prow-bow.png) | Both heavy guns and the two mast tips separate cleanly. The painting shows more of the stars and stripes. Keep them on the flanks where they read from above. |
| [Stern](prow-stern.png) | The exhausts sit higher above the keel and leave more armor visible below them. Keep the profile height and 15 m axis spacing. Check cyan ring brightness under game lighting. |
| [Aft quarter](review-aft.png) | The study encloses almost the full engine length. The model follows the profiles with 18 m exposed. Preserve the stepped jackets. The views differ in perspective and framing. |

## Fleet camera

![Port and overhead at four pixel lengths, with grayscale class comparisons](fleet-readability.png)

At 320 px the major mounts and deck channels are legible. At 180 px the wedge, heavy guns, bridge and stripes carry the design. Stars and mast lights fade first. At 96 px preserve the contrast between deck and armor. At 48 px the wedge and red bands remain, but individual weapons are unreliable identifiers. In grayscale, the high bridge and long forward guns distinguish Akizuki from the lower Kagero and the split hulls of Inazuma.

These are downsampled Blender images at approximate projected lengths. View the PNG at 100%. Test moving formations, lighting, aliasing and level transitions in Godot before setting distance thresholds.

## Movement and firing

The master measures 180 × 35.22 × 70.275 m at rest. The 121-frame weapon checks, additional sampled poses and assembly checks completed successfully. With the guns level, B clears A by 2.235 m and C clears the forward armor by 2.55 m. The checks sample a subset of independent aiming combinations.

Two known poses still put another mount in a muzzle’s sight line while the meshes remain separate.

- With both mounts facing forward, raising A to 25° puts its barrels in front of level B.
- With A level and turned 16° to port, its port sight line meets the forward port defense gun at 90° traverse and 55° elevation.

Coordinate visible shots in Godot in these poses. Keep damage timing unchanged and leave friendly fire and obstruction disabled.

## Game mesh priorities

The frame 1 audit found 704,152 evaluated triangles across 2,542 render-enabled mesh objects, 1,445 source meshes and 16 used materials. The 3,172 object material groups describe Blender geometry. Godot draw calls and mixed-fleet performance remain unmeasured. No mesh had an open or nonmanifold edge or negative local signed volume. This per-mesh check allows overlaps between parts.

1. Build a separate game mesh. Start with the twin drives (150,200 triangles) and three turrets (85,252 each). Together they account for 57.7% of the total. Preserve moving pivots, recoil and muzzle locations.
2. Group fixed armor, check face orientation on the 448 mirrored objects after export and prepare UVs. None of the evaluated meshes currently have UV layers. Bake small relief from the master before painting.
3. Compare each detail level against the same views. Profile representative mixed fleets in Godot before committing to budgets for 1,500 ships.

## Reproduce

From the repository root, run the [assembly tests](README.md) and the following commands with Blender 4.3.2, Python, Pillow, ReportLab and DejaVu Sans installed. The optional render argument regenerates the aft view without saving changes to the master. The PDF uses the existing prow renders and original studies.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/audit_akizuki.py -- render
python art_source/scripts/whole_ship_review.py
```
