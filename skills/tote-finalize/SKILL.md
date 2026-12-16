---
name: tote-finalize
description: >-
  Finalize a completed T.O.T.E. task inside ./nlp-spec/changes/<task-id>/. Validates
  delta specs, merges them into canonical_specs_root (default ./nlp-spec/specs/),
  saves only architectural-deviation and migration ADRs into ./nlp-spec/adrs/,
  runs modeling-agent to save playbooks to the user's Local Knowledge Vault,
  and archives or removes the workspace.
---

# Task Finalize & Archive Skill (`tote-finalize`)

Finalize a completed task `<task-id>` in one cohesive workflow: verify completion and spec validity, merge delta specs into the repo's `canonical_specs_root` (from `./nlp-spec/context/standards/tooling.md`, defaulting to `./nlp-spec/specs/`), sync **only** architectural-deviation and migration ADRs into `./nlp-spec/adrs/`, run **`modeling-agent`** to save an engineering playbook when a Local Knowledge Vault is configured, and archive or remove `./nlp-spec/changes/<task-id>/`.

---

## 1. Step-by-Step Workflow

### Step 1: Select Task & Check Completion Status
1. Use the provided `<task-id>`, infer it from the conversation, auto-select if only one active task exists under `./nlp-spec/changes/`, or ask the user.
2. Run the deterministic status and spec-validation helpers:
   ```bash
   python3 -I skills/tote-finalize/scripts/nlp-sync.py --status --validate-specs --task <task-id>
   ```
   If `spec_validate_cmd` is configured in `./nlp-spec/context/standards/tooling.md`, run it as well.
3. Check the status and validation output:
   - If `--validate-specs` reports any `[ERROR]`, resolve the spec issues before merging or archiving.
   - If incomplete checkboxes (`- [ ]`) remain in `./nlp-spec/changes/<task-id>/task.md`, warn the user with the count and ask whether to proceed.
   - If `./nlp-spec/changes/<task-id>/tote-spec/target-2.md` exists and its Verdict is not `STATUS: CONGRUENT_EXIT`, warn the user and ask whether to proceed.

---

### Step 2: Assess Delta Specs, Eligible ADRs & Finalization Choice
1. **Delta Specs (`./nlp-spec/changes/<task-id>/specs/**/spec.md`)**:
   - Inspect all delta specs in `./nlp-spec/changes/<task-id>/specs/` and summarize what will be added, modified, removed, or renamed in `<canonical_specs_root>` (from `tooling.md`, defaulting to `./nlp-spec/specs/`).
2. **Delta ADRs vs. Local Vault Notes (`./nlp-spec/changes/<task-id>/adrs/**/*.md`)**:
   - **Canonical ADRs (`./nlp-spec/adrs/` — Append-Only)**: Sync **only** decisions recording an **architectural deviation** (e.g., local component instead of shared component) or a **migration decision** (why the project left a previous pattern).
   - **Non-Deviation Notes -> Local Knowledge Vault**: Standard architecture choices (`**Classification:** Non-Deviation` / `**Suitability:** local-vault` or `--vault-adr <rel-path>`) MUST NOT be copied into `./nlp-spec/adrs/`; route them to the user's Local Knowledge Vault instead.
3. **Ask the User How to Finalize `./nlp-spec/changes/<task-id>/`**:
   - Present the sync summary and offer clear choices:
     1. `Sync specs/ADRs, archive reports into ./nlp-spec/archive/<task-id>/, and remove active ./nlp-spec/changes/<task-id>/ (Recommended)`
     2. `Sync specs/ADRs and remove ./nlp-spec/changes/<task-id>/ without archiving`
     3. `Sync specs/ADRs and keep ./nlp-spec/changes/<task-id>/ active`
     4. `Remove ./nlp-spec/changes/<task-id>/ without syncing or archiving`
   - If archiving and `report.md` / `work-report.md` exist, confirm which report file(s) to save (`both`, `report`, `work-report`, or `none`). Never run `report-agent` unless the user asked for a report.

---

### Step 3: Merge Canonical Specs & Sync Eligible ADRs (When Selected)
1. **Intelligently Merge Each Delta Spec into `<canonical_specs_root>/<capability-path>/spec.md`** (default `./nlp-spec/specs/<capability-path>/spec.md`):
   - **New canonical spec**: Create `# <capability> Specification`, `## Purpose`, and `## Requirements` containing all `ADDED Requirements` (without delta headers).
   - **Existing canonical spec**:
     - `## ADDED Requirements`: Append new `### Requirement:` + `#### Scenario:` blocks under `## Requirements` (updating in place if an identical requirement name exists).
     - `## MODIFIED Requirements`: Update the matching `### Requirement:` while preserving unaffected scenarios.
     - `## REMOVED Requirements`: Remove the matching requirement (ask the user before deleting an empty spec file).
     - `## RENAMED Requirements`: Rename the matching requirement header.
     - Preserve `## Purpose`.
   - **Main Spec Rule**: Canonical specs under `<canonical_specs_root>` MUST NEVER contain delta operation headers (`## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED Requirements`, `## RENAMED Requirements`).
2. **Sync Eligible ADRs deterministically**:
   ```bash
   python3 -I skills/tote-finalize/scripts/nlp-sync.py --sync-adrs --task <task-id> [--vault-adr <relative-path>]
   ```
3. **Verify Merge Before Cleanup**: Confirm zero leaked delta headers and zero unsynced eligible ADRs before removing anything.

---

### Step 4: Extract Engineering Playbook (`modeling-agent`) & Archive / Clean Up
1. **Invoke `modeling-agent` When a Local Knowledge Vault Is Configured**:
   - Whenever a Local Knowledge Vault is detected (`./nlp-spec/context/standards/tooling.md`, `./nlp-spec/changes/<task-id>/symlink/vault`, or `--vault-dir <path>`), spawn `modeling-agent` (`agents/modeling-agent.md`) at `Depth 1`:
     ```json
     {
       "subagent_type": "modeling-agent",
       "description": "Engineering Playbook & PR Review Lessons: Extract playbook for <task-id> to Local Vault",
       "prompt": "You are the Engineering Playbook & Retrospective Subagent (`modeling-agent`) for `<task-id>`.\n\n1. Read `./nlp-spec/changes/<task-id>/task.md`, `./nlp-spec/changes/<task-id>/{specs,adrs}/` (including any `**Classification:** Non-Deviation` notes), and implemented `git log`/`git diff` commits; also read `./nlp-spec/changes/<task-id>/tote-spec/` and `./nlp-spec/changes/<task-id>/context/deep/deep-context.md` if present (optional for everyday `tote` workspaces), plus any outside review (PR comments via `gh pr view --comments`, external review files in `./nlp-spec/changes/<task-id>/` or `./nlp-spec/changes/<task-id>/symlink/`, or user-provided feedback).\n2. Write `./nlp-spec/changes/<task-id>/modeling-excellence.md` following `skills/tote-finalize/templates/modeling-excellence.md`.\n3. If an outside review is present, write `./nlp-spec/changes/<task-id>/outside-review.md` following `skills/tote-finalize/templates/outside-review.md` (and copy both into `./nlp-spec/changes/<task-id>/symlink/vault/<task-id>/` if present).\n4. Append your `[Archive — Engineering Playbook]` entry to `tote-spec/dialogue.md` (if present) and return a 3-bullet summary."
     }
     ```
2. **Run Deterministic Finalize & Archive (`nlp-sync.py --archive`)**:
   ```bash
   python3 -I skills/tote-finalize/scripts/nlp-sync.py --archive --task <task-id> \
     --action <archive|remove|keep> \
     --reports <both|report|work-report|none> \
     [--vault-dir <path>] [--vault-adr <rel-path>]
   ```
   - Verifies zero leaked delta headers in `<canonical_specs_root>`, zero unsynced eligible ADRs, and zero non-deviation ADRs polluting `./nlp-spec/adrs/`.
   - Exports `modeling-excellence.md`, `outside-review.md`, and non-deviation notes to `<vault-dir>/<task-id>/` when a vault is configured.
   - Safely unlinks any symlinks inside `./nlp-spec/changes/<task-id>/symlink/` without touching external targets.
   - Copies selected report(s) into `./nlp-spec/archive/<task-id>/` (when `--action archive`) and removes `./nlp-spec/changes/<task-id>/` (when `--action archive` or `remove`).

---

### Step 5: Completion Summary
```markdown
## Task Finalized: `<task-id>`

- **Canonical Specs (`<canonical_specs_root>`)**: <✓ Synced | No delta specs | Skipped by user>
- **Canonical ADRs (`./nlp-spec/adrs/` — Deviations & Migrations Only)**: <✓ N created | Already present | None>
- **Local Vault (`<vault-path>/<task-id>/`)**: <✓ modeling-excellence.md (+ outside-review.md) + M non-deviation notes saved | No local vault configured>
- **Workspace (`./nlp-spec/changes/<task-id>/`)**: <Archived to `./nlp-spec/archive/<task-id>/` & removed | Removed without archiving | Kept active>
```

---

## Guardrails
- **Save only architectural deviations and migrations to `./nlp-spec/adrs/`** (append-only; never overwrite existing ADRs).
- **Never delete `./nlp-spec/changes/<task-id>/` if spec/ADR sync checks fail.**
- **Never remove `./nlp-spec/archive/`, `./nlp-spec/changes/`, `./nlp-spec/specs/`, `./nlp-spec/adrs/`, or `./nlp-spec/context/`.**
