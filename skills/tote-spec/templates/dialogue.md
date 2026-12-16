# Task Orchestration Log: `<task-id>`

> **Protocol**: This file is the outer handoff log for `<task-id>` inside `./nlp-spec/changes/<task-id>/tote-spec/`.
> Every participating agent MUST read this file before acting and append a **compact** handoff (`<= 8` bullet lines—link to `target-1.md`, `operation.md`, `target-2.md`, or `task.md` instead of repeating full tables or criteria) to keep multi-round context lean.

## Task Metadata
- **Task ID**: `<task-id>`
- **Created**: `<YYYY-MM-DD>`
- **Current Round**: `1` (Default Max: `3` — ask user with a progress report if more rounds are needed)
- **Status**: `IN_PROGRESS`
- **Selected Path**: `PENDING_TARGET_1` (`SIMPLE_OPERATION` | `DISNEY_SPEC` | `SCORE_SPEC` | `SUB_TOTE`)

## Raw User Request & Initial Context
- **Original User Prompt**: <exact user request>
- **Figma Links**: <Figma URL(s) provided by user, or `None`>
- **User Visual Assets (`./nlp-spec/changes/<task-id>/assets/`)**: <paths to user-provided images/screenshots saved in `./nlp-spec/changes/<task-id>/assets/`, or `None`>
- **Relevant Codebase Context**: <key files or context noted by Orchestrator>

---

## Handoff Log

### [Round 1] Orchestrator -> Requirements Brief (`target-1.md`)
- **Context**: Initial task intake for `<task-id>`.
- **Goal**: Form frozen Acceptance Criteria & Scope in `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (`T1.1..T1.N`), set regression and anti-overengineering guardrails, and select the execution path (`SIMPLE_OPERATION`, `DISNEY_SPEC`, `SCORE_SPEC`, or `SUB_TOTE`).
