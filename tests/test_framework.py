#!/usr/bin/env python3
"""Zero-dependency verification suite for NLP-agent."""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

STALE_IDS = (
    "external-scout",
    "tote-exit-auditor",
    "score-symptoms",
    "score-causes",
    "score-outcome",
    "score-resources",
    "score-effects",
    "nlp-openspec-propose",
    "nlp-openspec-update-change",
    "nlp-openspec-apply-change",
    "nlp-openspec-sync-specs",
    "nlp-openspec-archive-change",
    "nlp-openspec-explore",
    "tote-mini",
    "tote-mini-reviewer",
    "build-agent",
    "test-engineer",
    "code-reviewer",
)

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(((?:\.\.?/)[^)#\s]+)")
FENCED_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


class FrameworkIntegrityTests(unittest.TestCase):
    def test_registry_matches_disk_and_dependencies(self) -> None:
        reg = json.loads((REPO_ROOT / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual(reg["version"], "1.8.0")

        reg_agents: dict[str, str] = {}
        for group in ("agents", "subagents"):
            for entry in reg["components"][group]:
                path = REPO_ROOT / entry["path"]
                self.assertTrue(path.is_file(), f"Missing registry agent path: {entry['path']}")
                reg_agents[entry["id"]] = entry["path"]

        disk_agents = {
            p.stem: f"agents/{p.name}" for p in sorted((REPO_ROOT / "agents").glob("*.md"))
        }
        self.assertEqual(reg_agents, disk_agents)
        # Walt Disney roles must remain isolated
        for disney_id in ("disney-dreamer", "disney-realist", "disney-critic"):
            self.assertIn(disney_id, reg_agents)

        reg_skills: dict[str, str] = {}
        for entry in reg["components"]["skills"]:
            path = REPO_ROOT / entry["path"]
            self.assertTrue(path.is_file(), f"Missing registry skill path: {entry['path']}")
            reg_skills[entry["id"]] = entry["path"]

        disk_skills = {
            p.parent.name: f"skills/{p.parent.name}/SKILL.md"
            for p in sorted((REPO_ROOT / "skills").glob("*/SKILL.md"))
        }
        self.assertEqual(reg_skills, disk_skills)

        for group in ("agents", "subagents"):
            for entry in reg["components"][group]:
                for dep in entry.get("dependencies", []):
                    kind, dep_id = dep.split(":", 1)
                    if kind == "subagent":
                        self.assertIn(dep_id, reg_agents, f"Broken dep {dep} in {entry['id']}")
                    elif kind == "skill":
                        self.assertIn(dep_id, reg_skills, f"Broken dep {dep} in {entry['id']}")

    def test_no_stale_agent_or_skill_references(self) -> None:
        files_to_scan = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "THIRD_PARTY_NOTICES.md",
            REPO_ROOT / "registry.json",
            *sorted((REPO_ROOT / "agents").glob("*.md")),
            *sorted((REPO_ROOT / "skills").rglob("*.md")),
        ]
        stale_hits: list[str] = []
        for path in files_to_scan:
            text = path.read_text(encoding="utf-8", errors="replace")
            for stale in STALE_IDS:
                if stale in text:
                    stale_hits.append(f"{path.relative_to(REPO_ROOT)}: {stale}")
        self.assertEqual(stale_hits, [], "Found stale references:\n" + "\n".join(stale_hits))

    def test_adversarial_defect_gates_and_no_duplicate_task_templates(self) -> None:
        # Duplicate strategy task.md / plan.md templates must not exist (Realist/Remedy write directly to living task.md)
        self.assertFalse((REPO_ROOT / "skills/disney-spec/templates/task.md").exists())
        self.assertFalse((REPO_ROOT / "skills/disney-spec/templates/plan.md").exists())
        self.assertFalse((REPO_ROOT / "skills/score-spec/templates/task.md").exists())
        self.assertTrue((REPO_ROOT / "skills/tote-spec/templates/evidence-pack.md").is_file())

        # Single-source review gates (DEF-*) live in review-gates.md with N/A domain scoping;
        # all planning/review agents reference review-gates.md instead of copy-pasting gate walls.
        required_gates = (
            "DEF-AC",
            "DEF-STATE",
            "DEF-COHERENCE",
            "DEF-NOVEL",
            "DEF-ERR",
            "DEF-AUTH",
            "DEF-DESIGN",
            "DEF-SPEC",
        )
        gates_ref = (REPO_ROOT / "skills/tote-spec/references/review-gates.md").read_text(encoding="utf-8")
        for gate in required_gates:
            self.assertIn(gate, gates_ref, f"Missing {gate} in single-source review-gates.md")
        self.assertIn("N/A", gates_ref)
        self.assertIn("[NIT]", gates_ref)

        target2_tpl = (REPO_ROOT / "skills/tote-spec/templates/target-2.md").read_text(encoding="utf-8")
        for gate in required_gates:
            self.assertIn(gate, target2_tpl, f"Missing {gate} row in target-2.md template")

        for rel in (
            "agents/tote-target-2.md",
            "agents/tote.md",
            "agents/tote-reviewer.md",
            "agents/disney-critic.md",
            "agents/disney-realist.md",
            "agents/tote-simple-operation.md",
            "agents/score-remedy.md",
        ):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("review-gates.md", text, f"Missing single-source review-gates.md reference in {rel}")
            self.assertNotIn("stricter than backend", text.lower(), f"Modal scar tissue left in {rel}")
            self.assertNotIn("Escape/backdrop", text, f"Modal scar tissue left in {rel}")

        # Fail-closed Figma/cached-asset rule, dual extraction & UI reference checklist
        t1_md = (REPO_ROOT / "agents/tote-target-1.md").read_text(encoding="utf-8")
        self.assertIn("DEF-DESIGN", t1_md)
        self.assertIn("NEVER delete existing screenshots", t1_md)
        self.assertIn("structured node properties", t1_md.lower())
        figma_tpl = (REPO_ROOT / "skills/tote-spec/templates/figma-context.md").read_text(encoding="utf-8")
        self.assertIn("Visible Elements Inventory", figma_tpl)
        self.assertIn("[NEW_COPY]", figma_tpl)
        self.assertIn("Structured Node Data", figma_tpl)
        self.assertTrue((REPO_ROOT / "skills/tote-spec/references/ui-design-checklist.md").is_file())

        # No 6-gate / 7-gate drift in Target 2, Reviewer, or Critic (all 8 gates live in review-gates.md)
        t2_md = (REPO_ROOT / "agents/tote-target-2.md").read_text(encoding="utf-8")
        critic_md = (REPO_ROOT / "agents/disney-critic.md").read_text(encoding="utf-8")
        tote_rev_md = (REPO_ROOT / "agents/tote-reviewer.md").read_text(encoding="utf-8")
        for forbidden_count in ("6-gate", "7-gate", "7-Gate"):
            self.assertNotIn(forbidden_count, t2_md)
            self.assertNotIn(forbidden_count, critic_md)
            self.assertNotIn(forbidden_count, tote_rev_md)
        self.assertIn("all applicable Hunt A gates PASS or `N/A`", t2_md)
        self.assertIn("nlp-sync.py --validate-specs", t2_md)
        self.assertIn("DEF-DESIGN", critic_md.split("## Specification Readiness Gate", 1)[1])
        self.assertIn("DEF-AC", critic_md.split("## Specification Readiness Gate", 1)[1])

        # Plan-quality hardening: DEF-AC traceability & anti-premise-laundering, Sibling-Value Grep,
        # Full Canonical Capability Read, Copy-to-Template Table, and Ticket-First Blind Reviewer Lens
        self.assertIn("Proof Behind Every Premise", gates_ref)
        self.assertIn("Sibling-Value Grep", gates_ref)
        self.assertIn("Copy-to-Template Table", gates_ref)
        self.assertIn("Read Whole Capability Spec", gates_ref)
        self.assertIn("Independent Reviewer Lens", gates_ref)
        tote_md = (REPO_ROOT / "agents/tote.md").read_text(encoding="utf-8")
        self.assertIn("Proof Behind Every Premise", tote_md)
        self.assertIn("Proof Behind Every Premise", t1_md)
        self.assertIn("Ticket-First Blind Pass", tote_rev_md)
        self.assertIn("Ticket-First Blind", t2_md)
        ui_checklist = (REPO_ROOT / "skills/tote-spec/references/ui-design-checklist.md").read_text(encoding="utf-8")
        self.assertIn("Copy-to-Template Table", ui_checklist)
        task_tpl_preview = (REPO_ROOT / "skills/tote-spec/templates/task.md").read_text(encoding="utf-8")
        self.assertIn("AC Traceability (`DEF-AC`", task_tpl_preview)
        self.assertIn("Recorded User Decisions & Verified Premises", task_tpl_preview)
        self.assertIn("Sibling-Value Grep", task_tpl_preview)
        self.assertIn("Copy-to-Template Table", task_tpl_preview)
        self.assertIn("Full Canonical Capability Impact", task_tpl_preview)

        # TDD tests-fail-first and per-task Verify in planning/execution templates
        for rel in (
            "skills/tote-spec/templates/task.md",
            "skills/tote-spec/templates/operation.md",
        ):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("Tests-Fail-First", text, f"Missing TDD ordering in {rel}")
            self.assertIn("**Verify**:", text, f"Missing per-task Verify in {rel}")

        # Role-isolated attention control: isolated UX spec, independent regression gate, leaf Target 2 with test runners, evidence-pack & single living task.md
        dreamer_md = (REPO_ROOT / "agents/disney-dreamer.md").read_text(encoding="utf-8")
        self.assertIn("Isolated Context", dreamer_md)
        remedy_md = (REPO_ROOT / "agents/score-remedy.md").read_text(encoding="utf-8")
        self.assertIn("READY_FOR_ECOLOGY_AUDIT", remedy_md)
        self.assertIn("never self-grades its own regression", remedy_md.lower())
        self.assertNotIn("exit-audit-disney", t2_md)
        self.assertIn("subagent: deny", t2_md)
        self.assertIn("pytest*", t2_md)
        self.assertIn("capacity: deep-reasoning", t1_md)
        for rel in (
            "agents/tote-heavy.md",
            "agents/disney-realist.md",
            "agents/disney-critic.md",
            "agents/score-diagnose.md",
            "agents/score-remedy.md",
            "agents/tote-target-2.md",
        ):
            self.assertIn("evidence-pack.md", (REPO_ROOT / rel).read_text(encoding="utf-8"), f"Missing evidence-pack.md in {rel}")
        apply_md = (REPO_ROOT / "skills/tote-apply/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Sequential-by-Default", apply_md)

        # Strict model-agnosticism across all agents and skills
        for md_path in (
            *sorted((REPO_ROOT / "agents").glob("*.md")),
            *sorted((REPO_ROOT / "skills").rglob("*.md")),
        ):
            lower = md_path.read_text(encoding="utf-8", errors="replace").lower()
            for forbidden in ("qwen", "amd-395", "strata_5080", "unsloth", "iq4_xs"):
                self.assertNotIn(forbidden, lower, f"Hardcoded model/hardware token '{forbidden}' leaked into {md_path}")

        # Self-contained canonical_specs_root, spec_validate_cmd, repo-wide scan & stale spec check
        tooling_tpl = (REPO_ROOT / "skills/setup/templates/tooling.md").read_text(encoding="utf-8")
        self.assertIn("canonical_specs_root", tooling_tpl)
        self.assertIn("spec_validate_cmd", tooling_tpl)
        scout_md = (REPO_ROOT / "agents/context-scout.md").read_text(encoding="utf-8")
        self.assertIn("canonical_specs_root", scout_md)
        self.assertIn("**/specs/**/spec.md", scout_md)
        self.assertIn("STALE_CANONICAL_SPEC", scout_md)
        self.assertIn("git log*", scout_md)
        self.assertNotIn("openspec", scout_md.lower())

        # Single living task.md (SUB_TOTE draft-tasks.md), tote-finalize canonical_specs_root, and prompt sync
        for rel in ("skills/disney-spec/SKILL.md", "skills/score-spec/SKILL.md", "agents/tote-subagent.md", "agents/tote-heavy.md"):
            self.assertIn("draft-tasks.md", (REPO_ROOT / rel).read_text(encoding="utf-8"), f"Missing SUB_TOTE draft-tasks.md support in {rel}")
        for rel in ("skills/disney-spec/SKILL.md", "skills/score-spec/SKILL.md"):
            self.assertIn("STATUS: DRAFT", (REPO_ROOT / rel).read_text(encoding="utf-8"), f"Missing living task.md STATUS: DRAFT lifecycle in {rel}")
        finalize_md = (REPO_ROOT / "skills/tote-finalize/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("canonical_specs_root", finalize_md)
        self.assertIn("--validate-specs", finalize_md)
        subprompts_md = (REPO_ROOT / "skills/tote-spec/references/subagent-prompts.md").read_text(encoding="utf-8")
        self.assertIn("--validate-specs", subprompts_md)
        self.assertIn("STALE_CANONICAL_SPEC", subprompts_md)
        self.assertNotIn("Keep & X", subprompts_md)
        setup_md = (REPO_ROOT / "skills/setup/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("six standard capability slots", setup_md)
        self.assertNotIn("across the five slots", setup_md)
        tote_rev_src = (REPO_ROOT / "agents/tote-reviewer.md").read_text(encoding="utf-8")
        self.assertIn("gh pr diff*", tote_rev_src)
        self.assertIn("git fetch*", tote_rev_src)
        self.assertIn("canonical_specs_root", tote_rev_src)
        self.assertNotIn("strictly read-only", tote_rev_src.lower())
        self.assertIn("git status --short", tote_rev_src)
        modeling_src = (REPO_ROOT / "agents/modeling-agent.md").read_text(encoding="utf-8")
        self.assertIn("tote-heavy", modeling_src)

        # No leaky leading-wildcard substring shell allows (*browse*, *figma*, *playwright*, etc.)
        for agent_file in sorted((REPO_ROOT / "agents").glob("*.md")):
            fm = agent_file.read_text(encoding="utf-8").split("---", 2)[1]
            for bad_glob in ('"*browse*"', '"*opencode*browse*"', '"*playwright*"', '"*figma*"', '"*penpot*"', '"*storybook*"'):
                self.assertNotIn(bad_glob, fm, f"Leaky substring shell allow {bad_glob} in {agent_file.name}")

        # git add --all / git -C ... bypasses must be denied wherever git add -A is denied
        for rel in ("agents/tote.md", "agents/tote-heavy.md", "agents/tote-simple-operation.md", "agents/tote-subagent.md"):
            fm = (REPO_ROOT / rel).read_text(encoding="utf-8").split("---", 2)[1]
            self.assertIn('"git add --all*"', fm, f"Missing git add --all* deny in {rel}")
            self.assertIn('"git * add .*"', fm, f"Missing git * add .* deny in {rel}")
            self.assertIn('"git push -f*"', fm, f"Missing git push -f* deny in {rel}")

        # Module-planning hardening: conditional interface/DAG contract, OE-* protection, and contract-first SUB_TOTE
        self.assertIn("no circular imports", gates_ref.lower())
        task_tpl = (REPO_ROOT / "skills/tote-spec/templates/task.md").read_text(encoding="utf-8")
        self.assertIn("Module Boundary & Interface Contract", task_tpl)
        self.assertIn("Dependency Direction (DAG)", task_tpl)
        self.assertIn("exempt from `OE-*`", task_tpl)
        for rel in ("agents/tote-target-2.md", "agents/tote-reviewer.md"):
            self.assertIn("extensibility invariants", (REPO_ROOT / rel).read_text(encoding="utf-8").lower())
        for rel in ("agents/tote-target-1.md", "agents/tote-heavy.md", "skills/tote-spec/SKILL.md"):
            self.assertIn("Contract-First", (REPO_ROOT / rel).read_text(encoding="utf-8"))
        self.assertIn("locked shared inter-module interface contract", (REPO_ROOT / "agents/tote-subagent.md").read_text(encoding="utf-8"))

        # Plain-engineering Precision, Handoff, Recovery & User-Preference protocols + vocabulary.md
        nlp_proto = (REPO_ROOT / "skills/tote-spec/references/nlp-precision-protocols.md").read_text(encoding="utf-8")
        for token in (
            "Ambiguity Check",
            "Task Handoff Header",
            "Root-Assumption Reset",
            "Retry Circuit Breaker",
            "User Preferences & Repo Conventions",
        ):
            self.assertIn(token, nlp_proto, f"Missing {token} in nlp-precision-protocols.md")
        self.assertIn("Ambiguity Check", gates_ref)
        self.assertIn("Ambiguity Check", t1_md)
        self.assertIn("Root-Assumption Reset", t2_md)
        self.assertIn("Task Handoff Header", apply_md)
        self.assertIn("Retry Circuit Breaker", (REPO_ROOT / "agents/coder-agent.md").read_text(encoding="utf-8"))
        self.assertIn("Legacy Invariant Check", (REPO_ROOT / "agents/score-diagnose.md").read_text(encoding="utf-8"))
        self.assertIn("grilling_depth", tooling_tpl)
        self.assertTrue((REPO_ROOT / "vocabulary.md").is_file(), "Missing vocabulary.md")
        self.assertIn("vocabulary.md", (REPO_ROOT / "README.md").read_text(encoding="utf-8"))

        # Apply contract-freeze, cross-artifact parity, commit-skill loading, and hunk-level scope control
        coder_md = (REPO_ROOT / "agents/coder-agent.md").read_text(encoding="utf-8")
        for deny_pat in ('"**/specs/**"', '"**/adrs/**"', '"**/design.md"'):
            self.assertIn(deny_pat, coder_md, f"Missing frozen-contract edit deny {deny_pat} in coder-agent.md")
        for rel in ("skills/tote-apply/SKILL.md", "agents/tote.md", "agents/tote-reviewer.md", "agents/tote-target-2.md"):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("--check-contract-freeze", txt, f"Missing --check-contract-freeze in {rel}")
        self.assertIn("Cross-Artifact Parity", gates_ref)
        commit_md = (REPO_ROOT / "skills/nlp-commit/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Co-Authored-By:", commit_md)
        self.assertIn("before every single commit", commit_md.lower())

        # Zero stale top-level nlp-spec/<task-id> or duplicate strategy task.md references
        stale_task_path_re = re.compile(r"nlp-spec/(?!changes/)(?:<task-id>|<id>)")
        for path in (
            REPO_ROOT / "README.md",
            REPO_ROOT / "registry.json",
            *sorted((REPO_ROOT / "agents").glob("*.md")),
            *sorted((REPO_ROOT / "skills").rglob("*.md")),
        ):
            text = path.read_text(encoding="utf-8", errors="replace")
            self.assertNotIn("to produce `./nlp-spec/changes/<task-id>/disney-spec/task.md`", text)
            self.assertNotIn("to produce `./nlp-spec/changes/<task-id>/score-spec/task.md`", text)
            self.assertNotIn("tote-spec/task.md", text, f"Found stale tote-spec/task.md in {path}")
            self.assertIsNone(
                stale_task_path_re.search(text),
                f"Found unmigrated nlp-spec/<task-id> path (expected nlp-spec/changes/<task-id>) in {path}",
            )

    def test_relative_markdown_links_resolve(self) -> None:
        broken: list[str] = []
        files = [
            *sorted((REPO_ROOT / "agents").glob("*.md")),
            *sorted((REPO_ROOT / "skills").rglob("*.md")),
        ]
        for md in files:
            # Skip template files that contain placeholder links to task-local sibling artifacts
            if "templates" in md.parts:
                continue
            raw = FENCED_BLOCK_RE.sub("", md.read_text(encoding="utf-8", errors="replace"))
            text = INLINE_CODE_RE.sub("", raw)
            for match in MD_LINK_RE.finditer(text):
                rel_target = match.group(1)
                if "<" in rel_target or ">" in rel_target or "nlp-spec" in rel_target:
                    continue
                resolved = (md.parent / rel_target).resolve()
                if not resolved.exists():
                    broken.append(f"{md.relative_to(REPO_ROOT)} -> {rel_target}")
        self.assertEqual(broken, [], "Broken relative markdown links:\n" + "\n".join(broken))


class InstallerAndUpdaterTests(unittest.TestCase):
    def test_opencode_v2_native_permission_translation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            oc_dir = pathlib.Path(tmp) / ".opencode"
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--opencode", str(oc_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )

            # 1. Main tote agent: catch-all "*" MUST appear BEFORE specific deny overrides (last-match-wins)
            tote_text = (oc_dir / "agents/tote.md").read_text(encoding="utf-8")
            self.assertNotIn("\npermissions:\n", tote_text)
            self.assertIn("\npermission:\n", tote_text)
            self.assertIn("  edit: allow\n", tote_text)
            idx_star = tote_text.index('    "*": allow')
            idx_force = tote_text.index('    "git push --force*": deny')
            self.assertLess(idx_star, idx_force, "Catch-all '*' must precede specific overrides in OpenCode v2")

            # 2. Read-only agent: edit: deny, scoped bash map, and docs MCP slot
            scout_text = (oc_dir / "agents/context-scout.md").read_text(encoding="utf-8")
            self.assertIn("  edit: deny\n", scout_text)
            self.assertIn('  "context7_*": allow\n', scout_text)
            idx_s_star = scout_text.index('    "*": deny')
            idx_s_spec = scout_text.index('    "python3 -I *spec-index.py*": allow')
            self.assertLess(idx_s_star, idx_s_spec)

            # 2b. disney-critic: allowed to run nlp-sync.py & ste-lint.py validators
            critic_text = (oc_dir / "agents/disney-critic.md").read_text(encoding="utf-8")
            idx_c_star = critic_text.index('    "*": deny')
            idx_c_sync = critic_text.index('    "python3 -I *nlp-sync.py*": allow')
            idx_c_ste = critic_text.index('    "python3 -I *ste-lint.py*": allow')
            self.assertLess(idx_c_star, idx_c_sync)
            self.assertLess(idx_c_star, idx_c_ste)

            # 2c. OpenCode v2 MCP allowlists emitted for browser/design/vcs capability slots, plus leaf task: deny & agnostic test runners on tote-target-2
            t1_text = (oc_dir / "agents/tote-target-1.md").read_text(encoding="utf-8")
            t2_text = (oc_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            self.assertIn('  "figma_*": allow\n', t1_text)
            self.assertIn('  "figma-dev-mode_*": allow\n', t1_text)
            self.assertIn('  "framelink_*": allow\n', t1_text)
            self.assertIn('  "mcp_figma_*": allow\n', t1_text)
            self.assertIn('  "opencode-browse_*": allow\n', t2_text)
            self.assertIn('  "figma_*": allow\n', t2_text)
            self.assertIn("  task: deny\n", t2_text)
            t2_bash_block = t2_text.split("  bash:\n", 1)[1].split("  edit:\n", 1)[0]
            self.assertNotIn('    "*": deny', t2_bash_block)
            self.assertIn('    "*": ask', t2_bash_block)
            idx_t2_star = t2_bash_block.index('    "*": ask')
            idx_t2_commit = t2_bash_block.index('    "git commit*": deny')
            idx_t2_rm = t2_bash_block.index('    "rm *": deny')
            for runner in ("pytest*", "vitest*", "bun test*", "uv run pytest*", "make test*", "just test*", "dotnet test*", "mvn test*", "flutter test*"):
                idx_runner = t2_bash_block.index(f'    "{runner}": allow')
                self.assertLess(idx_t2_star, idx_runner)
                self.assertLess(idx_runner, idx_t2_commit)
                self.assertLess(idx_runner, idx_t2_rm)

            # 3. Subagent-locked agent: task: deny
            deep_text = (oc_dir / "agents/deep-systems-thinking.md").read_text(encoding="utf-8")
            self.assertIn("  task: deny\n", deep_text)

            # 3b. tote-reviewer: no-edit/no-subagent, allowlisted test-runner bash with catch-all "*": ask (NOT allow)
            tote_rev = (oc_dir / "agents/tote-reviewer.md").read_text(encoding="utf-8")
            self.assertIn("  edit: deny\n", tote_rev)
            self.assertIn("  task: deny\n", tote_rev)
            self.assertIn('  "opencode-browse_*": allow\n', tote_rev)
            self.assertIn('  "figma_*": allow\n', tote_rev)
            self.assertNotIn('    "*": allow', tote_rev)
            idx_mr_star = tote_rev.index('    "*": ask')
            idx_mr_commit = tote_rev.index('    "git commit*": deny')
            idx_mr_rm = tote_rev.index('    "rm *": deny')
            idx_mr_pytest = tote_rev.index('    "pytest*": allow')
            self.assertLess(idx_mr_star, idx_mr_commit)
            self.assertLess(idx_mr_star, idx_mr_rm)
            self.assertLess(idx_mr_star, idx_mr_pytest)
            self.assertTrue((oc_dir / "agents/tote-heavy.md").is_file())

            # 3c. OpenCode v1 emits MCP tool booleans and disney-critic bash: true
            oc_v1_dir = pathlib.Path(tmp) / ".opencode-v1"
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--opencode-v1", str(oc_v1_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            v1_t2 = (oc_v1_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            v1_critic = (oc_v1_dir / "agents/disney-critic.md").read_text(encoding="utf-8")
            self.assertIn('  "opencode-browse_*": true\n', v1_t2)
            self.assertIn('  "figma_*": true\n', v1_t2)
            self.assertIn("  bash: true\n", v1_critic)

            # 4. Default install stays 100% model-agnostic (no model: injected)
            self.assertNotIn("\nmodel:", scout_text)
            self.assertNotIn("\nmodel:", tote_text)

    def test_agnostic_capacity_model_routing_cli_env_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = pathlib.Path(tmp)

            # JSON map + CLI override precedence
            map_file = t / "models.json"
            map_file.write_text(
                json.dumps(
                    {
                        "fast-discovery": "provider/json-fast",
                        "balanced-execution": "provider/json-balanced",
                        "deep-reasoning": "provider/json-deep",
                    }
                ),
                encoding="utf-8",
            )
            oc_dir = t / "oc-routed"
            env = dict(os.environ)
            env["NLP_AGENT_MODEL_FAST"] = "provider/env-fast"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "install.py"),
                    "--opencode",
                    "--model-map",
                    str(map_file),
                    "--model-deep",
                    "local/cli-opus",
                    str(oc_dir),
                ],
                check=True,
                env=env,
                stdout=subprocess.DEVNULL,
            )
            self.assertIn("model: provider/json-fast", (oc_dir / "agents/context-scout.md").read_text())
            self.assertIn("model: provider/json-balanced", (oc_dir / "agents/coder-agent.md").read_text())
            self.assertIn("model: local/cli-opus", (oc_dir / "agents/tote-target-2.md").read_text())

    def test_claude_code_tools_mcp_slots_and_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cl_dir = pathlib.Path(tmp) / ".claude"
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--claude", str(cl_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            coder = (cl_dir / "agents/coder-agent.md").read_text()
            t2 = (cl_dir / "agents/tote-target-2.md").read_text()
            scout = (cl_dir / "agents/context-scout.md").read_text()
            modeling = (cl_dir / "agents/modeling-agent.md").read_text()
            self.assertIn("mcp__opencode-browse__*", coder)
            self.assertIn("mcp__figma__*", coder)
            self.assertIn("Bash", coder)
            self.assertIn("mcp__opencode-browse__*", t2)
            self.assertIn("mcp__figma__*", t2)
            self.assertNotIn("Task", t2.split("---", 2)[1])
            self.assertIn("mcp__context7__*", scout)
            self.assertIn("WebFetch", scout)
            self.assertIn("mcp__github__*", modeling)
            # Raw portable permissions: block must be stripped for Claude Code targets
            self.assertNotIn("\npermissions:\n", coder)
            self.assertNotIn("\npermissions:\n", scout)
            for cmd in ("tote.md", "tote-heavy.md", "tote-apply.md", "tote-finalize.md", "nlp-explore.md"):
                self.assertTrue((cl_dir / "commands" / cmd).is_file(), f"Missing command: {cmd}")
            tote_rev_cl = (cl_dir / "agents/tote-reviewer.md").read_text()
            self.assertIn("Bash", tote_rev_cl)
            self.assertIn("mcp__opencode-browse__*", tote_rev_cl)
            self.assertIn("mcp__figma__*", tote_rev_cl)
            self.assertNotIn("Edit", tote_rev_cl.split("---", 2)[1])
            self.assertNotIn("Write", tote_rev_cl.split("---", 2)[1])
            self.assertNotIn("Task", tote_rev_cl.split("---", 2)[1])
            self.assertNotIn("\npermissions:\n", tote_rev_cl)
            critic_cl = (cl_dir / "agents/disney-critic.md").read_text()
            self.assertIn("Bash", critic_cl.split("---", 2)[1])

    def test_pi_dev_agents_skills_prompts_global_and_eval_support(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = pathlib.Path(tmp)
            pi_dir = proj / ".pi"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "install.py"),
                    "--pi",
                    "--model-fast",
                    "local/pi-fast",
                    "--mcp-design",
                    "figma-dev-mode_*",
                    str(pi_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )

            # 1. Registry records installedTarget == "pi"
            reg = json.loads((pi_dir / "registry.json").read_text(encoding="utf-8"))
            self.assertEqual(reg["installedTarget"], "pi")

            # 2. Native Pi skills and prompt templates installed
            for skill in ("tote-spec", "tote-apply", "tote-finalize", "nlp-explore", "setup"):
                self.assertTrue((pi_dir / "skills" / skill / "SKILL.md").is_file(), f"Missing Pi skill: {skill}")
            for prompt in ("tote.md", "tote-heavy.md", "tote-apply.md", "tote-finalize.md", "nlp-explore.md"):
                p_file = pi_dir / "prompts" / prompt
                self.assertTrue(p_file.is_file(), f"Missing Pi prompt template: {prompt}")
                p_text = p_file.read_text(encoding="utf-8")
                self.assertIn("$ARGUMENTS", p_text)
                self.assertIn(".pi/", p_text)

            # 3. Pi agent frontmatter: portable permissions stripped, Pi-native tools emitted
            tote_pi = (pi_dir / "agents/tote.md").read_text(encoding="utf-8")
            tote_fm = tote_pi.split("---", 2)[1]
            self.assertNotIn("\npermissions:\n", tote_pi)
            self.assertIn("name: tote", tote_fm)
            self.assertIn("tools: read, grep, find, ls, edit, write, bash, subagent", tote_fm)
            self.assertIn("mcp:figma-dev-mode", tote_fm)

            def _tools_line(agent_name: str) -> str:
                fm = (pi_dir / "agents" / f"{agent_name}.md").read_text(encoding="utf-8").split("---", 2)[1]
                for line in fm.splitlines():
                    if line.startswith("tools:"):
                        return line
                self.fail(f"Missing tools: line in Pi agent {agent_name}")

            # Read-only / leaf auditors: no edit, write, or subagent
            rev_tools = _tools_line("tote-reviewer")
            self.assertEqual(rev_tools, "tools: read, grep, find, ls, bash, mcp:figma-dev-mode")

            scout_fm = (pi_dir / "agents/context-scout.md").read_text(encoding="utf-8").split("---", 2)[1]
            self.assertIn("model: local/pi-fast", scout_fm)
            self.assertEqual(_tools_line("context-scout"), "tools: read, grep, find, ls, bash")

            # Leaf Target 2 has no subagent; no-bash planners omit bash
            t2_tools = _tools_line("tote-target-2")
            self.assertEqual(t2_tools, "tools: read, grep, find, ls, edit, write, bash, mcp:figma-dev-mode")
            dreamer_tools = _tools_line("disney-dreamer")
            self.assertEqual(dreamer_tools, "tools: read, grep, find, ls, edit, write, mcp:figma-dev-mode")

            # 4. --global respects PI_CODING_AGENT_DIR
            custom_global_pi = proj / "custom-pi-home"
            env = dict(os.environ)
            env["PI_CODING_AGENT_DIR"] = str(custom_global_pi)
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--pi", "--global"],
                check=True,
                env=env,
                stdout=subprocess.DEVNULL,
            )
            self.assertTrue((custom_global_pi / "prompts/tote.md").is_file())
            self.assertTrue((custom_global_pi / "agents/tote.md").is_file())

            # 5. --all installs OpenCode, Claude Code, and Pi in a project directory
            all_proj = proj / "all-targets"
            all_proj.mkdir()
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--all"],
                cwd=all_proj,
                check=True,
                stdout=subprocess.DEVNULL,
            )
            self.assertTrue((all_proj / ".opencode/agents/tote.md").is_file())
            self.assertTrue((all_proj / ".claude/commands/tote.md").is_file())
            self.assertTrue((all_proj / ".pi/prompts/tote.md").is_file())

            # 6. update.py auto-detects .pi/ and preserves sticky model/MCP config
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "update.py"), "--no-migrate"],
                cwd=proj,
                check=True,
                stdout=subprocess.DEVNULL,
            )
            self.assertIn("model: local/pi-fast", (pi_dir / "agents/context-scout.md").read_text(encoding="utf-8"))
            self.assertIn("mcp:figma-dev-mode", (pi_dir / "agents/tote.md").read_text(encoding="utf-8"))

            # 7. evals/run_eval.py supports --install pi and Pi JSONL token parsing
            eval_ws = proj / "eval-pi-ws"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "evals/run_eval.py"),
                    "--prepare",
                    "01-ui-tag-delete",
                    "--install",
                    "pi",
                    "--agent",
                    "tote",
                    "--out",
                    str(eval_ws),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            self.assertTrue((eval_ws / ".pi/prompts/tote.md").is_file())
            sys.path.insert(0, str(REPO_ROOT / "evals"))
            try:
                import run_eval  # type: ignore[import-not-found]

                pi_jsonl = (
                    '{"type":"session","id":"s1"}\n'
                    '{"type":"message_update","usage":{"input":120,"output":30,"totalTokens":150}}\n'
                    '{"type":"message_end","message":{"usage":{"input":50,"output":25}}}\n'
                )
                self.assertEqual(run_eval._extract_tokens_from_output(pi_jsonl), 225)
            finally:
                sys.path.pop(0)

    def test_update_legacy_cleanup_sticky_models_and_clear(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            oc_dir = pathlib.Path(tmp) / ".opencode"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "install.py"),
                    "--opencode",
                    "--model-fast",
                    "local/fast",
                    str(oc_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            # Simulate leftover files from pre-v1.8 installs
            (oc_dir / "agents/external-scout.md").write_text("legacy")
            (oc_dir / "agents/tote-exit-auditor.md").write_text("legacy")
            (oc_dir / "agents/score-symptoms.md").write_text("legacy")
            (oc_dir / "agents/build-agent.md").write_text("legacy")
            (oc_dir / "agents/test-engineer.md").write_text("legacy")
            (oc_dir / "agents/code-reviewer.md").write_text("legacy")
            (oc_dir / "skills/nlp-openspec-propose").mkdir(parents=True)
            (oc_dir / "skills/nlp-openspec-propose/SKILL.md").write_text("legacy")

            # Simulate active legacy workspace at nlp-spec/demo-migrate/tote-spec/task.md
            # to verify migration into nlp-spec/changes/demo-migrate/task.md
            proj_root = pathlib.Path(tmp)
            legacy_task = proj_root / "nlp-spec/demo-migrate/tote-spec/task.md"
            legacy_task.parent.mkdir(parents=True)
            legacy_task.write_text("# Migrated task\n", encoding="utf-8")

            subprocess.run(
                [sys.executable, str(REPO_ROOT / "update.py"), "--project-root", str(proj_root), str(oc_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            self.assertFalse(legacy_task.exists())
            self.assertFalse((proj_root / "nlp-spec/demo-migrate").exists())
            self.assertTrue((proj_root / "nlp-spec/changes/demo-migrate/task.md").is_file())
            self.assertFalse((oc_dir / "agents/external-scout.md").exists())
            self.assertFalse((oc_dir / "agents/tote-exit-auditor.md").exists())
            self.assertFalse((oc_dir / "agents/score-symptoms.md").exists())
            self.assertFalse((oc_dir / "agents/build-agent.md").exists())
            self.assertFalse((oc_dir / "agents/test-engineer.md").exists())
            self.assertFalse((oc_dir / "agents/code-reviewer.md").exists())
            self.assertFalse((oc_dir / "skills/nlp-openspec-propose").exists())
            # Sticky model binding preserved
            self.assertIn("model: local/fast", (oc_dir / "agents/context-scout.md").read_text())

            # --clear-models reverts to runtime default
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "update.py"),
                    "--no-migrate",
                    "--clear-models",
                    str(oc_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            self.assertNotIn("\nmodel:", (oc_dir / "agents/context-scout.md").read_text())

    def test_agnostic_mcp_prefixes_and_shell_allow_from_tooling_cli_and_update(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = pathlib.Path(tmp)
            tooling_file = proj / "nlp-spec/context/standards/tooling.md"
            tooling_file.parent.mkdir(parents=True)
            tooling_file.write_text(
                "---\n"
                "project: custom-stack\n"
                "mcp_design_tools: talk-to-figma, custom_figma_*\n"
                "mcp_browser_tools: stagehand\n"
                "extra_shell_allow: bazel test*, ./scripts/check.sh\n"
                "spec_validate_cmd: openspec validate <change> --strict\n"
                "---\n",
                encoding="utf-8",
            )

            # 1. OpenCode v2 auto-reads tooling.md + merges CLI flags, keeping mutating denies highest priority
            oc_dir = proj / ".opencode"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "install.py"),
                    "--opencode",
                    "--mcp-design",
                    "penpot-pro",
                    "--allow-shell",
                    "pants test",
                    str(oc_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            t2_oc = (oc_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            rev_oc = (oc_dir / "agents/tote-reviewer.md").read_text(encoding="utf-8")
            for text in (t2_oc, rev_oc):
                self.assertIn('  "talk-to-figma_*": allow\n', text)
                self.assertIn('  "custom_figma_*": allow\n', text)
                self.assertIn('  "penpot-pro_*": allow\n', text)
                self.assertIn('  "stagehand_*": allow\n', text)
                idx_star = text.index('    "*": ask')
                idx_commit = text.index('    "git commit*": deny')
                for pat in ("bazel test*", "./scripts/check.sh*", "openspec validate*", "pants test*"):
                    idx_pat = text.index(f'    "{pat}": allow')
                    self.assertLess(idx_star, idx_pat)
                    self.assertLess(idx_pat, idx_commit)

            # 2. Claude Code normalizes bare & OpenCode MCP prefixes cleanly to mcp__<server>__*
            cl_dir = proj / ".claude"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "install.py"),
                    "--claude",
                    "--tooling",
                    str(tooling_file),
                    str(cl_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            t2_cl = (cl_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            self.assertIn("mcp__talk-to-figma__*", t2_cl)
            self.assertIn("mcp__custom_figma__*", t2_cl)
            self.assertIn("mcp__stagehand__*", t2_cl)

            # 3. Sticky persistence across update.py and reset with --clear-tooling
            tooling_file.unlink()
            subprocess.run(
                [sys.executable, str(REPO_ROOT / "update.py"), "--no-migrate", str(oc_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            t2_sticky = (oc_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            self.assertIn('  "penpot-pro_*": allow\n', t2_sticky)
            self.assertIn('    "pants test*": allow\n', t2_sticky)

            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "update.py"),
                    "--no-migrate",
                    "--clear-tooling",
                    str(oc_dir),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            t2_cleared = (oc_dir / "agents/tote-target-2.md").read_text(encoding="utf-8")
            self.assertNotIn("penpot-pro_*", t2_cleared)
            self.assertNotIn("pants test*", t2_cleared)

            # 4. Unsafe wildcard or mutating --allow-shell / --mcp-design flags are rejected
            for bad_args in (
                ["--allow-shell", "*"],
                ["--allow-shell", "rm -rf *"],
                ["--allow-shell", "git push origin"],
                ["--mcp-design", "*figma*"],
            ):
                bad = subprocess.run(
                    [sys.executable, str(REPO_ROOT / "install.py"), "--opencode", *bad_args, str(proj / ".bad")],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(bad.returncode, 0, f"Expected failure for {bad_args}")


class HelperScriptTests(unittest.TestCase):
    def test_nlp_sync_and_ste_lint_selftests(self) -> None:
        for script in (
            REPO_ROOT / "skills/add-context/scripts/spec-index.py",
            REPO_ROOT / "skills/tote-finalize/scripts/nlp-sync.py",
            REPO_ROOT / "skills/tote-spec/scripts/figma-prune.py",
            REPO_ROOT / "skills/asd-ste100/scripts/ste-lint.py",
            REPO_ROOT / "evals/run_eval.py",
        ):
            res = subprocess.run(
                [sys.executable, "-I", str(script), "--selftest"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("selftest OK", res.stdout)

    def test_nlp_sync_validate_specs_catches_defects_and_passes_single_contract(self) -> None:
        script = REPO_ROOT / "skills/tote-finalize/scripts/nlp-sync.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            task_id = "cancel-flow"
            task_dir = root / "nlp-spec" / "changes" / task_id
            (task_dir / "specs" / "modals").mkdir(parents=True)
            (root / "nlp-spec" / "specs" / "modals").mkdir(parents=True)
            (root / "nlp-spec" / "context" / "standards").mkdir(parents=True)
            (root / "openspec" / "specs" / "modals").mkdir(parents=True)

            # Configure tooling.md with canonical_specs_root + spec_validate_cmd
            (root / "nlp-spec" / "context" / "standards" / "tooling.md").write_text(
                "---\n"
                "canonical_specs_root: ./nlp-spec/specs\n"
                "spec_validate_cmd: openspec validate cancel-flow --strict\n"
                "---\n",
                encoding="utf-8",
            )
            # Alternate spec root exists outside canonical_specs_root
            (root / "openspec" / "specs" / "modals" / "spec.md").write_text(
                "# Modals\n\n### Requirement: No Cancellation\nThe system SHALL NOT allow cancellation.\n",
                encoding="utf-8",
            )
            # Canonical spec has only one existing requirement
            (root / "nlp-spec" / "specs" / "modals" / "spec.md").write_text(
                "# Modals\n\n## Requirements\n\n### Requirement: Save Action\nThe system SHALL save.\n",
                encoding="utf-8",
            )

            # 1. Invalid delta: wrong MODIFIED label, missing scenario, OR in GIVEN, task.md drift, spec cleanup in §5
            (task_dir / "specs" / "modals" / "spec.md").write_text(
                "## MODIFIED Requirements\n\n"
                "### Requirement: Nonexistent Footer Action\n"
                "The system SHALL render the action.\n\n"
                "#### Scenario: Compound precondition\n"
                "- **GIVEN** edit mode OR create mode\n"
                "- **WHEN** user opens modal\n"
                "- **THEN** footer renders\n\n"
                "## ADDED Requirements\n\n"
                "### Requirement: Missing Scenario Requirement\n"
                "The system SHALL never omit scenarios.\n",
                encoding="utf-8",
            )
            (task_dir / "task.md").write_text(
                "# Task\n\n"
                "## 3. Capabilities & Behavioral Delta Specs\n\n"
                "## ADDED Requirements\n\n"
                "### Requirement: Paraphrased Divergent Title\n"
                "The system SHALL diverge.\n\n"
                "## 5. Implementation Checklist\n\n"
                "- [ ] 1.1 Clean up delta specs before shipping — **Verify**: `pytest`\n",
                encoding="utf-8",
            )
            bad = subprocess.run(
                [sys.executable, "-I", str(script), "--validate-specs", "--task", task_id, "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad.returncode, 1)
            payload = json.loads(bad.stdout)
            codes = {e["code"] for e in payload["errors"]}
            self.assertIn("INVALID_DELTA_TARGET", codes)
            self.assertIn("MISSING_SCENARIO", codes)
            self.assertIn("OR_IN_GIVEN", codes)
            self.assertIn("TASK_SPEC_DRIFT", codes)
            self.assertIn("SPEC_CLEANUP_IN_IMPLEMENTATION", codes)
            self.assertEqual(payload["spec_validate_cmd"], "openspec validate cancel-flow --strict")
            self.assertIn("openspec/specs", payload["alternate_spec_roots"])

            # 1b. Inner disney-spec/draft-tasks.md drift & spec-cleanup are also validated pre-Exit
            (task_dir / "disney-spec").mkdir(parents=True)
            (task_dir / "disney-spec" / "draft-tasks.md").write_text(
                "# Draft Tasks\n\n"
                "## 3. Capabilities & Behavioral Delta Specs\n\n"
                "## ADDED Requirements\n\n"
                "### Requirement: Inner Draft Divergent Title\n"
                "The system SHALL diverge in inner draft.\n\n"
                "## 5. Implementation Checklist\n\n"
                "- [ ] 1.1 Reconcile spec files later — **Verify**: `npm test`\n",
                encoding="utf-8",
            )
            bad_draft = subprocess.run(
                [sys.executable, "-I", str(script), "--validate-specs", "--task", task_id, "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad_draft.returncode, 1)
            draft_files = {e["file"] for e in json.loads(bad_draft.stdout)["errors"]}
            self.assertIn(f"nlp-spec/changes/{task_id}/disney-spec/draft-tasks.md", draft_files)

            # 2. Fixed delta: valid labels, complete atomic scenarios, single-contract link in draft-tasks.md & task.md §3
            (task_dir / "disney-spec" / "draft-tasks.md").write_text(
                "# Draft Tasks\n\n"
                "## 3. Capabilities & Behavioral Delta Specs (Single Source of Truth)\n\n"
                "| Capability | Delta Spec File | Summary |\n"
                "| :--- | :--- | :--- |\n"
                "| `modals` | [`../specs/modals/spec.md`](../specs/modals/spec.md) | MODIFIED Save Action, ADDED Footer Action |\n\n"
                "## 5. Implementation Checklist\n\n"
                "- [ ] 1.1 Add failing modal footer unit test — **Verify**: `npm test`\n",
                encoding="utf-8",
            )
            (task_dir / "specs" / "modals" / "spec.md").write_text(
                "## MODIFIED Requirements\n\n"
                "### Requirement: Save Action\n"
                "The system SHALL save without disturbing sibling controls.\n\n"
                "#### Scenario: Save succeeds\n"
                "- **GIVEN** edit mode is active\n"
                "- **WHEN** user clicks Save\n"
                "- **THEN** changes persist\n\n"
                "## ADDED Requirements\n\n"
                "### Requirement: Footer Action\n"
                "The system SHALL render the footer action in edit mode.\n\n"
                "#### Scenario: Edit mode footer\n"
                "- **GIVEN** edit mode is active\n"
                "- **WHEN** modal opens\n"
                "- **THEN** footer action is visible\n",
                encoding="utf-8",
            )
            (task_dir / "task.md").write_text(
                "# Task\n\n"
                "## 3. Capabilities & Behavioral Delta Specs (Single Source of Truth)\n\n"
                "| Capability | Delta Spec File | Summary |\n"
                "| :--- | :--- | :--- |\n"
                "| `modals` | [`./specs/modals/spec.md`](./specs/modals/spec.md) | MODIFIED Save Action, ADDED Footer Action |\n\n"
                "## 5. Implementation Checklist\n\n"
                "- [ ] 1.1 Add failing modal footer unit test — **Verify**: `npm test`\n",
                encoding="utf-8",
            )
            good = subprocess.run(
                [sys.executable, "-I", str(script), "--validate-specs", "--task", task_id, "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(good.returncode, 0, f"Expected valid specs, got: {good.stdout}\n{good.stderr}")
            good_payload = json.loads(good.stdout)
            self.assertTrue(good_payload["valid"])
            self.assertEqual(good_payload["errors"], [])

            # 3. Deterministic budget enforcement (--check-budgets & --strict-budgets)
            (task_dir / "tote-spec").mkdir(parents=True, exist_ok=True)
            (task_dir / "tote-spec" / "target-1.md").write_text("line\n" * 65, encoding="utf-8")
            (task_dir / "tote-spec" / "target-2.md").write_text("line\n" * 85, encoding="utf-8")
            (task_dir / "tote-spec" / "dialogue.md").write_text(
                "# Dialogue\n\n### [TOTE Round 1] Target 1 -> Operation\n" + ("- bullet\n" * 9),
                encoding="utf-8",
            )
            bad_bud = subprocess.run(
                [sys.executable, "-I", str(script), "--check-budgets", "--task", task_id, "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad_bud.returncode, 1)
            bud_codes = {v["code"] for v in json.loads(bad_bud.stdout)["violations"]}
            self.assertEqual(
                bud_codes,
                {"TARGET_1_LINE_BUDGET", "TARGET_2_LINE_BUDGET", "DIALOGUE_HANDOFF_BULLET_BUDGET"},
            )
            strict_val = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(script),
                    "--validate-specs",
                    "--strict-budgets",
                    "--task",
                    task_id,
                    "--root",
                    str(root),
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(strict_val.returncode, 1)

    def test_nlp_sync_check_contract_freeze_blocks_apply_contract_mutations(self) -> None:
        script = REPO_ROOT / "skills/tote-finalize/scripts/nlp-sync.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            git_env = {
                "GIT_AUTHOR_NAME": "Test",
                "GIT_AUTHOR_EMAIL": "test@example.com",
                "GIT_COMMITTER_NAME": "Test",
                "GIT_COMMITTER_EMAIL": "test@example.com",
                "PATH": os.environ.get("PATH", ""),
            }
            subprocess.run(["git", "init", "-q"], cwd=root, check=True, env=git_env)
            (root / "src").mkdir(parents=True)
            (root / "src/app.py").write_text("x = 1\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/specs/orders").mkdir(parents=True)
            (root / "nlp-spec/changes/demo/specs/orders/spec.md").write_text("## ADDED Requirements\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/design.md").write_text("# Design\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/adrs/orders").mkdir(parents=True)
            (root / "nlp-spec/changes/demo/adrs/orders/001.md").write_text("# ADR\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/task.md").write_text("- [ ] 1.1 Implement\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True, env=git_env)
            subprocess.run(["git", "commit", "-q", "-m", "chore: initial plan"], cwd=root, check=True, env=git_env)
            base_sha = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True, env=git_env
            ).stdout.strip()

            # 1. Editing source code + ticking task.md checkbox MUST PASS
            (root / "src/app.py").write_text("x = 2\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/task.md").write_text("- [x] 1.1 Implement\n", encoding="utf-8")
            ok_proc = subprocess.run(
                [sys.executable, "-I", str(script), "--check-contract-freeze", "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stdout + ok_proc.stderr)
            self.assertTrue(json.loads(ok_proc.stdout)["valid"])

            # 2. Modifying specs/, design.md, and adrs/ during apply MUST FAIL
            (root / "nlp-spec/changes/demo/specs/orders/spec.md").write_text("## ADDED Requirements\nchanged\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/design.md").write_text("# Design changed\n", encoding="utf-8")
            (root / "nlp-spec/changes/demo/adrs/orders/001.md").write_text("# ADR changed\n", encoding="utf-8")
            bad_proc = subprocess.run(
                [sys.executable, "-I", str(script), "--check-contract-freeze", "--root", str(root), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad_proc.returncode, 1)
            payload = json.loads(bad_proc.stdout)
            self.assertFalse(payload["valid"])
            bad_files = {v["file"] for v in payload["violations"]}
            self.assertEqual(
                bad_files,
                {
                    "nlp-spec/changes/demo/specs/orders/spec.md",
                    "nlp-spec/changes/demo/design.md",
                    "nlp-spec/changes/demo/adrs/orders/001.md",
                },
            )

            # 3. Even if committed during apply, --base-ref catches the contract mutation
            subprocess.run(["git", "add", "."], cwd=root, check=True, env=git_env)
            subprocess.run(["git", "commit", "-q", "-m", "feat: sneaked spec edit"], cwd=root, check=True, env=git_env)
            base_proc = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(script),
                    "--check-contract-freeze",
                    "--base-ref",
                    base_sha,
                    "--root",
                    str(root),
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(base_proc.returncode, 1)
            self.assertEqual(len(json.loads(base_proc.stdout)["violations"]), 3)

    def test_spec_index_searches_local_knowledge_vault(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = pathlib.Path(tmp) / "vault"
            task_vault = vault / "fix-oauth-refresh"
            task_vault.mkdir(parents=True)
            (task_vault / "modeling-excellence.md").write_text(
                "# NLP Modeling Excellence\n\n"
                "## Winning T.O.T.E. Micro-Strategy\n"
                "Serialize concurrent OAuth refresh token retries with a singleflight mutex.\n",
                encoding="utf-8",
            )
            (task_vault / "outside-review.md").write_text(
                "# Outside Review Calibration\n\n"
                "## Calibration Rules\n"
                "Always verify expired refresh token race conditions under concurrent requests.\n",
                encoding="utf-8",
            )
            script = REPO_ROOT / "skills/add-context/scripts/spec-index.py"
            res = subprocess.run(
                [sys.executable, "-I", str(script), "--root", str(vault), "--top", "3", "oauth refresh token"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("modeling-excellence.md", res.stdout)
            self.assertIn("outside-review.md", res.stdout)

            # Verify camelCase splitting, stemming (canceling/cancellation), and synonyms (login -> oauth)
            cancel_vault = vault / "cancel-modal-flow"
            cancel_vault.mkdir(parents=True)
            (cancel_vault / "modeling-excellence.md").write_text(
                "# Dialog Cancellation\n\n## Deep Structure\nGuard authToken during cancelling requests.\n",
                encoding="utf-8",
            )
            res_camel = subprocess.run(
                [sys.executable, "-I", str(script), "--root", str(vault), "--top", "3", "auth token"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("cancel-modal-flow/modeling-excellence.md", res_camel.stdout)
            res_stem = subprocess.run(
                [sys.executable, "-I", str(script), "--root", str(vault), "--top", "3", "cancel"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("cancel-modal-flow/modeling-excellence.md", res_stem.stdout)
            res_syn = subprocess.run(
                [sys.executable, "-I", str(script), "--root", str(vault), "--top", "3", "login session"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("fix-oauth-refresh/modeling-excellence.md", res_syn.stdout)


if __name__ == "__main__":
    unittest.main()
