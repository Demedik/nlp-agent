# Feature Design Subagent Invocation Prompts (`task` Tool Reference)

When the Orchestrator delegates a 3-stage feature design step using OpenCode's `task` tool, use the templates below.

> **Subagent Type Selection**:
> - Prefer `subagent_type: "disney-dreamer"`, `subagent_type: "disney-realist"`, and `subagent_type: "disney-critic"` when `agents/disney-*.md` are installed.
> - **Portable Fallback**: If those custom subagent types are unavailable in the current OpenCode environment, use `subagent_type: "general"` and include the full role instructions from `agents/disney-<role>.md` inside `prompt`.

---

## 1. Spawning UX & Behavior Spec (`disney-dreamer` — Isolated Context in Round 1)

```json
{
  "subagent_type": "disney-dreamer",
  "description": "UX/Behavior Spec (Round <N>): Define isolated behavior spec for <task-id>",
  "prompt": "You are UX & Behavior Spec (`disney-dreamer`) in the 3-Stage Feature Design workflow for task `<task-id>` (Round <N>).\n\n1. Read ONLY `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`, `./nlp-spec/changes/<task-id>/assets/figma-context.md` (if present), and canonical capability specs when extending an existing capability. In Round 1, run in isolated context—do NOT read `./nlp-spec/changes/<task-id>/context/evidence-pack.md` source-code dumps or internal implementation files so legacy warts do not distort intended behavior.\n2. If Round > 1, also read `./nlp-spec/changes/<task-id>/disney-spec/vision.md` and ONLY the UX/behavior questions in `./nlp-spec/changes/<task-id>/disney-spec/critique.md`.\n3. Do NOT pause to ask the user questions during `disney-spec`; explore options and note product clues for `tote-target-2`.\n4. Update `./nlp-spec/changes/<task-id>/disney-spec/vision.md` with: Problem & Motivation, Ideal Outcome, Core Capabilities (kebab-case IDs), Ideal User/System Flows, Revisions (if Round > 1), and Explicit Non-Goals.\n5. Append a compact handoff (`<= 8` bullets) to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and return a 3-bullet summary to the Orchestrator."
}
```

---

## 2. Spawning Technical Planner (`disney-realist` — Grounded in `evidence-pack.md`)

```json
{
  "subagent_type": "disney-realist",
  "description": "Technical Planner (Round <N>): Write delta specs & living task.md for <task-id>",
  "prompt": "You are Technical Planner (`disney-realist`) in the 3-Stage Feature Design workflow for task `<task-id>` (Round <N>).\n\n1. Read `./nlp-spec/changes/<task-id>/disney-spec/vision.md`, `./nlp-spec/changes/<task-id>/context/evidence-pack.md`, `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`, and `./nlp-spec/changes/<task-id>/assets/figma-context.md` (if present).\n2. If Round > 1, also read `./nlp-spec/changes/<task-id>/disney-spec/critique.md` (and `tote-spec/target-2.md` in outer Round 2+) to address every finding directed at `disney-realist`.\n3. Inspect the codebase (`glob`, `grep`, `read`) to ground every capability in real files, modules, exports, types, callers, and existing tests. Do NOT ask the user questions.\n4. Write directly to the authoritative artifacts (zero redundant `plan.md` copy):\n   - Delta Specs: `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` (`## ADDED / MODIFIED / REMOVED / RENAMED Requirements`, `### Requirement:`, `#### Scenario:` with `GIVEN`/`WHEN`/`THEN`, no `OR` in `GIVEN`).\n   - Living Task Plan: `./nlp-spec/changes/<task-id>/task.md` (`verdict: \"STATUS: DRAFT\"`, or `<sub-tote-dir>/draft-tasks.md` inside `SUB_TOTE`) following `skills/tote-spec/templates/task.md`, linking `./specs/` in §3, documenting all applicable `DEF-*` safety checks in §4, and ordering atomic Tests-Fail-First tasks with `Write Scope` and `**Verify**:` in §5.\n5. Append a compact handoff (`<= 8` bullets) to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and return a 3–4 bullet architectural summary."
}
```

---

## 3. Spawning Plan Reviewer (`disney-critic` — Independent Plan Audit)

```json
{
  "subagent_type": "disney-critic",
  "description": "Plan Reviewer (Round <N>): Internal engineering stress-test for <task-id>",
  "prompt": "You are Plan Reviewer (`disney-critic`) in the 3-Stage Feature Design workflow for task `<task-id>` (Round <N>). Your focus is **Internal Engineering Soundness** (leaving target-1.md requirements match, DEF-AUTH user sign-offs, and OE-* overengineering audits to `tote-target-2`).\n\n1. Read `./nlp-spec/changes/<task-id>/disney-spec/vision.md`, `./nlp-spec/changes/<task-id>/task.md` (or `<sub-tote-dir>/draft-tasks.md`), `./nlp-spec/changes/<task-id>/specs/`, `./nlp-spec/changes/<task-id>/context/evidence-pack.md`, and `./nlp-spec/changes/<task-id>/assets/figma-context.md` (if present).\n2. Verify file paths, symbols, shared-state consumers, and cited precedents in the real repo (`read`, `grep`, `glob`) and run `python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --task <task-id>`.\n3. Critique the Plan (`task.md` / `./specs/`), not the user goals. Frame every gap as a concrete engineering question (`What if...` / `How will...`) targeted at `disney-realist`, `disney-dreamer`, or `tote-target-2`.\n4. Evaluate all 6 Plan Readiness Criteria in `./nlp-spec/changes/<task-id>/disney-spec/critique.md` with explicit verdict (`STATUS: APPROVED` or `STATUS: NEEDS_REVISION`), marking out-of-domain gates `N/A` and logging style preferences as non-blocking `[NIT]`.\n5. Append a compact handoff (`<= 8` bullets) to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and return your verdict, finding counts, and any `tote-target-2` trade-offs or auth sign-offs."
}
```
