#!/usr/bin/env python3
"""Cross-platform updater for NLP-agent (Windows, macOS, Linux).

Upgrades existing OpenCode (v1/v2), Claude Code, and/or Pi (https://pi.dev/)
installations from previous versions, cleans up obsolete files, and migrates
./nlp-spec/ workspaces.
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from install import (
    _auto_detect_tooling_md,
    build_target_manifest,
    infer_target_from_dir,
    make_scripts_executable,
    normalize_target_name,
    read_saved_capacity_models,
    read_saved_tooling_config,
    resolve_capacity_models,
    resolve_default_target_dir,
    resolve_tooling_config,
)

LEGACY_SKILL_DIRS = (
    "skills/nlp-spec-archive",
    "skills/nlp-openspec-archive",
    "skill/nlp-spec-archive",
    "skill/nlp-openspec-archive",
    "skills/nlp-openspec-propose",
    "skill/nlp-openspec-propose",
    "skills/nlp-openspec-update-change",
    "skill/nlp-openspec-update-change",
    "skills/nlp-openspec-apply-change",
    "skill/nlp-openspec-apply-change",
    "skills/nlp-openspec-sync-specs",
    "skill/nlp-openspec-sync-specs",
    "skills/nlp-openspec-archive-change",
    "skill/nlp-openspec-archive-change",
    "skills/nlp-openspec-explore",
    "skill/nlp-openspec-explore",
)
LEGACY_FILES = (
    "commands/nlp-spec-archive.md",
    "commands/nlp-openspec-archive.md",
    "commands/nlp-openspec-propose.md",
    "commands/nlp-openspec-update-change.md",
    "commands/nlp-openspec-apply-change.md",
    "commands/nlp-openspec-sync-specs.md",
    "commands/nlp-openspec-archive-change.md",
    "commands/nlp-openspec-explore.md",
    "commands/tote-mini.md",
    "agents/tote-mini.md",
    "agent/tote-mini.md",
    "agents/tote-mini-reviewer.md",
    "agent/tote-mini-reviewer.md",
    "agents/build-agent.md",
    "agent/build-agent.md",
    "agents/test-engineer.md",
    "agent/test-engineer.md",
    "agents/code-reviewer.md",
    "agent/code-reviewer.md",
    "agents/external-scout.md",
    "agent/external-scout.md",
    "agents/tote-exit-auditor.md",
    "agent/tote-exit-auditor.md",
    "agents/score-symptoms.md",
    "agent/score-symptoms.md",
    "agents/score-causes.md",
    "agent/score-causes.md",
    "agents/score-outcome.md",
    "agent/score-outcome.md",
    "agents/score-resources.md",
    "agent/score-resources.md",
    "agents/score-effects.md",
    "agent/score-effects.md",
    "skills/tote-spec/templates/exit-audit.md",
    "skill/tote-spec/templates/exit-audit.md",
    "skills/score-spec/templates/symptoms.md",
    "skill/score-spec/templates/symptoms.md",
    "skills/score-spec/templates/causes.md",
    "skill/score-spec/templates/causes.md",
    "skills/score-spec/templates/outcome.md",
    "skill/score-spec/templates/outcome.md",
    "skills/score-spec/templates/resources.md",
    "skill/score-spec/templates/resources.md",
    "skills/score-spec/templates/effects.md",
    "skill/score-spec/templates/effects.md",
    "skills/score-spec/templates/task.md",
    "skill/score-spec/templates/task.md",
    "skills/disney-spec/templates/task.md",
    "skill/disney-spec/templates/task.md",
    "skills/disney-spec/templates/plan.md",
    "skill/disney-spec/templates/plan.md",
)
WORKSPACE_REPLACEMENTS = (
    (
        "(`SIMPLE_OPERATION` | `DISNEY_SPEC` | `SCORE_SPEC`)",
        "(`SIMPLE_OPERATION` | `DISNEY_SPEC` | `SCORE_SPEC` | `SUB_TOTE`)",
    ),
    (
        "`<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC>`",
        "`<SIMPLE_OPERATION | DISNEY_SPEC | SCORE_SPEC | SUB_TOTE>`",
    ),
    (
        "sub-totes/",
        "subtotes-spec/",
    ),
)


def read_registry_version(reg_path: pathlib.Path) -> str:
    if not reg_path.is_file():
        return "none"
    try:
        data = json.loads(reg_path.read_text(encoding="utf-8"))
        return str(data.get("version", "unknown"))
    except Exception:
        return "unknown"


def collect_previous_managed_paths(reg_path: pathlib.Path) -> set[str]:
    if not reg_path.is_file():
        return set()
    try:
        data = json.loads(reg_path.read_text(encoding="utf-8"))
    except Exception:
        return set()

    managed: set[str] = set()
    installed_files = data.get("installedFiles")
    if isinstance(installed_files, list):
        for item in installed_files:
            if isinstance(item, str) and item:
                managed.add(item)

    comps = data.get("components", {})
    for group in ("agents", "subagents", "skills"):
        for entry in comps.get(group, []):
            path = entry.get("path")
            if isinstance(path, str) and path:
                managed.add(path)
                if path.startswith("agents/"):
                    managed.add("agent/" + path[len("agents/") :])
                elif path.startswith("skills/"):
                    managed.add("skill/" + path[len("skills/") :])
    return managed


def remove_empty_parents(path: pathlib.Path, stop_at: pathlib.Path) -> None:
    cur = path.parent
    while cur != stop_at and stop_at in cur.parents:
        try:
            cur.rmdir()
        except OSError:
            break
        cur = cur.parent


def update_single_target(
    script_dir: pathlib.Path,
    target_dir: pathlib.Path,
    target: str,
    backup_enabled: bool = True,
    dry_run: bool = False,
    model_fast: str | None = None,
    model_balanced: str | None = None,
    model_deep: str | None = None,
    model_map_path: str | None = None,
    clear_models: bool = False,
    mcp_browser: list[str] | None = None,
    mcp_design: list[str] | None = None,
    mcp_docs: list[str] | None = None,
    mcp_vcs: list[str] | None = None,
    mcp_map_path: str | None = None,
    allow_shell: list[str] | None = None,
    tooling_md_path: pathlib.Path | None = None,
    clear_tooling: bool = False,
) -> tuple[int, int, int, int]:
    old_version = read_registry_version(target_dir / "registry.json")
    new_version = read_registry_version(script_dir / "registry.json")
    print(f"Updating NLP-agent ({target}) in {target_dir} (version: {old_version} -> {new_version})")

    saved_models = read_saved_capacity_models(target_dir)
    capacity_models = resolve_capacity_models(
        model_fast=model_fast,
        model_balanced=model_balanced,
        model_deep=model_deep,
        model_map_path=model_map_path,
        existing_models=saved_models,
        clear_models=clear_models,
    )

    saved_mcp, saved_shell = read_saved_tooling_config(target_dir)
    extra_mcp_slots, extra_shell_allow = resolve_tooling_config(
        mcp_browser=mcp_browser,
        mcp_design=mcp_design,
        mcp_docs=mcp_docs,
        mcp_vcs=mcp_vcs,
        mcp_map_path=mcp_map_path,
        allow_shell=allow_shell,
        tooling_md_path=tooling_md_path,
        existing_mcp=saved_mcp,
        existing_shell=saved_shell,
        clear_tooling=clear_tooling,
    )

    manifest = build_target_manifest(
        script_dir,
        target,
        capacity_models=capacity_models,
        extra_mcp_slots=extra_mcp_slots,
        extra_shell_allow=extra_shell_allow,
    )
    old_managed = collect_previous_managed_paths(target_dir / "registry.json")

    for legacy_dir_rel in LEGACY_SKILL_DIRS:
        legacy_dir = target_dir / legacy_dir_rel
        if legacy_dir.is_dir():
            for f in sorted(legacy_dir.rglob("*")):
                if f.is_file():
                    old_managed.add(f.relative_to(target_dir).as_posix())
    for legacy_file_rel in LEGACY_FILES:
        if (target_dir / legacy_file_rel).is_file():
            old_managed.add(legacy_file_rel)

    obsolete_rels = sorted(old_managed - set(manifest.keys()))

    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = target_dir / f".backup-update-{timestamp}"
    backed_up = False

    added = 0
    updated = 0
    removed = 0
    unchanged = 0

    def backup_existing(src_file: pathlib.Path, rel_path: str) -> None:
        nonlocal backed_up
        if dry_run or not backup_enabled or not src_file.is_file():
            return
        b_dest = backup_dir / rel_path
        b_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, b_dest)
        backed_up = True

    # 1. Remove obsolete files from previous versions
    for rel_path in obsolete_rels:
        dest = target_dir / rel_path
        if not dest.is_file():
            continue
        removed += 1
        if dry_run:
            print(f"[DRY-RUN] REMOVE {rel_path}")
        else:
            backup_existing(dest, rel_path)
            dest.unlink()
            remove_empty_parents(dest, target_dir)
            print(f"Removed obsolete file: {rel_path}")

    # 2. Add new and update modified files
    for rel_path, content in manifest.items():
        dest = target_dir / rel_path
        if not dest.is_file():
            added += 1
            if dry_run:
                print(f"[DRY-RUN] ADD    {rel_path}")
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
                print(f"Added:   {rel_path}")
        elif dest.read_bytes() != content:
            updated += 1
            if dry_run:
                print(f"[DRY-RUN] UPDATE {rel_path}")
            else:
                backup_existing(dest, rel_path)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
                print(f"Updated: {rel_path}")
        else:
            unchanged += 1

    if not dry_run:
        make_scripts_executable(target_dir)
        for selftest_rel in (
            "skills/add-context/scripts/spec-index.py",
            "skills/tote-finalize/scripts/nlp-sync.py",
            "skills/tote-spec/scripts/figma-prune.py",
            "skills/asd-ste100/scripts/ste-lint.py",
        ):
            script_path = target_dir / selftest_rel
            if script_path.is_file():
                subprocess.run(
                    [sys.executable, "-I", str(script_path), "--selftest"],
                    check=True,
                    stdout=subprocess.DEVNULL,
                )

    if backed_up:
        print(f"Backed up previous files to {backup_dir}")

    return added, updated, removed, unchanged


def migrate_nlp_spec_workspaces(project_root: pathlib.Path, dry_run: bool = False) -> int:
    nlp_spec = project_root / "nlp-spec"
    if not nlp_spec.exists() and not nlp_spec.is_symlink():
        return 0
    reserved = {"specs", "adrs", "context", "archive", "changes"}
    changes_root = nlp_spec / "changes"
    migrated = 0

    # If top-level ./nlp-spec is a symlink to an external directory outside the repo,
    # convert ./nlp-spec into a real directory and move each task's external link to ./nlp-spec/changes/<task-id>/symlink
    if nlp_spec.is_symlink():
        ext_target = nlp_spec.resolve()
        migrated += 1
        if dry_run:
            print(
                f"[DRY-RUN] MIGRATE convert top-level symlink nlp-spec -> {ext_target} "
                f"into real nlp-spec/changes/<task-id>/symlink"
            )
            return migrated
        nlp_spec.unlink()
        nlp_spec.mkdir(parents=True, exist_ok=True)
        if ext_target.is_dir():
            for ext_entry in sorted(ext_target.iterdir()):
                if ext_entry.name.startswith("."):
                    continue
                if ext_entry.name in reserved and ext_entry.is_dir():
                    shutil.copytree(ext_entry, nlp_spec / ext_entry.name, dirs_exist_ok=True)
                elif ext_entry.is_dir():
                    task_dir = changes_root / ext_entry.name
                    task_dir.mkdir(parents=True, exist_ok=True)
                    for child in sorted(ext_entry.iterdir()):
                        dst_child = task_dir / child.name
                        if child.is_dir() and not child.is_symlink():
                            shutil.copytree(child, dst_child, dirs_exist_ok=True)
                        elif child.is_file():
                            shutil.copy2(child, dst_child)
                    symlink_path = task_dir / "symlink"
                    if not symlink_path.exists() and not symlink_path.is_symlink():
                        try:
                            symlink_path.symlink_to(ext_entry, target_is_directory=True)
                        except OSError:
                            pass
                    print(
                        f"Migrated: converted external task {ext_entry} -> "
                        f"nlp-spec/changes/{ext_entry.name}/symlink"
                    )

    if not nlp_spec.is_dir():
        return migrated

    # Move legacy top-level ./nlp-spec/<task-id>/ workspaces into ./nlp-spec/changes/<task-id>/
    for entry in sorted(nlp_spec.iterdir()):
        if not entry.is_dir() or entry.name in reserved or entry.name.startswith("."):
            continue
        dst = changes_root / entry.name
        if not dst.exists():
            migrated += 1
            rel_old = entry.relative_to(project_root).as_posix()
            rel_new = dst.relative_to(project_root).as_posix()
            if dry_run:
                print(f"[DRY-RUN] MIGRATE move {rel_old} -> {rel_new}")
            else:
                changes_root.mkdir(parents=True, exist_ok=True)
                entry.rename(dst)
                print(f"Migrated: moved {rel_old} -> {rel_new}")

    task_entries: list[pathlib.Path] = []
    if changes_root.is_dir():
        task_entries.extend(
            p for p in sorted(changes_root.iterdir()) if p.is_dir() and not p.name.startswith(".")
        )
    if dry_run:
        # In dry-run, legacy top-level task dirs were not moved yet; inspect them too
        task_entries.extend(
            p
            for p in sorted(nlp_spec.iterdir())
            if p.is_dir() and p.name not in reserved and not p.name.startswith(".")
        )

    for entry in task_entries:
        assets_dir = entry / "assets"
        if not assets_dir.is_dir():
            migrated += 1
            rel_assets = assets_dir.relative_to(project_root).as_posix()
            if dry_run:
                print(f"[DRY-RUN] MIGRATE create {rel_assets}")
            else:
                assets_dir.mkdir(parents=True, exist_ok=True)
                print(f"Migrated: created {rel_assets}")

        old_subtotes = entry / "sub-totes"
        new_subtotes = entry / "subtotes-spec"
        if old_subtotes.is_dir() and not new_subtotes.exists():
            migrated += 1
            rel_old = old_subtotes.relative_to(project_root).as_posix()
            rel_new = new_subtotes.relative_to(project_root).as_posix()
            if dry_run:
                print(f"[DRY-RUN] MIGRATE rename {rel_old} -> {rel_new}")
            else:
                old_subtotes.rename(new_subtotes)
                print(f"Migrated: renamed {rel_old} -> {rel_new}")

        old_task_md = entry / "tote-spec" / "task.md"
        new_task_md = entry / "task.md"
        if old_task_md.is_file() and not new_task_md.exists():
            migrated += 1
            rel_old = old_task_md.relative_to(project_root).as_posix()
            rel_new = new_task_md.relative_to(project_root).as_posix()
            if dry_run:
                print(f"[DRY-RUN] MIGRATE move {rel_old} -> {rel_new}")
            else:
                old_task_md.rename(new_task_md)
                print(f"Migrated: moved {rel_old} -> {rel_new}")

        for md_rel in (
            "task.md",
            "report.md",
            "tote-spec/dialogue.md",
            "tote-spec/target-1.md",
            "tote-spec/target-2.md",
        ):
            md_file = entry / md_rel
            if not md_file.is_file():
                continue
            text = md_file.read_text(encoding="utf-8", errors="replace")
            updated_text = text
            for old_str, new_str in WORKSPACE_REPLACEMENTS:
                updated_text = updated_text.replace(old_str, new_str)
            if updated_text != text:
                migrated += 1
                rel_md = md_file.relative_to(project_root).as_posix()
                if dry_run:
                    print(f"[DRY-RUN] MIGRATE update {rel_md}")
                else:
                    md_file.write_text(updated_text, encoding="utf-8")
                    print(f"Migrated: updated {rel_md}")

    return migrated


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Update an existing NLP-agent installation (OpenCode v1/v2, Claude Code, and Pi) on Windows, macOS, and Linux."
    )
    parser.add_argument(
        "target_dir",
        nargs="?",
        help="Optional target installation directory (e.g. .opencode, .claude, or .pi)",
    )
    parser.add_argument(
        "--target",
        default=None,
        help="Target platform: opencode (or opencode-v2), opencode-v1, claude (or claude-code), pi (pi.dev), or all",
    )
    parser.add_argument(
        "--opencode",
        dest="target_flag",
        action="store_const",
        const="opencode-v2",
        help="Update OpenCode v2 installation",
    )
    parser.add_argument(
        "--opencode-v1",
        dest="target_flag",
        action="store_const",
        const="opencode-v1",
        help="Update OpenCode v1 installation (.opencode/agent + .opencode/agents)",
    )
    parser.add_argument(
        "--opencode-v2",
        dest="target_flag",
        action="store_const",
        const="opencode-v2",
        help="Update OpenCode v2 installation (.opencode/agents)",
    )
    parser.add_argument(
        "--claude",
        "--claude-code",
        dest="target_flag",
        action="store_const",
        const="claude",
        help="Update Claude Code installation (.claude/)",
    )
    parser.add_argument(
        "--pi",
        "--pi-dev",
        "--pi-coding-agent",
        dest="target_flag",
        action="store_const",
        const="pi",
        help="Update Pi (https://pi.dev/) installation (.pi/ or ~/.pi/agent/)",
    )
    parser.add_argument(
        "--all",
        dest="target_flag",
        action="store_const",
        const="all",
        help="Update OpenCode (.opencode/), Claude Code (.claude/), and Pi (.pi/)",
    )
    parser.add_argument(
        "--global",
        dest="global_mode",
        action="store_true",
        help="Update the user's global configuration (~/.config/opencode, ~/.claude, and/or ~/.pi/agent)",
    )
    parser.add_argument(
        "--project-root",
        default=None,
        help="Project root containing ./nlp-spec/ to migrate",
    )
    parser.add_argument(
        "--model-fast",
        default=None,
        help="Optional agnostic model ID for fast-discovery agents (overrides saved/env value)",
    )
    parser.add_argument(
        "--model-balanced",
        default=None,
        help="Optional agnostic model ID for balanced-execution agents (overrides saved/env value)",
    )
    parser.add_argument(
        "--model-deep",
        default=None,
        help="Optional agnostic model ID for deep-reasoning agents (overrides saved/env value)",
    )
    parser.add_argument(
        "--model-map",
        default=None,
        help="Optional JSON file mapping capacity tiers to model IDs",
    )
    parser.add_argument(
        "--clear-models",
        action="store_true",
        help="Clear previously saved capacityModels bindings so agents inherit the runtime default model",
    )
    parser.add_argument(
        "--mcp-browser",
        action="append",
        default=None,
        help="Additional MCP server name or tool prefix glob for the browser slot (repeatable or comma-separated)",
    )
    parser.add_argument(
        "--mcp-design",
        action="append",
        default=None,
        help="Additional MCP server name or tool prefix glob for the design slot (e.g. framelink, figma-dev-mode_*)",
    )
    parser.add_argument(
        "--mcp-docs",
        action="append",
        default=None,
        help="Additional MCP server name or tool prefix glob for the docs slot",
    )
    parser.add_argument(
        "--mcp-vcs",
        action="append",
        default=None,
        help="Additional MCP server name or tool prefix glob for the vcs slot",
    )
    parser.add_argument(
        "--mcp-map",
        default=None,
        help="Optional JSON file mapping capability slots (browser, design, docs, vcs) to MCP server names or tool globs",
    )
    parser.add_argument(
        "--allow-shell",
        action="append",
        default=None,
        help="Additional project test/lint/validator shell command prefix allowed for auditor agents (repeatable or comma-separated)",
    )
    parser.add_argument(
        "--tooling",
        default=None,
        help="Optional path to tooling.md (auto-detected at <project>/nlp-spec/context/standards/tooling.md if present)",
    )
    parser.add_argument(
        "--clear-tooling",
        action="store_true",
        help="Clear previously saved mcpSlotTools and extraShellAllow bindings from registry.json",
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Overwrite existing files without creating a backup folder",
    )
    parser.add_argument(
        "--no-migrate",
        action="store_true",
        help="Skip migrating ./nlp-spec/ task workspaces",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be added, updated, removed, or migrated",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    script_dir = pathlib.Path(__file__).resolve().parent
    cwd = pathlib.Path.cwd()

    raw_target = args.target or args.target_flag
    plan: list[tuple[pathlib.Path, str]] = []

    if raw_target:
        try:
            norm = normalize_target_name(raw_target)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if norm == "all":
            if args.target_dir:
                print("Cannot combine a single TARGET_DIR with --target all", file=sys.stderr)
                return 2
            oc_dir = resolve_default_target_dir("opencode-v2", args.global_mode, cwd)
            oc_target = infer_target_from_dir(oc_dir) if oc_dir.is_dir() else "opencode-v2"
            cl_dir = resolve_default_target_dir("claude", args.global_mode, cwd)
            pi_dir = resolve_default_target_dir("pi", args.global_mode, cwd)
            plan.append((oc_dir, oc_target))
            plan.append((cl_dir, "claude"))
            plan.append((pi_dir, "pi"))
        else:
            t_dir = (
                pathlib.Path(args.target_dir)
                if args.target_dir
                else resolve_default_target_dir(norm, args.global_mode, cwd)
            )
            plan.append((t_dir, norm))
    elif args.target_dir:
        t_dir = pathlib.Path(args.target_dir)
        plan.append((t_dir, infer_target_from_dir(t_dir)))
    else:
        # Auto-detect installed targets in the project (or global directories)
        oc_dir = resolve_default_target_dir("opencode-v2", args.global_mode, cwd)
        cl_dir = resolve_default_target_dir("claude", args.global_mode, cwd)
        pi_dir = resolve_default_target_dir("pi", args.global_mode, cwd)
        if oc_dir.is_dir():
            plan.append((oc_dir, infer_target_from_dir(oc_dir)))
        if cl_dir.is_dir():
            plan.append((cl_dir, "claude"))
        if pi_dir.is_dir():
            plan.append((pi_dir, "pi"))
        if not plan:
            plan.append((oc_dir, "opencode-v2"))

    total_added = 0
    total_updated = 0
    total_removed = 0
    total_unchanged = 0

    for t_dir, t_name in plan:
        explicit_tooling = args.tooling
        if not explicit_tooling and args.project_root:
            cand = pathlib.Path(args.project_root) / "nlp-spec" / "context" / "standards" / "tooling.md"
            if cand.is_file():
                explicit_tooling = str(cand)
        tooling_md = _auto_detect_tooling_md(explicit_tooling, t_dir, args.global_mode, cwd)
        try:
            a, u, r, unch = update_single_target(
                script_dir=script_dir,
                target_dir=t_dir,
                target=t_name,
                backup_enabled=not args.no_backup,
                dry_run=args.dry_run,
                model_fast=args.model_fast,
                model_balanced=args.model_balanced,
                model_deep=args.model_deep,
                model_map_path=args.model_map,
                clear_models=args.clear_models,
                mcp_browser=args.mcp_browser,
                mcp_design=args.mcp_design,
                mcp_docs=args.mcp_docs,
                mcp_vcs=args.mcp_vcs,
                mcp_map_path=args.mcp_map,
                allow_shell=args.allow_shell,
                tooling_md_path=tooling_md,
                clear_tooling=args.clear_tooling,
            )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"Invalid model or tooling configuration: {exc}", file=sys.stderr)
            return 2
        total_added += a
        total_updated += u
        total_removed += r
        total_unchanged += unch

    migrated = 0
    if not args.no_migrate:
        proj_root: pathlib.Path | None = None
        if args.project_root:
            proj_root = pathlib.Path(args.project_root)
        elif not args.global_mode:
            first_dir = plan[0][0].resolve()
            if first_dir.name in (".opencode", ".claude", ".pi"):
                proj_root = first_dir.parent
            else:
                proj_root = cwd
        if proj_root is not None:
            migrated = migrate_nlp_spec_workspaces(proj_root, dry_run=args.dry_run)

    print(
        f"Summary: added={total_added}, updated={total_updated}, "
        f"removed={total_removed}, unchanged={total_unchanged}, migrated={migrated}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
