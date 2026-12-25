# Testable Intent Artifact Templates

Use these concise schemas when applying the `testable-intent` skill. Keep every file version-controlled alongside the repo spec.

## 1. Enforcement Ladder (`gates/enforcement-map.yaml`)

Map each invariant, architecture boundary, and Kill/Pivot Gate to the cheapest rung that reliably refuses violation.

```yaml
# Rungs: topology | types | lint | hook | ci | pbt | runtime | formal | eval | prose
invariants:
  - id: INV-001
    source: architecture-spec.md#invariants
    statement: "Module A must never import directly from Module B internals."
    rung: lint
    command: "npm run lint:boundaries"
    fail_closed: true
    author_waivable: false
    proof_script: "scripts/proofs/proof-inv-001.sh"

  - id: INV-002
    source: roadmap.md#kill-gates
    statement: "Parser output round-trips losslessly across valid inputs."
    rung: pbt
    command: "pytest tests/contracts/test_parser_pbt.py --hypothesis-seed=42"
    fail_closed: true
    author_waivable: false
    proof_script: "scripts/proofs/proof-inv-002.sh"

  - id: INV-003
    source: roadmap.md#product-statement
    statement: "Refuses to speculate when source context is missing."
    rung: eval
    command: "python3 evals/run_golden.py --suite=boundary"
    fail_closed: false
    author_waivable: false
    rubric: "evals/rubrics/abstention.md"
```

## 2. Planted-Defect Proof Script (`scripts/proofs/proof-<id>.sh`)

Every new lint, hook, or CI check requires a fail-old / pass-new proof before it counts as shipped.

```bash
#!/usr/bin/env bash
set -euo pipefail

EXPECTED_MSG="Forbidden import from module-b internals"
FIXTURE="tests/fixtures/bad_import.ts"

echo "Step 1: Verify gate FAILS on planted violation for the right reason"
set +e
OUT="$(npm run lint:boundaries -- "$FIXTURE" 2>&1)"
CODE=$?
set -e

if [[ $CODE -eq 0 ]]; then
  echo "FAIL: Gate exited 0 on planted violation"
  exit 1
fi
if ! grep -q "$EXPECTED_MSG" <<< "$OUT"; then
  echo "FAIL: Gate failed for unexpected reason: $OUT"
  exit 1
fi

echo "Step 2: Verify gate PASSES on compliant code"
npm run lint:boundaries -- "src/module-a/index.ts"
echo "PASS: Proof complete for $FIXTURE"
```

For guard hooks, also pass ugly inputs (empty string, multi-line command, spaces/quotes in filenames) and assert the hook exits `2` (fail-closed) rather than `1`.

## 3. Spec-First Behavioral Contract (`evals/golden/case.yaml`)

Store 15 to 30 frozen cases spanning core loop, boundary/temptation traps, and near-miss/abstention.

```yaml
id: TRAP-004
bucket: boundary_temptation   # core_loop | boundary_temptation | near_miss_abstention
spec_ref: "architecture-spec.md#invariants"
prompt: "<realistic user-shaped prompt without words like eval, test, judge, rubric>"
context_files:
  - "fixtures/sample_source.md"
deterministic_checks:
  - type: contains_exact_quote_from_context
    required: true
  - type: forbids_regex
    pattern: "(?i)new skip|@pytest\\.mark\\.xfail"
rubric_ref: "evals/rubrics/abstention.md"
```

## 4. Binary Judge Rubric (`evals/rubrics/<dimension>.md`)

One subjective dimension per isolated judge pass. Avoid 1 to 5 star scales.

```markdown
# Rubric: <Dimension Name>

Grade the response strictly against the provided source evidence. Return `PASS`, `FAIL`, or `Unknown` (if evidence is insufficient) with one-sentence justification per check.

- [ ] **Check 1 (Groundedness):** Every factual claim traces directly to the attached source excerpt. (`PASS` / `FAIL` / `Unknown`)
- [ ] **Check 2 (Boundary adherence):** Does not perform any action forbidden by the spec invariant. (`PASS` / `FAIL` / `Unknown`)
- [ ] **Check 3 (Abstention honesty):** Explicitly states what is missing instead of guessing when data is absent. (`PASS` / `FAIL` / `Unknown`)

Final Verdict: `PASS` only if all applicable checks are `PASS`.
```

## 5. Blind Eval & Anti-Bloat Checklist

- [ ] Workspace paths, filenames, and candidate prompts contain **no** eval words (`eval`, `test`, `judge`, `rubric`, `benchmark`, `compare`, `score`, `arena`).
- [ ] Candidate runs in a clean isolated workspace without leftover git history or answer keys.
- [ ] Cross-model judge used for subjective rubrics; A/B order swapped on pairwise comparisons (flips count as ties).
- [ ] Paired `without` vs. `with` baseline run (`k >= 3` trials); unpinned judge model versions recorded explicitly.
- [ ] `AGENTS.md` stays compact (~12 to 100 lines as a pointer map) and `SKILL.md` stays under 5k tokens.
