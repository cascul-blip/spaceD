# FF-01 · Akizuki

**Current review** — [All eight paintings in one PDF](reference-set.pdf) · [Approved profile and plan at 180 m](alignment.pdf). The [roster](../../design/fleet.md) establishes the Hoshi no Tami assault frigate’s length. The five additional views await review before the Blender blockout.

![Akizuki with a wedge bow, stepped guns and twin drives](../../art/akizuki.png)

Keep the low chisel bow, exposed lower guns and stepped silhouette from the [fleet painting](../../art/frigates.png). At tactical distance the two deck guns should read separately against the bridge. At close range preserve the black truss, amber windows, three gold stars and paired vermilion stripes.

## Additional views

| Bow | Stern |
|---|---|
| ![Two heavy gun bores below the beak](bow-study.png) | ![Two circular drives with cyan throats](stern-study.png) |

**Bow gun spacing.** The bow shows 218 pixels between centers across an 800 pixel beam, about 9.5 m at 35 m wide. The underside shows about 85 pixels across a 1,706 pixel hull length, or 9.0 m. Start with X = ±4.5 m. Keep barrel diameter near 4 m using the approved profile. The larger rings in the bow view include the collars.

![Ventral view of the paired bow guns, recessed second mount and keel](ventral-study.png)

**Underside.** The second lower twin mount sits roughly 79 m aft of the tip. Check its forward line of fire past the heavy gun housing. The exposed bow barrels extend beyond the tapered armor in plan. Include their outlines in the overhead blockout even where the approved dorsal painting omits them.

![Starboard profile with the bow facing right](starboard-study.png)

**Starboard.** Mirror the port armor and markings. The bow faces right here. Keep both barrels at the same height and length. Use the port view for longitudinal placement.

![Rear three-quarter view showing the bridge and drive transitions](aft-study.png)

**Drive housings.** The aft painting brings the armor almost flush with the exhausts. Keep the approved 18 m exposed drive section and use this painting for the stepped armor, amber lights and concentric nozzle details. The stern suggests about 15.5 m between centers, close to the 15 m plan target.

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

1. Review the proposed gun spacing, recessed lower turret and drive housings. Use the approved port and dorsal pair for registration.
2. Test the proposed battery of four twin medium mounts (two dorsal and two ventral), four twin light flank mounts and six point-defense mounts with simple placeholders. Confirm the count and firing arcs before detailing.
3. Compare a gray blockout against both paintings and the three-quarter concept. Reopen the packed Blender file and check both endpoints.
4. Detail turret B first. Test forward fire over A, elevation and recoil, then sweep the housing past the bridge. Record limits before duplicating the mechanism.

This [pipeline](../README.md) review contains painted references and a measured comparison only. Blender source, animation, exports and Godot tests are pending.
