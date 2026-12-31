# Akizuki · Start here

**Last completed milestone** — The [four twin flank autocannon mounts](README.md#flank-autocannon-finish) now have a pristine finish alongside the [heavy bow cannons](bow-guns-factory.png) and [A-01, B-02 and C-03](battery-pair.png). [Aft mount](autocannons-aft-factory.png) · [Review history](README.md)

**Next proposed task** — Finish the point-defense mounts. The rest of the ship still needs its material passes. Godot export, LODs and fleet profiling remain ahead.

## Paste into a new chat to continue

> Continue Akizuki in cascul-blip/spaceD. Read docs/models/akizuki/handoff.md and section 9 of docs/models/ship-production.md. Start from art_source/akizuki_autocannon_factory.blend. Apply the pristine material treatment to the point-defense mounts only. Save a new derivative. Preserve the finished turrets, heavy cannon and flank autocannon materials, geometry, controls, ship UVs and packed normal. Compare the point-defense mounts before and after at rest and during recoil. Run the relevant checks, show me the renders and update the handoff. Leave weathering, damage decals and the rest of the hull for later.

## Which file to open

| For | Use |
|---|---|
| Continue painting | [Latest packed model](../../../art_source/akizuki_autocannon_factory.blend), [autocannon textures](../../../art_source/autocannon_factory/), [heavy textures](../../../art_source/heavy_factory/) and [battery textures](../../../art_source/battery_factory/) |
| Inspect individual parts or change geometry | [High-detail master](../../../art_source/akizuki.blend) |
| Inspect simplified geometry | [Game mesh](../../../art_source/akizuki_game.blend) and [optimization notes](geometry.md) |
| Inspect the original bake | [UV model](../../../art_source/akizuki_uv.blend) and [bake instructions](uv-bake.md) |
| Compare earlier experiments | [Clean B pilot](factory-turret-b.png) and [weathered study](turret-b-finish.md) |

**Do not accidentally roll back the paint.** The [battery generator](../../../art_source/scripts/paint_turret_b.py) starts from the UV model and rebuilds only the turrets. For a new assembly, extend the latest painted derivative or explicitly reproduce the earlier passes in order. Use separate filenames for the new outputs. Use the [autocannon paint pass](../../../art_source/scripts/paint_autocannons.py) and [heavy paint pass](../../../art_source/scripts/paint_heavy.py) as examples and reuse the [shared material helpers](../../../art_source/scripts/factory_material.py). Consult the [point-defense builder](../../../art_source/scripts/point_defense.py) for part names and motion.

## Preserve and verify

- FF-01, 180 m, +Y forward, −X port, +Z up. Keep the straight ivory bow, open gun gap, stepped decks, projecting C turret, aligned masts, exposed twin drives and recesses without raised X braces. [Six views](exterior-review.pdf)
- The heavy pair aims with the hull. One barrel masks the other in profile. Both must remain visible from ahead. Keep the 2.45 m recoil and moving muzzle attachments. [Surrounds](gun-surrounds.png) · [Original cycle](heavy-cannons.mp4)
- Keep the ship’s **Akizuki** UV layer, 8K normal and the **Battery Finish**, **Heavy Finish** and **Autocannon Finish** layers intact. Retain the shared material on all 15 turret meshes, the separate material on all four heavy meshes and the separate material on all 16 autocannon meshes. Test new paint coordinates separately. Keep the class model free of individual names. [Factory and lettering decisions](../../design/ship-art.md)
- Baseline for material edits: 154,908 triangles, 62 mesh objects, 101 controls, frames 1–120 at 24 fps, frame 121 closes the loop. Compare the new copy to the **autocannon factory** model for unchanged surfaces and UVs. Compare control motion to the master. Adapt filename guards and expected assignments in the [motion](../../../art_source/scripts/check_akizuki_game.py) and [paint](../../../art_source/scripts/review_autocannons.py) checks before using them on another derivative.
- Two independent aiming poses still mask firing visuals. [Recorded poses](whole-ship-review.md#movement-and-firing) are for later Godot visual coordination. Gameplay obstruction and friendly fire remain disabled.

Update this page when the next milestone lands. Keep large comparisons and reproducible commands in the linked reviews.
