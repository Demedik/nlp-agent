---
name: add-context
description: >-
  Initialize or update ./nlp-spec/context/navigation.md and Minimal Viable
  Information (MVI) project context files. Helps context-scout and T.O.T.E.
  agents load only the context required for each task.
---

# Add Context & MVI Navigation Skill (`add-context`)

> **Source:** Adapted from [darrenhinde/OpenAgentsControl](https://github.com/darrenhinde/OpenAgentsControl) by Darren Hinde, MIT License (see `LICENSE` and `THIRD_PARTY_NOTICES.md`).
> Local changes: Adapted for `./nlp-spec/context/navigation.md` and the T.O.T.E. specification workflow in ASD-STE100 Strict mode.

Create and maintain Minimal Viable Information (MVI) context files under `./nlp-spec/context/`. `context-scout` uses these files to load only the project standards needed for a task.

---

## 1. Directory Structure Inside `./nlp-spec/context/`

```text
./nlp-spec/
├── context/
│   ├── navigation.md               # Root MVI routing index read by context-scout
│   ├── standards/
│   │   ├── tooling.md              # Agnostic environment & plugin capabilities (managed by setup skill)
│   │   ├── code-quality.md         # Language conventions, naming, and error handling
│   │   ├── testing.md              # Test runner, fixtures, and assertion patterns
│   │   └── security.md             # Input checks, auth rules, and secret boundaries
│   └── architecture/
│       └── overview.md             # High-level module boundaries and data flow
├── specs/<capability-path>/spec.md # Canonical main specs
└── adrs/<capability-path>/<slug>.md# Canonical main ADRs
```

*(Note: If the repository also uses `.opencode/context/core/navigation.md`, keep it synchronized with `./nlp-spec/context/navigation.md`.)*

---

## 2. Step-by-Step Workflow

### Step 1: Scan Existing Repository Context
1. Inspect `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `README.md`, linter configs, and test directories using `read`, `grep`, and `glob`.
2. Check if `./nlp-spec/context/navigation.md`, `./nlp-spec/specs/`, or `./nlp-spec/adrs/` already exist.
3. If the user asks to add a specific standard or pattern, extract it directly from the prompt or referenced files. If key project choices are missing and cannot be inferred from the repository, ask 1 to 3 concise questions.

### Step 2: Write or Update Evidence-Anchored MVI Context Files
1. Keep every context file under **200 lines** so `context-scout` can load small, focused slices (MVI principle).
2. Write one file per concern under `./nlp-spec/context/standards/` or `./nlp-spec/context/architecture/`.
3. **Include Source Evidence Anchors (`<file>:<line>`)**: Cite real repository file paths and line numbers for every architectural boundary or coding convention. This keeps every standard grounded in the codebase rather than assumptions.
4. Include one short code example and explicit `DO` / `DO NOT` bullets in each standard file.

### Step 3: Update `./nlp-spec/context/navigation.md` & Optional Root Pointer
1. Create or update `./nlp-spec/context/navigation.md` using [templates/navigation.md](./templates/navigation.md).
2. Map each task category (feature design, bug fix, implementation, testing, documentation) to the exact file paths in `./nlp-spec/context/`, `./nlp-spec/specs/`, and `./nlp-spec/adrs/`.
3. Test lexical section lookup over `./nlp-spec/` using:
   ```bash
   python3 -I skills/add-context/scripts/spec-index.py --root ./nlp-spec --top 5 "<domain keyword>"
   ```
4. If the user asks to link `AGENTS.md` (or `CLAUDE.md`) to `./nlp-spec/context/navigation.md`, present the proposed pointer diff for user confirmation first (or route through `tote-target-2` when running inside T.O.T.E.).

### Step 4: Check Documentation with STE Linter
Run the STE linter on each new or updated Markdown file:
```bash
python3 -I skills/asd-ste100/scripts/ste-lint.py --disable passive-voice,present-perfect <file.md>
```
