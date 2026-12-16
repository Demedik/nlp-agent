#!/usr/bin/env python3
"""Deterministic pre-context Figma JSON pruner for NLP-agent.

Filters a raw Figma REST/plugin JSON export BEFORE it enters an LLM context window:
  - Targets a specific --node-id (accepting both 123:456 and URL 123-456 forms)
  - Drops invisible/hidden subtrees (visible == false or opacity == 0)
  - Strips bloated geometry/vector blobs (fillGeometry, strokeGeometry, vectorPaths,
    vectorNetwork, exportSettings, raw SVG <path d="..."> strings, etc.)
  - Emits either compact Markdown (ready for figma-context.md) or pruned JSON within
    a strict --max-chars budget, plus byte-reduction metrics.

Usage:
    python3 -I skills/tote-spec/scripts/figma-prune.py --input raw-figma.json [--node-id 12:34] [--format markdown|json] [--max-depth 8] [--max-chars 12000]
    cat raw-figma.json | python3 -I skills/tote-spec/scripts/figma-prune.py --input - --format markdown
    python3 -I skills/tote-spec/scripts/figma-prune.py --selftest
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

STRIP_KEYS: frozenset[str] = frozenset(
    {
        "fillGeometry",
        "strokeGeometry",
        "vectorPaths",
        "vectorNetwork",
        "exportSettings",
        "transitionNodeID",
        "transitionDuration",
        "transitionEasing",
        "prototypeDevice",
        "flowStartingPoints",
        "characterStyleOverrides",
        "styleOverrideTable",
        "lineTypes",
        "lineIndentations",
        "absoluteRenderBounds",
        "relativeTransform",
        "size",
        "interactions",
        "devStatus",
        "pluginData",
        "sharedPluginData",
    }
)

KEEP_SCALAR_KEYS: tuple[str, ...] = (
    "id",
    "name",
    "type",
    "characters",
    "componentId",
    "layoutMode",
    "primaryAxisAlignItems",
    "counterAxisAlignItems",
    "itemSpacing",
    "paddingLeft",
    "paddingRight",
    "paddingTop",
    "paddingBottom",
    "cornerRadius",
    "opacity",
)

SVG_PATH_RE = re.compile(r"<path\b[^>]*\bd=[\"'][^\"']{40,}[\"'][^>]*>", re.IGNORECASE)


def normalize_node_id(raw: str) -> str:
    return raw.strip().replace("-", ":")


def rgba_to_hex(color: dict[str, Any], opacity: float = 1.0) -> str | None:
    if not isinstance(color, dict):
        return None
    try:
        r = max(0, min(255, round(float(color.get("r", 0)) * 255)))
        g = max(0, min(255, round(float(color.get("g", 0)) * 255)))
        b = max(0, min(255, round(float(color.get("b", 0)) * 255)))
        a = max(0.0, min(1.0, float(color.get("a", 1.0)) * float(opacity)))
    except (TypeError, ValueError):
        return None
    if a < 0.999:
        return f"#{r:02x}{g:02x}{b:02x} ({a:.2f})"
    return f"#{r:02x}{g:02x}{b:02x}"


def _extract_root_nodes(payload: Any) -> list[dict[str, Any]]:
    if not isinstance(payload, dict):
        return []
    if isinstance(payload.get("nodes"), dict):
        roots: list[dict[str, Any]] = []
        for entry in payload["nodes"].values():
            if isinstance(entry, dict) and isinstance(entry.get("document"), dict):
                roots.append(entry["document"])
            elif isinstance(entry, dict):
                roots.append(entry)
        return roots
    if isinstance(payload.get("document"), dict):
        return [payload["document"]]
    return [payload]


def find_node_by_id(roots: list[dict[str, Any]], target_id: str) -> dict[str, Any] | None:
    wanted = normalize_node_id(target_id)
    stack = list(roots)
    while stack:
        node = stack.pop(0)
        if not isinstance(node, dict):
            continue
        nid = str(node.get("id", ""))
        if nid and normalize_node_id(nid) == wanted:
            return node
        children = node.get("children")
        if isinstance(children, list):
            stack.extend(c for c in children if isinstance(c, dict))
    return None


def _is_visible(node: dict[str, Any]) -> bool:
    if node.get("visible") is False:
        return False
    op = node.get("opacity")
    if isinstance(op, (int, float)) and op <= 0:
        return False
    return True


def _summarize_paints(paints: Any) -> list[str]:
    if not isinstance(paints, list):
        return []
    colors: list[str] = []
    for p in paints:
        if not isinstance(p, dict) or p.get("visible") is False:
            continue
        if p.get("type") == "SOLID" and isinstance(p.get("color"), dict):
            hx = rgba_to_hex(p["color"], float(p.get("opacity", 1.0)))
            if hx and hx not in colors:
                colors.append(hx)
        elif p.get("type"):
            ptype = str(p["type"])
            if ptype not in colors:
                colors.append(ptype)
    return colors


def _summarize_typography(style: Any) -> dict[str, Any] | None:
    if not isinstance(style, dict):
        return None
    out: dict[str, Any] = {}
    for k in ("fontFamily", "fontWeight", "fontSize", "lineHeightPx", "textAlignHorizontal"):
        if k in style and style[k] is not None:
            out[k] = style[k]
    return out or None


def _summarize_bounds(bounds: Any) -> dict[str, float] | None:
    if not isinstance(bounds, dict):
        return None
    out: dict[str, float] = {}
    for k in ("width", "height"):
        val = bounds.get(k)
        if isinstance(val, (int, float)):
            out[k] = round(float(val), 1)
    return out or None


def _sanitize_text(val: str) -> str:
    return SVG_PATH_RE.sub("<path [stripped]>", val).strip()


def prune_node(
    node: dict[str, Any],
    *,
    max_depth: int = 8,
    depth: int = 0,
    stats: dict[str, int] | None = None,
) -> dict[str, Any] | None:
    if stats is None:
        stats = {"kept": 0, "dropped_hidden": 0, "dropped_depth": 0, "stripped_blobs": 0}
    if not isinstance(node, dict):
        return None
    if not _is_visible(node):
        stats["dropped_hidden"] += 1
        return None

    for sk in STRIP_KEYS:
        if sk in node:
            stats["stripped_blobs"] += 1

    out: dict[str, Any] = {}
    for key in KEEP_SCALAR_KEYS:
        if key in node and node[key] is not None:
            val = node[key]
            if isinstance(val, str):
                val = _sanitize_text(val)
            out[key] = val

    fills = _summarize_paints(node.get("fills"))
    if fills:
        out["fills"] = fills
    strokes = _summarize_paints(node.get("strokes"))
    if strokes:
        out["strokes"] = strokes

    typo = _summarize_typography(node.get("style"))
    if typo:
        out["typography"] = typo

    bbox = _summarize_bounds(node.get("absoluteBoundingBox"))
    if bbox:
        out["size"] = bbox

    if isinstance(node.get("componentProperties"), dict) and node["componentProperties"]:
        props: dict[str, Any] = {}
        for pk, pv in node["componentProperties"].items():
            if isinstance(pv, dict) and "value" in pv:
                props[pk] = pv["value"]
            elif isinstance(pv, (str, int, float, bool)):
                props[pk] = pv
        if props:
            out["componentProperties"] = props

    if isinstance(node.get("boundVariables"), dict) and node["boundVariables"]:
        out["boundVariables"] = sorted(str(k) for k in node["boundVariables"].keys())

    stats["kept"] += 1

    # Collapse pure VECTOR leaf noise while keeping icon/vector name + size + color
    if node.get("type") in ("VECTOR", "BOOLEAN_OPERATION", "STAR", "LINE", "ELLIPSE"):
        return out

    raw_children = node.get("children")
    if isinstance(raw_children, list) and raw_children:
        if depth >= max_depth:
            stats["dropped_depth"] += len(raw_children)
            out["truncatedChildren"] = len(raw_children)
        else:
            pruned_children: list[dict[str, Any]] = []
            for child in raw_children:
                if not isinstance(child, dict):
                    continue
                pruned = prune_node(child, max_depth=max_depth, depth=depth + 1, stats=stats)
                if pruned is not None:
                    pruned_children.append(pruned)
            if pruned_children:
                out["children"] = pruned_children
    return out


def collect_inventory(
    node: dict[str, Any],
    texts: list[dict[str, Any]],
    components: list[dict[str, Any]],
    tokens: set[str],
    path_prefix: str = "",
) -> None:
    name = str(node.get("name", ""))
    ntype = str(node.get("type", ""))
    cur_path = f"{path_prefix}/{name}" if path_prefix else name

    for c in node.get("fills", []):
        if isinstance(c, str) and c.startswith("#"):
            tokens.add(c)
    for c in node.get("strokes", []):
        if isinstance(c, str) and c.startswith("#"):
            tokens.add(c)

    if ntype == "TEXT" and node.get("characters"):
        texts.append(
            {
                "id": node.get("id", ""),
                "path": cur_path,
                "text": str(node["characters"]).replace("\n", " "),
                "fills": node.get("fills", []),
                "typography": node.get("typography", {}),
            }
        )
    elif ntype in ("INSTANCE", "COMPONENT", "COMPONENT_SET") or (
        ntype == "VECTOR" and any(k in name.lower() for k in ("icon", "warning", "check", "close", "arrow", "spinner"))
    ):
        components.append(
            {
                "id": node.get("id", ""),
                "type": ntype,
                "name": name,
                "path": cur_path,
                "props": node.get("componentProperties", {}),
                "fills": node.get("fills", []),
                "size": node.get("size", {}),
            }
        )

    for child in node.get("children", []):
        if isinstance(child, dict):
            collect_inventory(child, texts, components, tokens, cur_path)


def render_markdown(
    pruned_roots: list[dict[str, Any]],
    raw_bytes: int,
    stats: dict[str, int],
    max_chars: int,
) -> str:
    texts: list[dict[str, Any]] = []
    components: list[dict[str, Any]] = []
    tokens: set[str] = set()
    for root in pruned_roots:
        collect_inventory(root, texts, components, tokens)

    pruned_json_len = len(json.dumps(pruned_roots, separators=(",", ":")).encode("utf-8"))
    reduction = (1.0 - (pruned_json_len / raw_bytes)) * 100.0 if raw_bytes > 0 else 0.0

    lines: list[str] = [
        "# Pruned Figma Design Summary (Pre-Context Extract)",
        "",
        f"- **Payload Reduction**: `{raw_bytes:,}` bytes -> `{pruned_json_len:,}` bytes (`{reduction:.1f}%` smaller)",
        f"- **Nodes**: kept `{stats['kept']}` | dropped hidden `{stats['dropped_hidden']}` | depth-truncated `{stats['dropped_depth']}` | stripped vector/blob fields `{stats['stripped_blobs']}`",
        "",
        "## Visible Text Nodes",
        "| Node ID | Path | Verbatim Text | Color / Typography |",
        "| :--- | :--- | :--- | :--- |",
    ]
    if texts:
        for item in texts:
            typo = item.get("typography") or {}
            typo_str = ""
            if typo:
                typo_str = f"{typo.get('fontFamily', '')} {typo.get('fontWeight', '')} {typo.get('fontSize', '')}px".strip()
            color_str = ", ".join(item.get("fills") or [])
            meta = " / ".join(p for p in (color_str, typo_str) if p) or "-"
            safe_text = item["text"].replace("|", "\\|")
            lines.append(f"| `{item['id']}` | `{item['path']}` | `{safe_text}` | `{meta}` |")
    else:
        lines.append("| - | - | *(none)* | - |")

    lines.extend(
        [
            "",
            "## Visible Components & Icons",
            "| Node ID | Type | Name | Props / Colors / Size |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    if components:
        for comp in components:
            parts: list[str] = []
            if comp["props"]:
                parts.append(f"props={json.dumps(comp['props'], sort_keys=True)}")
            if comp["fills"]:
                parts.append(f"fills={','.join(comp['fills'])}")
            if comp["size"]:
                parts.append(f"size={comp['size'].get('width')}x{comp['size'].get('height')}")
            detail = "; ".join(parts) or "-"
            lines.append(f"| `{comp['id']}` | `{comp['type']}` | `{comp['name']}` | `{detail}` |")
    else:
        lines.append("| - | - | *(none)* | - |")

    lines.extend(
        [
            "",
            "## Extracted Color Values",
            ", ".join(f"`{t}`" for t in sorted(tokens)) if tokens else "*(none)*",
            "",
        ]
    )

    rendered = "\n".join(lines)
    if len(rendered) > max_chars:
        rendered = rendered[: max_chars - 64].rstrip() + "\n\n... [truncated to --max-chars budget]\n"
    return rendered


def prune_figma_payload(
    raw_text: str,
    *,
    node_id: str | None = None,
    output_format: str = "markdown",
    max_depth: int = 8,
    max_chars: int = 12000,
) -> str:
    raw_bytes = len(raw_text.encode("utf-8"))
    payload = json.loads(raw_text)
    roots = _extract_root_nodes(payload)
    if not roots:
        raise ValueError("No Figma document/node objects found in input JSON.")

    if node_id:
        found = find_node_by_id(roots, node_id)
        if found is None:
            raise ValueError(f"Node ID not found in Figma JSON: {node_id}")
        roots = [found]

    stats = {"kept": 0, "dropped_hidden": 0, "dropped_depth": 0, "stripped_blobs": 0}
    pruned_roots: list[dict[str, Any]] = []
    for r in roots:
        pruned = prune_node(r, max_depth=max_depth, depth=0, stats=stats)
        if pruned is not None:
            pruned_roots.append(pruned)

    if output_format == "json":
        result = {
            "stats": {
                **stats,
                "raw_bytes": raw_bytes,
            },
            "nodes": pruned_roots,
        }
        out = json.dumps(result, indent=2) + "\n"
        if len(out) > max_chars:
            out = json.dumps(result, separators=(",", ":")) + "\n"
        return out

    return render_markdown(pruned_roots, raw_bytes=raw_bytes, stats=stats, max_chars=max_chars)


def run_selftest() -> int:
    giant_vector = [{"path": "M0 0 " + ("L10 10 " * 5000), "windingRule": "NONZERO"}]
    sample = {
        "document": {
            "id": "0:0",
            "name": "Page 1",
            "type": "CANVAS",
            "children": [
                {
                    "id": "10:20",
                    "name": "CancelModal",
                    "type": "FRAME",
                    "visible": True,
                    "layoutMode": "VERTICAL",
                    "itemSpacing": 16,
                    "fills": [{"type": "SOLID", "color": {"r": 1, "g": 1, "b": 1, "a": 1}}],
                    "children": [
                        {
                            "id": "10:21",
                            "name": "warning-triangle-icon",
                            "type": "VECTOR",
                            "visible": True,
                            "fillGeometry": giant_vector,
                            "strokeGeometry": giant_vector,
                            "vectorPaths": giant_vector,
                            "fills": [{"type": "SOLID", "color": {"r": 0.9, "g": 0.2, "b": 0.1, "a": 1}}],
                            "absoluteBoundingBox": {"x": 0, "y": 0, "width": 24, "height": 24},
                        },
                        {
                            "id": "10:22",
                            "name": "ModalTitle",
                            "type": "TEXT",
                            "visible": True,
                            "characters": "Cancel request?",
                            "style": {"fontFamily": "Inter", "fontWeight": 600, "fontSize": 18},
                            "fills": [{"type": "SOLID", "color": {"r": 0.1, "g": 0.1, "b": 0.1, "a": 1}}],
                        },
                        {
                            "id": "10:23",
                            "name": "HiddenDraftBanner",
                            "type": "TEXT",
                            "visible": False,
                            "characters": "SECRET_HIDDEN_COPY_DO_NOT_SHIP",
                        },
                        {
                            "id": "10:24",
                            "name": "PrimaryButton",
                            "type": "INSTANCE",
                            "visible": True,
                            "componentProperties": {"variant": {"value": "destructive"}},
                            "children": [
                                {
                                    "id": "10:25",
                                    "name": "Label",
                                    "type": "TEXT",
                                    "visible": True,
                                    "characters": "Cancel request",
                                }
                            ],
                        },
                    ],
                }
            ],
        }
    }
    raw_str = json.dumps(sample)
    assert len(raw_str) > 100_000, f"Expected bloated raw payload, got {len(raw_str)}"

    md = prune_figma_payload(raw_str, node_id="10-20", output_format="markdown")
    assert "Cancel request?" in md
    assert "warning-triangle-icon" in md
    assert "destructive" in md
    assert "SECRET_HIDDEN_COPY_DO_NOT_SHIP" not in md
    assert len(md) < 3000, f"Expected compact pruned markdown, got {len(md)} chars"

    js = prune_figma_payload(raw_str, node_id="10:20", output_format="json")
    parsed = json.loads(js)
    assert parsed["stats"]["dropped_hidden"] == 1
    assert parsed["stats"]["stripped_blobs"] >= 3
    assert "fillGeometry" not in js
    assert "SECRET_HIDDEN_COPY_DO_NOT_SHIP" not in js

    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic pre-context Figma JSON pruner.")
    parser.add_argument("--input", "-i", help="Path to raw Figma JSON file, or '-' for stdin")
    parser.add_argument("--output", "-o", help="Optional output file path (defaults to stdout)")
    parser.add_argument("--node-id", default=None, help="Optional target Figma node-id (123:456 or 123-456)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format")
    parser.add_argument("--max-depth", type=int, default=8, help="Max child traversal depth")
    parser.add_argument("--max-chars", type=int, default=12000, help="Hard output character budget")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-test")
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if not args.input:
        parser.error("--input <file.json | -> is required (or use --selftest)")

    if args.input == "-":
        raw_text = sys.stdin.read()
    else:
        raw_text = pathlib.Path(args.input).read_text(encoding="utf-8")

    result = prune_figma_payload(
        raw_text,
        node_id=args.node_id,
        output_format=args.format,
        max_depth=args.max_depth,
        max_chars=args.max_chars,
    )

    if args.output:
        out_path = pathlib.Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
