# Amagi: The Long Journey

In this single-player 3D space RTS, you command the Hoshi no Tami fleet as it escapes the Sarvan Empire after 2,000 years of enslavement. Aboard Amagi, 600,000 people are returning to Yakusoku, their occupied homeworld. The mothership builds the fleet, repairs smaller ships and carries your industrial base between battles. Losing it ends the mission.

![Amagi leaving the mining asteroid](docs/art/amagi-first-launch.png)

## Fleet models

**Starting a new chat?** Use the [ship production guide and starter prompts](docs/models/ship-production.md) or [resume Akizuki](docs/models/akizuki/handoff.md). For another ship, copy the [worksheet](docs/models/ship-template.md). The [modeling pipeline](docs/models/README.md) includes the Hotaru and Godot examples.

[Hotaru harvester](docs/models/hotaru/README.md) · [Tsubame fighter](docs/models/tsubame/README.md) · [Kagerō corvette](docs/models/kagero/README.md) · [Inazuma corvette](docs/models/inazuma/README.md) · [Akizuki frigate, twin drives and animated weapons](docs/models/akizuki/README.md) · [Akizuki geometry comparison](docs/models/akizuki/geometry.md) · [UV and normal bake](docs/models/akizuki/uv-bake.md) · [Turret B materials](docs/models/akizuki/turret-b-finish.md) · [Akizuki dorsal turrets](docs/models/akizuki/battery-pair.png)

Import [game/project.godot](game/project.godot) in Godot 4 and press F5. The viewer opens on Hotaru. Press T for Tsubame, H for Hotaru, K for Kagerō or I for Inazuma. Drag to orbit, scroll to zoom and press 1–4 for detail levels. Press A to pause or resume harvesting independently of camera spin.

## Game design document v0.24

**Current focus — [fleet gallery](docs/design/fleet-gallery.md) and [Act 1](docs/design/act-1.md).** Recover the ancestral mothership, escape the Sarvan Empire and cross the storm. See [fleet travel](docs/design/fleet.md#hyperspace-travel) for the rules governing departure. The [proposed technology tree](docs/design/technology-tree.md) still needs cost and pacing tests.

| Chapter | Contents |
|---|---|
| [Campaign and presentation](docs/design/campaign.md) | Mission flow, persistence, difficulty, art direction and scale |
| [Act 1](docs/design/act-1.md) | First enemy, visual direction, pursuit and escape missions |
| [Fleet gallery](docs/design/fleet-gallery.md) | Four stages of Amagi, fleet recognition plates and Sarvan designs |
| [Ship concept art](docs/design/ship-art.md) | Amagi’s first launch, Hotaru harvester and Tsubame fighter |
| [Fleet command](docs/design/fleet.md) | Camera, controls, movement, veterancy and ship roster |
| [Mothership and economy](docs/design/industry.md) | Harvesting, modules, construction, docking, repairs, salvage and capture |
| [Combat](docs/design/combat.md) | Directional armor, targeting, weapon families, missiles and explosions |
| [Research](docs/design/research.md) | RP generation, queue, refits and campaign gates |
| [Development plan](docs/design/development.md) | Godot architecture, performance targets and milestones |

The first playable campaign mission remains in design. Each chapter distinguishes agreed rules from proposed details. Names, numerical balance tables, mission counts and specific loadouts are working examples unless explicitly agreed. The 500-vessel cap, production groups of three, repair rates and 90% scrap refund are decisions.

## Decision history

- **v0.1** established the persistent campaign, handcrafted maps, predefined classes, Godot 4 and a late-game target of 500 player ships facing up to 1,000 enemies.
- **v0.2** settled on numbered groups, direct orders, tougher veterans, cinematic naval movement and a hard ship cap. No command points, fuel or ammunition management.
- **v0.3** added continuous spending, pausable projects, expandable storage, free mothership repairs below cruiser size and commissioning captured ships. Crew is unlimited. Emergency abilities are deferred.
- **v0.4** restricted capture to battlecruiser size and above, dropped reverse engineering, set the scrap refund and simplified strike craft. Added directional armor as a separate health pool, progressive shields, unobstructed friendly fire lanes and damaging destruction explosions.
- **v0.5** established continuous research with saved progress, half-rate mothership research, campaign bonuses and nonexclusive branches. Scrapping requires a return to the mothership and permanently loses veterancy.
- **v0.6** set a global eight-ship research cap, unlimited RP storage, fixed mothership income and five levels of fleet-wide statistical upgrades.
- **v0.7** established the four-act exodus, the first enemy’s Persian-inspired desert heritage, shared economic rules and an escape finale against the full army.
- **v0.8** established the mining discovery, escape from enslavement, promised world, storm crossing, drive classes, tactical micro-jumps and permanent losses at departure.
- **v0.9** established the famine, loss of the ancestral homeworld, millennia of enslavement, human factions and priestly advisers. Jumping ships must face their destination. Carriers transport docked strike craft and the mothership gains tactical jumps late in the campaign.
- **v0.10** established the return to the occupied ancestral world, 2,000 years of enslavement, the player’s discovery of Amagi, independent military command and a civilian population aboard the ship.
- **v0.11** set the title, the Hoshi no Tami identity, the 600,000-person manifest, two branches of leadership and an established player character.
- **v0.12** named Yakusoku, established succession by royal designation, confirmed a male protagonist and placed the evacuation after months of secret restoration. The campaign may span years to decades.
- **v0.13** introduced the first three ship concepts and confirmed Kaito Shimizu, the restored monarchy, the asteroid colony and a 20-year campaign framework.
- **v0.14** added 14 concept illustrations covering the rest of the player roster and 15 proposed Sarvan designs.
- **v0.15** added the scripted Tsubame model, four exported detail levels and a Godot inspection scene.
- **v0.16** revised the Tsubame with recessed guns, swept wings and long forked tail guards around the drives.
- **v0.17** added the animated Hotaru harvester and ship selection in the Godot viewer.
- **v0.18** revised Hotaru with slim hydraulic arms, a wider intake, an inward-swinging front grille and a rounded port cab.
- **v0.19** extended the Hotaru chute to a 30° slope and introduced enclosed arm pivots, angled shoulders and a lower, faceted cab.
- **v0.20** shortened Hotaru’s chute to the midpoint between the two previous lengths and flared the shoulder armor beneath the three-star panels.
- **v0.21** tapered Hotaru’s shoulders inward below a raised ridge and fitted each cutter with a hooked upper jaw and smaller lower jaw.
- **v0.22** gave Hotaru angular claws, raised the cabin sill to 0.70 m above the shoulders and rebuilt the stern with tapered armor and recessed drives.
- **v0.23** retired the animated prototype and promoted the reference-based Hotaru model with layered shoulder armor and four preview detail levels.
- **v0.24** added an eight-second harvesting loop with telescoping arms, sequenced ion cutters and ore entering through the hinged grille.

Later decisions take precedence. Keep new answers alongside the relevant rules and update the resume point when the discussion moves on.
