# Combat

[Design index](../../README.md)

## Rules agreed through v0.4

Kinetic rounds travel through space and can miss. Missiles guide toward targets. Incoming missiles and torpedoes can be intercepted. Beams hit effectively instantly. Turret arcs and tracking speeds constrain engagement. A fast fighter can cross a heavy gun's sightline before the turret catches it.

Friendly ships neither take friendly weapon damage nor block shots. Apply this to projectiles, missiles, beams and area weapons. Ship destruction deals area damage. **Open boundary:** the latest suggestion treats reactor blasts as environmental hazards that hurt both sides. The player approved area damage but has yet to specify whether allies are affected. Enemy hulls intercepting shots and solid terrain blocking fire are also proposals.

Shield technology spreads to smaller ships through [research](research.md). Armor has its own health, with weak and strong faces. Hull loss destroys the vessel. A Disable Target order lets the player neutralize a threat or prepare for boarding. The [capture threshold](industry.md) applies even when a smaller ship can be disabled.

## Proposed damage sequence

1. Apply the hit to active shields. Recharge begins after a quiet interval and costs no resources. Shield generators can be disabled.
2. Transform the impact into the target's local frame and identify the struck face. Remaining damage hits only that armor pool.
3. Carry overflow to the hull. Further hits on a breached face go straight to hull while shields are down. Other faces keep their own armor.
4. At zero hull, cease operations and begin the destruction sequence.

| Example cruiser face | Armor HP |
|---|---:|
| Forward | 4,000 |
| Port | 3,000 |
| Starboard | 3,000 |
| Dorsal | 2,000 |
| Ventral | 1,500 |
| Aft | 1,500 |
| Total | 15,000 |

Turning the bow toward an enemy presents 4,000 points of protection. A bomber below the ship needs to clear only 1,500. A commander can rotate a breached face away from fire. A single armor pool for strike craft is a proposed simplification.

Display shield, armor and hull bars with a top-down face diagram, separate dorsal and ventral indicators, numeric percentages and breach alerts. Match visible damage to the struck section with scorches, torn plating, venting, electrical arcs, fires and failing lights.

## Subsystem attacks

Proposed disable order targets shield generators, engines, maneuvering thrusters, primary weapons, point defense and remaining weapons. Cease fire when disabled. Show subsystem status, capture eligibility and attached versus required salvagers. Decide how already airborne ordnance should behave when a target becomes disabled.

Mothership subsystem loss should have local consequences. Engines affect movement, bays interrupt production, hangars reduce docking, sensors reduce detection, generators reduce shielding, batteries stop firing, modules lose their bonuses and jump drive damage prevents departure. Allow paid reconstruction. Use hull thresholds for escalating warnings and visuals rather than stacking automatic penalties.

| Remaining hull | Presentation |
|---|---|
| Above 75% | Operational |
| Above 50% through 75% | Visible hull damage |
| Above 25% through 50% | Fires and electrical faults |
| Above 10% through 25% | Critical alarms and emergency lighting |
| Above 0% through 10% | Structural failure warnings |
| 0% | Destruction and mission failure for the mothership |

## Proposed weapon families

| Family | Mounts and behavior |
|---|---|
| Kinetic | Fighter autocannons, rotary guns, medium and heavy cannons, railguns, heavy railguns and dreadnought mass drivers. Model muzzle speed, lifetime, spread and lead. |
| Energy | Pulse and continuous lasers, beam cannons, heavy beams, particle lances and spinal guns. Strip shields before armor attacks. |
| Missiles | Agile guided salvos approach from several angles to saturate defense. |
| Torpedoes | Slow, durable, low-turning heavy warheads in small volleys against large targets. |
| Flak | Proximity bursts spread fragments among strike craft, corvettes and swarms. |
| Point defense | Automatic interception with finite tracking, range, arcs and concurrent target capacity. |

Illustrative traverse speeds in degrees per second are point defense 240, light autocannon 180, medium autocannon 90, heavy cannon 35, railgun 20, heavy railgun 10 and mass driver 5.

### Missile choreography

Eject missiles outward from launch cells in rapid sequence. Ignite once clear of the hull. During cruise, vary spiral phase, orientation and frequency around the shared route so exhaust trails weave through one another. Separate into attack vectors and accelerate into the terminal approach. Preserve individual interception and limit visual clutter at distance.

| Battery | Missiles per salvo | Purpose |
|---|---:|---|
| Light guided | 2–4 | Strike craft pursuit |
| Standard | 4–8 | General attack |
| Swarm | 12–24 | Saturation |
| Heavy | 4–8 | Durable anti-ship attack |
| Cluster | 2–4 | Release guided submunitions |
| Saturation | 32–64 | Capital barrage |

Multiple batteries can exceed 100 missiles in a volley. Suggested point-defense priority runs from heavy torpedoes through cluster, heavy and standard missiles to bombers and fighters.

### Candidate damage multipliers

| Weapon | Shield | Armor | Hull |
|---|---:|---:|---:|
| Autocannon | 75% | 90% | 100% |
| Heavy cannon | 80% | 125% | 100% |
| Railgun | 80% | 150% | 125% |
| Laser | 125% | 75% | 100% |
| Beam cannon | 150% | 90% | 110% |
| Missile | 100% | 100% | 125% |
| Torpedo | 75% | 150% | 175% |
| Flak | 75% | 50% | 100% |

### Combined arms

Fighters hunt bombers and exposed subsystems. Corvettes and flak frigates screen large ships. Assault frigates punish corvettes, destroyers punish frigates and cruisers lead groups against destroyers. Beam frigates strip shields before bombers attack the ventral armor. Missile frigates threaten slow hulls until point defense catches up. Battleships dominate direct engagements but need protection against flanking and coordinated bombers. Carriers extend strike craft operations away from the mothership.

## Destruction proposal

| Vessel | Seconds to detonation | Radius (m) |
|---|---:|---:|
| Scout | 0.3 | 0 |
| Fighter | 0.5 | 0 |
| Bomber | 0.8 | 25 |
| Corvette | 1.5 | 50 |
| Frigate | 3 | 120 |
| Destroyer | 5 | 250 |
| Cruiser | 8 | 450 |
| Battlecruiser | 10 | 650 |
| Carrier | 12 | 800 |
| Battleship | 15 | 1,000 |
| Dreadnought | 20 | 1,500 |
| Final mothership | 30 | 3,000 |

For a battleship, lose control at zero hull. Over seconds 1–3 guns fall silent, internal blasts spread and engines fail. At 5–9 seconds drift, roll, shed turrets and brighten the exposed reactor. At 11–13 seconds secondary blasts fracture the hull. Detonate at 15 seconds and leave salvageable wreckage.

Test linear falloff from full damage at the origin to zero at the radius. A 4,000-point blast would deal 2,000 halfway out. Consider automatic withdrawal from critical reactors, visible danger warnings and the possibility of chain reactions.
