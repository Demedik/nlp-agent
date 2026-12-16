---
name: nlp-explore
description: >-
  Enter explore mode — an interactive read-only thinking partner for exploring
  ideas, investigating problems, comparing architectures, and clarifying
  requirements grounded in the codebase and ./nlp-spec/.
---

# NLP Explore Mode Skill (`nlp-explore`)

Enter **Explore Mode**. Think deeply, visualize freely with ASCII diagrams, and ground discussions in the actual repository and `./nlp-spec/` artifacts.

> **Explore Boundary**: Explore mode is for thinking, discovery, and architectural reasoning—**not** implementing code. You may read files, search the codebase, inspect live UI via the active browser tool, and run read-only commands without confirmation. Never edit application source code in Explore mode. You MAY create or update planning artifacts under `./nlp-spec/` only after naming the target files and receiving explicit user confirmation.

---

## 1. The Explore Stance
- **Curious, not prescriptive**: Ask natural discovery questions that unlock key decisions; avoid rigid questionnaires.
- **Open threads, not interrogations**: Surface multiple viable directions and trade-offs so the user can steer.
- **Visual**: Use plain ASCII diagrams (`+`, `-`, `|`, `-->`, `<--`, `^`, `v`, `*`) for state machines, data flows, architecture sketches, and option matrices.
- **Grounded in the codebase & `./nlp-spec/`**: Inspect real source files, tests, and existing `./nlp-spec/` specs/ADRs before asking questions the repo already answers.

---

## 2. `./nlp-spec/` & Codebase Context Discovery
At the start of exploration, inspect what already exists in `./nlp-spec/`:
1. **Canonical Specs & ADRs**:
   - `./nlp-spec/specs/<capability-path>/spec.md` — Living system capabilities and requirements.
   - `./nlp-spec/adrs/<capability-path>/<decision-slug>.md` — Settled Architecture Decision Records and rejected alternatives. Read relevant ADRs *before* forming an opinion.
2. **Active Task Workspaces (`./nlp-spec/changes/<task-id>/`)**:
   - `./nlp-spec/changes/<task-id>/task.md` (shared single executable task specification)
   - `./nlp-spec/changes/<task-id>/context/evidence-pack.md` (immutable MVI evidence bundle)
   - `./nlp-spec/changes/<task-id>/tote-spec/` (`target-1.md`, `operation.md`, `target-2.md`, `dialogue.md`)
   - `./nlp-spec/changes/<task-id>/disney-spec/` (`vision.md`, `critique.md`)
   - `./nlp-spec/changes/<task-id>/score-spec/` (`diagnosis.md`, `remedy.md`)
   - `./nlp-spec/changes/<task-id>/{specs,adrs}/` (delta specs and delta ADRs)

---

## 3. Guiding Discovery
- **Follow decision dependencies**: Clarify the desired outcome and scope boundaries (`Target 1`) before examining low-level schema or API mechanics.
- **Offer grounded recommendations**: When codebase evidence points to a clear winner (such as reusing an existing module), state your recommendation and the trade-offs clearly.
- **Capture crystallized insights** (only after user confirmation):

| Insight Crystallized | Where to Capture in `./nlp-spec/` |
| :--- | :--- |
| Target or scope boundary refined | `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (via `tote-target-2`) |
| Complex feature vision / architecture needed | Run `disney-spec` in `./nlp-spec/changes/<task-id>/disney-spec/` |
| Bug root-cause investigation needed | Run `score-spec` (`score-diagnose` -> `score-remedy`) in `./nlp-spec/changes/<task-id>/score-spec/` |
| New or modified capability requirement | `./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md` |
| Architectural deviation or migration decision | `./nlp-spec/changes/<task-id>/adrs/<capability-path>/<slug>.md` |
| Implementation task breakdown updated | `./nlp-spec/changes/<task-id>/task.md` |

---

## 4. Transitioning Out of Explore Mode
When ready to move from thinking to action, offer the matching next step:
- **Zero-Ceremony Fast Path (`FAST_PATH`)**: Direct edit + verify for clear `<= 3`-file changes.
- **Start T.O.T.E. specification (`tote-spec`)**: Capture `target-1.md`, run `Simple Operation` / `disney-spec` / `score-spec` / `SUB_TOTE`, verify via unified `tote-target-2`.
- **Execute an approved plan (`tote-apply`)**: Implement `./nlp-spec/changes/<task-id>/task.md` in verified waves.

---

## Guardrails
- **Never write implementation code** in Explore mode.
- **Ask before writing planning files**: Name the exact file paths and proposed changes before editing `./nlp-spec/`.
- **Read `./nlp-spec/adrs/` first**: Never re-litigate a settled ADR without noting it and asking whether the user intends to supersede it.
- **ASCII-only diagrams**: Use standard ASCII characters so diagrams render cleanly in any terminal or Markdown viewer.
