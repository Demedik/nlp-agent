# Spec-Driven Verification Loop: Multi-Agent Orchestration Protocol

> **Source:** Codebase-first clarifying questions and recommended-answer patterns adapted from [mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) by Matt Pocock, MIT License (see `THIRD_PARTY_NOTICES.md`).

This reference defines the core rules of the outer verification loop (`Brief -> Plan/Implement -> Audit -> Exit`) coordinating `tote-spec`, `disney-spec`, and `score-spec` inside `./nlp-spec/changes/<task-id>/`.

---

## 1. Orchestration Architecture

```text
                                 ┌──────────────────────────────┐
                                 │  ORCHESTRATOR (`tote-heavy`) │
                                 └──────────────┬───────────────┘
                                                │
                                                ▼
                         ┌──────────────────────────────────────────────┐
                         │ 0. MVI, VAULT & DEEP CONTEXT (`context-scout`│
                         │    / `deep-systems-thinking` / `deep-meta-   │
                         │    mirror` at Depth 1)                       │
                         │ • Reads `./nlp-spec/context/navigation.md`,  │
                         │   specs, ADRs, Local Vault & external docs   │
                         │ • Optional `./nlp-spec/changes/<id>/context/deep/`   │
                         │   (`deep-context.md` links to specifics)     │
                         └──────────────────────┬───────────────────────┘
                                                │
                                                ▼
                         ┌──────────────────────────────────────────────┐
                         │ 1. REQUIREMENTS BRIEF (`target-1.md`)        │
                         │ • Acceptance Criteria & Scope                │
                         │ • Codebase-first check (answers from repo)   │
                         │ • Missing info -> Clarifying Questions       │
                         │   (Recommended Answer + "Don't know" option) │
                         │ • Writes `target-1.md` (T1.x, D1.x)          │
                         │ • Selects path:                              │
                         │   SIMPLE_OPERATION | DISNEY_SPEC |           │
                         │   SCORE_SPEC | SUB_TOTE                      │
                         └──────────────────────┬───────────────────────┘
                                                │
           ┌──────────────────────┬─────────────┴────────────┬──────────────────────┐
           ▼                      ▼                          ▼                      ▼
┌─────────────────────┐ ┌───────────────────┐ ┌───────────────────┐ ┌─────────────────────┐
│ 2A. DIRECT IMPL     │ │ 2B. 3-STAGE FEAT  │ │ 2C. ROOT-CAUSE BUG│ │ 2D. SUB-TASK SPLIT  │
│ (`tote-simple-      │ │ (`disney-spec`    │ │ (`score-spec`     │ │ (`tote-subagent`)   │
│  operation`)        │ │  skill)           │ │  skill)           │ │ Splits large task   │
│ Easy tasks + D1.x   │ │ Complex features  │ │ Complex bug fixes │ │ into child planning │
│ clues; writes:      │ │ + D1.x clues;     │ │ + D1.x clues;     │ │ loops inside        │
│ operation.md        │ │ disney-spec/      │ │ score-spec/       │ │ subtotes-spec/      │
└──────────┬──────────┘ └─────────┬─────────┘ └─────────┬─────────┘ └──────────┬──────────┘
           └──────────────────────┴──────────┬──────────┴──────────────────────┘
                                             ▼
                         ┌──────────────────────────────────────────────┐
                         │ 3. RELEASE AUDIT (`tote-target-2`)           │
                         │ • Audits plan/code vs. `target-1.md`         │
                         │ • Overengineering Proof Hunt (`OE-*`)        │
                         │   (+ live Browser/Figma UI check)            │
                         │ • If doubts -> Orchestrator asks @User       │
                         │ • Audit & OE fixes route back to Phase 2     │
                         └──────────┬───────────────────────────┬───────┘
        TARGET_MODIFIED_NEXT_ROUND  │                           │ CONGRUENT_EXIT
        or NEEDS_OPERATION_ROUND    │                           ▼
        (Audit -> 2A / 2B / 2C / 2D)┘            ┌──────────────────────────────────────┐
                                                 │ 4. EXIT                              │
                                                 │ • Zero overengineering proven        │
                                                 │ • Direct Impl: code + delta spec     │
                                                 │ • Plan (Feature / Bugfix / Sub-Task):│
                                                 │   `task.md` + `specs/`               │
                                                 │ • Execute: `tote-apply`              │
                                                 │ • Finalize: `tote-finalize`          │
                                                 │ • Optional `report-agent` (if asked) │
                                                 └──────────────────────────────────────┘
```

---

## 2. Core Rules

### Rule 0: Zero-Ceremony Fast Path (`FAST_PATH`)
- For clear, localized changes touching **<= 3 files** with no requested spec/plan and no unknown root cause, execute directly without creating `./nlp-spec/changes/<task-id>/` or spawning subagents. Verify via scoped tests/build (and live browser/Figma check if UI). Escalate automatically to Phase 1 if >3 files, hidden coupling, or ambiguity emerges.

### Rule 1: Requirements Brief (`target-1.md`) Freezes Scope & Asks Questions Only When Needed
- Before any planning or implementation begins, the Orchestrator (or `tote-target-1` inside `SUB_TOTE`) writes `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`.
- **Acceptance Criteria & Scope**: Structure `target-1.md` across five dimensions:
  1. **Expected Behavior**: What the system *shall* achieve in concrete behavioral terms, rather than only what to avoid.
  2. **Affected Modules, Triggers & Inputs/Outputs**: Specific modules, triggers, conditions, inputs, outputs, Figma links, and `./nlp-spec/changes/<task-id>/assets/` visual assets.
  3. **Write Scope & Existing Helpers**: Changes and existing repository patterns within direct codebase control.
  4. **Testable Verification Criteria (`T1.1..T1.N`)**: Concrete, observable acceptance criteria that `tote-target-2` verifies against.
  5. **Regression & Anti-Overengineering Guardrails**: Preserved working invariants, explicit `Keep Simple` and `Out of Scope` boundaries, and task sizing.
- **Codebase-First Rule & Deep Context**: Answer requirements questions by exploring the codebase, `./nlp-spec/specs/`, or `./nlp-spec/adrs/` before asking the user. When deeper cross-module or contract analysis is needed beyond surface MVI (never on trivial single-file tasks), the Orchestrator invokes `deep-systems-thinking` and/or `deep-meta-mirror` at `Depth 1`. They write specific files in `./nlp-spec/changes/<task-id>/context/deep/` and link them in `deep-context.md` (with each child `tote-subagent` writing only to its own specific file). Phase 2 synthesizes the response from `deep-context.md`, and `tote-target-2` audits it against `target-1.md` before Exit.
- **When Information Is Sufficient (`Status: ACTIVE`)**: Lock `T1.1..T1.N` criteria and proceed straight to Phase 2 without asking the user questions.
- **When Information Is Insufficient (`Status: NEEDS_T1_GRILLING`)**: Walk branch-by-branch, asking only the blocking questions needed to lock scope in `target-1.md`. Every question provides:
  1. A **Recommended Answer** (`(Recommended) <answer>`) grounded in the codebase.
  2. An explicit **`"Don't know"` option** (*"Don't know — defer to Release Audit and gather codebase clues in Phase 2"*).
- **Handling `"Don't know"` (`D1.1..D1.K`)**: Log any `"Don't know"` answer under `Deferred Questions (D1.x)` in `target-1.md` with a provisional assumption so Phase 2 gathers clues for `tote-target-2`.

### Rule 2: Direct Implementer (`DIRECT_APPLY` vs. `SPEC_ONLY`), Sub-Task Split & Gathering Clues for `D1.x`
- Not every request requires a 3-stage feature design, a 2-stage bug investigation, or a multi-unit `task.md` plan.
- When a task is straightforward and localized (yet warrants a delta spec beyond `FAST_PATH`), no plan is needed (`SIMPLE_OPERATION`). At Depth 0 (`Mode: DIRECT_APPLY`), `tote-simple-operation` implements the change directly in the codebase, updates `./nlp-spec/changes/<task-id>/tote-spec/operation.md` with `D1.x` clues, and writes only the delta specs in `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`. `tote-target-2` verifies requirements match, diffs/UI, and zero overengineering before exiting directly.
- When invoked inside a `SUB_TOTE` child loop, `tote-simple-operation` runs in **`Mode: SPEC_ONLY`** and MUST NOT edit live application source files—preserving strict plan-before-apply isolation until parent `tote-target-2` approves and `tote-apply` executes code changes.
- When the task uses a planned path (`DISNEY_SPEC`, `SCORE_SPEC`, or `SUB_TOTE`), on `STATUS: CONGRUENT_EXIT` the Orchestrator promotes the single executable specification `./nlp-spec/changes/<task-id>/task.md` (plus delta specs in `./nlp-spec/changes/<task-id>/specs/` and optional deviation/migration ADRs in `./nlp-spec/changes/<task-id>/adrs/`) for direct execution by `tote-apply`.
- When a task is large, multi-part, or combines distinct concerns, route to `SUB_TOTE` (`tote-subagent`) under `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/`.
- Each `tote-subagent` uses its own `<sub-tote-dir>/tote-spec/dialogue.md` and `<sub-tote-dir>/` artifacts and runs its own child planning loop (`SIMPLE_OPERATION` in `Mode: SPEC_ONLY`, `DISNEY_SPEC`, `SCORE_SPEC`, or recursive `SUB_TOTE` up to `Max Depth: 2`). It writes `<sub-tote-dir>/draft-tasks.md`, and the parent Orchestrator aggregates child outputs into `./nlp-spec/changes/<task-id>/tote-spec/operation.md`, bubbling unresolved `D1.x` items, audit doubts, or trade-offs with clues up to parent `tote-target-2`.
- Also, if `tote-target-2` detects that `disney-spec` or `score-spec` overengineered a simple task, it can route the next round to `tote-simple-operation` to strip away unnecessary complexity.
- **Investigating `"Don't know"` Items (`D1.x`)**: Neither `context-scout` nor any Phase 2 role pauses to ask the user questions. Instead, Phase 2 investigates every `D1.x` item in the codebase and documents concrete **Codebase Clues, Options, Trade-offs, and a Recommended Answer** for `tote-target-2`.
- **Anti-Bloat & Single-`task.md` Rule**: Never write a duplicate `disney-spec/task.md` or `score-spec/task.md`; write directly into `task.md`. Keep `target-1.md` `<= 60` lines, `target-2.md` `<= 80` lines (IDs + deltas only), and each `dialogue.md` round handoff `<= 8` bullet lines.

### Rule 3: Release Auditor (`tote-target-2`) Reviews, Orchestrator Asks User on Doubts & Findings Route Back to Phase 2
- **Release Audit & Doubt-Resolution Flow**:
  1. After Phase 2 completes a round, `tote-target-2` writes a structured audit of the output against `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` in `target-2.md`. It checks implementation/plan quality, missing items, overengineering, and all `D1.x` (`"Don't know"`) items.
  2. **Factually Resolved by Codebase Clues**: Check whether the codebase trace proves that only one valid technical answer exists for `D1.x`. If so, `tote-target-2` resolves `D1.x` using those clues and updates `target-1.md` without asking the user.
  3. **When Audit Has Doubts (`STATUS: NEEDS_USER_DECISION`)**: If `tote-target-2` has doubts (such as a better approach or a needed clarification), it writes the question in `target-2.md`. Every question includes **Audit Findings & Codebase Clues** and a **Recommended Answer**.
  4. The **Orchestrator asks the user**, logs the user's answers in `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`, and re-invokes `tote-target-2`.
  5. `tote-target-2` **updates `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`** (incrementing `Target Version: v2`, recording the chosen approach, clarification, or resolved `D1.x` items in `T1.x` requirements, and logging the change in `Section 6: Revision History`).
  6. **Audit Findings Route Back to Phase 2**: When `target-1.md` changes or the audit identifies defects, improvements, or gaps, `tote-target-2` marks `STATUS: TARGET_MODIFIED_NEXT_ROUND` or `STATUS: NEEDS_OPERATION_ROUND`. The findings (`target-2.md`) go directly back to Phase 2 for the next round.
  7. **3-Round Default Limit & User Approval for Extra Rounds**: The outer loop runs up to **3 rounds** by default (`Round 1..3`). If `Round >= 3` finishes and another round is still needed, the Orchestrator presents a concise **Why More Rounds Are Needed Report** and asks the user whether to run an extra round or exit now.

### Rule 4: Zero-Waiver Dual Adversarial Audit (8 Defect Gates + Overengineering) Inside `tote-target-2`
- `tote-target-2` runs **both** a Zero-Waiver Adversarial Defect, Contradiction & Design Hunt (**8 gates**: `DEF-AC`, `DEF-STATE`, `DEF-COHERENCE`, `DEF-NOVEL`, `DEF-ERR`, `DEF-AUTH`, `DEF-DESIGN`, `DEF-SPEC`, using the Ticket-First Blind Audit lens in `PLAN` scope before reading `task.md` §4) AND the 6-category Overengineering Proof Hunt (`OE-*`) in compact pointer-only `target-2.md` (`<= 80` lines target).
- **Single-Source Review Gates & Fail-Closed Design Policy**: Follow `skills/tote-spec/references/review-gates.md` (and `skills/tote-spec/references/ui-design-checklist.md` only for UI/Figma tasks). Never self-waive confirmed defects; mark out-of-domain gates `N/A`; log pure style preferences as non-blocking `[NIT]`. Never delete cached `assets/` screenshots; stop and ask `@User` if a referenced design is unreachable with no cached visuals.
- `STATUS: CONGRUENT_EXIT` is granted **only** when criteria match `target-1.md`, zero user doubts or auth sign-offs remain, `defect_count == 0`, AND `overengineering_proof_count == 0`. Otherwise `tote-target-2` routes exact defect/simplification directives back to Phase 2 or `coder-agent`.

### Rule 5: Unified Path Convention (`./nlp-spec/changes/<task-id>/`) & Symlink Rule (`./nlp-spec/changes/<task-id>/symlink/`)
All specification artifacts for a task live under a single real task directory inside the repository:
- Keep top-level `./nlp-spec/` and `./nlp-spec/changes/<task-id>/` as real directories in the repository. Never replace top-level `./nlp-spec/` with a symlink to an external directory outside the git repository.
- `./nlp-spec/changes/<task-id>/symlink/` (task-scoped symlinks to any external or out-of-repo files and directories, unlinked on archive without deleting external targets)
- `./nlp-spec/changes/<task-id>/report.md` (optional high-level task report without details, written by `report-agent` if the user asked)
- `./nlp-spec/changes/<task-id>/work-report.md` (optional high-level completion status and work report, written by `report-agent` if the user asked and one or more tasks are completed)
- `./nlp-spec/changes/<task-id>/tote-spec/`
- `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/` (when `SUB_TOTE` splits a large task into smaller child planning loops)
- `./nlp-spec/changes/<task-id>/disney-spec/` (when `disney-spec` is used)
- `./nlp-spec/changes/<task-id>/score-spec/` (when `score-spec` is used)
- `./nlp-spec/changes/<task-id>/specs/` (delta capability specs synced to `./nlp-spec/specs/` on `tote-finalize`)
- `./nlp-spec/changes/<task-id>/adrs/` (optional architectural-deviation / migration ADRs synced to `./nlp-spec/adrs/` on `tote-finalize`)
