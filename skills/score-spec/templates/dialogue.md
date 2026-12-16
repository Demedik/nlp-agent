# Root-Cause Bug Investigation Log: `<task-id>`

> **Protocol**: Inter-agent handoff log for `<task-id>`.
> Participating agents (`Orchestrator`, `score-diagnose`, `score-remedy`) read this file before acting and append a compact round handoff after updating `diagnosis.md` or `remedy.md`.

## Bug Metadata
- **Bug ID**: `<task-id>`
- **Created**: `<YYYY-MM-DD>`
- **Current Round**: `1` (Default Max: `3` — ask user with a progress report if more rounds are needed)
- **Status**: `IN_PROGRESS`
- **Reported Bug Summary**: <1-3 sentences summarizing the bug report or failing behavior>

## Context & Constraints (from User & Repo)
- **Observed Problem**: <what is currently failing or behaving unexpectedly>
- **Expected Behavior**: <what the user expects to happen instead>
- **Figma Links**: <Figma URL(s) showing expected design/behavior, or `None`>
- **User Visual Assets (`./nlp-spec/changes/<task-id>/assets/`)**: <paths to bug screenshots or visual references saved in `./nlp-spec/changes/<task-id>/assets/`, or `None`>
- **Known Constraints / Scope**: <tech stack, boundaries, non-goals gathered during intake>
- **Relevant Codebase Context**: <key files, stack trace locations, or modules>

---

## Handoff Log

### [Round 1] Orchestrator -> Root-Cause Analyst (`score-diagnose`)
- **Context**: Initial kickoff for bug investigation `<task-id>`.
- **Goal**: Map observable symptoms, contrast boundaries, and optional browser evidence, then trace execution and git history backward to isolate the root cause, broken invariant, legacy invariants, and sibling vulnerabilities in `diagnosis.md`. Stay strictly in the problem space; do not propose premature fixes.
