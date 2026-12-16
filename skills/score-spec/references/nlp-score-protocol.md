# Root-Cause Bug Investigation Protocol (`score-spec`)

This reference defines the role-isolated debugging workflow inside `./nlp-spec/changes/<task-id>/score-spec/`.

---

## 1. Separated Investigation & Fix Stages

A single prompt that jumps straight from bug report to patch suffers from **symptom-patching bias**, and a fix author grading its own regression risk suffers from **confirmation bias**.

To preserve clean separation while keeping round-trips fast, `score-spec` separates **Problem Space (`score-diagnose`)**, **Solution Space (`score-remedy`)**, and **Independent Regression & Anti-Masking Audit (`tote-target-2`)**:

```text
                       ┌──────────────────────────┐
                       │ ORCHESTRATOR (Main Agent)│
                       │ Routing & State Handoff  │
                       └────────────┬─────────────┘
                                    │
                   ┌────────────────┴────────────────┐
                   ▼                                 ▼
      ┌─────────────────────────┐       ┌─────────────────────────────┐
      │ 1. ROOT-CAUSE ANALYST   │──────▶│ 2. FIX PLANNER              │
      │ (`score-diagnose`)      │       │ (`score-remedy`)            │
      │ • Symptoms & Browser    │       │ • Restored Invariants/specs/│
      │ • Root Cause & Siblings │       │ • Minimal Fix & Living task │
      │ writes: diagnosis.md    │       │ • Caller self-check notes   │
      └─────────────────────────┘       │ writes: remedy.md + task.md │
                                        └──────────────┬──────────────┘
                                                       ▼
                   ┌──────────────────────────────────────────────┐
                   │ 3. INDEPENDENT REGRESSION & EXIT AUDIT       │
                   │ (`tote-target-2`, `subagent: deny`)          │
                   │ • Verifies fix cures root cause vs masking   │
                   │ • Audits target-1.md, DEF-*, OE-* -> Exit    │
                   └──────────────────────────────────────────────┘
```

### Stage Responsibilities

| Stage | Subagent | Core Responsibility |
| :--- | :--- | :--- |
| **Stage 1 — Root-Cause Analysis** | `score-diagnose` | Captures observable failures, browser evidence, and contrast boundaries, then traces execution and git history backward to isolate the root cause, broken invariant, legacy invariants, and sibling risks. Strictly forbidden from proposing premature code patches. |
| **Stage 2 — Fix Planning** | `score-remedy` | Defines restored invariants and authoritative delta specs, designs the minimal codebase-idiomatic fix directly in `remedy.md` and living `task.md` (`STATUS: DRAFT`), and records caller-impact self-checks. Never self-grades its own regression exit gate. |
| **Stage 3 — Independent Regression Audit** | `tote-target-2` | Fresh-context adversarial audit verifying the fix cures the root cause (without masking symptoms), protects sibling callers, passes deterministic `nlp-sync.py --validate-specs`, matches `target-1.md`, and avoids `OE-*` before flipping `task.md` to `STATUS: CONGRUENT_EXIT`. |

---

## 2. Core Rules

### Rule 1: Cure the Root Cause, Never Mask the Symptom
- `score-diagnose` stays strictly in the problem space: empirical observation, reproduction boundaries, causal trace, legacy invariant check, and sibling scan.
- `score-remedy` must reject (`[BLOCKER]`) any fix strategy that suppresses an error at the symptom surface while leaving the underlying causal corruption intact.

### Rule 2: Constructive Question Routing & Clues for Release Audit
- **Never pause to ask the user questions directly inside `score-spec`.** Instead, investigate any `D1.x` (`"Don't know"`) items from `target-1.md` and package concrete clues, options, and Recommended Answers for `tote-target-2`.
- Every `[BLOCKER]` or `[MAJOR]` finding in `remedy.md` must include a concrete engineering question (`What if...` / `How will...`) routed to:
  - **`score-diagnose`** when reproduction boundaries, upstream triggers, or sibling paths are incomplete.
  - **`score-remedy`** when diagnosis is solid and only target scenarios, fix strategy, caller safeguards, or regression tests need revision.
  - **`tote-target-2`** when a `D1.x` item or domain/breaking-change trade-off requires a user decision at Release Audit.

### Rule 3: Smart Round Routing (Default Max: 3 Rounds)
- **Round 1**: Always runs `score-diagnose` -> `score-remedy` (`remedy.md` + `./specs/` + living `task.md`) -> `tote-target-2` (independent regression audit).
- **Round 2 / Round 3**:
  - If `score-remedy` returns `STATUS: READY_FOR_ECOLOGY_AUDIT`: Exit inner loop immediately and hand off to `tote-target-2`.
  - If `score-remedy` returns `STATUS: NEEDS_DIAGNOSIS_REVISION`: Run `score-diagnose` -> `score-remedy`.
- **When `Round >= 3` Still Needs Revision**: Present a concise **Why More Rounds Are Needed Report** and ask the user whether to run Round `<N+1>` or hand off `task.md` to `tote-target-2`.

### Rule 4: Role-Owned Markdown Files & Immutable `evidence-pack.md` Are the Single Source of Truth
- Subagents do **not** share memory or conversation history.
- Before spawning `score-remedy`, the Orchestrator checks that `score-diagnose` updated `diagnosis.md` and appended its compact handoff (`<= 8` bullets) to `tote-spec/dialogue.md`.
