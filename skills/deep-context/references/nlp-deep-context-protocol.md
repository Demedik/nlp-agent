# Deep Context Protocol: Impact Scan, Contract Audit & Single-Depth Execution

This reference defines the architecture of the **Deep Context (`deep-context`)** workflow inside `./nlp-spec/changes/<task-id>/context/deep/`.

---

## 1. End-to-End Flow (`Depth 1` Analysis -> Phase 2 Synthesizes -> Release Audit -> Exit)

To keep OpenCode, Claude Code, and Pi execution at **`Depth 1`** with zero redundant router or synthesis cold-starts:
1. **Orchestrator (`tote-heavy`)** invokes **Architecture Impact Scan (`deep-systems-thinking`)** and/or **Contract & Consumer Audit (`deep-meta-mirror`)** directly at `Depth 1` (either proactively or when a subagent returns `STATUS: NEEDS_DEEP_CONTEXT`).
2. Each subagent writes its specific analysis file inside `./nlp-spec/changes/<task-id>/context/deep/` and links it inside the main hub document `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`.
3. **Direct Implementer (`tote-simple-operation`)** (or the active Phase 2 path) reads `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` and its linked specific file(s) to **synthesize the specification or implementation** (`tote-spec/operation.md` or `task.md`).
4. **Release Auditor (`tote-target-2`)** checks the result against frozen `tote-spec/target-1.md` before Exit (`STATUS: CONGRUENT_EXIT` -> direct exit for `SIMPLE_OPERATION`, or `task.md` for planned tasks executed by `tote-apply`).

```text
  [`tote-heavy` or Subagent (`STATUS: NEEDS_DEEP_CONTEXT`)]
    │
    │ 1. `tote-heavy` (Depth 0) invokes 1 or both Deep Context subagents (Depth 1)
    ▼
  ┌─────────────────────────────────────────────────────────────────────────┐
  │ `./nlp-spec/changes/<task-id>/context/deep/`                                    │
  │   ┌───────────────────────────────┐   ┌───────────────────────────────┐ │
  │   │ ARCHITECTURE IMPACT SCAN      │   │ CONTRACT & CONSUMER AUDIT     │ │
  │   │ (`deep-systems-thinking`)     │──▶│ (`deep-meta-mirror`)          │ │
  │   │ Writes specific file:         │   │ Writes specific file:         │ │
  │   │ `systems-thinking.md` or      │   │ `meta-mirror.md` or           │ │
  │   │ `<sub-id>-systems-thinking.md`│   │ `<sub-id>-meta-mirror.md`     │ │
  │   └───────────────┬───────────────┘   └───────────────┬───────────────┘ │
  │                   └─────────────────┬─────────────────┘                 │
  │                                     ▼                                   │
  │   Main Index Document: `./nlp-spec/changes/<task-id>/context/deep/deep-context` │
  │   (Links to all specific files + minimal seams + `D1.x` clues)          │
  └─────────────────────────────────────┬───────────────────────────────────┘
                                        │
                                        ▼
  ┌─────────────────────────────────────────────────────────────────────────┐
  │ 2. Phase 2 (`tote-simple-operation` / `disney` / `score` / `subtote`)   │
  │    • Reads `context/deep/deep-context.md` & linked specific file(s)     │
  │    • Synthesizes result in `tote-spec/operation.md` or `task.md`        │
  └─────────────────────────────────────┬───────────────────────────────────┘
                                        │
                                        ▼
  ┌─────────────────────────────────────────────────────────────────────────┐
  │ 3. Release Auditor (`tote-target-2`) -> Exit                            │
  │    • Audits synthesized result against requirements (`target-1.md`)     │
  │    • Exits (`STATUS: CONGRUENT_EXIT`: direct for `SIMPLE_OPERATION`, or │
  │      `task.md` for planned tasks executed by `tote-apply`)              │
  └─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Rules

### Rule 1: One Main Document Linking to Specifics (`./nlp-spec/changes/<task-id>/context/deep/deep-context.md`)
- `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` is the single entry point for deep context in `<task-id>`.
- It contains a concise summary table with **clickable relative links** to every specific file in `./nlp-spec/changes/<task-id>/context/deep/` (`./systems-thinking.md`, `./meta-mirror.md`, `./<sub-task-id>-systems-thinking.md`, `./<sub-task-id>-meta-mirror.md`).
- Downstream agents read `deep-context.md` first and open only the linked specific file(s) relevant to their scope (MVI progressive disclosure).

### Rule 2: Sub-Task (`tote-subagent`) Writes Only to Its Own Specific File
- When a large task splits into child `tote-subagent` units (`<sub-task-id>`), each `<sub-task-id>` writes **only** to its own specific file(s) under `./nlp-spec/changes/<task-id>/context/deep/<sub-task-id>-systems-thinking.md` and/or `./nlp-spec/changes/<task-id>/context/deep/<sub-task-id>-meta-mirror.md`, and appends its link row to `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`.
- A child `tote-subagent` never overwrites the root `systems-thinking.md`, `meta-mirror.md`, or another sibling `<sub-task-id>`'s specific file.

### Rule 3: Anti-Overengineering Trigger Restriction
- Do not invoke `deep-systems-thinking` or `deep-meta-mirror` when `context-scout` MVI + direct `read`/`grep` already answers the question.
- Invoke `deep-systems-thinking` (`PILLAR_1_ONLY`) only for cross-module cascading side effects, hidden couplings, or minimal seam discovery.
- Invoke `deep-meta-mirror` (`PILLAR_2_ONLY`) only for module-vs-caller/UX contract friction or boundary fixes.
- Invoke both (`BOTH_PILLARS`) only when cross-module side effects and interface contract ambiguities intersect.
