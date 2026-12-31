# Akizuki · Near-camera geometry

[Optimized copy](../../../art_source/akizuki_game.blend) · [Editable master](../../../art_source/akizuki.blend) · [Original reference comparison](exterior-review.pdf)

| Blender frame 1 | Master | Optimized |
|---|---:|---:|
| Evaluated triangles | 704,152 | 154,908 |
| Mesh objects | 2,542 | 62 |
| Material groups across objects | 3,172 | 328 |
| Distinct materials | 16 | 16 |
| Mirrored object transforms | 448 | 0 |

The geometry pass removed 78% of the triangles. The twin drives fell from 150,200 to 38,840 and the three medium turrets from 85,252 each to 13,596–13,916 each. Circular parts use fewer segments while retaining the original cross sections and hollow bores. The master keeps its linked parts and editable modifiers. Baking transforms into combined meshes duplicates some shared data, so the Blender copy takes slightly more disk space.

| View | Master | Optimized |
|---|---|---|
| Forward quarter | ![Master](prow-overview.png) | ![Copy](game-overview.png) |
| Port | ![Master](prow-port.png) | ![Copy](game-port.png) |
| Starboard | ![Master](prow-starboard.png) | ![Copy](game-starboard.png) |
| Dorsal | ![Master](prow-plan.png) | ![Copy](game-plan.png) |
| Ventral | ![Master](prow-ventral.png) | ![Copy](game-ventral.png) |
| Bow | ![Master](prow-bow.png) | ![Copy](game-bow.png) |
| Stern | ![Master](prow-stern.png) | ![Copy](game-stern.png) |

| [Twin drives](game-twin-engines.png) | [Turret B](game-turret-b.png) |
|---|---|
| ![Drives](game-twin-engines.png) | ![Turret B](game-turret-b.png) |

An independent comparison found no substantial change in silhouette or markings. The close views show sharper edges around the turret and drive panels. Keep the broad bevels and recover smaller highlights during baking.

## Mechanical checks

The simplification initially caused contact at the aft autocannon skirt and between the engine socket fittings and stern web. Keeping those mating bevels restored clearance. Run the original component checks on the simplified parts before combining them by parent. The two [known firing sight lines](whole-ship-review.md#movement-and-firing) still need coordination in Godot.

The saved copy has one mesh per parent group, including the fixed hull. The reopening check tests consistent edge winding, closed edges, positive signed mesh volumes and overall dimensions within 1 cm. It compares all 101 control and attachment transforms against the master at every frame from 1 through 121.

This is the close-view geometry stage. The next step is UV layout and a test bake. The 328 material groups still need consolidation. Godot draw calls, lower detail levels and performance in a mixed fleet remain untested.

## Reproduce with Blender 4.3.2

Run from the repository root. The first command leaves the simplified parts separate in memory for testing. The second rebuilds and overwrites only the derived Blender file. Save any later UV work separately before rebuilding. Omit the final preview argument to verify without updating images.

```bash
scripts=art_source/scripts
blender -b art_source/akizuki.blend --python-exit-code 1 \
  -P "$scripts/optimize_akizuki.py" -P "$scripts/review_akizuki.py" \
  -P "$scripts/check_turret_b.py" -P "$scripts/check_bow_cannons.py" \
  -P "$scripts/check_autocannons.py" -P "$scripts/check_pd.py" \
  -P "$scripts/check_bridge.py" -P "$scripts/check_drives.py" \
  -P "$scripts/check_stern.py" -P "$scripts/check_aft_hull.py" \
  -P "$scripts/check_main_hull.py" -P "$scripts/check_bow_armor.py" -- check
blender -b art_source/akizuki.blend --python-exit-code 1 \
  -P "$scripts/optimize_akizuki.py" -P "$scripts/audit_akizuki.py"
blender -b art_source/akizuki_game.blend --python-exit-code 1 \
  -P "$scripts/check_akizuki_game.py" -- preview
```
