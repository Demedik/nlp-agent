---
name: setup
description: >-
  Configure agnostic project tooling, plugins, MCP capabilities, and build or
  test commands in ./nlp-spec/context/standards/tooling.md and
  ./nlp-spec/context/navigation.md for MVI routing.
---

# Agnostic Environment & Tooling Setup Skill (`setup`)

Configure and maintain an agnostic capability profile under `./nlp-spec/context/`. Do not hardcode specific plugins inside subagent prompts. Instead, `setup` maps active environment tools into `./nlp-spec/context/standards/tooling.md` and registers them in `./nlp-spec/context/navigation.md`.

`context-scout` reads `./nlp-spec/context/navigation.md` (and `tooling.md`) during Phase 1 of every task. Downstream subagents (`tote-target-1`, `disney-realist`, `score-diagnose`, `coder-agent`, `tote-reviewer`, and `tote-target-2`) receive only the relevant MVI capability slice for their task domain.

---

## 1. Directory Structure Inside `./nlp-spec/context/`

```text
./nlp-spec/
├── context/
│   ├── navigation.md               # Root MVI routing index read by context-scout
│   ├── standards/
│   │   ├── tooling.md              # Agnostic capability bindings (Browser, Design, Docs, Build/Test, VCS)
│   │   ├── code-quality.md         # Language conventions, naming, and error handling
│   │   ├── testing.md              # Test runner, fixtures, and assertion patterns
│   │   └── security.md             # Input checks, auth rules, and secret boundaries
│   └── architecture/
│       └── overview.md             # High-level module boundaries and data flow
├── specs/<capability-path>/spec.md # Canonical main specs
└── adrs/<capability-path>/<slug>.md# Canonical main ADRs
```

---

## 2. Agnostic Capability Slots

Map external plugins, MCP servers, and CLI tools to seven standard capability slots:

| Capability Slot | Purpose | Example Providers | MVI Subagent Consumers |
| :--- | :--- | :--- | :--- |
| **Build, Lint & Test** | Compile code, run linters, and execute unit or integration tests | `npm`, `pytest`, `cargo`, `go test`, `ste-lint.py` | `coder-agent`, `tote-reviewer`, `tote-target-2` |
| **Browser & UI Checks** | Reproduce UI bugs, cache DOM/console/screenshot state in `./nlp-spec/changes/<task-id>/assets/browser-context.md`, inspect live UI during coding, and verify UI parity | OpenCode Browse, Playwright MCP, Chrome DevTools MCP, `None` | `score-diagnose` (caches once), `coder-agent` (live UI check), `tote-reviewer`, `tote-target-2` (final UI parity), `nlp-explore` |
| **Visual Design & Assets** | Fetch design specs, tokens, layouts, and snapshots once into `./nlp-spec/changes/<task-id>/assets/figma-context.md` and `./nlp-spec/changes/<task-id>/assets/` | Figma plugin/MCP, Penpot, Storybook, local assets only, `None` | `tote-target-1` (caches once), `disney-dreamer`, `disney-realist`, `coder-agent`, `tote-reviewer`, `tote-target-2` (read cache first) |
| **External Documentation** | Fetch version-accurate library API signatures and usage docs | Context7 MCP, WebFetch/WebSearch, local docs, `None` | `context-scout` |
| **Source Control & PRs** | Read pull request diffs, branch histories, and repository metadata | `git` CLI, `gh` CLI, GitHub MCP | `tote-reviewer`, `nlp-commit`, `score-diagnose`, `tote-target-2` |
| **Local Knowledge Vault** | Save engineering playbooks (`modeling-excellence.md`) and non-deviation task notes on finalize, and retrieve past playbooks/PR lessons on future tasks | Local folder path, Obsidian vault path, `./nlp-spec/changes/<task-id>/symlink/vault`, `None` | `context-scout` (reads), `modeling-agent`, `tote-finalize` (writes) |
| **Model Capacity Tiers** *(optional)* | Agnostic mapping of `fast-discovery`, `balanced-execution`, and `deep-reasoning` to any runtime/local model IDs | `install.py` / `update.py` `--model-fast`, `--model-balanced`, `--model-deep`, `--model-map`, or `NLP_AGENT_MODEL_*` env vars (`None` = inherit runtime default) | All agents via `capacity:` frontmatter |

---

## 3. Step-by-Step Setup Workflow

### Step 1: Discover Repository & Runtime Capabilities
1. Inspect repository manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`) using `read`, `grep`, and `glob` to detect build, lint, and test commands.
2. Inspect runtime configuration folders (`.opencode/`, `.claude/`, `.pi/`, or active environment tool lists) to detect installed plugins, browser tools, design integrations, and MCP servers.
3. Check if `./nlp-spec/context/navigation.md` and `./nlp-spec/context/standards/tooling.md` already exist.

### Step 2: Review Capability Bindings with the User
1. Present the detected capability profile across all seven slots (`Build, Lint & Test`, `Browser & UI Checks`, `Visual Design & Assets`, `External Documentation`, `Source Control & PRs`, `Local Knowledge Vault`, and optional `Model Capacity Tiers`).
2. Provide a `(Recommended)` value for each slot based on your discovery scan.
3. Ask the user to approve or adjust which plugins or tools to register. Set any unused capability slot to `None`.

### Step 3: Write `./nlp-spec/context/standards/tooling.md`
1. Create or update `./nlp-spec/context/standards/tooling.md` using [templates/tooling.md](./templates/tooling.md). If the repository already maintains canonical specs in another directory (detected via `**/specs/**/spec.md`) or uses an external spec validator CLI, set `canonical_specs_root` and `spec_validate_cmd` in frontmatter so `context-scout`, `tote-target-2`, and `nlp-sync.py` use them automatically.
2. If the project uses custom MCP tool prefixes (for example `figma-dev-mode_*`, `framelink_*`, `mcp_figma_*`, or a custom browser server) or custom test/lint commands not covered by standard runners, record them in `mcp_browser_tools`, `mcp_design_tools`, `mcp_docs_tools`, `mcp_vcs_tools`, and `extra_shell_allow` in `tooling.md` frontmatter. Remind the user to re-run `./update.sh` (or `./install.sh`) so `install.py` / `update.py` automatically syncs those permissions into installed subagents (or pass `--mcp-design`, `--mcp-browser`, `--mcp-map`, `--allow-shell`).
3. Optionally set **User Preferences & Repo Conventions** fields (`grilling_depth`, `autonomy`) in frontmatter and Section 4 per [nlp-precision-protocols.md](../tote-spec/references/nlp-precision-protocols.md) so `tote` and `tote-target-1` match the user's preferred question depth, autonomy, and repository idioms.
4. Keep the file under **200 lines** to preserve Minimal Viable Information (MVI) efficiency.
3. For each active capability slot, record:
   - **Provider**: The agnostic name and active plugin, MCP server, or CLI command.
   - **When to Use**: The exact task triggers (such as when a Figma link is present in `target-1.md`, or when a UI bug requires browser reproduction).
   - **DO / DO NOT Rules**: Concrete guardrails (for example, save exported design snapshots into `./nlp-spec/changes/<task-id>/assets/` and never mutate files outside the assigned `Write Scope`).

### Step 4: Register Routing in `./nlp-spec/context/navigation.md`
1. If `./nlp-spec/context/navigation.md` does not exist yet, initialize it from `skills/add-context/templates/navigation.md`.
2. Ensure the **Task-to-Context Routing Map** in `./nlp-spec/context/navigation.md` includes `./nlp-spec/context/standards/tooling.md` so `context-scout` loads it for UI, design, browser verification, external library, build, and review tasks.
3. If `.opencode/context/core/navigation.md` exists in the repository, keep it synchronized with `./nlp-spec/context/navigation.md`.

### Step 5: Check Section Lookup & STE Linter Compliance
1. Test MVI section indexing over `./nlp-spec/`:
   ```bash
   python3 -I skills/add-context/scripts/spec-index.py --root ./nlp-spec --top 5 "tooling browser design build"
   ```
2. *(Optional — only when `ste_lint: true` in `tooling.md` or explicitly requested)* Run the ASD-STE100 linter on created or modified Markdown files:
   ```bash
   python3 -I skills/asd-ste100/scripts/ste-lint.py --disable passive-voice,present-perfect ./nlp-spec/context/standards/tooling.md ./nlp-spec/context/navigation.md
   ```
