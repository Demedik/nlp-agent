# Root-Cause Diagnosis (`diagnosis.md`): `<task-id>`

> - **Owner**: `score-diagnose` (Root-Cause Analyst)
> - **Round**: `1`
> - **Status**: `IN_PROGRESS` | `COMPLETE`
> - **Severity**: `<CRITICAL | HIGH | MEDIUM | LOW>`
> - **Root Cause Confidence**: `<HIGH | MEDIUM | LOW>`

---

## Part 1: Observable Symptoms

### 1.1 Observable Failure Summary
<What visibly breaks from the user, caller, or system perspective.>

### 1.2 Concrete Evidence
- **Errors / Logs / Stack Traces**: <Exact error strings, return values, or corrupted state>
- **Browser / UI Cache**: `<./nlp-spec/changes/<task-id>/assets/browser-context.md | None>`

### 1.3 Deterministic Reproduction Scenario
- **GIVEN**: <Initial state / preconditions>
- **WHEN**: <Triggering action or input>
- **OBSERVED**: <Actual broken result>
- **EXPECTED**: <Expected behavior>

### 1.4 Contrast & Boundary Analysis
- **Fails When**: <Exact boundary conditions that trigger the bug>
- **Works When**: <Adjacent inputs, roles, or states that continue to work>

### 1.5 Codebase Symptom Surface
- `<file/path>:<symbol>:<line>` — <Where the failure first manifests>

---

## Part 2: Root Cause Analysis

### 2.1 Root Cause Statement
<Definitive explanation of the primary defect and any contributing causes.>

### 2.2 Step-by-Step Causal Chain
1. `<file/path>:<symbol>:<line>` — <Initial trigger or invalid state entry>
2. `<file/path>:<symbol>:<line>` — <Propagation / state mutation>
3. `<file/path>:<symbol>:<line>` — <Manifestation matching Symptom Surface>

### 2.3 Broken Invariant & Legacy Invariant Check
- **Broken Invariant / Flawed Assumption**: <The exact contract, type invariant, lifecycle ordering, or boundary rule that broke.>
- **Preserved Legacy Invariants**: <What original edge case or safety guarantee any awkward legacy code was protecting.>

### 2.4 Sibling & Secondary Vulnerability Scan
- `<file/path>:<symbol>` — <Other paths sharing the same flawed assumption, or "None found">

### 2.5 Why Existing Safeguards & Tests Missed It
<Analysis of the validation or test gap (plus introducing commit from `git log`/`git blame` if relevant).>

---

## Part 3: Diagnostic Clues for `D1.x` Items & Release Audit (`tote-target-2`)
- *None.*
