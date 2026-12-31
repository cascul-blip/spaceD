# CV-01 · Kagerō

## Phase 3 · Assembly detailing

[Editable Blender master](../../../art_source/kagero.blend) · [Godot preview GLB](../../../game/assets/kagero/corvette_0.glb) · [Build script](../../../art_source/scripts/build_kagero.py) · [LOD exporter](../../../art_source/scripts/export_kagero.py) · [Full ship](assembly-overview.png) · [Bow detail](assembly-bow.png)

![Close-up of Kagerō forward assault cannons, recessed bays and layered flank armor](assembly-bow.png)

Three iterative detailing passes aligned the model against all five Phase 1 orthographic studies:
1. **Bow & flanks**: Segmented the flank carapace into beveled `Fwd`/`Mid`/`Aft` armor plates with seam gaps and fastener latches, added recessed aft flank sensor pockets, and detailed the four recessed cannons with breech ribs, barrel collars, hydraulic recoil pistons, and framed amber bay lamps.
2. **Bridge, dorsal & ventral**: Framed the bridge window band with dark vertical mullions, sill, and overhanging visor; added rear bridge door/vent detail and antenna collars; segmented the dorsal armor spine and ventral skirts with conduit clamps, louvered forward sensors, hatch rim frames, and forward ventral X-braces.
3. **Quad drives & aft machinery**: Segmented each nacelle cowling into `Fwd`/`Aft` plates with side vents, latches, and top/bottom clamp frames; added collared stern coolant conduits, ribbed octagonal nozzles with recessed exhaust throats, and exposed the aft lower-flank machinery gallery with framed amber window grilles.

Evaluated dimensions after bevels: **75.03 m** length (`Y = −37.62` to `+37.40`), **30.76 m** beam (`X = ±15.38`), and **26.14 m** height including the twin raked whip antennas (`Z = 0.93` to `27.07`).

### Godot LOD exports

Open [game/project.godot](../../../game/project.godot) in Godot 4, press **F5**, and press **K** to view Kagerō (keys **1–4** switch detail levels). The four preview GLBs (`corvette_0.glb`–`corvette_3.glb`) contain **21,556**, **10,778**, **4,742**, and **2,154** triangles, plus eight attachment empties (`Gun_{Port,Starboard}_{Upper,Lower}` and `Engine_{Port,Starboard}_{Upper,Lower}`):

```sh
blender -b art_source/kagero.blend --python-exit-code 1 -P art_source/scripts/export_kagero.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
```

## Phase 2 · Orthographic & quarter views

![Kagerō three-quarter overview](blockout-overview.png)

[Port](blockout-port.png) · [Overhead](blockout-plan.png) · [Underside](blockout-ventral.png) · [Bow](blockout-bow.png) · [Stern](blockout-stern.png) · [Aft quarter](blockout-drives.png)

### Coordinate system and collections

Set 1 unit to 1 m. Forward is `+Y`, port is `−X`, starboard is `+X`, and up is `+Z`. The ship is bilaterally symmetrical across `X = 0`.

| Collection | Contents |
|---|---|
| `01   Keel and machinery` | Recessed octagonal core, stepped ventral keel trench with diagonal V-braces, hatches and vent grilles, aft radiator bays, stern coolant conduits, and lower flank trusses |
| `02   Forward weapons` | Solid vertical central armored prow spine, overarching brow/chin lips, deep recessed gun bays, and four heavy forward assault cannons (two vertically stacked pairs at `X = ±3.6`, `Z = 5.8` and `10.6`) |
| `03   Hull armor  /  Port & Starboard` | Beveled ivory main flank armor belts, bow horizontal cheek dividers, sculpted ventral armor skirts, mid-hull lower side shields, and stepped dorsal armor spine & sensor blocks |
| `04   Propulsion  /  Port & Starboard` | Tighter 2×2 quad-drive thruster nacelles (`X = ±6.7`, `Z = 4.8` and `12.8`) with ivory cowlings, outboard side cheeks, clamps, ribbed octagonal nozzles, and cyan exhaust louvers |
| `05   Bridge and masts` | Tiered mid-aft bridge tower, recessed amber window band, roof sensor cupola, mast pedestal, and twin raked whip antennas |
| `06   Markings` | Flush-wrapped paired diagonal vermilion stripes (`Oxide`) and three gold stars (`Insignia`) on both flanks |
| `07   Review cameras and lighting` | Orthographic review cameras (`Overview`, `Port`, `Plan`, `Ventral`, `Bow`, `Stern`, `Drives`) with packed Phase 1 studies on all five cardinal cameras |

To rebuild the `.blend` file and regenerate all six blockout renders from the repository root:

```sh
blender -b --python-exit-code 1 -P art_source/scripts/build_kagero.py
```

To inspect fit against the painted orthographics in Blender, select **Port**, **Plan**, **Bow**, or **Stern** under **07 Review cameras and lighting**, press **Ctrl + Numpad 0**, and enable viewport overlays. Adjust opacity in *Camera Data → Background Images*.

## Phase 1 · Painted orthographic studies

[Original concept](../../art/corvettes.png)

[Overhead](dorsal-study.png) · [Underside](ventral-study.png) · [Port](port-study.png) · [Starboard](starboard-study.png) · [Bow](bow-study.png) · [Stern](stern-study.png)

The [corvettes concept plate](../../art/corvettes.png) (top-left panel) governs the character of Kagerō. Key structural decisions established in Phase 1:

- **Four forward cannons**: Two vertically stacked pairs (port and starboard) recessed into armored gun bays and separated by a solid vertical central armored prow spine, with horizontal cheek dividers between upper and lower barrels.
- **Bilateral symmetry**: Port and starboard flanks are mirrored, with `starboard-study.png` mirrored from `port-study.png`.
- **Quad-drive stern**: Four stacked thruster nacelles in a 2×2 layout framing a dark-navy mechanical spine, using the Hoshi no Tami louvered cyan exhaust language.
