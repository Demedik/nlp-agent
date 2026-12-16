# Feature Design Log: `<task-id>`

> **Protocol**: Inter-agent handoff log for `<task-id>`.
> Participating agents (`Orchestrator`, `disney-dreamer`, `disney-realist`, `disney-critic`) read this file before acting and append a compact round handoff after updating `vision.md`, `task.md`, or `critique.md`.

## Task Metadata
- **Task ID**: `<task-id>`
- **Created**: `<YYYY-MM-DD>`
- **Current Round**: `1` (Default Max: `3` — ask user with a progress report if more rounds are needed)
- **Status**: `IN_PROGRESS`
- **User Goal Summary**: <1-3 sentences summarizing the clarified user request>

## Constraints & Context (from User & Repo)
- **Primary Objective**: <what the user wants to accomplish>
- **Figma Links**: <Figma URL(s) provided by user, or `None`>
- **User Visual Assets (`./nlp-spec/changes/<task-id>/assets/`)**: <paths to user-provided images/mockups in `./nlp-spec/changes/<task-id>/assets/`, or `None`>
- **Known Constraints / Preferences**: <tech stack, boundaries, non-goals gathered during intake>
- **Relevant Codebase Context**: <key files, existing modules, or canonical `./nlp-spec/` context>

---

## Handoff Log

### [Round 1] Orchestrator -> UX & Behavior Spec (`disney-dreamer`)
- **Context**: Initial kickoff for `<task-id>`.
- **Goal**: Define Problem & Motivation, Ideal Outcome, Core Capabilities, Ideal Flows, and Explicit Non-Goals in `vision.md`. Stay in isolated context (no implementation code reads in Round 1), anchored to `target-1.md`.
