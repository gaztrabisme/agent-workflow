---
name: end-state-design
description: "Designs the ideal end state of a product, major version, process or service, with an evaluation framework whose every requirement has a falsifying metric or gate, then gets the owner to adopt or shelve it. USE WHEN setting a roadmap, starting a product or major version, or asked to 'design the ideal X', 'go beyond the current meta', or 'think wrong'. Not for deciding the next feature, nor for user research and flows. Keywords: end state, product vision, ideal design, roadmap, beyond the meta, evaluation framework, reverse brainstorm, worst product, inversion, disposition table."
---

# End-state design

Produces **END-STATE** (the ideal X, its staged path from today, its riskiest assumptions) and **EVAL-FRAMEWORK** (the metrics and gates that show, release by release, whether the work is getting closer). **DISPOSITION** records the fate of every point a reviewer raised; **INVERSION** records the worst-version exercise. The run ends when the owner adopts the result into the plan or shelves it with a reopen trigger.

The reader is the owner who funds the roadmap and the coordinator who runs it.

## When it fires, and when a sibling owns it

- **This skill:** the ideal design of a product, a major version, a process or a service, where the answer sets direction for months.
- **Not this skill:** the next feature or release inside an existing direction; user research, flows and screens.
- **The project's spec method instead:** turning an adopted stage into business rules and locked tests. This skill ends where that one starts.

## Principles

1. **Beyond the current meta, not catch-up.** Each "beyond the meta" claim names the gap it fills and the evidence that the gap exists.
2. **Every requirement can fail.** Each requirement in END-STATE carries a falsifying metric or gate (`references/eval-framework.md`). One without is cut or labelled a proposal.
3. **Authors never review their own design.** The **author families** are every model family that wrote either design, any revision or the final documents. They are excluded from opinions, rechecks and worst-version designs. Every output header names its author family.
4. **Blind before merged.** The designs, the opinions and the worst-version designs do not see each other; worst-version designers do not see the design.
5. **Every point gets a fate** in DISPOSITION: accepted, in part, or rejected, with the reason. One revision per round.
6. **Inversion finds governance gaps.** Look hardest at worst traits that look like good features, and at traits that describe how the team works today.
7. **A design on a shelf is waste.** The run is done only when adopt or shelve is written into the plan.

## Tiers and steps

| Tier | Use for | Steps | Reference |
|---|---|---|---|
| FULL | Roadmap-setting: a product, a major version, an operating model | 9 | `references/full-tier.md` |
| LIGHT | One component or one process; about one fifth of FULL | 6 | `references/light-tier.md` |

FULL steps: (1) confirm goal, cap and paths with the owner; (2) five parallel research agents; (3) two blind designs, evolutionary and radical; (4) cross-critique; (5) synthesis into END-STATE, EVAL-FRAMEWORK and DISPOSITION, then the evaluation check on r1; (6) blind opinions from non-author families; (7) adversarial rechecks until SAFE WITH LISTED FIXES; (8) think wrong (`references/think-wrong.md`); (9) owner decision.

**Runner.** Steps 2 to 5 run as one script for Claude Code's Workflow tool: `references/templates/workflow-full.js`. With no workflow runner, dispatch the same briefs step by step through the lane plan. Steps 6 to 8 always dispatch through the lane plan, because they need other families.

## Routing and independence

- Route every agent through the user's lane plan (`~/.claude/machine.md`, or the file their instructions name). The skill names roles, not lanes. The lane plan must name each lane's base-model family; aliases and resellers of one base model are one family.
- The synthesis and revision family differs from at least one design family.
- If no open family is outside the author families, stop before step 6. The owner opens a lane or accepts same-family review, recorded as "independence unmet".

## Cost

- Step 1 sets a hard cap on tokens, agents and hours. Stop before any step projected to exceed what is left.
- Research agents have per-agent caps; opinions go to at most four families, the most diverse base models first.
- Moving a LIGHT run up to FULL is a new owner decision with its own cap.
- Record one row per agent run in cost.csv in the output folder (step, role, family, tokens, minutes), copied from the runner's result and each lane's run record, and total it with a script. The report quotes that total.

**Reference run.** One FULL run on a delegation tool: the step 2 to 5 workflow used 11 agents, 1.64 M tokens and 25 minutes. With opinions, three rechecks and think-wrong, the total was about 10 M tokens, most on cheap lanes.

## Gates

- **Grounding:** external claims cite sources; vendor claims are kept apart; book claims name book and chapter.
- **Falsifiability:** before step 9, a non-author agent or a script confirms every requirement and beyond-the-meta claim has a metric or gate.
- **Independence:** the run record lists author families and each reviewer's family.
- **Disposition:** every numbered item from critiques, checks, opinions, rechecks and the inversion has a row.
- **Stop rule:** `references/disposition-and-recheck.md`.

## Anti-patterns

- A design that matches today's best comparable system and calls it the future.
- Rechecking forever instead of applying the stop rule.
- Turning "today" traits from the inversion into new prose rules instead of checks that run.

## References

- `references/full-tier.md`: briefs, outputs and checks for each FULL step; defaults for paths and owner answers.
- `references/light-tier.md`: the LIGHT steps.
- `references/think-wrong.md`: worst-version brief, merge, flip and mark, the INVERSION table.
- `references/disposition-and-recheck.md`: DISPOSITION, IDs, the recheck verdict scale and the stop rule.
- `references/eval-framework.md`: what a falsifying metric or gate contains, the EVAL-FRAMEWORK outline, the evaluation check.
- `references/templates/workflow-full.js`: the Workflow-tool script for steps 2 to 5.
