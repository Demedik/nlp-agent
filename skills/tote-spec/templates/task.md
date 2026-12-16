---
task_id: "<task-id>"
strategy: "<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>"
verdict: "STATUS: DRAFT" # STATUS: DRAFT -> STATUS: CRITIQUE_APPROVED -> STATUS: CONGRUENT_EXIT (flipped only by Target 2 Exit)
target_version: "v1"
---

# T.O.T.E. Executable Task Specification: `<task-id>`

> - **Generated via**: NLP T.O.T.E. Orchestration Strategy (`tote-spec`)
> - **Operation Strategy Used**: `<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>`
> - **T.O.T.E. Verdict**: `STATUS: CONGRUENT_EXIT` (Target Version: `<v1 | v2...>`, TOTE Rounds: `<N>`)
> - **T.O.T.E. Artifacts**: [`target-1.md`](./tote-spec/target-1.md) | [`target-2.md`](./tote-spec/target-2.md) | [`dialogue.md`](./tote-spec/dialogue.md)
> - **Operation Source**: `<./tote-spec/operation.md | ./subtotes-spec/<sub-task-id>/draft-tasks.md | ./disney-spec/vision.md + critique.md | ./score-spec/diagnosis.md + remedy.md>`
> - **Delta Specs / ADRs**: `<./specs/<capability>/spec.md | None>` | `<./adrs/<capability>/<slug>.md | None>`
> - **Figma Links**: `<Figma URL(s) | None>`
> - **Visual Assets Directory**: [`./assets/`](./assets/) *(kept until task completion & archive)*
> - **Execution**: Run `tote-apply` directly against this file; finalize with `tote-finalize`.

---

## 1. Why (Target 1 Intent & Problem Statement)
<!-- Synthesized from the final approved target-1.md (and disney-spec/score-spec if used) -->
<Clear statement of what the user asked for, including any user-approved target refinements.>

## 2. What Changes (Scope, Visual Assets & Anti-Overengineering Guardrails)
- <Bullet summary of approved changes>
- **Figma Links & Visual References**:
  - **Figma**: <Figma URL(s), or `None`>
  - **Task Assets (`./nlp-spec/changes/<task-id>/assets/`)**: <List of user-provided images/screenshots in `./assets/` referenced by the tasks, or `None`>
- **Non-Goals / Guardrails**:
  - <Explicit boundaries verified by `@Target2`>

## 3. Capabilities & Behavioral Delta Specs (Single Source of Truth)
<!-- SINGLE SOURCE OF TRUTH RULE: Put full delta specs in ./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md and link them below. NEVER paraphrase a second diverging copy here. Validate with `python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --task <task-id>`. -->

| Capability | Delta Spec File (Authoritative) | Summary of Delta Operations (`ADDED` / `MODIFIED` / `REMOVED` / `RENAMED`) |
| :--- | :--- | :--- |
| `<capability-id>` | [`./specs/<capability-path>/spec.md`](./specs/<capability-path>/spec.md) | `<List exact requirement titles & delta labels from spec.md>` |

<!-- Only if no ./specs/ file exists yet (e.g., inline draft before Exit), use standard H2 delta headers so nlp-sync.py validates consistently:
## ADDED Requirements
### Requirement: <Requirement Name>
The system SHALL <clear normative requirement>.

#### Scenario: <Scenario Name>
- **GIVEN** <single unambiguous precondition — no OR>
- **WHEN** <trigger/action>
- **THEN** <expected outcome>
-->

---

## 4. Technical Design & Codebase Impact

### AC Traceability (`DEF-AC` — Required When Ticket Has ACs)
<!-- Map every ticket AC to its spec scenario and verified file:line code path (checking ADRs for indirect paths). Any AC moved to Non-Goals MUST cite file:line/ADR proof + user sign-off. -->
| Ticket AC | Spec Scenario | Code Path (`file:line` or ADR) | Status (`COVERED` \| `NON_GOAL_SIGNED_OFF`) |
| :--- | :--- | :--- | :--- |
| `<AC1>` | `<Scenario title>` | `<path/to/file:line>` | `COVERED` |

### Key Decisions, Safety Checks & Rationale
1. **<Decision Title>**: <Chosen approach> — *Verified Precedent / Service Source (`DEF-NOVEL`)*: `<file:line>`
- **Recorded User Decisions & Verified Premises (`DEF-AC`)**: <Decision + date + `file:line`/ADR evidence proving the question's premise, or `None`>
- **Shared-State Reader & Sibling-Value Grep (`DEF-STATE`)**: <reused/widened state callers + repo-wide grep of an existing sibling value for any added enum/registry/map/i18n entry (covering `t(...)` markers, locale catalogs, switches), or `N/A`>
- **Async / Interactive Lifecycle & Ownership (`DEF-COHERENCE`)**: <step-by-step lifecycle, busy-end boundary, dismiss guards, and component ownership with zero cross-section contradictions>
- **Mutation Error / Refusal / Timeout UX (`DEF-ERR`)**: <isolated loading, refusal/network/timeout copy or i18n keys (`[NEW_COPY]` if invented), and retry/dismiss parity>
- **Design Faithfulness (`DEF-DESIGN`)**: <`figma-context.md` Section 2 visible elements mapped 1-to-1 or `N/A`>
- **Full Canonical Capability Impact (`DEF-SPEC`)**: <for every touched `specs/<capability>/`, existing canonical requirements reviewed for side-effect risks, or `N/A`>
- **Destructive-Action Auth (`DEF-AUTH`)**: <governing ADR + user sign-off note, or `N/A`>

### Copy-to-Template Table (`DEF-DESIGN` — Include When User-Facing Copy Varies; Otherwise `N/A`)
| Copy Variant | Template / i18n Key | Selecting Value / Condition | Fallback |
| :--- | :--- | :--- | :--- |
| `<e.g., Group copy>` | `<i18n.key.byGroup>` | `<actor.groupName present>` | `<i18n.key.bySelf>` |

### Module Boundary & Interface Contract *(Include when designing/refactoring a module; otherwise `N/A`)*
- **Public API & Exported Types**: <exact exported functions, classes, types/schemas, and visibility>
- **Dependency Direction (DAG)**: <allowed upstream imports; forbidden reverse/circular imports>
- **Error Contract**: <typed error taxonomy, thrown vs returned errors, retryable vs terminal>
- **Protected Extensibility / Isolation Invariants** *(exempt from `OE-*`)*: <intentional reuse/plugin/SDK boundaries requested by the user, or `None`>

### Impacted Codebase Files & Symbols
| File Path | Operation | Summary of Changes |
| :--- | :--- | :--- |
| `<file/path>` | `CREATE` \| `MODIFY` \| `REMOVE` | `<Exact functions, classes, types, or tests>` |

---

## 5. Implementation Checklist (Atomic Tasks, Tests-Fail-First + `Verify:` Per Task — Executed by `tote-apply`)
<!-- Atomic Unit Rule: 1 cohesive concern (1-2 files or 1 component/module test slice) per task. Flip stale assertions + add failing tests BEFORE implementation. NEVER defer spec authoring or spec cleanup into implementation tasks—specs must pass `nlp-sync.py --validate-specs` before Exit. -->

### 1. Prep & Failing Tests (TDD Red Phase — Split by Component / Surface)
- **Write Scope**: `<i18n/types if needed to compile tests>`, `<exact/test/file>`
- [ ] 1.1 <Flip obsolete assertions & add failing tests for Component A> — **Verify**: `<exact scoped test command>`

### 2. Core Implementation (TDD Green Phase — 1 Cohesive Unit Per Task)
- **Write Scope**: `<exact/file/path1>`
- [ ] 2.1 <Single cohesive unit with exact file and symbol reference> — **Verify**: `<exact test/build/browser verification check>`
