# [Roster ID] · [Ship name]

Copy this worksheet into the ship’s folder as `README.md`. Replace the prompts with decisions and links as work progresses. Mark optional steps as inapplicable when a ship has no moving assemblies.

## Start here

- **Resume from** — [Exact input path and revision, latest painted derivative if different, next output path]
- **Current review** — [Stage and link to the latest render]
- **Last approved** — [Decision, date and commit or comparison]
- **Preserve** — [Features that should stay fixed during the next edit]
- **Known issues** — [Unresolved risks, explicitly deferred tasks and untested stages]
- **Next step** — [One action and the evidence needed to review it]

**Paste into a new chat**

> Resume [ship] from [file] in this repository. Read this worksheet at [path] and section [number] of docs/models/ship-production.md. Work on [one task]. Preserve [decisions and files]. Save [new output], verify [checks], show [views] and refresh this handoff.

## Design brief

| Item | Decision |
|---|---|
| Faction, class and role | |
| Master concept and roster entry | |
| Recognition feature at tactical zoom | |
| Length in meters, endpoints and measurement pose | |
| Origin, height datum and axes | |
| Port and starboard differences | |
| Moving assemblies and clearance needs | |
| Inferred or undecided features | |

## Reference alignment

Link the approved port and overhead paintings first. Record pixel coordinates from the left edge with the bow facing left. Keep measurements from other poses separate.

| View | Canvas in pixels | Bow / stern pixels | m per pixel | Ortho scale in m | Camera XYZ in m |
|---|---|---|---|---|---|
| Port | | | | | |
| Dorsal | | | | | |

Record stations in meters aft of the forward endpoint. Replace the example landmarks with features relevant to this ship.

| Landmark | Port | Dorsal | Adopted value and reason |
|---|---|---|---|
| Bridge front | | | |
| Main pivot or bay opening | | | |
| Aft armor break | | | |
| Drive face | | | |

- [ ] Reconcile major differences and record intentional departures from the original.
- [ ] Add starboard, ventral, bow and stern views. Check equipment counts and handedness.
- [ ] Reopen the Blender master and confirm the packed references line up at both ends.

## Review log

Link the evidence in each row. Keep approved and proposed choices distinct.

| Stage | Evidence | Decision or follow-up |
|---|---|---|
| Blockout | Port and plan overlays, three-quarter render, grayscale thumbnail | |
| First assembly | Reference close-up, modeled close-up, whole ship | |
| Remaining assemblies | Updated renders and measured length, beam and height | |
| Motion | Clip, frame rate, loop endpoints, clearance checks | |
| Whole ship | Final paired views, fleet-distance thumbnails, outstanding differences | |
| Optimization | Source and game mesh counts, restored clearances, control comparison | |
| UV and bake | Atlas, overlap checks, normal direction, close-ups before and after | |
| Factory finish | Pilot, recognition marks, mirrored or inverted lettering, family rollout | |
| Godot | Same pose at four detail levels, test output and viewer controls | |

### Adversarial visual review

Repeat at blockout and detailed assembly. Link the source and current render for each view. Record the round number and stop after a clean round or three rounds total per stage.

| View | Reference and render | Missing or different features | Fix, defer or retain and why | Recheck |
|---|---|---|---|---|
| Port | | | | |
| Starboard | | | | |
| Dorsal | | | | |
| Ventral | | | | |
| Bow | | | | |
| Stern | | | | |

- **Mechanical checks** — Record separate clearance and motion tests.
- **Outcome** — Note the stop reason, outstanding issues and next decision.

## Asset lineage

Keep this table current so the next pass preserves earlier work. Link the commands in the last column. Specify whether the script edits its input or writes another file.

| Stage | Source → saved output | Evidence, script and dependencies |
|---|---|---|
| Editable master | | |
| Optimized copy | | |
| UVs and baked normal | | |
| Material pilot | | |
| Latest painted assembly | | |

- **Assembly controls** — [Parent chain, local axes, limits, attachment directions, recoil and critical frames]
- **UVs** — [Layer names, atlas sizes, density, padding, overlap results and seam guide]
- **Bake** — [Source pairing method, neutral fallback, tangent convention and packed file check]
- **Paint** — [Texture paths, channel meanings, color spaces, material assignments and deferred wear]
- **Changes to protect** — [Manual edits, approved departures from paintings and outputs a rebuild would replace]

## Reproduction and handoff

- **Files** — [Editable master, reference directory, textures and exported GLBs]
- **Tools** — [Blender and Godot versions, other dependencies]
- **Commands** — [Exact checks, export, import and verification from the repo root. Identify outputs that get overwritten.]
- **Runtime contract** — [Node names, attachment directions, clip names and timing, preview-only effects]
- **Performance** — [Triangle counts at levels 0–3, observed artifacts, fleet test status]
- **Regression checks** — [Specific failure, how to reproduce it and how to confirm the fix]

- [ ] Verify the editable source opens with its references and textures.
- [ ] Check the exported ship in Godot at close and tactical distances.
- [ ] Check links and previews, update the project index and verify the GitHub backup.
- [ ] Update “Start here” so the next session can resume from the approved work.
