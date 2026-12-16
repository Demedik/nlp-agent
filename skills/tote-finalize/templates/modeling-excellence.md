# Engineering Playbook (Local Knowledge Vault): `<task-id>`

> - **Author**: `modeling-agent`
> - **Destination**: User Local Knowledge Vault (`<vault-dir>/<task-id>/modeling-excellence.md`)
> - **Task Path**: `<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>`
> - **Audit Verdict**: `STATUS: CONGRUENT_EXIT`

---

## 1. Outcome & Trigger Signals (*When to Reuse This Playbook*)
- **Problem Class & Trigger Signals**: <What requirements, symptoms, or codebase signals indicate that this playbook applies to a future task>
- **Verified Outcome Achieved**: <Concrete behavioral outcome and acceptance criteria satisfied>

---

## 2. Reusable Pattern vs. Task-Specific Example
- **Reusable Pattern & Invariants**: <The underlying architectural pattern, contract boundary, or engineering rule independent of this single task>
- **Task-Specific Example (`<task-id>`)**: <Exact `<file>:<symbol>` locations where this pattern was implemented>

---

## 3. What Worked (*Key Insight, Minimal Fix, Proof Test*)
1. **Key Scoping Insight**: <The key codebase fact or distinction that framed requirements accurately>
2. **Minimal Intervention Seam**:
   - **Code Seam**: <Exact `<file>:<symbol>` seam where minimal code solved the task cleanly>
   - **Boundary / Design Insight**: <How module internals and caller/user contracts were aligned, or how feature-design/root-cause investigation unlocked the solution>
3. **Proof Test & Verification Gate**: <The `GIVEN`/`WHEN`/`THEN` scenario, invariant check, or regression/anti-overengineering audit that proved completion>

---

## 4. Preserved Invariants, Non-Deviation Decisions & Anti-Patterns Avoided
- **Standard Architecture & Non-Deviation Decisions**: <Reusable repository conventions and non-deviation choices followed (kept out of canonical `./nlp-spec/adrs/` and preserved here in the local vault)>
- **Anti-Patterns & Overengineering Avoided**: <Symptom-masking traps, dead ends, or unnecessary abstractions rejected during the task>

---

## 5. Human PR Review Diff Analysis (When Outside Review Is Present)
- **Outside Review Source**: `<None | PR review / external review summary — see ./outside-review.md>`
- **Validated Choices & Blind-Spot Lessons**: <What the outside review approved or caught, and what checks to apply automatically next time>

---

## 6. Replicable Playbook (*Future Checklist*)
- [ ] **Step 1**: <First diagnostic or scoping action when facing a similar task>
- [ ] **Step 2**: <Minimal seam or reusable pattern to apply>
- [ ] **Step 3**: <Verification and regression check to prove completion>
