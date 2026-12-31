# Akizuki · Start here

**Last completed milestone** — All four weapon systems now have a pristine factory finish: the [six rotary point-defense mounts](README.md#point-defense-finish) join the [flank autocannons](autocannons-fore-factory.png), [heavy bow cannons](bow-guns-factory.png) and [A-01, B-02 and C-03](battery-pair.png). [Starboard waist burst](pd-starboard-burst.png) · [Review history](README.md)

**Next proposed task** — Finish the twin drive assemblies (`Geometry | Port drive` and `Geometry | Starboard drive`). After review, finish the main hull and superstructure (`Geometry | Hull`). Godot export, LODs and fleet profiling remain ahead.

## Paste into a new chat to continue

> Continue Akizuki in cascul-blip/spaceD. Read docs/models/akizuki/handoff.md and section 9 of docs/models/ship-production.md. Start from art_source/akizuki_pd_factory.blend. Apply the pristine material treatment to the twin drive assemblies only. Save a new derivative. Preserve all finished weapon materials, geometry, controls, ship UVs and packed normal. Compare the twin drives before and after from the engine, nozzle and profile views. Run the relevant checks, show me the renders and update the handoff. Leave weathering, damage decals and the main hull for later.

## Which file to open

| For | Use |
|---|---|
| Continue painting | [Latest packed model](../../../art_source/akizuki_pd_factory.blend), [PD textures](../../../art_source/pd_factory/), [autocannon textures](../../../art_source/autocannon_factory/), [heavy textures](../../../art_source/heavy_factory/) and [battery textures](../../../art_source/battery_factory/) |
| Inspect individual parts or change geometry | [High-detail master](../../../art_source/akizuki.blend) |
| Inspect simplified geometry | [Game mesh](../../../art_source/akizuki_game.blend) and [optimization notes](geometry.md) |
| Inspect the original bake | [UV model](../../../art_source/akizuki_uv.blend) and [bake instructions](uv-bake.md) |
| Compare earlier experiments | [Clean B pilot](factory-turret-b.png) and [weathered study](turret-b-finish.md) |

**Do not accidentally roll back the paint.** The [battery generator](../../../art_source/scripts/paint_turret_b.py) starts from the UV model and rebuilds only the turrets. For a new assembly, extend the latest painted derivative or explicitly reproduce the earlier passes in order. Use separate filenames for the new outputs. Use the [point-defense paint pass](../../../art_source/scripts/paint_pd.py) and [autocannon paint pass](../../../art_source/scripts/paint_autocannons.py) as examples and reuse the [shared material helpers](../../../art_source/scripts/factory_material.py). Consult the [drive builder](../../../art_source/scripts/drives.py) for part names and cyan exhaust geometry.

## Preserve and verify

- FF-01, 180 m, +Y forward, −X port, +Z up. Keep the straight ivory bow, open gun gap, stepped decks, projecting C turret, aligned masts, exposed twin drives and recesses without raised X braces. [Six views](exterior-review.pdf)
- The heavy pair aims with the hull. One barrel masks the other in profile. Both must remain visible from ahead. Keep the 2.45 m recoil and moving muzzle attachments. [Surrounds](gun-surrounds.png) · [Original cycle](heavy-cannons.mp4)
- Keep the ship’s **Akizuki** UV layer, 8K normal and the **Battery Finish**, **Heavy Finish**, **Autocannon Finish** and **PD Finish** layers intact. Retain the shared material on all 15 turret meshes, four heavy meshes, 16 autocannon meshes and 24 point-defense meshes. Test new paint coordinates separately. Keep the class model free of individual names. [Factory and lettering decisions](../../design/ship-art.md)
- Baseline for material edits: 154,908 triangles, 62 mesh objects, 101 controls, frames 1–120 at 24 fps, frame 121 closes the loop. Compare the new copy to the **PD factory** model for unchanged surfaces and UVs. Compare control motion to the master. Adapt filename guards and expected assignments in the [motion](../../../art_source/scripts/check_akizuki_game.py) and [paint](../../../art_source/scripts/review_pd.py) checks before using them on another derivative.
- Two independent aiming poses still mask firing visuals. [Recorded poses](whole-ship-review.md#movement-and-firing) are for later Godot visual coordination. Gameplay obstruction and friendly fire remain disabled.

Update this page when the next milestone lands. Keep large comparisons and reproducible commands in the linked reviews.
