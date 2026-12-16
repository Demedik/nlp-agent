# Deep Context — Contract & Consumer Audit: `<task-id>` (`<main | sub-task-id>`)

> - **Owner**: `deep-meta-mirror`
> - **Main Hub Link**: [`./deep-context.md`](./deep-context.md)
> - **Scope**: `<main | <sub-task-id>>`
> - **Requested By**: `<tote-heavy | tote-target-1 | tote-simple-operation | tote-subagent | tote-target-2 | disney-spec | score-spec>`
> - **Focus Question**: `<Specific contract friction, caller mismatch, user-intent ambiguity, or D1.x item>`

## 1. Module Internals
- **Focal Unit**: `<file/symbol or proposed task unit>`
- **Internal Responsibility & Assumptions**: <What this unit assumes about its local state, inputs, and resources>
- **Internal Strain / Ambiguity**: <Where the focal unit is overloaded, brittle, or unclear from the inside>

## 2. User UX & Callers/Consumers
- **User / Product Experience**: <What concrete outcome and behavior the user actually needs behind the literal prompt>
- **Upstream Callers, Downstream Consumers & Tests**: <What callers, consumers, external APIs, and tests expect (preconditions, contracts, error formats, timing)>

## 3. Contract Mismatches
- **Interface / Contract Mismatch**: <Where module internals or the proposed design clash with user or caller expectations>
- **Boundary Diagnosis**: <Which responsibilities are tangled or which interface contract is ambiguous>

## 4. Proposed Boundary Fix
- **Root Cause of Friction**: <How the current assumption or module boundary generates the complexity seen by callers/users>
- **Boundary Fix**: <Minimal shift in interface, assumption, or ownership at the minimal seam that aligns internals with callers and UX>

## 5. Clues & Recommendations for Phase 2 & Release Audit
- **Direct Resolution for Phase 2**: <Actionable guidance grounded in the proposed boundary fix>
- **Clues for Deferred `"Don't Know"` Items (`D1.x`) & Trade-offs**:
  - **Factually Resolved by Codebase Constraints?**: `<YES (only 1 valid path) | NO (requires user decision at Release Audit)>`
  - **Viable Options & Trade-offs**: <Option A vs. Option B>
  - **Recommended Path**: `(Recommended) <Option and concise rationale>`
