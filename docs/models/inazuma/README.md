# CV-02 · Inazuma

## Phase 2–3 · Trimaran assembly

[Editable Blender master](../../../art_source/inazuma.blend) · [Build script](../../../art_source/scripts/build_inazuma.py) · [Full ship](assembly-overview.png) · [Pod detail](assembly-pod.png)

![Close-up of Inazuma 19-tube honeycomb missile pod, open-truss pylons and needle bow](assembly-pod.png)

![Inazuma three-quarter overview](blockout-overview.png)

[Port](blockout-port.png) · [Overhead](blockout-plan.png) · [Underside](blockout-ventral.png) · [Bow](blockout-bow.png) · [Stern](blockout-stern.png) · [Aft quarter](blockout-drives.png)

Built at roster scale (**85 m** missile corvette). Evaluated dimensions after bevels: **85.22 m** length (`Y = −42.59` to `+42.63`), **39.98 m** beam (`X = ±19.99`), and **17.50 m** height including the twin raked whip antennas (`Z = 2.54` to `20.04`).

### Coordinate system and collections

Set 1 unit to 1 m. Forward is `+Y`, port is `−X`, starboard is `+X`, and up is `+Z`. The ship is bilaterally symmetrical across `X = 0`.

| Collection | Contents |
|---|---|
| `01   Central hull and keel` | Segmented needle-nosed central hull carapace (`Nose`, `Fwd`, `Mid`, `Aft`), amber nose sensor slit, overhanging brow and cheek visor recesses, framed mechanical flank galleries, tapered dorsal centerline fairing, and a forward-tapering 5-bay X-braced ventral keel trench with aft equipment bay |
| `02   Cross pylons  /  Port & Starboard` | Forward and rear lower triangular gull-wing trusses with internal V-web support beams and inner bay conduits connecting the pod bottoms to the hull keel/lower-center, plus a wide middle upper truss rising from the hull center to the upper-middle of the missile pods |
| `03   Missile pod  /  Port & Starboard` | Twin outboard 8-sided chamfered octagonal armored launcher pods (`X = ±15.2`, `Z = 7.0`, flush with central hull deck), each housing a close-packed 35-tube honeycomb missile cluster (4-5-6-5-6-5-4, 70 tubes total) with conical warheads and flanking sensor strips, continuous recessed outer mechanical trenches, dorsal/ventral hatches, and chamfered white shroud collars framing dark ribbed cyan-louvered thrusters |
| `04   Propulsion` | Raised cantilevered central aft drive pod (`Z = 13.7`) equalized with the pod drives, pinched aft engineering neck manifolds, chamfered white octagonal shroud collar, projecting dark ribbed nozzle with deeply recessed cyan louvers, dorsal aft radiator bay, and framed recessed stern transom with symmetrical routed pipe bundles |
| `05   Bridge and masts` | Tiered mid-aft bridge tower with compressed armored mullioned windows under a cantilevered brow visor, roof sensor cupola, secondary forward mast, and shortened twin raked whip antennas |
| `06   Markings` | Flush-wrapped paired diagonal vermilion stripes (`Oxide`) and three surface-aligned gold stars (`Insignia`) on both tapered bow flanks |
| `07   Review cameras and lighting` | Orthographic review cameras (`Overview`, `PodDetail`, `Port`, `Plan`, `Ventral`, `Bow`, `Stern`, `Drives`) with packed Phase 1 studies on all five cardinal cameras |

To rebuild `art_source/inazuma.blend` and regenerate all eight review renders from the repository root:

```sh
blender -b --python-exit-code 1 -P art_source/scripts/build_inazuma.py
```

### Godot LOD exports

Exported to `game/assets/inazuma/corvette_{0..3}.glb` via [export_inazuma.py](../../../art_source/scripts/export_inazuma.py) with five attachment empties (`Missile_Port`, `Missile_Starboard`, `Engine_Central`, `Engine_Port`, `Engine_Starboard`) and all eight Hoshi no Tami palette materials:

| LOD | File | Triangles | Size |
|---|---|---:|---:|
| LOD 0 | `game/assets/inazuma/corvette_0.glb` | 26,732 | 1,376 KB |
| LOD 1 | `game/assets/inazuma/corvette_1.glb` | 13,366 | 907 KB |
| LOD 2 | `game/assets/inazuma/corvette_2.glb` | 5,880 | 452 KB |
| LOD 3 | `game/assets/inazuma/corvette_3.glb` | 2,672 | 211 KB |

To re-export all four Godot LODs from `art_source/inazuma.blend`:

```sh
blender -b art_source/inazuma.blend --python-exit-code 1 -P art_source/scripts/export_inazuma.py
```

## Phase 1 · Painted orthographic studies

[Original concept](../../art/corvettes.png)

[Overhead](dorsal-study.png) · [Underside](ventral-study.png) · [Port](port-study.png) · [Starboard](starboard-study.png) · [Bow](bow-study.png) · [Stern](stern-study.png)

The [corvettes concept plate](../../art/corvettes.png) (top-right panel) governs the character of Inazuma: a sleek needle-nosed central hull suspending two massive hexagonal 19-tube outboard missile pods on open-truss cross-pylons, driven by a triangular three-engine cyan stern.
