# Think wrong: the worst version, flipped into requirements

A reverse brainstorm. It finds what the design inherited without examining, because designers do not look for failures they share with the current way of working.

## Part 1: two blind worst designs

Two agents from two different families, neither an author family. Neither sees END-STATE or the other's file. Inputs: `notes/ours.md` and `notes/practice.md` (LIGHT: `notes/inside.md` and `notes/outside.md`). Brief:

> Design the version of X that harms its owner most while every screen looks fine. Number every item. Four sections:
> 1. **Obvious failures** (about 10), `O1`, `O2`, ...
> 2. **Subtle failures** (about 15), `S1`, ..., as a table: looks like (a feature that sounds good), harm, noticed after.
> 3. **Worst incentives**, `I1`, ...: what each party is rewarded for that hurts the outcome.
> 4. **The five worst ideas**, `W1` to `W5`, ranked.
> Ground each trait in the notes where you can (dates, incidents, numbers).

Outputs: `WORST-<family>.md` each. Trait IDs elsewhere are `<family>-<section><n>`, for example `A-S2`.

## Part 2: merge, flip, mark

One non-author agent reads both WORST files and the current END-STATE and EVAL-FRAMEWORK.

1. **Merge** duplicate traits; keep the source IDs.
2. **Flip** each trait into a one-line requirement.
3. **Mark** each: **COVERED** (name the section or gate), **PARTLY** (say what is missing), **MISSING**.
4. **Tag Today** on any trait that describes how the team works now.
5. **Count** covered, partly, missing, and Today among the uncovered.
6. **Rank the gaps** by harm, by how far they describe today, and by how long they would stay unnoticed. Each gap gets a one-line requirement and the falsifying metric or gate it needs.

Look hardest at traits that **look like good features** (a pass-rate headline, auto-approval after clean runs, a lessons pipeline, two-family review that reads summaries) and at **Today** traits: who classifies risk, what reviewers actually see, whose work is off the meter, which self-reports count as evidence.

| # | Worst trait (sources) | Requirement (flipped) | Status | Where, or what is missing |
|---|---|---|---|---|
| S5 | "Two-family review": reviewers read a summary; aliases hide one base model (A-S5, B-S4) **Today** | Independence and review input are verified; reviews measured by what they catch | MISSING | No rule for deciding family or what a pass must see |

Output: `INVERSION.md`: obvious traits, subtle traits, counts, ranked gaps.

## Part 3: the inversion revision

Each ranked gap becomes a requirement in the next revision, with a falsifying metric or gate and a DISPOSITION row in a new round ("Round n: inversion").

This revision gets one falsifiability check by a non-author agent, not a full recheck: each new requirement has a metric or gate with the six fields in `eval-framework.md`, and nothing it changed breaks a gate the last recheck passed. Defects found go back to the reviser once; the check runs once more on that fix.

Today traits also go to the team's own operating review as candidate checks that run (a script, a test, a preflight), not as new rule text.
