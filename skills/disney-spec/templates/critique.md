# Critique & Internal Engineering Readiness Review: `<task-id>`

> **Owner**: `disney-critic` (Plan Reviewer) | **Round**: `1` | **Verdict**: `STATUS: PENDING` <!-- STATUS: NEEDS_REVISION | STATUS: APPROVED -->
> **Non-Overlapping Review Scope**: Audit `task.md` (`STATUS: DRAFT`, or `<sub-tote-dir>/draft-tasks.md`) + `./specs/` against `vision.md`, `context/evidence-pack.md`, and the real repo. Leave `target-1.md` requirements match, `DEF-AUTH` user sign-offs, and `OE-*` overengineering audits to `tote-target-2`.
> **Zero-Waiver Policy**: Bullet evidence with exact `file:line`; follow `skills/tote-spec/references/review-gates.md` (mark out-of-domain gates `N/A`; never self-waive confirmed defects; log style preferences as non-blocking `[NIT]`).

## 1. Internal Engineering Readiness Scorecard

| # | Readiness Criterion | Status (`PASS` \| `FAIL` \| `N/A`) | Concrete Evidence Checked |
| :--- | :--- | :--- | :--- |
| 1 | **Vision & AC Traceability (`DEF-AC`)**: All ticket ACs & `vision.md` capabilities map to spec scenarios and real `file:line` code paths (any Non-Goal AC backed by verified `file:line`/ADR proof). | `PENDING` | |
| 2 | **Codebase, Service & Precedent Accuracy (`DEF-NOVEL`)**: File paths, service source, and cited precedents verified. | `PENDING` | |
| 3 | **State, Sibling-Value Grep & Lifecycle Coherence (`DEF-STATE`, `DEF-COHERENCE`)**: Consumer traces and repo-wide sibling-value greps clean; transitions, guards, and ownership consistent. | `PENDING` | |
| 4 | **Error, Auth Flagging, Copy-to-Template & Visual Parity (`DEF-ERR`, `DEF-AUTH`, `DEF-DESIGN`)**: Applicable failure/UI gates & Copy-to-Template Table verified; destructive-action auth reuse flagged for `tote-target-2`. | `PENDING` | |
| 5 | **Spec Precision, Full Capability Read & Conflict Freedom (`DEF-SPEC`)**: `nlp-sync.py --validate-specs` PASS, full canonical spec of every touched capability checked for side effects, conflict-free canonical specs, valid delta labels, `>= 1` scenario per requirement, no `OR` in `GIVEN`, single-contract `./specs/`. | `PENDING` | |
| 6 | **Atomic TDD & Verifiable Tasks (`DEF-SPEC`)**: Tests-fail-first ordering, zero deferred spec cleanup, explicit `Verify:` and `Write Scope` per task. | `PENDING` | |

## 2. Findings & Constructive Questions
<!-- Critique the Plan, NEVER attack the Dreamer. Target: @Realist, @Dreamer, or @Target2. -->

### `[BLOCKER]` Findings (Must resolve before approval)
- *None yet.*

### `[MAJOR]` Findings (Requires plan/vision refinement)
- *None yet.*

### `[MINOR]` Findings (Fold into `task.md` during synthesis)
- *None yet.*

## 3. Resolved Findings from Prior Rounds
- *N/A (Round 1)*
