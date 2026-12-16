# Project Context Navigation Index (MVI): `<project-name>`

> **Owner**: `add-context` skill
> **Consumer**: `context-scout` (`agents/context-scout.md`)
> **Rule**: Load only the files that match the active task domain.

## 1. Quick Project Profile
- **Primary Languages & Runtime**: `<TypeScript / Python / Go / Rust>`
- **Build & Type-Check Command**: `<command>`
- **Test Runner Command**: `<command>`
- **Documentation Linter**: `python3 -I skills/asd-ste100/scripts/ste-lint.py --disable passive-voice,present-perfect <file.md>`

## 2. Task-to-Context Routing Map

| Task Domain | Priority | Context Path | When to Load |
| :--- | :--- | :--- | :--- |
| **Environment & Tooling** | `CRITICAL` | `./nlp-spec/context/standards/tooling.md` | UI/design links, browser reproduction, external docs, builds, PR reviews |
| **Architecture & Boundaries** | `CRITICAL` | `./nlp-spec/context/architecture/overview.md` | New modules, cross-module changes (`disney-spec`) |
| **Canonical Specs** | `CRITICAL` | `./nlp-spec/specs/<capability>/spec.md` | Any task touching an existing capability |
| **Canonical ADRs** | `CRITICAL` | `./nlp-spec/adrs/<capability>/<slug>.md` | Before proposing or implementing design changes |
| **Code Quality Standards** | `HIGH` | `./nlp-spec/context/standards/code-quality.md` | Writing or reviewing code (`coder-agent`, `tote-reviewer`) |
| **Testing Standards** | `HIGH` | `./nlp-spec/context/standards/testing.md` | Writing or running tests (`coder-agent`, `tote-reviewer`, `score-spec`) |
| **Security Rules** | `HIGH` | `./nlp-spec/context/standards/security.md` | Auth, input handling, external I/O |
