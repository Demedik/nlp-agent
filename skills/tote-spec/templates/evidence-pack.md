---
task_id: "<task-id>"
generated_by: "context-scout"
canonical_specs_root: "./nlp-spec/specs"
spec_validate_cmd: "None"
stale_canonical_spec: false
---

# Immutable MVI Evidence Pack: `<task-id>`

> **Role Attention Boundary**: Persisted once from `context-scout` so downstream roles read grounded evidence without re-scouting or telephone-game drift.
> - **Hidden from `disney-dreamer` in Round 1** (implementation blinding preserves unconstrained North Star vision).
> - **Read directly by**: `tote-heavy` (`T1`), `disney-realist`, `disney-critic`, `score-diagnose`, `score-remedy`, `tote-target-2`, and `coder-agent`.

## 1. Priority 1 (`CRITICAL`) — Specs, ADRs & Primary Source Slices
- **Canonical Specs**: `<path>:<start>-<end>`
- **Repo-Wide Conflict Scan (`**/specs/**/spec.md`)**: `<matching/conflicting paths, or None>`
- **Stale Canonical Spec Check (`git log`)**: `<STALE_CANONICAL_SPEC details, or Clean>`
- **Settled ADRs (`./nlp-spec/adrs/`)**: `<paths, or None>`
- **Primary Source Files & Exported Signatures**:
  - `<file>:<start>-<end>` — `<key symbols / types / invariants>`

## 2. Priority 2 (`HIGH`) — Tooling Standards, Callers & Tests
- **Tooling & Standards (`./nlp-spec/context/`)**: `<tooling.md build/lint/test commands, coding/testing standards>`
- **Direct Callers & Test Suites**:
  - `<file>:<start>-<end>` — `<caller or test coverage summary>`

## 3. Priority 3 (`MEDIUM`) — Supporting Config & Utilities
- `<file>:<start>-<end>` — `<role>`

## 4. Local Knowledge Vault Playbooks & Calibrations
- `<modeling-excellence.md / outside-review.md takeaways, or None>`

## 5. External Library API Brief (Version-Verified)
- `<package@version: verified API signatures & pitfalls, or None>`
