---
name: design-thinking
description: "Frame an unclear problem or reframe a design gap. Use when the user, need, constraints or success criteria are uncertain. Produce a short design brief and reuse an existing brief when available."
---

# Design thinking: the kickoff gate

## Why this skill exists

Design thinking often starts only after something has been built and used. Then it arrives as a reframe, a correction list or a question about why an existing tool was not used. Rework,
pivots and rebuilds follow. This skill puts a short design conversation first, keeps it to a few
minutes, and turns it into a page the owner confirms.

The steps most often skipped: **problem framing**, **criteria** (what good enough
looks like), **options** (does something already do this), **outcome**, **user/actor**,
**constraints**, **boundary and decision rights**, **feedback loops**, **check**.

Questions come once, at the start, few, each with a recommended default; every goal ends with a
pass/fail check. When unsure, take the safer default, note it in one line, and carry on.

Do not grow this into an operating system. This skill is one gate and one page.

## When it fires

| Trigger | What to run |
|---|---|
| A new goal whose problem or success criteria are unclear | Full gate (or fast path if small) |
| A vague goal: no user named, no way to tell it works, a feature list without a purpose | Full gate |
| An idea mid-build (a paper, a new model, a tool he remembers) | Mid-build protocol |
| A correction that signals a design gap: taste or readability not met, the reader misjudged, a target-environment limit hit, the purpose lost, an existing tool overlooked | Gap repair |
| A long autonomous run (more than a few hours) has ended or is drifting | Five-line restate |
| He offers an analogy (a familiar product, a thought experiment about a user) | Write it into the brief as actor and outcome at once, and confirm |

Do not fire for: a bug fix with a clear failing test, a mechanical change, or a task that already has a
confirmed brief.

## Size the goal first

**Fast path** when all hold: under about a day of work, one user (usually the owner), reversible,
no new external dependency, and the check is obvious. Otherwise run the full gate.

## Fast path (small goals)

Draft the brief yourself from what he said and the repo. Ask nothing unless one of these is unknown
and the default is risky. Send one message:

1. The one-sentence frame: who wants what, and why (default: the owner, as stated).
2. The pass/fail check you will run (default: a test or command you name).
3. One existing tool or simpler shape you checked, and why you are or are not using it.

End with "Proceeding with these defaults unless you change one." Then build.

## Full gate: the question set

First do your homework: read the repo, the goal text, related notes, and search for existing tools.
Fill in a draft answer to every question below. Then send **one** message: ask as questions at most
**three**, the ones whose default is risky or unknown (in this order of priority), and state every other
step as a numbered default, so he can answer "3: no, use B" and leave the rest. Steps 8 and 9 are
always stated as defaults.

Each step carries one line of why, so the owner learns the method as he answers.

1. **Frame.** "In one sentence: what changes for whom when this is done? If we built nothing, what
   would they do instead?"
   Why: a request usually arrives as a solution, and a project can finish on time and still solve the
   wrong problem [book:Software Requirements Essentials], Ch. 2. Ask "give me an example of how this
   would be useful" rather than a chain of whys, which reads as a challenge
   [book:Specification by Example], Ch. 5.
2. **Criteria.** "One example that passes and one that fails. Who judges taste or readability, and
   against what reference?"
   Why: if you cannot write a test case, you do not know enough to build
   [book:Specification by Example], Ch. 7-8. Taste left unwritten comes back as a correction list.
3. **Options.** "Here are three ways this already exists (a library, a product, a simpler shape, or
   doing nothing). I recommend <closest>, because <reason>."
   Why: diverge before you converge, and always include "do nothing / change a process"
   [book:Semantic Software Design], Divergent and convergent thinking. Offer the options before stating
   a preference, so they are not anchored [book:PMBOK Guide 7th ed.], §2.2 (adapted for one owner).
4. **Outcome and deliverable.** "At the end you get <a working tool for X / a report / a decision>,
   and we will know it worked when <actor> does <behaviour>."
   Why: features are output; the change in behaviour is the outcome [book:Lean UX], Ch. 2-3.
5. **User/actor.** "Who uses it daily, what do they already know, and what will they refuse to do?"
   Why: ask what people need to do, not which features they want
   [book:Software Requirements Essentials], Ch. 3, Practice #6. When the owner is the user, look at
   his real logs and workarounds, not only what he recalls [book:Think Like a UX Researcher], Ch. 1.
6. **Constraints.** "Where will it run for real (machine, network, IT policy, budget cap), on what
   data, and which 3-5 qualities matter (speed, cost, privacy, readability)?"
   Why: quality attributes deferred to later are expensive; write each so it can be measured
   [book:Software Requirements Essentials], Ch. 3, Practice #9.
7. **Boundary, interfaces and decision rights.** "It must fit <the existing workflow or system it
   joins: the steps people follow today> and hands over to <a named human or system> at <point>.
   Out of scope: <list>. I will decide <technical choices>; I will bring back only <irreversible or
   outward actions>."
   Why: the boundary is drawn from the question, and what lies just outside it (the workflow it must
   follow, the hand-over to a person) is what surprises you [book:Thinking in Systems], Ch. 4. Setting decision rights up front stops mid-build questions.
8. **Feedback loop** (default, stated in brief). "If this drifts in week two, <signal> shows it and
   <who> acts." Check the success indicator: if an agent maximised it literally, what would it do?
   Why: a wrong indicator makes the system obediently produce the wrong result
   [book:Thinking in Systems], Ch. 5-6; symptomatic fixes crowd out fundamental ones
   [book:The Fifth Discipline], Ch. 6.
9. **Check** (default, stated in brief). The command or walk-through that proves it works on the
   target, run by someone other than the builder.
   Why: every acceptance line must give a yes/no answer without asking the author
   [book:Writing Great Specifications], Ch. 1.

If he does not answer within the turn and nothing is irreversible, proceed on the defaults and say so
in one line. If he answers with an analogy, rewrite questions 1 and 5 from it and confirm in the brief.

Before building, name the **riskiest assumption** (often technical feasibility: "the agent can do X
reliably") and the smallest test of it: a spike or a walking skeleton with its pass result set first
[book:Lean UX], Ch. 5; [book:User Story Mapping], Ch. 2 and 4. After that test, revisit the frame:
the first experiment often changes it [book:SWEBOK], Ch. 15.

**Stop designing** when the frame and outcome are stable, scope and constraints are written, the
riskiest assumption is tested or accepted with a fallback, and the open questions would not change
the chosen option. Everything else goes in the brief as an assumption with a decision date
[book:UX for Lean Startups], Ch. 6; [book:Learning Agile], Ch. 7.

## The output: one-page design brief

Write it with `references/brief-template.md`, one page. Quote his sentence at the top; report first
any part left out or parked. It ends in the pass/fail check, which becomes the first task.
Save it beside the work (for example `wiki/` or the goal file of the project), commit it, and show
him the frame and check lines. That message is his single confirmation point.

## Mid-build protocol: an idea arrives

New ideas mid-build are normal and often good. Do not drop them and do not switch to them on the spot.

1. **Park.** Write it in one line in the brief's "Parked ideas" list, with where it came from.
2. **Assess impact** against the brief, in three lines:
   - Does it change the frame, the outcome or the user? (If yes, it is a reframe, not a feature.)
   - Does it replace part of the current build (a better option), or add to it (scope)?
   - What does it cost now versus after the current check passes?
3. **Decide** with this default rule:
   - Adds scope, frame unchanged: finish the current check first, then take it as the next goal.
   - Better option for an unbuilt part: switch now, record the decision and the rejected option
     [book:Facilitating Software Architecture], Ch. 6.
   - Changes the frame: stop, rerun questions 1, 4 and 9 only, update the brief, and say what built
     work is kept and what is dropped. Do not continue on the old frame.
   Report the decision in one line; ask only if it would discard substantial finished work.

## Gap repair: a correction shows a design gap

When he corrects something after using it, name which step was missing (criteria, actor,
constraints, options, frame), add the missing line to the brief, add a check that would have caught
it, and fix against that check. If the same gap appears twice across goals, add one line to the
question defaults in `references/question-defaults.md` rather than a new method.

## Five-line restate (after a long run)

Before he has to ask where things stand: goal (the frame line), progress against the check, what changed,
the next decision, and any parked idea now worth taking up. Five lines, no more.

## References

- `references/brief-template.md`: the one-page brief.
- `references/question-defaults.md`: recommended defaults for each question and how to find them
  without asking.
- `references/principles.md`: the book principles behind each step, for teaching on request.
