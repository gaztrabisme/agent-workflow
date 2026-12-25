# Question defaults and how to fill them without asking

For each question, find the answer yourself first. Ask only when the default is risky or the
evidence conflicts. Each default below is the safer option when nothing else is known.

| # | Question | Where to look first | Safe default |
|---|---|---|---|
| 1 | Frame | The goal text, the project README or charter, recent commits, notes on why the work started | The owner is the user; the goal as stated is the outcome; "doing nothing" is the baseline to beat |
| 2 | Criteria | Existing tests, earlier corrections on similar artifacts, any reference examples he named | One passing and one failing example written by you; taste judged by the owner against the nearest earlier artifact he accepted |
| 3 | Options | Package registries, the repo's own tools, installed skills and MCP servers, a quick web or library search | Use the closest existing tool unless it fails a stated constraint; say which and why |
| 4 | Outcome | The goal text and how the result will be used next | A working tool he can run, with one command, on his main machine |
| 5 | User/actor | Logs, transcripts and workarounds, not only the request | The owner, who knows the subject and wants few questions |
| 6 | Constraints | Machine notes, budget rules, privacy rules in his instructions, the target environment | Runs locally, no secrets in files, no spend, no outward action without approval |
| 7 | Boundary, interfaces and decision rights | His standing rules on what needs approval; the current workflow or system the work joins (docs, the people who run it today) | The new flow mirrors the current one step for step and hands over to the named person who handles it today; the agent decides all reversible technical choices; the owner decides push, publish, deploy, send, delete, spend |
| 8 | Feedback loop | Existing dashboards, logs, the report format | The pass/fail check rerun at each report; a one-line drift note if it regresses |
| 9 | Check | Existing test commands, scripts, walk-throughs | A test or script that a fresh reviewer runs, not the builder |

## Gaps that recur (add one line here when a gap repeats)

- Taste and readability: write the reference and one failing example before building.
- Reader level: state what the reader already knows; check the draft against that, not against the
  builder's level.
- Target environment: confirm where it really runs (machine, policy, network) before choosing tools.
- Reinvention: search for an existing tool before designing a build.
