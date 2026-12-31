# SC-01 · Suzume

Copied from the [ship worksheet](../ship-template.md) and populated for the Phase 1 painted orthographic reference package.

## Start here

- **Current review** — Phase 3 stealth-faceted layered armor detailing (overlapping ceramic carapace shells over dark recessed chassis, 3D carve-outs for cheek/shoulder/waist/aft bays, ventral chin/bridge/radiator armor, Akizuki-style faceted gold stars & dark-bordered vermilion stripes, preserved nose sensor array & whiskers): [Whole ship](assembly-overview.png) · [Aft quarter](assembly-drives.png) · [Flank close-up](assembly-flank.png) · [Stern close-up](assembly-stern-detail.png) · [Sensor close-up](compare-sensor.png) · [Port](assembly-port.png) · [Starboard](assembly-starboard.png) · [Plan](assembly-plan.png) · [Ventral](assembly-ventral.png) · [Bow](assembly-bow.png) · [Stern](assembly-stern.png) · [Blender master](../../../art_source/suzume.blend)
- **Last approved** — Phase 2 blockout (`12.000 m × 6.280 m × 3.939 m`, 3-round adversarial review + post-cap cheek-lamp fix; archive preserved in `blockout-*.png`, `overlay-*.png`, `compare-{profiles,ends,all}.png`).
- **Preserve** — Exact `12.000 m × 6.280 m × 3.937 m` envelope, twin forward sensor whiskers (`±0.60 m`, `Z = −0.52 m`, tip `Y = +6.000 m`), open U-shaped nose fork, centered optical turret (`Z = −0.36 m`), continuous paired vermilion stripes (`/` port, `\` starboard), three gold stars on each aft shoulder, clean `Hull_Chassis` / `Armor_*` ↔ `Aft_EngineCollar` ↔ `Engine_Shroud_Outer` seams, and the approved `blockout-*.png` archive.
- **Next step** — User review of the redesigned stealth-faceted layered armor model. Once approved, proceed to **Phase 4** (Godot LOD 0–3 export script + viewer registration).

## Design brief

| Item | Decision |
|---|---|
| Faction, class and role | Hoshi no Tami · Scout (`SC-01`) · Fast reconnaissance, resource detection, light autocannons. Built in groups of three (150 Metal, 30 Gas, 12 s); speed 500 m/s; 180° turn in 1 s; docks with mothership or jumping carrier for long-range travel; eligible for free mothership repairs. Suggested full dock time 5 s; 0.3 s detonation delay, 0 m blast radius. Draws fine sharp contrails. |
| Master concept and roster entry | [docs/art/strike.png](../../art/strike.png) (top-left panel) · [docs/design/fleet.md](../../design/fleet.md) (`SC-01`, Suzume, 12 m) · [docs/design/fleet-gallery.md](../../design/fleet-gallery.md). Note: requested as "Suzumi", normalized to repository roster spelling **Suzume**. |
| Recognition feature at tactical zoom | Long twin forward sensor whiskers extending ahead of a large amber tandem bubble canopy, compact dart fuselage with a single tall dorsal tail fin, stubby downward-angled swept wings, and one large rear thruster. |
| Length in meters, endpoints and measurement pose | **12.00 m** nominal from the forward tips of the sensor whiskers (`station 0.00 m`) to the flat aft rim of the engine exhaust nozzle (`station 12.00 m`), excluding exhaust plumes. Fixed cruise/reference pose (no deployable boom or folding gear shown in concept). |
| Origin, height datum and axes | Metric units (1 Blender unit = 1 m). Origin `(0, 0, 0)` halfway between length endpoints (`Y = 6.0 − station`), on the centerline (`X = 0`), at the **main engine axis height** (`Z = 0`). Forward is `+Y`, port is `−X`, starboard is `+X`, up is `+Z`. glTF export maps forward to Godot `−Z`. |
| Port and starboard differences | Bilaterally symmetrical across `X = 0`. Both flanks mirror the three gold stars and paired diagonal vermilion stripes (`/` on port viewed from `−X`, `\` on starboard viewed from `+X`, running forward-down to aft-up in 3D). |
| Moving assemblies and clearance needs | **None established in concept.** Inapplicable unless a movable sensor gimbal, canopy hatch, or landing gear is added later. Keep the central optical sensor lens recessed inside the forked nose bay without intersecting the whisker collars. |
| Inferred or undecided features | (1) **Light autocannons** are listed in `fleet.md` (`SC-01`) but no protruding wing gun pods appear in `strike.png`; confirm whether to model them as flush/recessed cheek muzzle ports tucked below/beside the whisker roots. (2) **Ventral underside** (dark central mechanical keel bay, access hatches, belly radiator grille) is proposed from Hoshi no Tami palette language. (3) **Stern interior** (radial vanes and recessed cyan louvered ring) is proposed with no exhaust flare obscuring hardware. (4) **Whisker physical thickness** at RTS/LOD3 distances should be thickened enough to survive decimation. (5) **Wing anhedral angle** and **canopy/pilot interior detail** at tactical zoom remain to be tested in blockout. |

## Reference alignment

Approved-candidate orthographic studies derived from [docs/art/strike.png](../../art/strike.png) (top-left panel, cropped without label text for image generation). All images use neutral diffuse lighting, plain warm off-white background (`~#F5F5F0`), no borders, no cast shadows, no text, and no exhaust plumes. Pixel coordinates are measured from the top-left corner (`x` rightward, `y` downward).

| View | File | Canvas in pixels | Bow / stern pixels | m per pixel | Ortho scale in m | Camera XYZ in m |
|---|---|---|---:|---:|---:|---|
| Port | [port-study.png](port-study.png) | 1344 × 756 | `x = 52 / 1292` (span 1240 px) | 0.009677 | 13.006 m | `−30.000, 0.000, 0.213` |
| Starboard | [starboard-study.png](starboard-study.png) | 1344 × 756 | `x = 51 / 1291` (span 1240 px, mirrored from port) | 0.009677 | 13.006 m | `30.000, 0.010, 0.213` |
| Dorsal | [dorsal-study.png](dorsal-study.png) | 1344 × 756 | `x = 71 / 1279` (span 1208 px) | 0.009934 | 13.351 m | `0.000, 0.030, 30.000` |
| Ventral | [ventral-study.png](ventral-study.png) | 1344 × 756 | `x = 71 / 1280` (span 1209 px) | 0.009926 | 13.340 m | `0.000, 0.035, −30.000` |
| Bow | [bow-study.png](bow-study.png) | 1152 × 864 | `x = 64 / 1087` (1023 px across 6.278 m beam) | 0.006137 | 7.070 m | `0.000, 30.000, 0.687` |
| Stern | [stern-study.png](stern-study.png) | 1152 × 864 | `x = 64 / 1087` (1023 px across 6.278 m beam) | 0.006137 | 7.070 m | `0.000, −30.000, 0.687` |

**Camera registration notes:**
- **Port / Starboard** look along `+X` / `−X` with `+Z` up. Port puts the bow left (`x = 52`); starboard is mirrored horizontally so the bow faces right (`x = 1291`). Height datum is the main engine centerline (`y = 400.0 px` in port).
- **Dorsal / Ventral** look along `−Z` (with `+X` up) / `+Z` (with `−X` up). Both put the bow left (`x = 71`). Centerline sits at `y = 378.0 px` in both views. Ventral matches dorsal's bounding box within 1 px on all four edges (`6.283 m` vs `6.288 m` beam).
- **Bow / Stern** look along `−Y` / `+Y` with `+Z` up. Both share identical outer bounding boxes (`x = 64..1087`, `y = 134..708`, `H/W = 0.561`). Engine centerline `camZ = 0.687 m` is derived from the stern cyan nozzle ring center (`y = 544.0 px`). Bow `camZ` assumes the same framing until aligned in Blender.

### Key envelope dimensions (measured from studies)

| Dimension | Port | Dorsal / Ventral | Bow / Stern | Adopted target for blockout |
|---|---:|---:|---:|---|
| Length (whisker tips to exhaust rim) | 12.00 m | 12.00 m | — | **12.00 m** (roster nominal) |
| Beam (wingtip to wingtip) | — | 6.28 m / 6.29 m | 6.28 m (scaled to dorsal) | **6.28 m** (`±3.14 m`) |
| Overall height (wingtip bottom to fin tip) | 3.96 m (`Z = −1.71..+2.25 m`) | — | 3.52 m (`Z = −1.01..+2.52 m` vs stern axis) | **3.96 m** (follow Port profile elevations; see note below) |
| Fuselage width at mid-aft shoulders (`st ~7.0 m`) | — | 2.89 m (`±1.45 m`) | — | **~2.90 m** |
| Engine shroud outer diameter (`st ~10.8 m`) | 1.93 m | 2.03 m | ~2.0 m | **~2.00 m** circular (`R ≈ 1.00 m`) |
| Whisker spacing (center to center) | — | 1.20 m (`±0.60 m`) | 1.44 m (bow) | **1.20 m** (`±0.60 m`, follow dorsal) |
| Exhaust cyan ring diameter | — | — | 1.10 m × 1.24 m (stern oval) | **~1.15–1.20 m** circular |

### Station comparison (meters aft of forward whisker tips)

| Landmark | Port | Dorsal | Adopted value and reason |
|---|---:|---:|---|
| Whisker tips (forward endpoint) | 0.00 m | 0.00 m | **0.00 m** — fixed roster length datum. |
| Whisker thick root collar start | 2.66 m | 2.64 m | **2.65 m** — views agree within 0.02 m. |
| Ivory nose prong tip | 3.17 m | 3.11–3.15 m | **3.15 m** — views agree within 0.04 m. |
| Central optical sensor lens front | 3.20 m | 3.49 m | **3.20 m** (propose; port places lens more forward between prongs, dorsal recesses it 0.29 m further aft). Confirm in blockout. |
| Canopy amber glass front | 4.30 m | 4.37 m | **4.32 m** — views agree within 0.07 m; top dome reaches `Z = +1.24 m` in port. |
| Canopy amber glass rear | 6.92 m | 7.03 m | **6.96 m** — views agree within 0.11 m. |
| Belly lowest point (excluding wing) | `Z = −1.26 m` | — | **`Z = −1.26 m`** mid-hull belly from port. |
| Wing root leading edge (`y = 225 px`) | — | 7.21 m | **7.21 m** — dorsal sets deck/wing root span; verify fairing transition in blockout. |
| Paired red stripes (lower fwd to upper aft) | 7.87–9.12 m | 7.86–9.32 m (stbd) | **7.87–9.12 m** — port sets side-flank slant and wrap; dorsal inner edge ends near `9.26–9.32 m`. |
| Three gold stars (span, fwd to aft) | 8.06–8.92 m | 8.23–9.11 m | **8.06–8.92 m** — follow port for longitudinal flank placement (0.18 m variance). |
| Dorsal fin ivory leading fairing | 8.39 m (`y = 260 px`) | 8.14 m (midline) | **8.15–8.39 m** — blended leading root rising from spine fairing aft of canopy. |
| Dorsal fin amber tip aft end | 10.17 m (peak 10.09 m) | 10.42 m | **10.17 m** — follow port profile (dorsal fin runs 0.25 m further aft over the shroud). |
| Wingtip chord (fwd to aft corner) | 8.82–9.74 m | 8.64–9.51 m | **8.75–9.60 m** (approx.) — ~0.20 m variance between port and dorsal; lock wing sweep in blockout. |
| Wingtip amber nav light | 9.49–9.64 m | 9.25–9.42 m | **Aligned to trailing tip corner** (`~0.20 m` variance). |
| Engine brass front collar transition | ~10.09–10.29 m | ~10.22–10.42 m | **~10.20 m** — closely matched across both views. |
| Exhaust nozzle exit plane (aft endpoint) | 12.00 m | 12.00 m | **12.00 m** — fixed roster length datum, flush rim with no plume. |

### Reconciling cross-view differences

- **Height and wing anhedral (Port vs Bow/Stern):** Port reads `3.96 m` total height (`fin +2.25 m`, `wingtip −1.71 m`), while Bow/Stern read `3.52 m` (`fin +2.52 m`, `wingtip −1.01 m` relative to stern engine axis). The vertical proportion difference (`0.44 m` overall, `0.70 m` on wingtip drop) comes from image generation flattening the wing anhedral and shifting the engine center downward in the end views. **Proposal:** follow Port profile elevations (`fin +2.25 m`, `wingtip −1.71 m`, `belly −1.26 m`) and use Bow/Stern for cross-section beveling, fin thickness, and nozzle radial detail.
- **Whisker spacing (Dorsal vs Bow):** Dorsal measures `1.20 m` (`±0.60 m`) center-to-center; Bow paints them slightly wider at `1.44 m` (`±0.72 m`). **Proposal:** follow Dorsal (`1.20 m`, parallel straight forward from the nose prongs).
- **Optical lens depth (Port vs Dorsal):** Port shows the round optical lens nose starting at `3.20 m`; Dorsal seats it slightly deeper at `3.49 m`. **Proposal:** follow Port (`3.20 m`) so the lens remains clearly visible in profile between the prongs.
- **Bow wing dark edge trim:** In `bow-study.png`, dark charcoal trim appears slightly along the lower/trailing edge peeking beneath the ivory leading edge, whereas `dorsal-study.png` places the dark charcoal flap strip exclusively on the trailing edge. Keep the leading edge ivory and the trailing edge dark charcoal in 3D.
- **Handedness check:** Symmetrical ship. Starboard view (`starboard-study.png`) is an exact horizontal mirror of `port-study.png`, preserving station alignment and matching diagonal stripe wrap on both sides (`/` on port, `\` on starboard). Both dorsal and ventral put the bow at left.
- **Dorsal vs ventral symmetry:** Both views share a midline at `y = 378.0 px` (`±1 px` across the full dorsal span) and parallel whiskers within `0.5 px`.

- [x] Generate port and dorsal studies first, measure landmarks, and record disagreements and proposed resolutions above.
- [x] Add starboard (mirrored), ventral, bow and stern views. Check equipment counts and handedness.
- [x] Reopen the Blender master (`art_source/suzume.blend`) and confirm all 6 packed references load on their registered cameras (`Bow`, `Plan`, `Port`, `Starboard`, `Stern`, `Ventral`) and line up at both ends (`Y = −6.000..+6.000 m`, `X = −3.140..+3.140 m`, `Z = −1.689..+2.250 m`).

## Review log

Link the evidence in each row. Keep approved and proposed choices distinct.

| Stage | Evidence | Decision or follow-up |
|---|---|---|
| Reference pair | [Port](port-study.png) and [Dorsal](dorsal-study.png) beside [concept](../../art/strike.png) | Approved to advance to blockout. |
| Six-view package | [Starboard](starboard-study.png), [Ventral](ventral-study.png), [Bow](bow-study.png), [Stern](stern-study.png) | Approved with documented Port/Dorsal reconciliations. |
| Blockout | [Overview](blockout-overview.png), [Aft quarter](blockout-drives.png), [Port overlay](overlay-port.png), [Plan overlay](overlay-plan.png), [Profile sheet](compare-profiles.png), [End sheet](compare-ends.png), [Grayscale thumbnail](blockout-thumbnail.png) | **Approved** (`12.000 × 6.280 × 3.939 m`). 3-round adversarial review completed; archive retained. |
| First assembly | [Close-up vs reference](compare-sensor.png), [Sensor close-up](assembly-sensor.png), [Whole ship](assembly-overview.png), [Bow](assembly-bow.png), [Port](assembly-port.png), [Plan](assembly-plan.png) | **Nose, sensor bay & twin whiskers detailed** (`12.000 × 6.280 × 3.939 m` preserved). Built inside-out: dark nose subframe, separated beveled ivory armor plates (~3 cm seam gap), aft fillet softening the prong step, framed louvered amber cheek lamps, tip indicator lamps, seam latches, provisional flush under-prong emitter ports, octagonal bay frame, lateral gimbal yoke + brass pivot pins, raised brow service hatch + amber dot + latches, 8 bezel bolts, brass aperture ring, fluted brass-banded whisker collars, and mid-boom telemetry rings. Awaiting density sign-off before detailing the remaining hull. |
| Remaining assemblies | [Overview](assembly-overview.png), [Aft quarter](assembly-drives.png), [Flank close-up](assembly-flank.png), [Stern close-up](assembly-stern-detail.png), [Port](assembly-port.png), [Starboard](assembly-starboard.png), [Plan](assembly-plan.png), [Ventral](assembly-ventral.png), [Bow](assembly-bow.png), [Stern](assembly-stern.png) | **Full-ship armor plating complete** (`12.000 × 6.280 × 3.937 m` preserved). Extended flat, beveled ceramic plates with inset dark graphite cores across the full fuselage, tail, anhedral wings, and dorsal fin; added canopy sill rails/latches and seat bolsters/headrests; detailed louvered flank pockets, shoulder vents, sloped ventral keel hatches and 6 exposed radiator slats; added 16 brass collar notches, rib fastener studs, and 24 radial exhaust vanes inside the cyan ring. Zero sawtooth overlap or bevel clipping. |
| Motion | Clip, frame rate, loop endpoints, clearance checks | *Inapplicable unless moving sensor/canopy/gear is added.* |
| Godot | Same pose at four detail levels, test output and viewer controls | *Pending.* |

### Phase 3 · Stealth-faceted layered armor detailing

![Reference nose crop beside detailed Blender close-up](compare-sensor.png)

- **Stealth-fighter layered armor pass (Akizuki-style pop-outs & carve-outs):** Replaced the uniform grid of tiled hull/wing/fin plates with large, crisp, planar overlapping ceramic armor shells mounted proud over an inset dark graphite structural chassis (`Hull_Chassis`, inset ~10%), eliminating curved-hull segmentation and creating genuine 3D recessed bays:
  - **Forward nose & recessed cheek bays:** Preserved the detailed central optical sensor array (`Sensor_Bay_*`, `Sensor_YokeArm_*`, `Sensor_PivotPin_*`, `Sensor_BrowDeck`, `Sensor_Hatch`, `Sensor_Bolt_1..8`, `Sensor_Aperture_Brass`) and twin stepped sensor whiskers (`Whisker_*`). Wrapped the nose prongs in straight 2-station stealth wedges (`Nose_Cowl_Upper_*`, `Nose_Cowl_Lower_*`) overhanging a deep recessed dark cheek bay (`Cheek_Well_*`, `Cheek_Housing_*`, `Cheek_Rail_*`, `Cheek_Lamp_*`, `Cheek_Louver_1..3`, and flush `Nose_PortBezel_*`).
  - **Canopy cheeks, shoulder intakes & deep waist machinery bays:** Popped-out stealth strakes (`Armor_CanopyCheek_*`, `Armor_ShoulderBrow_*`) flank the smooth amber `Canopy_Glass` bubble and overhang two true 3D carve-outs on each flank: a recessed trapezoidal shoulder intake (`Shoulder_Well_*`, `Shoulder_Frame_*`, 4 angled `Shoulder_Louver_*` slats) and a deep mid-hull waist machinery bay (`Waist_Well_*`, `Waist_Conduit_*`, horizontal `Waist_Rail_*`, segmented glowing `Waist_Lamp_1..2`, and 3 `Waist_Vent_*` blocks).
  - **Uninterrupted broadside & shoulder carapace + Akizuki-style markings:** Single planar stealth armor plates (`Armor_UpperShoulder_*`, `Armor_Broadside_*`, `Armor_LowerSkirt_*`, `Armor_DorsalDeck`, stepped `Turtleback_Hatch`) with restrained Akizuki-style seam shoes/keys (`Broadside_Shoe_*`, `Broadside_Key_*`) and zero grid cracks cutting through the markings. Upgraded the 3 shoulder stars to Akizuki's 10-facet raised gold/bronze crowns with dark inlay borders (`Star_*`) and the paired vermilion stripes (`Stripe_*`) to dark-bordered lacquer ribbons mathematically flush on the planar armor facets.
  - **Ventral stealth armor & aft transition:** Sculpted hexagonal forward chin shield (`Ventral_ChinShield`), flanking forward belly strakes (`Armor_BellyStrake_Fwd_*`), recessed central keel bay (`Hull_VentralKeel`) with flanking `Keel_Conduit_*` tubes, stepped hatches (`Keel_Hatch_1..2`) and amber dots (`Keel_Dot_*`), mid-aft `Ventral_BridgePlate` + `Ventral_BridgeHatch`, and framed aft `Ventral_Radiator` bay with 6 cleanly exposed `Radiator_Slat_1..6` bars. Aft armor steps down into recessed dark `Aft_FlankBay_*` panels with `Aft_StatusLamp_*` markers ahead of the 16-segment `Aft_EngineCollar` and 8 brass lugs.
  - **Anhedral wings & dorsal fin:** Replaced 2×2 wing tiles and 5-brick fin tiles with clean stealth-faceted ceramic wedges (`Wing_Main_*` + overlapping `Wing_LE_Cuff_*`, tailored `Wing_RootCollar_*`, mid-span `Wing_Latch_*`, recessed `Wing_Flap_*` + hinges, `Wing_Tip_*` + amber `Wing_Light_*`; `Dorsal_Fin_Lower` / `Dorsal_Fin_Upper` with a single stepped upper break, `Dorsal_Fin_Root` + `Dorsal_Fin_Scoop`, 5 trailing `Fin_Louver_1..5` slats, and `Dorsal_Fin_Light`).
- **Curved surfaces intentionally kept smooth:** `Canopy_Glass`, `Engine_Shroud_Outer` / `Engine_Brass_Collar` / `Engine_Nozzle_Lip` / `Engine_Cyan_Ring` (with 24 radial `Engine_Vane_1..24`), `Sensor_Bay_Housing` / `Sensor_Lens_*`, and cylindrical `Whisker_*` booms.
- **Dimensions preserved:** `12.000 m × 6.280 m × 3.937 m` (`X = ±3.140`, `Y = −6.000..+6.000`, `Z = −1.687..+2.250`), with all 6 Phase 1 reference images packed in `art_source/suzume.blend`.

### Adversarial visual review (Phase 2 blockout — 3-round cap reached)

Three independent read-only subagent review rounds compared all six orthographic renders, both silhouette overlays, and both 3/4 views against the Phase 1 studies and documented reconciliations.

| Round | Focus and findings | Accepted & fixed | Pushed back / deferred |
|---|---|---|---|
| **Round 1** | Flagged 5 MAJOR issues: (1) `Sensor_Lens_Bezel` floating vertically at `Z = 0` instead of `−0.36`, (2) clipped vermilion stripes on lower flank bevel, (3) boxy `Dorsal_Fin_Root` brick, (4) oversized un-tapered engine shroud & boxy collar, (5) swallowed twin-prong nose fork notch. | Fixed all 5 plus opaque canopy silhouette override, fuller canopy dome, coplanar wingtip light offset, extended ventral keel bridge, and ASCII sheet labels. | Deferred canopy interior contrast/haze, Cycles metallic glint, organic hull rounding (kept faceted ceramic armor), Phase 3 seams/louvers, and undecided protruding cheek gun barrels. |
| **Round 2** | Confirmed **all 5 Round 1 MAJORs resolved**. Caught 2 new clipping/seam regressions: (1) jagged `Hull_Carapace` ↔ `Aft_EngineCollar` sawtooth overlap + leaking `Aft_Marker_*` slivers, (2) buried `Cheek_Recess_*` / `Cheek_Lamp_*` / `Flank_Pocket_*` / `Shoulder_Vent_*` slivers. | Ended `Hull_Carapace` cleanly at `Y = −3.82 m` ahead of `Aft_EngineCollar`, removed leaking `Aft_Marker_*` blocks, conformed flank/shoulder recesses to `_flank_x(y, z)` across intermediate Z breaks, narrowed `Dorsal_Fin_Root`, and made `Hull_VentralKeel` continuous. | Deferred `Canopy_Frame_Aft` oval rounding, stripe upper margin polish, and Phase 3 details. |
| **Round 3** *(final)* | Confirmed `Aft_EngineCollar` seam, `Flank_Pocket_*`, and `Shoulder_Vent_*` **resolved with zero regressions**. Flagged 1 remaining MAJOR: `Cheek_Recess_*` & `Cheek_Lamp_*` were anchored to `Hull_Carapace._flank_x` instead of `Nose_Prong_*` outer wall `x_out`, burying the cheek lamps. | **Post-cap fix (verified directly without Round 4):** re-anchored `Cheek_Recess_*` and `Cheek_Lamp_*` to `_prong_x_out(y)` on `Nose_Prong_*` (`y = 2.08..1.66`), softened `Nose_Prong_*` rear top height (`0.16 → 0.08`). Confirmed visually in [overview](blockout-overview.png), [port](blockout-port.png), and [starboard](blockout-starboard.png) (and measured glowing cheek lamp pixels in all three). | Noted remaining non-blocking MINOR polish items for Phase 3: `Nose_Prong_*` rear slope blend *(addressed in First Assembly)*, `Shoulder_Vent_*` inward trapezoidal taper, `Hull_VentralKeel` `Y = −0.55` shading crease, and `Dorsal_Fin_Root` flush transition. |

| View | Reference and render | Status after Round 3 + verified fix |
|---|---|---|
| Port | [port-study.png](port-study.png) · [blockout-port.png](blockout-port.png) | Clean silhouette match ([overlay](overlay-port.png)); whiskers, canopy, fin, wing, tapered engine, continuous `/` stripes, 3 gold stars, cheek recess + glowing amber lamp, and aft collar seam all clean. |
| Starboard | [starboard-study.png](starboard-study.png) · [blockout-starboard.png](blockout-starboard.png) | Symmetrical mirror of Port (`\` stripes, clean collar, visible cheek recess + amber lamp). |
| Dorsal | [dorsal-study.png](dorsal-study.png) · [blockout-plan.png](blockout-plan.png) | Tight match ([overlay](overlay-plan.png)); crisp U-shaped nose fork, parallel whiskers, wing sweep, stars/stripes, and tapered engine shroud. |
| Ventral | [ventral-study.png](ventral-study.png) · [blockout-ventral.png](blockout-ventral.png) | Continuous dark keel bay bridging into aft radiator and engine collar; clean wing trailing strips. |
| Bow | [bow-study.png](bow-study.png) · [blockout-bow.png](blockout-bow.png) | Centered optical sensor turret + concentric bezel, forked nose prongs, tandem canopy silhouette, symmetrical anhedral wings per Port datum. |
| Stern | [stern-study.png](stern-study.png) · [blockout-stern.png](blockout-stern.png) | Clean circular 8-rib shroud, flush cyan exhaust ring around dark inner baffle, vertical fin + trailing vent, amber tip lights, visible flank stripes. |

- **Mechanical checks** — *None required at blockout (static hull; no moving assemblies).*
- **Outcome** — **Phase 2 blockout approved; Phase 3 First Assembly built and ready for density sign-off.**

## Reproduction and handoff

- **Files** — Master concept: [docs/art/strike.png](../../art/strike.png) · Orthographic studies: `docs/models/suzume/{port,starboard,dorsal,ventral,bow,stern}-study.png` · Build script: [art_source/scripts/build_suzume.py](../../../art_source/scripts/build_suzume.py) · Comparison/overlay script: [art_source/scripts/compare_suzume.py](../../../art_source/scripts/compare_suzume.py) · Editable Blender master: [art_source/suzume.blend](../../../art_source/suzume.blend) (`12.000 × 6.280 × 3.937 m`, 6 packed references, 11 cameras incl. `SensorDetail`, `FlankDetail`, `SternDetail`) · Blockout archive: `docs/models/suzume/blockout-{overview,port,starboard,plan,ventral,bow,stern,drives,thumbnail}.png`, `overlay-{port,plan}.png`, `compare-{profiles,ends,all}.png`, `sil-{port,plan}.png` · Phase 3 renders: `docs/models/suzume/assembly-{sensor,flank,stern-detail,overview,port,starboard,plan,ventral,bow,stern,drives}.png`, `sensor-ref.png`, `compare-sensor.png` · Exported GLBs: `game/assets/suzume/scout_{0..3}.glb` *(not yet created)*.
- **Tools** — Blender **4.0.2** (headless Cycles CPU, 28 samples, adaptive sampling, no denoiser) and Python 3 / Pillow 13.0.0. Godot 4.7.2 per [pipeline README](../README.md) *(not yet run for Suzume)*.
- **Commands** — From the repository root (pass `--stage=assembly` to keep `blockout-*.png` untouched; `build_suzume.py` defaults to `assembly`):

```sh
blender -b --python-exit-code 1 -P art_source/scripts/build_suzume.py -- --stage=assembly
# To regenerate only selected cameras after edits:
blender -b --python-exit-code 1 -P art_source/scripts/build_suzume.py -- --stage=assembly --only=Overview,FlankDetail,SternDetail,Port,Starboard,Plan,Ventral,Bow,Drives
```

- **Runtime contract** — *Proposed (confirm during export): forward Godot `−Z`; attachment empties for `Engine_Main`, `Sensor_Pod`, and (if armed with visible ports) `Gun_Port` / `Gun_Starboard`; no animation clip required unless moving parts are added.*
- **Performance** — *Pending Phase 4 LOD 0–3 export.*
- **Regression checks** — Re-run the build and verify: bounds stay `12.000 × 6.280 × 3.937 m` (`Y = −6.000..+6.000`), 6 packed reference images remain in `art_source/suzume.blend`, `Cheek_Lamp_*` stays visible outside `Nose_Prong_*`, `Flank_Pocket_*` / `Flank_Lamp_*` and `Stripe_*` show zero bevel clipping, all 6 `Radiator_Slat_*` bars are exposed on `Hull_VentralKeel`, and `Aft_EngineCollar` meets `Engine_Shroud_Outer` at `Y = −4.24 m` without sawtooth overlap.

- [x] Verify the editable source opens with its 6 packed references.
- [ ] Check the exported ship in Godot at close and tactical distances *(Phase 4)*.
- [ ] Check links and previews, update the project index and verify the GitHub backup *(after final model milestone)*.
- [x] Update “Start here” so the next session can resume from the approved work.
