#!/usr/bin/env python3
"""Cross-platform installer for NLP-agent (Windows, macOS, Linux).

Supports:
  - OpenCode v1 (--target opencode-v1)
  - OpenCode v2 (--target opencode-v2 or --target opencode)
  - Claude Code (--target claude)
  - Pi (https://pi.dev/, --target pi)
  - All targets (--target all)
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import stat
import sys

FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)

CAPACITY_TIERS: tuple[str, ...] = (
    "fast-discovery",
    "balanced-execution",
    "deep-reasoning",
)

CAPACITY_ENV_VARS: dict[str, str] = {
    "fast-discovery": "NLP_AGENT_MODEL_FAST",
    "balanced-execution": "NLP_AGENT_MODEL_BALANCED",
    "deep-reasoning": "NLP_AGENT_MODEL_DEEP",
}

CLAUDE_TOOLS_BY_AGENT: dict[str, str] = {
    "tote": "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch, Task",
    "tote-heavy": "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch, Task",
    "tote-reviewer": "Read, Grep, Glob, Bash, WebFetch",
    "tote-subagent": "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch, Task",
    "context-scout": "Read, Grep, Glob, Bash, WebFetch, WebSearch",
    "deep-systems-thinking": "Read, Grep, Glob, Edit, Write, Bash",
    "deep-meta-mirror": "Read, Grep, Glob, Edit, Write",
    "tote-target-1": "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch",
    "tote-simple-operation": "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch",
    "tote-target-2": "Read, Grep, Glob, Edit, Write, Bash, WebFetch",
    "disney-dreamer": "Read, Grep, Glob, Edit, Write, WebFetch",
    "disney-realist": "Read, Grep, Glob, Edit, Write, Bash, WebFetch",
    "disney-critic": "Read, Grep, Glob, Edit, Write, Bash",
    "score-diagnose": "Read, Grep, Glob, Edit, Write, Bash, WebFetch",
    "score-remedy": "Read, Grep, Glob, Edit, Write",
    "coder-agent": "Read, Grep, Glob, Edit, Write, Bash, WebFetch",
    "report-agent": "Read, Grep, Glob, Edit, Write, Bash",
    "modeling-agent": "Read, Grep, Glob, Edit, Write, Bash",
}

PI_TOOLS_BY_AGENT: dict[str, str] = {
    "tote": "read, grep, find, ls, edit, write, bash, subagent",
    "tote-heavy": "read, grep, find, ls, edit, write, bash, subagent",
    "tote-reviewer": "read, grep, find, ls, bash",
    "tote-subagent": "read, grep, find, ls, edit, write, bash, subagent",
    "context-scout": "read, grep, find, ls, bash",
    "deep-systems-thinking": "read, grep, find, ls, edit, write, bash",
    "deep-meta-mirror": "read, grep, find, ls, edit, write",
    "tote-target-1": "read, grep, find, ls, edit, write, bash",
    "tote-simple-operation": "read, grep, find, ls, edit, write, bash",
    "tote-target-2": "read, grep, find, ls, edit, write, bash",
    "disney-dreamer": "read, grep, find, ls, edit, write",
    "disney-realist": "read, grep, find, ls, edit, write, bash",
    "disney-critic": "read, grep, find, ls, edit, write, bash",
    "score-diagnose": "read, grep, find, ls, edit, write, bash",
    "score-remedy": "read, grep, find, ls, edit, write",
    "coder-agent": "read, grep, find, ls, edit, write, bash",
    "report-agent": "read, grep, find, ls, edit, write, bash",
    "modeling-agent": "read, grep, find, ls, edit, write, bash",
}

AGENT_CAPABILITY_SLOTS: dict[str, tuple[str, ...]] = {
    "tote": ("browser", "design", "docs", "vcs"),
    "tote-heavy": ("browser", "design", "docs", "vcs"),
    "tote-reviewer": ("browser", "design", "vcs"),
    "tote-subagent": ("browser", "design", "docs", "vcs"),
    "context-scout": ("docs",),
    "tote-target-1": ("design",),
    "tote-simple-operation": ("browser", "design"),
    "tote-target-2": ("browser", "design"),
    "disney-dreamer": ("design",),
    "disney-realist": ("design",),
    "score-diagnose": ("browser", "design"),
    "coder-agent": ("browser", "design"),
    "modeling-agent": ("vcs",),
}

MCP_SLOTS: tuple[str, ...] = ("browser", "design", "docs", "vcs")

MCP_ENV_VARS: dict[str, str] = {
    "browser": "NLP_AGENT_MCP_BROWSER",
    "design": "NLP_AGENT_MCP_DESIGN",
    "docs": "NLP_AGENT_MCP_DOCS",
    "vcs": "NLP_AGENT_MCP_VCS",
}

SHELL_ALLOW_ENV_VAR = "NLP_AGENT_ALLOW_SHELL"

AUDITOR_SHELL_AGENTS: frozenset[str] = frozenset({"tote-target-2", "tote-reviewer"})

FORBIDDEN_SHELL_ALLOW_PREFIXES: tuple[str, ...] = (
    "git add",
    "git commit",
    "git push",
    "git reset",
    "git checkout",
    "git clean",
    "rm ",
    "mv ",
    "sed -i",
)

DEFAULT_MCP_TOOLS_BY_SLOT: dict[str, tuple[str, ...]] = {
    "browser": (
        "mcp__opencode-browse__*",
        "mcp__browse__*",
        "mcp__playwright__*",
        "mcp__chrome-devtools__*",
    ),
    "design": (
        "mcp__figma__*",
        "mcp__figma-dev-mode__*",
        "mcp__figma-mcp__*",
        "mcp__framelink__*",
        "mcp__penpot__*",
        "mcp__storybook__*",
    ),
    "docs": ("mcp__context7__*",),
    "vcs": ("mcp__github__*",),
}

OPENCODE_MCP_TOOLS_BY_SLOT: dict[str, tuple[str, ...]] = {
    "browser": (
        "opencode-browse_*",
        "opencode_browse_*",
        "browse_*",
        "playwright_*",
        "chrome-devtools_*",
    ),
    "design": (
        "figma_*",
        "figma-dev-mode_*",
        "figma-mcp_*",
        "framelink_*",
        "mcp_figma_*",
        "penpot_*",
        "storybook_*",
    ),
    "docs": ("context7_*",),
    "vcs": ("github_*",),
}

OPENCODE_V1_TOOLS_BY_AGENT: dict[str, dict[str, bool]] = {
    "context-scout": {"write": False, "edit": False, "bash": True},
    "deep-systems-thinking": {"write": True, "edit": True, "bash": True},
    "deep-meta-mirror": {"write": True, "edit": True, "bash": False},
    "modeling-agent": {"write": True, "edit": True, "bash": True},
    "tote-reviewer": {"write": False, "edit": False, "bash": True},
    "tote-target-1": {"write": True, "edit": True, "bash": True},
    "tote-simple-operation": {"write": True, "edit": True, "bash": True},
    "tote-target-2": {"write": True, "edit": True, "bash": True},
    "disney-dreamer": {"write": True, "edit": True, "bash": False},
    "disney-realist": {"write": True, "edit": True, "bash": True},
    "disney-critic": {"write": True, "edit": True, "bash": True},
    "score-diagnose": {"write": True, "edit": True, "bash": True},
    "score-remedy": {"write": True, "edit": True, "bash": False},
}

OPENCODE_V2_ACTION_MAP: dict[str, str] = {
    "shell": "bash",
    "edit": "edit",
    "subagent": "task",
}


def normalize_target_name(raw: str) -> str:
    val = raw.strip().lower()
    if val in ("opencode", "opencode-v2", "v2"):
        return "opencode-v2"
    if val in ("opencode-v1", "v1"):
        return "opencode-v1"
    if val in ("claude", "claude-code", "claudecode"):
        return "claude"
    if val in ("pi", "pi-dev", "pi.dev", "pi-coding-agent"):
        return "pi"
    if val in ("all", "both"):
        return "all"
    raise ValueError(f"Unsupported target: {raw}")


def infer_target_from_dir(target_dir: pathlib.Path) -> str:
    reg_file = target_dir / "registry.json"
    if reg_file.is_file():
        try:
            data = json.loads(reg_file.read_text(encoding="utf-8"))
            installed_target = data.get("installedTarget")
            if isinstance(installed_target, str) and installed_target in (
                "opencode-v1",
                "opencode-v2",
                "claude",
                "pi",
            ):
                return installed_target
        except Exception:
            pass
    name = target_dir.name.lower()
    if name in (".claude", "claude"):
        return "claude"
    if name in (".pi", "pi") or (name == "agent" and target_dir.parent.name.lower() == ".pi"):
        return "pi"
    if (target_dir / "agent").is_dir() and not (target_dir / "agents").is_dir():
        return "opencode-v1"
    return "opencode-v2"


def resolve_default_target_dir(target: str, global_mode: bool, cwd: pathlib.Path) -> pathlib.Path:
    home = pathlib.Path.home()
    if target == "claude":
        return (home / ".claude") if global_mode else (cwd / ".claude")
    if target == "pi":
        if global_mode:
            pi_dir = os.environ.get("PI_CODING_AGENT_DIR", "").strip()
            if pi_dir:
                return pathlib.Path(pi_dir).expanduser()
            return home / ".pi" / "agent"
        return cwd / ".pi"
    if global_mode:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        if xdg:
            return pathlib.Path(xdg) / "opencode"
        return home / ".config" / "opencode"
    return cwd / ".opencode"


def _split_list_value(raw: str) -> list[str]:
    """Parse comma-separated or inline YAML list values into clean non-placeholder tokens."""
    text = raw.strip()
    if not text:
        return []
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    out: list[str] = []
    for part in text.split(","):
        token = part.strip().strip("\"'`").strip()
        if not token:
            continue
        if token.lower() in ("none", "null", "false", "n/a"):
            continue
        if token.startswith("<") and token.endswith(">"):
            continue
        if token not in out:
            out.append(token)
    return out


def normalize_mcp_pattern(raw: str, target: str) -> str | None:
    """Normalize a bare MCP server name or glob pattern for the target runtime."""
    token = raw.strip().strip("\"'`").strip()
    if not token or token.lower() in ("none", "null", "n/a"):
        return None
    if token.startswith("<") and token.endswith(">"):
        return None
    if token.startswith("*"):
        raise ValueError(f"Unsafe leading-wildcard MCP pattern rejected: {token!r}")

    if target == "claude":
        if token.startswith("mcp__"):
            return token if "*" in token else f"{token.rstrip('_')}__*"
        if "*" in token:
            if token.endswith("_*") and "__" not in token:
                base = token[:-2].rstrip("_")
                return f"mcp__{base}__*" if base else token
            return token
        return f"mcp__{token.rstrip('_')}__*"

    if target == "pi":
        if token.startswith("mcp__") and token.endswith("__*"):
            server = token[len("mcp__") : -len("__*")].strip("_")
            return f"mcp:{server}" if server else token
        if token.endswith("_*") and ":" not in token:
            base = token[:-2].rstrip("_")
            return f"mcp:{base}" if base else token
        return token

    # OpenCode v1 / v2
    if token.startswith("mcp__") and token.endswith("__*"):
        server = token[len("mcp__") : -len("__*")].strip("_")
        return f"{server}_*" if server else token
    if "*" in token:
        return token
    return f"{token.rstrip('_')}_*"


def normalize_shell_pattern(raw: str, strict: bool = True) -> str | None:
    """Validate and normalize a read-only/test shell allowlist glob for auditor agents."""
    token = raw.strip().strip("\"'`").strip()
    if not token or token.lower() in ("none", "null", "n/a"):
        return None
    if token.startswith("<") and token.endswith(">"):
        return None
    if token.startswith("*") or token in ("*", "**"):
        if strict:
            raise ValueError(f"Unsafe catch-all or leading-wildcard shell pattern rejected: {token!r}")
        return None
    lower = token.lower()
    for forbidden in FORBIDDEN_SHELL_ALLOW_PREFIXES:
        if lower.startswith(forbidden):
            if strict:
                raise ValueError(f"Mutating shell pattern cannot be allowlisted for auditors: {token!r}")
            return None
    if not token.endswith("*"):
        token = f"{token}*"
    return token


def _extract_spec_validate_prefix(cmd: str) -> str | None:
    """Extract a safe command prefix glob from tooling.md `spec_validate_cmd`."""
    cleaned = cmd.strip().strip("\"'`").strip()
    if not cleaned or cleaned.lower() in ("none", "null", "n/a"):
        return None
    if cleaned.startswith("<") and cleaned.endswith(">"):
        return None
    parts: list[str] = []
    for tok in cleaned.split():
        if "<" in tok or ">" in tok or tok.startswith("-"):
            break
        parts.append(tok)
        if len(parts) >= 2:
            break
    if not parts:
        return None
    return normalize_shell_pattern(" ".join(parts), strict=False)


def parse_tooling_markdown(tooling_path: pathlib.Path) -> tuple[dict[str, list[str]], list[str]]:
    """Read optional MCP slot tool prefixes and extra shell allow rules from tooling.md frontmatter."""
    if not tooling_path.is_file():
        return {}, []
    raw = tooling_path.read_text(encoding="utf-8", errors="replace")
    match = FRONTMATTER_RE.match(raw)
    if not match:
        return {}, []

    fm_lines = match.group(1).splitlines()
    parsed: dict[str, list[str]] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            i += 1
            continue
        key, raw_val = stripped.split(":", 1)
        key = key.strip().lower().replace("-", "_")
        val = raw_val.strip()
        if " #" in val and not (val.startswith('"') and val.endswith('"')):
            val = val.split(" #", 1)[0].strip()
        if val:
            parsed[key] = _split_list_value(val)
            i += 1
            continue
        items: list[str] = []
        i += 1
        while i < len(fm_lines) and (fm_lines[i].startswith("  ") or not fm_lines[i].strip()):
            sub = fm_lines[i].strip()
            if sub.startswith("- "):
                items.extend(_split_list_value(sub[2:]))
            i += 1
        if items:
            parsed[key] = items

    mcp_slots: dict[str, list[str]] = {}
    slot_keys = {
        "mcp_browser_tools": "browser",
        "mcp_design_tools": "design",
        "mcp_docs_tools": "docs",
        "mcp_vcs_tools": "vcs",
    }
    for key, slot in slot_keys.items():
        if parsed.get(key):
            mcp_slots[slot] = list(parsed[key])

    shell_allow: list[str] = []
    for raw_pat in parsed.get("extra_shell_allow", []):
        norm = normalize_shell_pattern(raw_pat, strict=False)
        if norm and norm not in shell_allow:
            shell_allow.append(norm)
    for raw_cmd in parsed.get("spec_validate_cmd", []):
        pref = _extract_spec_validate_prefix(raw_cmd)
        if pref and pref not in shell_allow:
            shell_allow.append(pref)

    return mcp_slots, shell_allow


def read_saved_tooling_config(target_dir: pathlib.Path) -> tuple[dict[str, list[str]], list[str]]:
    """Read sticky mcpSlotTools and extraShellAllow bindings saved in target registry.json."""
    reg_file = target_dir / "registry.json"
    if not reg_file.is_file():
        return {}, []
    try:
        data = json.loads(reg_file.read_text(encoding="utf-8"))
    except Exception:
        return {}, []

    saved_mcp: dict[str, list[str]] = {}
    raw_mcp = data.get("mcpSlotTools")
    if isinstance(raw_mcp, dict):
        for slot in MCP_SLOTS:
            vals = raw_mcp.get(slot)
            if isinstance(vals, list):
                cleaned = [str(v).strip() for v in vals if isinstance(v, str) and v.strip()]
                if cleaned:
                    saved_mcp[slot] = cleaned

    saved_shell: list[str] = []
    raw_shell = data.get("extraShellAllow")
    if isinstance(raw_shell, list):
        for v in raw_shell:
            if isinstance(v, str) and v.strip():
                saved_shell.append(v.strip())

    return saved_mcp, saved_shell


def resolve_tooling_config(
    *,
    mcp_browser: list[str] | None = None,
    mcp_design: list[str] | None = None,
    mcp_docs: list[str] | None = None,
    mcp_vcs: list[str] | None = None,
    mcp_map_path: str | None = None,
    allow_shell: list[str] | None = None,
    tooling_md_path: pathlib.Path | None = None,
    existing_mcp: dict[str, list[str]] | None = None,
    existing_shell: list[str] | None = None,
    clear_tooling: bool = False,
) -> tuple[dict[str, list[str]], list[str]]:
    """Resolve provider-agnostic MCP slot tool prefixes and auditor shell allowlist rules.

    Merge order (additive, preserving defaults while layering project & CLI customizations):
      1. Previously saved mcpSlotTools / extraShellAllow in registry.json (unless clear_tooling)
      2. Project tooling.md frontmatter (mcp_*_tools, extra_shell_allow, spec_validate_cmd)
      3. Environment variables (NLP_AGENT_MCP_*, NLP_AGENT_ALLOW_SHELL)
      4. JSON file passed via --mcp-map
      5. Explicit CLI flags (--mcp-browser/design/docs/vcs, --allow-shell)
    """
    mcp_resolved: dict[str, list[str]] = {}
    shell_resolved: list[str] = []

    def add_mcp(slot: str, values: list[str]) -> None:
        if slot not in MCP_SLOTS:
            return
        bucket = mcp_resolved.setdefault(slot, [])
        for raw_val in values:
            for tok in _split_list_value(raw_val):
                # Validate pattern early (raises ValueError on leading-wildcard '*')
                if normalize_mcp_pattern(tok, "opencode-v2") and tok not in bucket:
                    bucket.append(tok)

    def add_shell(values: list[str], strict: bool = True) -> None:
        for raw_val in values:
            for tok in _split_list_value(raw_val):
                norm = normalize_shell_pattern(tok, strict=strict)
                if norm and norm not in shell_resolved:
                    shell_resolved.append(norm)

    if not clear_tooling:
        if isinstance(existing_mcp, dict):
            for slot, vals in existing_mcp.items():
                add_mcp(slot, list(vals))
        if isinstance(existing_shell, list):
            add_shell(list(existing_shell), strict=False)

    if tooling_md_path and tooling_md_path.is_file():
        md_mcp, md_shell = parse_tooling_markdown(tooling_md_path)
        for slot, vals in md_mcp.items():
            add_mcp(slot, vals)
        add_shell(md_shell, strict=False)

    for slot, env_var in MCP_ENV_VARS.items():
        env_val = os.environ.get(env_var, "").strip()
        if env_val:
            add_mcp(slot, [env_val])

    env_shell = os.environ.get(SHELL_ALLOW_ENV_VAR, "").strip()
    if env_shell:
        add_shell([env_shell], strict=True)

    if mcp_map_path:
        data = json.loads(pathlib.Path(mcp_map_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"--mcp-map must point to a JSON object: {mcp_map_path}")
        for raw_slot, raw_vals in data.items():
            slot = str(raw_slot).strip().lower()
            if slot not in MCP_SLOTS:
                continue
            if isinstance(raw_vals, str):
                add_mcp(slot, [raw_vals])
            elif isinstance(raw_vals, list):
                add_mcp(slot, [str(v) for v in raw_vals if isinstance(v, str)])

    cli_mcp = {
        "browser": mcp_browser or [],
        "design": mcp_design or [],
        "docs": mcp_docs or [],
        "vcs": mcp_vcs or [],
    }
    for slot, vals in cli_mcp.items():
        if vals:
            add_mcp(slot, vals)

    if allow_shell:
        add_shell(allow_shell, strict=True)

    mcp_resolved = {k: v for k, v in mcp_resolved.items() if v}
    return mcp_resolved, shell_resolved


def resolve_claude_tools_for_agent(
    agent_id: str,
    extra_mcp_slots: dict[str, list[str]] | None = None,
) -> str:
    base = CLAUDE_TOOLS_BY_AGENT.get(
        agent_id, "Read, Grep, Glob, Edit, Write, Bash, WebFetch, WebSearch, Task"
    )
    items = [part.strip() for part in base.split(",") if part.strip()]
    for slot in AGENT_CAPABILITY_SLOTS.get(agent_id, ()):
        for mcp_tool in DEFAULT_MCP_TOOLS_BY_SLOT.get(slot, ()):
            if mcp_tool not in items:
                items.append(mcp_tool)
        for custom in (extra_mcp_slots or {}).get(slot, ()):
            norm = normalize_mcp_pattern(custom, "claude")
            if norm and norm not in items:
                items.append(norm)
    return ", ".join(items)


def resolve_pi_tools_for_agent(
    agent_id: str,
    extra_mcp_slots: dict[str, list[str]] | None = None,
) -> str:
    base = PI_TOOLS_BY_AGENT.get(
        agent_id, "read, grep, find, ls, edit, write, bash"
    )
    items = [part.strip() for part in base.split(",") if part.strip()]
    for slot in AGENT_CAPABILITY_SLOTS.get(agent_id, ()):
        for custom in (extra_mcp_slots or {}).get(slot, ()):
            norm = normalize_mcp_pattern(custom, "pi")
            if norm and norm not in items:
                items.append(norm)
    return ", ".join(items)


def resolve_capacity_models(
    model_fast: str | None = None,
    model_balanced: str | None = None,
    model_deep: str | None = None,
    model_map_path: str | None = None,
    existing_models: dict[str, str] | None = None,
    clear_models: bool = False,
) -> dict[str, str]:
    """Resolve provider-agnostic capacity -> model bindings.

    Precedence (highest to lowest):
      1. Explicit CLI flags (--model-fast / --model-balanced / --model-deep)
      2. JSON file passed via --model-map
      3. Environment variables (NLP_AGENT_MODEL_FAST / _BALANCED / _DEEP)
      4. Previously saved capacityModels in target registry.json (unless clear_models)
      5. Unset -> omit `model:` so agents inherit the runtime default model.
    """
    resolved: dict[str, str] = {}
    if not clear_models and isinstance(existing_models, dict):
        for tier in CAPACITY_TIERS:
            val = existing_models.get(tier)
            if isinstance(val, str) and val.strip():
                resolved[tier] = val.strip()

    for tier, env_var in CAPACITY_ENV_VARS.items():
        env_val = os.environ.get(env_var, "").strip()
        if env_val:
            resolved[tier] = env_val

    if model_map_path:
        map_file = pathlib.Path(model_map_path)
        data = json.loads(map_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"--model-map must point to a JSON object: {model_map_path}")
        aliases = {
            "fast": "fast-discovery",
            "fast-discovery": "fast-discovery",
            "balanced": "balanced-execution",
            "balanced-execution": "balanced-execution",
            "deep": "deep-reasoning",
            "deep-reasoning": "deep-reasoning",
        }
        for raw_key, raw_val in data.items():
            tier = aliases.get(str(raw_key).strip().lower())
            if tier and isinstance(raw_val, str) and raw_val.strip():
                resolved[tier] = raw_val.strip()

    cli_overrides = {
        "fast-discovery": model_fast,
        "balanced-execution": model_balanced,
        "deep-reasoning": model_deep,
    }
    for tier, cli_val in cli_overrides.items():
        if isinstance(cli_val, str) and cli_val.strip():
            resolved[tier] = cli_val.strip()

    return resolved


def read_saved_capacity_models(target_dir: pathlib.Path) -> dict[str, str]:
    reg_file = target_dir / "registry.json"
    if not reg_file.is_file():
        return {}
    try:
        data = json.loads(reg_file.read_text(encoding="utf-8"))
        saved = data.get("capacityModels")
        if isinstance(saved, dict):
            return {
                k: v.strip()
                for k, v in saved.items()
                if k in CAPACITY_TIERS and isinstance(v, str) and v.strip()
            }
    except Exception:
        pass
    return {}


def extract_frontmatter_capacity(lines: list[str]) -> str | None:
    for line in lines:
        if line.startswith("capacity:"):
            val = line.split(":", 1)[1].strip().strip("\"'")
            return val or None
    return None


def parse_and_strip_permissions_block(
    lines: list[str],
) -> tuple[list[str], list[dict[str, str]]]:
    """Extract portable `permissions:` list entries and return remaining frontmatter lines."""
    remaining: list[str] = []
    entries: list[dict[str, str]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip() == "permissions:":
            i += 1
            current: dict[str, str] | None = None
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                stripped = lines[i].strip()
                if stripped.startswith("- "):
                    if current:
                        entries.append(current)
                    current = {}
                    kv = stripped[2:].strip()
                    if ":" in kv:
                        k, v = kv.split(":", 1)
                        current[k.strip()] = v.strip().strip("\"'")
                elif current is not None and ":" in stripped:
                    k, v = stripped.split(":", 1)
                    current[k.strip()] = v.strip().strip("\"'")
                i += 1
            if current:
                entries.append(current)
            continue
        remaining.append(line)
        i += 1
    return remaining, entries


def resolve_opencode_mcp_tools_for_agent(
    agent_id: str,
    extra_mcp_slots: dict[str, list[str]] | None = None,
) -> list[str]:
    tools: list[str] = []
    for slot in AGENT_CAPABILITY_SLOTS.get(agent_id, ()):
        for pattern in OPENCODE_MCP_TOOLS_BY_SLOT.get(slot, ()):
            if pattern not in tools:
                tools.append(pattern)
        for custom in (extra_mcp_slots or {}).get(slot, ()):
            norm = normalize_mcp_pattern(custom, "opencode-v2")
            if norm and norm not in tools:
                tools.append(norm)
    return tools


def format_opencode_v2_permission_lines(
    entries: list[dict[str, str]],
    agent_id: str | None = None,
    extra_mcp_slots: dict[str, list[str]] | None = None,
) -> list[str]:
    """Translate first-match `permissions:` rules + MCP slots into OpenCode v2 `permission:` map."""
    grouped: dict[str, list[tuple[str, str]]] = {}
    for item in entries:
        raw_action = item.get("action", "").strip().lower()
        tool_key = OPENCODE_V2_ACTION_MAP.get(raw_action)
        resource = item.get("resource", "*").strip()
        effect = item.get("effect", "").strip().lower()
        if not tool_key or effect not in ("allow", "deny", "ask"):
            continue
        grouped.setdefault(tool_key, []).append((resource, effect))

    mcp_patterns = (
        resolve_opencode_mcp_tools_for_agent(agent_id, extra_mcp_slots=extra_mcp_slots)
        if agent_id
        else []
    )
    if not grouped and not mcp_patterns:
        return []

    out = ["permission:"]
    for tool_key, rules in grouped.items():
        if len(rules) == 1 and rules[0][0] == "*":
            out.append(f"  {tool_key}: {rules[0][1]}")
            continue
        # OpenCode evaluates permission maps with last-match-wins:
        # emit catch-all "*" first, then specific rules in reverse source order so
        # higher-priority rules from the source list win last.
        wildcards = [(r, e) for r, e in rules if r == "*"]
        specifics = [(r, e) for r, e in rules if r != "*"]
        ordered = [*wildcards[-1:], *reversed(specifics)]
        out.append(f"  {tool_key}:")
        seen_keys: set[str] = set()
        for resource, effect in ordered:
            if resource in seen_keys:
                continue
            seen_keys.add(resource)
            escaped = resource.replace("\\", "\\\\").replace('"', '\\"')
            out.append(f'    "{escaped}": {effect}')
    for mcp_pattern in mcp_patterns:
        out.append(f'  "{mcp_pattern}": allow')
    return out


def _inject_auditor_shell_allows(
    entries: list[dict[str, str]],
    extra_shell_allow: list[str] | None,
) -> list[dict[str, str]]:
    """Insert project-configured read-only/test shell allow patterns before the catch-all `*` rule.

    Because mutating `deny` rules appear earlier in source order and OpenCode v2 reverses
    specific rules for last-match-wins, mutating `deny` rules ALWAYS retain highest priority.
    """
    if not extra_shell_allow:
        return entries
    out: list[dict[str, str]] = []
    inserted = False
    for item in entries:
        if (
            not inserted
            and item.get("action", "").strip().lower() == "shell"
            and item.get("resource", "").strip() == "*"
        ):
            for pat in extra_shell_allow:
                out.append({"action": "shell", "resource": pat, "effect": "allow"})
            inserted = True
        out.append(item)
    if not inserted:
        for pat in extra_shell_allow:
            out.append({"action": "shell", "resource": pat, "effect": "allow"})
    return out


def transform_agent_markdown(
    agent_id: str,
    raw_md: str,
    target: str,
    capacity_models: dict[str, str] | None = None,
    extra_mcp_slots: dict[str, list[str]] | None = None,
    extra_shell_allow: list[str] | None = None,
) -> str:
    match = FRONTMATTER_RE.match(raw_md)
    if not match:
        return raw_md
    fm_body = match.group(1)
    rest = raw_md[match.end() :]

    lines = fm_body.splitlines()
    has_name = any(line.startswith("name:") for line in lines)

    # Strip portable `permissions:` block for all targets; OpenCode v2 translates it
    # to `permission:`, while Claude Code and OpenCode v1 emit `tools:` instead.
    body_lines, perm_entries = parse_and_strip_permissions_block(lines)
    if agent_id in AUDITOR_SHELL_AGENTS and extra_shell_allow:
        perm_entries = _inject_auditor_shell_allows(perm_entries, extra_shell_allow)

    out_lines: list[str] = []
    if not has_name:
        out_lines.append(f"name: {agent_id}")
    out_lines.extend(body_lines)

    if capacity_models:
        cap = extract_frontmatter_capacity(lines)
        mapped_model = capacity_models.get(cap or "")
        if mapped_model and not any(line.startswith("model:") for line in out_lines):
            out_lines.append(f"model: {mapped_model}")

    if target == "opencode-v2" and not any(
        line.startswith("permission:") for line in out_lines
    ):
        perm_lines = format_opencode_v2_permission_lines(
            perm_entries,
            agent_id=agent_id,
            extra_mcp_slots=extra_mcp_slots,
        )
        if perm_lines:
            out_lines.extend(perm_lines)
    elif target == "claude":
        tools = resolve_claude_tools_for_agent(agent_id, extra_mcp_slots=extra_mcp_slots)
        if not any(line.startswith("tools:") for line in out_lines):
            out_lines.append(f"tools: {tools}")
    elif target == "pi":
        tools = resolve_pi_tools_for_agent(agent_id, extra_mcp_slots=extra_mcp_slots)
        if not any(line.startswith("tools:") for line in out_lines):
            out_lines.append(f"tools: {tools}")
    elif target == "opencode-v1":
        v1_tools = OPENCODE_V1_TOOLS_BY_AGENT.get(
            agent_id, {"write": True, "edit": True, "bash": True}
        )
        v1_mcp = resolve_opencode_mcp_tools_for_agent(
            agent_id, extra_mcp_slots=extra_mcp_slots
        )
        if not any(line.startswith("tools:") for line in out_lines):
            out_lines.append("tools:")
            for k, v in v1_tools.items():
                out_lines.append(f"  {k}: {'true' if v else 'false'}")
            for mcp_pattern in v1_mcp:
                out_lines.append(f'  "{mcp_pattern}": true')

    new_fm = "---\n" + "\n".join(out_lines) + "\n---\n"
    return new_fm + rest


def _extract_skill_description(skill_id: str, skill_md_path: pathlib.Path) -> str:
    raw = skill_md_path.read_text(encoding="utf-8", errors="replace")
    desc = f"Run the {skill_id} NLP-agent skill workflow."
    match = FRONTMATTER_RE.match(raw)
    if match:
        fm = match.group(1)
        desc_lines: list[str] = []
        in_desc = False
        for line in fm.splitlines():
            if line.startswith("description:"):
                in_desc = True
                after = line.split(":", 1)[1].strip()
                if after and after not in (">-", "|", ">"):
                    desc_lines.append(after)
                continue
            if in_desc:
                if line.startswith("  "):
                    desc_lines.append(line.strip())
                else:
                    break
        if desc_lines:
            desc = " ".join(desc_lines)
    return desc


def build_claude_command_markdown(skill_id: str, skill_md_path: pathlib.Path) -> str:
    desc = _extract_skill_description(skill_id, skill_md_path)
    return (
        f"---\n"
        f"description: {desc}\n"
        f"---\n\n"
        f"Load and follow `.claude/skills/{skill_id}/SKILL.md` for `$ARGUMENTS`.\n"
    )


def build_pi_prompt_markdown(skill_id: str, skill_md_path: pathlib.Path) -> str:
    desc = _extract_skill_description(skill_id, skill_md_path)
    return (
        f"---\n"
        f"description: {desc}\n"
        f"---\n\n"
        f"Load and follow the `{skill_id}` skill (`.pi/skills/{skill_id}/SKILL.md` or `~/.pi/agent/skills/{skill_id}/SKILL.md`) for `$ARGUMENTS`.\n"
    )


def build_target_manifest(
    script_dir: pathlib.Path,
    target: str,
    capacity_models: dict[str, str] | None = None,
    extra_mcp_slots: dict[str, list[str]] | None = None,
    extra_shell_allow: list[str] | None = None,
) -> dict[str, bytes]:
    """Build mapping of relative destination path -> file bytes for the given target."""
    manifest: dict[str, bytes] = {}

    # 1. Agents
    agents_dir = script_dir / "agents"
    for agent_file in sorted(agents_dir.glob("*.md")):
        agent_id = agent_file.stem
        raw_md = agent_file.read_text(encoding="utf-8", errors="replace")
        transformed = transform_agent_markdown(
            agent_id,
            raw_md,
            target,
            capacity_models=capacity_models,
            extra_mcp_slots=extra_mcp_slots,
            extra_shell_allow=extra_shell_allow,
        ).encode("utf-8")
        manifest[f"agents/{agent_file.name}"] = transformed
        if target == "opencode-v1":
            # OpenCode v1 also looks in singular .opencode/agent/
            manifest[f"agent/{agent_file.name}"] = transformed

    # 2. Skills
    skills_dir = script_dir / "skills"
    for skill_file in sorted(skills_dir.rglob("*")):
        if not skill_file.is_file():
            continue
        rel = skill_file.relative_to(script_dir).as_posix()
        manifest[rel] = skill_file.read_bytes()
        if target == "opencode-v1" and rel.startswith("skills/"):
            # OpenCode v1 compatibility for singular .opencode/skill/
            singular_rel = "skill/" + rel[len("skills/") :]
            manifest[singular_rel] = skill_file.read_bytes()

    # 3. Claude Code slash command bridges (.claude/commands/*.md)
    if target == "claude":
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            skill_id = skill_md.parent.name
            cmd_bytes = build_claude_command_markdown(skill_id, skill_md).encode("utf-8")
            manifest[f"commands/{skill_id}.md"] = cmd_bytes
        tote_cmd = (
            "---\n"
            "description: Run the everyday T.O.T.E. primary agent for daily features, bugfixes, UI/Figma tasks, and single modules.\n"
            "---\n\n"
            "Load and follow `.claude/agents/tote.md` for `$ARGUMENTS`.\n"
        ).encode("utf-8")
        manifest["commands/tote.md"] = tote_cmd
        tote_heavy_cmd = (
            "---\n"
            "description: Run the NLP T.O.T.E. Heavy orchestrator for foundational modules, multi-stage features, and apps.\n"
            "---\n\n"
            "Load and follow `.claude/agents/tote-heavy.md` and `.claude/skills/tote-spec/SKILL.md` for `$ARGUMENTS`.\n"
        ).encode("utf-8")
        manifest["commands/tote-heavy.md"] = tote_heavy_cmd

    # 3b. Pi (https://pi.dev/) prompt templates (.pi/prompts/*.md or ~/.pi/agent/prompts/*.md)
    if target == "pi":
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            skill_id = skill_md.parent.name
            prompt_bytes = build_pi_prompt_markdown(skill_id, skill_md).encode("utf-8")
            manifest[f"prompts/{skill_id}.md"] = prompt_bytes
        pi_tote_prompt = (
            "---\n"
            "description: Run the everyday T.O.T.E. primary agent for daily features, bugfixes, UI/Figma tasks, and single modules.\n"
            "---\n\n"
            "Load and follow the `tote` agent instructions (`.pi/agents/tote.md` or `~/.pi/agent/agents/tote.md`) for `$ARGUMENTS`.\n"
        ).encode("utf-8")
        manifest["prompts/tote.md"] = pi_tote_prompt
        pi_tote_heavy_prompt = (
            "---\n"
            "description: Run the NLP T.O.T.E. Heavy orchestrator for foundational modules, multi-stage features, and apps.\n"
            "---\n\n"
            "Load and follow the `tote-heavy` agent instructions (`.pi/agents/tote-heavy.md` or `~/.pi/agent/agents/tote-heavy.md`) and the `tote-spec` skill (`.pi/skills/tote-spec/SKILL.md` or `~/.pi/agent/skills/tote-spec/SKILL.md`) for `$ARGUMENTS`.\n"
        ).encode("utf-8")
        manifest["prompts/tote-heavy.md"] = pi_tote_heavy_prompt

    # 4. Registry & Notices
    reg_path = script_dir / "registry.json"
    if reg_path.is_file():
        reg_data = json.loads(reg_path.read_text(encoding="utf-8"))
        reg_data["installedTarget"] = target
        if capacity_models:
            reg_data["capacityModels"] = dict(sorted(capacity_models.items()))
        if extra_mcp_slots:
            reg_data["mcpSlotTools"] = {k: list(v) for k, v in sorted(extra_mcp_slots.items()) if v}
        if extra_shell_allow:
            reg_data["extraShellAllow"] = list(extra_shell_allow)
        reg_data["installedFiles"] = sorted([*manifest.keys(), "registry.json"])
        manifest["registry.json"] = (json.dumps(reg_data, indent=2) + "\n").encode("utf-8")

    for top_name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        top_file = script_dir / top_name
        if top_file.is_file():
            manifest[top_name] = top_file.read_bytes()

    return manifest


def make_scripts_executable(target_dir: pathlib.Path) -> None:
    if os.name == "nt":
        return
    for prefix in ("skills", "skill"):
        for rel_script in (
            f"{prefix}/add-context/scripts/spec-index.py",
            f"{prefix}/asd-ste100/scripts/ste-lint.py",
            f"{prefix}/tote-finalize/scripts/nlp-sync.py",
            f"{prefix}/tote-spec/scripts/figma-prune.py",
        ):
            script_path = target_dir / rel_script
            if script_path.is_file():
                mode = script_path.stat().st_mode
                script_path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def install_single_target(
    script_dir: pathlib.Path,
    target_dir: pathlib.Path,
    target: str,
    backup_enabled: bool = True,
    dry_run: bool = False,
    capacity_models: dict[str, str] | None = None,
    extra_mcp_slots: dict[str, list[str]] | None = None,
    extra_shell_allow: list[str] | None = None,
) -> int:
    manifest = build_target_manifest(
        script_dir,
        target,
        capacity_models=capacity_models,
        extra_mcp_slots=extra_mcp_slots,
        extra_shell_allow=extra_shell_allow,
    )
    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = target_dir / f".backup-{timestamp}"
    backed_up = False

    for rel_path, content in manifest.items():
        dest = target_dir / rel_path
        if dest.is_file():
            if dest.read_bytes() == content:
                continue
            if dry_run:
                print(f"[DRY-RUN] OVERWRITE {dest}")
                continue
            if backup_enabled:
                b_dest = backup_dir / rel_path
                b_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, b_dest)
                backed_up = True
        else:
            if dry_run:
                print(f"[DRY-RUN] CREATE    {dest}")
                continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)

    if not dry_run:
        make_scripts_executable(target_dir)

    if backed_up:
        print(f"Backed up modified files to {backup_dir}")

    print(f"Installed NLP-agent ({target}) to {target_dir}")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install NLP-agent for OpenCode (v1/v2), Claude Code, and/or Pi (https://pi.dev/) on Windows, macOS, and Linux."
    )
    parser.add_argument(
        "target_dir",
        nargs="?",
        help="Optional target installation directory (defaults to .opencode, .claude, or .pi)",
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
        help="Install for OpenCode v2 (default)",
    )
    parser.add_argument(
        "--opencode-v1",
        dest="target_flag",
        action="store_const",
        const="opencode-v1",
        help="Install for OpenCode v1 (.opencode/agent + .opencode/agents)",
    )
    parser.add_argument(
        "--opencode-v2",
        dest="target_flag",
        action="store_const",
        const="opencode-v2",
        help="Install for OpenCode v2 (.opencode/agents)",
    )
    parser.add_argument(
        "--claude",
        "--claude-code",
        dest="target_flag",
        action="store_const",
        const="claude",
        help="Install for Claude Code (.claude/agents, .claude/skills, .claude/commands)",
    )
    parser.add_argument(
        "--pi",
        "--pi-dev",
        "--pi-coding-agent",
        dest="target_flag",
        action="store_const",
        const="pi",
        help="Install for Pi (https://pi.dev/) (.pi/agents, .pi/skills, .pi/prompts)",
    )
    parser.add_argument(
        "--all",
        dest="target_flag",
        action="store_const",
        const="all",
        help="Install for OpenCode (.opencode), Claude Code (.claude), and Pi (.pi)",
    )
    parser.add_argument(
        "--global",
        dest="global_mode",
        action="store_true",
        help="Install to the user's global configuration (~/.config/opencode, ~/.claude, and/or ~/.pi/agent)",
    )
    parser.add_argument(
        "--model-fast",
        default=None,
        help="Optional agnostic model ID for fast-discovery agents (overrides NLP_AGENT_MODEL_FAST)",
    )
    parser.add_argument(
        "--model-balanced",
        default=None,
        help="Optional agnostic model ID for balanced-execution agents (overrides NLP_AGENT_MODEL_BALANCED)",
    )
    parser.add_argument(
        "--model-deep",
        default=None,
        help="Optional agnostic model ID for deep-reasoning agents (overrides NLP_AGENT_MODEL_DEEP)",
    )
    parser.add_argument(
        "--model-map",
        default=None,
        help="Optional JSON file mapping capacity tiers (fast-discovery, balanced-execution, deep-reasoning) to model IDs",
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
        "--no-backup",
        action="store_true",
        help="Overwrite existing files without creating a backup folder",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview files to install without writing to disk",
    )
    return parser.parse_args(argv)


def _auto_detect_tooling_md(
    explicit_tooling: str | None,
    target_dir: pathlib.Path,
    global_mode: bool,
    cwd: pathlib.Path,
) -> pathlib.Path | None:
    if explicit_tooling:
        return pathlib.Path(explicit_tooling)
    if global_mode:
        return None
    base = target_dir.resolve().parent if target_dir.name in (".opencode", ".claude", ".pi") else cwd
    candidate = base / "nlp-spec" / "context" / "standards" / "tooling.md"
    return candidate if candidate.is_file() else None


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    script_dir = pathlib.Path(__file__).resolve().parent
    cwd = pathlib.Path.cwd()

    try:
        capacity_models = resolve_capacity_models(
            model_fast=args.model_fast,
            model_balanced=args.model_balanced,
            model_deep=args.model_deep,
            model_map_path=args.model_map,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Invalid model configuration: {exc}", file=sys.stderr)
        return 2

    raw_target = args.target or args.target_flag
    if raw_target:
        try:
            target = normalize_target_name(raw_target)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
    elif args.target_dir:
        target = infer_target_from_dir(pathlib.Path(args.target_dir))
    else:
        target = "opencode-v2"

    targets = ["opencode-v2", "claude", "pi"] if target == "all" else [target]
    if target == "all" and args.target_dir:
        print("Cannot combine a single TARGET_DIR with --target all", file=sys.stderr)
        return 2

    for t in targets:
        t_dir = (
            pathlib.Path(args.target_dir)
            if args.target_dir
            else resolve_default_target_dir(t, args.global_mode, cwd)
        )
        tooling_md = _auto_detect_tooling_md(args.tooling, t_dir, args.global_mode, cwd)
        try:
            extra_mcp_slots, extra_shell_allow = resolve_tooling_config(
                mcp_browser=args.mcp_browser,
                mcp_design=args.mcp_design,
                mcp_docs=args.mcp_docs,
                mcp_vcs=args.mcp_vcs,
                mcp_map_path=args.mcp_map,
                allow_shell=args.allow_shell,
                tooling_md_path=tooling_md,
            )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"Invalid tooling/MCP configuration: {exc}", file=sys.stderr)
            return 2

        install_single_target(
            script_dir=script_dir,
            target_dir=t_dir,
            target=t,
            backup_enabled=not args.no_backup,
            dry_run=args.dry_run,
            capacity_models=capacity_models,
            extra_mcp_slots=extra_mcp_slots,
            extra_shell_allow=extra_shell_allow,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
