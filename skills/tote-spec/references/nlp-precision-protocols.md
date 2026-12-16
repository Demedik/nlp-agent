# Precision, Handoff, Recovery & User-Preference Protocols

Single-source reference shared by `tote`, `tote-heavy`, `tote-target-1`, `tote-target-2`, `tote-subagent`, `score-diagnose`, `coder-agent`, `tote-apply`, and `setup`. Keeps every engineering guardrail compact, deterministic, and anti-overengineering.

---

## 1. Ambiguity Check (Intake & `DEF-SPEC` Gate)

Run this ambiguity scan before finalizing `target-1.md`, asking clarifying questions, or approving delta specs (`DEF-SPEC`):

| Pattern | Example in Prompt or Spec | Required Action |
| :--- | :--- | :--- |
| **Missing Metrics / Unspecified Behavior** | *"make it faster"*, *"handle errors properly"*, *"improve UX"* | Resolve from codebase/Figma first; otherwise convert into a measurable `T1.x` criterion or ask a clarifying question. |
| **Unbounded Rules / Missing Edge Cases** | *"always cache"*, *"must never fail"*, *"all callers"* | `grep` callers and check counter-examples; bound scope explicitly (`WHEN` / negative-mode scenarios). |
| **Vague Goals** | *"increase reliability"*, *"users expect instant sync"* | Translate abstract nouns into concrete `GIVEN` / `WHEN` / `THEN` state transitions and testable behavior. |

---

## 2. Task Handoff Header (Anti-Drift Handoff)

Prevent instruction drift across subagent spawns, `SUB_TOTE` recursion, and `tote-apply` waves by stamping a compact **Task Handoff Header (`<= 5` lines)** at the top of each handoff:

```text
## Task Handoff Header (Anti-Drift)
- Goal & Non-Goals: <Core T1.x criteria + explicit Non-Goals>
- Write Scope & Constraints: <Write Scope / Read-Only / Isolated Context / Locked Interface Contract>
- Known Pitfalls: <Top 1-2 matching DO / DO NOT rules from outside-review.md, or None>
```

---

## 3. Root-Assumption Reset & Legacy Invariant Check

- **Root-Assumption Reset (Retry #2)** *(Planning, Review & Execution)*: When the same defect, test failure, or review mismatch repeats on **Retry #2**, stop patching inside the current assumption. Explicitly test three resets:
  1. *Wrong layer?* (Should the invariant live in the caller, data model, or boundary instead?)
  2. *False assumption?* (Does the codebase or upstream contract actually behave differently?)
  3. *Simpler approach?* (Is there a simpler mechanism that eliminates the failure mode?)
- **Legacy Invariant Check** *(Bug Diagnosis & Legacy Edits)*: Before deleting or rewriting awkward legacy logic in `score-diagnose` or Bugfix Path, check `git blame`/callers to identify what original safety invariant or edge case that code was protecting so the root-cause fix preserves valid guarantees.

---

## 4. Retry Circuit Breaker (Max 2 Attempts)

When implementation enters fixation (**`>= 2` failed fix attempts** on the same failure or circular edits):
1. **Stop Editing Immediately** — do not stack a 3rd speculative patch.
2. **Log Verified Error Facts Only** — record exact failing command, error output, and proven file/line facts; discard unverified hypotheses.
3. **Reset Context cleanly** — re-read the Task Handoff Header + target files cleanly from disk (or, in `tote-apply`, spawn a fresh-context `coder-agent` with only the verified facts and reset diagnosis).

---

## 5. User Preferences & Repo Conventions

Read optional user preference settings from `./nlp-spec/context/standards/tooling.md` (configured via `setup`):
- **Question Depth & Autonomy**: Respect `grilling_depth` (`terse` | `balanced` | `thorough`) and `autonomy` (`high` | `balanced` | `guided`), and follow existing repository naming, architecture, and error-handling idioms before proposing changes.
- **Minimal High-Leverage Improvements**: Suggest cleaner contracts or simpler designs only with codebase-grounded evidence and `(Recommended)` options—never unsolicited rewrites.
