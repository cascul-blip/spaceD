# FF-01 · Akizuki

**Current review** — [Compare the first two views at 180 m](alignment.pdf). The [roster](../../design/fleet.md) establishes the Hoshi no Tami assault frigate’s length. The new paintings and proposed dimensions await review.

![Akizuki with a wedge bow, stepped guns and twin drives](../../art/akizuki.png)

Keep the low chisel bow, exposed lower guns and stepped silhouette from the [fleet painting](../../art/frigates.png). At tactical distance the two deck guns should read separately against the bridge. At close range preserve the black truss, amber windows, three gold stars and paired vermilion stripes.

## Reference alignment

[Port profile](port-study.png)

![Port side with one visible barrel masking its twin beneath the prow](port-study.png)

[Dorsal plan](dorsal-study.png)

![Overhead with twin guns on the centerline and two engines abreast](dorsal-study.png)

Measure aft from the armor tip to the nozzle exit plane with guns trained forward and muzzles flush with the bow. Ignore exhaust. Keep the open gap between the heavy barrels and the underside of the beak. In true profile the near bow gun completely hides its twin. Model two identical barrels side by side, mirrored across X = 0 with matching Y and Z. Use the visible centerline at about row 648 (Z ≈ −13 m) for both, with both muzzles at station 0. Check that toggling the far gun leaves the side silhouette unchanged. Confirm lateral spacing in the bow and ventral views. Apply the same overlap rule to side-by-side deck barrels despite the painted offsets.

| Landmark | Port estimate | Plan estimate | Proposed blockout |
|---|---:|---:|---|
| Forward turret A pivot | 55 m | 51 m | 55 m, centered on the lower deck step |
| Raised turret B pivot | 86 m | 81 m | 86 m, check rear clearance against the bridge |
| Front of bridge foundation | 94 m | 93 m | 94 m, preserve the profile’s step |
| Exposed drive collar | 162 m | 162 m | 162 m, leaving 18 m of drive exposed |
| Exhaust plane | 180 m | 180 m | 180 m |

Use the plan for the roughly 35 m beam and 15 m drive center spacing. Both painted masts lean toward starboard in plan. Place their roots symmetrically and rake them straight aft, retaining the inclination seen in profile. Mirror the shoulders. Use the profile for the stripes’ lengthwise position and wrap them across both shoulders.

### Blender registration

Use one unit per meter. Set the origin halfway along the hull at the drive axis, approximately row 524 in profile. Forward is +Y, port is −X and up is +Z. A station maps to Y = 90 − station. Use horizontal camera fit and square pixels. Screen right points aft. In plan, screen up points to starboard.

| View | Canvas | Bow / stern x in px | m per pixel | Ortho width | Camera XYZ in m |
|---|---|---|---|---|---|
| Port | 1774 × 887 | 25 / 1747 | 0.10453 | 185.44 m | −300, −0.10, 8.41 |
| Dorsal | 1774 × 887 | 32 / 1740 | 0.10539 | 186.96 m | 0, −0.11, 300 |

## Next review

1. Confirm the silhouette and turret positions. Carry the agreed stations into starboard, ventral, bow and stern studies. Check the underside especially. The small flank gun visible in profile leaves the second ventral mount unresolved.
2. Test the proposed battery of four twin medium mounts (two dorsal and two ventral), four twin light flank mounts and six point-defense mounts with simple placeholders. Confirm the count and firing arcs before detailing.
3. Compare a gray blockout against both paintings and the three-quarter concept. Reopen the packed Blender file and check both endpoints.
4. Detail turret B first. Test forward fire over A, elevation and recoil, then sweep the housing past the bridge. Record limits before duplicating the mechanism.

This [pipeline](../README.md) review contains painted references and a measured comparison only. Blender source, animation, exports and Godot tests are pending.
