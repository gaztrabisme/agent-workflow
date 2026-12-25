# FULL tier: the nine steps

Each step lists its brief, its output and the check before the next step. All outputs go in one folder, `OUT`; research goes in `OUT/notes/`, which the first agent to write there creates. Every brief carries the common context: what X is, the customer, the goal paragraph from step 1, today's date, the evidence rules, and the files no agent may read (credential files, private folders).

Evidence rules for every agent: cite each external claim with a URL; mark vendor claims and keep them apart from independent measurement; mark anything seen only in a search snippet; name book and chapter for book claims; write only inside `OUT`; put the author's model family in the header of every file written.

## Defaults

- **Decisions record:** the project's own; if it has none, `OUT/decisions.md`.
- **Plan:** the path is asked at step 1 and recorded.
- **Owner does not answer at step 1:** do not start.
- **Owner answers "adopt with changes" at step 9:** the changes re-enter revision (step 5 rules, DISPOSITION rows), then step 9 again.

## 1. Confirm the goal (owner)

Put these to the owner, by name, in one message, and record the answer in the decisions record:

- **Customer:** who uses X daily and who pays for it. The designers write as that customer.
- **Scope:** what X is and is not; what it may replace.
- **Ambition:** one step beyond the current meta; the form is open.
- **Tier and cap:** FULL or LIGHT, with a hard cap on tokens, agents and hours.
- **Plan path:** where the adopt-or-shelve decision will be written.

## 2. Parallel research (5 agents)

Each research agent stays within 10 searches and 6 full-source reads, and returns a 15-line summary. The search, fetch and book-library tool names come from the template's CONFIG.

| Agent | Brief | Output |
|---|---|---|
| comparables | How comparable systems do X: model, mechanisms, how quality is verified, cost control, failure handling, what is missing. End with a table and "what nobody does yet". | `notes/comparables.md` |
| papers | Recent research on X's hard problems: what was measured, effect size, limits. End with design implications and open questions. | `notes/papers.md` |
| practice | Practitioner evidence: blogs, postmortems, incidents, cost reports, standards. End with recurring pains and patterns that work. | `notes/practice.md` |
| ours | Our own records only: retros, decisions, run logs, defect registers. Top 10 pains with dates and numbers, what must be kept, what the owner keeps asking for. | `notes/ours.md` |
| books | The book library: how to evaluate X (measurement, outcome metrics, gaming, experiment design and power, SLOs, test adequacy) and design principles for X's kind. A second book that confirms or contradicts. | `notes/books.md` |

`books.md` is always written. With no book library it says "no book library", and EVAL-FRAMEWORK cites papers and standards and records the gap.

Check: all five files exist and are not empty; `ours.md` quotes dated evidence.

## 3. Two blind designs (2 agents)

Both read all notes and write as designer and demanding customer; neither sees the other.

- **Evolutionary:** the strongest end state reachable by growing today's X.
- **Radical:** X designed fresh for the next two years; beyond what anyone does today, but buildable and testable.

Both cover: one-sentence thesis; jobs per user; form and why; core mechanisms; non-goals; each beyond-the-meta claim with the evidence gap it fills; how it serves the project's goals; three riskiest assumptions; a staged path from today.

Check: both files exist.

## 4. Cross-critique (2 agents)

Critics are not design authors. If the critics share the designers' family, record it; steps 6 and 7 then carry the cross-family check.

- **"Really beyond the meta?":** claims already standard, unbacked by the research, or leaving the pains in `ours.md` unsolved.
- **"Buildable and safe?":** mechanisms that cannot be built or tested, safety and misuse holes.

Each finding is numbered (`C1`, `C2`, ...) with severity, which design, and the fix; then which ideas survive.

## 5. Synthesis, then the evaluation check

The synthesis agent writes r1. The base is the design whose ideas the critiques preserve more of; record the choice and the reason. It grafts the surviving ideas from the other design and applies each critique fix or says why not.

- `END-STATE.md`, under about six pages: thesis; users and jobs; form; mechanisms; beyond-the-meta claims with "falsified if"; non-goals; riskiest assumptions with the experiment for each; staged path with exit gates.
- `EVAL-FRAMEWORK.md`: outline in `eval-framework.md`.
- `DISPOSITION.md`: rules in `disposition-and-recheck.md`.

Then a checker who wrote neither document runs the evaluation check on r1 (`eval-framework.md`) and writes `CHECK-eval.md`: numbered defects (`E1`, `E2`, ...) with severity and fix. It gives no verdict; its defects join the round 1 list.

## 6. Blind opinions (non-author families, at most 4)

Same read-only brief to each: read END-STATE and EVAL-FRAMEWORK; give a verdict (build / build with changes / do not build), the top five changes, what is missing, and what you would need if you used or worked inside X. Number every item `O-<family>-n`. No agent sees another's opinion.

Pick the most diverse base models first; skip a lane that serves a base model already asked. A closed lane adds its opinion as an addendum when it reopens. The next revision folds the opinions and `CHECK-eval.md` together.

## 7. Adversarial rechecks

Brief, verdict scale, loop and stop rule: `disposition-and-recheck.md`.

## 8. Think wrong

`think-wrong.md`.

## 9. Owner decision

Send the owner one page: thesis, stages, what it replaces, open residuals and unresolved defects, and the measured cost from `OUT/cost.csv`. Ask one question: adopt or shelve.

- **Adopt:** write into the plan what it replaces, the first stage and its exit gate, and that mapping existing items into the stages is the first task. A design that did not converge is adopted only with its unresolved defects listed in the plan.
- **Shelve:** record why and the trigger that would reopen it.

Record the decision in the decisions record. The run is done only when one of the two is in the plan.
