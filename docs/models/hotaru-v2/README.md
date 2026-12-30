# HAR-01 · Hotaru v2
**Phase 1 · Reference study A** · [Six-sheet PDF](Hotaru-v2.pdf) · [Transparent views for Blender](Hotaru-v2-views.zip) · [Original concept](../../art/hotaru.png) · [Animated v1](../hotaru/README.md)

The [original painting](../../art/hotaru.png) governs the character of the ship. Use sheets 01–03 for proposed proportions and sheets 04–06 for armor layering, materials and machinery. These are hand-drafted projections for modeling. They share stations but fine details are schematic. The raised cabin, angular claw tips and front grille motion carry over from v1.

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

The original concept establishes the 65 m overall length. The 0.7 m sill clearance follows the design direction. Other measurements are proposals, including the 28 m beam, 22 m height with mast, and shoulder pivots at (±9, 12.5, 0). These replace v1 spacing for this study only. The original plan puts the pivot farther forward than the side drawing. Station 20 follows the side drawing to retain room for the actuator.

The underside, engine backs and concealed frame are interpretations. In the painted views the arm reach varies and the shoulder hinge is exposed for visibility. Follow the dimensioned views for reach and recess the hinge between cheek plates. The small source claw inset on sheet 06 shows the cutter hardware, with v1 taking priority for the tooth silhouette.

![Three-quarter visual studies](quarters.png)

## Painted studies · dorsal and port

[Overhead](dorsal-study.png) · [Port profile](port-study.png)

Both studies use the original concept with the bow to the left and the claws closed. Use the overhead for deck layout and the profile for the arm silhouette and shoulder plating. The transparent image registration table above applies only to the schematic drawings.

Scaling each silhouette from claw tip to exhaust to 65 m puts the front of the cabin near station 34 in the overhead and 29 in profile. The aft shoulder edge also differs, near stations 36 and 41 respectively. For the first blockout use the proposed stations 29 and 40 from sheet 01. Ignore the painted mast's projected length in plan.
