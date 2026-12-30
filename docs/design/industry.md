# Mothership and economy

[Design index](../../README.md)

## Resource loop

Metal and gas are finite. Harvesters fill their holds, travel to the mothership or a mobile refinery, unload and return to work. Only delivered cargo becomes available. Start with a multipurpose harvester. Heavy harvesters trade speed for payload. Intercepting transports or moving a refinery changes the economics of distant deposits.

Metal comes from asteroids, debris and wrecks and supports hulls, armor, structure and repairs. Gas from clouds, nebulae and collection zones supports propulsion, electronics, shields and advanced weapons. Both have storage limits that upgrades expand. There is no crew, ammunition or routine movement fuel budget. Tactical micro-jumps consume a resource that remains to be chosen. Research ships and the mothership generate [RP](research.md).

## Evolution

The mothership starts as a slow, armed headquarters with strong defenses and moderate anti-capital capability. It becomes a superheavy combat vessel late in the story. Major transformations visibly extend the hull while modules let players choose how to specialize between milestones.

The proposed layout puts sensors and bridge forward, a central reactor between paired shipyards, cargo and processing aft, and hangars beside the jump drive ahead of the main engines. Story events might require securing an orbital yard, recovering a reactor or protecting reconstruction.

| Proposed attribute | Pioneer | Expedition | Vanguard | Ascendant |
|---|---:|---:|---:|---:|
| Length (m) | 2,500 | 3,200 | 4,100 | 5,000 |
| Hull | 50,000 | 100,000 | 200,000 | 400,000 |
| Shields | 10,000 | 30,000 | 75,000 | 150,000 |
| Metal capacity | 5,000 | 15,000 | 35,000 | 75,000 |
| Gas capacity | 2,500 | 7,500 | 17,500 | 37,500 |
| Small bays | 2 | 3 | 4 | 6 |
| Medium bays | 1 | 2 | 3 | 4 |
| Heavy bays | 0 | 1 | 2 | 3 |
| Capital bays | 0 | 0 | 1 | 2 |
| Module slots | 4 | 8 | 12 | 16 |
| Speed (m/s) | 15 | 17 | 20 | 25 |

Scale point defense, flak and missile coverage through the stages. Add heavy guns as the fleet grows. A proposed Vanguard prototype becomes the Ascendant's AMATERASU spinal particle cannon, a long-range penetrating beam with a visible charge, narrow forward arc and long reload. It needs careful alignment and leaves flanks exposed. Emergency cooldown abilities remain deferred.

### Proposed modules

Mount modules at visible attachment points. Each uses one or more slots. Limit unique systems, apply diminishing bonuses to duplicates, permit partial refunds for dismantling and preserve modules through transformations. Targeted modules can be destroyed and rebuilt at a cost.

| Group | Options |
|---|---|
| Industrial | Fabrication plant (+15% speed), metal or gas refinery (+15% yield), storage (+25%), auxiliary production queue, recycling, repair bay |
| Military | Point defense, flak, heavy cannon, missile battery, shield capacity, reinforced armor, shield regeneration |
| Science | Research queue monitoring, extended sensors, anomaly scanner, electronic warfare, nearby fleet targeting |
| Support | Paid repair drones, hangars, crew training for starting XP, salvage tractor beams, faster jump charging |

## Production

The mothership builds every class and continues production while moving. Carriers construct and replenish strike craft. Mobile shipyards can build harvesters, research and repair ships, corvettes, frigates and destroyers. Cruisers, capital ships and mobile shipyards remain exclusive to the mothership.

Proposed bay assignments put strike craft in small bays, industrial vessels through frigates in medium bays, destroyers, cruisers and shipyards in heavy bays, and carriers through dreadnoughts in capital bays. Larger bays may take smaller projects. Show the hull assembling, systems coming online and the ship launching to a rally point.

**Agreed spending rule.** Pay continuously in proportion to progress. The player can pause any ship or module upgrade independently, retaining progress and stopping spending. A 1,500 metal / 600 gas project taking 100 seconds draws 15 metal and 6 gas per second at full speed.

**Proposed queue behavior.** Queued orders cost nothing. Assign a compatible bay and reserve fleet slots on starting. A paused project occupies its bay. On shortage, throttle progress to available inputs, then resume automatically when supply returns. A manual pause stays paused. Allocate high, normal and low priorities in order, sharing resources proportionally within a tier. Keep progress between missions and suspend during hyperspace. Canceling an unfinished project refunds a suggested 75% of spent resources. This is separate from scrapping a finished ship.

Show stock versus storage, incoming and outgoing rates, net flow, RP rate and fleet slots in use and reserved. Each bay shows the order, progress, time remaining, consumption, shortage and pause/cancel controls. Support drag reordering, Shift-click for five orders, separate module controls and rally points.

| Example order | Metal | Gas | Seconds |
|---|---:|---:|---:|
| Harvester | 150 | 25 | 15 |
| Research ship | 400 | 150 | 45 |
| Assault frigate | 350 | 100 | 30 |
| Flak frigate | 300 | 125 | 30 |
| Destroyer | 800 | 300 | 60 |
| Cruiser | 1,500 | 600 | 90 |
| Carrier | 2,000 | 800 | 120 |
| Battleship | 3,500 | 1,500 | 180 |

See [strike craft orders](fleet.md) for three-ship prices.

## Repairs

Every vessel smaller than a cruiser, including destroyers, can dock with the mothership for free hull and armor repairs. Cruisers and above require paid work. Cruisers must still dock at the mothership for [hyperspace travel](fleet.md#hyperspace-travel). Transport docking grants no free repairs. Classify support vessels by equivalent size. Shields recharge freely. Paid field repairs are available even to smaller ships that cannot afford time away from battle.

Let M and G be original costs, h the fraction of maximum hull missing and a the fraction of total armor missing across all faces. Armor costs one quarter of equivalent hull work.

- Metal = M × (0.40h + 0.10a)
- Gas = G × (0.20h + 0.05a)

A 1,500 metal / 600 gas cruiser missing half its hull and all armor costs 450 metal and 90 gas to restore. Preserve veterancy and calculate fractions against upgraded maxima. Track fractional resources internally.

Suggested full dock times in seconds are scout 5, fighter 8, bomber 12, corvette 18, harvester 20, research ship 30, frigate 40 and destroyer 60. Scale by damage. Wait in a holding pattern if full, then enter, repair and relaunch or stay docked. Free carrier repairs for strike craft remain a proposal.

Suggested field providers include the mothership, repair ships, shipyards and repair drones. Charge gradually, pause on shortage, slow work under fire and allow automatic repairs to be disabled. Repair vessels would need another provider for their own repairs.

## Salvage, capture and scrapping

Distinguish three operations by the state of the vessel.

1. **Wreckage.** Recover resources from destroyed ships of either side. Proposed recovery ranges are 5–10% for strike craft, 10–15% for corvettes, 15–25% for frigates, 20–30% for destroyers, 25–35% for cruisers and 30–40% for capital ships. Reactor damage, remaining structure, salvage research and experience can affect yield. Handcrafted derelicts can provide salvage and towing objectives.
2. **Enemy capture.** Only battlecruiser-size or larger ships qualify. Disable, attach salvage ships, protect the boarding operation, commission the vessel and repair its systems. Retain the enemy hull and weapons, add player markings and count it toward the cap. No reverse engineering or blueprint unlock. Capture yields a commissioned ship, which can later be scrapped normally.
3. **Scrapping.** All player-controlled ships, including allied acquisitions and captures, refund **90% of original metal and gas**. Assign captured hulls a resource value. The ship must fly back to the mothership, dock and be dismantled there. Mobile yards and carriers cannot scrap ships. Award the refund and free the fleet slot on completion. Scrapping permanently loses all veterancy. A replacement must be built from scratch. A confirmation prompt is proposed. Protecting the mission-critical mothership from scrapping is a proposed exception to confirm.

| Proposed target | Salvage ships | Boarding seconds |
|---|---:|---:|
| Battlecruiser | 4 | 60 |
| Fleet carrier | 5 | 90 |
| Battleship | 6 | 120 |
| Heavy battleship | 8 | 150 |
| Dreadnought | 10 | 180 |

Judge carriers by equivalent hull size. A smaller light carrier falls below the threshold. Whether story vessels get immunity remains open.

**Balance check.** A battleship at 10% hull costs 1,260 metal and 270 gas for hull work alone. Scrapping and replacing it costs a net 350 metal and 150 gas at the agreed flat refund. Include return flight, docking, dismantling, waiting for a bay and the full 180-second example build time. Add transit back to the fighting to measure actual time off the line. Compare that absence and lost veterancy against field repair time and cost. A captured hull may be impossible to replace.

**Docking detail to test.** A dedicated external dismantling berth could accept cruisers and larger hulls without granting free repair access. Keep the free-repair cutoff at destroyers. Keep the 90% rule while testing. Also resolve refunds above storage capacity and captures at the fleet cap.
