# NLP Vocabulary Guide

This guide is written for **readers who already know Neuro-Linguistic Programming (NLP)**.

To maximize instruction-following accuracy and speed on local and hosted LLMs, the agent prompts, skills, and templates in this repository are written in **plain software-engineering language**. Use the tables below to immediately see which NLP model or concept powers every **primary agent**, **subagent**, **skill**, and **protocol** in `nlp-agent`.

---

## 1. Primary Agents

| Agent ID | NLP Role / Model | Plain Engineering Role | What It Does |
| :--- | :--- | :--- | :--- |
| `tote` | **Everyday T.O.T.E. Loop** (`Test -> Operate -> Test -> Exit`) + Meta-Model + Break State | Everyday Engineering & Spec Agent | Handles daily features, bugfixes, UI/Figma tasks, and single-module work with minimal artifacts (`specs/` + `task.md`), sequential TDD, and a fresh-context `tote-reviewer` exit check. |
| `tote-heavy` | **Consultant (Meta-Position)** running the full **T.O.T.E.** hierarchy | Heavy-Planning & Architecture Orchestrator | Orchestrates multi-module epics, architectures, and full apps from the neutral Meta-Position—coordinating Deep Context, Requirements Brief (`target-1.md`), isolated feature/bug roles, sub-task splitting, and Release Audit (`target-2.md`). |

---

## 2. Subagents (All 16)

| Subagent ID | NLP Model / Role | Plain Engineering Role | What It Does |
| :--- | :--- | :--- | :--- |
| `context-scout` | **Sensory Calibration & Pre-Frame Discovery** (MVI + Vault Recall) | Context & Docs Scout | Read-only first pass that gathers repo files, canonical specs, ADRs, stale-spec git history, external library docs, and past Local Vault playbooks into an immutable `evidence-pack.md`. |
| `deep-systems-thinking` | **NLP Systems Thinking** (Dilts' 5 Logical Levels + Bateson Cybernetic Feedback Loops) | Architecture Impact Scan | Maps runtime/call-flow layers, cascading side effects (reinforcing loops), safety guards (balancing loops), hidden couplings, and the minimal intervention seam. |
| `deep-meta-mirror` | **NLP Meta-Mirror** (Dilts' 4 Perceptual Positions: `1st Self`, `2nd Other [2A/2B]`, `3rd Observer`, `4th Reframe`) | Contract & Consumer Audit | Compares module internals (`1st`) against user UX & callers/tests (`2nd`), diagnoses contract mismatches (`3rd`), and proposes the boundary fix (`4th`). |
| `tote-target-1` | **T.O.T.E. Test 1 (`T1`) — Well-Formed Outcome (`WFO`)** + Meta-Model Precision + Chunking | Requirements Brief | Captures the verbatim request, resolves ambiguities via codebase-first clarifying questions, freezes testable criteria (`T1.x`) and deferred unknowns (`D1.x`), and picks the execution path. |
| `tote-simple-operation` | **T.O.T.E. Simple Operate (`O`)** | Direct Implementer | Implements straightforward tasks directly (`DIRECT_APPLY`) with delta specs when a full plan would overengineer it; runs read-only (`SPEC_ONLY`) inside child sub-tasks. |
| `tote-subagent` | **Nested Child T.O.T.E. (`Chunking Down`)** | Sub-Task Orchestrator | Splits a large task into planning-only child loops (up to depth 2) under `subtotes-spec/` without mutating source code, bubbling unresolved `D1.x` decisions up to the parent audit. |
| `tote-target-2` | **T.O.T.E. Test 2 (`T2`) & Congruent Exit** + Independent **S.C.O.R.E. Ecology (`E`)** | Release Auditor | Leaf-level (`subagent: deny`) adversarial auditor verifying `target-1.md` match, independent regression/anti-masking checks, `DEF-*` gates, scoped tests/UI parity, and zero overengineering (`OE-*`) before Exit. |
| `disney-dreamer` | **Walt Disney — The Dreamer** (Information-Blinded) | UX & Behavior Spec | Runs in isolated context (no code reads in Round 1) to define problem motivation, ideal outcome, capabilities, user/system flows, and non-goals in `vision.md`. |
| `disney-realist` | **Walt Disney — The Realist** | Technical Planner | Grounds `vision.md` in `evidence-pack.md` and the actual repo, writing delta specs (`./specs/`) and the living `task.md` (`STATUS: DRAFT`) directly. |
| `disney-critic` | **Walt Disney — The Critic** (Critique the Plan, Not the Dreamer) | Plan Reviewer | Independently stress-tests `task.md` and `./specs/` against `vision.md` and real source code in `critique.md` using constructive engineering questions. |
| `score-diagnose` | **S.C.O.R.E. — Symptoms (`S`) + Causes (`C`)** + Positive-Intention Reframe | Root-Cause Analyst | Stays strictly in the problem space: captures symptoms, browser evidence, and contrast boundaries, traces execution/`git blame` to the broken invariant, and checks legacy invariants before removal. |
| `score-remedy` | **S.C.O.R.E. — Outcome (`O`) + Resources (`R`)** | Fix Planner | Defines restored invariants (`./specs/`) and writes the minimal root-cause fix plan (`remedy.md` + `task.md`) using existing codebase helpers, leaving independent Ecology (`E`) audit to `tote-target-2`. |
| `coder-agent` | **Operate Executor** + State Anchoring + Break State Recovery | Scoped Implementer | Implements one assigned task group strictly inside its `Write Scope` using TDD (Red -> Green), scoped build/test/browser checks, and a 2-attempt Retry Circuit Breaker. |
| `tote-reviewer` | **Lean T.O.T.E. Test 2 (`T2`) & 3rd-Position Observer Audit** | Universal Fresh-Context Auditor | No-edit (`edit: deny`), fresh-context auditor for `tote` (`PLAN`/`CODE`), `tote-apply` waves, and standalone PR/branch reviews (`PR` scope) with test-runner access, deterministic spec validation, live browser/Figma checks, and `[BLOCKER]` vs `[NIT]` floor. |
| `report-agent` | **Chunking Up (High-Level Summary)** | User Report Writer | Optional subagent (runs only when requested) that writes executive-level `report.md` and `work-report.md` without low-level code clutter. |
| `modeling-agent` | **NLP Modeling Excellence** (Deep vs. Surface Structure) + **Contrastive Modeling** | Engineering Playbook & Retrospective | Extracts reusable patterns (`modeling-excellence.md`) and lessons from human PR reviews (`outside-review.md`) into the user's Local Knowledge Vault before task archiving. |

---

## 3. Skills (All 11)

| Skill ID | NLP Model / Concept | Plain Engineering Workflow | What It Does |
| :--- | :--- | :--- | :--- |
| `tote-spec` | **Outer T.O.T.E. Strategy** | Spec-Driven Verification Loop | Top-level orchestration workflow managing `FAST_PATH`, `evidence-pack.md`, frozen `target-1.md`, Phase 2 routing, `tote-target-2` audit rounds, and Exit. |
| `deep-context` | **Deep Systems Thinking + Meta-Mirror** | Deep Context Analysis | Runs `deep-systems-thinking` and/or `deep-meta-mirror` at `Depth 1` into `./nlp-spec/changes/<task-id>/context/deep/` when surface MVI isn't enough. |
| `disney-spec` | **Walt Disney Creative Strategy** | 3-Stage Feature Design | Orchestrates isolated `disney-dreamer` -> `disney-realist` -> `disney-critic` rounds (default max 3) for complex features and architectures. |
| `score-spec` | **S.C.O.R.E. Problem-Solving Model** | Root-Cause Bug Investigation | Orchestrates `score-diagnose` (`S+C`) -> `score-remedy` (`O+R`) with independent regression/anti-masking audit (`E`) in `tote-target-2`. |
| `setup` | **Rapport & Calibration + Resource Mapping** | Environment & Tooling Setup | Detects and records build/test commands, browser/Figma/docs/VCS providers, Local Vault path, and user preferences (`grilling_depth`, `autonomy`) in `tooling.md`. |
| `add-context` | **Sensory Map & Indexing** (MVI) | Project Context & Index Setup | Creates `./nlp-spec/context/navigation.md`, project standards, and indexes specs/vault files via `spec-index.py`. |
| `nlp-explore` | **3rd-Position / Meta-Position Exploration** | Read-Only Exploration Partner | Interactive read-only thinking and ASCII-diagram exploration grounded in the codebase and `./nlp-spec/` without editing code. |
| `tote-apply` | **Structured Operate (`O`) + Feedback Loops** | Verified Wave Execution | Executes `task.md` sequentially by default across 3 clean stages (`coder-agent` TDD -> fresh-context reviewer -> final `tote-target-2` `CODE` audit), ticking checkboxes and committing per unit. |
| `tote-finalize` | **Exit + Modeling Excellence Transfer** | Spec Sync, Vault Export & Archive | Validates delta specs via `nlp-sync.py`, merges into canonical specs, syncs only deviation/migration ADRs, runs `modeling-agent` for the Local Vault, and archives/cleans up the task folder. |
| `nlp-commit` | **Clean Chunking of Verified Units** | Scoped Conventional Commits | Stages only verified task files explicitly by path (`git add <path>`) and creates clean conventional commits (never `git add -A` or `git push --force`). |
| `asd-ste100` | **Language Precision (Simplified Technical English)** | Opt-In Documentation Linter | Optional ASD-STE100 writing rules and deterministic linter (`ste-lint.py`) enabled only when `ste_lint: true` or requested. |

---

## 4. NLP Concepts & Protocols -> Engineering Terms Used in Prompts

| NLP Concept | Plain Engineering Term in Prompts | Where It Applies |
| :--- | :--- | :--- |
| **Well-Formed Outcome (`WFO`)** | **Acceptance Criteria & Scope** *(Expected Behavior, Affected Modules/Triggers, Write Scope/Helpers, Testable Criteria, Regression Guardrails)* | `target-1.md`, `tote-target-1`, `tote-heavy` |
| **Meta-Model Precision Pass** *(Deletions, Generalizations, Distortions)* | **Ambiguity Check** *(Missing Metrics, Unbounded Rules/Edge Cases, Vague Goals)* | `tote`, `tote-heavy`, `tote-target-1`, `DEF-SPEC` |
| **State Anchoring** *(Outcome / Boundary / Vault Anchor)* | **Task Handoff Header** *(Goal & Non-Goals, Write Scope & Constraints, Known Pitfalls)* | `tote-heavy`, `tote-subagent`, `tote-apply`, `coder-agent` |
| **Cognitive Reframing** *(Retry #2 Context/Constraint Reframe)* | **Root-Assumption Reset (Retry #2)** *(check wrong layer, false assumption, or simpler approach)* | `tote`, `tote-heavy`, `tote-target-2`, `coder-agent` |
| **Positive-Intention Reframe** | **Legacy Invariant Check** *(check `git blame`/callers for the edge case awkward legacy code protected)* | `tote` (Bugfix Path), `score-diagnose` |
| **Break State Recovery** | **Retry Circuit Breaker (Max 2 Attempts)** *(stop patching, log verified error facts, re-read files cleanly)* | `tote`, `tote-apply`, `coder-agent` |
| **Rapport & Calibration** *(Pacing & Leading)* | **User Preferences & Repo Conventions** *(`grilling_depth`, `autonomy`, match existing code idioms)* | `setup`, `tooling.md`, `tote`, `tote-target-1` |
| **Information / Implementation Blinding** | **Isolated Context (No Code Reads in Round 1)** | `disney-dreamer`, `disney-spec` |
| **Systemic Ecology (`E`)** | **Regression & Side-Effect Check / Anti-Masking Audit** | `target-1.md`, `score-remedy`, `tote-target-2` |
| **5 NLP Logical Levels & Cybernetic Feedback Loops** | **System Impact Map, Cascading Side Effects & Safety Guards** | `deep-systems-thinking` |
| **4 Meta-Mirror Perceptual Positions** | **Interface Friction Analysis** *(Module Internals, User UX & Callers, Contract Mismatches, Proposed Boundary Fix)* | `deep-meta-mirror` |
| **Deep Structure vs. Surface Structure** | **Reusable Pattern vs. Task-Specific Example** | `modeling-agent`, `modeling-excellence.md` |
| **Winning T.O.T.E. Micro-Strategy** | **What Worked** *(Key Scoping Insight, Minimal Intervention Seam, Proof Test)* | `modeling-agent`, `modeling-excellence.md` |
| **NLP Contrastive Modeling** | **Human PR Review Diff Analysis** | `modeling-agent`, `outside-review.md` |
| **`STATUS: CONGRUENT_EXIT`** *(preserved status token)* | **Approved for Exit** *(status string kept verbatim for `nlp-sync.py`)* | `tote-target-2`, `task.md`, `nlp-sync.py` |
