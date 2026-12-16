# 3-Stage Feature Design Protocol (`disney-spec`)

This reference defines the rules for the 3-stage role-isolated feature specification workflow inside `./nlp-spec/changes/<task-id>/disney-spec/`.

---

## 1. Separated Design Roles

A single LLM session that defines product UX, plans implementation, and critiques its own plan at once suffers from **confirmation bias** and premature implementation anchoring.

Isolating each stage into its own fresh-context subagent (`task` tool) keeps each pass focused:

```text
                         ┌──────────────────────────┐
                         │ ORCHESTRATOR (Main Agent)│
                         │ Routing & State Handoff  │
                         └────────────┬─────────────┘
                                      │
          ┌───────────────────────────┼───────────────────────────┐
          ▼                           ▼                           ▼
┌───────────────────┐       ┌───────────────────┐       ┌───────────────────┐
│ 1. UX/BEHAVIOR    │──────▶│ 2. TECH PLANNER   │──────▶│ 3. PLAN REVIEWER  │
│ (`disney-dreamer`)│       │ (`disney-realist`)│       │ (`disney-critic`) │
│ (isolated R1)     │       │ (reads evidence)  │       │ (internal audit)  │
│ writes:           │       │ writes:           │       │ writes:           │
│ - vision.md       │       │ - specs/ + task.md│       │ - critique.md     │
└───────────────────┘       └───────────────────┘       └───────────────────┘
          │                           │                           │
          └───────────────────────────┼───────────────────────────┘
                                      ▼
                     ┌─────────────────────────────────┐
                     │ ./nlp-spec/changes/<task-id>/task.md    │
                     │ (Audited by Release Auditor)    │
                     └─────────────────────────────────┘
```

---

## 2. Core Rules

### Rule 1: Isolated Context & Non-Overlapping Review Scope
- **UX Spec Isolation (Round 1)**: `disney-dreamer` reads ONLY `target-1.md`, `figma-context.md`, and canonical capability specs—it does not read `context/evidence-pack.md` source-code dumps so legacy implementation warts never distort intended UX and behavior.
- **Critique the *Plan*, Not the User Goals**: `disney-critic` serves as the independent **Plan Reviewer** evaluating whether `task.md` (`STATUS: DRAFT`, or `<sub-tote-dir>/draft-tasks.md`) and `./specs/` safely, completely, and realistically implement `vision.md` inside the actual repository—leaving `target-1.md` requirements match, `DEF-AUTH` user sign-offs, and `OE-*` overengineering audits to `tote-target-2`.
- `disney-critic` is forbidden from dismissing a goal simply because it requires effort. Instead, it identifies **what is missing, ambiguous, risky, or unchecked in the plan**.

### Rule 2: Constructive Question Framing ("How..." / "What if...") & Clues for Release Audit
- **Never pause to ask the user questions directly inside `disney-spec`.** Instead, investigate any `D1.x` (`"Don't know"`) items from `target-1.md` and package concrete clues for `tote-target-2`.
- Every `[BLOCKER]` or `[MAJOR]` finding in `critique.md` must include a concrete engineering question routed to the right stage:
  - **Route to `disney-dreamer`** when an edge case or technical constraint requires a **product/UX/behavioral choice**.
  - **Route to `disney-realist`** when the behavior spec is clear, and the **architecture, file mapping, data flow, or `WHEN`/`THEN` scenario coverage** in `task.md` / `./specs/` is incomplete or flawed.
  - **Route to `tote-target-2`** when a deferred `"Don't know"` item (`D1.x`) from `target-1.md` or a fundamental business/scope trade-off must be presented to the user at Release Audit along with codebase clues and a recommended answer.

### Rule 3: Smart Round Routing (Default Max: 3 Rounds — Ask User with Report If More Needed)
- **Round 1**: Always runs the full sequence: `disney-dreamer` -> `disney-realist` -> `disney-critic`.
- **Round 2 / Round 3 (Conditional Routing by Orchestrator)**:
  - After `disney-critic` finishes a round:
    - If `Verdict == STATUS: APPROVED` (zero internal `[BLOCKER]` and zero `[MAJOR]` items): **Exit loop immediately** and hand off `task.md`.
    - If `disney-critic` raised items for `disney-dreamer` AND `disney-realist`: Orchestrator runs `disney-dreamer` -> `disney-realist` -> `disney-critic`.
    - If `disney-critic` raised items **only** for `disney-realist` (`vision.md` is solid, and only `task.md` / `./specs/` need fixing): Orchestrator skips `disney-dreamer` and runs `disney-realist` -> `disney-critic` directly.
- **When More Than 3 Rounds Are Needed (`Round >= 3` with `STATUS: NEEDS_REVISION`)**:
  - Keep **3 rounds** as the default limit. If unresolved `[BLOCKER]` or `[MAJOR]` findings still remain after Round 3, present a concise **Why More Rounds Are Needed Report** to the user. The report covers what Rounds `1..<N>` completed, remaining findings from `critique.md`, and what Round `<N+1>` will fix. Ask the user whether to run an extra round or hand off `task.md` now.

### Rule 4: Role-Owned Markdown Files & Immutable `evidence-pack.md` Are the Single Source of Truth
- Subagents do **not** share memory or conversation history.
- Anything not written into `context/evidence-pack.md`, `vision.md`, `task.md`, `./specs/`, `critique.md`, or `tote-spec/dialogue.md` does not exist to the next subagent.
- Before spawning the next subagent, the Orchestrator MUST check that the previous subagent updated its owned file and appended its compact handoff (`<= 8` bullets) to `tote-spec/dialogue.md`.
