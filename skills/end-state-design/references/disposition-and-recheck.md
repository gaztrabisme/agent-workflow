# DISPOSITION and the recheck loop

## DISPOSITION.md

One row per numbered item from every input, grouped by source and round. IDs: critique `C<n>`, evaluation check `E<n>`, opinions `O-<family>-<n>`, rechecks `R<round>-<n>`, inversion gaps by their INVERSION number.

Fate: **A** accepted, **AP** accepted in part, **R** rejected.

| Item | Fate | Where and reason |
|---|---|---|
| E1 gate is not a real non-inferiority test | A | EF 5, G6: registered margin, one-sided lower bound; margin widened until n is large enough |
| E8 no error control | AP | Alpha spending accepted; correction on the ship decision rejected: ship needs every test to pass, which already bounds wrong-ship error |
| C7 option space not opened | AP | No third design; the fallback design is named for the stage that would show the need |

Rules:

- A rejection keeps its reason; one without a reason is a defect for the next recheck.
- **Where** names the section or gate id.
- One revision per round, tagged (r2, r3). A partial fix is reopened in the next round under a new tag, not edited silently.
- END-STATE and EVAL-FRAMEWORK headers state what changed in the revision, its author family, and link DISPOSITION.

## Recheck (step 7)

Rechecker: a non-author family. Inputs: the current revision, DISPOSITION, and the previous round's list. For round 1 that list is `CHECK-eval.md` plus the opinions.

Brief:

1. For each listed item: FIXED or NOT FIXED, with the evidence.
2. Recompute any arithmetic, bound or power figure the revision relies on.
3. If no separate evaluation check ran (LIGHT), test each metric: valid, gameable, resolvable at the stated n, scriptable from the stated source.
4. New defects, numbered `R<round>-<n>`, with severity and an exact fix.
5. Verdict.

| Verdict | Meaning | Next |
|---|---|---|
| NOT SAFE | A defect could make a gate take the wrong decision, or a requirement cannot be measured | Revision, then a fresh recheck |
| SAFE WITH LISTED FIXES | Remaining defects are bounded and each has an exact fix | One revision applies exactly the listed fixes; a non-author agent or a script verifies each fix in the text; no further recheck |
| SAFE | No defect changes a decision | Proceed |

Severity: **critical** (a gate can decide wrongly, or a metric cannot mean what it says), **high** (gameable or unresolvable in a way that changes decisions), **medium**, **low** (wording).

## Stop rule

This is the only statement of it. Three step-7 rechecks in a row that return NOT SAFE mean the design does not converge. Stop rechecking. Simplify the design or cut scope and record why. At step 9 the design is then shelved, or adopted with its unresolved defects listed in the plan. The step 5 evaluation check and the post-inversion falsifiability check do not count as rounds.
