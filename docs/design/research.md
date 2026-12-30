# Research and technology

[Design index](../../README.md) · [Proposed technology tree](technology-tree.md)

## A. Continuous generation

Each research ship contributes the same fixed rate R in research points (RP) per simulation second. The mothership contributes R/2 independently. With N research ships the fleet generates **(N + 0.5) × R**. There are no diminishing returns. Losing every research ship still leaves a way to finish work.

Research ships use fleet slots. Tune the maximum research ship count downward if output proves excessive. The rate and cap are balance parameters. The earlier suggested stage limits of 2, 4, 6 and 8 remain candidates.

## B. One active technology

- Assign generated RP continuously to the first eligible technology in the player's ordered queue. Completion occurs when its RP cost is met, with no additional timer.
- Changing priority redirects future income. Each technology owns its invested points. An untouched project starts at zero, while a resumed one continues at its saved balance. Removing a project from the queue preserves its progress.
- No RP is lost. Carry excess into the next project. When nothing is eligible, bank unused RP for the next eligible project. Preserve fractions. Banking and automatic application are the proposed handling of idle income.
- Save queue order, every partial balance, unlocked technologies, campaign reveals and banked RP across saves and missions. Ship losses change the rate going forward.

### Example

With R = 1 and two ships, income is 2.5 RP/s. After 40 seconds, armor has 100 of 300 RP. Move a fresh 60 RP project ahead of it. After 25 more seconds the new project is complete and armor has 102.5 RP. All 162.5 RP are accounted for.

Show the active technology, invested and required RP, rate, ETA, stored RP and draggable queue. A paused item should show its saved progress. Recalculate estimates after ship losses or reordering.

## C. Fleet upgrades

Apply general statistical improvements immediately to eligible existing vessels. Major physical changes require a refit. Research unlocks heavy fighter and heavy bomber conversions. A proposed dock refit costs the construction price difference, takes time and preserves ID, name and veterancy.

## D. Campaign visibility

Most of the tree is visible. Show locked milestones with their requirements. Keep selected story technologies hidden until their reveal, including names and revealing dependency labels. Revelation may precede eligibility. Capturing a vessel never unlocks its blueprints.

## E. Completion

All branches can be researched in one campaign. No choice permanently excludes another. Test total income against the full tree and time remaining after the final reveal.

## F. Campaign bonuses

Ships generate continuously regardless of position. Award additional RP at specific authored campaign moments. Apply awards through the same queue and overflow rules. Candidate events include recovering a scientific archive or investigating an anomaly. Event identities, values and timing remain proposals. Track claimed rewards to avoid duplicate payouts on reload.
