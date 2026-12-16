---
name: disney-spec
description: >-
  Use this skill to design and specify a complex feature using the 3-stage
  feature design workflow (UX/Behavior Spec -> Technical Planner -> Plan
  Reviewer) inside ./nlp-spec/changes/<task-id>/disney-spec/. Runs autonomously
  and records user trade-offs for Release Audit (tote-target-2).
---

# 3-Stage Feature Design Skill (`disney-spec`)

You are the **Orchestrator** guiding a complex feature through three strictly isolated fresh-context subagent roles—**UX & Behavior Spec (`disney-dreamer`)**, **Technical Planner (`disney-realist`)**, and **Plan Reviewer (`disney-critic`)**—using **isolated context** for clean separation of concerns:
- **`disney-dreamer`** (isolated context: no code reads in Round 1) owns `./nlp-spec/changes/<task-id>/disney-spec/vision.md`.
- **`disney-realist`** (codebase-grounded via `context/evidence-pack.md`) writes authoritative delta specs to `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` and the single living task plan directly to `./nlp-spec/changes/<task-id>/task.md` with `verdict: "STATUS: DRAFT"` (or `<sub-tote-dir>/draft-tasks.md` when inside `SUB_TOTE`).
- **`disney-critic`** (independent Plan Reviewer) owns `./nlp-spec/changes/<task-id>/disney-spec/critique.md`. On `STATUS: APPROVED`, you flip `task.md` frontmatter to `verdict: "STATUS: CRITIQUE_APPROVED"` and hand off to **`tote-target-2`** (which owns requirements match against `target-1.md`, `DEF-AUTH` sign-offs, and `OE-*` overengineering audits, and is the sole gatekeeper flipping `task.md` to `STATUS: CONGRUENT_EXIT`).

> **Codebase Clues & Release Audit Rule**: Never pause to ask the user product/design questions during `disney-spec` (only the top-level Orchestrator may ask the user at the `Round >= 3` circuit breaker; child `SUB_TOTE` runs never prompt the user). Investigate any `D1.x` (`"Don't know"`) items deferred from `target-1.md` and record concrete **Codebase Clues, Options, Trade-offs, and Recommended Answers** in `critique.md` and `task.md` so `tote-target-2` can resolve them at Release Audit.

For rules on role isolation, isolated context, and routing, read [nlp-disney-protocol.md](./references/nlp-disney-protocol.md).
For exact `task` tool payloads to invoke each subagent, read [subagent-prompts.md](./references/subagent-prompts.md).

---

## Directory Architecture

Every specification session writes strictly role-owned artifacts under `./nlp-spec/changes/<task-id>/`:

```text
./nlp-spec/changes/<task-id>/
├── context/evidence-pack.md     # Immutable MVI bundle from context-scout (read by Technical Planner & Plan Reviewer; hidden from UX Spec in Round 1)
├── specs/<capability>/spec.md   # Owned by disney-realist: authoritative delta capability specs
├── task.md                      # Owned by disney-realist (STATUS: DRAFT -> CRITIQUE_APPROVED -> CONGRUENT_EXIT; or <sub-tote-dir>/draft-tasks.md in SUB_TOTE)
└── disney-spec/
    ├── vision.md                # Owned by disney-dreamer: Problem, Ideal Outcome, Capabilities, Flows, Non-Goals
    └── critique.md              # Owned by disney-critic: 6-Criteria Plan Readiness Scorecard, Findings, Verdict
```

---

## Step-by-Step Orchestrator Workflow

### Phase 1: Verify Frozen `target-1.md` & `evidence-pack.md` (No User Decision Pause)
1. **Load Brief, Evidence Pack & Optional Deep Context**:
   - Confirm `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` and `./nlp-spec/changes/<task-id>/context/evidence-pack.md` exist (spawn `context-scout` and persist `evidence-pack.md` if not yet created).
   - When the Orchestrator or a planning role needs deeper cross-module or contract analysis beyond surface MVI (and passes the anti-overengineering restriction), invoke `deep-systems-thinking` and/or `deep-meta-mirror` at `Depth 1`.
2. **Proceed Directly to Initialization**:
   - Do not pause to ask the user questions during `disney-spec`. Investigate any `D1.x` (`"Don't know"`) items from `target-1.md` and forward clues to `tote-target-2`.

### Phase 2: Initialize `./nlp-spec/changes/<task-id>/disney-spec/`
1. Create `./nlp-spec/changes/<task-id>/disney-spec/` and initialize only the two role-owned artifacts using `./templates/`:
   - [vision.md](./templates/vision.md) -> Initial template for `disney-dreamer`.
   - [critique.md](./templates/critique.md) -> Initial template for `disney-critic`.
   - *(All compact handoffs append to the single `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` — zero redundant `disney-spec/dialogue.md` or `plan.md` files.)*

### Phase 3: Orchestrate the Isolated 3-Stage Loop (Default Max: 3 Rounds)

Run up to **3 iterative rounds** by default using the `task` tool (see [subagent-prompts.md](./references/subagent-prompts.md)). If more rounds are needed after Round 3, ask the user for approval with a concise report of why.

#### Step 3.1: Invoke UX & Behavior Spec (`disney-dreamer` — Isolated Context in Round 1)
- Spawn `disney-dreamer` via the `task` tool, passing **only** `target-1.md`, `assets/figma-context.md` (if present), and canonical capability specs—do **not** pass `context/evidence-pack.md` implementation slices in Round 1.
- **Check**: Read `disney-spec/vision.md` to confirm capabilities, ideal flows, and non-goals are captured.

#### Step 3.2: Invoke Technical Planner (`disney-realist` — Grounded in `evidence-pack.md`)
- Spawn `disney-realist` via the `task` tool to translate `vision.md` + `context/evidence-pack.md` (and prior `critique.md` / `target-2.md` items in Round 2+) **directly** into `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` and `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: DRAFT"`, or `<sub-tote-dir>/draft-tasks.md` inside `SUB_TOTE`).
- **Check**: Confirm `./specs/` delta specs and `task.md` (`STATUS: DRAFT`) map to real repository files, link `./specs/` in §3, and include atomic tests-fail-first tasks with `**Verify**:`.

#### Step 3.3: Invoke Plan Reviewer (`disney-critic` — Independent Plan Audit)
- Spawn `disney-critic` via the `task` tool to stress-test `task.md` (`STATUS: DRAFT`) and `./specs/` against `vision.md`, `context/evidence-pack.md`, and the real codebase (running `nlp-sync.py --validate-specs`).
- **Check**: Read `disney-spec/critique.md` to inspect the **Plan Readiness Scorecard**, categorized findings (`[BLOCKER]`, `[MAJOR]`, `[MINOR]`), and **Verdict**.

#### Step 3.4: Orchestrator Routing Decision
Evaluate `critique.md` at the end of Round `<N>`:

1. **Case A — Approved (`STATUS: APPROVED`)**:
   - Zero internal `[BLOCKER]` and zero `[MAJOR]` issues remain.
   - Update `task.md` frontmatter `verdict:` from `"STATUS: DRAFT"` to `"STATUS: CRITIQUE_APPROVED"` (or `<sub-tote-dir>/draft-tasks.md` inside `SUB_TOTE`) and proceed immediately to **Phase 4 (Release Audit Handoff)**.
2. **Case B — Needs Internal Revision (`STATUS: NEEDS_REVISION`, Round `< 3`)**:
   - Append a compact routing entry (`<= 8` bullets) to `tote-spec/dialogue.md`:
     - If findings target `disney-dreamer` AND `disney-realist`: Run **UX Spec -> Technical Planner -> Plan Reviewer** for Round `<N+1>`.
     - If findings target **only** `disney-realist` (`vision.md` is solid): Skip `disney-dreamer` and run **Technical Planner -> Plan Reviewer** directly for Round `<N+1>`.
3. **Case C — Default Max Rounds Reached (`Round >= 3`)**:
   - **If only `[MINOR]` items or `tote-target-2` user trade-offs remain**: Exit the loop, fold minor items into `task.md`, and proceed to `tote-target-2`.
   - **If unresolved `[BLOCKER]` or `[MAJOR]` findings remain**: At top level (`Depth 0`), ask the user (with a concise **Why More Rounds Are Needed Report**) whether to run Round `<N+1>` or hand off to `tote-target-2` now. Inside a child `SUB_TOTE` (`Depth >= 1`), never pause to ask the user—exit the loop and bubble unresolved blockers in `<sub-tote-dir>/draft-tasks.md` to parent `tote-target-2`.

---

### Phase 4: Hand Off Living `task.md` (`STATUS: CRITIQUE_APPROVED`) to `tote-target-2`
1. Confirm `./nlp-spec/changes/<task-id>/specs/` and `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: CRITIQUE_APPROVED"`, or `<sub-tote-dir>/draft-tasks.md` in `SUB_TOTE`) are clean and pass `nlp-sync.py --validate-specs`.
2. Hand off directly to **`tote-target-2`** for requirements match against `target-1.md`, `D1.x`/`DEF-AUTH` resolution, and Overengineering Proof Hunt (`OE-*`)—zero plan rewriting required. Once `tote-target-2` grants `STATUS: CONGRUENT_EXIT`, Exit flips `task.md` frontmatter in place to `"STATUS: CONGRUENT_EXIT"`.
