# Product Discovery & Framing Templates

Use these concise templates during Steps 4 and 5 of the `ai-product-discovery` workflow.

## 1. Product Statement, Anti-Goals, and Budgets

- **Product Statement:** For [target user] who needs to [recurring job], [product] is a [category] that [core value] while strictly upholding [non-negotiable invariant].
- **Anti-Goals (Not Building in v1):**
  - [Out-of-scope capability 1 and why it is deferred]
  - [Out-of-scope capability 2 and why it is deferred]
- **Hard Budgets:**
  - Latency budget: [e.g., <= X seconds per turn, <= Y ms verification overhead]
  - Resource budget: [e.g., fits within X GB RAM / local-only / zero paid APIs]

## 2. Feature Fit Audit

| Proposed Feature | Verdict | Rationale Against Product Statement & Invariants |
| :--- | :--- | :--- |
| [Feature A] | Keep | Directly advances core loop without violating invariants. |
| [Feature B] | Reframe | Useful goal, but simplify to a lightweight primitive for v1. |
| [Feature C] | Cut | High complexity or conflicts with Anti-Goals; defer past v1. |

## 3. Stage Milestone Block (Stage 0 -> PoC -> MVP -> v1.0)

Repeat this block for each stage:

- **Stage:** [Stage 0: Foundation | Stage 1: PoC | Stage 2: MVP | Stage 3: v1.0]
- **Core Hypothesis:** [What must be proven true in this stage?]
- **Scope:** [Minimal build required to test the hypothesis; CLI/Markdown before UI]
- **Fast Feedback Loop:** [How quickly and often the user tests this stage]
- **UX Acceptance Criteria:** [Observable interaction quality and latency check]
- **Business / Behavioral Acceptance Criteria:** [Behavioral North-Star metric, e.g., repeat voluntary usage across N sessions, <= X% manual corrections]
- **Kill / Pivot Gate:** [Exact threshold that triggers a stop, simplification, or stack flip]

## 4. Frozen Golden Eval Set Checklist

Build a small, permanent regression suite (15 to 30 cases) before tuning prompts or swapping models:

- **Core Retrieval / Grounding Cases (5 to 10):** Representative real queries with expected sources or exact outputs.
- **Boundary / Temptation Cases (5 to 10):** Inputs designed to tempt the AI into breaking a non-negotiable invariant (must refuse, defer, or quote verbatim as required).
- **Edge & Failure Cases (5 to 10):** Ambiguous phrasing, missing data, or multi-turn state updates where the system should ask or abstain cleanly.

Run this exact frozen set after every prompt, model, or harness change to catch silent regressions.

## 5. Intent Playback & Blind-Spot Check

Before locking the 3-artifact kickoff pack, play back:

- **Plain-Language Intent:** 3 to 4 sentences summarizing what is being built, why it matters, the non-negotiable invariants, and the locked stack defaults.
- **Hidden Assumptions to Challenge (2 to 3):**
  1. [Assumption 1: e.g., assumed workflow frequency or data quality]
  2. [Assumption 2: e.g., assumed hardware headroom or latency tolerance]
  3. [Assumption 3: e.g., assumed boundary between reusable core and domain logic]
