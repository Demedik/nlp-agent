---
project: `<project-name>`
browser_provider: `<OpenCode Browse | Playwright MCP | None>`
design_provider: `<Figma Plugin | Storybook | Local Assets Only | None>`
docs_provider: `<Context7 MCP | WebFetch | Offline Docs | None>`
vcs_provider: `<git CLI | gh CLI | GitHub MCP>`
mcp_browser_tools: `<None | custom browser MCP server or tool prefix, e.g., opencode-browse_*, my-browse_*>`
mcp_design_tools: `<None | custom design MCP server or tool prefix, e.g., figma-dev-mode_*, framelink_*>`
mcp_docs_tools: `<None | custom docs MCP server or tool prefix>`
mcp_vcs_tools: `<None | custom vcs MCP server or tool prefix>`
extra_shell_allow: `<None | extra test/lint/validator command prefixes for auditors, e.g., bazel test*, ./scripts/check.sh*>`
canonical_specs_root: `./nlp-spec/specs`
spec_validate_cmd: `<None | project spec validator CLI, e.g., openspec validate <change> --strict>`
local_vault_path: `<None | /path/to/local-vault>`
ste_lint: false
grilling_depth: `balanced` # terse | balanced | thorough (User Preferences: question depth)
autonomy: `balanced`       # high | balanced | guided (User Preferences: execution autonomy)
---

# Environment & Tooling Capabilities (MVI): `<project-name>`

> **Owner**: `setup` skill (`skills/setup/SKILL.md`)
> **Consumer**: `context-scout` -> routed to T.O.T.E., Operation, and execution subagents
> **Rule**: Keep subagents tool-agnostic. Bind project-specific plugins, MCP servers, and CLI commands here.

## 1. Build, Lint & Test Commands
- **Primary Languages & Runtime**: `<TypeScript / Python / Go / Rust>`
- **Package Manager**: `<pnpm / npm / uv / poetry / cargo / go>`
- **Build & Type-Check Command**: `<command>`
- **Code Linter Command**: `<command>`
- **Unit & Integration Test Command**: `<command>`
- **Built-In Spec Validator Command**: `python3 -I skills/tote-finalize/scripts/nlp-sync.py --validate-specs --task <task-id>`
- **External Project Spec Validator Command (Optional — set `spec_validate_cmd` above when repo uses an external spec CLI)**: `<None | command>`
- **Documentation Linter Command (Opt-In — run only when `ste_lint: true`)**: `python3 -I skills/asd-ste100/scripts/ste-lint.py --disable passive-voice,present-perfect <file.md>`

## 2. Agnostic Capability Providers

| Capability Slot | Status | Active Provider / Plugin | Primary Consumers |
| :--- | :--- | :--- | :--- |
| **Browser & UI Verification** | `<ACTIVE \| NONE>` | `<e.g., OpenCode Browse / Playwright MCP / None>` | `score-diagnose`, `coder-agent`, `tote-reviewer`, `tote-target-2`, `nlp-explore` |
| **Visual Design & Assets** | `<ACTIVE \| NONE>` | `<e.g., Figma Plugin / Storybook / Local Assets Only>` | `tote-target-1`, `disney-dreamer`, `disney-realist`, `coder-agent`, `tote-reviewer`, `tote-target-2` |
| **External Documentation** | `<ACTIVE \| NONE>` | `<e.g., Context7 MCP / WebFetch / Offline Docs>` | `context-scout` |
| **Source Control & PRs** | `<ACTIVE \| NONE>` | `<e.g., git CLI / gh CLI / GitHub MCP>` | `tote-reviewer`, `tote-target-2`, `nlp-commit` |
| **Local Knowledge Vault** | `<ACTIVE \| NONE>` | `<e.g., /path/to/local-vault / None>` | `context-scout` (reads), `modeling-agent`, `tote-finalize` (writes) |

## 3. Capability Usage & Guardrails

### 3.1 Browser & UI Verification (`<Provider or None>`)
- **When to Use**: Load when reproducing observable UI symptoms (`score-diagnose`), verifying live rendered changes during implementation (`coder-agent`), auditing rendered UI scenarios (`tote-reviewer`), checking final UI parity against Figma (`tote-target-2`), or exploring live flows (`nlp-explore`).
- **Invocation Pattern**: `<How the active browser tool or command is invoked in this environment>`
- **DO**: Capture observable DOM states, console errors, and screenshots once in `score-diagnose`. Save the summary to `./nlp-spec/changes/<task-id>/assets/browser-context.md` and images in `./nlp-spec/changes/<task-id>/assets/` so downstream agents read cached evidence.
- **DO NOT**: Run mutating browser actions against production URLs or repeat bug-reproduction sessions unnecessarily.

### 3.2 Visual Design & Assets (`<Provider or None>`)
- **When to Use**: Load whenever the user request or `target-1.md` references a design link (such as a Figma URL) or images in `./nlp-spec/changes/<task-id>/assets/`.
- **Invocation Pattern**: `<How the active design plugin or tool fetches frames, tokens, or component specs>`
- **DO**: Fetch frames, tokens, and snapshots once in `tote-target-1` into `./nlp-spec/changes/<task-id>/assets/figma-context.md` (using `skills/tote-spec/templates/figma-context.md`) and `./nlp-spec/changes/<task-id>/assets/`. Downstream subagents read `figma-context.md` first and check its UI parity matrix in the browser.
- **DO NOT**: Hardcode raw design values when matching design tokens exist in the repository.

### 3.3 External Documentation (`<Provider or None>`)
- **When to Use**: Load in `context-scout` when a task depends on version-specific third-party library APIs.
- **Invocation Pattern**: `<How the active documentation provider queries version-specific docs>`
- **DO**: Check the installed package version in the repository manifest before querying external docs.
- **DO NOT**: Guess API signatures from stale training data when an active documentation provider is available.

### 3.4 Source Control & PRs (`<Provider or None>`)
- **When to Use**: Load in `tote-reviewer` when reviewing pull requests or branch diffs (`PR` scope), and in `nlp-commit` when staging verified task units.
- **Invocation Pattern**: `<How PR diffs and git operations are invoked>`
- **DO**: Stage files explicitly by path (`git add <path>`).
- **DO NOT**: Use `git add -A`, `git add .`, or `git push --force`.

## 4. User Preferences & Repo Conventions (Optional)
- **Question Depth (`grilling_depth`)**: `terse` (minimal questions, lean on codebase defaults) | `balanced` *(default)* | `thorough` (walk every decision branch).
- **Autonomy (`autonomy`)**: `high` (execute clear defaults directly) | `balanced` *(default)* | `guided` (confirm trade-offs before implementation).
- **Repo Conventions**: Match existing naming, error-handling, and architectural conventions before proposing refactors.
- **Domain Glossary / Preferred Terms** *(optional)*: `<None | key team terms to preserve verbatim>`
