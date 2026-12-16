---
task_id: "<task-id>"
target_version: "v1"
status: "<ACTIVE | NEEDS_T1_GRILLING>"
strategy: "<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>"
---

# Requirements Brief (target-1 — Acceptance Criteria & Scope): `<task-id>`

> **Initial Owner**: Orchestrator (`tote-heavy` at Depth 0) / `tote-target-1` (`SUB_TOTE`) | **Revision Updater**: `tote-target-2`
> **Size Budget (`<= 60` lines target)**: Concise scope bullets only—no codebase dumps or duplicated spec prose.
> **Target Version**: `v1` | **Status**: `<ACTIVE | NEEDS_T1_GRILLING>` | **Recommended Path**: `<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>`

## 1. Original User Request & Scope
- **Original User Message (Verbatim)**: <exact verbatim user message as asked first>
- **User Prompt Summary**: <faithful summary of what the user asked first>
- **Core Intent**: <why the user wants this and what problem it solves>
- **Expected Behavior**: <what the system shall do in concrete behavioral terms>
- **Affected Modules, Triggers & Inputs/Outputs**: <specific modules, triggers, runtime conditions, inputs, and outputs>
- **Write Scope & Existing Helpers**: <existing repository helpers, patterns, and write-scope boundaries>
- **Figma Links**: <exact Figma design URL(s) from the user request, or `None`>
- **Visual Assets (`./nlp-spec/changes/<task-id>/assets/`)**: <list of user-provided images/screenshots stored in `./nlp-spec/changes/<task-id>/assets/` until task completion, or `None`>

## 2. Acceptance Criteria (`T1.1..T1.N` — Testable Verification Criteria)
<!-- Concrete, numbered, testable criteria proving the task is complete. tote-target-2 verifies the output against these items. -->
- **`T1.1`**: <Specific testable acceptance criterion 1>
- **`T1.2`**: <Specific testable acceptance criterion 2>

## 3. Clarifying Questions & Deferred `"Don't Know"` Items
<!-- Adapted from mattpocock/skills (grill-me, MIT). Ask only if the prompt + codebase lack sufficient information to lock scope. -->
### Open Clarifying Questions (When `Status: NEEDS_T1_GRILLING`)
- *None (sufficient information in prompt and codebase to lock acceptance criteria).*
<!-- Example when Status == NEEDS_T1_GRILLING:
- **Q1 (<Decision Branch>)**: <Question that cannot be answered from the codebase>
  - **Recommended Answer**: `(Recommended) <Codebase-grounded recommendation>`
  - **Defer Option**: `"Don't know" (Defer to Release Audit after Phase 2 gathers codebase clues)`
-->

### Deferred Questions (`D1.x` — User Answered `"Don't Know"` -> Codebase Clues -> Release Audit)
- *None.*
<!-- Example when user answers "Don't know":
- **`D1.1`**: <Question deferred by user>
  - **Provisional Assumption**: <Working default used during Phase 2>
  - **Clues Required for `tote-target-2`**: <What codebase evidence, options, or trade-offs Phase 2 must gather>
-->

## 4. Regression & Anti-Overengineering Guardrails
<!-- Explicit boundaries so Phase 2 preserves working behavior and does not overcomplicate the solution. -->
- **Preserved Invariants & Side-Effect Guardrails**: <Existing working behaviors and caller contracts that must remain intact>
- **Keep Simple**: <What must remain direct and minimal>
- **Out of Scope**: <Unrequested features or refactors to avoid>

## 5. Complexity Assessment, Path Routing & Sub-Task Split Plan
- **Recommended Path**: `<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>`
- **Rationale**: <Why this task fits `SIMPLE_OPERATION`, `DISNEY_SPEC`, `SCORE_SPEC`, or `SUB_TOTE`, referencing real repository files>
- **Sub-Task Split Plan (When `SUB_TOTE`)**: `<None | Ordered/parallel sub-task IDs under ./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/ mapped to T1.x criteria, D1.x items, and child path (SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE)>`

## 6. Revision History (Updated by `tote-target-2` Based on User Decisions)
- **`v1`**: Initial Requirements Brief locked before Phase 2.
<!-- When tote-target-2 receives user decisions or resolves D1.x items, it updates Sections 1-4 above and logs `v2`, `v3`, etc. here. -->
