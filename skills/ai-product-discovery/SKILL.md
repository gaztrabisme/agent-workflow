---
name: ai-product-discovery
description: "Scope an AI product, agent or developer tool and choose its architecture. Use for feature triage, PoC and MVP milestones, stack tradeoffs, a roadmap or an architecture spec. Carry forward the agreed problem and target outcome."
---

# AI Product Discovery & Architecture Framing

Turn a rough AI product or agent idea into a grounded, fail-fast roadmap, architecture spec, and visual system diagram without jumping prematurely into code or over-engineered enterprise stacks.

## When to Use

Trigger this skill when the user wants to:

- Scope a new AI product, agent, copilot, or local-first tool from a rough idea.
- Evaluate competing frameworks, models, or storage engines under real hardware or operational constraints.
- Distill an enterprise reference repo or architecture into lightweight primitives for a small or solo build.
- Frame a PoC, MVP, and v1.0 roadmap with explicit kill/pivot gates, evaluation sets, and synced kickoff docs.

Skip this skill when the user already has a locked spec and only wants direct code implementation, bug fixes, or a quick single-tool lookup.

## Steps

### 1. Boundary-First Discovery

Reuse the existing brief, decisions and constraints. Ask once about unresolved questions that would materially change scope or architecture. Check these areas.

- **Non-negotiable invariants:** What must the AI or system never do (e.g., never fabricate citations, never mutate state silently, never cross a domain boundary)?
- **Existing assets and constraints:** What repos, hardware limits, latency budgets, privacy rules, or local-only constraints already exist?
- **Strategic side-effects:** Could part of this build serve as a reusable engine, library, or foundation for future projects?
- **Primary user loop:** What is the single recurring job the user will perform daily or weekly?

If those decisions are already settled, proceed directly to stack triage. Otherwise wait for any essential answers before locking scope or architecture.

### 2. Practitioner-Grade Stack Triage

Evaluate candidate frameworks, models, and storage layers on real-world failure modes rather than marketing claims.

- Check active limitations: memory footprint on target hardware, cache-invalidation traps, licensing ceilings, maintenance velocity, and integration friction.
- Commit to **one opinionated default** per layer instead of presenting an indecisive menu.
- Attach an explicit **revisit or flip trigger** to each default so the team knows exactly what concrete signal justifies switching later.

### 3. Enterprise-to-Primitive Distillation

When the user brings an enterprise reference repo, whitepaper, or cloud architecture, run a **Transplant vs. Cut** audit before adopting anything.

- Extract only the 3 to 5 lightweight primitives that deliver the core value (such as a schema pattern, verification hook, or consolidation loop).
- Explicitly reject multi-container orchestration, distributed queues, or cloud-scale abstractions that add operational drag without moving the core user hypothesis.

### 4. Fail-Fast Product Framing

Before designing deliverables, lock the product boundaries and de-risk the build with four guardrails (use the formats in `references/templates.md`):

- **Product Statement, Anti-Goals, and Budgets:** Write a single-sentence Product Statement, an explicit "Not building in v1" Anti-Goals list, and hard latency or resource budgets (e.g., max verification overhead per turn).
- **Feature Fit Audit:** Classify every proposed feature as `Keep`, `Reframe`, or `Cut` against the Product Statement and invariants.
- **Stage 0 -> PoC -> MVP -> v1.0 Sequencing:** Sequence work from foundation (`Stage 0`) through `PoC`, `MVP`, and `v1.0`. Every stage must define its **Core Hypothesis**, **Fast Feedback Loop**, **UX Acceptance Criteria**, **Business or Behavioral Acceptance Criteria** (including a behavioral North-Star metric such as repeat voluntary usage or human correction rate, not only technical benchmarks), and a **Kill / Pivot Gate**.
- **Early De-Risking Hooks:** Include a **Frozen Golden Eval Set** (a small permanent regression suite covering core retrieval, grounding, and boundary/temptation cases) early in the roadmap, and require **Pre-UI Value Testing (Wizard-of-Oz)** in CLI or Markdown to validate interaction rhythm before investing in frontend or web UI work.

### 5. Intent Playback and Synced Kickoff Pack

Pause to play back the user's intent in plain language before generating final docs.

- Summarize the locked Product Statement, core invariants, and stack defaults in 1 short paragraph.
- Surface 2 to 3 hidden assumptions or blind spots for the user to challenge.
- Once confirmed (or when the user asks to proceed directly), produce a minimal, mutually consistent **3-artifact kickoff pack**:
  1. `roadmap.md`: Product Statement, Anti-Goals, Feature Fit Audit, Stage 0 to v1.0 milestones with Kill/Pivot Gates, and Golden Eval Set plan.
  2. `architecture-spec.md`: Invariants, locked stack defaults with flip triggers, data and memory flow, latency/resource budgets, and verification gates.
  3. `architecture.svg`: Clean visual diagram matching the exact component names and boundaries in the spec.

## Gotchas

- **Premature architecture:** Drafting a full spec on Turn 1 before surfacing invariants and constraints locks in the wrong problem. Use established invariants from the brief and fill only material gaps.
- **Vanity metrics:** Technical metrics alone (e.g., retrieval recall or latency) hide whether the user actually trusts and reuses the tool. Pair technical checks with behavioral metrics like repeat voluntary sessions and low correction rates.
- **UI-first traps:** Building a rich web interface before proving the core prompt, retrieval, or workflow loop wastes cycles. Validate the loop in CLI or plain Markdown first.
- **Spec drift across artifacts:** If the user revises a component, rename or update `roadmap.md`, `architecture-spec.md`, and `architecture.svg` together so no stale names or contradictions remain.
- **Reference templates:** Read `references/templates.md` when drafting the Feature Fit Audit, Stage Milestone blocks, Golden Eval Set checklist, or Intent Playback so every artifact stays structured and concise.
