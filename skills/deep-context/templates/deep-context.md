# Deep Context Index & Hub (`./nlp-spec/changes/<task-id>/context/deep/deep-context.md`): `<task-id>`

> - **Location**: `./nlp-spec/changes/<task-id>/context/deep/deep-context.md`
> - **Subagents**: `deep-systems-thinking` (Architecture Impact Scan) & `deep-meta-mirror` (Contract & Consumer Audit)
> - **Consumed By**: Phase 2 (`tote-simple-operation` / `disney-spec` / `score-spec` / `tote-subagent`) -> Release Auditor (`tote-target-2`) -> Exit
> - **Sub-Task Isolation Rule**: Each child `tote-subagent` (`<sub-task-id>`) writes **only** to its own specific file (`./<sub-task-id>-systems-thinking.md` or `./<sub-task-id>-meta-mirror.md`) and adds its link row below.

---

## 1. Linked Specific Deep Context Documents

| Scope (`main` or `<sub-task-id>`) | Analysis Type | Specific File Link | Focus Question & Core Takeaway |
| :--- | :--- | :--- | :--- |
| `main` | Architecture Impact Scan | [`systems-thinking.md`](./systems-thinking.md) *(if run)* | `<Key cascading effects, couplings & minimal seam>` |
| `main` | Contract & Consumer Audit | [`meta-mirror.md`](./meta-mirror.md) *(if run)* | `<Contract mismatch & proposed boundary fix>` |
<!-- When SUB_TOTE runs child tote-subagents, each <sub-task-id> appends its own specific file link row here:
| `<sub-task-id>` | Impact Scan / Contract Audit | [`<sub-task-id>-systems-thinking.md`](./<sub-task-id>-systems-thinking.md) | `<Scoped seam / boundary fix for sub-task>` |
-->

---

## 2. Minimal Seams & Proposed Boundary Fix Summary (For Phase 2 Synthesis)

- **Minimal Intervention Seams (`<file>:<start>-<end>`)**: <Exact codebase seams from Architecture Impact Scan where a minimal change satisfies the task without overengineering>
- **Proposed Boundary Fix**: <Minimal interface or ownership adjustment from Contract & Consumer Audit that resolves caller or UX friction>

---

## 3. Clues for Deferred `"Don't Know"` Items (`D1.x`) & Release Audit

- **Factually Resolved by Codebase?**: `<YES (only 1 valid path) | NO (requires user decision at Release Audit)>`
- **Viable Options & Trade-offs**: <Option A vs. Option B>
- **Recommended Path for Phase 2 & Release Audit**: `(Recommended) <Option and concise rationale>`
