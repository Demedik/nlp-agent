#!/usr/bin/env python3
"""Rank Markdown sections in ./nlp-spec/ and Local Knowledge Vaults for MVI discovery.

Zero-dependency lexical retrieval featuring:
- Identifier-aware tokenization (camelCase, PascalCase, acronyms, snake_case, kebab-case)
- Deterministic English/engineering suffix stemming (cancel/canceling/cancellation, retry/retries, etc.)
- Query-time software-engineering synonym expansion (weighted below direct matches)
- Path-segment indexing (so `specs/<capability>/spec.md` indexes `<capability>`)
- BM25-style length-normalized scoring with heading & query-coverage boost
"""

from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass

RAW_CHUNK_RE = re.compile(r"[A-Za-z0-9]+")
CAMEL_SPLIT_RE = re.compile(r"OAuth|[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+")
HEADING_PATTERN = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "into",
        "is",
        "it",
        "md",
        "of",
        "on",
        "or",
        "spec",
        "that",
        "the",
        "this",
        "to",
        "with",
    }
)

# Irregular / high-value engineering stem overrides
STEM_OVERRIDES: dict[str, str] = {
    "authentication": "auth",
    "authenticate": "auth",
    "authenticated": "auth",
    "authenticating": "auth",
    "authorization": "authz",
    "authorize": "authz",
    "authorized": "authz",
    "authorizing": "authz",
    "configuration": "config",
    "configurations": "config",
    "configure": "config",
    "configured": "config",
    "configuring": "config",
    "cancellation": "cancel",
    "cancellations": "cancel",
    "validation": "valid",
    "validations": "valid",
    "validator": "valid",
    "validators": "valid",
    "validate": "valid",
    "validated": "valid",
    "validating": "valid",
    "migration": "migrat",
    "migrations": "migrat",
    "migrate": "migrat",
    "migrated": "migrat",
    "migrating": "migrat",
    "retries": "retry",
    "retried": "retry",
    "retrying": "retry",
    "dependencies": "depend",
    "dependency": "depend",
    "dependent": "depend",
    "permissions": "permiss",
    "permission": "permiss",
}

# Ordered longest-suffix-first deterministic stemmer rules: (suffix, replacement, min_stem_len)
SUFFIX_RULES: tuple[tuple[str, str, int], ...] = (
    ("ations", "", 4),
    ("ation", "", 4),
    ("itions", "", 4),
    ("ition", "", 4),
    ("ments", "", 4),
    ("ment", "", 4),
    ("nesses", "", 4),
    ("ness", "", 4),
    ("ities", "", 4),
    ("ity", "", 4),
    ("ings", "", 3),
    ("ing", "", 3),
    ("ers", "", 3),
    ("ors", "", 3),
    ("ies", "y", 3),
    ("ied", "y", 3),
    ("ed", "", 3),
    ("es", "", 3),
    ("er", "", 4),
    ("or", "", 4),
    ("ly", "", 4),
    ("s", "", 3),
)

# Curated software-engineering synonym clusters (applied at query time with lower weight)
SYNONYM_GROUPS: tuple[tuple[str, ...], ...] = (
    ("auth", "authz", "login", "signin", "session", "oauth", "jwt", "permiss", "rbac", "token"),
    ("modal", "dialog", "popup", "overlay", "drawer", "sheet"),
    ("cancel", "abort", "revoke", "delete", "remov", "dismiss"),
    ("error", "fail", "exception", "refusal", "reject", "timeout", "retry", "fallback"),
    ("ui", "frontend", "component", "view", "screen", "layout", "figma", "design", "style", "css"),
    ("db", "database", "sql", "postgres", "schema", "migrat", "query", "table"),
    ("api", "endpoint", "route", "http", "rest", "graphql", "rpc", "webhook"),
    ("cache", "memo", "store", "storage", "redis", "ttl", "invalidat"),
    ("test", "assert", "mock", "fixture", "regression", "unit", "e2e"),
    ("config", "setting", "env", "flag", "option", "tooling"),
    ("state", "signal", "reducer", "reactive", "busy", "load", "spinner"),
    ("async", "concurrent", "race", "lock", "mutex", "queue", "worker", "stream", "sync"),
)


def stem_token(token: str) -> str:
    """Apply lightweight, deterministic English/engineering stemming."""
    t = token.lower()
    if t in STEM_OVERRIDES:
        return STEM_OVERRIDES[t]
    if len(t) <= 3 or t.isdigit():
        return t

    for suffix, repl, min_len in SUFFIX_RULES:
        if t.endswith(suffix) and (len(t) - len(suffix)) >= min_len:
            base = t[: -len(suffix)] + repl
            # Collapse doubled trailing consonant after -ing / -ed / -er (e.g., cancelling -> cancel, logging -> log)
            if suffix in ("ing", "ings", "ed", "er", "ers") and len(base) >= 3 and base[-1] == base[-2] and base[-1] not in "sz":
                base = base[:-1]
            # Strip trailing silent 'e' on stems like 'cancel' vs 'cancelle', or 'validate' -> 'validat'
            if base in STEM_OVERRIDES:
                return STEM_OVERRIDES[base]
            return base
    return t


def _build_synonym_index() -> dict[str, frozenset[str]]:
    index: dict[str, set[str]] = {}
    for group in SYNONYM_GROUPS:
        stemmed_group = {stem_token(word) for word in group}
        for term in stemmed_group:
            index.setdefault(term, set()).update(stemmed_group - {term})
    return {k: frozenset(v) for k, v in index.items()}


SYNONYM_MAP: dict[str, frozenset[str]] = _build_synonym_index()


@dataclass(frozen=True)
class SectionSlice:
    rel_path: str
    heading: str
    start_line: int
    end_line: int
    heading_tokens: tuple[str, ...]
    body_tokens: tuple[str, ...]


def extract_tokens(text: str) -> tuple[str, ...]:
    """Split camelCase/PascalCase/snake_case/kebab-case identifiers and stem each token."""
    tokens: list[str] = []
    for chunk in RAW_CHUNK_RE.findall(text):
        parts = CAMEL_SPLIT_RE.findall(chunk) or [chunk]
        for part in parts:
            low = part.lower()
            if len(low) <= 1 or low in STOP_WORDS:
                continue
            stemmed = stem_token(low)
            if len(stemmed) > 1 and stemmed not in STOP_WORDS:
                tokens.append(stemmed)
    return tuple(tokens)


def expand_query_terms(query_tokens: tuple[str, ...]) -> dict[str, float]:
    """Return weighted query term map: direct stemmed terms = 1.0, synonyms = 0.5."""
    weights: dict[str, float] = {}
    for term in query_tokens:
        weights[term] = 1.0
    for term in query_tokens:
        for syn in SYNONYM_MAP.get(term, ()):
            if syn not in weights:
                weights[syn] = 0.5
    return weights


def split_markdown_sections(root: pathlib.Path, file_path: pathlib.Path) -> list[SectionSlice]:
    try:
        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []

    if not lines:
        return []

    rel_path = file_path.relative_to(root.parent if root.name == "nlp-spec" else root).as_posix()
    # Include meaningful directory/path segments (e.g., capability folder name for specs/<cap>/spec.md)
    path_context = rel_path.replace("/", " ")
    sections: list[SectionSlice] = []
    current_heading = file_path.stem
    current_start = 1
    buffer: list[str] = []

    def flush(end_line: int) -> None:
        body_text = "\n".join(buffer).strip()
        if not body_text and current_start == 1 and end_line == 1:
            return
        sections.append(
            SectionSlice(
                rel_path=rel_path,
                heading=current_heading,
                start_line=current_start,
                end_line=max(current_start, end_line),
                heading_tokens=extract_tokens(f"{path_context} {current_heading}"),
                body_tokens=extract_tokens(body_text),
            )
        )

    for idx, raw_line in enumerate(lines, start=1):
        match = HEADING_PATTERN.match(raw_line)
        if match:
            if idx > current_start or buffer:
                flush(idx - 1)
            current_heading = match.group(2)
            current_start = idx
            buffer = []
        else:
            buffer.append(raw_line)

    flush(len(lines))
    return sections


def collect_sections(root: pathlib.Path) -> list[SectionSlice]:
    if not root.exists():
        return []
    priority_dirs = [root / "specs", root / "adrs", root / "context"]
    md_files: list[pathlib.Path] = []
    seen: set[pathlib.Path] = set()

    for directory in priority_dirs:
        if directory.is_dir():
            for path in sorted(directory.rglob("*.md")):
                resolved = path.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    md_files.append(path)

    for path in sorted(root.rglob("*.md")):
        resolved = path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            md_files.append(path)

    all_sections: list[SectionSlice] = []
    for md_file in md_files:
        all_sections.extend(split_markdown_sections(root, md_file))

    return all_sections


def rank_sections(
    sections: list[SectionSlice], query_tokens: tuple[str, ...], limit: int
) -> list[tuple[float, SectionSlice]]:
    if not sections or not query_tokens:
        return []

    term_weights = expand_query_terms(query_tokens)
    direct_terms = set(query_tokens)
    total_docs = len(sections)

    heading_counters = [Counter(sec.heading_tokens) for sec in sections]
    body_counters = [Counter(sec.body_tokens) for sec in sections]
    avg_body_len = max(1.0, sum(len(sec.body_tokens) for sec in sections) / total_docs)

    doc_freq: dict[str, int] = {}
    for term in term_weights:
        doc_freq[term] = sum(
            1
            for h_cnt, b_cnt in zip(heading_counters, body_counters)
            if h_cnt.get(term, 0) > 0 or b_cnt.get(term, 0) > 0
        )

    k1 = 1.2
    b = 0.75
    scored: list[tuple[float, SectionSlice]] = []

    for sec, h_cnt, b_cnt in zip(sections, heading_counters, body_counters):
        score = 0.0
        body_len = len(sec.body_tokens)
        direct_matched = 0

        for term, weight in term_weights.items():
            df = doc_freq.get(term, 0)
            if df == 0:
                continue
            h_hits = h_cnt.get(term, 0)
            b_hits = b_cnt.get(term, 0)
            if h_hits == 0 and b_hits == 0:
                continue

            if term in direct_terms:
                direct_matched += 1

            idf = math.log(1.0 + ((total_docs - df + 0.5) / (df + 0.5)))
            # BM25 saturation on body + 3x heading boost
            b_tf = (b_hits * (k1 + 1.0)) / (b_hits + k1 * (1.0 - b + b * (body_len / avg_body_len))) if b_hits else 0.0
            h_tf = min(3.0, float(h_hits)) * 2.5
            score += weight * idf * (h_tf + b_tf)

        if score > 0.0:
            # Coverage boost when a section matches multiple distinct query terms
            if len(direct_terms) > 1 and direct_matched > 1:
                score *= 1.0 + 0.25 * (direct_matched / len(direct_terms))
            scored.append((score, sec))

    scored.sort(key=lambda item: (-item[0], item[1].rel_path, item[1].start_line))
    return scored[:limit]


def run_selftest() -> int:
    # 1. Identifier splitting (camelCase, PascalCase, acronyms, snake_case)
    assert extract_tokens("authToken") == ("auth", "token")
    assert extract_tokens("XMLHttpRequest") == ("xml", "http", "request")
    assert extract_tokens("OAuthRefreshHandler") == ("oauth", "refresh", "handl")
    assert extract_tokens("user_session_id") == ("user", "session", "id")

    # 2. Stemming equivalence (cancel / canceling / cancelling / cancellation; retry / retries)
    cancel_stems = {
        stem_token(w)
        for w in ("cancel", "cancels", "canceled", "cancelled", "canceling", "cancelling", "cancellation")
    }
    assert cancel_stems == {"cancel"}, f"Unexpected cancel stems: {cancel_stems}"
    assert {stem_token(w) for w in ("retry", "retries", "retried", "retrying")} == {"retry"}

    # 3. End-to-end retrieval: camelCase, stemmed forms, synonyms, and path-segment matching
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp) / "nlp-spec"
        cap_dir = root / "specs" / "movement-request-modals"
        cap_dir.mkdir(parents=True)
        (cap_dir / "spec.md").write_text(
            "# Requirements\n\n## Cancellation Flow\nHandles cancelling an active request in the dialog.\n",
            encoding="utf-8",
        )
        auth_dir = root / "adrs" / "security"
        auth_dir.mkdir(parents=True)
        (auth_dir / "token-refresh.md").write_text(
            "# Auth Refresh\nSerialize concurrent authToken refresh calls.\n",
            encoding="utf-8",
        )
        sections = collect_sections(root)

        r_camel = rank_sections(sections, extract_tokens("auth token"), 5)
        assert r_camel and "token-refresh.md" in r_camel[0][1].rel_path, f"camelCase miss: {r_camel}"

        r_stem = rank_sections(sections, extract_tokens("cancel"), 5)
        assert r_stem and "movement-request-modals/spec.md" in r_stem[0][1].rel_path, f"stem miss: {r_stem}"

        r_syn = rank_sections(sections, extract_tokens("login session"), 5)
        assert r_syn and "token-refresh.md" in r_syn[0][1].rel_path, f"synonym miss: {r_syn}"

        r_modal = rank_sections(sections, extract_tokens("popup abort"), 5)
        assert r_modal and "movement-request-modals/spec.md" in r_modal[0][1].rel_path, f"modal synonym miss: {r_modal}"

    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Search ./nlp-spec/ Markdown sections and return MVI line ranges."
    )
    parser.add_argument(
        "query",
        nargs="*",
        help="Search keywords to match against ./nlp-spec/ specs, ADRs, and context files.",
    )
    parser.add_argument(
        "--root",
        default="./nlp-spec",
        help="Root ./nlp-spec directory path (default: ./nlp-spec).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=8,
        help="Maximum number of ranked sections to return (default: 8).",
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Run built-in tokenization, stemming, synonym, and ranking self-test.",
    )
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if not args.query:
        parser.error("query is required unless --selftest is specified")

    root_path = pathlib.Path(args.root)
    if not root_path.exists():
        print(f"No spec directory found at {root_path}", file=sys.stderr)
        return 0

    query_tokens = extract_tokens(" ".join(args.query))
    sections = collect_sections(root_path)
    ranked = rank_sections(sections, query_tokens, max(1, args.top))

    if not ranked:
        print("No matching sections found.")
        return 0

    for score, sec in ranked:
        print(
            f"{sec.rel_path}:{sec.start_line}-{sec.end_line}\t"
            f"score={score:.2f}\tsection={sec.heading}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
