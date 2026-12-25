# EVAL-FRAMEWORK and falsifying metrics

## What a falsifying metric or gate contains

Every requirement and every beyond-the-meta claim in END-STATE points to one. Each has six fields:

1. **Exact measure:** a formula with a fixed unit and a denominator fixed before the system acts.
2. **Source:** a record a script can read (trace, run records, git, a register), marked "exists" or "to add". A "to add" source is built before the gate is used.
3. **Resolution:** sample size, interval and minimum detectable effect, stated before the run.
4. **Falsified if:** the result that would show the requirement or claim failing.
5. **Gaming check:** how it could be gamed (refusing hard work, splitting units, moving cost off the meter, the scored party labelling itself) and the check that catches it.
6. **Decision:** the decision the number can change. A metric that changes nothing is cut.

A missing source prints NOT_MEASURED, never zero, and a NOT_MEASURED guard blocks its gate.

## Outline

1. **Principles:** outcomes, not outputs; every number with n and an interval; any rewarded number will be gamed; absence is not zero. Cite `notes/books.md` by book and chapter, or record "no book library" and cite papers and standards.
2. **North star:** one outcome the owner pays for, with failures charged into it so refusing or splitting work cannot improve it.
3. **Metrics:** primary, guard and diagnostic, each with the six fields.
4. **Private benchmark:** held-out tasks, contamination control, runs per task, refresh rule.
5. **Statistics:** power table, non-inferiority margins where a release must not get worse, error control across looks.
6. **Safety and misuse evaluations:** planted attacks and tamper attempts as fixed corpora with counts.
7. **Detecting gaming:** one row per known way to game each rewarded number.
8. **Release gates:** the rules in order, and what happens on inconclusive.
9. **Evaluating the framework:** validity, agreement between raters, and whether each metric ever changed a decision.
10. **What this measures that existing benchmarks do not.**

## The evaluation check (step 5, on r1)

A checker who wrote neither document tests each metric: valid, gameable, resolvable at the stated n (recompute bounds and power), scriptable from the stated source. It lists every beyond-the-meta claim with no metric that would show it failing. Output: numbered defects `E<n>` with severity and fix, no verdict. In the reference run this check found four critical defects in r1, and more than half the beyond-the-meta claims had no falsifying metric; expect the same on a first draft.
