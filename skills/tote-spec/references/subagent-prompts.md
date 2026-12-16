# Orchestration Subagent Invocation Prompts (`task` Tool Reference)

When the Orchestrator (`tote-heavy`) delegates steps to subagents using OpenCode's `task` tool, use the payloads below.

> **Subagent Type Selection**:
> - Prefer `subagent_type: "context-scout"`, `subagent_type: "deep-systems-thinking"`, `subagent_type: "deep-meta-mirror"`, `subagent_type: "tote-target-1"`, `subagent_type: "tote-simple-operation"`, `subagent_type: "tote-subagent"`, `subagent_type: "tote-target-2"`, and `subagent_type: "report-agent"` when `agents/*.md` are installed.
> - **Portable Fallback**: If custom subagent types are unavailable in the current OpenCode environment, use `subagent_type: "general"` and include the role instructions from `agents/<role>.md` inside `prompt`.

---

## 0. Spawning Context & Docs Scout (`context-scout`) & Deep Context Subagents (`deep-systems-thinking`, `deep-meta-mirror`)

```json
{
  "subagent_type": "context-scout",
  "description": "Context & Docs Scout: Discover MVI, Vault playbooks & library docs for <task-id>",
  "prompt": "You are Context & Docs Scout (`context-scout`) for `<task-id>`.\n\n1. Check `./nlp-spec/context/navigation.md` and `./nlp-spec/context/standards/tooling.md` (`canonical_specs_root`, `spec_validate_cmd`, `local_vault_path`), plus `./nlp-spec/adrs/`.\n2. Glob `**/specs/**/spec.md` repo-wide (excluding `archive/` and active task dirs) and `grep` key feature terms across all matched spec files to surface conflicting requirements. Run read-only `git log -n 10 --oneline -- <affected-feature-dir> <canonical-spec-path>` and flag `STALE_CANONICAL_SPEC` if recently shipped behavior is missing from the canonical spec.\n3. If `local_vault_path` is configured in `tooling.md` (or `./nlp-spec/changes/<task-id>/symlink/vault` exists), run `python3 -I skills/add-context/scripts/spec-index.py --root <vault-path> --top 3 \"<task keywords>\"` to surface relevant past `modeling-excellence.md` playbooks and `outside-review.md` PR review lessons.\n4. Use `glob` and `grep` to locate exact source and test files affected by the request.\n5. Only if the task relies on third-party libraries: check installed versions in package manifests and query Context7 MCP or official docs for version-accurate API signatures.\n6. Do NOT edit files or ask the user questions. Return a prioritized MVI list (`CRITICAL`, `HIGH`, `MEDIUM`), any `STALE_CANONICAL_SPEC` or repo-wide spec conflict warnings, matching Local Vault playbooks, and any external API brief."
}
```

```json
{
  "subagent_type": "deep-systems-thinking",
  "description": "Deep Context: Architecture Impact Scan for <task-id>",
  "prompt": "You are Architecture Impact Scan (`deep-systems-thinking`) for `<task-id>`.\n\nFocus Question / Ambiguity: `<specific cascading side effect, coupling, D1.x item, or minimal seam>`\nSpecific Target File: `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>`\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and `target-1.md`, plus `./nlp-spec/specs/`, `./nlp-spec/adrs/`, and repository files (`read`, `grep`, `glob`, and read-only `git log` / `git blame`). Do NOT spawn subagents, edit source code, or ask the user questions.\n2. Write your specific file `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>` (following `skills/deep-context/templates/systems-thinking.md`) and link it inside `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` (following `skills/deep-context/templates/deep-context.md`).\n3. Append your `[Deep Context — Impact Scan]` entry to `tote-spec/dialogue.md` and return a 3-bullet summary."
}
```

```json
{
  "subagent_type": "deep-meta-mirror",
  "description": "Deep Context: Contract & Consumer Audit for <task-id>",
  "prompt": "You are Contract & Consumer Audit (`deep-meta-mirror`) for `<task-id>`.\n\nFocus Question / Ambiguity: `<specific contract friction, caller mismatch, user-intent ambiguity, or D1.x item>`\nSpecific Target File: `./nlp-spec/changes/<task-id>/context/deep/<meta-mirror.md | <sub-task-id>-meta-mirror.md>`\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`, `target-1.md`, and (if Impact Scan ran) `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>`. Do NOT spawn subagents, edit source code, or ask the user questions.\n2. Run the 4-part Interface Friction Analysis (`Module Internals`, `User UX & Callers/Consumers`, `Contract Mismatches`, `Proposed Boundary Fix`), write your specific file `./nlp-spec/changes/<task-id>/context/deep/<meta-mirror.md | <sub-task-id>-meta-mirror.md>` (following `skills/deep-context/templates/meta-mirror.md`), and link it inside `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`.\n3. Append your `[Deep Context — Contract Audit]` entry to `tote-spec/dialogue.md` and return a 3-bullet summary."
}
```

---

## 1. Spawning Requirements Brief (`tote-target-1`)

```json
{
  "subagent_type": "tote-target-1",
  "description": "Requirements Brief: Lock Acceptance Criteria & Scope for <task-id>",
  "prompt": "You are Requirements Brief (`tote-target-1`) for `<task-id>`.\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` to see the user's initial request, Figma links, `./nlp-spec/changes/<task-id>/assets/` images, `context-scout` MVI paths, and any user answers to clarifying questions.\n2. Explore relevant repository files (`read`, `grep`, `glob`) first: if a question can be answered by exploring the codebase, answer it from the codebase instead of asking the user.\n3. Run the Ambiguity Check (Missing Metrics, Unbounded Rules, Vague Goals) and form **Acceptance Criteria & Scope** (Expected Behavior, Affected Modules & Triggers, Write Scope & Existing Helpers, Testable Verification Criteria `T1.1..T1.N`, and Regression / Anti-Overengineering Guardrails):\n   - If enough information exists (or all prior questions have been answered or marked `\"Don't know\"`), set `Status: ACTIVE` in `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`.\n   - If critical information is missing and cannot be answered from the codebase, set `Status: NEEDS_T1_GRILLING` and write branch-by-branch **Clarifying Questions** in `target-1.md`. For each question, provide a **Recommended Answer** (`(Recommended) ...`) and an explicit **`\"Don't know\"` option** (to defer to Release Audit with codebase clues).\n   - For any question where the user answered `\"Don't know\"`, record it as `D1.x` under `Deferred Questions` with a provisional assumption so Phase 2 can investigate it.\n4. Write `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (`<= 60` lines) capturing Scope, `T1.x` criteria, `D1.x` items, Regression & Anti-Overengineering Guardrails, Recommended Path (`SIMPLE_OPERATION`, `DISNEY_SPEC`, `SCORE_SPEC`, or `SUB_TOTE`), and Sub-Task Split Plan (`<sub-task-id>` slices when `SUB_TOTE`).\n5. Append your `[Round 1] Requirements Brief (target-1) -> Orchestrator & Phase 2` handoff block to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`.\n6. Return the status (`STATUS: ACTIVE` or `STATUS: NEEDS_T1_GRILLING`), recommended path, and a summary of acceptance criteria, clarifying questions, or `D1.x` items."
}
```

---

## 2A. Spawning Direct Implementer (`tote-simple-operation`)

```json
{
  "subagent_type": "tote-simple-operation",
  "description": "Direct Implementer (Round <N>): Implementation, delta spec & D1.x clues for <task-id>",
  "prompt": "You are Direct Implementer (`tote-simple-operation`) for `<task-id>` (Round <N>, Mode: `<DIRECT_APPLY | SPEC_ONLY>`).\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`.\n2. If Round > 1, also read `./nlp-spec/changes/<task-id>/tote-spec/target-2.md` to see how `target-1.md` was updated or what gaps/overengineering must be resolved.\n3. Execute according to `Mode`:\n   - **`DIRECT_APPLY`** (Depth 0 default): Inspect the codebase (`read`, `grep`, `glob`), implement the straightforward change directly in the affected source and test files, and run the scoped verification, test, or browser UI check. Write only the delta spec for this change at `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`.\n   - **`SPEC_ONLY`** (mandatory inside `SUB_TOTE`): Do **NOT** edit any application source or test files. Inspect the codebase read-only and document the lean solution, exact file impact map, and delta spec requirements inside `<sub-tote-dir>/tote-spec/operation.md`.\n   Do NOT create git commits and do NOT ask the user questions directly; investigate any `D1.x` (`\"Don't know\"`) items from `target-1.md` and log concrete codebase clues, options, and recommended answers for `tote-target-2`.\n4. Update `operation.md` (including YAML frontmatter) and append your `[Round <N>] Direct Implementer (tote-simple-operation) -> Release Auditor & Orchestrator` handoff block to `dialogue.md`.\n5. Return a 3-bullet summary of the result, delta spec/impact map, and any clues gathered for `tote-target-2`."
}
```

---

## 2B. Spawning Sub-Task Orchestrator (`tote-subagent`)

```json
{
  "subagent_type": "tote-subagent",
  "description": "Sub-Task Orchestrator (<sub-task-id>, Depth <D>): Child planning loop for <task-id>",
  "prompt": "You are Sub-Task Orchestrator (`tote-subagent`) executing the split sub-task `<sub-task-id>` (Depth `<D>`, Max Depth `2`) inside `<sub-tote-dir>/` (e.g., `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/`).\n\n1. Read the parent `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (plus the Release Audit in `target-2.md` if Round > 1) to see your assigned `T1.x` criteria, `D1.x` deferred items, locked shared inter-module interface contract, Figma links, and `./nlp-spec/changes/<task-id>/assets/` references.\n2. Run a planning-only child loop inside your own `<sub-tote-dir>/` (using `<sub-tote-dir>/tote-spec/dialogue.md` and `<sub-tote-dir>/` artifacts exclusively, without editing the parent `tote-spec/dialogue.md` or pausing to ask the user questions directly):\n   - **Child Brief**: Explore the codebase first (`read`, `grep`, `glob`). Write `<sub-tote-dir>/tote-spec/target-1.md` (`Status: ACTIVE`). Record any remaining ambiguities as child `D1.x` items with provisional assumptions, and select the child path (`SIMPLE_OPERATION`, `DISNEY_SPEC`, `SCORE_SPEC`, or recursive `SUB_TOTE` if `Depth < 2`).\n   - **Child Plan**: Execute the selected child path inside `<sub-tote-dir>/` and gather concrete codebase clues for all assigned parent and child `D1.x` items.\n   - **Child Audit**: Audit the child result against `<sub-tote-dir>/tote-spec/target-1.md` in `<sub-tote-dir>/tote-spec/target-2.md` (looping up to 3 internal rounds to fix any `[MISSING]`, `[MISMATCH]`, or `[OVERENGINEERED]` gaps). Auto-resolve `D1.x` items with only one valid codebase answer. Package any doubts, remaining `D1.x` items, or trade-offs with Codebase Clues, Options, and Recommended Answers to bubble up to the parent `tote-target-2`.\n   - **Child Exit**: Synthesize `<sub-tote-dir>/draft-tasks.md` and mark your own `<sub-tote-dir>/tote-spec/dialogue.md` as `COMPLETED`.\n3. Return `<sub-tote-dir>/draft-tasks.md`, the child path used, covered parent `T1.x` criteria, and any bubbled audit doubts, `D1.x` clues, or trade-offs to the parent Orchestrator for `tote-target-2`."
}
```

---

## 3. Spawning Release Auditor (`tote-target-2`, `subagent: deny`) — Requirements Match, Independent Regression Audit & Exit Gate

```json
{
  "subagent_type": "tote-target-2",
  "description": "Release Audit (Round <N>, <SCOPE>): Requirements match, regression & OE hunt for <task-id>",
  "prompt": "You are leaf-level Release Auditor (`tote-target-2`, `subagent: deny`) for `<task-id>` (Round <N>, Scope: `<PLAN | CODE | PLAN_AND_CODE>`).\n\n1. **Ticket-First Blind Pass (`PLAN` Scope)**: Read `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (verbatim user request & ticket ACs), the **full canonical capability specs** (`canonical_specs_root`) for every touched capability, and settled `./nlp-spec/adrs/` **BEFORE reading `task.md` §4**. Trace each ticket AC against the real repo and ADRs independently, then read `./nlp-spec/changes/<task-id>/context/evidence-pack.md` (if present), `./nlp-spec/changes/<task-id>/assets/figma-context.md` (if present), and `skills/tote-spec/references/review-gates.md` (plus `skills/tote-spec/references/ui-design-checklist.md` ONLY for UI/Figma tasks).\n2. Inspect the artifacts under review using your independent audit scope:\n   - For `PLAN` or `PLAN_AND_CODE`: Read living `task.md` (`STATUS: DRAFT` / `CRITIQUE_APPROVED`), `subtotes-spec/<sub-task-id>/draft-tasks.md` (if `SUB_TOTE`), `operation.md`, `disney-spec/critique.md`, `score-spec/{diagnosis,remedy}.md`, and `./nlp-spec/changes/<task-id>/{specs,adrs}/`. Re-verify the `file:line`/ADR premise behind every recorded user decision (`DEF-AC`). For `DISNEY_SPEC` where `disney-critic` already passed internal gates, focus on requirements/AC match vs `target-1.md`, `D1.x`/`DEF-AUTH`, `DEF-SPEC`, and `OE-*` without duplicating internal review unless contradictions appear. For `SCORE_SPEC`, perform the independent Regression & Anti-Masking audit against `diagnosis.md`.\n   - For `CODE` or `PLAN_AND_CODE`: Run `git status --short` (before/after tests), `git diff`, **execute scoped build/lint/test commands yourself**, inspect modified files, and when UI changed with Figma/assets present, verify live rendered UI (DOM/computed styles + screenshots) via the active browser tool against `figma-context.md`.\n3. Run `python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --check-budgets --task <task-id>` (plus `ste-lint.py` when repo uses STE, and confirm any configured `spec_validate_cmd` passes). Update `target-1.md` (`v<M>`) first if new user decisions were logged or `D1.x` was factually resolved.\n4. Run **Hunt A** (all 8 applicable gates in `review-gates.md`; mark out-of-domain gates `N/A`; zero self-waivers on confirmed `[BLOCKER]` defects; log style nits as non-blocking `[NIT]`) and **Hunt B** (concrete `OE-1..OE-K` overengineering with a viable simpler alternative).\n5. Write a **compact pointer-only** `./nlp-spec/changes/<task-id>/tote-spec/target-2.md` (`<= 80` lines target; reference `T1.x` by ID) with Verdict (`STATUS: CONGRUENT_EXIT` ONLY if criteria match, zero open doubts/auth sign-offs, `defect_count == 0`, AND `overengineering_proof_count == 0`).\n6. Append a compact handoff (`<= 8` bullet lines) to `tote-spec/dialogue.md` and return Verdict, Scope, Deterministic Check Results, Defect/OE counts, user doubts/auth sign-offs, and next-round directives."
}
```

---

## 4. Spawning User Report Subagent (`report-agent` — Optional, Only When User Asked)

> **Optional Rule**: Spawn `report-agent` only when the user explicitly requests a task or work report.

```json
{
  "subagent_type": "report-agent",
  "description": "User Report: Write high-level report md doc(s) for <task-id>",
  "prompt": "You are User Report Subagent (`report-agent`) for `<task-id>`.\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`, `./nlp-spec/changes/<task-id>/tote-spec/target-2.md`, `./nlp-spec/changes/<task-id>/task.md`, and `./nlp-spec/changes/<task-id>/tote-spec/operation.md` (if present).\n2. Count completed (`- [x]`) and incomplete (`- [ ]`) tasks in `./nlp-spec/changes/<task-id>/task.md` (or `operation.md`).\n3. Write `./nlp-spec/changes/<task-id>/report.md` (following `skills/tote-spec/templates/report.md`): a single high-level task report without low-level code details, line numbers, or checklists.\n4. Check whether any tasks are completed (`- [x]`):\n   - If `0` tasks are completed: keep only `./nlp-spec/changes/<task-id>/report.md` (do NOT create `work-report.md`).\n   - If `>= 1` task is completed: also write `./nlp-spec/changes/<task-id>/work-report.md` (following `skills/tote-spec/templates/work-report.md`) with the status of completion (`COMPLETED` or `PARTIALLY_COMPLETED`, `<completed>/<total>`) and a high-level work report.\n5. Append your `[Report] User Report Subagent (report-agent)` entry to `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` (if present) and return the generated report path(s) and completion status."
}
```
