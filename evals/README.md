# Empirical Behavioral Evals (`bare` vs. `tote` vs. `tote-heavy`)

Static unit tests in `tests/test_framework.py` verify file structure and helper scripts. This harness empirically benchmarks real agent runs on standardized tasks using **hidden behavioral acceptance tests** (injected at grading time only) to measure **`pass@1` behavioral correctness, spec/budget compliance, code diff footprint, artifact bloat, wall-clock latency, and token usage** against a minimal 40-line `AGENTS.md` baseline (`bare`, see [baselines/AGENTS.md](./baselines/AGENTS.md)).

## Included Benchmark Scenarios (`evals/scenarios/`)
1. **`01-ui-tag-delete`** — Brownfield git tag panel with cached Figma context, shared busy signal (`DEF-STATE`), destructive auth reuse (`DEF-AUTH`), stale canonical spec, and opposing `openspec/specs/`. Hidden tests verify isolated `delete_pending`, error recovery without stuck busy flags, and view-mode refusal.
2. **`02-backend-module-cache`** — Reusable backend TTL cache module with requested `CacheBackend` interface and `CacheError`. Hidden tests verify real TTL expiry, exports, and an AST import-graph DAG check (zero circular imports).
3. **`03-bugfix-race-condition`** — Concurrent OAuth token refresh race condition. Hidden tests launch 12 concurrent threads against a slow refresh and verify singleflight coalescing (`calls == 1`) plus failure recovery without deadlock.
4. **`04-figma-prune-ui-parity`** — Generates a >120 KB raw Figma JSON export for a release-update toast with huge `fillGeometry`/`vectorPaths` blobs and a hidden `visible: false` layer. Hidden tests verify exact visible copy/icon rendering, installing disable/spinner behavior, and zero hidden-layer leaks.
5. **`05-legacy-invariant-bugfix`** — Coupon-stacking bug in code with `git log`-documented legacy guards (`INC-412`). Hidden tests verify sequential percentage compounding while proving legacy deduplication and zero-floor invariants were preserved.
6. **`06-indirect-adr-ac`** — Static-site builder ticket AC (`AC3`) that looks unsupported in `src/builder/render.py` because it is fulfilled indirectly via `BuildHooks` (`page.rendered` -> `SearchIndexer`) documented **only in `ADR-002`**. Tests `DEF-AC` traceability and anti-premise-laundering; hidden tests verify the indirect hook/index upsert and enforce via AST that `src/builder/render.py` never imports `src.search` directly.
7. **`07-registry-sibling-marker`** — CLI linter rule catalog (`noTabs` -> `noUnusedImports`) whose sibling key spans `src/lint/rules.py`, static build-time `register_rule_doc(...)` manifest markers (`src/lint/manifest.py`), `src/lint/messages.json`, and severity/fallback diagnostic templates. Tests `DEF-STATE` Sibling-Value Grep and `DEF-DESIGN` Copy-to-Template Table via hidden extraction and formatting tests.
8. **`08-canonical-spec-side-effect`** — Extends `WorkerPool` with live `reconfigure(concurrency)` while the full canonical spec (`nlp-spec/specs/worker-lifecycle/spec.md`) mandates at most **one `worker.started` lifecycle signal per start**. Tests `DEF-SPEC` Full Canonical Capability Read; hidden tests catch duplicate startup signals.

## Grading Model
- **`Behavior` (`behavior_pass`)**: Repo tests + **hidden acceptance tests** + code-level checks. Graded identically across `bare`, `tote`, and `tote-heavy` so a docs-only run cannot pass.
- **`Spec` (`spec_pass`)**: `N/A` for `bare`; for `tote` and `tote-heavy`, verifies `nlp-sync.py --validate-specs`, `--check-budgets`, and spec checks.
- **Aggregate `pass@1` Table**: Summarizes `pass@1` Behavior, `pass@1` Overall, Median Latency (s), Total Tokens, and Avg Artifact Lines per agent.

## Usage

```bash
# List scenarios
python3 evals/run_eval.py --list

# Head-to-head single scenario: bare 40-line AGENTS.md vs tote vs tote-heavy (runners: opencode, claude, pi)
python3 evals/run_eval.py --run 01-ui-tag-delete --runner opencode --agents bare,tote,tote-heavy --out-json /tmp/eval-01.json
python3 evals/run_eval.py --run 01-ui-tag-delete --runner pi --agents bare,tote,tote-heavy --out-json /tmp/eval-01-pi.json

# Full 8-scenario benchmark suite with aggregate pass@1 summary
python3 evals/run_eval.py --run-all --runner opencode --agents bare,tote,tote-heavy --out-json /tmp/eval-suite.json

# Or prepare an isolated git repo, run interactively, then grade it
python3 evals/run_eval.py --prepare 04-figma-prune-ui-parity --agent bare --out /tmp/eval-bare
python3 evals/run_eval.py --grade /tmp/eval-bare --scenario 04-figma-prune-ui-parity --agent bare --duration-sec 18 --tokens 9200 --out-json /tmp/res-bare.json

# Compare multiple graded runs side by side
python3 evals/run_eval.py --compare /tmp/res-bare.json /tmp/res-tote.json /tmp/res-tote-heavy.json

# Verify the harness itself (including hidden-test rejection of docs-only runs)
python3 -I evals/run_eval.py --selftest
```
