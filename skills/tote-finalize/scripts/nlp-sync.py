#!/usr/bin/env python3
"""Deterministic status, spec validator, budget checker, ADR sync, vault export, and archive helper for ./nlp-spec/.

Usage:
    nlp-sync.py --status --task <task-id> [--root .] [--json]
    nlp-sync.py --validate-specs --task <task-id> [--canonical-specs <dir>] [--strict-budgets] [--root .] [--json]
    nlp-sync.py --check-budgets --task <task-id> [--root .] [--json]
    nlp-sync.py --check-contract-freeze [--base-ref <git-ref>] [--root .] [--json]
    nlp-sync.py --sync-adrs --task <task-id> [--vault-adr <rel-path> ...] [--root .]
    nlp-sync.py --archive --task <task-id> [--action {archive,remove,keep}] [--reports {both,report,work-report,none}] [--vault-dir <path>] [--vault-adr <rel-path> ...] [--skip-sync-check] [--root .]
    nlp-sync.py --selftest
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass

CHECKED_RE = re.compile(r"^\s*-\s*\[[xX]\]\s+")
UNCHECKED_RE = re.compile(r"^\s*-\s*\[\s\]\s+")
FRONTMATTER_BLOCK_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
DELTA_HEADER_RE = re.compile(
    r"^(?:##\s+(ADDED|MODIFIED|REMOVED|RENAMED)\s+Requirements\b|"
    r"#{3,4}\s+`?(ADDED|MODIFIED|REMOVED|RENAMED)`?\s+Requirement\s*:)",
    re.MULTILINE,
)
DELTA_SECTION_RE = re.compile(
    r"^##\s+(ADDED|MODIFIED|REMOVED|RENAMED)\s+Requirements\b",
    re.IGNORECASE,
)
INLINE_REQ_RE = re.compile(
    r"^#{3,4}\s+(?:`?(ADDED|MODIFIED|REMOVED|RENAMED)`?\s+)?Requirement\s*:\s*(.+?)\s*$",
    re.IGNORECASE,
)
SCENARIO_RE = re.compile(r"^#{3,4}\s+Scenario\s*:\s*(.+?)\s*$", re.IGNORECASE)
GIVEN_LINE_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?GIVEN(?:\*\*)?\b(.*)$", re.IGNORECASE)
WHEN_LINE_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?WHEN(?:\*\*)?\b", re.IGNORECASE)
THEN_LINE_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?THEN(?:\*\*)?\b", re.IGNORECASE)
UPPER_OR_RE = re.compile(r"\bOR\b")
SPEC_CLEANUP_TASK_RE = re.compile(
    r"\b(?:clean\s*up|cleanup|reconcile|fix|deduplicate)\b[^.\n]*\bspecs?\b",
    re.IGNORECASE,
)
SKIP_SCAN_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        "dist",
        "build",
        "coverage",
        ".venv",
        "venv",
        "__pycache__",
        ".next",
        ".nuxt",
        "target",
    }
)
VERDICT_RE = re.compile(
    r"(?:STATUS:\s*)?(CONGRUENT_EXIT|NEEDS_USER_DECISION|TARGET_MODIFIED_NEXT_ROUND|NEEDS_OPERATION_ROUND)\b"
)
STRATEGY_RE = re.compile(r"\b(SIMPLE_OPERATION|DISNEY_SPEC|SCORE_SPEC|SUB_TOTE)\b")
NON_DEVIATION_VALUE_RE = re.compile(
    r"^(?:non-deviation|not\s+a\s+deviation|not-suitable-for-adr|not\s+suitable\s+for\s+adrs?|"
    r"local-vault|local\s+vault|local-vault-only|standard-architecture|standard\s+architecture|false|no)$",
    re.IGNORECASE,
)
NON_DEVIATION_ADR_RE = re.compile(
    r"(?:\*\*)?(?:Classification|Suitability|ADR\s*Suitability|Target|Deviation)(?:\*\*)?\s*:\s*(?:\*\*)?\s*"
    r"`?(?:non-deviation|not\s+a\s+deviation|not-suitable-for-adr|not\s+suitable\s+for\s+adrs?|local-vault|local\s+vault|local-vault-only|standard-architecture|standard\s+architecture|false|no)\b",
    re.IGNORECASE | re.MULTILINE,
)
TOOLING_VAULT_LINE_RE = re.compile(
    r"(?:\*\*)?Local\s+(?:Knowledge\s+)?Vault(?:\s+Path)?(?:\*\*)?"
    r"\s*(?:\||:)\s*(?:\*\*)?\s*(?:`?(?:ACTIVE|NONE)`?\s*\|\s*)?`?([^`|\n]+?)`?(?:\s*\||$)",
    re.IGNORECASE,
)


def parse_yaml_frontmatter(md_path: pathlib.Path) -> dict[str, str]:
    if not md_path.is_file():
        return {}
    text = md_path.read_text(encoding="utf-8", errors="replace")
    match = FRONTMATTER_BLOCK_RE.match(text)
    if not match:
        return {}
    result: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip().lower().replace("-", "_").replace(" ", "_")
        val = val.strip()
        if " #" in val and not (val.startswith('"') and val.endswith('"')):
            val = val.split(" #", 1)[0].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'", "`"):
            val = val[1:-1].strip()
        if key and val and not (val.startswith("<") and val.endswith(">")):
            result[key] = val
    return result


@dataclass(frozen=True)
class TaskCheckboxCounts:
    file: str
    completed: int
    incomplete: int

    @property
    def total(self) -> int:
        return self.completed + self.incomplete


@dataclass(frozen=True)
class TaskStatusReport:
    task_id: str
    task_dir_exists: bool
    strategy: str | None
    target_2_verdict: str | None
    report_exists: bool
    work_report_exists: bool
    modeling_exists: bool
    outside_review_exists: bool
    checkboxes: TaskCheckboxCounts | None
    delta_specs: list[str]
    delta_adrs: list[str]
    non_deviation_adrs: list[str]
    unsynced_adrs: list[str]
    detected_vault_path: str | None
    leaked_delta_headers_in_main_specs: list[str]


def count_checkboxes(md_path: pathlib.Path, root: pathlib.Path) -> TaskCheckboxCounts | None:
    if not md_path.is_file():
        return None
    completed = 0
    incomplete = 0
    for line in md_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if CHECKED_RE.match(line):
            completed += 1
        elif UNCHECKED_RE.match(line):
            incomplete += 1
    return TaskCheckboxCounts(
        file=md_path.relative_to(root).as_posix(),
        completed=completed,
        incomplete=incomplete,
    )


def extract_regex_first(md_path: pathlib.Path, pattern: re.Pattern[str]) -> str | None:
    if not md_path.is_file():
        return None
    text = md_path.read_text(encoding="utf-8", errors="replace")
    match = pattern.search(text)
    return match.group(1) if match else None


def extract_strategy(target_1_md: pathlib.Path) -> str | None:
    fm = parse_yaml_frontmatter(target_1_md)
    for key in ("strategy", "recommended_operation", "operation"):
        raw = fm.get(key)
        if raw:
            m = STRATEGY_RE.search(raw)
            if m:
                return m.group(1)
    return extract_regex_first(target_1_md, STRATEGY_RE)


def extract_verdict(target_2_md: pathlib.Path) -> str | None:
    fm = parse_yaml_frontmatter(target_2_md)
    raw = fm.get("verdict")
    if raw:
        m = VERDICT_RE.search(raw)
        if m:
            return m.group(1)
    if not target_2_md.is_file():
        return None
    text = target_2_md.read_text(encoding="utf-8", errors="replace")
    m = re.search(
        r"STATUS:\s*(CONGRUENT_EXIT|NEEDS_USER_DECISION|TARGET_MODIFIED_NEXT_ROUND|NEEDS_OPERATION_ROUND)",
        text,
    )
    return m.group(1) if m else None


def is_non_deviation_adr(adr_path: pathlib.Path, rel_key: str, vault_adrs: set[str]) -> bool:
    if rel_key in vault_adrs or adr_path.name in vault_adrs:
        return True
    fm = parse_yaml_frontmatter(adr_path)
    for key in ("classification", "suitability", "adr_suitability", "target", "deviation"):
        raw = fm.get(key)
        if raw and NON_DEVIATION_VALUE_RE.match(raw.strip()):
            return True
    text = adr_path.read_text(encoding="utf-8", errors="replace")
    return bool(NON_DEVIATION_ADR_RE.search(text))


def find_leaked_delta_headers(specs_root: pathlib.Path, root: pathlib.Path) -> list[str]:
    leaked: list[str] = []
    if not specs_root.is_dir():
        return leaked
    for spec_file in sorted(specs_root.rglob("*.md")):
        text = spec_file.read_text(encoding="utf-8", errors="replace")
        if DELTA_HEADER_RE.search(text):
            leaked.append(spec_file.relative_to(root).as_posix())
    return leaked


def resolve_task_delta_roots(task_dir: pathlib.Path) -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    """Return candidate delta specs/ and adrs/ dirs (primary task-level + legacy fallback)."""
    spec_roots = [p for p in (task_dir / "specs", task_dir / "openspec" / "specs") if p.is_dir()]
    adr_roots = [p for p in (task_dir / "adrs", task_dir / "openspec" / "adrs") if p.is_dir()]
    return spec_roots, adr_roots


def detect_tooling_frontmatter(root: pathlib.Path) -> dict[str, str]:
    tooling_md = root / "nlp-spec" / "context" / "standards" / "tooling.md"
    return parse_yaml_frontmatter(tooling_md) if tooling_md.is_file() else {}


def detect_canonical_specs_root(
    root: pathlib.Path, override: str | None = None
) -> pathlib.Path:
    raw = (override or "").strip()
    if not raw:
        fm = detect_tooling_frontmatter(root)
        raw = fm.get("canonical_specs_root", "").strip()
    if not raw or raw.lower() in ("none", "n/a", "null"):
        return (root / "nlp-spec" / "specs").resolve()
    p = pathlib.Path(raw).expanduser()
    return p.resolve() if p.is_absolute() else (root / p).resolve()


def detect_spec_validate_cmd(root: pathlib.Path) -> str | None:
    fm = detect_tooling_frontmatter(root)
    raw = fm.get("spec_validate_cmd", "").strip()
    if not raw or raw.lower() in ("none", "n/a", "null"):
        return None
    return raw


def discover_alternate_spec_roots(
    root: pathlib.Path, canonical_root: pathlib.Path
) -> list[str]:
    """Find other `**/specs/**/spec.md` roots outside canonical_root and active task workspaces."""
    nlp_root = (root / "nlp-spec").resolve()
    found_roots: set[str] = set()
    for path in root.rglob("spec.md"):
        if any(part in SKIP_SCAN_DIRS for part in path.parts):
            continue
        resolved = path.resolve()
        try:
            resolved.relative_to(canonical_root)
            continue
        except ValueError:
            pass
        # Skip task-scoped delta specs and archived task folders inside ./nlp-spec/
        try:
            rel_nlp = resolved.relative_to(nlp_root)
            if rel_nlp.parts and rel_nlp.parts[0] != "specs":
                continue
        except ValueError:
            pass
        # Find nearest ancestor named "specs"
        for parent in resolved.parents:
            if parent.name == "specs":
                try:
                    found_roots.add(parent.relative_to(root).as_posix())
                except ValueError:
                    found_roots.add(str(parent))
                break
    return sorted(found_roots)


def normalize_req_title(title: str) -> str:
    cleaned = re.sub(r"[`*_]", "", title)
    return re.sub(r"\s+", " ", cleaned).strip().lower()


@dataclass(frozen=True)
class ParsedScenario:
    title: str
    line_no: int
    has_given: bool
    has_when: bool
    has_then: bool
    has_or_in_given: bool


@dataclass(frozen=True)
class ParsedRequirement:
    label: str  # ADDED | MODIFIED | REMOVED | RENAMED | CANONICAL
    title: str
    normalized_title: str
    line_no: int
    scenarios: tuple[ParsedScenario, ...]


def parse_spec_requirements_from_lines(lines: list[str]) -> list[ParsedRequirement]:
    reqs: list[ParsedRequirement] = []
    current_section_label: str | None = None
    in_fence = False

    cur_label: str | None = None
    cur_title: str | None = None
    cur_line = 0
    cur_scenarios: list[ParsedScenario] = []

    sc_title: str | None = None
    sc_line = 0
    sc_given = False
    sc_when = False
    sc_then = False
    sc_or_given = False

    def flush_scenario() -> None:
        nonlocal sc_title, sc_line, sc_given, sc_when, sc_then, sc_or_given
        if sc_title is not None:
            cur_scenarios.append(
                ParsedScenario(
                    title=sc_title,
                    line_no=sc_line,
                    has_given=sc_given,
                    has_when=sc_when,
                    has_then=sc_then,
                    has_or_in_given=sc_or_given,
                )
            )
            sc_title = None
            sc_line = 0
            sc_given = False
            sc_when = False
            sc_then = False
            sc_or_given = False

    def flush_req() -> None:
        nonlocal cur_label, cur_title, cur_line, cur_scenarios
        flush_scenario()
        if cur_title is not None and cur_label is not None:
            reqs.append(
                ParsedRequirement(
                    label=cur_label,
                    title=cur_title,
                    normalized_title=normalize_req_title(cur_title),
                    line_no=cur_line,
                    scenarios=tuple(cur_scenarios),
                )
            )
            cur_label = None
            cur_title = None
            cur_line = 0
            cur_scenarios = []

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        sec_m = DELTA_SECTION_RE.match(stripped)
        if sec_m:
            flush_req()
            current_section_label = sec_m.group(1).upper()
            continue

        if stripped.startswith("## "):
            flush_req()
            current_section_label = None
            continue

        req_m = INLINE_REQ_RE.match(stripped)
        if req_m:
            flush_req()
            inline_label = req_m.group(1)
            cur_label = (inline_label or current_section_label or "CANONICAL").upper()
            cur_title = req_m.group(2).strip()
            cur_line = idx
            continue

        sc_m = SCENARIO_RE.match(stripped)
        if sc_m and cur_title is not None:
            flush_scenario()
            sc_title = sc_m.group(1).strip()
            sc_line = idx
            continue

        if sc_title is not None:
            g_m = GIVEN_LINE_RE.match(raw_line)
            if g_m:
                sc_given = True
                if UPPER_OR_RE.search(g_m.group(1)):
                    sc_or_given = True
            elif WHEN_LINE_RE.match(raw_line):
                sc_when = True
            elif THEN_LINE_RE.match(raw_line):
                sc_then = True

    flush_req()
    return reqs


def extract_task_section_lines(task_md: pathlib.Path, heading_prefix: str) -> list[str]:
    if not task_md.is_file():
        return []
    lines = task_md.read_text(encoding="utf-8", errors="replace").splitlines()
    captured: list[str] = []
    active = False
    for line in lines:
        if line.startswith("## "):
            if active:
                if DELTA_SECTION_RE.match(line.strip()):
                    captured.append(line)
                    continue
                break
            if line.lower().startswith(heading_prefix.lower()):
                active = True
                continue
        elif active:
            captured.append(line)
    return captured


def resolve_task_dir(root: pathlib.Path, task_id: str) -> pathlib.Path:
    """Resolve active task directory under ./nlp-spec/changes/<task-id>/ (with legacy fallback)."""
    nlp_root = root / "nlp-spec"
    primary = nlp_root / "changes" / task_id
    if primary.is_dir():
        return primary
    legacy = nlp_root / task_id
    if legacy.is_dir() and task_id not in ("specs", "adrs", "context", "archive", "changes"):
        return legacy
    return primary


BULLET_LINE_RE = re.compile(r"^\s*[-*]\s+")
HANDOFF_HEADING_RE = re.compile(r"^###\s+(.+?)\s*$")
DEFAULT_TARGET_1_MAX_LINES = 60
DEFAULT_TARGET_2_MAX_LINES = 80
DEFAULT_DIALOGUE_MAX_BULLETS = 8


def is_frozen_contract_path(rel_path: str) -> bool:
    """Return True if a repository-relative path belongs to a frozen contract artifact (specs/, adrs/, or design.md)."""
    norm = rel_path.replace("\\", "/").strip()
    if not norm:
        return False
    parts = [p.lower() for p in pathlib.PurePosixPath(norm).parts if p not in ("", ".")]
    if not parts:
        return False
    if parts[-1] == "design.md":
        return True
    if "specs" in parts[:-1] or "adrs" in parts[:-1]:
        return True
    return False


def check_contract_freeze(
    root: pathlib.Path,
    base_ref: str | None = None,
) -> dict[str, object]:
    """Deterministically detect unauthorized edits to specs/, design.md, or adrs/ during apply."""
    touched: set[str] = set()
    git_available = True

    def _run_git(args: list[str]) -> subprocess.CompletedProcess[str] | None:
        try:
            return subprocess.run(
                ["git", *args],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            return None

    st = _run_git(["status", "--porcelain"])
    if st is None or st.returncode != 0:
        git_available = False
    else:
        for line in st.stdout.splitlines():
            if len(line) < 4:
                continue
            raw_path = line[3:].strip()
            if " -> " in raw_path:
                old_p, new_p = raw_path.split(" -> ", 1)
                touched.add(old_p.strip().strip('"'))
                touched.add(new_p.strip().strip('"'))
            elif raw_path:
                touched.add(raw_path.strip('"'))

    if git_available and base_ref:
        diff_proc = _run_git(["diff", "--name-only", f"{base_ref}...HEAD"])
        if diff_proc is not None and diff_proc.returncode == 0:
            for line in diff_proc.stdout.splitlines():
                p = line.strip()
                if p:
                    touched.add(p)

    violations: list[dict[str, str]] = []
    for rel in sorted(touched):
        if is_frozen_contract_path(rel):
            violations.append(
                {
                    "code": "CONTRACT_MUTATED_DURING_APPLY",
                    "file": rel,
                    "message": (
                        f"Frozen contract artifact '{rel}' was modified during apply. "
                        "During apply, never edit specs/, design.md, or adrs/ without explicit user approval."
                    ),
                }
            )

    return {
        "valid": len(violations) == 0,
        "git_available": git_available,
        "base_ref": base_ref,
        "violations": violations,
    }


def check_artifact_budgets(
    root: pathlib.Path,
    task_id: str,
    max_t1_lines: int = DEFAULT_TARGET_1_MAX_LINES,
    max_t2_lines: int = DEFAULT_TARGET_2_MAX_LINES,
    max_dialogue_bullets: int = DEFAULT_DIALOGUE_MAX_BULLETS,
) -> dict[str, object]:
    """Deterministically enforce line and bullet budgets across task artifacts."""
    task_dir = resolve_task_dir(root, task_id)
    violations: list[dict[str, object]] = []
    checked_files: list[str] = []
    artifact_file_count = 0
    artifact_total_lines = 0

    if not task_dir.is_dir():
        return {
            "task_id": task_id,
            "valid": False,
            "artifact_file_count": 0,
            "artifact_total_lines": 0,
            "checked_files": [],
            "violations": [
                {
                    "code": "TASK_DIR_MISSING",
                    "file": f"nlp-spec/changes/{task_id}",
                    "message": f"Task directory not found: {task_dir}",
                }
            ],
        }

    for md_file in sorted(task_dir.rglob("*.md")):
        if not md_file.is_file():
            continue
        lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
        artifact_file_count += 1
        artifact_total_lines += len(lines)
        rel_display = (
            md_file.relative_to(root).as_posix()
            if md_file.is_relative_to(root)
            else str(md_file)
        )

        if md_file.name == "target-1.md":
            checked_files.append(rel_display)
            if len(lines) > max_t1_lines:
                violations.append(
                    {
                        "code": "TARGET_1_LINE_BUDGET",
                        "file": rel_display,
                        "actual": len(lines),
                        "limit": max_t1_lines,
                        "message": f"{rel_display} has {len(lines)} lines (budget <= {max_t1_lines}).",
                    }
                )
        elif md_file.name == "target-2.md":
            checked_files.append(rel_display)
            if len(lines) > max_t2_lines:
                violations.append(
                    {
                        "code": "TARGET_2_LINE_BUDGET",
                        "file": rel_display,
                        "actual": len(lines),
                        "limit": max_t2_lines,
                        "message": f"{rel_display} has {len(lines)} lines (budget <= {max_t2_lines}).",
                    }
                )
        elif md_file.name == "dialogue.md":
            checked_files.append(rel_display)
            in_fence = False
            current_entry: str | None = None
            current_start = 0
            bullet_count = 0

            def flush_entry() -> None:
                if current_entry is not None and bullet_count > max_dialogue_bullets:
                    violations.append(
                        {
                            "code": "DIALOGUE_HANDOFF_BULLET_BUDGET",
                            "file": rel_display,
                            "line": current_start,
                            "entry": current_entry,
                            "actual": bullet_count,
                            "limit": max_dialogue_bullets,
                            "message": (
                                f"Dialogue entry '{current_entry}' in {rel_display}:{current_start} has "
                                f"{bullet_count} bullet lines (budget <= {max_dialogue_bullets})."
                            ),
                        }
                    )

            for idx, raw_line in enumerate(lines, start=1):
                stripped = raw_line.strip()
                if stripped.startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                m = HANDOFF_HEADING_RE.match(stripped)
                if m:
                    flush_entry()
                    current_entry = m.group(1)
                    current_start = idx
                    bullet_count = 0
                elif stripped.startswith("## "):
                    flush_entry()
                    current_entry = None
                    bullet_count = 0
                elif current_entry is not None and BULLET_LINE_RE.match(raw_line):
                    bullet_count += 1
            flush_entry()

    return {
        "task_id": task_id,
        "valid": len(violations) == 0,
        "artifact_file_count": artifact_file_count,
        "artifact_total_lines": artifact_total_lines,
        "checked_files": checked_files,
        "violations": violations,
    }


def validate_task_specs(
    root: pathlib.Path,
    task_id: str,
    canonical_specs_override: str | None = None,
    strict_budgets: bool = False,
) -> dict[str, object]:
    """Deterministically validate delta specs, canonical targets, scenarios, and task.md parity."""
    task_dir = resolve_task_dir(root, task_id)
    task_rel = (
        task_dir.relative_to(root).as_posix()
        if task_dir.is_relative_to(root)
        else f"nlp-spec/changes/{task_id}"
    )
    canonical_root = detect_canonical_specs_root(root, canonical_specs_override)
    spec_validate_cmd = detect_spec_validate_cmd(root)
    alternate_roots = discover_alternate_spec_roots(root, canonical_root)

    errors: list[dict[str, object]] = []
    warnings: list[dict[str, object]] = []

    if not task_dir.is_dir():
        errors.append(
            {
                "code": "TASK_DIR_MISSING",
                "file": task_rel,
                "message": f"Task directory not found: {task_dir}",
            }
        )
        return {
            "task_id": task_id,
            "valid": False,
            "canonical_specs_root": str(canonical_root),
            "spec_validate_cmd": spec_validate_cmd,
            "alternate_spec_roots": alternate_roots,
            "checked_files": [],
            "errors": errors,
            "warnings": warnings,
        }

    spec_roots, _ = resolve_task_delta_roots(task_dir)
    delta_spec_map = collect_delta_files(spec_roots, "*.md")
    checked_files: list[str] = []
    delta_req_index: set[tuple[str, str]] = set()

    for rel, spec_file in sorted(delta_spec_map.items()):
        rel_display = spec_file.relative_to(root).as_posix()
        checked_files.append(rel_display)
        lines = spec_file.read_text(encoding="utf-8", errors="replace").splitlines()
        reqs = parse_spec_requirements_from_lines(lines)

        canonical_file = canonical_root / rel
        canonical_titles: set[str] | None = None
        if canonical_file.is_file():
            c_reqs = parse_spec_requirements_from_lines(
                canonical_file.read_text(encoding="utf-8", errors="replace").splitlines()
            )
            canonical_titles = {r.normalized_title for r in c_reqs}

        for req in reqs:
            delta_req_index.add((req.label, req.normalized_title))
            if req.label in ("MODIFIED", "REMOVED"):
                if canonical_titles is None:
                    errors.append(
                        {
                            "code": "INVALID_DELTA_TARGET",
                            "file": rel_display,
                            "line": req.line_no,
                            "message": (
                                f"Requirement '{req.title}' is labeled {req.label}, but canonical spec "
                                f"'{canonical_file.relative_to(root).as_posix() if canonical_file.is_relative_to(root) else canonical_file}' "
                                f"does not exist (use ADDED instead)."
                            ),
                        }
                    )
                elif req.normalized_title not in canonical_titles:
                    errors.append(
                        {
                            "code": "INVALID_DELTA_TARGET",
                            "file": rel_display,
                            "line": req.line_no,
                            "message": (
                                f"Requirement '{req.title}' is labeled {req.label}, but no matching requirement "
                                f"exists in canonical spec '{rel}' (use ADDED or match the canonical title)."
                            ),
                        }
                    )

            if req.label not in ("REMOVED", "RENAMED"):
                if not req.scenarios:
                    errors.append(
                        {
                            "code": "MISSING_SCENARIO",
                            "file": rel_display,
                            "line": req.line_no,
                            "message": f"Requirement '{req.title}' has no Scenario block.",
                        }
                    )
                for sc in req.scenarios:
                    if not (sc.has_given and sc.has_when and sc.has_then):
                        missing = [
                            k
                            for k, ok in (
                                ("GIVEN", sc.has_given),
                                ("WHEN", sc.has_when),
                                ("THEN", sc.has_then),
                            )
                            if not ok
                        ]
                        errors.append(
                            {
                                "code": "INCOMPLETE_SCENARIO",
                                "file": rel_display,
                                "line": sc.line_no,
                                "message": f"Scenario '{sc.title}' under '{req.title}' is missing: {', '.join(missing)}.",
                            }
                        )
                    if sc.has_or_in_given:
                        errors.append(
                            {
                                "code": "OR_IN_GIVEN",
                                "file": rel_display,
                                "line": sc.line_no,
                                "message": f"Scenario '{sc.title}' uses compound 'OR' inside GIVEN; split into atomic scenarios.",
                            }
                        )

    # Check task.md and any inner draft-tasks.md §3 parity & §5 spec-cleanup deferral
    candidate_task_files: list[pathlib.Path] = []
    if (task_dir / "task.md").is_file():
        candidate_task_files.append(task_dir / "task.md")
    for inner_draft in sorted(task_dir.rglob("draft-tasks.md")):
        if inner_draft.is_file():
            candidate_task_files.append(inner_draft)

    for task_md in candidate_task_files:
        sec3_lines = extract_task_section_lines(task_md, "## 3.")
        sec3_reqs = parse_spec_requirements_from_lines(sec3_lines)
        if delta_spec_map and sec3_reqs:
            task_req_index = {(r.label, r.normalized_title) for r in sec3_reqs}
            only_in_task = sorted(task_req_index - delta_req_index)
            only_in_specs = sorted(delta_req_index - task_req_index)
            if only_in_task or only_in_specs:
                errors.append(
                    {
                        "code": "TASK_SPEC_DRIFT",
                        "file": task_md.relative_to(root).as_posix(),
                        "message": (
                            f"{task_md.name} §3 diverges from ./{task_rel}/specs/ "
                            f"(only in {task_md.name}: {only_in_task}; only in specs/: {only_in_specs}). "
                            "Link ./specs/ as single source of truth instead of paraphrasing."
                        ),
                    }
                )

        sec5_lines = extract_task_section_lines(task_md, "## 5.")
        for line in sec5_lines:
            if UNCHECKED_RE.match(line) and SPEC_CLEANUP_TASK_RE.search(line):
                errors.append(
                    {
                        "code": "SPEC_CLEANUP_IN_IMPLEMENTATION",
                        "file": task_md.relative_to(root).as_posix(),
                        "message": f"Spec cleanup deferred to implementation checklist: {line.strip()}",
                    }
                )

    leaked = find_leaked_delta_headers(canonical_root, root)
    for leaked_file in leaked:
        errors.append(
            {
                "code": "LEAKED_DELTA_HEADER",
                "file": leaked_file,
                "message": f"Delta header leaked into canonical spec: {leaked_file}",
            }
        )

    if alternate_roots:
        warnings.append(
            {
                "code": "ALTERNATE_SPEC_ROOTS_DETECTED",
                "roots": alternate_roots,
                "message": (
                    f"Alternate repo spec root(s) found alongside canonical_specs_root: {', '.join(alternate_roots)}. "
                    "Verify no conflicting requirements exist there or update canonical_specs_root in tooling.md."
                ),
            }
        )

    budgets = check_artifact_budgets(root, task_id)
    for viol in budgets["violations"]:
        if viol["code"] == "TASK_DIR_MISSING":
            continue
        if strict_budgets:
            errors.append(viol)
        else:
            warnings.append(viol)

    return {
        "task_id": task_id,
        "valid": len(errors) == 0,
        "canonical_specs_root": (
            canonical_root.relative_to(root).as_posix()
            if canonical_root.is_relative_to(root)
            else str(canonical_root)
        ),
        "spec_validate_cmd": spec_validate_cmd,
        "alternate_spec_roots": alternate_roots,
        "checked_files": checked_files,
        "artifact_file_count": budgets["artifact_file_count"],
        "artifact_total_lines": budgets["artifact_total_lines"],
        "errors": errors,
        "warnings": warnings,
    }


def detect_local_vault(root: pathlib.Path, task_dir: pathlib.Path) -> pathlib.Path | None:
    symlink_vault = task_dir / "symlink" / "vault"
    if symlink_vault.exists():
        try:
            resolved = symlink_vault.resolve()
            if resolved.is_dir():
                return resolved
        except OSError:
            pass
    tooling_md = root / "nlp-spec" / "context" / "standards" / "tooling.md"
    if tooling_md.is_file():
        fm = parse_yaml_frontmatter(tooling_md)
        fm_vault = fm.get("local_vault_path", "").strip()
        if fm_vault and fm_vault.lower() not in ("none", "n/a", "null"):
            p = pathlib.Path(fm_vault).expanduser()
            if not p.is_absolute():
                p = (root / p).resolve()
            return p
        text = tooling_md.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            m = TOOLING_VAULT_LINE_RE.search(line)
            if m:
                raw = m.group(1).strip()
                if raw and not raw.startswith("<") and raw.lower() not in ("none", "n/a", "null"):
                    p = pathlib.Path(raw).expanduser()
                    if not p.is_absolute():
                        p = (root / p).resolve()
                    return p
    return None


def collect_delta_files(
    roots: list[pathlib.Path], pattern: str
) -> dict[str, pathlib.Path]:
    found: dict[str, pathlib.Path] = {}
    for base in roots:
        for f in sorted(base.rglob(pattern)):
            if f.is_file():
                rel = f.relative_to(base).as_posix()
                found.setdefault(rel, f)
    return found


def build_status_report(
    root: pathlib.Path,
    task_id: str,
    vault_adrs: set[str] | None = None,
) -> TaskStatusReport:
    vault_adrs = vault_adrs or set()
    nlp_root = root / "nlp-spec"
    task_dir = resolve_task_dir(root, task_id)
    tote_dir = task_dir / "tote-spec"

    checkboxes = (
        count_checkboxes(task_dir / "task.md", root)
        or count_checkboxes(tote_dir / "task.md", root)
        or count_checkboxes(task_dir / "openspec" / "tasks.md", root)
        or count_checkboxes(tote_dir / "operation.md", root)
    )

    spec_roots, adr_roots = resolve_task_delta_roots(task_dir)
    delta_spec_map = collect_delta_files(spec_roots, "*.md")
    delta_adr_map = collect_delta_files(adr_roots, "*.md")

    eligible_adrs: list[str] = []
    non_dev_adrs: list[str] = []
    unsynced_adrs: list[str] = []
    canonical_adrs = nlp_root / "adrs"
    for rel, src in sorted(delta_adr_map.items()):
        if is_non_deviation_adr(src, rel, vault_adrs):
            non_dev_adrs.append(rel)
        else:
            eligible_adrs.append(rel)
            if not (canonical_adrs / rel).is_file():
                unsynced_adrs.append(rel)

    detected_vault = detect_local_vault(root, task_dir)
    canonical_specs_root = detect_canonical_specs_root(root)
    leaked = find_leaked_delta_headers(canonical_specs_root, root)

    return TaskStatusReport(
        task_id=task_id,
        task_dir_exists=task_dir.is_dir(),
        strategy=extract_strategy(tote_dir / "target-1.md"),
        target_2_verdict=extract_verdict(tote_dir / "target-2.md"),
        report_exists=(task_dir / "report.md").is_file(),
        work_report_exists=(task_dir / "work-report.md").is_file(),
        modeling_exists=(task_dir / "modeling-excellence.md").is_file(),
        outside_review_exists=(task_dir / "outside-review.md").is_file(),
        checkboxes=checkboxes,
        delta_specs=sorted(delta_spec_map.keys()),
        delta_adrs=eligible_adrs,
        non_deviation_adrs=non_dev_adrs,
        unsynced_adrs=unsynced_adrs,
        detected_vault_path=str(detected_vault) if detected_vault else None,
        leaked_delta_headers_in_main_specs=leaked,
    )


def sync_eligible_adrs(
    root: pathlib.Path,
    task_id: str,
    vault_adrs: set[str] | None = None,
) -> tuple[list[str], list[str], list[str]]:
    """Copy eligible deviation/migration ADRs into ./nlp-spec/adrs/ (append-only)."""
    vault_adrs = vault_adrs or set()
    nlp_root = root / "nlp-spec"
    task_dir = resolve_task_dir(root, task_id)
    _, adr_roots = resolve_task_delta_roots(task_dir)
    delta_adr_map = collect_delta_files(adr_roots, "*.md")

    created: list[str] = []
    skipped_existing: list[str] = []
    routed_vault: list[str] = []

    for rel, src in sorted(delta_adr_map.items()):
        if is_non_deviation_adr(src, rel, vault_adrs):
            routed_vault.append(rel)
            continue
        dst = nlp_root / "adrs" / rel
        if dst.is_file():
            skipped_existing.append(rel)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        created.append(rel)

    return created, skipped_existing, routed_vault


def unlink_task_symlinks(task_dir: pathlib.Path) -> list[str]:
    unlinked: list[str] = []
    sym_dir = task_dir / "symlink"
    if not sym_dir.is_dir():
        return unlinked
    for item in sorted(sym_dir.iterdir()):
        if item.is_symlink():
            item.unlink()
            unlinked.append(item.name)
    return unlinked


def export_to_local_vault(
    task_dir: pathlib.Path,
    task_id: str,
    vault_dir: pathlib.Path,
    vault_adrs: set[str],
) -> list[str]:
    exported: list[str] = []
    dest_root = vault_dir / task_id
    dest_root.mkdir(parents=True, exist_ok=True)

    for fname in ("modeling-excellence.md", "outside-review.md"):
        src = task_dir / fname
        if src.is_file():
            shutil.copy2(src, dest_root / fname)
            exported.append(fname)

    _, adr_roots = resolve_task_delta_roots(task_dir)
    delta_adr_map = collect_delta_files(adr_roots, "*.md")
    for rel, src in sorted(delta_adr_map.items()):
        if is_non_deviation_adr(src, rel, vault_adrs):
            dst = dest_root / "notes" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            exported.append(f"notes/{rel}")
    return exported


def archive_task(
    root: pathlib.Path,
    task_id: str,
    action: str = "archive",
    reports: str = "both",
    vault_dir_override: str | None = None,
    vault_adrs: set[str] | None = None,
    skip_sync_check: bool = False,
) -> dict[str, object]:
    vault_adrs = vault_adrs or set()
    nlp_root = root / "nlp-spec"
    task_dir = resolve_task_dir(root, task_id)
    if not task_dir.is_dir():
        raise FileNotFoundError(f"Task directory not found: {task_dir}")

    status = build_status_report(root, task_id, vault_adrs=vault_adrs)
    if not skip_sync_check:
        if status.leaked_delta_headers_in_main_specs:
            raise RuntimeError(
                "Leaked delta headers in canonical specs: "
                + ", ".join(status.leaked_delta_headers_in_main_specs)
            )
        if status.unsynced_adrs:
            raise RuntimeError(
                "Unsynced eligible ADRs remain (run --sync-adrs first): "
                + ", ".join(status.unsynced_adrs)
            )
        for non_dev in status.non_deviation_adrs:
            if (nlp_root / "adrs" / non_dev).is_file():
                raise RuntimeError(
                    f"Non-deviation ADR found in canonical ./nlp-spec/adrs/{non_dev}; remove before archiving."
                )

    vault_exported: list[str] = []
    vault_path: pathlib.Path | None = None
    if vault_dir_override:
        vault_path = pathlib.Path(vault_dir_override).expanduser()
        if not vault_path.is_absolute():
            vault_path = (root / vault_path).resolve()
    else:
        vault_path = detect_local_vault(root, task_dir)

    if vault_path is not None:
        vault_exported = export_to_local_vault(task_dir, task_id, vault_path, vault_adrs)

    archived_reports: list[str] = []
    if action == "archive":
        archive_dir = nlp_root / "archive" / task_id
        report_candidates = {
            "both": ("report.md", "work-report.md"),
            "report": ("report.md",),
            "work-report": ("work-report.md",),
            "none": (),
        }[reports]
        for fname in report_candidates:
            src = task_dir / fname
            if src.is_file():
                archive_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, archive_dir / fname)
                archived_reports.append(fname)

    unlinked = unlink_task_symlinks(task_dir)

    removed = False
    if action in ("archive", "remove"):
        shutil.rmtree(task_dir)
        removed = True

    return {
        "task_id": task_id,
        "action": action,
        "removed": removed,
        "archived_reports": archived_reports,
        "vault_dir": str(vault_path) if vault_path else None,
        "vault_exported": vault_exported,
        "unlinked_symlinks": unlinked,
    }


def run_selftest() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        task_id = "demo-task"
        task_dir = root / "nlp-spec" / "changes" / task_id
        tote_dir = task_dir / "tote-spec"
        tote_dir.mkdir(parents=True)
        (tote_dir / "target-1.md").write_text(
            "---\ntask_id: demo-task\nstrategy: DISNEY_SPEC\n---\n",
            encoding="utf-8",
        )
        (tote_dir / "target-2.md").write_text(
            "---\ntask_id: demo-task\nverdict: 'STATUS: CONGRUENT_EXIT'\n---\n",
            encoding="utf-8",
        )
        (task_dir / "task.md").write_text(
            "# Task\n- [x] 1.1 Done\n- [ ] 1.2 Pending\n",
            encoding="utf-8",
        )
        (task_dir / "report.md").write_text("# Report\n", encoding="utf-8")
        (task_dir / "modeling-excellence.md").write_text("# Playbook\n", encoding="utf-8")

        adr_dir = task_dir / "adrs" / "auth"
        adr_dir.mkdir(parents=True)
        (adr_dir / "use-local-cache.md").write_text(
            "**Classification:** Architectural Deviation\n# Deviation\n",
            encoding="utf-8",
        )
        (adr_dir / "use-shared-button.md").write_text(
            "**Classification:** Non-Deviation\n**Suitability:** local-vault\n# Routine\n",
            encoding="utf-8",
        )

        # External vault symlink check
        vault_dir = root / "external-vault"
        vault_dir.mkdir()
        sym_dir = task_dir / "symlink"
        sym_dir.mkdir()
        (sym_dir / "vault").symlink_to(vault_dir, target_is_directory=True)

        st = build_status_report(root, task_id)
        assert st.strategy == "DISNEY_SPEC"
        assert st.target_2_verdict == "CONGRUENT_EXIT"
        assert st.checkboxes is not None and st.checkboxes.completed == 1 and st.checkboxes.incomplete == 1
        assert st.unsynced_adrs == ["auth/use-local-cache.md"]
        assert st.non_deviation_adrs == ["auth/use-shared-button.md"]

        created, skipped, routed = sync_eligible_adrs(root, task_id)
        assert created == ["auth/use-local-cache.md"]
        assert skipped == []
        assert routed == ["auth/use-shared-button.md"]
        assert (root / "nlp-spec" / "adrs" / "auth" / "use-local-cache.md").is_file()
        assert not (root / "nlp-spec" / "adrs" / "auth" / "use-shared-button.md").exists()

        # Spec validator self-test (valid + invalid cases)
        canon_spec = root / "nlp-spec" / "specs" / "auth" / "spec.md"
        canon_spec.parent.mkdir(parents=True, exist_ok=True)
        canon_spec.write_text(
            "# Auth Specification\n\n## Requirements\n\n### Requirement: Existing Login\nThe system SHALL log users in.\n",
            encoding="utf-8",
        )
        delta_spec = task_dir / "specs" / "auth" / "spec.md"
        delta_spec.parent.mkdir(parents=True, exist_ok=True)
        delta_spec.write_text(
            "## MODIFIED Requirements\n\n"
            "### Requirement: Nonexistent Feature\n"
            "The system SHALL do something.\n\n"
            "## ADDED Requirements\n\n"
            "### Requirement: Missing Scenario Req\n"
            "The system SHALL fail validation when scenario is omitted.\n",
            encoding="utf-8",
        )
        bad_val = validate_task_specs(root, task_id)
        bad_codes = {e["code"] for e in bad_val["errors"]}
        assert not bad_val["valid"]
        assert "INVALID_DELTA_TARGET" in bad_codes
        assert "MISSING_SCENARIO" in bad_codes

        delta_spec.write_text(
            "## MODIFIED Requirements\n\n"
            "### Requirement: Existing Login\n"
            "The system SHALL log users in securely.\n\n"
            "#### Scenario: Valid login\n"
            "- **GIVEN** a registered user\n"
            "- **WHEN** valid credentials are submitted\n"
            "- **THEN** a session is created\n",
            encoding="utf-8",
        )
        good_val = validate_task_specs(root, task_id)
        assert good_val["valid"], f"Expected valid specs, got: {good_val}"

        # Budget enforcement self-test (pass -> fail -> pass)
        assert check_artifact_budgets(root, task_id)["valid"]
        (tote_dir / "target-1.md").write_text(
            "---\ntask_id: demo-task\nstrategy: DISNEY_SPEC\n---\n" + ("line\n" * 65),
            encoding="utf-8",
        )
        (tote_dir / "target-2.md").write_text(
            "---\ntask_id: demo-task\nverdict: 'STATUS: CONGRUENT_EXIT'\n---\n" + ("line\n" * 85),
            encoding="utf-8",
        )
        (tote_dir / "dialogue.md").write_text(
            "# Dialogue\n\n### [TOTE Round 1] Target 1 -> Operation\n" + ("- bullet\n" * 10),
            encoding="utf-8",
        )
        bad_budget = check_artifact_budgets(root, task_id)
        b_codes = {v["code"] for v in bad_budget["violations"]}
        assert not bad_budget["valid"]
        assert b_codes == {
            "TARGET_1_LINE_BUDGET",
            "TARGET_2_LINE_BUDGET",
            "DIALOGUE_HANDOFF_BULLET_BUDGET",
        }, f"Unexpected budget codes: {b_codes}"
        assert not validate_task_specs(root, task_id, strict_budgets=True)["valid"]

        # Restore compact files before archive
        (tote_dir / "target-1.md").write_text(
            "---\ntask_id: demo-task\nstrategy: DISNEY_SPEC\n---\n",
            encoding="utf-8",
        )
        (tote_dir / "target-2.md").write_text(
            "---\ntask_id: demo-task\nverdict: 'STATUS: CONGRUENT_EXIT'\n---\n",
            encoding="utf-8",
        )
        (tote_dir / "dialogue.md").write_text(
            "# Dialogue\n\n### [TOTE Round 1] Target 1 -> Operation\n- Compact handoff\n",
            encoding="utf-8",
        )
        assert check_artifact_budgets(root, task_id)["valid"]

        # Verify frozen contract path classification
        assert is_frozen_contract_path("nlp-spec/changes/foo/specs/auth/spec.md") is True
        assert is_frozen_contract_path("openspec/changes/foo/specs/orders/spec.md") is True
        assert is_frozen_contract_path("openspec/changes/foo/design.md") is True
        assert is_frozen_contract_path("nlp-spec/adrs/auth/001-lock.md") is True
        assert is_frozen_contract_path("nlp-spec/changes/foo/task.md") is False
        assert is_frozen_contract_path("src/auth/service.ts") is False

        res = archive_task(root, task_id, action="archive", reports="both")
        assert res["removed"] is True
        assert not task_dir.exists()
        assert (root / "nlp-spec" / "archive" / task_id / "report.md").is_file()
        assert (vault_dir / task_id / "modeling-excellence.md").is_file()
        assert (vault_dir / task_id / "notes" / "auth" / "use-shared-button.md").is_file()
        assert vault_dir.is_dir()  # Symlink target must remain intact

    print("selftest OK")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic status, ADR sync, vault export, and archive helper for ./nlp-spec/."
    )
    parser.add_argument("--root", default=".", help="Project root containing ./nlp-spec/")
    parser.add_argument("--task", default=None, help="Task ID under ./nlp-spec/changes/<task-id>/")
    parser.add_argument("--status", action="store_true", help="Print status report for --task")
    parser.add_argument(
        "--validate-specs",
        action="store_true",
        help="Deterministically validate delta specs, canonical targets, scenarios, and task.md parity for --task",
    )
    parser.add_argument(
        "--check-budgets",
        action="store_true",
        help="Deterministically check target-1.md (<=60L), target-2.md (<=80L), and dialogue.md (<=8 bullets/entry) budgets",
    )
    parser.add_argument(
        "--check-contract-freeze",
        action="store_true",
        help="Deterministically verify zero unauthorized edits to specs/, design.md, or adrs/ during apply",
    )
    parser.add_argument(
        "--base-ref",
        default=None,
        help="Optional git base ref for --check-contract-freeze to also inspect committed changes (base-ref...HEAD)",
    )
    parser.add_argument(
        "--strict-budgets",
        action="store_true",
        help="Treat artifact budget violations as errors during --validate-specs",
    )
    parser.add_argument(
        "--canonical-specs",
        default=None,
        help="Optional override for canonical_specs_root during --validate-specs",
    )
    parser.add_argument("--sync-adrs", action="store_true", help="Copy eligible deviation/migration ADRs to ./nlp-spec/adrs/")
    parser.add_argument("--archive", action="store_true", help="Finalize, export vault notes, and archive/remove --task")
    parser.add_argument(
        "--action",
        choices=("archive", "remove", "keep"),
        default="archive",
        help="Workspace finalization action for --archive (default: archive)",
    )
    parser.add_argument(
        "--reports",
        choices=("both", "report", "work-report", "none"),
        default="both",
        help="Which report files to copy into ./nlp-spec/archive/<task-id>/ when archiving",
    )
    parser.add_argument("--vault-dir", default=None, help="Optional Local Knowledge Vault path override")
    parser.add_argument(
        "--vault-adr",
        action="append",
        default=[],
        help="Relative ADR path to route to Local Knowledge Vault instead of ./nlp-spec/adrs/ (repeatable)",
    )
    parser.add_argument("--skip-sync-check", action="store_true", help="Skip sync verification before removing workspace")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-test")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.selftest:
        return run_selftest()

    root = pathlib.Path(args.root).resolve()
    vault_adrs = set(args.vault_adr or [])

    needs_task = bool(args.status or args.validate_specs or args.check_budgets or args.sync_adrs or args.archive)
    if needs_task and not args.task:
        print("Error: --task <task-id> is required.", file=sys.stderr)
        return 2

    exit_code = 0

    if args.check_contract_freeze:
        frep = check_contract_freeze(root, base_ref=args.base_ref)
        if args.as_json:
            print(json.dumps(frep, indent=2))
        else:
            status_label = "PASS" if frep["valid"] else "FAIL"
            print(f"Contract Freeze Check: {status_label}")
            for viol in frep["violations"]:
                print(f"  [ERROR] {viol['code']} ({viol['file']}): {viol['message']}")
        if not frep["valid"]:
            exit_code = 1

    if args.validate_specs:
        vrep = validate_task_specs(
            root,
            args.task,
            canonical_specs_override=args.canonical_specs,
            strict_budgets=args.strict_budgets,
        )
        if args.as_json:
            print(json.dumps(vrep, indent=2))
        else:
            status_label = "PASS" if vrep["valid"] else "FAIL"
            print(f"Spec Validation ({args.task}): {status_label} (canonical: {vrep['canonical_specs_root']})")
            for err in vrep["errors"]:
                loc = f"{err['file']}:{err['line']}" if "line" in err else err["file"]
                print(f"  [ERROR] {err['code']} ({loc}): {err['message']}")
            for warn in vrep["warnings"]:
                print(f"  [WARN]  {warn['code']}: {warn['message']}")
            if vrep["spec_validate_cmd"]:
                print(f"  [INFO]  External validator configured: {vrep['spec_validate_cmd']}")
        if not vrep["valid"]:
            exit_code = 1

    if args.check_budgets:
        brep = check_artifact_budgets(root, args.task)
        if args.as_json:
            print(json.dumps(brep, indent=2))
        else:
            status_label = "PASS" if brep["valid"] else "FAIL"
            print(
                f"Artifact Budgets ({args.task}): {status_label} "
                f"(files={brep['artifact_file_count']}, lines={brep['artifact_total_lines']})"
            )
            for viol in brep["violations"]:
                print(f"  [ERROR] {viol['code']}: {viol['message']}")
        if not brep["valid"]:
            exit_code = 1

    if args.sync_adrs:
        created, skipped, routed = sync_eligible_adrs(root, args.task, vault_adrs=vault_adrs)
        if args.as_json:
            print(json.dumps({"created": created, "skipped_existing": skipped, "routed_vault": routed}, indent=2))
        else:
            print(f"Synced ADRs for {args.task}: created={len(created)}, skipped={len(skipped)}, vault={len(routed)}")

    if args.status:
        report = build_status_report(root, args.task, vault_adrs=vault_adrs)
        if args.as_json:
            print(json.dumps(asdict(report), indent=2))
        else:
            cb = report.checkboxes
            cb_str = f"{cb.completed}/{cb.total} ({cb.file})" if cb else "None"
            print(f"Task: {report.task_id}")
            print(f"  Workspace Exists: {report.task_dir_exists}")
            print(f"  Strategy: {report.strategy or 'Unknown'}")
            print(f"  Target 2 Verdict: {report.target_2_verdict or 'Pending'}")
            print(f"  Checkboxes: {cb_str}")
            print(f"  Delta Specs: {len(report.delta_specs)}")
            print(f"  Eligible ADRs: {len(report.delta_adrs)} (Unsynced: {len(report.unsynced_adrs)})")
            print(f"  Non-Deviation Vault Notes: {len(report.non_deviation_adrs)}")
            print(f"  Leaked Delta Headers: {len(report.leaked_delta_headers_in_main_specs)}")
            print(f"  Detected Local Vault: {report.detected_vault_path or 'None'}")

    if args.archive:
        try:
            res = archive_task(
                root=root,
                task_id=args.task,
                action=args.action,
                reports=args.reports,
                vault_dir_override=args.vault_dir,
                vault_adrs=vault_adrs,
                skip_sync_check=args.skip_sync_check,
            )
        except (FileNotFoundError, RuntimeError) as exc:
            print(f"Archive blocked: {exc}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            print(
                f"Finalized {args.task}: action={res['action']}, removed={res['removed']}, "
                f"archived_reports={res['archived_reports']}, vault_exported={res['vault_exported']}"
            )

    if not (
        args.status
        or args.validate_specs
        or args.check_budgets
        or args.check_contract_freeze
        or args.sync_adrs
        or args.archive
    ):
        print(
            "Specify at least one of --status, --validate-specs, --check-budgets, --check-contract-freeze, --sync-adrs, --archive, or --selftest.",
            file=sys.stderr,
        )
        return 2
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
