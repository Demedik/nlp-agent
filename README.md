# NLP-Agent

![NLP-Agent — Neuro-Linguistic Programming for AI Coding Agents](./assets/banner.png)

`nlp-agent` is a multi-agent specification and execution framework for **OpenCode (v1 and v2)**, **Claude Code**, and **Pi ([pi.dev](https://pi.dev/))** on **macOS, Linux, and Windows**. It combines structured requirements scoping, ambiguity checks, isolated feature design and root-cause bug investigation roles, adversarial fresh-context review gates, retry circuit breakers, and post-task engineering playbooks with Minimal Viable Information (MVI) discovery and optional Simplified Technical English (`asd-ste100`). Familiar with NLP? See [vocabulary.md](./vocabulary.md) for a complete NLP guide explaining what every agent, subagent, skill, and protocol does.

---

## Choosing Your Primary Agent: Everyday (`tote`) vs. Heavy Planning (`tote-heavy`)

Both primary agents share the exact same `./nlp-spec/changes/<task-id>/` contract (`specs/`, `task.md`, `assets/`, `nlp-sync.py --validate-specs`, and `tote-finalize`), so you can pick the right weight per task or escalate mid-task without migration:

| Agent                               | Best For                                                                                 | Workflow Weight                                                                                                                                                              |
| :---------------------------------- | :--------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`tote`** _(Everyday Default)_     | Daily features, bugfixes, UI/Figma tasks, and single-module changes                      | Fast local/hosted execution: `context-scout` + minimal artifacts (`specs/` + `task.md`) + sequential TDD + fresh-context `tote-reviewer`                                     |
| **`tote-heavy`** _(Heavy Planning)_ | Multi-module architectures, big multi-stage features, foundational modules, or full apps | Deep context (`deep-systems-thinking` / `deep-meta-mirror`), isolated feature-design / root-cause roles, contract-first `SUB_TOTE` decomposition, wave execution, and vault playbooks |

---

## Core Architecture (`tote-heavy` — Heavy Planning)

Every task runs through an outer **Spec-Driven Verification Loop** inside `./nlp-spec/changes/<task-id>/` (see [vocabulary.md](./vocabulary.md) for the NLP guide to every agent, subagent, and skill):

```mermaid
flowchart TD
    REQ["User Request"] --> P0{"Phase 0: Localized <= 3 files,<br/>clear intent, no spec requested?"}

    P0 -- "Yes (FAST_PATH)" --> FAST["Direct Edit + Scoped Verify<br/>(Tests / Browser / Figma)<br/>Skip ./nlp-spec/"]
    FAST --> DONE_FAST(["Done"])

    P0 -- "No (or escalates)" --> CTX["MVI & Deep Context<br/>context-scout -> context/evidence-pack.md<br/>(+ on-demand deep-systems-thinking / deep-meta-mirror)"]
    CTX --> T1["Phase 1: Requirements Brief (target-1.md)<br/>Orchestrator forms & freezes target-1.md directly<br/>(Ambiguity Check + clarifying questions; tote-target-1 in SUB_TOTE)"]

    subgraph P2["Phase 2: Role-Isolated Plan or Implement"]
        direction LR
        SIMPLE["Direct Implementer<br/>tote-simple-operation<br/>(DIRECT_APPLY at Depth 0; SPEC_ONLY in SUB_TOTE)<br/>-> tote-spec/operation.md"]
        SUB["Sub-Task Split<br/>tote-subagent (planning-only)<br/>-> subtotes-spec/draft-tasks.md"]
        DISNEY["3-Stage Feature (disney-spec)<br/>disney-dreamer (isolated R1) -> vision.md<br/>disney-realist -> ./specs/ + task.md [DRAFT]<br/>disney-critic -> critique.md [CRITIQUE_APPROVED]"]
        SCORE["Root-Cause Bug (score-spec)<br/>score-diagnose -> diagnosis.md<br/>score-remedy -> remedy.md + ./specs/ + task.md [DRAFT]"]
    end

    T1 --> SIMPLE
    T1 --> SUB
    T1 --> DISNEY
    T1 --> SCORE

    SIMPLE --> T2
    SUB --> T2
    DISNEY --> T2
    SCORE --> T2

    T2["Phase 3: Release Audit (tote-target-2, subagent: deny)<br/>tote-spec/target-2.md (<= 80 lines)<br/>Requirements Match vs target-1.md + Regression/Anti-Masking Audit<br/>+ nlp-sync.py --validate-specs + Scoped Tests + OE-* Hunt + Browser/Figma Parity"]

    T2 -- "NEEDS_REVISION / TARGET_MODIFIED<br/>(Retry #2: Root-Assumption Reset)" --> P2
    T2 -- "STATUS: CONGRUENT_EXIT" --> EXIT["Phase 4: Exit<br/>Direct Impl: code + delta specs<br/>Plan: flip task.md -> STATUS: CONGRUENT_EXIT<br/>(SUB_TOTE merges child draft-tasks.md; optional report-agent -> report.md)"]

    EXIT --> APPLY["Execute (tote-apply)<br/>Sequential 3-stage waves:<br/>coder-agent TDD -> tote-reviewer -> leaf tote-target-2 CODE audit"]
    APPLY --> COMMIT["Commit (nlp-commit)<br/>Scoped conventional commits"]
    COMMIT --> FINALIZE["Finalize (tote-finalize)<br/>Sync ./nlp-spec/specs & adrs<br/>+ modeling-agent -> Local Vault<br/>+ archive/clean workspace"]
```

0. **Zero-Ceremony Fast Path (`FAST_PATH`)**: For localized edits touching **<= 3 files** with clear intent and no requested spec/plan (e.g., copy fixes, CSS/UI tweaks, single-function edits), the Orchestrator skips `./nlp-spec/changes/<task-id>/` and subagent ceremony completely—editing directly, verifying with scoped tests/build (and live Browser/Figma checks for UI), and escalating automatically to the full spec loop if hidden complexity emerges.
1. **MVI Evidence Pack, Local Knowledge Vault & Deep Context (`context-scout`, `deep-systems-thinking`, `deep-meta-mirror`)**: `context-scout` reads `./nlp-spec/context/navigation.md`, canonical specs, ADRs, matching playbooks from your configured **Local Knowledge Vault**, source files, and version-specific external library docs in one fast pass; the Orchestrator persists it once into an immutable **`context/evidence-pack.md`** so downstream roles read grounded evidence directly without re-scouting. On-demand `deep-systems-thinking` (Architecture Impact Scan) and `deep-meta-mirror` (Contract & Consumer Audit) run at `Depth 1` when cross-module or contract ambiguity requires deeper analysis.
2. **Direct Requirements Brief (`target-1.md`)**: At Depth 0, the Orchestrator runs an **Ambiguity Check** (resolving missing metrics, unbounded rules, and vague goals while respecting optional user preferences in `tooling.md`) and forms and freezes `target-1.md` (Acceptance Criteria & Scope) directly with the user (no proxy bounce), asking codebase-first clarifying questions with `(Recommended)` answers and `"Don't know"` deferral (`D1.x`) when critical gaps remain. (`tote-target-1` remains available for isolated scoping passes and child `SUB_TOTE` loops.)
3. **Role-Isolated Execution with Isolated Context & Task Handoff Headers**:
   - Subagent handoffs stamp a compact **Task Handoff Header** (`Goal & Non-Goals [T1.x]`, `Write Scope & Constraints`, `Known Pitfalls [top outside-review.md DO NOTs]`) per [nlp-precision-protocols.md](./skills/tote-spec/references/nlp-precision-protocols.md) to prevent drift across waves and `SUB_TOTE` depth.
   - **Direct Implementer (`tote-simple-operation`)**: At Depth 0 (`Mode: DIRECT_APPLY`), implements straightforward changes directly in the codebase, updates `tote-spec/operation.md`, writes delta specs (`./nlp-spec/changes/<task-id>/specs/<capability-path>/spec.md`), and gathers `D1.x` clues. Inside `SUB_TOTE`, runs strictly in `Mode: SPEC_ONLY`.
   - **Sub-Task Split (`tote-subagent`)**: Splits a large task (`SUB_TOTE`) into planning-only child loops under `./nlp-spec/changes/<task-id>/subtotes-spec/<sub-task-id>/` (up to `Max Depth: 2`), producing `<sub-tote-dir>/draft-tasks.md`.
   - **3-Stage Feature Design (`disney-spec`)**: Strictly isolates `disney-dreamer` _(UX/Behavior Spec, isolated from implementation files in Round 1 -> `vision.md`)_, `disney-realist` _(Technical Plan, reads `vision.md` + `evidence-pack.md` -> writes directly to `./specs/` + living `task.md` in `STATUS: DRAFT`)_, and `disney-critic` _(Plan Reviewer -> `critique.md`, flipping `task.md` to `STATUS: CRITIQUE_APPROVED`)_.
   - **Root-Cause Bug Investigation (`score-spec`)**: Strictly separates Problem Space (`score-diagnose`: Root-Cause Analyst + Legacy Invariant Check -> `diagnosis.md`), Solution Space (`score-remedy`: Fix Planner -> `remedy.md`, `./specs/`, and living `task.md` in `STATUS: DRAFT`), and Independent Regression & Anti-Masking Audit (inside fresh-context `tote-target-2`) so the fix author never self-grades its own regression gate.
4. **Independent Release Audit (`tote-target-2`, `subagent: deny`)**: Reviews the finished implementation/plan or final `CODE` against frozen `target-1.md` in compact pointer-only `target-2.md` (`<= 80` lines), running deterministic `nlp-sync.py --validate-specs --check-budgets`, real scoped build/test commands in `CODE` scope, applicable gates in `skills/tote-spec/references/review-gates.md` (including the Ambiguity Check under `DEF-SPEC`), and the 6-category Overengineering Proof Hunt (`OE-*`). Emits a **Root-Assumption Reset (Retry #2)** directive when the same defect recurs (paired with **Retry Circuit Breaker** recovery during `tote` / `tote-apply` implementation). Sole gatekeeper that authorizes flipping `task.md` frontmatter `verdict:` to `STATUS: CONGRUENT_EXIT`.
5. **Exit, Sequential 3-State Execution (`tote-apply`) & Finalization (`tote-finalize`)**: For `DISNEY_SPEC` and `SCORE_SPEC`, `Exit` flips living `task.md` frontmatter in place to `STATUS: CONGRUENT_EXIT` (zero plan rewriting); for `SUB_TOTE`, merges child `draft-tasks.md` into root `task.md`. `tote-apply` executes `task.md` sequentially by default across 3 clean stages (`coder-agent` TDD -> fresh-context reviewer -> leaf `tote-target-2` `CODE` + live test/browser audit), and `tote-finalize` syncs canonical specs/ADRs, runs `modeling-agent` for your Local Knowledge Vault, and archives or cleans up the task workspace.
6. **Optional High-Level User Reporting (`report-agent`)**: Runs only when the user asks for a report. Writes `report.md` without details when no task is completed, and also writes `work-report.md` when tasks are completed.

---

## Installation & Updating (macOS, Linux & Windows)

`nlp-agent` provides cross-platform install and update scripts for **macOS**, **Linux**, and **Windows**, targeting **OpenCode v2** (`.opencode/`), **OpenCode v1** (`.opencode/agent/` + `.opencode/agents/`), **Claude Code** (`.claude/agents/`, `.claude/skills/`, `.claude/commands/`), **Pi ([pi.dev](https://pi.dev/))** (`.pi/agents/`, `.pi/skills/`, `.pi/prompts/` or `~/.pi/agent/` globally, compatible with native Pi skills/prompts and `pi-subagents`), or **all** runtimes at once:

- **macOS & Linux (Bash / Zsh)**: `./install.sh` and `./update.sh`
- **Windows (PowerShell)**: `.\install.ps1` and `.\update.ps1`
- **Windows (CMD)**: `install.bat` and `update.bat`
- **Any OS (Python 3)**: `python3 install.py` and `python3 update.py`

```bash
# macOS / Linux — Install for OpenCode v2 (.opencode/), OpenCode v1, Claude Code (.claude/), Pi (.pi/), or all
./install.sh                    # OpenCode v2 (default: .opencode/)
./install.sh --opencode-v1      # OpenCode v1 (.opencode/agent/ + .opencode/agents/)
./install.sh --claude           # Claude Code (.claude/agents/, .claude/skills/, .claude/commands/)
./install.sh --pi               # Pi / pi.dev (.pi/agents/, .pi/skills/, .pi/prompts/)
./install.sh --all              # OpenCode (.opencode/), Claude Code (.claude/), and Pi (.pi/)
./install.sh --global           # Global config (~/.config/opencode, ~/.claude with --claude, or ~/.pi/agent with --pi)
```

```powershell
# Windows (PowerShell or CMD)
.\install.ps1                   # OpenCode v2 (.opencode\)
.\install.ps1 --opencode-v1     # OpenCode v1
.\install.ps1 --claude          # Claude Code (.claude\)
.\install.ps1 --pi              # Pi / pi.dev (.pi\)
.\install.ps1 --all             # OpenCode, Claude Code, and Pi
.\install.ps1 --global          # Global config (%USERPROFILE%\.config\opencode, .claude, or .pi\agent)
install.bat --all               # Windows CMD equivalent
```

If target files already exist and differ from the source files, the installer backs them up under `<target-dir>/.backup-<timestamp>/` before copying. Pass `--no-backup` to skip backups or `--dry-run` to preview changes.

### Agnostic Model Capacity Routing (Optional)

Every agent declares an abstract `capacity:` tier (`fast-discovery`, `balanced-execution`, or `deep-reasoning`) with zero hardcoded provider names. By default, no `model:` field is injected so every agent inherits your runtime's active model.

To route lightweight scouting/build agents to a faster local or hosted model while reserving your flagship model for reasoning, pass optional tier bindings to `install.py` / `update.py` (or set `NLP_AGENT_MODEL_FAST`, `NLP_AGENT_MODEL_BALANCED`, `NLP_AGENT_MODEL_DEEP`):

```bash
# Example: map any local or cloud model IDs accepted by OpenCode, Claude Code, or Pi
./install.sh \
  --model-fast "<your-fast-model-id>" \
  --model-balanced "<your-balanced-model-id>" \
  --model-deep "<your-deep-reasoning-model-id>"

# Or load from a JSON file: {"fast-discovery": "...", "balanced-execution": "...", "deep-reasoning": "..."}
./install.sh --model-map ./models.json
```

Saved bindings are persisted in `<target-dir>/registry.json` (`capacityModels`) and preserved automatically across `./update.sh` runs (pass `--clear-models` to revert to inheriting the runtime default).

### Agnostic MCP Prefixes & Auditor Shell Commands (Optional)

By default, `install.py` / `update.py` pre-allow common test/lint/typecheck runners (`pytest`, `uv run pytest`, `vitest`, `bun test`, `npm`/`pnpm`/`yarn`, `cargo`, `go`, `dotnet`, `mvn`, `gradle`, `flutter`, `make`, `just`, etc.) with an `ask` fallback on auditors (`tote-target-2` and `tote-reviewer`, while still denying mutating git/file commands), plus common MCP prefixes (`opencode-browse_*`, `figma_*`, `figma-dev-mode_*`, `framelink_*`, `mcp_figma_*`, `playwright_*`, `context7_*`, `github_*`).

If your project uses custom MCP server names or custom test/validator commands, declare them in `./nlp-spec/context/standards/tooling.md` (`mcp_design_tools`, `mcp_browser_tools`, `extra_shell_allow`, `spec_validate_cmd` — auto-read on install/update) or pass them via CLI / env vars (`NLP_AGENT_MCP_*`, `NLP_AGENT_ALLOW_SHELL`):

```bash
./install.sh \
  --mcp-design "talk-to-figma,custom_figma_*" \
  --mcp-browser "stagehand" \
  --allow-shell "bazel test*,./scripts/check.sh*"
```

Saved bindings (`mcpSlotTools`, `extraShellAllow`) are persisted in `<target-dir>/registry.json` across `./update.sh` runs (pass `--clear-tooling` to reset).

### Updating Previous Versions (`update.sh` / `update.ps1` / `update.bat` / `update.py`)

Run the update script for your operating system to upgrade an existing OpenCode (v1/v2), Claude Code, and/or Pi (`https://pi.dev/`) installation from a previous version. It detects the installed version and target format, backs up modified or obsolete files, installs new and updated agents and skills, and removes legacy files. It also migrates active `./nlp-spec/changes/<task-id>/` task workspaces and runs self-tests:

```bash
# macOS / Linux
./update.sh --dry-run           # Preview changes without modifying files
./update.sh                     # Auto-detect and update installed .opencode/, .claude/, and/or .pi/ in current project
./update.sh --claude            # Update Claude Code (.claude/)
./update.sh --pi                # Update Pi / pi.dev (.pi/ or ~/.pi/agent/ with --global)
./update.sh --opencode-v1       # Update OpenCode v1 (.opencode/)
./update.sh --all --global      # Update global OpenCode, Claude Code, and Pi installations
```

```powershell
# Windows (PowerShell or CMD)
.\update.ps1 --dry-run
.\update.ps1
.\update.ps1 --pi
.\update.ps1 --all
update.bat
```

---

## Included Agents & Subagents

| ID                      | Mode       | Category       | File                              | Responsibility                                                                                                                                                                                                            |
| :---------------------- | :--------- | :------------- | :-------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `tote`                  | `primary`  | `orchestrator` | `agents/tote.md`                  | Everyday primary agent for daily features, bugfixes, UI/Figma work, and single modules (`specs/` + `task.md`, sequential TDD, `tote-reviewer`)                                                                            |
| `tote-heavy`            | `primary`  | `orchestrator` | `agents/tote-heavy.md`            | Heavy-planning primary orchestrator for foundational modules, multi-stage features, epics, and apps                                                                                                                       |
| `tote-reviewer`         | `subagent` | `execution`    | `agents/tote-reviewer.md`         | Universal no-edit (`edit: deny`) fresh-context auditor for `tote` (`PLAN`/`CODE`), `tote-apply` waves, and standalone PR/branch reviews (`PR` scope) with test-runner shell access, browser/Figma checks, and `DEF-*` / `OE-*` gates |
| `context-scout`         | `subagent` | `context`      | `agents/context-scout.md`         | Read-only MVI discovery across `./nlp-spec/`, Local Knowledge Vault playbooks, repo files, and version-specific external library docs                                                                                     |
| `deep-systems-thinking` | `subagent` | `context`      | `agents/deep-systems-thinking.md` | Architecture Impact Scan (Depth 1): maps runtime/call-flow layers, cascading side effects, safety guards, couplings, and minimal seams in `./nlp-spec/changes/<task-id>/context/deep/` and links in `deep-context.md` |
| `deep-meta-mirror`      | `subagent` | `context`      | `agents/deep-meta-mirror.md`      | Contract & Consumer Audit (Depth 1): analyzes module internals, user UX, callers/tests, contract mismatches, and boundary fixes in `./nlp-spec/changes/<task-id>/context/deep/` and links in `deep-context.md` |
| `tote-target-1`         | `subagent` | `tote-spec`    | `agents/tote-target-1.md`         | Saves verbatim user message, forms Requirements Brief (Acceptance Criteria & Scope), asks codebase-first clarifying questions, sets guardrails |
| `tote-simple-operation` | `subagent` | `tote-spec`    | `agents/tote-simple-operation.md` | Depth 0 (`DIRECT_APPLY`): implements simple changes directly & writes delta specs. Inside `SUB_TOTE` (`SPEC_ONLY`): read-only spec/impact map |
| `tote-subagent`         | `subagent` | `tote-spec`    | `agents/tote-subagent.md`         | Runs isolated planning-only child loops when a large task splits (never mutates live source code during planning) |
| `tote-target-2`         | `subagent` | `tote-spec`    | `agents/tote-target-2.md`         | Leaf-level (`subagent: deny`) Release Auditor: requirements match, independent regression & anti-masking audit, and Overengineering Exit Gate with scoped test-runner access |
| `disney-dreamer`        | `subagent` | `disney-spec`  | `agents/disney-dreamer.md`        | Isolated UX/Behavior Spec role (no implementation reads in Round 1) defining capabilities, ideal flows, and non-goals in `vision.md` |
| `disney-realist`        | `subagent` | `disney-spec`  | `agents/disney-realist.md`        | Technical Plan role translating `vision.md` + `context/evidence-pack.md` directly into `./specs/` and living `task.md` (`STATUS: DRAFT`) |
| `disney-critic`         | `subagent` | `disney-spec`  | `agents/disney-critic.md`         | Independent Plan Reviewer stress-testing `task.md` + `./specs/` against `vision.md` and repo in `critique.md` |
| `score-diagnose`        | `subagent` | `score-spec`   | `agents/score-diagnose.md`        | Root-Cause Analyst: maps symptoms, contrast boundaries, browser evidence, root cause, causal chain & siblings in `diagnosis.md` |
| `score-remedy`          | `subagent` | `score-spec`   | `agents/score-remedy.md`          | Fix Planner: defines restored invariants (`./specs/`) and writes the surgical fix plan directly to `remedy.md` + living `task.md` (`STATUS: DRAFT`), deferring independent regression audit to `tote-target-2` |
| `coder-agent`           | `subagent` | `execution`    | `agents/coder-agent.md`           | Implements one assigned task unit within its strict `Write Scope`, running scoped TDD build/lint/test & live browser UI checks inside its loop                                                                            |
| `report-agent`          | `subagent` | `reporting`    | `agents/report-agent.md`          | Optional (if user asked): writes `report.md` and `work-report.md`                                                                                                                                                         |
| `modeling-agent`        | `subagent` | `archiving`    | `agents/modeling-agent.md`        | Invoked by `tote-finalize`: extracts a reusable engineering playbook (`modeling-excellence.md`), analyzes any human PR review feedback (`outside-review.md`), and saves both to Local Knowledge Vault |

---

## Included Skills & Utilities

| Skill ID        | Path                            | Purpose                                                                                                                                                                                                                                |
| :-------------- | :------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tote-spec`     | `skills/tote-spec/SKILL.md`     | Top-level spec-driven verification and orchestration workflow                                                                                                                                                                          |
| `deep-context`  | `skills/deep-context/SKILL.md`  | Deep context orchestration workflow (`deep-systems-thinking` -> `deep-meta-mirror`)                                                                                                                                                    |
| `disney-spec`   | `skills/disney-spec/SKILL.md`   | 3-stage feature design workflow (UX/Behavior Spec -> Technical Plan -> Plan Reviewer)                                                                                                                                                  |
| `score-spec`    | `skills/score-spec/SKILL.md`    | 2-stage root-cause bug investigation workflow (`score-diagnose` -> `score-remedy`)                                                                                                                                                     |
| `setup`         | `skills/setup/SKILL.md`         | Agnostic environment, plugin, and MVI tooling capability setup in `./nlp-spec/context/`                                                                                                                                                |
| `add-context`   | `skills/add-context/SKILL.md`   | Creates `./nlp-spec/context/navigation.md` and MVI standards                                                                                                                                                                           |
| `nlp-explore`   | `skills/nlp-explore/SKILL.md`   | Interactive read-only exploration and ASCII-diagram partner grounded in `./nlp-spec/`                                                                                                                                                  |
| `tote-apply`    | `skills/tote-apply/SKILL.md`    | Executes `./nlp-spec/changes/<task-id>/task.md` directly in verified waves using execution subagents & unified `tote-target-2`                                                                                                         |
| `tote-finalize` | `skills/tote-finalize/SKILL.md` | Verifies completion via `nlp-sync.py`, merges delta specs into `./nlp-spec/specs/`, saves only deviation/migration ADRs to `./nlp-spec/adrs/`, runs `modeling-agent` for the local vault, and archives or cleans up the task workspace |
| `nlp-commit`    | `skills/nlp-commit/SKILL.md`    | Creates scoped conventional commits per completed unit                                                                                                                                                                                 |
| `asd-ste100`    | `skills/asd-ste100/SKILL.md`    | Opt-in Simplified Technical English rules and deterministic linter (`ste_lint: true` in `tooling.md` or on explicit request)                                                                                                           |

### Command-Line Scripts & Test Suite

- **Framework Verification Suite (`tests/test_framework.py`)**:

  ```bash
  python3 -m unittest discover -s tests -v
  ```

- **MVI Section Indexer (`spec-index.py`)**:
  ```bash
  python3 -I skills/add-context/scripts/spec-index.py --root ./nlp-spec --top 8 "<keywords>"
  ```
- **Task Status, Spec Validator, Budget Checker, ADR Sync & Archive Helper (`nlp-sync.py`)**:
  ```bash
  python3 -I skills/tote-finalize/scripts/nlp-sync.py --selftest
  python3 -I skills/tote-finalize/scripts/nlp-sync.py --status --task <task-id>
  python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --check-budgets --task <task-id>
  python3 -I skills/tote-finalize/scripts/nlp-sync.py --sync-adrs --task <task-id>
  python3 -I skills/tote-finalize/scripts/nlp-sync.py --archive --task <task-id> --action archive --reports both
  ```
- **Pre-Context Figma JSON Pruner (`figma-prune.py`)**:
  ```bash
  python3 -I skills/tote-spec/scripts/figma-prune.py --selftest
  python3 -I skills/tote-spec/scripts/figma-prune.py --input raw-figma.json --node-id 12:34 --format markdown
  ```
- **Empirical Behavioral Eval Suite (`evals/run_eval.py` — `bare` vs. `tote` vs. `tote-heavy`)**:
  ```bash
  python3 evals/run_eval.py --list
  python3 evals/run_eval.py --run-all --runner opencode --agents bare,tote,tote-heavy --out-json /tmp/eval-suite.json
  ```
- **ASD-STE100 Linter (`ste-lint.py`)**:
  ```bash
  python3 -I skills/asd-ste100/scripts/ste-lint.py --selftest
  python3 -I skills/asd-ste100/scripts/ste-lint.py --disable passive-voice,present-perfect <file.md>
  ```

---

## License & Attribution

This project uses the MIT License (see [LICENSE](./LICENSE)). See [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for attribution details covering `darrenhinde/OpenAgentsControl`, `danyuchn/asd-ste100-skill`, `mattpocock/skills`, and `Fission-AI/OpenSpec`.
