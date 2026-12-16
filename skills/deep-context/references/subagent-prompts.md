# Deep Context Subagent Invocation Prompts (`task` Tool Reference)

When **Orchestrator (`tote-heavy`)** invokes `deep-systems-thinking` (Architecture Impact Scan) and/or `deep-meta-mirror` (Contract & Consumer Audit) at **`Depth 1`** using OpenCode's `task` tool, use the templates below.

> **Subagent Type Selection**:
> - Prefer `subagent_type: "deep-systems-thinking"` and `subagent_type: "deep-meta-mirror"` when `agents/deep-*.md` are installed.
> - **Portable Fallback**: If custom subagent types are unavailable in the current OpenCode environment, use `subagent_type: "general"` and include the full role instructions from `agents/deep-*.md` inside `prompt`.

---

## 1. Spawning Architecture Impact Scan (`deep-systems-thinking`)

```json
{
  "subagent_type": "deep-systems-thinking",
  "description": "Deep Context: Architecture Impact Scan for <task-id> (<scope-or-sub-task-id>)",
  "prompt": "You are Architecture Impact Scan (`deep-systems-thinking`) for `<task-id>`.\n\nFocus Question / Ambiguity: `<specific cascading side effect, coupling, D1.x item, or minimal seam to analyze>`\nSpecific Target File: `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>`\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md` and `./nlp-spec/changes/<task-id>/tote-spec/target-1.md` (plus `<sub-tote-dir>/tote-spec/target-1.md` if scoped to `<sub-task-id>`).\n2. Check `./nlp-spec/context/navigation.md`, `./nlp-spec/specs/`, and `./nlp-spec/adrs/` (using `spec-index.py` when helpful), and trace the repository using `read`, `grep`, `glob`, and read-only git commands (`git log`, `git blame`, `git show`). Do NOT spawn subagents, edit repository source code, or ask the user questions.\n3. Write your specific file `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>` (following `skills/deep-context/templates/systems-thinking.md`) covering:\n   - System Impact Map (Runtime & Config, Call Flow & State Transitions, Existing Helpers & Patterns, Contracts/Invariants & ADRs, and Downstream Impact)\n   - Cascading Side Effects & Safety Guards (state/event propagation and locks, timeouts, validation, retries)\n   - Hidden Couplings & Git History (shared state, lifecycle ordering, sibling paths, git history)\n   - Minimal Intervention Seams (`<file>:<start>-<end>` table showing where a minimal change solves the task without overengineering)\n   - Clues for Phase 2 & Release Audit (`D1.x` Items)\n4. Create or update the main hub document `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` (following `skills/deep-context/templates/deep-context.md`) with a link to your specific file, key minimal seams, and `D1.x` clues.\n5. Append your `[Deep Context — Impact Scan]` entry to `tote-spec/dialogue.md` and return a 3-bullet summary."
}
```

---

## 2. Spawning Contract & Consumer Audit (`deep-meta-mirror`)

```json
{
  "subagent_type": "deep-meta-mirror",
  "description": "Deep Context: Contract & Consumer Audit for <task-id> (<scope-or-sub-task-id>)",
  "prompt": "You are Contract & Consumer Audit (`deep-meta-mirror`) for `<task-id>`.\n\nFocus Question / Ambiguity: `<specific contract friction, caller mismatch, user-intent question, or D1.x item>`\nSpecific Target File: `./nlp-spec/changes/<task-id>/context/deep/<meta-mirror.md | <sub-task-id>-meta-mirror.md>`\n\n1. Read `./nlp-spec/changes/<task-id>/tote-spec/dialogue.md`, `./nlp-spec/changes/<task-id>/tote-spec/target-1.md`, and (if Impact Scan ran) `./nlp-spec/changes/<task-id>/context/deep/<systems-thinking.md | <sub-task-id>-systems-thinking.md>`.\n2. Inspect the referenced codebase files (`read`, `grep`, `glob`). Do NOT spawn subagents, edit repository source code, or ask the user questions.\n3. Run a four-part **Interface Friction Analysis** and write your specific file `./nlp-spec/changes/<task-id>/context/deep/<meta-mirror.md | <sub-task-id>-meta-mirror.md>` (following `skills/deep-context/templates/meta-mirror.md`) covering:\n   - **1. Module Internals**: Internal responsibility, local assumptions, and internal strain or ambiguity\n   - **2. User UX & Callers/Consumers**: Concrete user/product expectations plus upstream callers, downstream consumers, and tests\n   - **3. Contract Mismatches**: Boundary friction, leaky abstractions, and tangled responsibilities\n   - **4. Proposed Boundary Fix**: How the module's current assumption causes friction and the minimal interface/boundary fix at the minimal seam\n   - **5. Clues & Recommendations for Phase 2 & Release Audit**\n4. Create or update the main hub document `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` (following `skills/deep-context/templates/deep-context.md`) with a link to your specific file, the proposed boundary fix, and `D1.x` clues.\n5. Append your `[Deep Context — Contract Audit]` entry to `tote-spec/dialogue.md` and return a 3-bullet summary."
}
```
