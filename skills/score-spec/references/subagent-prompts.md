# Bug Investigation Subagent Invocation Prompts (`task` Tool Reference)

When the Orchestrator delegates a bug-investigation stage using the `task` tool, use the payloads below.

> **Subagent Type Selection**:
> - Prefer `subagent_type: "score-diagnose"` and `subagent_type: "score-remedy"` when `agents/score-*.md` are installed.
> - **Portable Fallback**: If custom subagent types are unavailable in the current environment, use `subagent_type: "general"` and include the full role instructions from `agents/score-diagnose.md` or `agents/score-remedy.md` inside `prompt`.

---

## 1. Spawning Root-Cause Analyst (`score-diagnose`)

```json
{
  "subagent_type": "score-diagnose",
  "description": "Root-Cause Analysis (Round <N>): Map symptoms & trace root cause for <task-id>",
  "prompt": "You are Root-Cause Analyst (`score-diagnose`) for `<task-id>` (Round <N>).\n\n1. Read `./nlp-spec/changes/<task-id>/context/evidence-pack.md` and `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (including any `D1.x` `\"Don't know\"` items).\n2. If Round > 1, also read `./nlp-spec/changes/<task-id>/score-spec/diagnosis.md` and `./nlp-spec/changes/<task-id>/score-spec/remedy.md` to review any diagnostic gaps.\n3. Inspect the repository (`read`, `grep`, `glob`, and read-only `git log` / `git blame` / `git show`). For UI symptoms when a browser tool is active, capture DOM/console/screenshots once into `./nlp-spec/changes/<task-id>/assets/browser-context.md` and `./nlp-spec/changes/<task-id>/assets/`. Run a Legacy Invariant Check on awkward legacy code before proposing removal. Stay strictly in the problem space—do NOT propose premature code patches and do NOT ask the user questions.\n4. Update `./nlp-spec/changes/<task-id>/score-spec/diagnosis.md` with:\n   - **Part 1 — Observable Symptoms**: Failure summary, concrete evidence, deterministic reproduction scenario (`GIVEN`/`WHEN`/`OBSERVED` vs `EXPECTED`), contrast & boundary analysis, and codebase symptom surface.\n   - **Part 2 — Root Cause Analysis**: Root cause statement, step-by-step causal chain (citing real files, symbols, and lines), broken invariant / flawed assumption, preserved legacy invariants, sibling & secondary vulnerability scan, and why existing safeguards & tests missed it.\n   - **Part 3 — Diagnostic Clues for `D1.x` & Release Audit (`tote-target-2`)**.\n5. Append a compact handoff (`<= 8` bullets) to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and return a 3-bullet summary of the symptom boundary, root cause, and sibling risks."
}
```

---

## 2. Spawning Fix Planner (`score-remedy`, Independent Regression Audit in `tote-target-2`)

```json
{
  "subagent_type": "score-remedy",
  "description": "Fix Planner (Round <N>): Design root-cause fix & write task.md for <task-id>",
  "prompt": "You are Fix Planner (`score-remedy`) for `<task-id>` (Round <N>). You own restored invariants, delta specs, and the minimal root-cause fix plan; independent Regression & Anti-Masking sign-off runs separately in fresh-context `tote-target-2`.\n\n1. Read `./nlp-spec/changes/<task-id>/score-spec/diagnosis.md`, `./nlp-spec/changes/<task-id>/context/evidence-pack.md`, and `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`.\n2. If Round > 1, also read `./nlp-spec/changes/<task-id>/score-spec/remedy.md` and `tote-spec/target-2.md` to address prior findings.\n3. Inspect the actual repository (`read`, `grep`, `glob`) to reuse existing utilities, verify all referenced symbols and callers, and document caller-impact self-checks. Do NOT ask the user questions.\n4. Update:\n   - `./nlp-spec/changes/<task-id>/score-spec/remedy.md` (`STATUS: READY_FOR_ECOLOGY_AUDIT` | `STATUS: NEEDS_DIAGNOSIS_REVISION`): Restored invariants, cure-vs-masking rationale & rejected symptom-masking alternatives, caller-impact notes, any `score-diagnose` gaps, and `D1.x` clues/trade-offs for `tote-target-2`.\n   - `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`: Authoritative delta specs (`GIVEN`/`WHEN`/`THEN`, no `OR` in `GIVEN`).\n   - `./nlp-spec/changes/<task-id>/task.md` (`verdict: \"STATUS: DRAFT\"`, or `<sub-tote-dir>/draft-tasks.md` in `SUB_TOTE`): Single living bugfix plan linking `./specs/` in §3 with atomic Tests-Fail-First tasks and `**Verify**:` in §5.\n5. Append a compact handoff (`<= 8` bullets) to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and return your Status, whether `score-diagnose` needs another pass, and any `tote-target-2` trade-offs."
}
```
