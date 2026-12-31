# Ship production guide · From concept to painted model

Use this guide to build another ship or resume a partially finished one in a fresh chat. **Start with the ship’s worksheet and the section for the current task.** The other sections are there when you need them. Akizuki is the worked example. Its dimensions, frame numbers, texture sizes and mesh counts are examples, not fleet-wide budgets.

[New chat prompts](#start-a-new-chat) · [References](#1-reference-art) · [Registration](#2-camera-registration) · [Blockout](#3-blockout-and-review) · [Mechanisms](#4-one-working-assembly) · [Exterior](#5-complete-the-exterior) · [Optimization](#6-game-geometry) · [UVs](#7-uv-layout) · [Bake](#8-normal-bake) · [Paint](#9-factory-materials) · [Handoff](#10-save-and-resume)

## Start a new chat

**New vessel** — Replace the bracketed fields and paste this into a chat connected to the repository.

> Follow docs/models/ship-production.md for [ship]. Start from [approved concept path] and the roster. Create the ship worksheet from docs/models/ship-template.md if missing. Work on the first unapproved stage only. Start with the port and dorsal paintings, compare the landmarks and show me the pair before modeling. Preserve existing work. Use an independent visual reviewer at blockout and detailed assembly, up to three rounds each. Record decisions, evidence and the next step in the worksheet.

**Existing vessel**

> Resume [ship] in this repository. Read the “Start here” section of docs/models/[ship]/README.md and the relevant section of docs/models/ship-production.md. Check the working tree and open the recorded input. Continue with [task]. Preserve approved work and existing edits. Show the result in context, run the relevant checks and update the handoff. Tell me what changed, what remains unverified and what comes next.

**Akizuki now** — Use the [short Akizuki handoff](akizuki/handoff.md). It contains a ready-to-paste prompt and the exact file to open.

## Files and decisions

Use a stable lowercase ship name. Create the [worksheet](ship-template.md) in `docs/models/<ship>/README.md`. Keep its first screen short. Link to long reviews, images and commands further down or in separate files.

| Keep | Location and purpose |
|---|---|
| Design intent | [Roster](../design/fleet.md), [art direction](../design/ship-art.md), [gallery](../design/fleet-gallery.md) and approved painting in `docs/art/` |
| Evidence | `docs/models/<ship>/` for studies, paired renders, clips, dimensions, exceptions and review notes |
| Editable geometry | `art_source/<ship>.blend` with named parts, controls, lights, cameras and packed references |
| Derived assets | Separate `<ship>_game.blend`, `<ship>_uv.blend` and painted copies. Keep the previous milestone until its replacement is checked. |
| Reproduction | Ship-specific Blender scripts and checks in [art_source/scripts](../../art_source/scripts/), editable texture PNGs alongside the sources |
| Runtime | `game/assets/<ship>/` for exported assets after the Godot pass |

**Choose the input by task.** Correct geometry in the editable master. Optimize a copy. Unwrap the reviewed optimized mesh. Bake from the master onto the UV copy. Paint on the baked model, preserving earlier materials when extending it. If a source changes, check which downstream results need rebuilding before reusing them.

Akizuki used Blender 4.3.2 in background mode. Its texture scripts use NumPy, Pillow and SciPy inside Blender. Independent checks use Python with Shapely 2 and NumPy. ReportLab produces comparisons. Krita can edit the PNGs. The examples below link to exact scripts and commands. Adapt filenames, dimensions, camera targets, object selectors and assertions for a new ship. Several builders write directly to Akizuki paths. Inspect the outputs before running them.

## 1. Reference art

1. Record role, faction, length, endpoints, rest pose, deployment pose, handedness, major equipment and the two or three features that identify this class at tactical zoom. Select one approved three-quarter painting. Mark unseen features as proposals.
2. Generate **two individual orthographic paintings first**, port and dorsal. Supply the original concept every time. Keep the bow left, the whole ship visible, background plain and lights neutral. Omit perspective, labels, exhaust trails and camera effects. Use the paintings for shape and construction detail. Use engineering sheets for measurements.
3. Compare stations and count equipment before generating more art. If one painting is wrong, regenerate that view with the original and the accepted companion. Describe what must change and what must stay fixed. Resolve big discrepancies with the user.
4. Once the pair is settled, generate starboard, ventral, bow and stern. Add an aft three-quarter view or mechanism close-up where construction is ambiguous. Keep all original studies. Record accepted exceptions.

**Example.** The [Akizuki concept](../art/akizuki.png) showed two heavy cannons under the nose. A side painting omitted them, then showed both in perspective. In [true profile](akizuki/port-study.png) one hides its twin. The [ventral view](akizuki/ventral-study.png) establishes spacing and also reveals turret C. Confirm a newly visible weapon before adding it to the design. [Reference prompt and Hotaru examples](README.md#2-paint-the-references-and-reconcile-them)

## 2. Camera registration

Measure the endpoints **in each painting**. With the bow at left, station means meters aft of the forward endpoint.

```text
meters per pixel = length / (stern pixel − bow pixel)
station = (landmark pixel − bow pixel) × meters per pixel
Blender Y = length / 2 − station
orthographic width = canvas width in pixels × meters per pixel
```

Use one Blender unit per meter, +Y forward, −X port, +Z up. Place the origin midway along the length at a recorded height datum. Use square pixels, horizontal camera fit and the source aspect ratio. Port looks along +X with +Z up. Plan looks along −Z with +X up. Align the midpoint and datum, pack the paintings as camera backgrounds, reopen and verify both ends. Lock the review cameras.

| Akizuki at 180 m | Port | Dorsal |
|---|---:|---:|
| Canvas | 1774 × 887 | 1774 × 887 |
| Bow to stern pixels | 25–1747 | 32–1740 |
| Ortho width including margins | 185.44 m | 186.96 m |
| Estimated A / B stations | 55 / 86 m | 51 / 81 m |

The profile set the deck steps, height and A/B stations. The plan set the 35 m armor beam and 15 m drive spacing. The engines remain exposed for 18 m despite the aft painting. Use end views to check cross sections, matching beam rather than stretching the image. [Alignment sheet](akizuki/alignment.pdf) · [Adopted stations](akizuki/README.md#reference-alignment)

## 3. Blockout and review

Build the whole silhouette with simple solids, flat material groups and named placeholders. Establish the spine, armor sections, drive sockets, superstructure, all weapon or tool volumes and their pivots. Reserve the empty spaces around barrels, intakes, docking routes and moving arms. Check length, beam and height in the documented pose before surface detailing.

### Turn the drawings into a hull

1. Mark a station at each change of slope in either drawing. Build a table with one row per station. Include distance aft, half beam from plan, bottom and top heights from profile, and corner chamfer from the end views. Record off-center structures separately.
2. Create a ring of vertices at each station. Use the same order and vertex count for consecutive rings. Connect matching edges with quads, cap the ends and recalculate outward normals. This is a loft. The [Akizuki builder](../../art_source/scripts/build_akizuki.py) implements this in `point`, `hull`, `loft` and `solid`. Replace its hardcoded 90 m half-length for another vessel.
3. Use dedicated sections where a generic ring loses a feature. Akizuki’s `prow_section` preserves both the straight lower edge in profile and the shallow V seen head-on. Build the armor on either side of a gap as separate parts. Mirror only genuinely symmetric structures.
4. Group parts by assembly, name the control pivots and establish fixed review cameras. Save, reopen, then render. Change a station or section definition when an overlay reveals a systematic shape error. Keep hand edits in the current master safe before running any builder again.

The script sequence runs from the [Blender review](../../art_source/scripts/review_akizuki.py) with `-- project render` to the [outline projection](../../art_source/scripts/fit_akizuki.py) and [paired comparison](../../art_source/scripts/compare_akizuki.py). Adapt the source image paths, registration data and output names together. Keep the blockout renders when generating later comparisons.

| Registered studies | First 3D milestone |
|---|---|
| ![Port study](akizuki/port-study.png) | ![Blockout from the forward quarter](akizuki/blockout-overview.png) |

**Run two separate checks.** A mechanical pass can miss a poor silhouette. A convincing still can hide a collision.

- **Visual.** Pair each of the six paintings with its corresponding Blender render, label the columns and keep the pose, framing and aspect consistent. Overlay the evaluated port and plan outlines on the paintings. Include a three-quarter view and a small grayscale comparison with other ships. Label projection mismatches. [Paired PDF](akizuki/orthographic-review.pdf) · [Overlays](akizuki/blockout-fit.pdf)
- **Mechanical.** Check pivot positions, attachment footprints, paired spacing, through-openings and moving envelopes. Measure gaps from actual surfaces, including the muzzle rim. Confirm side-on overlap by hiding the far gun. Check the pair head-on too.

### Independent review loop

Run at blockout and again after detailed assembly. Use a separate reviewer when authorized. Give the reviewer the actual paintings and fresh renders. If independent review is unavailable, identify the comparison as a self-review.

> Inspect the pictures for all six views and the three-quarter render. For each view, describe the expected feature, its location, what is missing or different and the consequence. Check silhouettes, internal panel boundaries, empty spaces, mounts, count, alignment and sight lines. Rank substantial discrepancies first. Flag conflicting references. Do not edit files.

1. The modeler decides **fix now**, **defer** or **retain**, with reasons. Give the latest explicit user decision priority. Record what was checked even if it matched.
2. Correct the earliest faulty stage. Re-render the changed view and its neighbors, repeat mechanical checks and give the reviewer fresh evidence.
3. Stop after a round with no substantial findings or **three rounds total per review stage**. At the cap, verify the last edits and list unresolved issues. Show the user the result before propagating it.

Akizuki’s first pass caught the drooping white bow, filled gun recess and crowded dorsal pair. The second caught the flattened V and protruding edges. The third found no substantial remaining blockout issues. The user removed raised X braces. Preserve that choice on later passes. [Review record](akizuki/README.md#visual-review) · [Detailed reviewer checklist](README.md#adversarial-visual-review)

## 4. One working assembly

Choose the part that best exercises the ship’s construction and movement. Akizuki used the raised **Turret B** because it must clear A and leave the bridge visible. A harvester can use one shoulder, claw and intake. A fixed fighter can use a recessed weapon and its surrounding armor.

| Detail painting | Mounted assembly |
|---|---|
| ![Turret B concept](akizuki/turret-b-study.png) | ![Turret B in Blender](akizuki/turret-b.png) |

1. Keep the rest of the ship in place. Replace one placeholder. Build the fixed socket and bearing, rotating frame, open throat, cradle and barrel sleeves before shell plates, hatch, vents, fasteners, lamps and stripes.
2. Put animation on named controls. Parent each fitting to its moving part. Keep a muzzle attachment at the moving exit of each tube. Leave clearance through the full sweep. For B the hierarchy was socket → traverse (local Z) → elevation (local X) → independent port/starboard recoil (local −Y) → muzzle (+Y).
3. Animate aim, alternate fire and return to rest. B’s demonstration used 24 fps, frames 1–120, with 121 repeating frame 1. The shots begin at 42 and 58, each with 1.27 m of travel. These are preview values. [Clip](akizuki/turret-b.mp4) · [Builder](../../art_source/scripts/turret_b.py)
4. Test each frame, both recoil peaks and the loop seam. Sample extra traverse/elevation combinations at full extension and recoil. Check mesh intersections, support and rays through the muzzle center and rim. Record intentional bearing contacts. Test adjacent mounts aiming independently. Sampled checks cannot prove every pose clear. [Test implementation](../../art_source/scripts/check_turret_b.py)
5. Review a close-up, the mounted assembly and a complete loop. After approval, share source meshes but give each copy its own controls and timing. Refit [A](../../art_source/scripts/turret_a.py) to its lower deck. [C](../../art_source/scripts/turret_c.py) rolls 180° about forward, so swap local side labels to preserve ship-side port/starboard identities. Recheck aim direction, recoil and lettering.

## 5. Complete the exterior

Work one assembly at a time. Keep before/after images from the same camera, show the change in context, rerun affected tests, then record the decision. Akizuki’s build order followed dependencies.

| Pass | What to verify before continuing |
|---|---|
| B → A → C | Stepped roof clearance, independent controls, inverted limits and visible keel projection |
| Heavy bow cannons → flank autocannons → point defense | Open bores, recoil and full mounting footprints. The waist defense mounts once hung over their platforms. |
| Command tower → twin drives | Bridge sight lines over B, protected mast lights, flat-topped pylon, drive symmetry and unobstructed exhausts |
| Stern → aft hull → main armor → bow | Seat panels against the structure. Recheck guns, intake gaps, windows, emblems, stripes and the straight nose after surrounding armor goes on. |

See the [master checks and full rebuild order](akizuki/README.md#verification-and-reproduction). The full rebuild overwrites the editable master and earlier review outputs. For an ordinary edit, start from the current file and make a targeted change.

Repeat the independent review using **new** six-view renders. Inspect projected lengths near 320, 180, 96 and 48 pixels. Protect the features that survive reduction. On Akizuki the wedge and stripes outlast the stars and mast lights. Record known pose conflicts and distinguish visual firing issues from gameplay rules. [Whole-ship findings](akizuki/whole-ship-review.md) · [Distance sheet](akizuki/fleet-readability.png)

## 6. Game geometry

Keep the editable high-detail model intact as the bake source. Audit evaluated geometry with modifiers enabled in the rest pose. Count triangles by assembly, mesh objects, material groups, mirrored transforms, open edges and winding problems. Record the baseline before cutting detail.

1. Simplify expensive parts first. Akizuki’s drives and three medium turrets accounted for about 58% of the triangles. Reduce circular segments while preserving profile stations and hollow bores. Keep silhouette bevels. Move fine relief to the bake.
2. Test the simplified parts **while their names still exist**. Restore specific bevels if a clearance test fails. Akizuki needed them beside the aft autocannon and between the drive socket fittings and stern web.
3. Combine rigid geometry by moving parent in that parent’s local space. Correct face winding on reflected transforms. Keep separate pivots, attachments and animations. Preserve a reproducible mapping from original part to the combined mesh’s vertex and face ranges for baking.
4. Save a separate game mesh. Reopen and compare dimensions, mesh integrity, silhouettes and all control transforms through the loop. Check seams around bores and mirrored parts. Review the same close-ups and distance views.

The [Akizuki geometry pass](akizuki/geometry.md) went from 704,152 evaluated triangles and 2,542 mesh objects to 154,908 and 62. All 101 control transforms matched across 121 frames. This was a near-camera derivative. Blender material groups do not measure Godot draw calls. [Audit](../../art_source/scripts/audit_akizuki.py) · [Simplification and batching](../../art_source/scripts/optimize_akizuki.py) · [Reopen checks](../../art_source/scripts/check_akizuki_game.py)

## 7. UV layout

Start from the reviewed game mesh. Keep the ship’s first UV layer, **UV0**, stable once the normal map is baked. A UV island is a connected patch of faces laid flat in texture space.

1. Give all meshes a consistently named first UV layer. Split at hard changes of direction. Akizuki’s script grows a patch across neighboring faces while their normals stay close to the seed and adjacent faces. It projects along the seed face’s plane and aligns the patch to a long edge.
2. Pack the islands together without overlap, including mirrored sides. Scale by surface size, reserve extra pixels for thin fittings and leave gutters around islands. Mark seams along the final island boundaries. Inspect the layout and the model at actual texture resolution.
3. Export UV triangles for an independent check. Verify all coordinates lie inside the unit square, signed areas are positive, no faces collapse and no triangle interiors overlap. Check density on thin parts even if the math passes. Save a small preview and a full-resolution transparent seam guide for Krita.
4. Record resolution, pixels per meter, padding, coverage and the layer name. The first 4K trial gave about 6 pixels/m. The 8K source reached about 14 pixels/m with five pixels of padding. These are working sizes. Test lower runtime sizes separately.

[Unwrapper](../../art_source/scripts/unwrap_akizuki.py) · [Overlap check](../../art_source/scripts/check_akizuki_uv.py) · [Seam guide](../../art_source/akizuki_uv_guide.png)

## 8. Normal bake

The normal map recovers small shading changes. Return to geometry for a missing opening, a broken silhouette or an incorrect pivot.

1. Put the high and low models in the same rest pose. Match each source component to its simplified faces. Akizuki recreates the optimizer’s ordering and checks transformed vertex positions before sampling. Stop if the ranges or coordinates disagree.
2. Sample the bake at pixel centers inside the low UV triangles. Interpolate the low position and tangent basis. Use Blender’s own triangulation on a temporary mesh for tangent calculation when faces have more than four sides. Keep the saved mesh unchanged.
3. Find the nearest high-detail surface **within the same source part**. Interpolate its corner normals and express the result in the low mesh’s tangent, bitangent and normal directions. This prevents adjacent armor from being projected onto a barrel. Use neutral normals for rejected samples. Extend edge pixels into the gutters.
4. Save a tangent-space PNG with OpenGL positive Y. In Blender use **Non-Color → Normal Map (Tangent, UV0) → Principled Normal**. Pack the image, save a new UV model and reopen it. Verify image size, color space, UV coordinates, controls and assignments.
5. Render the same camera, light and pose before and after. Inspect grazing highlights, barrel rims, recesses, mirrored parts and drive rings. Wrong shading on one side suggests a winding or tangent problem. Stray detail from nearby parts suggests a source pairing problem. Check the normal convention if relief appears inverted.

| Working layout | Normal source preview | Baked result |
|---|---|---|
| ![UV islands](akizuki/uv-layout.png) | ![Tangent normals](akizuki/normal-preview.png) | ![Baked exhaust detail](akizuki/baked-twin-engines.png) |

[Complete command sequence and dependencies](akizuki/uv-bake.md#rebuild) · [Baker](../../art_source/scripts/bake_akizuki.py) · [Pack and mark seams](../../art_source/scripts/finish_akizuki_uv.py) · [Verify and render](../../art_source/scripts/render_akizuki_uv.py)

The example scripts pass files through fixed paths under `/tmp`. Recreate intermediates in order after a fresh checkout. Run one build at a time or give new scripts distinct work directories. Never rely on temporary files as the only copy of approved output.

## 9. Factory materials

**Prove the finish on one representative assembly first.** Use the approved close-up and the baked model. Akizuki repeated the B → A and C sequence for paint. The earlier weathered turret remains a reference. Production ships start pristine. Keep scratches, soot, heat staining, wear and damage decals for the [deferred pass](../design/ship-art.md#factory-finish-and-future-weathering).

| Normal bake | Pristine B-02 | Applied to the dorsal pair |
|---|---|---|
| ![Baked B](akizuki/baked-turret-b.png) | ![Factory B](akizuki/factory-turret-b.png) | ![A and B](akizuki/battery-pair.png) |

1. **Select by moving assembly.** Include the base, rotating housing, cradle and independent slides. Record the original face materials before replacing slots. Isolate the new material so changing ceramic on a turret cannot recolor the hull.
2. **Plan the paint coordinates.** Preserve UV0 and its normal map. For extra marking resolution Akizuki repacked the selected islands into a second UV layer with more space for armor and stripes. Test the new layer for overlap and degeneracy too. Use explicit UV nodes so paint and normals sample their correct layers.
3. **Build clean materials.** Separate ivory ceramic panels, dark structure, machined steel, deep bores and emissive lamps. Keep panel-to-panel tonal variation, seams, fasteners, hatch markings and recognition stripes. Use assembly-local coordinates for moving parts. Check at rest and during recoil.
4. **Wire the textures.** Use the table below. Pack the images in the derivative and keep editable external PNGs. When painting in Krita, use the guide for the actual paint UV layer. Hide guides before export. The ship-wide UV0 guide does not align with a repacked second layer.
5. **Review before repeating.** Compare the pilot to a neighboring unpainted mount and to the concept. Inspect both sides for reversed lettering, exaggerated bolts, heavy seams and stray colors. Our first stencil was backward on port and the bolts were too large. Correct the projection, scale and allocation before sharing the finish.
6. **Extend across the family.** The B pilot used a 2K paint set. The combined battery uses a shared 4K set, seven-pixel gutters and separate island space for all 15 meshes. A-01, B-02 and C-03 read upright from both flanks. Rotate C’s stencil to compensate for its inverted installation. Verify that geometry, UV0, animation and unrelated materials match the input.
7. **Keep names separate.** For Hoshi no Tami frigates and larger ships, use a virtue name in black military block capitals above a smaller Japanese translation in recognition red. No individual hull numbers. The [Dauntless preview](akizuki/name-port.png) shows placement. Keep individual names out of class textures. [Naming rules](../design/fleet.md#ship-names-and-identification)

| Akizuki map | Interpretation and connection |
|---|---|
| [Albedo](../../art_source/battery_factory/albedo.png) | sRGB → base color, including permanent markings |
| [Packed surface map](../../art_source/battery_factory/height_roughness_metallic.png) | Non-Color. Red = height, green = roughness, blue = metallic. Feed the baked normal into the Bump node’s Normal input, red into Height, then Bump output into the shader’s Normal input. |
| [Amber mask](../../art_source/battery_factory/amber.png) | Non-Color intensity × emission strength, with amber emission color |
| [Ship normal](../../art_source/akizuki_normal.png) | Non-Color tangent map on UV0, shared with the rest of the ship |

The red channel is **height**. A Godot material expecting ambient occlusion there needs a conversion or a different shader. Verify both UV sets, tangents, emission and compression after import. [Material generator](../../art_source/scripts/paint_turret_b.py) · [Saved-file checks](../../art_source/scripts/review_turret_paint.py) · [Combined battery commands](akizuki/README.md)

## 10. Save and resume

At every review, show the changed area close up, the ship in context and the relevant comparison. When motion matters, include a loop or peak-travel frames. Keep the latest user decision separate from your proposed next step. For each iteration, record the observation, action, recheck and remaining risk.

| If the next request changes… | Resume from… | Recheck… |
|---|---|---|
| An outline, station, support or pivot | Registered blockout or editable master | All affected views, movement, simplified geometry, part mapping, UVs and bake |
| Triangle topology or batching | Optimizer and original master | Source correspondence, winding, UVs, bake and affected paint |
| UV0, shading normals or triangulation | Game mesh and UV pass | Tangent basis, normal bake and derived maps |
| A stencil or roughness only | Latest painted copy and its generating inputs | Paint layer, both flanks, normal connection and unaffected materials |
| A runtime artifact | Exported asset and matching Blender pose | Import axes, attachments, animation, texture bindings and LOD transitions |

**Before closing the chat**

- Reopen the saved file. Check packed assets and rerun relevant tests. Record what was sampled and what remains untested.
- Update the worksheet’s “Start here” section with the source, latest derivative, protected decisions, known issues, links, exact commands and one next action. Keep older attachments under a history heading. List the last approved commit or a stable evidence link.
- Check `git status` and the staged diff. Include intended scripts, sources, editable maps, renders and docs. Exclude caches, backup blends and intermediates. Verify the remote commit after an authorized push.
- Start a new chat with the short prompt at the top. Keep the design record in the repository so it travels with the asset.

**Later runtime work.** Use the [Godot handoff](README.md#7-export-verify-and-hand-off) and Hotaru example for four GLB levels, viewer integration and motion checks. Keep the high-detail master. Verify the same pose and weapon attachments at every level and profile representative mixed fleets. Akizuki’s completed Blender work through the twin mounts does not establish a runtime texture budget or a 1,500-ship performance result.
