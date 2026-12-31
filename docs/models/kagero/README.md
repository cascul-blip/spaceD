# CV-01 · Kagerō

## Phase 2 · Blockout

[Editable Blender master](../../../art_source/kagero.blend) · [Build script](../../../art_source/scripts/build_kagero.py)

![Kagerō blockout three-quarter overview](blockout-overview.png)

[Port](blockout-port.png) · [Overhead](blockout-plan.png) · [Underside](blockout-ventral.png) · [Bow](blockout-bow.png) · [Stern](blockout-stern.png) · [Aft quarter](blockout-drives.png)

The Phase 2 blockout establishes the primary hull volumes, four forward assault cannons, tiered dorsal bridge, sculpted ventral keel trench, and 2×2 quad-drive stern at roster scale (75 m). After bevels, the model measures **75.00 m** overall length (`Y = −37.60` to `+37.40`), **30.66 m** beam (`X = ±15.33`), and **26.12 m** height including the twin raked whip antennas (`Z = 0.94` to `27.07`).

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
