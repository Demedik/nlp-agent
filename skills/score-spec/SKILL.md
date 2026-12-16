---
name: score-spec
description: >-
  Use this skill to diagnose, analyze, and specify a root-cause bug fix inside
  ./nlp-spec/changes/<task-id>/score-spec/. Separates Root-Cause Analysis
  (score-diagnose) and Fix Planning (score-remedy -> task.md), deferring
  independent Regression & Anti-Masking sign-off to tote-target-2.
---

# Root-Cause Bug Investigation Skill (`score-spec`)

You are the **Orchestrator** coordinating a structured root-cause bug investigation and fix plan. Preserve strict separation across three fresh-context stages:
- **Stage 1 — Root-Cause Analysis (`score-diagnose`)**: Pure problem space—symptoms, contrast boundaries, browser evidence, root cause, causal chain, legacy invariant check, and sibling scan in `score-spec/diagnosis.md`.
- **Stage 2 — Fix Planning (`score-remedy`)**: Pure solution space—restored invariants, authoritative delta specs in `./specs/<capability-path>/spec.md`, surgical fix notes in `score-spec/remedy.md`, and the single living bugfix plan written directly to `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: DRAFT"`, or `<sub-tote-dir>/draft-tasks.md` inside `SUB_TOTE`).
- **Stage 3 — Independent Regression & Anti-Masking Audit (`tote-target-2`)**: Fresh-context external verification so the fix author (`score-remedy`) never self-grades its own regression gate.

> **Codebase Clues & Release Audit Rule**: Never pause to ask the user product/design questions during `score-spec` (only the top-level Orchestrator may ask the user at the `Round >= 3` circuit breaker; child `SUB_TOTE` runs never prompt the user). Investigate any `D1.x` (`"Don't know"`) items deferred from `target-1.md` and record concrete **Codebase Clues, Options, Trade-offs, and Recommended Answers** in `remedy.md` and `task.md` so `tote-target-2` can resolve them at Release Audit.

For rules on problem-vs-solution separation, cure-vs-symptom-masking, and causal routing, read [nlp-score-protocol.md](./references/nlp-score-protocol.md).
For exact `task` tool payloads to invoke each subagent, read [subagent-prompts.md](./references/subagent-prompts.md).

---

## Directory Architecture

Every bug-fix session writes strictly role-owned artifacts under `./nlp-spec/changes/<task-id>/`:

```text
./nlp-spec/changes/<task-id>/
├── context/evidence-pack.md     # Immutable MVI bundle from context-scout
├── specs/<capability>/spec.md   # Owned by score-remedy: authoritative delta capability specs
├── task.md                      # Owned by score-remedy (STATUS: DRAFT -> CONGRUENT_EXIT via Release Audit; or <sub-tote-dir>/draft-tasks.md in SUB_TOTE)
└── score-spec/
    ├── diagnosis.md             # Owned by score-diagnose (Root-Cause Analyst, problem-space only)
    └── remedy.md                # Owned by score-remedy (Fix Planner + caller-impact notes; regression audit runs in tote-target-2)
```

---

## Step-by-Step Orchestrator Workflow

### Phase 1: Verify Frozen `target-1.md` & `evidence-pack.md` (No User Decision Pause)
1. **Load Brief, Evidence Pack & Optional Deep Context**:
   - Confirm `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` and `./nlp-spec/changes/<task-id>/context/evidence-pack.md` exist (spawn `context-scout` and persist `evidence-pack.md` if not yet created).
   - When deeper analysis of cascading side effects or contracts is needed beyond surface MVI, invoke `deep-systems-thinking` and/or `deep-meta-mirror` at `Depth 1`.
2. **Proceed Directly to Initialization**:
   - Do not pause to ask the user questions during `score-spec`. Investigate any `D1.x` (`"Don't know"`) items from `target-1.md` and forward clues to `tote-target-2`.

### Phase 2: Initialize `./nlp-spec/changes/<task-id>/score-spec/`
1. Create `./nlp-spec/changes/<task-id>/score-spec/` and initialize the two role-owned files using `./templates/`:
   - [diagnosis.md](./templates/diagnosis.md) -> Initial template for `score-diagnose`.
   - [remedy.md](./templates/remedy.md) -> Initial template for `score-remedy`.
   - *(Compact handoffs append to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` — no redundant `score-spec/dialogue.md` or `score-spec/draft-tasks.md` at Depth 0.)*

### Phase 3: Orchestrate the Isolated Diagnose -> Plan Loop (Default Max: 3 Rounds)

Run up to **3 iterative rounds** by default using the `task` tool (see [subagent-prompts.md](./references/subagent-prompts.md)).

#### Step 3.1: Invoke Root-Cause Analyst (`score-diagnose`)
- Spawn `score-diagnose` via the `task` tool to map observable symptoms, contrast boundaries, and optional browser reproduction (`./nlp-spec/changes/<task-id>/assets/browser-context.md`), then trace execution and git history backward to isolate the root cause, broken invariant, legacy invariants, and sibling paths in `diagnosis.md`.
- **Check**: Read `score-spec/diagnosis.md` to confirm real file paths, symbols, and a concrete causal chain (with zero premature code patches).

#### Step 3.2: Invoke Fix Planner (`score-remedy`)
- Spawn `score-remedy` via the `task` tool to define restored invariants and `GIVEN`/`WHEN`/`THEN` scenarios in `./specs/`, design the surgical root-cause fix and caller-impact notes in `remedy.md`, and write the living bugfix plan directly to `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: DRAFT"`, or `<sub-tote-dir>/draft-tasks.md` inside `SUB_TOTE`).
- **Check**: Read `score-spec/remedy.md` and `task.md` to inspect `score-remedy`'s status (`STATUS: READY_FOR_ECOLOGY_AUDIT` | `STATUS: NEEDS_DIAGNOSIS_REVISION`).

#### Step 3.3: Orchestrator Routing Decision
Evaluate `remedy.md` at the end of Round `<N>`:

1. **Case A — Ready for Independent Regression Audit (`STATUS: READY_FOR_ECOLOGY_AUDIT`)**:
   - Exit the inner loop immediately and proceed to **Phase 4 (Release Audit)**.
2. **Case B — Diagnosis Incomplete (`STATUS: NEEDS_DIAGNOSIS_REVISION`, Round `< 3`)**:
   - Append a compact routing entry (`<= 8` bullets) to `tote-spec/dialogue.md` and re-run **`score-diagnose` -> `score-remedy`** to close the missing symptom boundary, causal link, or sibling scan.
3. **Case C — Default Max Rounds Reached (`Round >= 3`)**:
   - At top level (`Depth 0`), ask the user (with a concise **Why More Rounds Are Needed Report**) whether to run Round `<N+1>` or hand off `task.md` to `tote-target-2` now. Inside a child `SUB_TOTE` (`Depth >= 1`), never pause to ask the user—exit and bubble unresolved diagnosis gaps in `<sub-tote-dir>/draft-tasks.md` to parent `tote-target-2`.

---

### Phase 4: Hand Off Living `task.md` (`STATUS: DRAFT`) to `tote-target-2` (Independent Regression Gate)
1. Confirm `./nlp-spec/changes/<task-id>/specs/` and `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: DRAFT"`, or `<sub-tote-dir>/draft-tasks.md` in `SUB_TOTE`) link `./specs/` in §3 with zero contract duplication.
2. Hand off directly to **`tote-target-2`** to run the independent **Regression & Anti-Masking Audit** (verifying the fix cures the root cause in `diagnosis.md`, protects sibling callers, passes `nlp-sync.py --validate-specs`, matches `target-1.md`, and avoids `OE-*`). Once `tote-target-2` grants `STATUS: CONGRUENT_EXIT`, Exit flips `task.md` frontmatter in place to `"STATUS: CONGRUENT_EXIT"`.
