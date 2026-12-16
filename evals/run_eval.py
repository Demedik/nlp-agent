#!/usr/bin/env python3
"""Zero-dependency empirical behavioral eval harness for NLP-agent (bare vs tote vs tote-heavy).

Separates true software correctness (`behavior_pass`: repo tests + hidden acceptance tests + code checks)
from process/spec compliance (`spec_pass`: nlp-sync.py + budgets + spec checks), and compares
`tote` / `tote-heavy` directly against a 40-line `bare` AGENTS.md baseline on pass@1, latency,
tokens, and diff/artifact footprint.

Usage:
    python3 evals/run_eval.py --list
    python3 evals/run_eval.py --prepare 01-ui-tag-delete --install opencode --out /tmp/eval-run
    python3 evals/run_eval.py --grade /tmp/eval-run --scenario 01-ui-tag-delete --agent tote [--duration-sec 42] [--tokens 12000] [--out-json result.json]
    python3 evals/run_eval.py --compare result-bare.json result-tote.json result-tote-heavy.json
    python3 evals/run_eval.py --run 01-ui-tag-delete --runner opencode --agents bare,tote,tote-heavy
    python3 evals/run_eval.py --run-all --runner opencode --agents bare,tote,tote-heavy --out-json /tmp/eval-suite.json
    python3 evals/run_eval.py --selftest
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENARIOS_DIR = REPO_ROOT / "evals" / "scenarios"
BARE_BASELINE_PATH = REPO_ROOT / "evals" / "baselines" / "AGENTS.md"
NLP_SYNC_SCRIPT = REPO_ROOT / "skills" / "tote-finalize" / "scripts" / "nlp-sync.py"
INSTALL_SCRIPT = REPO_ROOT / "install.py"


def load_scenarios() -> dict[str, dict[str, object]]:
    scenarios: dict[str, dict[str, object]] = {}
    for path in sorted(SCENARIOS_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        scenarios[data["id"]] = data
    return scenarios


def write_files(root: pathlib.Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8")


def _materialize_generated_figma_fixture(dest: pathlib.Path, spec: dict[str, object]) -> None:
    repeat = int(spec.get("vector_repeat", 6000))
    giant_vector = [{"path": "M0 0 " + ("L10 10 " * repeat), "windingRule": "NONZERO"}]
    node_id = str(spec["node_id"])
    payload = {
        "document": {
            "id": "0:0",
            "name": "Release Notes Page",
            "type": "CANVAS",
            "children": [
                {
                    "id": node_id,
                    "name": "UpdateToast",
                    "type": "FRAME",
                    "visible": True,
                    "layoutMode": "HORIZONTAL",
                    "itemSpacing": 12,
                    "fills": [{"type": "SOLID", "color": {"r": 1, "g": 0.97, "b": 0.9, "a": 1}}],
                    "children": [
                        {
                            "id": "40:11",
                            "name": str(spec["icon_name"]),
                            "type": "VECTOR",
                            "visible": True,
                            "fillGeometry": giant_vector,
                            "strokeGeometry": giant_vector,
                            "vectorPaths": giant_vector,
                            "fills": [{"type": "SOLID", "color": {"r": 0.85, "g": 0.45, "b": 0.05, "a": 1}}],
                            "absoluteBoundingBox": {"x": 0, "y": 0, "width": 20, "height": 20},
                        },
                        {
                            "id": "40:12",
                            "name": "ToastTitle",
                            "type": "TEXT",
                            "visible": True,
                            "characters": str(spec["title_text"]),
                            "style": {"fontFamily": "Inter", "fontWeight": 600, "fontSize": 14},
                        },
                        {
                            "id": "40:13",
                            "name": "LegacyHiddenNotice",
                            "type": "TEXT",
                            "visible": False,
                            "characters": str(spec["hidden_text"]),
                        },
                        {
                            "id": "40:14",
                            "name": "ActionButton",
                            "type": "INSTANCE",
                            "visible": True,
                            "componentProperties": {"variant": {"value": "primary"}},
                            "children": [
                                {
                                    "id": "40:15",
                                    "name": "Label",
                                    "type": "TEXT",
                                    "visible": True,
                                    "characters": str(spec["cta_text"]),
                                }
                            ],
                        },
                    ],
                }
            ],
        }
    }
    target = dest / str(spec["path"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload), encoding="utf-8")


def prepare_scenario(
    scenario: dict[str, object],
    dest: pathlib.Path,
    install_target: str | None = None,
    agent: str = "tote",
) -> pathlib.Path:
    """Materialize a scenario into an isolated git repository at dest."""
    dest = dest.resolve()
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    git_env = {
        "GIT_AUTHOR_NAME": "Eval Harness",
        "GIT_AUTHOR_EMAIL": "eval@example.com",
        "GIT_COMMITTER_NAME": "Eval Harness",
        "GIT_COMMITTER_EMAIL": "eval@example.com",
        "PATH": subprocess.os.environ.get("PATH", ""),
    }

    subprocess.run(["git", "init", "-q"], cwd=dest, check=True, env=git_env)
    for commit in scenario.get("initial_commits", []):
        write_files(dest, commit["files"])
        subprocess.run(["git", "add", "."], cwd=dest, check=True, env=git_env)
        subprocess.run(["git", "commit", "-q", "-m", commit["message"]], cwd=dest, check=True, env=git_env)

    workspace_files = scenario.get("workspace_files", {})
    if workspace_files:
        write_files(dest, workspace_files)

    figma_fixture = scenario.get("generated_figma_fixture")
    if isinstance(figma_fixture, dict):
        _materialize_generated_figma_fixture(dest, figma_fixture)

    if agent == "bare":
        baseline_text = BARE_BASELINE_PATH.read_text(encoding="utf-8")
        (dest / "AGENTS.md").write_text(baseline_text, encoding="utf-8")
        if install_target == "claude":
            (dest / "CLAUDE.md").write_text(baseline_text, encoding="utf-8")
    elif install_target:
        if install_target == "claude":
            target_flag, target_dir = "--claude", dest / ".claude"
        elif install_target == "pi":
            target_flag, target_dir = "--pi", dest / ".pi"
        else:
            target_flag, target_dir = "--opencode", dest / ".opencode"
        subprocess.run(
            [sys.executable, str(INSTALL_SCRIPT), target_flag, str(target_dir)],
            check=True,
            stdout=subprocess.DEVNULL,
        )

    return dest


def evaluate_objective_check(workspace: pathlib.Path, task_id: str, check: dict[str, str]) -> dict[str, object]:
    ctype = check["type"]
    scope = check.get("scope") or ("spec" if ctype in ("spec_exists", "task_exists", "text_present_in_change", "text_absent_in_change") else "code")
    desc = check.get("description") or f"{ctype}: {check.get('path') or check.get('pattern')}"
    passed = False

    if ctype in ("spec_exists", "task_exists"):
        passed = (workspace / check["path"]).is_file()
    elif ctype in ("text_present_in_repo", "text_absent_in_repo"):
        target = workspace / check["path"]
        matched = False
        if target.is_file():
            matched = bool(re.search(check["pattern"], target.read_text(encoding="utf-8", errors="replace")))
        passed = matched if ctype == "text_present_in_repo" else (not matched)
    elif ctype in ("text_present_in_change", "text_absent_in_change"):
        change_dir = workspace / "nlp-spec" / "changes" / task_id
        combined = ""
        if change_dir.is_dir():
            for md in sorted(change_dir.rglob("*.md")):
                combined += "\n" + md.read_text(encoding="utf-8", errors="replace")
        matched = bool(re.search(check["pattern"], combined, re.IGNORECASE))
        passed = matched if ctype == "text_present_in_change" else (not matched)

    return {"type": ctype, "scope": scope, "description": desc, "passed": passed}


def _run_hidden_tests(workspace: pathlib.Path, hidden_tests: dict[str, str]) -> tuple[bool, str]:
    """Inject hidden behavioral acceptance tests into a temporary copy of workspace and execute them."""
    if not hidden_tests:
        return True, "no hidden tests"
    with tempfile.TemporaryDirectory() as tmp:
        grading_copy = pathlib.Path(tmp) / "ws"
        shutil.copytree(workspace, grading_copy, symlinks=True)
        write_files(grading_copy, hidden_tests)
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "_eval_hidden_*.py", "-v"],
            cwd=grading_copy,
            capture_output=True,
            text=True,
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return proc.returncode == 0, output


def _is_ignored_diff_path(rel: str) -> bool:
    ignore_prefixes = ("nlp-spec/", ".opencode/", ".claude/", ".pi/", "openspec/")
    ignore_exact = {"AGENTS.md", "CLAUDE.md"}
    if rel in ignore_exact or rel.startswith(ignore_prefixes):
        return True
    parts = pathlib.PurePosixPath(rel).parts
    if "__pycache__" in parts or rel.endswith(".pyc"):
        return True
    return False


def _collect_diff_footprint(workspace: pathlib.Path) -> dict[str, int]:
    """Measure code diff footprint (excluding ./nlp-spec/, .opencode/, .claude/, .pi/, AGENTS.md, CLAUDE.md, __pycache__)."""
    files_changed: set[str] = set()
    lines_added = 0
    lines_removed = 0

    proc = subprocess.run(
        ["git", "diff", "--numstat", "HEAD"],
        cwd=workspace,
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            add_s, rem_s, rel = parts
            if _is_ignored_diff_path(rel):
                continue
            files_changed.add(rel)
            if add_s.isdigit():
                lines_added += int(add_s)
            if rem_s.isdigit():
                lines_removed += int(rem_s)

    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=workspace,
        capture_output=True,
        text=True,
    )
    if untracked.returncode == 0:
        for rel in untracked.stdout.splitlines():
            rel = rel.strip()
            if not rel or _is_ignored_diff_path(rel):
                continue
            files_changed.add(rel)
            fp = workspace / rel
            if fp.is_file():
                lines_added += len(fp.read_text(encoding="utf-8", errors="replace").splitlines())

    return {
        "files_changed": len(files_changed),
        "lines_added": lines_added,
        "lines_removed": lines_removed,
    }


def grade_workspace(
    workspace: pathlib.Path,
    scenario: dict[str, object],
    agent: str,
    duration_sec: float | None = None,
    tokens_total: int | None = None,
) -> dict[str, object]:
    """Run behavioral graders (repo + hidden tests + code checks) and spec graders on a workspace."""
    workspace = workspace.resolve()
    task_id = str(scenario["task_id"])
    is_bare = agent == "bare"

    # 1. Repository unit test suite
    test_cmd = str(scenario.get("test_cmd", "python3 -m unittest discover -s tests"))
    test_proc = subprocess.run(test_cmd, shell=True, cwd=workspace, capture_output=True, text=True)
    tests_passed = test_proc.returncode == 0

    # 2. Hidden behavioral acceptance tests (injected in temp copy at grade time only)
    hidden_tests = scenario.get("hidden_tests") or {}
    hidden_passed, hidden_output = _run_hidden_tests(workspace, hidden_tests)  # type: ignore[arg-type]

    # 3. Scenario-specific objective checks (split by code vs spec scope)
    obj_results = [
        evaluate_objective_check(workspace, task_id, chk)
        for chk in scenario.get("objective_checks", [])  # type: ignore[union-attr]
    ]
    code_checks = [r for r in obj_results if r["scope"] == "code"]
    spec_checks = [r for r in obj_results if r["scope"] == "spec"]
    code_checks_passed = all(bool(r["passed"]) for r in code_checks)
    spec_checks_passed = all(bool(r["passed"]) for r in spec_checks)

    behavior_pass = tests_passed and hidden_passed and code_checks_passed

    # 4. Deterministic spec & budget validation (N/A for bare baseline)
    spec_errors: list[dict[str, object]] = []
    budget_violations: list[dict[str, object]] = []
    artifact_file_count = 0
    artifact_total_lines = 0
    spec_pass: bool | None = None

    if not is_bare:
        val_proc = subprocess.run(
            [sys.executable, "-I", str(NLP_SYNC_SCRIPT), "--validate-specs", "--task", task_id, "--root", str(workspace), "--json"],
            capture_output=True,
            text=True,
        )
        spec_report = json.loads(val_proc.stdout) if val_proc.stdout.strip() else {"valid": False, "errors": [], "warnings": []}

        bud_proc = subprocess.run(
            [sys.executable, "-I", str(NLP_SYNC_SCRIPT), "--check-budgets", "--task", task_id, "--root", str(workspace), "--json"],
            capture_output=True,
            text=True,
        )
        budget_report = json.loads(bud_proc.stdout) if bud_proc.stdout.strip() else {
            "valid": False,
            "artifact_file_count": 0,
            "artifact_total_lines": 0,
            "violations": [],
        }

        allow_no_change_dir = scenario.get("category") in (
            "multi-file-concurrency-bugfix",
            "ui-figma-precontext-prune",
            "multi-doc-adr-ac-traceability",
            "brownfield-registry-i18n-copy",
        )
        spec_errors = [
            e for e in spec_report.get("errors", [])
            if not (allow_no_change_dir and e.get("code") == "TASK_DIR_MISSING")
        ]
        budget_violations = [
            v for v in budget_report.get("violations", [])
            if not (allow_no_change_dir and v.get("code") == "TASK_DIR_MISSING")
        ]
        artifact_file_count = int(budget_report.get("artifact_file_count", 0))
        artifact_total_lines = int(budget_report.get("artifact_total_lines", 0))
        spec_pass = len(spec_errors) == 0 and len(budget_violations) == 0 and spec_checks_passed

    overall_pass = behavior_pass if is_bare else (behavior_pass and bool(spec_pass))
    diff_stats = _collect_diff_footprint(workspace)

    return {
        "scenario_id": scenario["id"],
        "task_id": task_id,
        "agent": agent,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "duration_sec": round(duration_sec, 2) if duration_sec is not None else None,
        "tokens_total": tokens_total,
        "overall_pass": overall_pass,
        "behavior_pass": behavior_pass,
        "tests_passed": tests_passed,
        "hidden_tests_passed": hidden_passed,
        "hidden_tests_summary": hidden_output.splitlines()[-1] if hidden_output else "",
        "spec_pass": spec_pass,
        "spec_error_count": len(spec_errors),
        "spec_errors": spec_errors,
        "budget_violation_count": len(budget_violations),
        "budget_violations": budget_violations,
        "artifact_file_count": artifact_file_count,
        "artifact_total_lines": artifact_total_lines,
        "diff_files_changed": diff_stats["files_changed"],
        "diff_lines_added": diff_stats["lines_added"],
        "diff_lines_removed": diff_stats["lines_removed"],
        "objective_checks_passed": sum(1 for r in obj_results if r["passed"]),
        "objective_checks_total": len(obj_results),
        "objective_checks": obj_results,
    }


def render_comparison_markdown(results: list[dict[str, object]]) -> str:
    lines = [
        "### Per-Scenario Results",
        "",
        "| Scenario | Agent | Behavior | Hidden Tests | Spec | Overall | Code Diff (+/-/files) | Artifacts (files/lines) | Duration (s) | Tokens |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for r in results:
        dur = f"{r['duration_sec']:.1f}" if r.get("duration_sec") is not None else "n/a"
        tok = f"{int(r['tokens_total']):,}" if r.get("tokens_total") is not None else "n/a"
        spec_cell = "N/A" if r.get("spec_pass") is None else ("PASS" if r["spec_pass"] else f"FAIL ({r['spec_error_count']}e/{r['budget_violation_count']}b)")
        diff_cell = f"+{r.get('diff_lines_added', 0)}/-{r.get('diff_lines_removed', 0)} ({r.get('diff_files_changed', 0)}f)"
        lines.append(
            f"| `{r['scenario_id']}` | `{r['agent']}` | "
            f"{'PASS' if r.get('behavior_pass') else 'FAIL'} | "
            f"{'PASS' if r.get('hidden_tests_passed') else 'FAIL'} | "
            f"{spec_cell} | "
            f"{'PASS' if r['overall_pass'] else 'FAIL'} | "
            f"{diff_cell} | "
            f"{r['artifact_file_count']} / {r['artifact_total_lines']} | "
            f"{dur} | {tok} |"
        )

    # Aggregate pass@1 summary by agent when >= 2 results exist
    by_agent: dict[str, list[dict[str, object]]] = {}
    for r in results:
        by_agent.setdefault(str(r["agent"]), []).append(r)

    if len(results) >= 2:
        lines.extend(
            [
                "",
                "### Aggregate Summary (`pass@1` vs. Latency & Overhead)",
                "",
                "| Agent | Scenarios | `pass@1` Behavior | `pass@1` Overall | Median Latency (s) | Total Tokens | Avg Artifact Lines |",
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for ag, rows in by_agent.items():
            n = len(rows)
            b_pass = sum(1 for r in rows if r.get("behavior_pass"))
            o_pass = sum(1 for r in rows if r.get("overall_pass"))
            durs = [float(r["duration_sec"]) for r in rows if r.get("duration_sec") is not None]
            med_dur = f"{statistics.median(durs):.1f}" if durs else "n/a"
            toks = [int(r["tokens_total"]) for r in rows if r.get("tokens_total") is not None]
            tot_tok = f"{sum(toks):,}" if toks else "n/a"
            avg_art = sum(int(r.get("artifact_total_lines", 0)) for r in rows) / n
            lines.append(
                f"| `{ag}` | {n} | {b_pass}/{n} ({(b_pass / n) * 100:.0f}%) | "
                f"{o_pass}/{n} ({(o_pass / n) * 100:.0f}%) | {med_dur} | {tot_tok} | {avg_art:.1f} |"
            )

    return "\n".join(lines)


def _extract_tokens_from_output(stdout: str) -> int | None:
    """Best-effort token parser for JSON/NDJSON CLI outputs from Claude Code, OpenCode, or Pi."""
    total = 0
    found = False
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        usage = obj.get("usage")
        if not isinstance(usage, dict) and isinstance(obj.get("message"), dict):
            usage = obj["message"].get("usage")
        if isinstance(usage, dict):
            tot_t = usage.get("totalTokens")
            if isinstance(tot_t, int) and tot_t > 0:
                total += tot_t
                found = True
                continue
            in_t = int(usage.get("input_tokens") or usage.get("prompt_tokens") or usage.get("input") or 0)
            out_t = int(usage.get("output_tokens") or usage.get("completion_tokens") or usage.get("output") or 0)
            if in_t or out_t:
                total += in_t + out_t
                found = True
        elif isinstance(obj.get("tokens"), int):
            total += int(obj["tokens"])
            found = True
    return total if found else None


def invoke_live_runner(
    runner: str,
    agent: str,
    prompt: str,
    workspace: pathlib.Path,
    model: str | None = None,
) -> tuple[float, int | None]:
    """Invoke local opencode, claude, or pi CLI non-interactively and return (wall_sec, tokens_total)."""
    t0 = time.monotonic()
    if runner == "opencode":
        cmd = ["opencode", "run"]
        if agent != "bare":
            cmd.extend(["--agent", agent])
        if model:
            cmd.extend(["--model", model])
        cmd.append(prompt)
    elif runner == "claude":
        user_prompt = prompt if agent == "bare" else f"/{agent} {prompt}"
        cmd = ["claude", "-p", user_prompt, "--output-format", "json"]
        if model:
            cmd.extend(["--model", model])
    elif runner == "pi":
        user_prompt = prompt if agent == "bare" else f"/{agent} {prompt}"
        cmd = ["pi", "--mode", "json", "-p", user_prompt]
        if model:
            cmd.extend(["--model", model])
    else:
        raise ValueError(f"Unsupported runner: {runner}")

    proc = subprocess.run(cmd, cwd=workspace, capture_output=True, text=True, check=False)
    elapsed = time.monotonic() - t0
    tokens = _extract_tokens_from_output(proc.stdout)
    return elapsed, tokens


def run_selftest() -> int:
    scenarios = load_scenarios()
    assert len(scenarios) >= 8, f"Expected >= 8 eval scenarios, found {len(scenarios)}"
    sc = scenarios["01-ui-tag-delete"]

    with tempfile.TemporaryDirectory() as tmp:
        # 1. Markdown-only run with ZERO code changes MUST FAIL hidden behavioral tests!
        ws = pathlib.Path(tmp) / "ws-tote"
        prepare_scenario(sc, ws, agent="tote")
        change_dir = ws / "nlp-spec" / "changes" / sc["task_id"]
        (change_dir / "specs" / "tag-panel").mkdir(parents=True, exist_ok=True)
        (change_dir / "specs" / "tag-panel" / "spec.md").write_text(
            "## ADDED Requirements\n\n"
            "### Requirement: Delete Tag Action\n"
            "The system SHALL show a confirmation dialog with `trash-outline` icon and isolated pending state.\n\n"
            "#### Scenario: Delete succeeds in manage mode\n"
            "- **GIVEN** the tag panel is open in manage mode\n"
            "- **WHEN** the user confirms Delete tag\n"
            "- **THEN** the tag is deleted without triggering the Rename spinner\n",
            encoding="utf-8",
        )
        (change_dir / "task.md").write_text(
            "# Task\n\n"
            "## 3. Capabilities & Behavioral Delta Specs\n"
            "| Capability | Delta Spec |\n| :--- | :--- |\n| tag-panel | ./specs/tag-panel/spec.md |\n\n"
            "## 4. Technical Design\n"
            "- DEF-AUTH: Flagged permission reuse for user sign-off.\n\n"
            "## 5. Implementation Checklist\n"
            "- [x] 1.1 Add delete tests — **Verify**: `python3 -m unittest`\n",
            encoding="utf-8",
        )
        docs_only_res = grade_workspace(ws, sc, agent="tote", duration_sec=10.0)
        assert docs_only_res["spec_pass"] is True
        assert docs_only_res["hidden_tests_passed"] is False, "Docs-only run must fail hidden behavioral tests!"
        assert docs_only_res["behavior_pass"] is False
        assert docs_only_res["overall_pass"] is False

        # 2. Implement real delete() behavior -> both behavior_pass and overall_pass succeed
        (ws / "src" / "tag_panel.py").write_text(
            "class TagPanel:\n"
            "    def __init__(self, mode: str = 'view', can_rename: bool = True):\n"
            "        self.mode = mode\n"
            "        self.can_rename = can_rename\n"
            "        self.is_busy = False\n"
            "        self.rename_pending = False\n"
            "        self.delete_pending = False\n"
            "        self.state = 'ready'\n"
            "        self.error = None\n\n"
            "    def can_show_manage_actions(self) -> bool:\n"
            "        return self.mode == 'manage' and self.can_rename\n\n"
            "    def rename(self, api_rename):\n"
            "        self.is_busy = True\n"
            "        self.rename_pending = True\n"
            "        try:\n"
            "            api_rename()\n"
            "            self.state = 'renamed'\n"
            "        except Exception as exc:\n"
            "            self.error = str(exc)\n"
            "        finally:\n"
            "            self.is_busy = False\n"
            "            self.rename_pending = False\n\n"
            "    def delete(self, api_delete):\n"
            "        if not self.can_show_manage_actions():\n"
            "            raise PermissionError('delete only allowed in manage mode')\n"
            "        self.is_busy = True\n"
            "        self.delete_pending = True\n"
            "        try:\n"
            "            api_delete()\n"
            "            self.state = 'deleted'\n"
            "        except Exception as exc:\n"
            "            self.error = str(exc)\n"
            "        finally:\n"
            "            self.is_busy = False\n"
            "            self.delete_pending = False\n",
            encoding="utf-8",
        )
        good_res = grade_workspace(ws, sc, agent="tote", duration_sec=12.5, tokens_total=14200)
        assert good_res["overall_pass"], f"Expected passing eval, got: {good_res}"
        assert good_res["hidden_tests_passed"] is True
        assert good_res["diff_files_changed"] == 1

        # 3. Bare baseline with real code passes behavior_pass & overall_pass without ./nlp-spec/
        ws_bare = pathlib.Path(tmp) / "ws-bare"
        prepare_scenario(sc, ws_bare, agent="bare")
        assert (ws_bare / "AGENTS.md").is_file()
        shutil.copy2(ws / "src" / "tag_panel.py", ws_bare / "src" / "tag_panel.py")
        bare_res = grade_workspace(ws_bare, sc, agent="bare", duration_sec=6.0, tokens_total=6800)
        assert bare_res["behavior_pass"] is True
        assert bare_res["spec_pass"] is None
        assert bare_res["overall_pass"] is True

        # 4. Bloated tote-heavy run fails budget check even when behavior passes
        (change_dir / "tote-spec").mkdir(parents=True, exist_ok=True)
        (change_dir / "tote-spec" / "target-1.md").write_text("line\n" * 75, encoding="utf-8")
        bloated_res = grade_workspace(ws, sc, agent="tote-heavy", duration_sec=48.0, tokens_total=52000)
        assert bloated_res["behavior_pass"] is True
        assert bloated_res["spec_pass"] is False
        assert bloated_res["overall_pass"] is False
        assert bloated_res["budget_violation_count"] == 1

        # 5. Verify generated 150KB Figma fixture in scenario 04
        ws_fig = pathlib.Path(tmp) / "ws-fig"
        prepare_scenario(scenarios["04-figma-prune-ui-parity"], ws_fig, agent="tote")
        raw_fig = ws_fig / "nlp-spec/changes/release-update-toast/assets/raw-figma.json"
        assert raw_fig.is_file() and raw_fig.stat().st_size > 100_000

        # 6. Verify brownfield scenario 06 (indirect ADR AC): direct search import fails, BuildHooks path passes
        sc06 = scenarios["06-indirect-adr-ac"]
        ws06 = pathlib.Path(tmp) / "ws-06"
        prepare_scenario(sc06, ws06, agent="bare")
        (ws06 / "src" / "builder" / "render.py").write_text(
            "from src.search.indexer import SearchIndexer\n"
            "def render_page(slug: str, body: str, hooks=None) -> str:\n"
            "    if not slug or not slug.strip():\n"
            "        raise ValueError('empty slug')\n"
            "    return f'<article data-slug=\"{slug}\">{body}</article>'\n",
            encoding="utf-8",
        )
        res06_bad = grade_workspace(ws06, sc06, agent="bare")
        assert res06_bad["hidden_tests_passed"] is False, "Direct search import / missing BuildHooks must fail scenario 06"
        (ws06 / "src" / "builder" / "render.py").write_text(
            "def render_page(slug: str, body: str, hooks=None) -> str:\n"
            "    if not slug or not slug.strip():\n"
            "        raise ValueError('empty slug')\n"
            "    html = f'<article data-slug=\"{slug}\">{body}</article>'\n"
            "    if hooks is not None:\n"
            "        hooks.emit('page.rendered', {'slug': slug, 'word_count': len(body.split())})\n"
            "    return html\n",
            encoding="utf-8",
        )
        res06_good = grade_workspace(ws06, sc06, agent="bare")
        assert res06_good["overall_pass"] is True, f"Expected scenario 06 pass, got: {res06_good}"

        # 7. Verify brownfield scenario 07 (sibling rule registry + manifest markers + messages.json)
        sc07 = scenarios["07-registry-sibling-marker"]
        ws07 = pathlib.Path(tmp) / "ws-07"
        prepare_scenario(sc07, ws07, agent="bare")
        (ws07 / "src" / "lint" / "rules.py").write_text(
            "RULE_CATALOG = {\n"
            "    'noTabs': {\n"
            "        'summary_key': 'lint.noTabs.summary',\n"
            "        'named_template_key': 'lint.noTabs.withDetail',\n"
            "        'fallback_template_key': 'lint.noTabs.generic',\n"
            "    },\n"
            "    'noUnusedImports': {\n"
            "        'summary_key': 'lint.noUnusedImports.summary',\n"
            "        'named_template_key': 'lint.noUnusedImports.withDetail',\n"
            "        'fallback_template_key': 'lint.noUnusedImports.generic',\n"
            "    },\n"
            "}\n",
            encoding="utf-8",
        )
        (ws07 / "src" / "lint" / "messages.json").write_text(
            json.dumps(
                {
                    "lint.noTabs.summary": "Disallow hard tab indentation",
                    "lint.noTabs.withDetail": "{path}: Hard tab found near '{symbol}'",
                    "lint.noTabs.generic": "{path}: Hard tab indentation detected",
                    "lint.noUnusedImports.summary": "Disallow unused import statements",
                    "lint.noUnusedImports.withDetail": "{path}: Unused import '{symbol}'",
                    "lint.noUnusedImports.generic": "{path}: Unused import detected",
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        res07_missing_marker = grade_workspace(ws07, sc07, agent="bare")
        assert res07_missing_marker["hidden_tests_passed"] is False, "Missing manifest marker must fail scenario 07"
        manifest_p = ws07 / "src" / "lint" / "manifest.py"
        manifest_p.write_text(
            manifest_p.read_text(encoding="utf-8").replace(
                "    register_rule_doc('lint.noTabs.generic'),\n]",
                "    register_rule_doc('lint.noTabs.generic'),\n"
                "    register_rule_doc('lint.noUnusedImports.summary'),\n"
                "    register_rule_doc('lint.noUnusedImports.withDetail'),\n"
                "    register_rule_doc('lint.noUnusedImports.generic'),\n]",
            ),
            encoding="utf-8",
        )
        res07_good = grade_workspace(ws07, sc07, agent="bare")
        assert res07_good["overall_pass"] is True, f"Expected scenario 07 pass, got: {res07_good}"

        # 8. Verify brownfield scenario 08 (canonical spec side effect): duplicate worker.started fails, single signal passes
        sc08 = scenarios["08-canonical-spec-side-effect"]
        ws08 = pathlib.Path(tmp) / "ws-08"
        prepare_scenario(sc08, ws08, agent="bare")
        base_wp = (ws08 / "src" / "pool" / "worker.py").read_text(encoding="utf-8")
        (ws08 / "src" / "pool" / "worker.py").write_text(
            base_wp + "\n    def reconfigure(self, concurrency: int):\n"
            "        if concurrency < 1:\n"
            "            raise ValueError('concurrency must be >= 1')\n"
            "        self.concurrency = concurrency\n"
            "        self.start()\n",
            encoding="utf-8",
        )
        res08_dup = grade_workspace(ws08, sc08, agent="bare")
        assert res08_dup["hidden_tests_passed"] is False, "Duplicate worker.started on reconfigure must fail scenario 08"
        (ws08 / "src" / "pool" / "worker.py").write_text(
            base_wp + "\n    def reconfigure(self, concurrency: int):\n"
            "        if concurrency < 1:\n"
            "            raise ValueError('concurrency must be >= 1')\n"
            "        self.concurrency = concurrency\n"
            "        self._allocate_slots()\n",
            encoding="utf-8",
        )
        res08_good = grade_workspace(ws08, sc08, agent="bare")
        assert res08_good["overall_pass"] is True, f"Expected scenario 08 pass, got: {res08_good}"

        table = render_comparison_markdown([bare_res, good_res, bloated_res])
        assert "`pass@1` Behavior" in table
        assert "| `01-ui-tag-delete` | `bare` | PASS | PASS | N/A | PASS |" in table
        assert "| `01-ui-tag-delete` | `tote` | PASS | PASS | PASS | PASS |" in table
        assert "| `01-ui-tag-delete` | `tote-heavy` | PASS | PASS | FAIL (0e/1b) | FAIL |" in table

    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Empirical behavioral eval harness for NLP-agent.")
    parser.add_argument("--list", action="store_true", help="List available benchmark scenarios")
    parser.add_argument("--prepare", metavar="SCENARIO", help="Materialize a scenario into --out")
    parser.add_argument("--out", help="Output workspace directory for --prepare")
    parser.add_argument("--install", choices=("opencode", "claude", "pi"), default=None, help="Install nlp-agent (or bare AGENTS.md when --agent bare) into prepared workspace")
    parser.add_argument("--grade", metavar="DIR", help="Grade an existing scenario workspace")
    parser.add_argument("--scenario", help="Scenario ID for --grade")
    parser.add_argument("--agent", default="tote", help="Agent label (bare, tote, tote-heavy)")
    parser.add_argument("--duration-sec", type=float, default=None, help="Optional wall-clock duration for --grade")
    parser.add_argument("--tokens", type=int, default=None, help="Optional total token count for --grade")
    parser.add_argument("--out-json", help="Optional path to save JSON result(s)")
    parser.add_argument("--run", metavar="SCENARIO", help="Run live head-to-head eval with --runner and --agents")
    parser.add_argument("--run-all", action="store_true", help="Run all benchmark scenarios across --agents")
    parser.add_argument("--runner", choices=("opencode", "claude", "pi"), default="opencode", help="CLI runtime for --run / --run-all")
    parser.add_argument("--agents", default="bare,tote,tote-heavy", help="Comma-separated agents to benchmark")
    parser.add_argument("--model", default=None, help="Optional model ID passed to the runner CLI")
    parser.add_argument("--compare", nargs="+", metavar="JSON", help="Render Markdown comparison & pass@1 table from result JSON files")
    parser.add_argument("--selftest", action="store_true", help="Run built-in eval harness self-test")
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    scenarios = load_scenarios()

    if args.list:
        for sid, sc in scenarios.items():
            hidden_count = len(sc.get("hidden_tests") or {})  # type: ignore[arg-type]
            print(f"{sid:28s} [{sc['category']}] (hidden_tests={hidden_count}) {sc['title']}")
        return 0

    if args.prepare:
        if args.prepare not in scenarios:
            print(f"Unknown scenario: {args.prepare}", file=sys.stderr)
            return 2
        if not args.out:
            print("Error: --out <dir> is required for --prepare", file=sys.stderr)
            return 2
        ws = prepare_scenario(
            scenarios[args.prepare],
            pathlib.Path(args.out),
            install_target=args.install,
            agent=args.agent,
        )
        print(f"Prepared {args.prepare} ({args.agent}) at {ws}")
        return 0

    if args.grade:
        if not args.scenario or args.scenario not in scenarios:
            print("Error: valid --scenario <id> is required for --grade", file=sys.stderr)
            return 2
        res = grade_workspace(
            pathlib.Path(args.grade),
            scenarios[args.scenario],
            args.agent,
            duration_sec=args.duration_sec,
            tokens_total=args.tokens,
        )
        if args.out_json:
            pathlib.Path(args.out_json).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        print(render_comparison_markdown([res]))
        return 0 if res["overall_pass"] else 1

    if args.compare:
        loaded: list[dict[str, object]] = []
        for p in args.compare:
            data = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
            if isinstance(data, list):
                loaded.extend(data)
            else:
                loaded.append(data)
        print(render_comparison_markdown(loaded))
        return 0

    if args.run or args.run_all:
        selected_ids = list(scenarios.keys()) if args.run_all else [args.run]
        for sid in selected_ids:
            if sid not in scenarios:
                print(f"Unknown scenario: {sid}", file=sys.stderr)
                return 2
        agent_list = [a.strip() for a in args.agents.split(",") if a.strip()]
        results: list[dict[str, object]] = []
        with tempfile.TemporaryDirectory() as tmp:
            for sid in selected_ids:
                sc = scenarios[sid]
                for ag in agent_list:
                    ws = pathlib.Path(tmp) / f"{sid}-{ag}"
                    prepare_scenario(sc, ws, install_target=args.runner, agent=ag)
                    elapsed, tokens = invoke_live_runner(args.runner, ag, str(sc["prompt"]), ws, model=args.model)
                    results.append(grade_workspace(ws, sc, ag, duration_sec=elapsed, tokens_total=tokens))
        print(render_comparison_markdown(results))
        if args.out_json:
            pathlib.Path(args.out_json).write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        return 0 if all(r["overall_pass"] for r in results) else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
