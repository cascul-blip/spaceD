# Development plan

[Design index](../../README.md)

## Target

Godot 4, single-player first. Validate **500 player vessels and 1,000 enemy vessels simultaneously** before committing to final assets. This is a simulation target, not a measured result. Multiplayer remains optional.

## Proposed architecture

Start in GDScript. Profile first and move expensive work to C++ via GDExtension where measurements justify it. Separate fixed-step simulation from visual presentation. Keep fleet movement, combat, economy, research, campaign and AI state accessible to save/load, mission scripts and the UI independent of camera visibility.

Use kinematic movement, spatial partitions and local avoidance for 3D formations. Stagger targeting decisions and use local candidate queries. Pool projectiles and effects, instance common models where practical, simplify distant ships to lower-detail meshes or tactical icons and use GPU-assisted trails. Preserve combat outcomes when reducing visual detail.

| Work | Initial frequency to test |
|---|---:|
| Rendering | 60+ FPS |
| Movement and projectile simulation | 30–60 Hz |
| Collision avoidance | 10–20 Hz |
| Target acquisition | 5–10 Hz |
| Tactical AI and economy | 5 Hz |
| Strategic AI | 1 Hz, with 2 Hz as an alternative |

## First benchmark

Use placeholder hulls and stress the full fleet in motion with formations, acquisition, turrets, weapons, missiles, trails and simultaneous destruction. Anticipate 5,000–15,000 weapon mounts and thousands of shots. Compare tactical overview and close-up combat at normal and accelerated speed. Check pause and resume, frame time, simulation time, memory and target counts. Record hardware and settings before drawing performance conclusions.

An updated illustrative 500-ship force uses 1 mothership, 24 harvesters, 4 refineries, 5 research ships, 8 repair ships, 12 scouts, 216 fighters, 72 bombers, 48 corvettes, 60 frigates, 24 destroyers, 12 cruisers, 6 carriers, 6 battleships and 2 dreadnoughts. The fighter total absorbs the earlier interceptor allocation. Test capital-heavy fleets too, since a dreadnought and a scout each use one slot.

## Milestones

| Stage | Playable or measurable result |
|---|---|
| M0 Foundation | Godot project, simulation prototype and scale benchmark |
| M1 Command | Orbit camera, selection, numbered groups and 3D destinations |
| M2 Industry | Mothership construction, finite deposits and autonomous harvesting |
| M3 Warfare | Targeting, damage, destruction, basic enemies and defeat condition |
| M4 Fleet operations | Squadrons, formations, carrier operations, repairs and orders |
| M5 Technology | Research ships, tech tree and mothership modules |
| M6 Persistence | Save/load, veterancy, service records and mission transfers |
| M7 Campaign | Authored maps, mission scripting, dialogue and objectives |
| M8 Presentation | Final hulls, contrails, swarms, effects and audio |
| M9 Refinement | Balance, accessibility, difficulty and optimization |

Prototype visual effects early enough to measure their cost. The first playable slice needs only representative classes. The full proposed roster is a campaign goal.
