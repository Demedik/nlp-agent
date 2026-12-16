# Human PR Review Lessons (Local Knowledge Vault): `<task-id>`

> - **Author**: `modeling-agent`
> - **Outside Review Source**: `<PR review comments | External reviewer document | User-provided review>`
> - **Destination**: User Local Knowledge Vault (`<vault-dir>/<task-id>/outside-review.md`)
> - **Linked Playbook**: [`./modeling-excellence.md`](./modeling-excellence.md)

---

## 1. Outside Review Source & Raw Findings Summary
- **Review Origin**: <PR URL/number, reviewer name/tool, or external review file path>
- **Key Outside Review Items**:
  1. <Review comment or finding 1>
  2. <Review comment or finding 2>

---

## 2. Human PR Review Diff Analysis (Internal Spec vs. Outside Review)

| Outside Review Finding | Category (`Architecture` \| `Correctness` \| `Security` \| `Performance` \| `Readability`) | Comparison (`Aligned with Spec` \| `Blind Spot Missed Internally` \| `Convention Clarification`) | Root Cause of Internal Gap & Resolution |
| :--- | :--- | :--- | :--- |
| `<Finding 1>` | `<Category>` | `<Comparison>` | `<Why internal rounds missed or matched it, and how it was resolved>` |

---

## 3. Future Guardrail Rules (*DO / DO NOT*)
- **Scoping (`target-1.md`)**: <What question or guardrail to check earlier during intake next time>
- **Implementation (`coder-agent`)**: <Concrete coding or architectural convention from the outside review to reuse>
- **Audit (`tote-reviewer` / `tote-target-2`)**: <What check to run before Exit so future tasks satisfy this review expectation automatically>
