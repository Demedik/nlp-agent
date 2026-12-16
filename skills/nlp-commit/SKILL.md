---
name: nlp-commit
description: >-
  Use this skill when the user asks to commit code or changes. Also use it
  when a workflow step (such as tote-apply) creates a scoped git commit.
---

# NLP Git Commit Skill (`nlp-commit`)

**Mandatory Pre-Commit Rule**: Load and re-read the active commit skill **before every single commit** — never write commit messages from memory across multi-commit tasks.

---

## 0. Check Repo-Local Commit Skill & Conventions First (Precedence Rule)

Before formatting a commit message:
1. Check for a repository-local commit skill or commit policy (for example `.claude/skills/commit/SKILL.md`, `.opencode/skills/commit/SKILL.md`, `.pi/skills/commit/SKILL.md`, `AGENTS.md`, `CLAUDE.md`, or `./nlp-spec/context/standards/tooling.md`).
2. Inspect `git log -n 5 --format=%B` if needed to confirm repository trailers and prefixes.
3. **Precedence**: Repository-specific commit rules (such as required `Co-Authored-By:` trailers, ticket prefixes, or custom body rules) **override** the defaults below. Apply the defaults in Sections 1–3 for anything not overridden by the repo's own `commit` skill.

---

## 1. Commit Message Convention

### Subject Format
Format: `{type}({TICKET-OR-TASK-ID}): {description}` (or `{type}: {description}` when no ticket/task ID applies). Maximum **72** characters.

- **`type`**: `feat`, `fix`, `hotfix`, `chore`, `refactor`, or `test`
  - `test` — used only when the commit consists solely of tests (new specs, test helpers, fixtures, mocks). A bug fix that includes its regression test uses `fix`.
- **`TICKET-OR-TASK-ID`**:
  - Extract the ticket ID from the current git branch name when present (e.g., `PROJ-1042`), or use the active `<task-id>` from `./nlp-spec/changes/<task-id>/` if appropriate to the repository's convention.
  - If no ticket ID exists, omit the parentheses entirely (e.g., `chore: add linter configuration`). Never use placeholders such as `(none)`, `(void)`, or `(null)`.
- **`description`**:
  - Short summary starting with a lowercase letter.
  - Use imperative mood (`add`, `fix`, `update`, `remove` — never `added`, `fixed`, `updated`).
  - Do not end the subject line with a period.

Examples:
- `feat(PROJ-104): add session timeout guard to auth middleware`
- `fix(PROJ-219): resolve stream buffer race condition on disconnect`
- `hotfix: disable faulty webhook retry loop`
- `chore(PROJ-305): remove deprecated feature flag for legacy exporter`
- `test(PROJ-412): cover boundary cases for token refresh payload`

### Body Format
Separate the body from the subject with a single blank line:
- **Bullets Only (No Prose Paragraphs)**: Include a concise list of only the most important changes (up to 3–5 bullet items). **NEVER** write narrative prose paragraphs in the commit body.
- Start each bullet line with `- ` and write one active-voice sentence per bullet in `asd-ste100` Strict mode (one plain verb, no phrasal verbs).
- Include any repository-required trailers (such as `Co-Authored-By:` when required by the repo's `commit` skill or `AGENTS.md`/`CLAUDE.md`) separated by a blank line after the bullets.
- Omit trivial or obvious edits (formatting, import sorting, minor renames).
- Do not list every changed file path in the body.

Full commit example:

```text
feat(PROJ-104): add session timeout guard to auth middleware

- validate session expiration timestamp before refreshing tokens
- reject expired sessions with a deterministic 401 error code
- add regression tests for boundary expiration timestamps
```

---

## 2. Staging Rules

1. **Inspect First**: Always run `git status --short` before staging.
2. **Stage Explicitly by File Path**:
   - Use `git add <path> [<path> ...]`.
   - **Never** use `git add -A` or `git add .` — the working tree may contain unrelated user edits that must not be swept into the commit.
3. **One Logical Unit per Commit**:
   - Stage only the files belonging to the current logical change or task unit (plus any updated task checklist in `./nlp-spec/changes/<task-id>/`).
   - Never stage paths through `./nlp-spec/changes/<task-id>/symlink/` or any symlink pointing outside the git repository. Keep `./nlp-spec/` as a real repository folder and put external symlinks inside `./nlp-spec/changes/<task-id>/symlink/`.
   - If unrelated files have changes in the working tree, leave them unstaged and inform the user.
   - If you made two independent changes, create two separate commits.

---

## 3. Pre-Commit Hooks & Execution

- Commit directly without asking for confirmation unless a pre-commit hook or conflict blocks the commit.
- If the repository runs pre-commit hooks (such as formatters or linters) that change staged files, allow them to run and never pass `--no-verify`.
- If a pre-commit hook fails with lint or test errors, fix the underlying issue, re-stage the affected files by path, and run `git commit` again.
