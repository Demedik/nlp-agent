---
name: tote-apply
description: >-
  Implement tasks directly from ./nlp-spec/changes/<task-id>/task.md in
  verified waves using coder-agent, fresh-context tote-reviewer, and
  tote-target-2. Ticks checkboxes in place and commits each unit.
---

# NLP T.O.T.E. Wave Execution Skill (`tote-apply`)

> **Source / Adapted Subagent Workflow:** Wave execution with `coder-agent` is adapted from [darrenhinde/OpenAgentsControl](https://github.com/darrenhinde/OpenAgentsControl) by Darren Hinde, MIT License (see `THIRD_PARTY_NOTICES.md`).

Execute planned tasks directly from the single canonical specification `./nlp-spec/changes/<task-id>/task.md` in verified waves—with zero intermediate proposal duplication.

---

## 1. Step-by-Step Workflow

### Step 1: Select the Target Task (`<task-id>`)
1. If the user provides `<task-id>`, use `./nlp-spec/changes/<task-id>/`.
2. Otherwise, infer `<task-id>` from the current conversation, auto-select if only one active task exists under `./nlp-spec/changes/`, or ask the user which task to execute.
3. Announce: `Applying T.O.T.E. task: <task-id> (./nlp-spec/changes/<task-id>/task.md)`.

---

### Step 2: Load `./nlp-spec/changes/<task-id>/` Context & Check Readiness
1. **Read the Single Source of Truth**:
   - `./nlp-spec/changes/<task-id>/task.md` (Why, What Changes, Scenarios, Technical Design & Impact Map, Write Scopes, and `- [ ]` Checklist)
   - `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (if present — frozen acceptance criteria and anti-overengineering guardrails)
   - `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` (delta specs, if present)
   - `./nlp-spec/changes/<task-id>/adrs/` and `./nlp-spec/adrs/` (settled Architecture Decision Records)
   - `./nlp-spec/changes/<task-id>/assets/` (`figma-context.md`, `browser-context.md`, user screenshots) and Figma links
   - `./nlp-spec/context/navigation.md` (or spawn `context-scout` for MVI standards and `tooling.md`)
2. **Check Progress & Session Checkpoint**:
   - Run `git status --short` to inspect any uncommitted edits from an interrupted session.
   - Run `python3 -I skills/tote-finalize/scripts/nlp-sync.py --status --task <task-id>` to count completed (`- [x]`) vs. pending (`- [ ]`) items in `task.md`. Resume at the first incomplete task group without repeating committed units.
   - If all tasks are already `- [x]`, inform the user and suggest running `tote-finalize`.

---

### Step 3: Plan & Execute Implementation Waves

You act as the **T.O.T.E. Orchestrator** during execution:

#### 3.1 Plan Execution Order & Check Write Scopes (Sequential Default)
- Group pending tasks by their numbered section (`### 1. ...`, `### 2. ...`) in `./nlp-spec/changes/<task-id>/task.md`.
- **Sequential-by-Default Rule**: Execute task groups **sequentially** (one `coder-agent` at a time) by default so build caches, test databases, `git diff`, and local inference resources never collide in a single working tree.
- **Opt-In Parallel Waves**: Dispatch up to 4 independent task groups in parallel **only** when their `Write Scope` lists do not overlap, their exports are independent, AND the runtime provides isolated workspaces (e.g., git worktrees) with parallel inference capacity.

#### 3.2 State 1 — Implementer (`coder-agent`, TDD Red -> Green + Scoped Verify)
- Spawn `coder-agent` (`agents/coder-agent.md`) via the `task` tool for the active unit (or implement sequentially yourself if subagent delegation is unavailable):
  ```text
  You are `coder-agent` implementing a task unit for `<task-id>` from `./nlp-spec/changes/<task-id>/task.md`.

  ## Task Handoff Header (Anti-Drift)
  - Goal & Non-Goals: <Core T1.x criteria + Non-Goals from target-1.md / task.md>
  - Write Scope & Constraints: <Exact Write Scope paths + frozen contract (zero edits to specs/, design.md, adrs/, ./nlp-spec/) + zero unrequested bonus edits>
  - Known Pitfalls: <Top 1-2 matching DO / DO NOT rules from outside-review.md, or None>

  ## Assigned Tasks (Group <N>: <Group Title>)
  - [ ] <N.1> ...
  - [ ] <N.2> ...

  ## Specified Behavior & Scenarios
  <Relevant SHALL/MUST requirements and GIVEN/WHEN/THEN scenarios from task.md and ./nlp-spec/changes/<task-id>/specs/>

  ## Context Files to Read First
  - ./nlp-spec/changes/<task-id>/task.md
  - ./nlp-spec/changes/<task-id>/tote-spec/target-1.md (if present)
  - ./nlp-spec/changes/<task-id>/context/evidence-pack.md (if present)
  - ./nlp-spec/changes/<task-id>/assets/figma-context.md and browser-context.md (if present)
  - <Relevant ADR and ./nlp-spec/context/ MVI paths>

  ## Assigned Write Scope (Strict File Boundary)
  <Exact file paths from the group's Write Scope in task.md>

  ## Rules
  1. Read the context files and every target source file before making edits.
  2. Edit ONLY the files listed in your Assigned Write Scope. Every diff hunk must trace directly to an assigned task item or `specs/` scenario—put any out-of-task improvement (extra API/doc text, defensive guards, formatting/layout tweaks) in Suggested Follow-Ups for the user instead of the diff.
  3. Write failing tests first (TDD Red), implement the minimal change (TDD Green), and run the scoped compiler, lint, or unit tests covering your assigned files (plus live browser check with concrete route/DOM/console evidence if UI changed) before returning.
  4. Frozen Contract Rule: NEVER edit `task.md`/`tasks.md`, `specs/`, `design.md`, `adrs/`, or any file under `./nlp-spec/`.
  5. STOP and report back if a task is ambiguous, contradicts a spec/design/ADR, or requires editing a file outside your Assigned Write Scope.
  6. Do NOT mutate git state or create git commits.
  ```

#### 3.3 State 2 — Fresh-Context Unit Verification (Lean 3-State Boundary)
Before ticking any checkbox or committing a unit, keep verification crisp without redundant LLM wrappers around shell commands:
1. **Deterministic Diff, Contract-Freeze & Build Check**:
   - Run `python3 -I skills/tote-finalize/scripts/nlp-sync.py --check-contract-freeze` to prove zero unauthorized edits to `specs/`, `design.md`, or `adrs/` during apply.
   - Verify `git diff --name-only` stays inside the unit's `Write Scope` and inspect `git diff` hunk-by-hunk to confirm zero unrequested out-of-task edits (strip any bonus API/doc text, extra checks, or formatting/layout tweaks and surface them as user questions instead).
   - Confirm the unit's `**Verify**:` command passed (and run `ste-lint.py` on changed canonical docs only when `ste_lint: true`).
2. **Independent Fresh-Context Audit (`tote-reviewer`, `Scope: CODE`)**: Spawn no-edit (`edit: deny`) `tote-reviewer` per unit or milestone to inspect `git diff -- <unit-paths>`, run scoped tests/lint/browser checks independently, and verify correctness, contract-freeze compliance, scope control, architecture, security, ADR compliance, and anti-overengineering—and inspect `git diff` yourself before committing.

#### 3.4 Tick Checkboxes In Place & Commit Per Verified Unit
1. Update `./nlp-spec/changes/<task-id>/task.md` ONLY to change `- [ ]` to `- [x]` for the verified unit (do NOT rename keys, delete scenarios, or edit `specs/`, `design.md`, or `adrs/`).
2. **Load Commit Skill Before Every Commit**: Before creating each commit, explicitly read the repository's local `commit` skill (if present, e.g. `.claude/skills/commit/SKILL.md`, `.opencode/skills/commit/SKILL.md`, `.pi/skills/commit/SKILL.md`, or `AGENTS.md`/`CLAUDE.md` commit rules) AND [nlp-commit](../nlp-commit/SKILL.md). Never commit from memory. Stage only the unit's modified files and ticked `task.md` by explicit path (`git add <path>`), then create one scoped commit following the active commit skill (bulleted body, required trailers such as `Co-Authored-By` when specified).

#### 3.5 State 3 — Final Requirements Match, Live Tests & Regression Exit Gate (`tote-target-2` on `CODE` Scope)
1. Once all tasks in `task.md` are ticked (`- [x]`), spawn leaf-level `tote-target-2` (`agents/tote-target-2.md`, `subagent: deny`) once on `CODE` scope. It runs `git status --short`, `git diff`, **executes scoped build/lint/test commands directly**, runs `nlp-sync.py --validate-specs --check-budgets`, inspects live rendered UI via the active browser tool against `assets/figma-context.md` (when UI changed), and runs the final `target-1.md` requirements match + Overengineering Proof Hunt (`OE-*`).
   - If it surfaces user doubts or trade-offs (`STATUS: NEEDS_USER_DECISION`), ask the user and re-invoke `tote-target-2`.
   - If it proves defects (`DEF-*`) or overengineering (`OE-1..OE-K`) (`STATUS: NEEDS_OPERATION_ROUND` / `STATUS: TARGET_MODIFIED_NEXT_ROUND`), fix via `coder-agent` and re-run `tote-target-2`.
   - Proceed once it grants `STATUS: CONGRUENT_EXIT` (`defect_count: 0`, `overengineering_proof_count: 0`).
2. **Optional — Only if the user asked for a report**: Spawn `report-agent` (`agents/report-agent.md`) to update `./nlp-spec/changes/<task-id>/report.md` and write `./nlp-spec/changes/<task-id>/work-report.md`.

---

### Step 4: Pause & Retry Circuit Breaker Conditions (When to Stop)
Pause immediately and report to the user (do NOT edit planning artifacts on your own) if:
- Implementation reveals that any spec scenario in `specs/`, `design.md`, or `adrs/` is wrong, obsolete, contradictory, or missing a required case. **HARD RULE: During apply, NEVER edit `specs/`, `design.md`, or `adrs/`.** Stop, report the exact contradiction and proposed change, and wait for explicit user approval. After any user-approved artifact change, verify that `task.md`/`tasks.md`, `design.md`, `specs/`, and `adrs/` all still agree on every key, identifier, and scenario before resuming.
- Implementation contradicts a settled ADR in `./nlp-spec/adrs/` or `./nlp-spec/changes/<task-id>/adrs/`.
- A worthwhile improvement falls outside the planned tasks (e.g., extra API/doc descriptions, defensive guards, formatting/layout tweaks)—leave it out of the diff and ask the user.
- Automated tests or build checks fail and cannot be resolved within the specified scope.
- **Retry Circuit Breaker & Root-Assumption Reset** (per [nlp-precision-protocols.md](../tote-spec/references/nlp-precision-protocols.md)): If `coder-agent` stalls on the same failure after 2 attempts, do not keep patching in the same conversation—log only verified error facts, reset the root assumption, and either spawn a fresh-context `coder-agent` with the clean **Task Handoff Header** or escalate to `tote-target-2`.

---

## 2. Completion Output

```markdown
## Implementation Complete: `<task-id>`

- **Task Specification**: `./nlp-spec/changes/<task-id>/task.md`
- **High-Level Reports (if requested)**: `<./nlp-spec/changes/<task-id>/report.md | ./nlp-spec/changes/<task-id>/work-report.md | Not requested>`
- **Progress**: N/N tasks complete ✓

All tasks are implemented by `coder-agent`, audited by `tote-reviewer` and `tote-target-2` (`CODE` scope), and committed. Run `tote-finalize` to sync canonical specs/ADRs, save playbooks to your local vault, and archive or clean up `./nlp-spec/changes/<task-id>/`.
```

---

## Guardrails
- **Hard Rule — Frozen Contracts During Apply**: During apply, NEVER edit `specs/`, `design.md`, or `adrs/` (only tick `- [ ]` -> `- [x]` in `task.md`). Stop and ask the user if any contract artifact needs modification, then verify cross-artifact parity (`task.md`/`tasks.md` <-> `design.md` <-> `specs/` <-> `adrs/`) after any approved change.
- **Strict Scope Control (Question, Not Diff)**: Always inspect `git diff` hunk-by-hunk before ticking `- [x]` or committing. Anything outside the tasks (extra API/doc text, defensive guards, formatting/layout tweaks) goes to the user as a question, not into the diff.
- **Load Commit Skill Before Every Commit**: Explicitly load the repo's local `commit` skill (when present) and `nlp-commit` before every commit. Stage files explicitly by path (`git add <path>`). Never use `git add -A` or `git add .`.
- **Verifiable Browser Evidence**: When a task includes a browser check, record the concrete route/URL, checked UI element/selector and state assertions, console error count, and screenshot path (if captured) in the completion report.
