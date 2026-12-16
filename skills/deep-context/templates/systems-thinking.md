# Deep Context — Architecture Impact Scan: `<task-id>` (`<main | sub-task-id>`)

> - **Owner**: `deep-systems-thinking`
> - **Main Hub Link**: [`./deep-context.md`](./deep-context.md)
> - **Scope**: `<main | <sub-task-id>>`
> - **Requested By**: `<tote-heavy | tote-target-1 | tote-simple-operation | tote-subagent | tote-target-2 | disney-spec | score-spec>`
> - **Focus Question**: `<Specific cascading side effect, coupling, D1.x item, or minimal seam>`

## 1. System Impact Map
- **Runtime & Config**: <Entry points, triggers, process boundaries, and configuration conditions>
- **Call Flow & State Transitions**: <End-to-end call chains, data flow, state mutations, inputs, outputs, and cross-module side effects>
- **Existing Helpers & Patterns**: <Existing repository helpers, conventions, and utilities to reuse (`<file>:<start>-<end>`)>
- **Contracts, Invariants & ADRs**: <Settled ADRs in `./nlp-spec/adrs/`, canonical specs in `./nlp-spec/specs/`, and code invariants that must hold>
- **Downstream Impact**: <How the target module serves the wider repository and which existing behaviors must remain intact>

## 2. Cascading Side Effects & Safety Guards
- **Cascading Side Effects**: <How state mutations, retries, events, or signature changes propagate forward to consumers and feed back into callers>
- **Safety Guards & Backpressure**: <Validation checks, type contracts, locks, timeouts, error recovery, or missing guards that stabilize the system>

## 3. Hidden Couplings & Git History
- **Implicit Couplings**: <Shared mutable state, initialization ordering, lifecycle hooks, concurrency assumptions, or sibling code paths with the same contract>
- **Historical Context (`git log` / `git blame`)**: <Why existing code was structured this way, or `N/A`>

## 4. Minimal Intervention Seams (Anti-Overengineering Map)
| File / Module (`<file>:<start>-<end>`) | Role & Seam | Why Minimal (Zero Overengineering) |
| :--- | :--- | :--- |
| `<path/to/file>:<start>-<end>` | `<Symbol / Boundary>` | `<Why a minimal change here satisfies the task cleanly>` |

## 5. Clues for Phase 2 & Release Audit (`D1.x` Items)
- **Focal Unit(s) & Internal Constraints**: <Exact module/symbol and its local constraints>
- **Affected User Flows & Callers/Tests**: <User UX impact and upstream callers / downstream consumers / tests>
- **Architectural Constraints & Recommended Path**: `(Recommended) <Actionable guidance for Phase 2 and Release Audit>`
