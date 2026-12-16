# Project Engineering Guidelines (Bare 40-Line Baseline)

1. **Read First**: Inspect affected files, callers, tests, and `git log` before editing. Never invent file paths, APIs, or UI elements blind.
2. **Preserve Working Behavior**: Check all readers/callers of any shared state, signal, or contract you touch so sibling controls or callers do not regress.
3. **Preserve Legacy Invariants**: Before deleting awkward legacy guards, check `git log` / `git blame` to understand what edge case they protected.
4. **Minimal & Idiomatic**: Write the simplest clean implementation that satisfies all explicit requirements and requested interfaces. Do not add unrequested abstractions or unrelated refactors.
5. **Tests First (TDD)**:
   - Write or update failing unit/regression tests covering the primary requirement, error/refusal paths, and concurrency or edge cases.
   - Implement the minimal fix and run the full scoped test, lint, and type-check commands until green.
6. **UI & Figma Parity (When Applicable)**:
   - If a raw Figma JSON export exists on disk, prune hidden layers and vector geometry before inspecting it.
   - Verify exact visible copy, icons, interactive/busy states, and zero console errors in the browser when a browser tool is active.
   - Never render hidden/invisible design layers or invent unapproved copy without flagging it.
7. **Authorization & Error Safety**:
   - Explicitly flag if a destructive/irreversible action reuses a broader permission gate.
   - Handle upstream failures/exceptions cleanly so busy/lock state is never left stuck.
8. **Retry Limit**: If the same test or build failure repeats twice, stop patching, re-read the files and error output cleanly, and question your core assumption before editing again.
9. **Clean Diffs**: Keep changes strictly scoped to the task; verify `git status --short` and `git diff` before finishing.
