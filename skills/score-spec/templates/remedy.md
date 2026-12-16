# Root-Cause Fix Plan (`remedy.md`): `<task-id>`

> - **Owner**: `score-remedy` (Fix Planner) — authors restored invariants and surgical root-cause fix into `./specs/` and living `task.md` (`STATUS: DRAFT`)
> - **Independent Regression & Anti-Masking Gate**: Audited separately by fresh-context `tote-target-2` (fix author never self-grades its own regression gate)
> - **Round**: `1`
> - **Status**: `STATUS: PENDING` (`STATUS: READY_FOR_ECOLOGY_AUDIT` | `STATUS: NEEDS_DIAGNOSIS_REVISION`)

---

## Part 1: Restored Invariants & Outcome

### 1.1 Restored Invariants
- <Invariant 1 restored by curing the root cause in `diagnosis.md`>

### 1.2 Linked Authoritative Delta Specs (`./specs/`)
- [`../specs/<capability-path>/spec.md`](../specs/<capability-path>/spec.md) — <Primary bug reproduction, sibling edge case, and preserved invariant scenarios>

### 1.3 Explicit Non-Goals (Scope Guardrails)
- <What must NOT be changed or over-engineered>

---

## Part 2: Existing Helpers & Surgical Fix Plan

### 2.1 Existing Codebase Helpers & Patterns Reused
- `<file/path>:<symbol>` — <Existing utility, validator, type, or test fixture reused>

### 2.2 Technical Fix Strategy & Cure-vs-Masking Rationale
- **Chosen Fix**: <How this neutralizes the root cause in `diagnosis.md`>
- **Rejected Symptom-Masking Alternatives**: <Superficial guards/workarounds rejected and why>

### 2.3 Codebase Impact Map (Mirrored in `../task.md`)
| File Path | Operation | Symbols & Concrete Changes |
| :--- | :--- | :--- |
| `<file/path>` | `MODIFY` \| `CREATE` \| `REMOVE` | `<Exact symbols / test cases>` |

---

## Part 3: Caller-Impact Self-Checks & Handoff to Independent Regression Audit (`tote-target-2`)

### 3.1 Caller & Downstream Impact Notes
- **Positive Effects**: <Invariants strengthened and debt reduced>
- **Callers & Shared State Checked**: <Callers, concurrency, performance, and compatibility checked>

### 3.2 Diagnosis Gaps Routed Back to `score-diagnose` *(if `STATUS: NEEDS_DIAGNOSIS_REVISION`)*
- *None.*

### 3.3 `D1.x` Clues & Trade-offs for Release Audit (`tote-target-2`)
- *None.*
