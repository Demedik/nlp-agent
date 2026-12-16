---
name: deep-context
description: >-
  Use this skill to run Deep Context analysis at Depth 1 inside
  ./nlp-spec/changes/<task-id>/context/deep/ using deep-systems-thinking
  (Architecture Impact Scan) and deep-meta-mirror (Contract & Consumer Audit).
  Writes one main index document (deep-context.md) with links to specific files.
---

# Deep Context Skill (`deep-context`)

You are the **Orchestrator (`tote-heavy`)** coordinating the **Deep Context** workflow inside `./nlp-spec/changes/<task-id>/context/deep/` at **`Depth 1`**.

When you (`tote-heavy`) or any subagent (`STATUS: NEEDS_DEEP_CONTEXT`) need deeper architectural or contract analysis beyond surface MVI (`context-scout`), invoke one or both **Deep Context Subagents** at **`Depth 1`**:
1. **Architecture Impact Scan (`deep-systems-thinking`)**: Builds a 5-layer System Impact Map, traces cascading side effects and safety guards, uncovers hidden couplings and git history, and pinpoints minimal intervention seams (`<file>:<start>-<end>`).
2. **Contract & Consumer Audit (`deep-meta-mirror`)**: Runs a 4-part Interface Friction Analysis across **Module Internals**, **User UX & Callers/Consumers**, **Contract Mismatches**, and a **Proposed Boundary Fix**.

After the Deep Context subagent(s) populate `./nlp-spec/changes/<task-id>/context/deep/`:
- **Direct Implementer (`tote-simple-operation`)** (or the active Phase 2 path: `disney-spec`, `score-spec`, `tote-subagent`) reads `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` (and its linked specific files) and **synthesizes the specification or implementation** (`tote-spec/operation.md` or `task.md`).
- **Release Auditor (`tote-target-2`)** checks the result against frozen `tote-spec/target-1.md` before Exit (`STATUS: CONGRUENT_EXIT` -> direct exit for `SIMPLE_OPERATION`, or single-spec `task.md` for planned tasks executed by `tote-apply`).

For rules on the `./nlp-spec/changes/<task-id>/context/deep/` index-and-specifics architecture, `tote-subagent` specific-file isolation, and the anti-overengineering trigger restriction, read [nlp-deep-context-protocol.md](./references/nlp-deep-context-protocol.md).
For exact `task` tool payloads to invoke `deep-systems-thinking` and `deep-meta-mirror`, read [subagent-prompts.md](./references/subagent-prompts.md).

---

## 1. Anti-Overengineering Trigger Restriction (When NOT to Invoke Deep Context)

- **DO NOT invoke Deep Context** on straightforward, single-file, or obvious tasks where `context-scout` MVI + direct `read`/`grep` already answers the question.
- **ONLY invoke Deep Context** when at least one of these conditions holds:
  1. **Cross-Module / Side-Effect Complexity (`PILLAR_1_ONLY` -> `deep-systems-thinking`)**: Cross-module cascading side effects, cyclic dependencies, hidden state or lifecycle couplings, or an unclear minimal intervention seam cannot be resolved from surface MVI.
  2. **Contract / Consumer Friction (`PILLAR_2_ONLY` -> `deep-meta-mirror`)**: Conflicting expectations or contract mismatches exist between module internals, user UX, and upstream callers or downstream consumers.
  3. **Combined Impact & Contract Ambiguity (`BOTH_PILLARS` -> `deep-systems-thinking` then `deep-meta-mirror`)**: Both multi-module side effects and interface contract ambiguities intersect (or a `D1.x` / `[BETTER_REALIZATION]` doubt requires both).

---

## 2. Directory Architecture (`./nlp-spec/changes/<task-id>/context/deep/`)

All Deep Context files for `<task-id>` live in `./nlp-spec/changes/<task-id>/context/deep/` with **one main document (`deep-context.md`) that links to specific files**:

```text
./nlp-spec/changes/<task-id>/context/deep/
├── deep-context.md                         # Main index & summary document with links to all specifics
├── systems-thinking.md                     # Architecture Impact Scan for the main task
├── meta-mirror.md                          # Contract & Consumer Audit for the main task
├── <sub-task-id>-systems-thinking.md       # Impact Scan written ONLY by child tote-subagent (<sub-task-id>)
└── <sub-task-id>-meta-mirror.md            # Contract Audit written ONLY by child tote-subagent (<sub-task-id>)
```

> **Sub-Task (`tote-subagent`) Specific-File Isolation Rule**: A child `tote-subagent` (`<sub-task-id>`) writes **only** to its own specific file(s) (`<sub-task-id>-systems-thinking.md` and/or `<sub-task-id>-meta-mirror.md`) in `./nlp-spec/changes/<task-id>/context/deep/` and links them in `deep-context.md`.

---

## 3. Step-by-Step Workflow (`Depth 1` -> Phase 2 Synthesizes -> Release Audit -> Exit)

### Step 1: Initialize `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` & Select Mode
1. When `tote-heavy` or a subagent (`STATUS: NEEDS_DEEP_CONTEXT`) identifies a deep-context gap that passes the **Anti-Overengineering Trigger Restriction**, create `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` from [templates/deep-context.md](./templates/deep-context.md) if it does not exist yet.
2. Select the leanest mode:
   - `PILLAR_1_ONLY` (`deep-systems-thinking`)
   - `PILLAR_2_ONLY` (`deep-meta-mirror`)
   - `BOTH_PILLARS` (`deep-systems-thinking` -> `deep-meta-mirror`)

### Step 2: Invoke Selected Subagent(s) at `Depth 1`
- **If `PILLAR_1_ONLY` or `BOTH_PILLARS`**:
  - Spawn `deep-systems-thinking` via the `task` tool.
  - It writes `./nlp-spec/changes/<task-id>/context/deep/systems-thinking.md` (or `<sub-task-id>-systems-thinking.md`) from [templates/systems-thinking.md](./templates/systems-thinking.md) and links it in `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`.
- **If `PILLAR_2_ONLY` or `BOTH_PILLARS`**:
  - Spawn `deep-meta-mirror` via the `task` tool.
  - It writes `./nlp-spec/changes/<task-id>/context/deep/meta-mirror.md` (or `<sub-task-id>-meta-mirror.md`) from [templates/meta-mirror.md](./templates/meta-mirror.md) and links it in `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`.

### Step 3: Phase 2 Synthesizes -> Release Audit Checks -> Exit
1. **Phase 2 Synthesizes**: Pass `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` to **`tote-simple-operation`** (or the active Phase 2 path: `disney-spec`, `score-spec`, `tote-subagent`, or `tote-target-1` if requested during scoping). It follows the links in `deep-context.md` to the relevant specific file(s) and synthesizes the result in `tote-spec/operation.md` (or `task.md`).
2. **Release Audit**: Spawn **`tote-target-2`** to audit the synthesized result (and any `D1.x` clues from `context/deep/deep-context.md`) against frozen `tote-spec/target-1.md`.
3. **Exit**: When approved (`STATUS: CONGRUENT_EXIT`), exit directly for `SIMPLE_OPERATION`. For a planned task (`DISNEY_SPEC`, `SCORE_SPEC`, or `SUB_TOTE`), promote `./nlp-spec/changes/<task-id>/task.md` (plus delta `./nlp-spec/changes/<task-id>/specs/` if applicable) for direct execution by `tote-apply`.
