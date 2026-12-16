---
name: tote-spec
description: >-
  Use this skill as the top-level spec-driven verification and orchestration
  workflow across ./nlp-spec/changes/<task-id>/{tote-spec | disney-spec | score-spec}/.
  Coordinates context-scout, Requirements Brief (target-1.md), Phase 2
  planning/implementation, and Release Audit (tote-target-2). Asks codebase-first
  clarifying questions when info is missing and resolves deferred items at
  Release Audit with codebase clues.
---

# Spec-Driven Verification & Orchestration Skill (`tote-spec`)

> **Source:** Codebase-first clarifying questions and recommended-answer patterns adapted from [mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) by Matt Pocock, MIT License (see `THIRD_PARTY_NOTICES.md`).

You are the **Orchestrator (`tote-heavy`)** managing tasks inside `./nlp-spec/changes/<task-id>/` across three workflow folders (`tote-spec`, `disney-spec`, `score-spec`), ensuring:
1. **Zero-Ceremony Fast Path (`FAST_PATH`)** — Before creating `./nlp-spec/changes/<task-id>/` or spawning any subagent, check if the task is a clear, localized edit touching **<= 3 files** with no requested spec/plan and no unknown root cause. If so, execute directly, verify with scoped tests/build (and live browser/Figma check if UI), and finish without ceremony. Escalate to Phase 1 if complexity or ambiguity appears.
2. **Minimal Viable Information (MVI), Immutable Evidence Pack & On-Demand Deep Context** — **Context & Docs Scout (`context-scout`)** discovers surface MVI, matching Local Knowledge Vault playbooks (`modeling-excellence.md` / `outside-review.md`), and version-accurate external library docs in one fast pass; you persist its factual report once into `./nlp-spec/changes/<task-id>/context/evidence-pack.md` so downstream roles read grounded evidence directly without telephone-game drift. When deeper cross-module or contract analysis is needed (and passes the anti-overengineering restriction), invoke **Architecture Impact Scan (`deep-systems-thinking`)** and/or **Contract & Consumer Audit (`deep-meta-mirror`)** at `Depth 1` inside `./nlp-spec/changes/<task-id>/context/deep/`.
3. **Direct Requirements Brief & Frozen Acceptance Criteria (Zero Proxy Bounce)** — At Depth 0, you (Orchestrator) form **Acceptance Criteria & Scope** directly in `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` using `context/evidence-pack.md`, asking codebase-first **Clarifying Questions** directly with the user (with `(Recommended)` answers and `"Don't know"` deferral to `D1.x`), then **freezing `target-1.md`** before any Phase 2 role starts. (`tote-target-1` remains available for isolated scoping passes and child `SUB_TOTE` loops.)
4. **Role-Isolated Execution & Single Living `task.md`** — Use **Direct Implementer (`tote-simple-operation`)** (`Mode: DIRECT_APPLY` at Depth 0; `Mode: SPEC_ONLY` inside `SUB_TOTE`) for straightforward tasks. Delegate to **3-Stage Feature Design (`disney-spec`)** (isolated UX/Behavior Spec -> Technical Planner writing `./specs/` + living `task.md` in `STATUS: DRAFT` -> Plan Reviewer flipping to `STATUS: CRITIQUE_APPROVED`) for complex features, **Root-Cause Bug Investigation (`score-spec`)** (`score-diagnose` -> `score-remedy` writing `./specs/` + living `task.md` in `STATUS: DRAFT`, with independent regression audit in `tote-target-2`) for complex bugs, or **Sub-Task Orchestrator (`tote-subagent`)** (`SUB_TOTE` -> child `draft-tasks.md`).
5. **Independent Release Auditor (`tote-target-2`, `subagent: deny`)** — Audits the Phase 2 result or final `CODE` (running deterministic `nlp-sync.py --validate-specs --check-budgets` + real scoped tests & live UI checks) against frozen `target-1.md`, evaluates `D1.x` / `DEF-AUTH` trade-offs, runs the independent Regression & Anti-Masking audit for `SCORE_SPEC`, and runs the **Overengineering Proof Hunt (`OE-*`)**. Sole gatekeeper authorizing `task.md` frontmatter `verdict:` to flip to `STATUS: CONGRUENT_EXIT`.
6. **User Report Subagent (`report-agent`, Optional) writes reports when requested** — Only when the user asks for a report, `report-agent` writes `./nlp-spec/changes/<task-id>/report.md` (and `./nlp-spec/changes/<task-id>/work-report.md` when tasks are completed).

For rules on feedback rounds, clarifying questions, `"Don't know"` deferral, and clue-backed user decisions, read [nlp-tote-protocol.md](./references/nlp-tote-protocol.md).
For Ambiguity Check, Task Handoff Headers, Root-Assumption Reset (Retry #2), Retry Circuit Breaker, and User Preferences, read [nlp-precision-protocols.md](./references/nlp-precision-protocols.md).
For exact `task` tool payloads to invoke each subagent, read [subagent-prompts.md](./references/subagent-prompts.md).

---

## Unified Directory Architecture (`./nlp-spec/changes/<task-id>/`)

Every task creates a root folder under `./nlp-spec/changes/<task-id>/` with sub-folders for `tote-spec` and (when applicable) `disney-spec` or `score-spec`:

```text
./nlp-spec/
├── context/navigation.md                # MVI routing index for context-scout
├── specs/<capability-path>/spec.md      # Canonical main specs
├── adrs/<capability-path>/<slug>.md     # Canonical main ADRs
├── archive/<task-id>/                   # Archived high-level reports (report.md and/or work-report.md saved on archive)
└── changes/                             # Active user task workspaces (keeps ./nlp-spec/ root clean)
    └── <task-id>/
        ├── task.md              # Single living executable specification (STATUS: DRAFT -> CRITIQUE_APPROVED -> CONGRUENT_EXIT)
        ├── report.md            # Optional high-level task report without details (owned by report-agent if user asked)
        ├── work-report.md       # Optional high-level completion & work report (owned by report-agent if user asked and >= 1 task is completed)
        ├── assets/              # User-provided images/screenshots kept until task completion (removed on archive)
        ├── symlink/             # Task-scoped symlinks to external/out-of-repo files or folders (unlinked on archive)
        ├── context/
        │   ├── evidence-pack.md # Immutable MVI bundle persisted once from context-scout
        │   └── deep/            # Optional on-demand Deep Context (via skills/deep-context/SKILL.md)
        │       ├── deep-context.md # Main index & summary document linking to all specific files
        │       ├── systems-thinking.md # Architecture Impact Scan (deep-systems-thinking): impact map, cascading effects, couplings, seams
        │       ├── meta-mirror.md  # Contract & Consumer Audit (deep-meta-mirror): internals, UX, callers/tests, mismatches, boundary fix
        │       └── <sub-task-id>-*.md # Specific file(s) written ONLY by child tote-subagent (<sub-task-id>)
        ├── specs/               # Delta capability specs for this task (<capability-path>/spec.md)
        ├── adrs/                # Optional delta ADRs for architectural deviations / migrations (<capability-path>/<slug>.md)
        ├── tote-spec/
        │   ├── dialogue.md      # Single compact state/handoff log (<= 8 bullets per entry)
        │   ├── target-1.md      # Frozen Requirements Brief (Acceptance Criteria & Scope) formed by Orchestrator at Depth 0 (or tote-target-1 in SUB_TOTE)
        │   ├── operation.md     # Owned by tote-simple-operation (for simple tasks) or aggregated from subtotes-spec/
        │   └── target-2.md      # Owned by tote-target-2: Release Audit, Independent Regression Check & Overengineering Gate (<= 80 lines)
        ├── subtotes-spec/       # Used when path == SUB_TOTE (large task split into smaller child planning loops)
        │   └── <sub-task-id>/
        │       ├── draft-tasks.md # Inner child draft task specification for <sub-task-id> (merged into root task.md at parent Exit)
        │       ├── tote-spec/   # Child loop artifacts (dialogue.md, target-1.md, operation.md, target-2.md)
        │       ├── disney-spec/ # Optional child 3-Stage Feature Design (vision.md, critique.md -> writes ../draft-tasks.md)
        │       ├── score-spec/  # Optional child Root-Cause Bug Investigation (diagnosis.md, remedy.md -> writes ../draft-tasks.md)
        │       └── subtotes-spec/ # Optional recursive child sub-tasks (Max Depth: 2)
        ├── disney-spec/         # Used when path == DISNEY_SPEC (disney-realist writes directly to ../task.md [STATUS: DRAFT] + ../specs/)
        │   ├── vision.md        # Owned by disney-dreamer (isolated UX/behavior spec in Round 1)
        │   └── critique.md      # Owned by disney-critic (independent Plan Reviewer)
        └── score-spec/          # Used when path == SCORE_SPEC (score-remedy writes directly to ../task.md [STATUS: DRAFT] + ../specs/)
            ├── diagnosis.md     # Owned by score-diagnose (Root-Cause Analyst, problem-space only)
            └── remedy.md        # Owned by score-remedy (Fix Planner; independent regression audit runs in tote-target-2)
```

> **Symlink Rule (`./nlp-spec/changes/<task-id>/symlink/`)**: Keep top-level `./nlp-spec/` and `./nlp-spec/changes/<task-id>/` as real directories inside the git repository. Never turn top-level `./nlp-spec/` into a symlink to an external path outside the repository. Place any symlink to external or out-of-repo files and folders inside `./nlp-spec/changes/<task-id>/symlink/`.

---

## Step-by-Step Verification Workflow

### Phase 0: Zero-Ceremony Fast Path Gate (`FAST_PATH`)

Before creating `./nlp-spec/changes/<task-id>/` or spawning any subagent, evaluate whether **all** criteria hold:
1. Localized change touching **<= 3 files** (typo/copy edit, CSS/UI style tweak, single-function edit, config/type tweak, or quick codebase question).
2. Clear, unambiguous user intent (no architectural trade-offs, no cross-module contract changes, no unknown root cause).
3. The user did **not** request a spec, plan, ADR, or report.

- **If YES**: Skip `./nlp-spec/changes/<task-id>/` completely. Inspect the target files, apply the minimal change directly, verify via scoped tests/build (and active browser/Figma check if UI), and report or commit via `nlp-commit`.
- **Escalate immediately to Phase 1** if inspection reveals >3 impacted files, hidden coupling, ambiguous requirements, or a non-trivial root cause.

---

### Phase 1: Check Session Checkpoints, Persist `evidence-pack.md` & Freeze Requirements Brief (`target-1.md`)

1. Choose a descriptive, verb-led kebab-case `<task-id>` (e.g., `add-retry-header`, `refactor-session-router`, `fix-stream-race-condition`).
2. **Check Session Checkpoint**:
   - If `./nlp-spec/changes/<task-id>/` already exists from a prior session, read `dialogue.md`, `context/evidence-pack.md`, `target-1.md`, Phase 2 artifacts (`operation.md` or `task.md`), and `target-2.md`. Resume at the first unfinished phase without overwriting completed artifacts.
   - Otherwise, create `./nlp-spec/changes/<task-id>/assets/` (and store any user-provided images/screenshots there until the task is completed) and create `./nlp-spec/changes/<task-id>/tote-spec/` using the templates in `./templates/`:
     - [dialogue.md](./templates/dialogue.md) -> Populate Task Metadata, Raw User Request, Figma Links, `./nlp-spec/changes/<task-id>/assets/` image paths, and `[Round 1]` kickoff.
     - [target-1.md](./templates/target-1.md) -> Initial template for the Requirements Brief.
     - [operation.md](./templates/operation.md) -> Initial template for `tote-simple-operation` (if needed).
     - [target-2.md](./templates/target-2.md) -> Initial template for the Release Audit.
3. **Invoke `context-scout` -> Persist `context/evidence-pack.md` (and `deep-context` When Applicable)**:
   - Spawn `context-scout` via the `task` tool to locate relevant canonical specs (`canonical_specs_root` from `tooling.md` plus repo-wide `**/specs/**/spec.md` conflict scans and `git log` stale-spec checks), ADRs (`./nlp-spec/adrs/`), project standards (`./nlp-spec/context/navigation.md`, `tooling.md`), matching Local Knowledge Vault playbooks (when `local_vault_path` is configured), affected repository files with symbol signatures, and version-specific external library docs—all in one pass.
   - Persist `context-scout`'s structured factual report once into `./nlp-spec/changes/<task-id>/context/evidence-pack.md` (using [evidence-pack.md](./templates/evidence-pack.md)).
   - When deeper cross-module or contract analysis is needed (and passes the restriction in [skills/deep-context/SKILL.md](../deep-context/SKILL.md)), spawn `deep-systems-thinking` and/or `deep-meta-mirror` at `Depth 1`. They write specific files in `./nlp-spec/changes/<task-id>/context/deep/` and link them in `deep-context.md`.
   - Record a compact summary (`<= 8` bullet lines) in `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`.
4. **Form & Freeze Requirements Brief (`target-1.md`) Directly (Zero Proxy Bounce)**:
   - At Depth 0, author `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (`<= 60` lines) directly with **Acceptance Criteria & Scope** and an **Ambiguity Check** using `context/evidence-pack.md` and repo reads (`tote-target-1` remains available for isolated scoping passes or child `SUB_TOTE` loops):
     - **Case A — Enough Information (`Status: ACTIVE`)**: Freeze `target-1.md` as the immutable contract (`T1.1..T1.N`, guardrails, execution path) and proceed directly to **Phase 2**.
     - **Case B — Missing Critical Requirements (`Status: NEEDS_T1_GRILLING`)**: Ask the user branch-by-branch **Clarifying Questions** directly (each with a codebase-grounded `(Recommended)` answer and an explicit `"Don't know"` option deferring to `D1.x`). Record answers (`T1.x` / `D1.x`) in `target-1.md`, freeze it (`Status: ACTIVE`), and proceed to **Phase 2**.

---

### Phase 2: Execute the Selected Path

Run the path matching frozen `target-1.md` (or any next-round directive in `target-2.md` during Round 2+). **Never pause for user decisions during Phase 2. Instead, keep each role strictly isolated in its own fresh-context subagent with scoped inputs and gather clues for `D1.x` items for `tote-target-2`**:

- **Path A — `SIMPLE_OPERATION` (Task is Easy / No Plan Needed)**:
  - Spawn `tote-simple-operation` via the `task` tool.
  - It reads `target-1.md`, `context/evidence-pack.md`, and (in Round 2+) `target-2.md`, implements the change directly in the codebase, updates `tote-spec/operation.md` with `D1.x` clues, and writes only the delta specs in `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`.
- **Path B — `DISNEY_SPEC` (Complex New Feature / Architecture)**:
  - Load [skills/disney-spec/SKILL.md](../disney-spec/SKILL.md) and execute strictly separated roles: `disney-dreamer` *(isolated UX/behavior spec in Round 1 -> `vision.md`)* -> `disney-realist` *(grounded in `vision.md` + `evidence-pack.md` -> `./specs/` + living `./task.md` in `STATUS: DRAFT`)* -> `disney-critic` *(independent Plan Reviewer -> `critique.md`; on approval Orchestrator flips `task.md` to `STATUS: CRITIQUE_APPROVED`)*.
- **Path C — `SCORE_SPEC` (Non-Trivial Bug / Root-Cause Investigation)**:
  - Load [skills/score-spec/SKILL.md](../score-spec/SKILL.md) and execute `score-diagnose` (Root-Cause Analyst, problem-space only -> `diagnosis.md`) -> `score-remedy` (Fix Planner -> `remedy.md`, `./specs/`, and living `./task.md` in `STATUS: DRAFT`), deferring the independent Regression & Anti-Masking audit to fresh-context `tote-target-2`.
- **Path D — `SUB_TOTE` (Split Large Task into Sub-Tasks)**:
  - **Contract-First Gate**: Before dispatching `tote-subagent` children across interacting modules, ensure parent `target-1.md` locks the shared inter-module interface contract (exported types/signatures, ownership, and dependency direction). Run children sequentially by default (or in parallel only when contracts are locked and isolated workspaces/server capacity permit).
  - Spawn `tote-subagent` (`agents/tote-subagent.md`) via the `task` tool for each `<sub-task-id>` slice defined in `target-1.md` under `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/`.
  - Each `tote-subagent` uses its own `<sub-tote-dir>/tote-spec/dialogue.md` and `<sub-tote-dir>/` files and executes a child planning loop (`SIMPLE_OPERATION` in `Mode: SPEC_ONLY` so no live source code is edited during planning, `DISNEY_SPEC`, `SCORE_SPEC`, or recursive `SUB_TOTE` up to `Max Depth: 2`). It writes `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/draft-tasks.md` and returns any unresolved `D1.x` items, audit doubts, or trade-offs with clues to the parent Orchestrator for `tote-target-2`.
  - Aggregate all child `subtotes-spec/<sub-task-id>/draft-tasks.md` results, file impact maps, scenarios, checklists, and bubbled `D1.x` clues into `./nlp-spec/changes/<task-id>/tote-spec/operation.md` and `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`.

---

### Phase 3: Run Release Audit (`tote-target-2`) — Requirements Match, Regression & Exit Gate

1. **Invoke `tote-target-2` (`subagent: deny`)**:
   - Spawn `tote-target-2` via the `task` tool to audit the Phase 2 result (`task.md` in `STATUS: DRAFT` / `CRITIQUE_APPROVED`, `tote-spec/operation.md`, or `subtotes-spec/<sub-task-id>/draft-tasks.md` plus `./nlp-spec/changes/<task-id>/specs/`) against frozen `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`, execute `python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --check-budgets --task <task-id>` (plus any `spec_validate_cmd` configured in `tooling.md`), evaluate any `D1.x` / `DEF-AUTH` items, run the independent Regression & Anti-Masking check for `SCORE_SPEC`, and run Hunt B (`OE-*`).
   - **Check**: Read `./nlp-spec/changes/<task-id>/tote-spec/target-2.md` and `dialogue.md` to inspect the audit findings and **Verdict**.
2. **Evaluate Audit Verdict & Route**:
   - **Case 1 — `STATUS: CONGRUENT_EXIT`**:
     - The result matches `target-1.md` completely with zero overengineering and zero open doubts or user questions (including any `D1.x` items factually resolved by codebase clues).
     - Exit the loop immediately and proceed to **Phase 4 (Exit)**.
   - **Case 2 — `STATUS: NEEDS_USER_DECISION` (Doubts: Better Approach, Clarification Needed, or `D1.x` / Trade-off)**:
     - `tote-target-2` surfaced doubts, unresolved `D1.x` (`"Don't know"`) items, or trade-offs between `target-1.md` and the Phase 2 result.
     - **Orchestrator asks the user** the questions from `target-2.md`, presenting the **Audit Finding & Codebase Clues**, **Options & Trade-offs**, and **Recommended Answer** for each question.
     - Record the user's decisions in `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` under `### [Round <N>] Orchestrator (User Decision Recorded)`.
     - Re-invoke `tote-target-2` so it updates `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (`Target Version: v<M>`), finalizes the audit in `target-2.md`, and marks `STATUS: TARGET_MODIFIED_NEXT_ROUND` (or `STATUS: CONGRUENT_EXIT`).
   - **Case 3 — `STATUS: TARGET_MODIFIED_NEXT_ROUND` or `STATUS: NEEDS_OPERATION_ROUND` (Round `< 3`)**:
     - Either `target-1.md` was updated from user clarifications OR `tote-target-2` found missing requirements, defects, or overengineering.
     - Send the audit findings (`target-2.md` and `dialogue.md`) directly to the marked Phase 2 path (`@SimpleOperation`, `@DisneySpec`, `@ScoreSpec`, or `@SubTote`) and re-run **Phase 2** for Round `<N+1>` (followed by `tote-target-2`).
   - **Case 4 — `STATUS: TARGET_MODIFIED_NEXT_ROUND` or `STATUS: NEEDS_OPERATION_ROUND` When `Round >= 3` (More Rounds Needed)**:
     - Keep **3 rounds** as the default limit. If another round is still needed at `Round >= 3`, **ask the user** whether to run Round `<N+1>` and present a concise **Why More Rounds Are Needed Report**:
       1. **Completed in Rounds `1..<N>`**: High-level summary of resolved criteria and decisions.
       2. **Why More Rounds Are Needed**: Specific remaining `[MISSING]`, `[MISMATCH]`, or `[OVERENGINEERED]` gaps in `target-2.md`, or `target-1.md` updates that still need a Phase 2 pass.
       3. **Planned Next Round (`Round <N+1>`)**: Which path (`@SimpleOperation`, `@DisneySpec`, `@ScoreSpec`, or `@SubTote`) will run and what it will change.
       4. **User Choice**: `(Recommended) Run Round <N+1> to resolve remaining items` vs. `Stop at Round <N> and proceed to Exit`.
     - Record the user's decision in `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`. Re-run **Phase 2** if approved, or proceed to **Phase 4 (Exit)** if declined.

---

### Phase 4: Exit — Single Living `task.md` Promotion & Optional User Report

1. **Finalize Exit Artifacts by Path** (after `tote-target-2` granted `STATUS: CONGRUENT_EXIT` with `overengineering_proof_count: 0`):
   - **When `SIMPLE_OPERATION` (No Plan Needed — Code & Delta Spec Ready)**:
     - `tote-simple-operation` already implemented the change, wrote `tote-spec/operation.md`, and wrote only the delta specs in `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`, and `tote-target-2` verified requirements match, tests/diffs/UI, and zero overengineering. Skip `task.md`.
   - **When `DISNEY_SPEC` or `SCORE_SPEC` (Single Living `task.md`)**:
     - Flip existing `./nlp-spec/changes/<task-id>/task.md` frontmatter `verdict:` in place to `"STATUS: CONGRUENT_EXIT"` (and sync `target_version` / round count). Zero rewriting—`./specs/<capability-path>/spec.md` is already linked in Section 3.
   - **When `SUB_TOTE` (Hierarchical Merge)**:
     - Merge the approved child `subtotes-spec/<sub-task-id>/draft-tasks.md` files into root `./nlp-spec/changes/<task-id>/task.md` (`verdict: "STATUS: CONGRUENT_EXIT"`), linking authoritative delta specs in `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` in Section 3 plus optional deviation/migration ADRs in `./nlp-spec/changes/<task-id>/adrs/<capability-path>/<slug>.md`.
2. **Mark Dialogue Completed**: Update `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` status to `COMPLETED`.
3. **Optional — Generate High-Level User Report Doc(s) (`report-agent`, Only If User Asked)**:
   - If the user asked for a report, spawn `report-agent` via the `task` tool (otherwise skip this step):
     - When no task is completed yet, `report-agent` writes a single high-level report at `./nlp-spec/changes/<task-id>/report.md` ([templates/report.md](./templates/report.md)) without low-level details.
     - When one or more tasks are completed, `report-agent` also writes `./nlp-spec/changes/<task-id>/work-report.md` ([templates/work-report.md](./templates/work-report.md)) with the completion status and high-level work report.
4. **Report Summary & Next Step**:
   - Report the task summary, the `target-2.md` Release Audit & overengineering verdict, the final Exit artifacts, and any generated report path. State the next command: `nlp-commit` / `tote-finalize` for `SIMPLE_OPERATION`, or `tote-apply` to implement `./nlp-spec/changes/<task-id>/task.md` directly.
