# Ship modeling pipeline

**New chat** · [Ship production guide and prompts](ship-production.md) · [Resume Akizuki](akizuki/handoff.md)

[Design index](../../README.md) · [Fleet gallery](../design/fleet-gallery.md) · [Ship roster](../design/fleet.md) · [New ship worksheet](ship-template.md) · [Hotaru example](hotaru/README.md)

**Start with the approved painting. Resolve the silhouette in two views. Prove one assembly in detail before repeating it across the ship.** This is the workflow we used to take Hotaru from concept art to an animated Godot preview.

For a new ship, copy the [worksheet](ship-template.md) to `docs/models/<ship>/README.md`. Use a stable lowercase ship name. Record decisions and the next open question there so a later session can pick up without the conversation.

| Review | What to show | What to decide |
|---|---|---|
| Reference pair | Port and overhead paintings beside the original | Which proportions and identifying features to carry into 3D |
| Blockout | Six paired orthographic comparisons, two outline overlays and a matching three-quarter render | Whether the hull reads correctly from close up and at RTS scale |
| First assembly | One close-up beside its reference, plus the whole ship | How thick, layered and mechanically dense the rest should be |
| Motion, if applicable | One complete loop and close-ups of tight clearances | Whether the mechanism works through its whole travel |
| Whole ship and optimization | Final six views, distance comparison, mesh audit and simplified copy | Which shapes, controls and clearances must survive |
| UVs and normal bake | Layout checks, baked close-ups and reopened model | Whether coverage, tangent direction and isolation are sound |
| Factory materials | One pilot, then related assemblies from both sides | Which clean finish and markings to repeat |
| Engine preview | Same pose at four levels of detail in Godot | Which features must survive at each distance |

### Starting a new ship with Codex

> Follow the ship modeling pipeline in `docs/models/README.md` for [ship name]. Use [concept file] and the roster length. Start the ship worksheet. Produce the port and overhead studies first, compare the major landmarks and show me any disagreements before building the blockout. Preserve the approved references and any existing Blender edits.

For a ship already in progress, read its worksheet and resume at the recorded review. Resolve feedback at the earliest affected step. If the hull feels too short, check the reference alignment and blockout before moving individual panels. Keep the last approved comparison available when reviewing changes.

### Adversarial visual review

Run an independent review after the blockout and again after detailed assembly. Use a reviewing subagent when authorized. The modeler makes the final decisions. Limit each review cycle to **three rounds**, stopping as soon as a round finds no substantial issues.

1. **Prepare the evidence.** Render the current Blender master in the reference pose. Pair port, starboard, dorsal, ventral, bow and stern with their original paintings. Label the two columns. Match viewpoint, scale and orientation using the recorded stations or beam. Preserve aspect ratios. Include a three-quarter view and call out any missing reference, mismatch in projection or authorized departure.
2. **Have the reviewer inspect the actual pictures.** Start with each painting and name the features that should be visible. Then compare its render. Check edge slopes, internal armor boundaries, exposed machinery, openings, cutouts, overlap, markings and weapon spacing. Look along the barrel axes from ahead and check the gaps again in profile. An outline overlay cannot show a buried gun collar or distinguish white plating from gray structure.
3. **Record the differences.** For each view, give a location, what the painting shows, what changed or disappeared in the render and why that matters at this stage. Record a match when applicable. Quantify large differences using the same datum. Run mechanical tests separately, including full muzzle outlines and clearances over neighboring geometry.
4. **Decide and revise.** Fix substantial differences in silhouettes, open spaces, proportions and functional layout before detailing. The modeler can reject a suggestion that conflicts with another view or a user decision. Document why, and distinguish deferred detailing from intentional changes. Keep the original paintings unchanged.
5. **Recheck.** Rebuild, reopen and render the corrected mesh. Supply fresh pairs to the next round, including views outside the edited area. Check for regressions and record the evidence in the worksheet. At the cap, verify the last edits and list unresolved findings without starting another round.

Reviewer prompt

> Inspect all six reference paintings beside their matching current orthographic renders. For each view identify missing, added, displaced or differently shaped features, including negative space and internal boundaries. Cite visual evidence, rank the findings, flag conflicting references and distinguish intentional changes. Check the user's specific observations first, then look for similar errors elsewhere. Return findings to the modeler without editing the files.

See the [Akizuki review](akizuki/README.md#visual-review) for an example of why a clear firing line alone can still leave the turrets looking too close together.

## 1. Establish the design

Read the [ship concepts](../design/ship-art.md), faction gallery and roster. Record the role, nominal length, measurement endpoints, working pose, docking pose and distinctive silhouette. Pick one master three-quarter painting. Preserve it in `docs/art/` and refer back to it for every new study. Mark unseen areas as proposed designs.

Hotaru measures 65 m from closed claw tips to the exhaust plane with arms extended. Its open forward fork frames the intake. A fighter such as [Tsubame](tsubame/README.md) needs the gap between its swept tails to read at a distance. For Amagi, protect the central valley and allow the outer armor to change across campaign stages.

## 2. Paint the references and reconcile them

Generate the **port profile and dorsal plan first**, each as a separate high-resolution image. Attach the master painting every time. When correcting a view, include the accepted companion view and describe the specific landmark to move. Hold the pose, equipment count and direction fixed.

> Produce one full-ship [view] of [ship] from the attached master concept. Use an orthographic camera, neutral diffuse lighting and a plain background. Keep [pose], [landmarks] and [asymmetry]. Fit all extremities in frame with a small margin. Preserve the original materials and panel shapes. Omit text, dimensions, borders, perspective and exhaust trails.

| Port profile | Dorsal plan |
|---|---|
| ![Port painting with the arm extended](hotaru/port-study.png) | ![Overhead painting with the cabin offset to port](hotaru/dorsal-study.png) |
| Sets lengthwise positions, heights and rake | Sets beam, spacing, lateral offsets and deck layout |

Use the latest explicit design decision when sources disagree. The master painting guides character and construction. The approved pair guides geometry. Keep engineering sheets for dimensions and registration. Simplified diagrams omit much of the layering visible in the paintings.

Measure each image independently. With the bow at left, a **station** is distance aft of the forward endpoint. Ignore image margins when measuring the ship.

```text
meters per pixel = nominal length / (aft pixel − forward pixel)
station in meters = (landmark pixel − forward pixel) × meters per pixel
```

Compare the cabin ends, pivots, shoulder breaks and drive faces. Hotaru’s first overhead cabin began about 5 m too far aft. We corrected the painting and used the port value of 28.9 m for the cabin front. The revised plan read 28.5 m. We kept the shoulder backs at 40.8 m on both sides despite the painted plan showing one at 42.1 m. Record which value wins and why.

Once the pair agrees on the major shapes, generate starboard, ventral, bow and stern views. Check handedness. A port cabin appears on the viewer’s right from ahead and left from astern. Use the end views to understand cross-sections. Add an aft three-quarter study and close-ups for ambiguous mechanisms. Keep the [painted studies](hotaru/Hotaru-painted.zip) separate from the [transparent schematics](hotaru/Hotaru-views.zip).

## 3. Register the views in Blender

Use metric units, one Blender unit per meter. Place the origin halfway between the length endpoints on a documented height datum. Hotaru uses the shoulder pivot height. Forward is +Y, port is −X and up is +Z. A station maps to Blender Y = length / 2 − station. The glTF export maps forward to Godot −Z.

1. Make orthographic cameras named **Port** and **Plan**. From port look along +X with +Z up. From above look along −Z with +X up. Both views put the bow to the left.
2. Match the render aspect ratio to the painting. For these landscape views, use horizontal camera fit and set orthographic scale to **full image width × meters per pixel**. This includes the margins. Center the camera by aligning the midpoint of the two endpoints and the height datum or centerline.
3. Add the painting as a camera background, set depth to Front and start around 42% opacity. Pack the references in the blend file. Reopen it and verify alignment at both endpoints. Lock the review cameras while shaping the hull.

| Hotaru camera | Canvas | Ship span | Orthographic scale | Camera XYZ in meters |
|---|---|---:|---:|---|
| Port | 1774 × 887 | 1702 px | 67.750 m | −135, −0.115, 4.640 |
| Plan | 1774 × 887 | 1679 px | 68.678 m | 0, 0.039, 135 |

For example, the port painting gives 65 / 1702 ≈ 0.03819 m per pixel. Multiplying by the full 1774 px canvas gives 67.75 m. Setting both cameras to 65 m would make the painted ship appear too small against the mesh.

These values apply to Hotaru’s paintings only. The transparent drawings use their own padding and scale. See [registration notes](hotaru/README.md#registration-in-blender).

## 4. Block out the whole ship

Create the editable master at `art_source/<ship>.blend`. Organize the hull, bridge, engines, tools, weapons and cameras into named collections. Use simple volumes, broad bevels and flat material colors. Build both the solid masses and the spaces between them. Leave room for travel, bay openings and folded equipment.

| Blockout | First detailed assembly in context |
|---|---|
| ![Hotaru blockout](hotaru/blockout-overview.png) | ![Detailed shoulders on the same hull](hotaru/assembly-overview.png) |

Use the same pose as the paintings. Compare the evaluated mesh after modifiers against both cameras. For a durable review, project the visible outline onto the original painting in a contrasting color. One way is to render a solid silhouette on transparency, trace the alpha boundary and lay that contour over the registered image. Hotaru’s [comparison PDF](hotaru/blockout-fit.pdf) uses the union of projected mesh faces. It records the approved blockout stage.

Check the bow, stern, roof, belly and cutouts first. Orbit to the master painting’s angle to catch a hull that matches both outlines but has the wrong cross-section. Check a small grayscale thumbnail against other ships. Save front, rear, side, top and three-quarter renders. Record deviations and review the broad shapes before detailing.

## 5. Finish one representative assembly

Choose the part that best expresses the ship’s role. Hotaru’s shoulder joined the industrial armor, load frame and moving arm. A carrier might use one launch bay and a cruiser might use a turret and its mounting.

| Reference | Blender close-up |
|---|---|
| ![Shoulder with exploded shell and frame](hotaru/shoulder.png) | ![Modeled plates, pivot and service hatch](hotaru/assembly-shoulder.png) |

Build from the inside out. Place the load frame and pivots, fit separate armor plates, then add recesses, fasteners, lines, lights and markings. Check both the close-up and the original ship camera. Mirror shared structure while retaining deliberate asymmetry. Carry the approved treatment to the remaining assemblies.

Review the [factory finish](../design/ship-art.md#factory-finish-and-future-weathering) on the first assembly before repeating it. Keep wear, soot and damage out of production textures. Preserve the [weathered Akizuki turret](akizuki/turret-b-finish.md) as a reference for the later weathering pass.

For a combat ship, see [Kagerō’s assembly passes](kagero/README.md). Its first pass established the recessed cannon bays and flank armor. The next two addressed the bridge and keel, then the four drives and aft machinery. Each pass has a specific viewing angle that reveals errors. The bow shows gun spacing, the underside shows keel depth, and the stern shows whether the engine gaps remain visible.

**The saved Blender file is the working master.** Use scripts for targeted edits, repeated parts, checks and exports. Preserve hand edits and keep source objects separate. Tsubame and Kagerō also have build scripts. Before regenerating either ship, preserve manual edits and compare the result with the last accepted file.

## 6. Test motion while the mechanism is accessible

For moving parts, establish pivot locations and clearance before finishing nearby armor. Animate a complete operating cycle, including stowage and return to idle. Name port and starboard controls explicitly. Parent each fitting to its own moving assembly. Check the middle of each stroke as well as the endpoints.

Hotaru’s [harvesting preview](hotaru/harvest.mp4) uses 24 fps. Frame 193 repeats frame 1, so render frames 1–192 for eight seconds. The grille rotates aft and up under a fixed roof. The three hydraulic stages overlap throughout travel. The ore fragments and beam paths demonstrate timing. Gameplay still controls actual targeting and resource accounting.

A useful regression came from two port hoses accidentally following the starboard controls. The original mesh-only check missed the moving curves. The [Blender check](../../art_source/scripts/check_harvest.py) now checks hose and fitting bounds against the intake width throughout the cycle. The [Godot viewer](../../game/inspect.gd) checks the exported harnesses too. Give each ship equivalent checks for its own risks, such as doors crossing launch lanes or turrets fouling nearby armor.

### Prepare the production mesh and materials

After the motion and exterior reviews, follow the [Akizuki production guide from step 6](ship-production.md#6-game-geometry). Preserve the master, simplify a separate copy, verify the UV layout, bake isolated parts and prove the clean materials on one assembly before repeating them. Record the current derivative in the worksheet before moving to export.

## 7. Export, verify and hand off

Export from a disposable Blender session. Batch rigid geometry by moving pivot, preserve attachment points and keep synchronized motion in one clip where appropriate. Keep the editable parts in the master. Export four GLBs under `game/assets/<ship>/` with suffixes `_0` through `_3` from highest to lowest detail. Adapt the exporter and register the new assets and checks in the viewer.

These commands reproduce **Hotaru** from the repository root with Blender 4.3.2 and Godot 4.7.2. The export command rewrites its four GLBs. The scripts are ship-specific.

```sh
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/check_harvest.py
blender -b art_source/hotaru.blend --python-exit-code 1 -P art_source/scripts/export_hotaru.py
godot --headless --path game --import
godot --headless --path game --quit-after 5 -- --verify
```

Open the [Godot project](../../game/project.godot) and press F5. Inspect the same pose at levels 1–4, test pause and switching, and check scale, silhouette, materials and attachments. Verify the correct clip, loop duration and moving clearances after import. For static ships, check hardpoints and engine placement instead.

Automatic reductions are previews. Final surface work, manual cleanup and fleet-distance performance tests remain separate milestones. The [1,500-ship target](../design/development.md#target) needs profiling on representative fleets before setting production budgets.

Save the reviewed images, comparison, motion preview if applicable, dimensions, assumptions and test results in the ship folder. Link it from the [project index](../../README.md). Review the diff, commit only the intended files, push the agreed milestone to GitHub and verify the remote commit. Record the next decision in the worksheet.
