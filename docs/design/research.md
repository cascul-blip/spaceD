# Research and technology

[Design index](../../README.md) · [Proposed technology tree](technology-tree.md)

## A. Continuous generation

The player can field **up to eight research ships** at every mothership stage once construction is unlocked. Each uses a fleet slot and produces 1 RP per simulation second. There are no diminishing returns. Revisit the cap in playtesting.

The mothership independently produces **0.5 RP/s** throughout the campaign. Transformations leave that rate unchanged. Its internal lab is separate from the eight ships. Total passive income ranges from 0.5 to 8.5 RP/s.

**Recovery test.** Lose all eight research ships with 150 RP remaining on a project. Spend the next five simulated minutes rebuilding harvesters and escorts. The mothership should finish the project in that time, even if the player cannot yet afford another research ship. This keeps research moving during military and economic recovery.

## B. One active technology

- Assign generated RP continuously to the first eligible technology in the player's ordered queue. Completion occurs when its RP cost is met, with no additional timer.
- Changing priority redirects future income. Each technology owns its invested points. An untouched project starts at zero, while a resumed one continues at its saved balance. Removing a project from the queue preserves its progress.
- No RP is lost. Carry excess into the next project. When nothing is eligible, bank unused RP for the next eligible project. Storage is unlimited. Preserve fractions and apply banked RP when an eligible project becomes active.
- Save queue order, every partial balance, unlocked technologies, campaign reveals and banked RP across saves and missions. Ship losses change the rate going forward.

### Example

With two research ships, income is 2.5 RP/s. After 40 seconds, armor has 100 of 300 RP. Move a fresh 60 RP project ahead of it. After 25 more seconds the new project is complete and armor has 102.5 RP. All 162.5 RP are accounted for.

Show the active technology, invested and required RP, rate, ETA, stored RP and draggable queue. A paused item should show its saved progress. Recalculate estimates after ship losses or reordering.

## C. Fleet upgrades

General statistical upgrades have **five sequential levels** with increasing RP costs and campaign gates. Each level applies fleet-wide to all eligible existing and future ships. For example, one armor project improves both fighters and battleships. No separate purchase by hull class is needed.

Major physical changes require a refit. Research unlocks heavy fighter and heavy bomber conversions. A proposed dock refit costs the construction price difference, takes time and preserves ID, name and veterancy.

## D. Campaign visibility

Most of the tree is visible. Show locked milestones with their requirements. Keep selected story technologies hidden until their reveal, including names and revealing dependency labels. Revelation may precede eligibility. Capturing a vessel never unlocks its blueprints.

## E. Completion

All branches can be researched in one campaign. No choice permanently excludes another. Test total income against the full tree and time remaining after the final reveal.

## F. Campaign bonuses

Ships generate continuously regardless of position. Award additional RP at specific authored campaign moments. Apply awards through the same queue and overflow rules. Candidate events include recovering a scientific archive or investigating an anomaly. Event identities, values and timing remain proposals. Track claimed rewards to avoid duplicate payouts on reload.
