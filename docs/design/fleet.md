# Fleet command and ship roster

[Design index](../../README.md)

## Agreed controls and scale

Use predefined classes. The player has a hard limit of 500 individual vessels, including docked and captured ships. Each strike craft counts individually. No command points. Use player-defined groups and commands instead of managing a separate behavior setting for every ship.

Ctrl+1 assigns the selection to group 1. Press 1 or click its tile to select all surviving members. Apply the same pattern to digits 1–0. Groups may overlap, so a carrier escort can also belong to the whole battle fleet.

### Proposed input map

| Input | Result |
|---|---|
| Click / drag box / Shift-click | Select one / select area / toggle membership in selection |
| Double-click ship / Ctrl+A / Escape | Select visible class / select fleet / clear selection |
| Shift+digit / double-tap digit | Append selection to group / focus group |
| Double-click tile / F / Home | Focus group / selection / mothership |
| WASD / Q and E / middle drag | Pan / rotate / orbit |
| Wheel / Space | Zoom / tactical overview |
| Right-click / M | Context order or planar move / enter destination mode |
| A then enemy or position | Attack target or attack-move |
| S / H / G / P | Stop / hold position / escort / patrol |
| D / R | Dock / repair target |
| Context orders | Harvest, salvage or disable target |

Group tiles show number, optional name, surviving count, aggregate hull, combat status and loss alerts. Queue successive orders with Shift-click. Reserve Shift during destination adjustment for elevation and distinguish it from queueing at confirmation. Exact binding needs a playtest.

### Three-dimensional orders

Default to a horizontal movement plane through the selection. In destination mode place a horizontal marker, hold an elevation modifier and move the mouse vertically, then confirm. Show a translucent grid, vertical guide, projected point, route, distance, ETA and formation preview. The player's horizontal X/Y and vertical Z concept maps to Godot's X/Z ground plane and Y up.

Use cinematic naval motion. Strike craft bank, make attack runs, break off, evade and regroup. Large hulls accelerate and turn deliberately, brake before arrival, correct formation with thrusters and orient batteries without constantly shuffling. Maintain separation in three dimensions. Candidate formations include line, wall, wedge, sphere, shell, escort and carrier group.

| Class | Speed in m/s | Seconds to turn 180° |
|---|---:|---:|
| Scout | 500 | 1 |
| Fighter | 380 | 2 |
| Bomber | 280 | 3 |
| Corvette | 220 | 4 |
| Frigate | 150 | 7 |
| Destroyer | 110 | 10 |
| Cruiser | 80 | 14 |
| Carrier | 55 | 20 |
| Battleship | 45 | 25 |
| Dreadnought | 35 | 30 |
| Mothership | 15–25 | 45 |

## Hyperspace travel

**Jump alignment.** Every ship using its own drive must point its bow toward its destination in three dimensions and hold that heading through jump initiation. This applies to tactical and long-range jumps. Docked passengers travel with their host. An observer can infer the bearing from a ship’s turn, but facing alone gives away neither the distance nor the exact arrival point.

A retreating battleship may have to expose its weak stern while it aligns. A ship diving toward a lower destination may expose its dorsal armor. Use normal turn rates and [directional armor](combat.md) throughout the maneuver. Enemy commanders must follow the same rules. Players can watch for a turn and move escorts to screen a vulnerable face or concentrate fire on an enemy preparing to leave.

**Strategic departure.** Every mission ends with a coordinated long-range jump. Ships left behind are permanently lost. Proximity alone is insufficient for ships without drives.

| Vessel | Long-range travel | Free mothership repairs |
|---|---|---|
| Scouts, fighters and bombers, including heavy variants | Dock with the mothership or a jumping carrier | Yes |
| Other vessels below cruiser size | Dock with mothership | Yes |
| Cruiser, including heavy and guided missile cruisers | Dock with mothership | No |
| Above cruiser size, including battlecruisers | Own drive | No |

Classify unusual support hulls, carriers and captured ships by equivalent size. Record the assigned class on each ship definition so players can plan recovery. A carrier with its own drive takes its docked strike craft through both long-range and tactical jumps. If a carrier cannot depart, its embarked squadrons are also at risk. Give the player time to transfer them when possible.

**Tactical micro-jumps.** Large drive-equipped ships can reposition within a battlefield. The mothership gains this ability through late-game research. Its strategic jump capability is available from the first escape. Each micro-jump consumes a resource and starts a cooldown. The resource, price, range and cooldown duration remain open. Gas from the existing stockpile is a candidate.

### Proposed departure controls

Preview the turn and time to alignment before committing. A visible drive flare during charge helps both sides distinguish jump preparation from ordinary maneuvering. Show the destination marker only to the issuing player.

A fleet recall routes strike craft to available carriers or the mothership, sends other dependent hulls to the mothership and aligns independent drives. Show remaining docking time by group, disabled drives and a named list of ships at risk, including passengers aboard stranded carriers. Require confirmation before abandoning any vessel. Keep transit capacity separate from repair throughput so a full 500-ship roster can embark given enough time. External transit clamps could accommodate cruisers.

In the [Act 1 finale](act-1.md), the storm opens in normal space. A ship can be close enough to cross safely and still need to dock for the subsequent jump.

## Strike craft

Build scouts, fighters and bombers in groups of three. Research unlocks heavy fighter and heavy bomber upgrades. Interceptors and torpedo bombers no longer have independent production lines. Each craft maneuvers, takes damage and can die independently. Individual survivor selection and paid replacement of missing members at a dock are proposals. Existing craft receive general stat bonuses automatically. Converting to a heavy variant requires a [physical refit](research.md).

| Order | Metal | Gas | Seconds for three |
|---|---:|---:|---:|
| Scout | 150 | 30 | 12 |
| Fighter | 225 | 45 | 18 |
| Heavy fighter | 360 | 90 | 26 |
| Bomber | 360 | 120 | 26 |
| Heavy bomber | 540 | 210 | 36 |

## Ship names and identification

Each Hoshi no Tami frigate and larger ship carries an individual virtue name. Choose an English word for a quality or ideal, with a Japanese equivalent that conveys the same meaning. Both nouns and adjectives work. Keep the name with the vessel’s service record across missions.

Class designations stay in the roster. For example, two FF-01 Akizuki frigates could be *Dauntless* and *Resolve*. Omit individual hull numbers. Equipment stencils identify the mounts on each ship. Akizuki uses **A-01**, **B-02** and **C-03**.

### Possible names

| English | Japanese |
|---|---|
| Courageous | 勇敢 |
| Dauntless | 不屈 |
| Victorious | 常勝 |
| Resolve | 決意 |
| Integrity | 高潔 |
| Steadfast | 堅忍 |
| Compassion | 慈愛 |
| Hope | 希望 |

See the [hull lettering standard](ship-art.md#hull-lettering) and [Akizuki placement study](../models/akizuki/name-port.png).

## Working roster

34 base classes and two heavy strike craft variants. The mothership is one vessel across four stages. Names, lengths and assignments are provisional.

| ID | Class | Length (m) | Role and equipment |
|---|---|---:|---|
| HAR-01 | Hotaru | 65 | Collects metal or gas |
| HAR-02 | Kabuto | 110 | Slower, larger cargo hold |
| REF-01 | Daichi | 320 | Forward resource drop-off |
| RES-01 | Chie | 120 | Generates RP |
| REP-01 | Tsugumi | 100 | Paid field repairs |
| SAL-01 | Kagi | 95 | Salvage, towing and boarding |
| SEN-01 | Kagami | 175 | Extended fleet sensors |
| SYD-01 | Takumi | 850 | Mobile shipyard |
| SC-01 | Suzume | 12 | Fast reconnaissance, resource detection, light autocannons |
| FTR-01 | Tsubame | 22 | Air superiority and subsystem attacks, guns and guided missiles |
| FTR-02 | Shiden | 30 | Heavy upgrade, reinforced armor, autocannons and swarm missiles |
| BMB-01 | Raiden | 40 | Anti-warship runs, torpedoes and defensive guns |
| BMB-02 | Tenrai | 48 | Heavy upgrade, heavy torpedoes and cluster missiles |
| CV-01 | Kagerō | 75 | Assault corvette |
| CV-02 | Inazuma | 85 | Missile corvette |
| CV-03 | Arashi | 80 | Anti-fighter corvette |
| CV-04 | Kasumi | 90 | Electronic warfare corvette |
| FF-01 | Akizuki | 180 | Assault frigate |
| FF-02 | Fubuki | 170 | Flak frigate |
| FF-03 | Shiratsuyu | 200 | Missile frigate |
| FF-04 | Yūdachi | 220 | Beam frigate |
| FF-05 | Hatsuyuki | 190 | Support frigate |
| DD-01 | Murakumo | 350 | Fleet destroyer |
| DD-02 | Shimakaze | 320 | Fast flanking destroyer |
| DD-03 | Yukikaze | 380 | Missile destroyer |
| DD-04 | Akatsuki | 420 | Heavy destroyer |
| CL-01 | Sendai | 500 | Light cruiser |
| CA-01 | Takao | 650 | Heavy cruiser |
| CG-01 | Mogami | 700 | Guided missile cruiser |
| CB-01 | Kongō | 950 | Battlecruiser, high firepower and speed at an armor cost |
| CVL-01 | Ryūjō | 750 | Light carrier |
| CVA-01 | Shōkaku | 1,200 | Fleet carrier and forward strike craft production |
| BB-01 | Nagato | 1,500 | Battleship, long-range bombardment |
| BB-02 | Musashi | 1,800 | Heavy battleship |
| DN-01 | Susanoo | 2,200 | Dreadnought, heavy capital batteries |
| MS-01 | Amagi | 2,500–5,000 | Fleet headquarters, industry and late-game superheavy combat |

## Veterancy

Rank must improve survivability as well as combat performance. Award experience for damage dealt, assists, kills, participation, survival and objectives. Reward harvesting, repairs, RP generation and carrier operations in their own roles. Normalize progression by class. Preserve names and service history including registry, commissioning mission, missions survived, kills, assists, damage dealt and received, and honors. Show rank chevrons and optional elite hull markings.

Proposed bonuses are totals relative to a recruit. Accuracy bonuses are relative. Faster reload means increased firing rate.

| Rank | Hull | Damage reduction | Damage | Accuracy | Reload speed |
|---|---:|---:|---:|---:|---:|
| Recruit | 0% | 0% | 0% | 0% | 0% |
| Trained | 5% | 2% | 3% | 3% | 2% |
| Experienced | 10% | 4% | 5% | 5% | 4% |
| Veteran | 15% | 6% | 8% | 8% | 6% |
| Elite | 20% | 8% | 10% | 10% | 8% |
| Legendary | 25% | 10% | 15% | 12% | 10% |

A 10,000-hull cruiser at legendary rank has 12,500 hull and withstands about 13,889 incoming hull damage before other defenses. Avoid making veterans irreplaceable in combat balance even when the player values their history.
