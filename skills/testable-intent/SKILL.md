---
name: testable-intent
description: "Turn agreed requirements and invariants into independent acceptance checks. Use for spec-first tests, verification gates, CI guardrails, planted-defect proofs, blind evals or preventing implementers from grading their own work."
---

# Testable Intent & Verification Harness

Convert prose requirements, invariants, and architecture specs into executable, fail-closed checks that an implementing agent cannot quietly weaken, bypass, or grade itself against.

## When to Use

Trigger this skill when the user wants to:

- Translate a `roadmap.md`, `architecture-spec.md`, or `SPEC.md` into concrete verification gates before writing application code.
- Design an enforcement hierarchy (topology, types, lints, hooks, CI, PBT, formal models, evals) for an AI-assisted codebase.
- Stop agents from reward hacking tests (`xfail`, `skip`, weakened assertions), writing circular tests against buggy code, or drifting across sessions.
- Build a frozen golden eval set, binary rubric, or blind evaluation harness for an agent or skill.

Skip this skill for one-line typo fixes, pure brainstorming, or when the user has not yet defined core invariants (clarify the missing requirement with the owner before defining its checks).

## Core Principle: Push Every Check Down the Deterministic Ladder

Treat prose (`AGENTS.md`, skills, review comments) as the weakest layer. Move every recurring requirement or mistake to the lowest-cost deterministic layer that reliably refuses violation:

1. **Codebase shape & topology:** Feature-folder colocation, strict types, illegal states made unrepresentable, one-way import boundaries.
2. **Static analysis & fail-closed hooks:** Custom lint rules with instructive error messages naming the exact right API, forbidden-API bans, and guard hooks that exit `2` on error or violation (never exit `1`, which fails open in several harnesses).
3. **Testing:** Spec-first behavioral contract tests at public seams, real-service integration tests, property-based testing (PBT) on pure/invariant cores, and diff-only mutation testing once coverage looks high.
4. **Formal methods (selective only):** `TLA+`/`P` for concurrency or distributed state machines, `Z3`/`Dafny`/`Lean` only for compact, decidable high-stakes cores (authz, billing, crypto). Never apply to UI or CRUD.
5. **Runtime checks:** Assertions, invariants, record/replay, tracing, and local CLI verification drivers asserting clean observable end-states.
6. **Feedback loop:** Hermetic CI gates, non-waivable checks, and planted-defect proof scripts.
7. **Agent judgment (needs evals):** Compact `AGENTS.md` pointer maps (~12 to 100 lines) and focused skills (<5k tokens) backed by blind evaluations.

## Steps

### 1. Build the Enforcement Ladder (`gates/enforcement-map.yaml`)

Map every non-negotiable invariant, architecture boundary, and Kill/Pivot Gate from the upstream spec to the **cheapest rung that refuses violation**.

- Distinguish **asking** (chat, rules, skills) from **refusing** (types, lint, fail-closed hook, required CI check, sandbox).
- Mark every high-cost invariant with `fail_closed: true` and `author_waivable: false`.
- Keep the rule-to-enforcer mapping explicit; delete prose rules once a deterministic check makes the mistake impossible.

### 2. Write Spec-First Behavioral Contracts (`tests/contracts/`)

Draft executable tests from the **specification alone**, before implementation code exists, to eliminate circular validation.

- Observe only pre-agreed public seams; ban mocking internal modules (reserve mocks for external APIs, clocks, randomness, or unavailable third-party services).
- Use vertical tracer bullets (one test at one seam, minimal implementation, repeat) instead of horizontal slicing (writing all tests against imagined shapes upfront).
- Express mathematical, parser, serialization, and state-transition invariants as property-based tests (`Hypothesis`, `fast-check`, `proptest`) with pinned CI seeds.
- Require explicit CI protection against test gaming: run with `--runxfail` (or equivalent), fail new `skip` or `xfail` markers, and fail when a required check did not run.

### 3. Ship Planted-Defect Proof Scripts (`scripts/proofs/`)

Do not count a new lint rule, hook, or CI gate as shipped until a proof script demonstrates it actually fires.

- Before the build, a fresh reader finds a wrong result that passes; close it.
- Apply a planted or historical violating fixture and assert the **exact expected failure message**, not a crash.
- Revert or apply the fix and assert exit `0`.
- For guard hooks, include multi-line, empty and odd-path inputs.
- Promote any recurring mistake class that happens twice using the escalation order: **Architecture -> Types -> Instructive Lint -> Behavior Test -> Prose last**.

### 4. Freeze the Golden Eval Set & Binary Rubrics (`evals/golden/` + `evals/rubrics/`)

Use evals strictly for probabilistic or subjective behaviors that deterministic checks cannot capture.

- Build 15 to 30 permanent cases split evenly across: **core loop** (happy path), **boundary / temptation traps** (inputs baiting invariant violations), and **near-miss / abstention** (ambiguous or out-of-scope prompts).
- Run deterministic assertions first; grade subjective qualities with atomic binary `PASS` / `FAIL` rubrics (with an explicit `Unknown` escape hatch) rather than 1 to 5 star scales.
- **Prevent eval-awareness and judge bias:** Remove trigger words (`eval`, `test`, `judge`, `rubric`, `benchmark`, `compare`) from workspace paths and prompts candidates can see. Use clean isolated directories, hold out sensitive scenarios outside the coding agent's workspace when possible, and grade with a blinded cross-model judge (swapping A/B order for pairwise comparisons).
- **Prune dead prose:** Run paired `without` vs. `with` ablations (`k >= 3` trials; more for close calls) and delete rules or skill sections that fail to produce measurable lift.

### 5. Match Rigor to Lifecycle Stage

Apply the lightest tier that protects the current stage so verification does not stall iteration (see `references/templates.md` for full schemas):

- **Stage 0 / PoC:** Strict types, formatter/lint, fail-closed hooks, ~15-line `AGENTS.md` pointer file, and 15 to 20 frozen golden scenarios (half temptation traps) run from CLI.
- **MVP:** Add spec-first contract tests, real-DB integration tests, PBT on pure/invariant cores, and planted-defect proof scripts on every new gate. Add diff-only mutation testing if coverage exceeds 85% while regressions still slip through.
- **v1.0 / Scale:** Separate author and verifier roles, move holdout scenarios outside the coding agent's workspace, replay recent merged PRs in the golden suite, and reserve `TLA+`/`Z3` strictly for concurrency, authz, or financial/ledger state machines.

## Gotchas

- **Circular validation:** Tests written while reading buggy code routinely pass on the bug. Always generate contract tests from the spec before exposing implementation code.
- **Fail-open hooks:** A crashing guard hook that exits `1` silently allows execution in several agent harnesses. Trap errors explicitly and exit `2` with fail-closed configuration.
- **Mutation score illusion:** High mutation scores prove tests are strict, not that they encode the right product intent. Pair mutation testing with spec-first contracts and human-reviewed invariants.
- **Compliance over outcome:** Never approve a skill or workflow change purely because the agent followed steps in a trace; verify it improves actual task pass rate without excessive latency or token cost.
- **Reference templates:** Read `references/templates.md` when drafting `enforcement-map.yaml`, `proof-<check>.sh`, behavioral contract cases, or binary judge rubrics.
