# FF-01 · Akizuki

**New chat** · [Current file, protected decisions and next task](handoff.md) · [Reusable production guide](../ship-production.md)

## Point-defense finish

[Packed Blender model](../../../art_source/akizuki_pd_factory.blend) · [Starboard waist burst](pd-starboard-burst.png) · [Editable maps](../../../art_source/pd_factory/)

| Before | Factory finish |
|---|---|
| ![Original forward PD shading](pd-fore-before.png) | ![Finished forward PD at rest](pd-fore-factory.png) |
| [Port forward mid-burst before (frame 28)](pd-burst-before.png) | [Port forward mid-burst after (frame 28)](pd-burst-factory.png) |
| ![Original forward PD during rotary burst](pd-burst-before.png) | ![Finished forward PD during rotary burst](pd-burst-factory.png) |
| [Port aft mount at rest](pd-aft-factory.png) | [Starboard waist mid-burst (frame 31)](pd-starboard-burst.png) |
| ![Finished aft PD at rest](pd-aft-factory.png) | ![Finished starboard waist PD during rotary burst](pd-starboard-burst.png) |

All six rotary point-defense mounts (port and starboard: fore, waist and aft) share a pristine factory finish matching the main turrets, heavy bow cannons and flank autocannons. The paired ivory ceramic cheek shields carry subtle lower shading, recessed borders, corner fasteners, dark louvered vents and twin vermilion recognition slashes over the forward-top shoulder. The elevating cradle adds a pristine ivory sight hood with lift markings, dark optic bezel, machined lens rings and glowing amber optics. Each 3-barrel rotary cluster uses dark burnished steel barrels with machined muzzle crowns, notched clamp rings and a vermilion band around the forward clamp. Geometry, motion and all earlier weapon materials remain unchanged, with no weathering.

All 24 point-defense meshes share one material (`Akizuki | Point defense • rotary mounts`). The **PD Finish** UV layer uses 4,152 islands with seven pixels of padding on a 4K atlas. The [albedo](../../../art_source/pd_factory/albedo.png), [surface channels](../../../art_source/pd_factory/height_roughness_metallic.png) and [amber mask](../../../art_source/pd_factory/amber.png) follow the same channel layout as the earlier weapon passes. The original **Akizuki** UV0 layer and packed 8K normal remain in use.

<details>
<summary>Rebuild and check the point-defense finish</summary>

Run from the repository root with the [material study dependencies](turret-b-finish.md#rebuild-and-review). The first command writes the point-defense derivative and its maps on top of `akizuki_autocannon_factory.blend`. The review commands render the comparison stills above, verify geometry, UVs, unrelated materials and packed battery/heavy/autocannon texture hashes, and export the UV triangles for the overlap check.

```bash
scripts=art_source/scripts
source_model=art_source/akizuki_autocannon_factory.blend
model=art_source/akizuki_pd_factory.blend
OPENBLAS_NUM_THREADS=1 blender -b "$source_model" --python-exit-code 1 -P "$scripts/paint_pd.py"
blender -b "$source_model" --python-exit-code 1 -P "$scripts/review_pd.py" -- before
blender -b "$model" --python-exit-code 1 -P "$scripts/check_akizuki_game.py"
blender -b "$model" --python-exit-code 1 -P "$scripts/review_pd.py"
python3 "$scripts/check_akizuki_uv.py" --pd
```

The reopened derivative matched the autocannon factory source on geometry, parents, transforms, original UVs, other material assignments and all battery, heavy and autocannon texture hashes. All 101 controls matched the editable master across all 121 frames. All 21,840 point-defense triangles passed the paint UV checks with zero overlaps or flipped faces.

</details>

## Flank autocannon finish

[Packed Blender model](../../../art_source/akizuki_autocannon_factory.blend) · [Aft mount at rest](autocannons-aft-factory.png) · [Editable maps](../../../art_source/autocannon_factory/)

| Before | Factory finish |
|---|---|
| ![Original forward autocannon shading](autocannons-fore-before.png) | ![Finished forward autocannon at rest](autocannons-fore-factory.png) |
| [Port forward recoil before (frame 31)](autocannons-recoil-before.png) | [Port forward recoil after (frame 31)](autocannons-recoil-factory.png) |
| ![Original forward autocannon during upper recoil](autocannons-recoil-before.png) | ![Finished forward autocannon during upper recoil](autocannons-recoil-factory.png) |
| [Port aft mount at rest](autocannons-aft-factory.png) | [Starboard forward lower recoil (frame 39)](autocannons-starboard-recoil.png) |
| ![Finished aft autocannon at rest](autocannons-aft-factory.png) | ![Finished starboard autocannon during lower recoil](autocannons-starboard-recoil.png) |

All four twin flank mounts (port and starboard, fore and aft) share a pristine factory finish matching the heavy bow cannons and main turrets. Each sliding barrel carries paired vermilion recognition bands on a dark muzzle shroud, a machined muzzle crown with rim fasteners, recessed mid-barrel cooling flutes, amber recoil witness ticks and a bright machined sliding piston that retracts cleanly into its sleeve. The fixed armored drums carry machined warm-steel bands and pristine ivory ceramic service hatches with recessed dark indicator bezels, corner latches, lift markings and glowing amber lamps. Geometry, motion and earlier weapon materials are unchanged, with no weathering.

All 16 autocannon meshes share one material (`Akizuki | Autocannons • twin flank mounts`). The **Autocannon Finish** UV layer uses 1,280 islands with six pixels of padding on a 2K atlas. The [albedo](../../../art_source/autocannon_factory/albedo.png), [surface channels](../../../art_source/autocannon_factory/height_roughness_metallic.png) and [amber mask](../../../art_source/autocannon_factory/amber.png) follow the same channel layout as the turrets and heavy cannons. The original **Akizuki** UV0 layer and packed 8K normal remain in use.

<details>
<summary>Rebuild and check the flank autocannon finish</summary>

Run from the repository root with the [material study dependencies](turret-b-finish.md#rebuild-and-review). The first command writes the autocannon derivative and its maps on top of `akizuki_heavy_factory.blend`. The review commands render the comparison stills above, verify geometry, UVs, unrelated materials and packed battery/heavy texture hashes, and export the UV triangles for the overlap check.

```bash
scripts=art_source/scripts
source_model=art_source/akizuki_heavy_factory.blend
model=art_source/akizuki_autocannon_factory.blend
blender -b "$source_model" --python-exit-code 1 -P "$scripts/paint_autocannons.py"
blender -b "$source_model" --python-exit-code 1 -P "$scripts/review_autocannons.py" -- before
blender -b "$model" --python-exit-code 1 -P "$scripts/check_akizuki_game.py"
blender -b "$model" --python-exit-code 1 -P "$scripts/review_autocannons.py"
python3 "$scripts/check_akizuki_uv.py" --autocannons
```

The reopened derivative matched the heavy factory source on geometry, parents, transforms, original UVs, other material assignments and both battery and heavy texture hashes. All 101 controls matched the editable master across all 121 frames. All 10,368 autocannon triangles passed the paint UV checks with zero overlaps or flipped faces.

</details>

## Heavy bow cannon finish

[Packed Blender model](../../../art_source/akizuki_heavy_factory.blend) · [Receiver close-up](bow-guns-receivers.png) · [Editable maps](../../../art_source/heavy_factory/)

| Before | Factory finish |
|---|---|
| ![Original bow cannon shading](bow-guns-before.png) | ![Finished heavy cannons](bow-guns-factory.png) |
| [Port recoil at frame 25](bow-guns-port.png) | [Starboard recoil at frame 71](bow-guns-starboard.png) |
| ![Port barrel retracted](bow-guns-port.png) | ![Starboard barrel retracted](bow-guns-starboard.png) |

Paired vermilion bands echo the hull stripes. The moving tubes have dark sleeves, recessed slots, machined rims and a brighter sliding section. The fixed housings carry amber lights and ivory inspection hatches. The guns retain their original geometry and have no weathering.

The two slides and two sockets share a material. The **Heavy Finish** UV layer uses 1,056 islands with six pixels of padding on a 2K atlas. The [albedo](../../../art_source/heavy_factory/albedo.png), [surface channels](../../../art_source/heavy_factory/height_roughness_metallic.png) and [amber mask](../../../art_source/heavy_factory/amber.png) use the same channel layout as the turrets. The original ship UVs and packed normal remain in use.

<details>
<summary>Rebuild and check the heavy cannon finish</summary>

Run from the repository root with the [material study dependencies](turret-b-finish.md#rebuild-and-review). The first command replaces the heavy derivative and its maps. The review commands write the five images above and export the UV triangles for the last check. Use the same saved battery source for the before view and the material pass.

```bash
scripts=art_source/scripts
source_model=art_source/akizuki_battery_factory.blend
model=art_source/akizuki_heavy_factory.blend
blender -b "$source_model" --python-exit-code 1 -P "$scripts/paint_heavy.py"
blender -b "$source_model" --python-exit-code 1 -P "$scripts/review_heavy.py" -- before
blender -b "$model" --python-exit-code 1 -P "$scripts/check_akizuki_game.py"
blender -b "$model" --python-exit-code 1 -P "$scripts/check_bow_cannons.py" -P "$scripts/review_heavy.py"
python "$scripts/check_akizuki_uv.py" --heavy
```

The reopened derivative matched the source geometry, original UVs, other material assignments and battery image hashes. Both guns cleared all 121 sampled frames including each 2.45 m recoil peak. All 10,328 gun triangles passed the paint UV checks.

</details>

**Factory finish for A-01, B-02 and C-03** · [Packed Blender model](../../../art_source/akizuki_battery_factory.blend) · [Shared paint maps](../../../art_source/battery_factory)

![A-01 on the foredeck with B-02 raised behind it](battery-pair.png)

| Mount | Port at rest | Starboard during recoil |
|---|---|---|
| A-01 | ![Forward dorsal mount](battery-a.png) | ![Starboard barrel at frame 36](battery-a-recoil.png) |
| C-03 | ![Ventral mount](battery-c.png) | ![Port barrel at frame 40](battery-c-recoil.png) |

The three mounts share one material and a 4K set of [albedo](../../../art_source/battery_factory/albedo.png), [height, roughness and metallic](../../../art_source/battery_factory/height_roughness_metallic.png) and [amber emission mask](../../../art_source/battery_factory/amber.png) textures. The original UVs still sample the ship’s baked normal map. Each mount has its own space in the second UV layer, **Battery Finish**. C sits upside down beneath the hull, so its stencil rotates half a turn on both cheeks to read upright from the side.

The 15 meshes retain 41,108 triangles. The paint layout has 7,883 islands with seven pixels of padding per side. All three mounts use the pristine treatment. The original Turret B studies remain available below.

<details>
<summary>Rebuild and check the three mounts</summary>

Run from the project root using the [material study dependencies](turret-b-finish.md#rebuild-and-review). This overwrites only the combined battery outputs and renders. The review checks the saved model against the UV master and exports the paint UV triangles for the last command.

```bash
scripts=art_source/scripts
model=art_source/akizuki_battery_factory.blend
OPENBLAS_NUM_THREADS=1 blender -b art_source/akizuki_uv.blend --python-exit-code 1 -P "$scripts/paint_turret_b.py" -- battery
blender -b "$model" --python-exit-code 1 -P "$scripts/check_akizuki_game.py"
blender -b "$model" --python-exit-code 1 -P "$scripts/review_turret_paint.py"
python "$scripts/check_akizuki_uv.py" --battery
```

</details>

**Original Turret B factory study** · [Pristine Blender model](../../../art_source/akizuki_turret_b_factory.blend) · [Turrets A and B](factory-pair.png) · [Recoil](factory-recoil.png) · [Factory textures](../../../art_source/turret_b_factory)

![Clean ivory armor with the B-02 stencil](factory-turret-b.png)

**Name placement study** · [Port](name-port.png) · [Starboard](name-starboard.png) · [Fleet naming rules](../../design/fleet.md#ship-names-and-identification)

![Dauntless and 不屈 in black and recognition red](name-port.png)

The preview places a sample name beneath the gold stars on each side. The [preview script](../../../art_source/scripts/preview_akizuki_name.py) adds temporary lettering for the renders only. The Blender model stays reusable across the class. FF-01 identifies the class. A-01, B-02 and C-03 identify the mounts.

To rebuild the clean version, follow the [material study instructions](turret-b-finish.md#rebuild-and-review), omit `-- weathered` and run the checks on `akizuki_turret_b_factory.blend`. To render the lettering, install DejaVu Sans Condensed Bold and Noto Sans CJK Bold and run the following from the project root.

```sh
blender -b art_source/akizuki_turret_b_factory.blend --python-exit-code 1 -P art_source/scripts/preview_akizuki_name.py
```

**Turret B material study** · [Packed Blender model](../../../art_source/akizuki_turret_b.blend) · [Before and after](turret-b-finish.md) · [Turrets A and B](paint-pair.png) · [Starboard during recoil](paint-recoil.png)

![Ivory and burnished steel on the raised dorsal mount](paint-turret-b.png)

**UV and normal bake** · [Packed Blender model](../../../art_source/akizuki_uv.blend) · [Comparison and checks](uv-bake.md) · [Krita guide](../../../art_source/akizuki_uv_guide.png) · [Normal map](../../../art_source/akizuki_normal.png)

![Baked normals on the twin drive assemblies](baked-twin-engines.png)

**Geometry optimization** · [Near-camera Blender copy](../../../art_source/akizuki_game.blend) · [Comparison and tests](geometry.md) · [Original master](../../../art_source/akizuki.blend)

![Optimized Akizuki with its heavy bow battery and paired dorsal turrets](game-overview.png)

**Whole-ship review** · [Findings](whole-ship-review.md) · [Seven paired views (PDF)](exterior-review.pdf) · [Fleet distance](fleet-readability.png) · [Full ship](prow-overview.png)

![Akizuki from the aft quarter](review-aft.png)

**Bow review** — [Bow armor](bow-armor.png) · [Profile](prow-profile.png) · [Gun surrounds](gun-surrounds.png) · [Foredeck](foredeck.png) · [Full ship](prow-overview.png) · [Blender master](../../../art_source/akizuki.blend)

## Bow armor

![The segmented ivory nose above the two recessed heavy cannons](bow-armor.png)

Four ivory plates run down the center of the foredeck. Dark channels on either side carry inset amber lights and ribbed equipment covers. The outer plates follow the wedge of the nose, with flush latches along their seams.

![Side view showing the flat lower edge and the gap above the barrels](prow-profile.png)

The lower edge stays at Z = −5.6 m along the forward centerline. The barrels line up in profile and separate in the bow view. Angled frames wrap around the fixed receivers and join the underside plates. Both guns retain their original recoil travel of 2.45 m.

Press Numpad 0 for Bow armor. Select Bow profile, Gun surrounds or Foredeck in the Outliner and press Ctrl + Numpad 0 to change views. The matching port and starboard pieces in collection 13 share mesh data.

| View | Model | Reference |
|---|---|---|
| Port | [Profile](prow-port.png) | [Painting](port-study.png) |
| Starboard | [Profile](prow-starboard.png) | [Painting](starboard-study.png) |
| Bow | [Forward](prow-bow.png) | [Painting](bow-study.png) |
| Stern | [Aft](prow-stern.png) | [Painting](stern-study.png) |
| Dorsal | [Plan](prow-plan.png) | [Painting](dorsal-study.png) |
| Ventral | [Underside](prow-ventral.png) | [Painting](ventral-study.png) |

**Main armor review** — [Main armor](main-armor.png) · [Broadside](broadside.png) · [Lower battery](lower-battery.png) · [Full ship](main-overview.png) · [Blender master](../../../art_source/akizuki.blend)

## Main hull armor

![Twin red stripes and three faceted gold stars below the forward batteries](main-armor.png)

Both flanks carry two vermilion stripes and three gold stars with dark borders. The markings follow the angled armor onto the deck and lower skirts. The lower panel breaks sit between markings. The deck galleries carry segmented amber lamps, service doors and grates beneath the two forward turrets.

![The ventral markings flanking Turret C and the forward intakes](lower-battery.png)

The first profile review showed that the forward autocannons blended into the ivory armor. A graphite recess and angled rim now frame each mount. The backing moved 0.15 m inward to clear the pivot at 30° traverse and −12° elevation. The ventral service lights bring the measured vertical clearance ahead of level Turret C to 2.55 m. The weapon mounts and animations retain their original positions and timing.

Select Main armor and press Ctrl + Numpad 0 for the main hull view. Select Broadside or Lower battery and press Ctrl + Numpad 0 to change views. The paired meshes in collection 12 share their geometry across the hull.

| View | Model | Reference |
|---|---|---|
| Port | [Profile](main-port.png) | [Painting](port-study.png) |
| Starboard | [Profile](main-starboard.png) | [Painting](starboard-study.png) |
| Stern | [Aft](main-stern.png) | [Painting](stern-study.png) |
| Bow | [Forward](main-bow.png) | [Painting](bow-study.png) |
| Dorsal | [Plan](main-plan.png) | [Painting](dorsal-study.png) |
| Ventral | [Underside](main-ventral.png) | [Painting](ventral-study.png) |

**Aft hull review** — [Aft machinery](aft-hull.png) · [Side profile](belt.png) · [Keel bays](keel-bays.png) · [Full ship](hull-overview.png) · [Blender master](../../../art_source/akizuki.blend)

## Aft hull beneath the bridge

![Ivory armor stepping around the port machinery bays and the aft autocannon](aft-hull.png)

The long amber strip sits between two rails under the waist radiators. A second row of equipment sits under the sloping upper armor. The radiators have horizontal louvers, keeping the raised X-braces out of the model. The lower housings leave room for the existing aft autocannons. The upper plates and equipment lean inward together to match the end views and clear the aft point-defense mounts.

![Four inspection covers and paired banks of vents on the underside](keel-bays.png)

Select Aft machinery and press Ctrl + Numpad 0 for the earlier camera angle. Select Belt profile or Keel bays and press Ctrl + Numpad 0 to inspect the other views. The port and starboard panel meshes share data. Edit either side in Edit Mode to keep the pair matched.

| View | Model | Reference |
|---|---|---|
| Port | [Profile](hull-port.png) | [Painting](port-study.png) |
| Starboard | [Profile](hull-starboard.png) | [Painting](starboard-study.png) |
| Stern | [Aft](hull-stern.png) | [Painting](stern-study.png) |
| Bow | [Forward](hull-bow.png) | [Painting](bow-study.png) |
| Dorsal | [Plan](hull-plan.png) | [Painting](dorsal-study.png) |
| Ventral | [Underside](hull-ventral.png) | [Painting](ventral-study.png) |

**Stern review** — [Bridge pylon](pylon.png) · [Stern armor](stern-armor.png) · [Direct aft](transom.png) · [Underside](under-armor.png) · [Full ship](armor-overview.png) · [Blender master](../../../art_source/akizuki.blend)

## Bridge pylon and stern armor

![Angled ivory plates wrapping the twin engine sockets](stern-armor.png)

The short communications antenna has a straight 0.88 m diameter shaft and a flat cap at Z = 33 m. Its stepped metal collars echo the two longer sensor arms. The original roof socket and both illuminated mast tips remain in place.

![Flat-ended communications pylon with a banded base](pylon.png)

The paired upper plates carry clamped access covers and amber markers. Dark side panels frame the engine roots. The lower armor wraps under the sockets and carries two louvered service doors. The first version obstructed a level shot from the port aft point-defense mount. Lowering the forward edge of each upper plate by 0.79 m cleared the firing path without moving the guns.

Select Stern armor and press Ctrl + Numpad 0 for the previous camera angle. Select Pylon, Transom or Under armor in the Outliner and press Ctrl + Numpad 0 to switch views. Earlier renders below record the ship at each previous stage.

| View | Model | Reference |
|---|---|---|
| Port | [Profile](armor-port.png) | [Painting](port-study.png) |
| Starboard | [Profile](armor-starboard.png) | [Painting](starboard-study.png) |
| Stern | [Aft](armor-stern.png) | [Painting](stern-study.png) |
| Bow | [Forward](armor-bow.png) | [Painting](bow-study.png) |
| Dorsal | [Plan](armor-plan.png) | [Painting](dorsal-study.png) |
| Ventral | [Underside](armor-ventral.png) | [Painting](ventral-study.png) |

**Drive review** — [Twin engines](drives.png) · [Nozzle detail](nozzle.png) · [Engine profile](jackets.png) · [Full ship](drive-overview.png) · [Blender master](../../../art_source/akizuki.blend)

## Twin engines and exhausts

![The two stepped engine housings and recessed cyan exhaust rings](drives.png)

Select Twin engines and press Ctrl + Numpad 0 for the drive view. Select Nozzle or Engine profile in the Outliner and press Ctrl + Numpad 0 for a closer inspection. In the Twin drives collection, each port mesh shares its data with its starboard counterpart. Edit Mode changes both meshes together.

The engine axes remain 15 m apart. The side paintings set the exposed length of 18 m from the stern armor to the exit plane. The [aft painting](aft-study.png) guides the stepped housings and amber markers. Each nozzle has 24 heat tiles around the lip, 32 radial vanes and a ring of 24 cyan cells recessed 4.39 m from the rim. The center opens into a dark chamber.

The lights are steady. Port exhaust and Starboard exhaust are attachment points for future thrust effects at X = ±7.5 m, Y = −90 m, Z = 0 m. Local −Y points aft.

| View | Model | Reference |
|---|---|---|
| Port | [Profile](drive-port.png) | [Painting](port-study.png) |
| Starboard | [Profile](drive-starboard.png) | [Painting](starboard-study.png) |
| Stern | [Exhausts](drive-stern.png) | [Painting](stern-study.png) |
| Bow | [Forward](drive-bow.png) | [Painting](bow-study.png) |
| Dorsal | [Plan](drive-plan.png) | [Painting](dorsal-study.png) |
| Ventral | [Underside](drive-ventral.png) | [Painting](ventral-study.png) |

## Command superstructure

[Mast light close-up](beacon.png) · [Bridge close-up](bridge.png) · [Sensor masts](masts.png) · [Full ship](tower-overview.png)

![Two stepped bridge decks and paired sensor masts above the waist platforms](tower.png)

Select Command tower and press Ctrl + Numpad 0 for the tower view. To inspect the window frames or the rear assemblies, select Bridge or Sensor masts in the Outliner and press Ctrl + Numpad 0. The tower is stationary. Play frames 1–120 to compare the weapon motion against the bridge.

The lower gallery has 26 amber panes. The upper gallery has 16. Both sit behind dark frames under stepped ivory visors. Side panels carry intake louvers, status lights and service covers. The roof carries two access hatches and the communications module. A vented housing sits between the rear mast supports.

| View | Render | Reference | Review detail |
|---|---|---|---|
| Port | [Profile](tower-port.png) | [Painting](port-study.png) | The paired masts share the same aft rake and overlap in profile. |
| Starboard | [Profile](tower-starboard.png) | [Painting](starboard-study.png) | Both window rows remain distinct below the visors. |
| Bow | [Forward](tower-bow.png) | [Painting](bow-study.png) | The lower window row clears B’s roof by 0.516 m at rest. |
| Stern | [Aft](tower-stern.png) | [Painting](stern-study.png) | Two stepped mast sleeves and amber beacons flank the center antenna. |
| Dorsal | [Plan](tower-plan.png) | [Painting](dorsal-study.png) | The two waist pedestals stay centered on the flat shoulder platforms. |
| Ventral | [Underside](tower-ventral.png) | [Painting](ventral-study.png) | The underside and ventral turret remain unchanged. |

The first head-on render showed Turret B masking the lower windows. Raising both galleries 1.16 m restored the sight line. The independent reviewer checked all six views and confirmed the revised bow clearance. The mast axes remain 7.4 m apart at station 154 m. The caps reach Z = 43.72 m. The tower keeps the ship’s overall dimensions and the existing weapon controls.

### Sensor mast lights

![Caged amber beacon with four ribs, two hoops and a stepped cap](beacon.png)

Each mast tapers into a metal socket around a steady amber diffuser. Four slim ribs connect the socket to the end cap. Two guard rings wrap the ribs and leave the light visible from the sides. The beacons use a separate emissive material so their brightness can be adjusted independently of the bridge windows. Select the Beacon detail camera and press Ctrl + Numpad 0 for a close-up.

**Point-defense review** — [Point-defense animation](point-defense.mp4) · [Blender master](../../../art_source/akizuki.blend) · [Midship close-up](pd-waist.png) · [Aft close-up](pd-aft.png)

## Rotary point defense

![Port forward point-defense mount](point-defense.png)

Select PD Fore in the Outliner and press Ctrl + Numpad 0 for the forward port mount. Play frames 1–120 at 24 fps. Each of the six mounts tracks two crossing targets and spins its three barrels in two bursts. The targets are implied by the motion. Select the PD Waist or PD Aft camera and press Ctrl + Numpad 0 to inspect the other stations.

The paintings leave the mechanism open. This pass uses ceramic side shields, an amber optical sight and a short rotary cluster. Each station has a pedestal fitted to its deck height. The port and starboard mounts share geometry and animate independently. The three muzzle attachments follow the rotor. Five full turns bring the cluster back to its original orientation at frame 121.

| Station | Distance aft of bow | Offset from centerline | Traverse from forward | Parked heading |
|---|---:|---:|---:|---:|
| Fore | 35 m | 6 m | 18–90° | 25° |
| Waist | 98.52 m | 11 m | 25–150° | 60° |
| Aft | 150 m | 10 m | 38–170° | 148° |

Select controls by prefix, for example `PD Port Fore` or `PD Starboard Waist`. Traverse uses local Z, positive to port and negative to starboard. Elevation uses local X from level to 75° above the deck. The rotor turns about local Y. The angles and timing are provisional. The animation uses the [combat design](../../design/combat.md) target of 240°/s as a ceiling on traverse. Automatic interception belongs to the later Godot implementation.

**Clearance review.** The first review missed a 1.03 m overhang on both bridge platforms. Moving the two waist mounts 1.52 m aft centered their pedestals on the flat deck, leaving 0.49 m fore and aft. See [both platforms from above](pd-platforms.png). Separate motion tests caught Turret A touching the fore barrel clamp when the forward mounts turned aft. Both now stop at broadside. The preview already stayed within that limit.

**Firing visuals.** A level Turret A turned 16° to port can aim through the forward port cluster when it is at 90° traverse and 55° elevation. The meshes remain separate. Coordinate visible shots in Godot as for the A/B case below. Gameplay obstruction and friendly fire remain disabled.

[Port](pd-port.png) · [Starboard](pd-starboard.png) · [Bow](pd-bow.png) · [Stern](pd-stern.png) · [Dorsal](pd-plan.png) · [Ventral](pd-ventral.png) · [Paintings](reference-set.pdf)

**Autocannon review** — [Autocannon animation](autocannons.mp4) · [Blender master](../../../art_source/akizuki.blend) · [Aft close-up](ac-aft.png)

## Twin flank autocannons

![Port forward autocannon at rest](autocannons.png)

Select the Forward autocannon camera and press Ctrl + Numpad 0. Select the Aft autocannon camera and press Ctrl + Numpad 0 to inspect the rear mount. Play frames 1–120 at 24 fps. The forward pairs rise 8° and the aft pairs depress 9°. Each pair fires six alternating shots. The upper barrel leads, with six frames between shots. Each barrel retracts 0.245 m and returns to rest in eight frames. The timing and travel are provisional.

The four mounts retain the approved vertically stacked layout. The forward and aft muzzles sit 47 m and 127 m aft of the bow at rest. The 1.12 m vertical spacing and 4.74° outward angle keep the aft pair clear of the forward cheeks. Each fixed receiver has a dark pivot, twin guide sleeves and an amber indicator panel. Both barrels aim together. Each has its own recoil slide.

| Control after the mount prefix | Blender axis | Motion |
|---|---|---|
| traverse | Local Z | 4.74° to 30° outboard, positive on port and negative on starboard |
| elevation | Local X | 12° below to 12° above level |
| recoil Upper / Lower | Local Y | Negative travel along the barrel |
| muzzle Upper / Lower | Local +Y | Attachment for future effects |

The prefixes are `AC Port Fore`, `AC Port Aft`, `AC Starboard Fore` and `AC Starboard Aft`. Each has its own controls. The pivot boot seats inside the fixed receiver. The chosen ranges are mechanical limits for this preview.

The first independent review of the six views caught the ivory lower armor covering the rear receiver bands. Both aft skirts now have a recessed shoulder. The fixed receivers and their bands are checked against the plates for mesh intersections. The second review confirmed that the rear bands are visible and all six views retain the approved placement and silhouette.

[Port](ac-port.png) · [Starboard](ac-starboard.png) · [Bow](ac-bow.png) · [Stern](ac-stern.png) · [Dorsal](ac-plan.png) · [Ventral](ac-ventral.png) · [Paintings](reference-set.pdf)

**Heavy battery review** — [Heavy cannon recoil](heavy-cannons.mp4) · [Blender master](../../../art_source/akizuki.blend) · [Bow](heavy-bow.png) · [Profile](heavy-port.png)

## Fixed heavy bow cannons

![The heavy battery under the white prow](heavy-cannons.png)

Select the Heavy battery camera and press Ctrl + Numpad 0. Play frames 1–120 at 24 fps. The port gun starts retracting at frame 22 and the starboard gun at 68. Each reaches 2.45 m of recoil in three frames and returns to rest by the 36th frame after firing. The stagger, travel and timing are provisional for this mechanical preview.

The ship aims the guns. Each `Heavy socket` holds its stepped collar and armored receiver stationary. The `Heavy recoil Port` and `Heavy recoil Starboard` controls move their own hollow barrels along local −Y. Each `Heavy muzzle` follows the lip for future effects. The amber lights on the housings stay fixed.

At rest both muzzles are flush with the nose, 9 m apart at Z = −13 m. The first collar crossed the clearance sample at station 29 m. Moving its leading edge aft to 29.14 m restored the open gap. The independent review confirmed a single barrel silhouette on both sides, a straight lower nose edge, matching muzzle heights and exposed barrels in plan. The original dorsal painting omits those visible sections.

[Port](heavy-port.png) · [Starboard](heavy-starboard.png) · [Bow](heavy-bow.png) · [Stern](heavy-stern.png) · [Dorsal](heavy-plan.png) · [Ventral](heavy-ventral.png) · [Paintings](reference-set.pdf)

**Ventral review** — [Turret C animation](turret-c.mp4) · [Blender master](../../../art_source/akizuki.blend) · [Underside](c-ventral.png)

## Ventral turret C

![Turret C mounted beneath the keel](turret-c.png)

Select the Turret C camera and press Ctrl + Numpad 0 and play frames 1–120 at 24 fps. C turns 19° to port and aims 18° below the ship. The port barrel recoils at frame 38 and the starboard barrel at 54. Each travels 1.27 m over two frames before returning. All three turrets animate together, with independent aiming and recoil. The timing is provisional.

The socket sits on the keel 79 m aft of the bow at Z = −20 m. The 180° rotation about local Y keeps the barrels pointing forward. Positive local X elevation aims downward from 0° to 35°. Negative local Z traverse turns C to port, the reverse of the dorsal mounts. The recoil and muzzle names follow the ship’s port and starboard sides. C shares the A and B meshes.

The independent review checked the six views against the [painted references](reference-set.pdf), using the approved correction for C in profile. Both profiles show the bearing seated against the keel. Bow, stern and underside confirm the centerline position. The dorsal silhouette is unchanged.

[Port](c-port.png) · [Starboard](c-starboard.png) · [Bow](c-bow.png) · [Stern](c-stern.png) · [Dorsal](c-plan.png) · [Ventral](c-ventral.png)

The level barrel axes remain at Z = −23.9 m. The upper muzzle rims cleared the forward armor by 2.94 m at the turret stage. The current clearance is 2.55 m. The detailed housing extends 0.555 m below the original blockout. The ship now measures **70.275 m from turret C to mast tips at rest**.

**Dorsal review** — [Paired animation](dorsal-pair.mp4) · [Blender master](../../../art_source/akizuki.blend) · [A close-up](turret-a.png) · [Full ship](pair-overview.png)

## Forward turret A and raised turret B

![Forward and raised twin turrets at rest](dorsal-pair.png)

Select the Dorsal pair camera and press Ctrl + Numpad 0 and play frames 1–120 at 24 fps. A turns 21° to starboard and elevates 12°. B turns 28° to port and elevates 15°. The barrels recoil in sequence, starting with A starboard at frame 34, B port at 42, A port at 50 and B starboard at 58. Frame 121 matches frame 1. These timings are provisional.

A shares B’s meshes. Edit the geometry once to update both mounts. Each has its own socket, controls and animation. Use the same names and axes in the table below with the prefix `A` for the forward mount. The close-up hides B for clarity.

A sits 55 m aft of the bow. Lowering its deck from 7.1 m to 6.5 m accommodates the taller housing. With both turrets level, the lower rims of B’s muzzles clear the top of A by **2.235 m**. An independent comparison against the six paintings confirmed the seating, centerline spacing and forward separation.

[Port](pair-port.png) · [Starboard](pair-starboard.png) · [Bow](pair-bow.png) · [Stern](pair-stern.png) · [Dorsal](pair-plan.png) · [Ventral](pair-ventral.png) · [Reference paintings](reference-set.pdf)

**Firing paths.** All four barrels clear the ship throughout the preview. When both mounts face forward with B level and A elevated 25°, both B sight lines hit A’s tubes. The Blender test verifies this case. For Godot, coordinate the visible firing sequence to avoid showing shots through A. Gameplay obstruction and friendly fire remain disabled by design.

## Approved Turret B study

[Original animation](turret-b.mp4) · [Close-up](turret-b.png)

| Engineering concept | Blender assembly |
|---|---|
| ![Turret concept](turret-b-study.png) | ![Modeled gunhouse](turret-b.png) |

![Turret B directly ahead of the bridge](assembly-overview.png)

Select the Turret B camera for the mounted close-up. Play frames 1–120 at 24 fps. B turns 28° to port, elevates 15°, fires alternate barrels and returns to idle. Frame 121 matches frame 1. On the timeline the port shot starts at 42 and the starboard shot at 58. Each barrel travels 1.27 m back along its own axis. This is a mechanical preview. The timing, recoil distance and limits are provisional.

| Blender control | Local axis | Function |
|---|---|---|
| B traverse | Z | Turns the housing on the stationary segmented base, limited to 100° either side of forward |
| B elevation | X | Tilts the shared cradle from level to 35° |
| B recoil Port / Starboard | Y | Slides each tube independently, negative for recoil |
| B muzzle Port / Starboard | +Y | Follows the corresponding moving muzzle |

The heavy pair is fixed forward and aims with the ship. Each medium turret tracks independently within its structural limits. C depresses below the hull. The light autocannons have limited traverse. **All weapon groups are detailed and animated in Blender**, including six independent point-defense mounts.

### Earlier B review with placeholder A

| View | Original painting | B stage | Finding |
|---|---|---|---|
| Port | [Side](port-study.png) | [Side](assembly-port.png) | B retains the raised mounting at station 86 m. |
| Starboard | [Side](starboard-study.png) | [Side](assembly-starboard.png) | The housing clears the sloping bridge front. |
| Bow | [Forward](bow-study.png) | [Forward](assembly-bow.png) | The paired rims remain 2.29 m above A at rest. |
| Stern | [Aft](stern-study.png) | [Aft](assembly-stern.png) | The bridge masks B as expected. |
| Dorsal | [Plan](dorsal-study.png) | [Plan](assembly-plan.png) | The centerline pivot and twin barrels follow the approved blockout. |
| Ventral | [Underside](ventral-study.png) | [Underside](assembly-ventral.png) | The underside and exposed C mount are unchanged. |

The first independent review found that the pale central drum obscured the boundary between the two guide collars. The revised assembly has a darker recess, darker barrels and a narrow divider. Its first cap touched the turntable and roof seal. Reducing the cap radius and thinning the turntable restored clearance. The second visual review found no significant remaining issues. Surface wear and material finishing remain for a later pass.

## Approved blockout

[Six reference and render pairs](orthographic-review.pdf) · [Silhouette overlays](blockout-fit.pdf) · [Painted references](reference-set.pdf)

![Akizuki from above the port bow](blockout-overview.png)

The original blockout of the [FF-01 assault frigate](../../design/fleet.md) measures **180 m long, 35.22 m across the raised insignia and 69.72 m from turret C to mast tips**. The armor spans 35 m. The blockout uses flat colors to separate the armor, machinery and weapons.

### Corrected profiles

![Port elevation showing the ventral turret](blockout-port.png)
![Starboard elevation showing the same turret below the keel](blockout-starboard.png)

These renders supersede the paintings for the lower gun placement. Turret C hangs below the keel at station 79 m. Its level barrels sit at Z = −23.9 m, with 2.75 m between their upper surface and the lowest forward armor. Both side views show one heavy bow barrel because its twin is directly behind it.

| Above | Below |
|---|---|
| ![Deck layout](blockout-plan.png) | ![Underside layout](blockout-ventral.png) |
| [Bow](blockout-bow.png) | [Stern](blockout-stern.png) |
| ![Paired forward guns](blockout-bow.png) | ![Twin drives](blockout-stern.png) |

![Aft quarter showing 18 m of exposed drives](blockout-drives.png)

![Grayscale fleet thumbnail](blockout-thumbnail.png)

### What to inspect in Blender

Select the named camera in the Outliner and use Ctrl + Numpad 0. Port and Plan carry the approved paintings at 42% opacity. Starboard and Ventral carry supplementary references. Use a 2:1 render frame for these four views and 2:3 for Bow and Stern. The original artwork stays intact for comparison.

- The heavy bow pair sits 9 m apart. The approved overhead omits the exposed barrels. Their spacing follows the ventral view.
- A and B sit 55 and 86 m aft of the bow. Each medium turret has a traverse parent (local Z) and elevation child (local X). Select them in the Outliner, for example `C traverse` and `C elevation`. The six original point-defense positions now carry rotary mounts.
- Drive centers sit 15 m apart. The port and starboard masts share a rake and overlap in profile.

## Original concept

[Approved profile and plan at 180 m](alignment.pdf)

![Akizuki with a wedge bow, stepped guns and twin drives](../../art/akizuki.png)

Keep the low chisel bow, exposed lower guns and stepped silhouette from the [fleet painting](../../art/frigates.png). At tactical distance the two deck guns should read separately against the bridge. At close range preserve the dark recessed panels, amber windows, three gold stars and paired vermilion stripes.

## Additional views

| Bow | Stern |
|---|---|
| ![Two heavy gun bores below the beak](bow-study.png) | ![Two circular drives with cyan throats](stern-study.png) |

**Bow gun spacing.** The bow shows 218 pixels between centers across an 800 pixel beam, about 9.5 m at 35 m wide. The underside shows about 85 pixels across a 1,706 pixel hull length, or 9.0 m. Start with X = ±4.5 m. Keep barrel diameter near 4 m using the approved profile. The larger rings in the bow view include the collars.

![Ventral view of the paired bow guns, recessed second mount and keel](ventral-study.png)

**Underside.** The original ventral painting locates turret C along the ship. Use the corrected side renders above for its height. The exposed bow barrels extend beyond the tapered armor in plan. Include their outlines in the overhead blockout even where the approved dorsal painting omits them.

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

| Landmark | Port estimate | Plan estimate | Blockout |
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

## Visual review

**Approved departure from the paintings** — Leave the side, deck and keel recesses free of raised X braces. Keep the straight keel ribs. A painted or normal-map treatment is an option for the texture pass.

[Compare each original painting and its revised Blender view](orthographic-review.pdf). For the [previous blockout](https://github.com/cascul-blip/spaceD/tree/a86b836/docs/models/akizuki), the mechanical checks passed even though the two dorsal turrets looked crowded from ahead.

| View | Painting and model comparison | Decision |
|---|---|---|
| Port | White plating drooped into the opening and a gray wedge filled the gun recess. | Hold the white edge at Z = −5.6 m through the first 36 m, cut back the spine and expose the stepped collars. |
| Starboard | The old chin rails covered the breech. A short edge protruded beneath the new surround. | Replace the rails with angled jaws that meet the lower skirt. |
| Bow | The upper barrels nearly touched the lower roof. A flat underside also hid the V between the cheek plates. | Lift B by another 1.75 m at the same station and slope the inner armor toward a narrow center ridge. The level muzzle rim clears A by 2.29 m. |
| Dorsal | Solid shoulders covered the trusses and the three-star markings were missing from above. | Keep both bays open and carry the stars onto the deck. Keep the paired masts aligned in profile. |
| Ventral | A broad gray plate replaced the ribbed central channel. | Split the belly armor around a dark channel with straight ribs. Retain the projecting turret C. |
| Stern | A deep slab below the nozzles and a narrow cap made the engines appear high. | Taper the underside and widen the saddle. Keep the drive axes from the registered port elevation. They still sit higher than in the stern painting. |

Round one identified the primary differences. Round two caught the flattened V and projecting edges left by the first changes. The independent reviewer compared all six revised views in round three and found no remaining substantial blockout discrepancies. Small service panels, surface markings and nozzle internals remain for detailing.

The reopened mesh is checked at one-meter intervals from station 1 through 29. At each station a vertical ray checks the lower white edge and three transverse rays check the gap above the gun. The turret test requires more than 2 m of separation between the lowest rim of B and the roof of A.

## Earlier mechanical review

The first review of [the original blockout](https://github.com/cascul-blip/spaceD/tree/74b4d45/docs/models/akizuki) found two clearance problems. The second review independently verified both fixes and closed the mechanical review.

| Finding | Change | Verification |
|---|---|---|
| The inner light barrels cut into the hull and the aft guns aimed into the forward armor. | Stack the two barrels on each flank mount vertically and angle them outward by 4.7°. | Each of the eight barrels touches only its own mantlet. All 288 rays sampled around the muzzle rims cleared the ship in the second review. |
| Turret A obscured the bottom 0.16 m of B’s projected muzzle rims even though the centerlines cleared. | Raise B’s deck and mount together by 0.70 m, keeping its station at 86 m. | That pass left 0.54 m of clearance. The subsequent visual review increased it to 2.29 m. |

The regression script checks light barrel contacts, five rays per light barrel and B’s vertical clearance. The denser rim sampling was a separate review check. The command tower pass follows this earlier review. Engine detailing is pending.

## Verification and reproduction

The reopened master passed the length and beam checks, bow gun profile comparison and camera endpoint tests. The level firing tests cast a ray from each medium barrel forward and on both broadsides. All 18 rays cleared the ship. The medium turret check samples each turret over all 121 frames including loop closure, then 84 poses with the other turrets at rest, at 10° traverse intervals and 0°, 15°, 25° and 35° elevation. It checks moving surfaces against nearby ship geometry, the cradle against the housing, five sight lines per muzzle and each recoil peak. For C it also checks each barrel at full recoil in all 84 positions, adding 168 checks. The axle seats are intentional contacts. These checks sample motion and do not certify continuous collision clearance between poses.

Run from the repository root with Blender 4.3.2. This checks the existing file without saving changes.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/review_akizuki.py -P art_source/scripts/check_turret_b.py -P art_source/scripts/check_bow_cannons.py -P art_source/scripts/check_autocannons.py -P art_source/scripts/check_pd.py -P art_source/scripts/check_bridge.py -P art_source/scripts/check_drives.py -P art_source/scripts/check_stern.py -P art_source/scripts/check_aft_hull.py -P art_source/scripts/check_main_hull.py -P art_source/scripts/check_bow_armor.py
```

The heavy battery check samples 121 frames including loop closure. It checks recoil peaks, muzzle positions, five rays through each bore and moving barrels against the forward hull and fixed housings.

The autocannon check verifies eight muzzle positions, 24 recoil peaks, loop closure, five sight lines per barrel and mesh contacts over 121 frames. It also checks each pair at four traverse angles and five elevations with barrels extended and fully retracted, for 160 additional combinations. The only intended moving contact with the receiver is the pivot boot.

The waist check requires all four corners of each pedestal plus a 0.25 m margin to sit on the flat shoulder. The point-defense check also covers deck contact, five sight lines per muzzle, moving parts against the surrounding ship, tracking speed and loop closure. It samples 121 frames, 252 additional aiming poses and 1,300 combinations of Turret A headings and forward mount elevations at the broadside stops. The axle intentionally seats in the fork. The final check reproduces the known sight-line conflict.

The bridge check follows mesh contacts from hull surfaces through the tower so a floating assembly cannot pass by touching only its own fittings. It also checks both mast axes and cap heights, rib connections and lens clearance, the lit pane count, B’s roof clearance and the waist mounts at rest. The weapon checks above cover their sampled motion.

The drive check follows mesh contacts from the shields to each engine component, verifies separation and exit planes, then casts 24 rays into each chamber and 24 onto each cyan ring.

The stern check verifies the antenna height, cap width and contact with the communications module. It follows surface contacts from the hull through the stern plates and fittings and checks that the new armor clears the engine meshes.

The aft hull check traces surface contacts back to the hull for all 390 components. It verifies linked port meshes and casts rays from outside the ship to check visibility of the 52 belt lamps, 12 keel markers and four inspection lids.

The main armor check verifies linked pairs and traces contacts from the hull to the new components. It also casts rays toward the ten corners and center of each of the 18 gold stars to catch covered points. A second set of rays checks that the armor supports the entire outline of each star.

The bow armor check traces surface contacts from the hull and fixed gun housings through all 130 pieces. It checks the paired meshes and casts rays toward lights, fasteners and receiver trim. The ship review samples the lower nose edge and open gap at 29 stations. The heavy cannon check covers both moving barrels over 121 frames.

To render the current bow and ship views, run this command from the repository root.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_bow_armor.py
```

To reproduce the main hull review, use the archived master at 07fe69d.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_main_hull.py
```

To reproduce the aft hull review, use the archived master at 3374c94.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_aft_hull.py
```

To reproduce the pylon and stern review, use the archived master at 25dd2df.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_stern.py
```

To reproduce the earlier engine views, use the drive master at 7f18ce2.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_drives.py
```

To reproduce the bridge views, use the archived tower master at 62330c1.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_bridge.py
```

To reproduce the earlier point-defense views and clip, use the archived master at 1d520a9.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_pd.py -- stills clip
ffmpeg -y -framerate 24 -start_number 1 -i /tmp/ak-pd-%03d.png -frames:v 120 -vf 'hqdn3d=4:3:5:4' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart docs/models/akizuki/point-defense.mp4
```

To reproduce the earlier autocannon views and clip, use the archived master at b046d03.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_autocannons.py -- stills clip
ffmpeg -y -framerate 24 -start_number 1 -i /tmp/ak-ac-%03d.png -frames:v 120 -vf 'hqdn3d=4:3:5:4' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart docs/models/akizuki/autocannons.mp4
```

To reproduce the earlier heavy battery views and clip, use the archived master at 1e14057.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_heavy.py -- stills clip
ffmpeg -y -framerate 24 -start_number 1 -i /tmp/ak-heavy-%03d.png -frames:v 120 -vf 'hqdn3d=4:3:5:4' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart docs/models/akizuki/heavy-cannons.mp4
```

To reproduce the earlier C views and clip, use the archived C-stage master (b1dbe7b).

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_turret_c.py -- stills clip
ffmpeg -y -framerate 24 -start_number 1 -i /tmp/ak-c-%03d.png -frames:v 120 -vf 'hqdn3d=4:3:5:4' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart docs/models/akizuki/turret-c.mp4
```

To refresh the paired views and animation from the archived A-stage master (29ea08b), run these commands. The original B-only renders above are archived from before A was installed.

```sh
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/render_turret_a.py -- stills clip
ffmpeg -y -framerate 24 -start_number 1 -i /tmp/ak-pair-%03d.png -frames:v 120 -vf 'hqdn3d=4:3:5:4' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart docs/models/akizuki/dorsal-pair.mp4
```

**Full rebuild only.** The following rebuild overwrites the editable master, blockout renders and comparison PDFs. Install B, A, C, the heavy cannons, autocannons, point defense, the command tower, the twin drives, the stern, the aft hull, the main armor and the bow armor in that order. The stern script replaces the original short antenna. Save manual edits separately first. The overlay step uses Python with Shapely and ReportLab to project the evaluated faces from the intermediate akizuki-mesh.json file.

```sh
blender -b --python-exit-code 1 -P art_source/scripts/build_akizuki.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/review_akizuki.py -- project render
python art_source/scripts/fit_akizuki.py
python art_source/scripts/compare_akizuki.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/turret_b.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/turret_a.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/turret_c.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/bow_cannons.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/autocannons.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/point_defense.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/command_tower.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/drives.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/stern.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/aft_hull.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/main_hull.py
blender -b art_source/akizuki.blend --python-exit-code 1 -P art_source/scripts/bow_armor.py
```

**Next review** — Apply the clean finish to the four twin flank autocannon mounts, then review point defense.
