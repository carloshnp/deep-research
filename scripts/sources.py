#!/usr/bin/env python3
"""Citation ledger for grounded answers and documents.

Owns the ``url -> [n]`` mapping for the citation ledger.
Ids are assigned at retrieval time and never change, so a draft's ``[3]``
always resolves to the same page.  The model only ever emits integers the
ledger handed it, which is what makes the citations verifiable.

Subcommands
-----------
  reset                            start a clean ledger
  add URL [URL ...]                register source(s), print their ids
  ingest FILE|-                    register every url found in JSON tool output
  sync-clusters MATRIX             sync Origin Cluster IDs (O1, O2...) from synthesis-matrix.md
  quote ID --text T --from FILE|-  attach verbatim supporting evidence to a source
  list                             show the ledger
  render                           render a Sources block
  verify DRAFT                     check a draft's citations against the ledger

Ledger path resolution (first wins):
  --ledger PATH
  $DEEP_RESEARCH_LEDGER
  ./research/ledger.json (when ./research/ exists in cwd)
  $DEEP_RESEARCH_HOME/citations/ledger.json (default ~/.cache/deep-research/citations/ledger.json)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = 1

# Citation marker [n] in prose, excluding array indices (a[0]), markdown links ([1](url)),
# and reference-style definitions ([1]: url).
_CITE_RE = re.compile(r"(?<![A-Za-z0-9_])\[(\d{1,4})\](?!\()(?!(?::\s*https?://))")
_REF_DEF_LINE_RE = re.compile(r"(?m)^\s*\[\d{1,4}\]:\s+\S+.*$")
_SOURCES_HEADER_RE = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(?:sources|fontes):?(?:\*\*)?\s*$", re.IGNORECASE
)
_SOURCE_LINE_RE = re.compile(r"^\s*\[(\d{1,4})\]\s*[-–:]?\s*(\S+)")
_URL_IN_TEXT_RE = re.compile(r"https?://(?:[^\s\"'<>\]}()]|\([^()\s]*\))+")
_FENCE_RE = re.compile(r"^\s*(?:```|~~~)")
_UNVERIFIED_RE = re.compile(r"\[unverified\]", re.IGNORECASE)
_CLUSTER_TOKEN_RE = re.compile(r"\bO\d+\b")

_STATUS_RANK = {"unknown": 0, "discovery": 1, "verified_unread": 2, "read": 3}
_SKIP_UNCITED_H2 = (
    "suggested pdfs",
    "suggested",
    "sugest",
    "leitura",
    "segunda rodada",
    "second research pass",
    "fontes",
    "sources",
    "appendix",
    "apêndice",
    "apendice",
    "gloss",
)
_CITE_RANGE_RE = re.compile(r"\[\d{1,4}\]\s*(?:-|\u2013|\u2014|\bto\b|\ba\b)\s*\[\d{1,4}\]", re.I)


def _default_home() -> Path:
    root = os.environ.get("DEEP_RESEARCH_HOME", "").strip()
    return Path(root).expanduser() if root else Path.home() / ".cache" / "deep-research"


def resolve_ledger_path(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("DEEP_RESEARCH_LEDGER", "").strip()
    if env:
        return Path(env).expanduser()
    local_dir = Path.cwd() / "research"
    if local_dir.is_dir():
        return local_dir / "ledger.json"
    return _default_home() / "citations" / "ledger.json"


def normalize_url(url: str) -> str:
    u = (url or "").strip()
    if "#" in u:
        u = u.split("#", 1)[0]
    stripped = u.rstrip("/")
    return stripped or u


def load_ledger(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": SCHEMA_VERSION, "sources": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise SystemExit(f"error: ledger at {path} is unreadable ({exc}); run `reset` to start over")
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        raise SystemExit(f"error: ledger at {path} has an unexpected shape; run `reset`")
    return data


def save_ledger(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


class _LedgerLock:
    def __init__(self, path: Path, timeout: float = 5.0) -> None:
        self.lock_path = path.with_suffix(path.suffix + ".lock")
        self.timeout = timeout
        self.fd: int | None = None

    def __enter__(self) -> "_LedgerLock":
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                self.fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                if time.monotonic() >= deadline:
                    try:
                        self.lock_path.unlink()
                    except OSError:
                        return self
                    continue
                time.sleep(0.05)

    def __exit__(self, *_exc: object) -> None:
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        try:
            self.lock_path.unlink()
        except OSError:
            pass


def _by_url(sources: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {s["url"]: s for s in sources}


def add_sources(
    path: Path,
    urls: Iterable[str],
    title: str | None = None,
    accessed: str | None = None,
    read_status: str | None = None,
    voice: str | None = None,
    date: str | None = None,
    origin_cluster: str | None = None,
) -> list[dict[str, Any]]:
    """Register urls with optional epistemic metadata, returning their ledger entries."""
    urls = [u for u in (str(u).strip() for u in urls) if u]
    if not urls:
        return []
    with _LedgerLock(path):
        data = load_ledger(path)
        sources = data["sources"]
        index = _by_url(sources)
        out: list[dict[str, Any]] = []
        changed = False
        for raw in urls:
            key = normalize_url(raw)
            existing = index.get(key)
            if existing is not None:
                if title and not existing.get("title"):
                    existing["title"] = title.strip()
                    changed = True
                if read_status and _STATUS_RANK.get(read_status, 0) > _STATUS_RANK.get(existing.get("read_status", "unknown"), 0):
                    existing["read_status"] = read_status
                    changed = True
                if voice and not existing.get("voice"):
                    existing["voice"] = voice.strip()
                    changed = True
                if date and not existing.get("date"):
                    existing["date"] = date.strip()
                    changed = True
                if origin_cluster and not existing.get("origin_cluster"):
                    existing["origin_cluster"] = origin_cluster.strip()
                    changed = True
                out.append(existing)
                continue
            entry: dict[str, Any] = {
                "id": len(sources) + 1,
                "url": key,
                "title": (title or "").strip(),
                "accessed": accessed or time.strftime("%Y-%m-%d"),
            }
            if read_status:
                entry["read_status"] = read_status
            if voice:
                entry["voice"] = voice.strip()
            if date:
                entry["date"] = date.strip()
            if origin_cluster:
                entry["origin_cluster"] = origin_cluster.strip()
            sources.append(entry)
            index[key] = entry
            out.append(entry)
            changed = True
        if changed:
            save_ledger(path, data)
    return out


def sync_clusters_from_matrix(ledger_path: Path, matrix_path: Path) -> int:
    """Parse Origin Cluster assignments (O1, O2...) from synthesis-matrix.md into ledger."""
    if not matrix_path.is_file():
        return 0
    mapping: dict[int, str] = {}
    in_fence = False
    for line in matrix_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if len(cells) < 3:
            continue
        clusters: list[str] = []
        ids: list[int] = []
        for c in cells:
            for cl in _CLUSTER_TOKEN_RE.findall(c):
                if cl not in clusters:
                    clusters.append(cl)
            for m in _CITE_RE.finditer(c):
                val = int(m.group(1))
                if not (1900 <= val <= 2099):
                    ids.append(val)
        if len(clusters) == 1 and ids:
            for sid in ids:
                mapping.setdefault(sid, clusters[0])

    if not mapping:
        return 0
    updated = 0
    with _LedgerLock(ledger_path):
        data = load_ledger(ledger_path)
        for s in data["sources"]:
            cl = mapping.get(s["id"])
            if cl and s.get("origin_cluster") != cl:
                s["origin_cluster"] = cl
                updated += 1
        if updated:
            save_ledger(ledger_path, data)
    return updated


def urls_from_json(payload: Any) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    seen: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            url = node.get("url") or node.get("link") or node.get("source_url")
            if isinstance(url, str) and url.startswith(("http://", "https://")):
                key = normalize_url(url)
                if key not in seen:
                    seen.add(key)
                    raw_title = node.get("title") or node.get("name") or ""
                    found.append((url, raw_title if isinstance(raw_title, str) else ""))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(payload)
    return found


def _normalize_ws(text: str) -> str:
    return " ".join((text or "").split())


_MD_LINK_RE = re.compile(r"\[([^\]]*)\]\((?:[^()\s]|\([^()]*\))*\)")
_MD_NOISE_RE = re.compile(r"[*_`~]|\\(?=[^\w\s])")


def _match_key(text: str) -> str:
    collapsed = _MD_LINK_RE.sub(r"\1", text or "")
    return _normalize_ws(_MD_NOISE_RE.sub("", collapsed)).casefold()


def quote_in_evidence(quote: str, evidence: str) -> bool:
    q = _match_key(quote)
    return bool(q) and q in _match_key(evidence)


def attach_quote(path: Path, source_id: int, quote: str, evidence: str) -> dict[str, Any]:
    quote = (quote or "").strip()
    if len(_normalize_ws(quote).split()) < 3:
        raise SystemExit("error: quote too short - use at least 3 words of verbatim text")
    if not quote_in_evidence(quote, evidence):
        raise SystemExit(
            "error: quote not found verbatim in the evidence text - "
            "copy the exact wording from the fetched page, do not paraphrase"
        )
    with _LedgerLock(path):
        data = load_ledger(path)
        entry = next((s for s in data["sources"] if s["id"] == source_id), None)
        if entry is None:
            raise SystemExit(f"error: no source [{source_id}] in the ledger")
        quotes = entry.setdefault("quotes", [])
        norm = _match_key(quote)
        if not any(_match_key(q.get("text", "")) == norm for q in quotes):
            quotes.append({"text": quote, "added": time.strftime("%Y-%m-%d")})
            save_ledger(path, data)
    return entry


def _clean_bib_dashes(title: str | None) -> str:
    if not title:
        return ""
    out = re.sub(r"\s*\((?:(?:Forward|Backward)\s+)?Snowball\b[^)]*\)", "", title, flags=re.I)
    out = re.sub(r"(\d)\s*[\u2013\u2014]\s*(\d)", r"\1-\2", out)
    out = out.replace("\u2013", " - ").replace("\u2014", " - ")
    return re.sub(r"\s{2,}", " ", out).strip()


def render_sources(
    sources: list[dict[str, Any]],
    style: str = "markdown",
    only: set[int] | None = None,
) -> str:
    picked = [s for s in sources if only is None or s["id"] in only]
    picked.sort(key=lambda s: s["id"])
    if not picked:
        return ""
    lines: list[str] = []
    if style == "bibtex":
        for s in picked:
            key = f"source{s['id']}"
            title = _clean_bib_dashes(s.get("title")) or s["url"]
            lines.append(
                "@misc{%s,\n  title = {%s},\n  howpublished = {\\url{%s}},\n  note = {Accessed %s}\n}"
                % (key, title, s["url"], s.get("accessed", ""))
            )
        return "\n".join(lines)
    if style == "footnotes":
        for s in picked:
            title = _clean_bib_dashes(s.get("title"))
            suffix = f" - {title}" if title else ""
            lines.append(f"[^{s['id']}]: {s['url']}{suffix}")
        return "\n".join(lines)
    header = "Sources:" if style == "plain" else "## Sources"
    lines.append(header)
    if style != "plain":
        lines.append("")
    for s in picked:
        title = _clean_bib_dashes(s.get("title"))
        suffix = f" - {title}" if title else ""
        lines.append(f"[{s['id']}] {s['url']}{suffix}")
        if style == "evidence":
            for q in s.get("quotes", []):
                lines.append(f'    > "{q.get("text", "")}"')
    return "\n".join(lines)


def _split_draft(text: str) -> tuple[str, dict[int, str]]:
    lines = text.splitlines()
    header_idx = -1
    in_f = False
    for i, line in enumerate(lines):
        if _FENCE_RE.match(line):
            in_f = not in_f
            continue
        if not in_f and _SOURCES_HEADER_RE.match(line):
            header_idx = i
    listed: dict[int, str] = {}
    if header_idx >= 0:
        for line in lines[header_idx + 1:]:
            m = _SOURCE_LINE_RE.match(line)
            if m:
                url_match = _URL_IN_TEXT_RE.search(line)
                listed[int(m.group(1))] = url_match.group(0) if url_match else m.group(2)
        body_lines = lines[:header_idx]
    else:
        body_lines = lines
    prose: list[str] = []
    in_fence = False
    for line in body_lines:
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            prose.append(line)
    return "\n".join(prose), listed


def _strip_sources_block(text: str) -> str:
    lines = text.splitlines()
    header_idx = -1
    in_f = False
    for i, line in enumerate(lines):
        if _FENCE_RE.match(line):
            in_f = not in_f
            continue
        if not in_f and _SOURCES_HEADER_RE.match(line):
            header_idx = i
    if header_idx < 0:
        return text
    return "\n".join(lines[:header_idx])


def _extract_cites(text: str, known_ids: set[int]) -> list[int]:
    """Extract citation IDs, ignoring inline code spans, ref-link defs, and 4-digit years not in ledger."""
    cleaned = _REF_DEF_LINE_RE.sub(" ", text)
    cleaned = re.sub(r"`[^`]*`", " ", cleaned)
    out: list[int] = []
    for m in _CITE_RE.finditer(cleaned):
        val = int(m.group(1))
        if val == 0:
            continue
        if 1900 <= val <= 2099 and val not in known_ids:
            continue
        out.append(val)
    return out


def _sentences(prose: str) -> list[str]:
    out: list[str] = []
    for line in prose.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|"):
            continue
        if stripped.startswith(">"):
            stripped = stripped.lstrip("> ").strip()
        for part in re.split(r"(?<=[.!?])\s+", stripped):
            part = part.strip()
            if len(part.split()) >= 4:
                out.append(part)
    return out


def verify_draft(
    draft_path: Path,
    sources: list[dict[str, Any]],
    strict: bool = False,
    min_coverage: float | None = None,
    require_evidence: bool = False,
    allow_unread: bool = False,
) -> tuple[int, list[str], list[str]]:
    """Return (exit_code, errors, warnings)."""
    text = draft_path.read_text(encoding="utf-8")
    prose, listed = _split_draft(text)
    by_id = {s["id"]: s for s in sources}
    known_ids = set(by_id)

    errors: list[str] = []
    warnings: list[str] = []

    cited = _extract_cites(prose, known_ids)
    cited_set = set(cited)

    range_hits = _CITE_RANGE_RE.findall(re.sub(r"`[^`]*`", " ", prose))
    if range_hits:
        errors.append(
            "inclusive citation range(s) drop intermediate IDs from Sources (list explicit IDs like [8], [9]): "
            + ", ".join(range_hits[:5])
        )

    unknown = sorted(i for i in cited_set if i not in by_id)
    if unknown:
        errors.append(
            "citations not in the ledger (hallucinated or renumbered): "
            + ", ".join(f"[{i}]" for i in unknown)
        )

    # Read-status epistemic enforcement
    cited_disc = sorted(
        i for i in cited_set if i in by_id and by_id[i].get("read_status") == "discovery"
    )
    if cited_disc:
        errors.append(
            "discovery-only source(s) cited for body claims (never cite discovery-only hits): "
            + ", ".join(f"[{i}]" for i in cited_disc)
        )
    cited_unread = sorted(
        i for i in cited_set if i in by_id and by_id[i].get("read_status") == "verified_unread"
    )
    if cited_unread:
        msg = (
            "verified-unread source(s) cited in body prose (read in full before citing): "
            + ", ".join(f"[{i}]" for i in cited_unread)
        )
        if allow_unread:
            warnings.append(msg)
        else:
            errors.append(msg)

    if cited_set and not listed:
        errors.append("draft cites sources but has no `Sources:` block - run `render --cited-in`")

    missing_from_block = sorted(cited_set - set(listed)) if listed else []
    if missing_from_block:
        errors.append(
            "cited but absent from the Sources block: "
            + ", ".join(f"[{i}]" for i in missing_from_block)
        )

    for sid, url in sorted(listed.items()):
        entry = by_id.get(sid)
        if entry is None:
            errors.append(f"Sources block lists [{sid}], which is not in the ledger")
            continue
        if normalize_url(url) != entry["url"]:
            errors.append(
                f"Sources block URL for [{sid}] does not match the ledger "
                f"(block: {url} / ledger: {entry['url']}) - re-run `render`"
            )

    extra_in_block = sorted(set(listed) - cited_set)
    if extra_in_block:
        warnings.append(
            "listed in Sources but never cited inline: "
            + ", ".join(f"[{i}]" for i in extra_in_block)
        )

    registered_uncited = sorted(set(by_id) - cited_set)
    if registered_uncited:
        warnings.append(
            "registered in the ledger but not cited in this draft: "
            + ", ".join(f"[{i}]" for i in registered_uncited)
        )

    # Per-H2 citation presence check + same-cluster echo double-citation check
    uncited_h2: list[str] = []
    echo_hits: list[str] = []
    cur_h2 = ""
    cur_h2_cites = 0
    for ln in prose.splitlines():
        if ln.startswith("## "):
            if cur_h2 and cur_h2_cites == 0:
                if not any(k in cur_h2.lower() for k in _SKIP_UNCITED_H2):
                    uncited_h2.append(cur_h2)
            cur_h2 = ln[3:].strip()
            cur_h2_cites = 0
            continue
        line_cites = _extract_cites(ln, known_ids)
        cur_h2_cites += len(line_cites)
        if len(set(line_cites)) >= 2:
            by_cl: dict[str, list[int]] = {}
            for cid in sorted(set(line_cites)):
                cl = (by_id.get(cid) or {}).get("origin_cluster")
                if cl:
                    by_cl.setdefault(cl, []).append(cid)
            for cl, cids in by_cl.items():
                if len(cids) >= 2:
                    tag = f"{cl}: " + ", ".join(f"[{c}]" for c in cids)
                    if tag not in echo_hits:
                        echo_hits.append(tag)
    if cur_h2 and cur_h2_cites == 0 and not any(k in cur_h2.lower() for k in _SKIP_UNCITED_H2):
        uncited_h2.append(cur_h2)
    if uncited_h2:
        warnings.append("uncited H2 section(s): " + "; ".join(uncited_h2[:5]))
    if echo_hits:
        warnings.append("same-origin-cluster echo citation(s) on one line: " + "; ".join(echo_hits[:5]))

    sentences = _sentences(prose)
    cited_sentences = [s for s in sentences if _extract_cites(s, known_ids)]
    unverified_sentences = [s for s in sentences if _UNVERIFIED_RE.search(s)]
    covered = [s for s in sentences if _extract_cites(s, known_ids) or _UNVERIFIED_RE.search(s)]
    coverage = (len(covered) / len(sentences)) if sentences else 0.0
    if min_coverage is not None and sentences and coverage < min_coverage:
        errors.append(
            f"citation coverage {coverage:.0%} is below the required {min_coverage:.0%} "
            f"({len(covered)}/{len(sentences)} sentences cited or marked [unverified])"
        )

    if require_evidence:
        unevidenced = sorted(
            i for i in cited_set if i in by_id and not by_id[i].get("quotes")
        )
        if unevidenced:
            errors.append(
                "cited sources carry no verbatim evidence quote (run `quote` with the "
                "fetched page text): " + ", ".join(f"[{i}]" for i in unevidenced)
            )

    over_cited = [s for s in sentences if len(_extract_cites(s, known_ids)) > 3]
    if over_cited:
        warnings.append(f"{len(over_cited)} sentence(s) carry more than 3 citations")

    code = 1 if errors else (1 if (strict and warnings) else 0)
    quoted = sum(1 for s in sources if s.get("quotes"))
    clusters = len({s.get("origin_cluster") for s in sources if s.get("origin_cluster")})
    stats = (
        f"{len(sentences)} prose sentence(s), {len(covered)} with declared provenance "
        f"({coverage:.0%}) - {len(cited_sentences)} cited, "
        f"{len(unverified_sentences)} marked [unverified] (a sentence may be both); "
        f"{len(cited_set)} distinct source(s) cited, "
        f"{len(by_id)} in ledger ({quoted} with evidence quotes, {clusters} origin clusters)"
    )
    warnings.insert(0, f"stats: {stats}")
    return code, errors, warnings


def _parse_only(spec: str | None) -> set[int] | None:
    if not spec:
        return None
    out: set[int] = set()
    for chunk in spec.replace(" ", "").split(","):
        if not chunk:
            continue
        if "-" in chunk:
            lo, _, hi = chunk.partition("-")
            out.update(range(int(lo), int(hi) + 1))
        else:
            out.add(int(chunk))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sources.py", description="Citation ledger for grounded answers and documents."
    )
    parser.add_argument("--ledger", help="ledger file path (overrides env / default)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("reset", help="start a clean ledger")

    p_add = sub.add_parser("add", help="register source url(s), print their ids")
    p_add.add_argument("urls", nargs="+")
    p_add.add_argument("--title", help="title for the source (single-url calls)")
    p_add.add_argument("--accessed", help="access date (default: today)")
    p_add.add_argument("--read-status", choices=["read", "verified_unread", "discovery", "unknown"])
    p_add.add_argument("--voice")
    p_add.add_argument("--date")
    p_add.add_argument("--cluster", dest="origin_cluster")
    p_add.add_argument("--json", action="store_true", help="emit JSON instead of ids")

    p_ing = sub.add_parser("ingest", help="register every url in JSON tool output")
    p_ing.add_argument("file", help="JSON file, or - for stdin")

    p_sc = sub.add_parser("sync-clusters", help="sync Origin Cluster IDs from synthesis-matrix.md")
    p_sc.add_argument("matrix", help="path to research/synthesis-matrix.md")

    p_q = sub.add_parser("quote", help="attach verbatim supporting evidence to a source")
    p_q.add_argument("id", type=int, help="ledger id of the source the quote supports")
    p_q.add_argument("--text", required=True, help="the exact quote, copied from the page")
    p_q.add_argument("--from", dest="evidence", required=True, help="evidence text file (or - for stdin)")

    p_list = sub.add_parser("list", help="show the ledger")
    p_list.add_argument("--json", action="store_true")

    p_render = sub.add_parser("render", help="render a Sources block")
    p_render.add_argument(
        "--style", default="markdown", choices=["markdown", "plain", "footnotes", "bibtex", "evidence"]
    )
    p_render.add_argument("--only", help="ids to include, e.g. 1,3,5-7")
    p_render.add_argument("--cited-in", help="include only ids cited in this draft file")
    p_render.add_argument("--replace-in", help="rewrite this draft's Sources block in place")

    p_ver = sub.add_parser("verify", help="check a draft's citations against the ledger")
    p_ver.add_argument("draft")
    p_ver.add_argument("--strict", action="store_true", help="treat warnings as failures")
    p_ver.add_argument("--min-coverage", type=float, help="required cited-sentence share, e.g. 0.5")
    p_ver.add_argument("--evidence", action="store_true", help="require verbatim quote per cited source")
    p_ver.add_argument("--allow-unread", action="store_true", help="downgrade verified_unread citations to warnings")

    args = parser.parse_args(argv)
    path = resolve_ledger_path(args.ledger)

    if args.cmd == "reset":
        with _LedgerLock(path):
            save_ledger(path, {"version": SCHEMA_VERSION, "sources": []})
        print(f"ledger reset: {path}")
        return 0

    if args.cmd == "add":
        title = args.title if len(args.urls) == 1 else None
        entries = add_sources(
            path, args.urls, title=title, accessed=args.accessed,
            read_status=args.read_status, voice=args.voice,
            date=args.date, origin_cluster=args.origin_cluster,
        )
        if args.json:
            print(json.dumps(entries, indent=2, ensure_ascii=False))
        else:
            for e in entries:
                print(f"[{e['id']}] {e['url']}")
        return 0

    if args.cmd == "ingest":
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(f"error: input is not valid JSON ({exc})", file=sys.stderr)
            return 2
        pairs = urls_from_json(payload)
        if not pairs:
            print("no urls found in input", file=sys.stderr)
            return 1
        for url, title in pairs:
            entry = add_sources(path, [url], title=title or None)[0]
            print(f"[{entry['id']}] {entry['url']}")
        return 0

    if args.cmd == "sync-clusters":
        n = sync_clusters_from_matrix(path, Path(args.matrix).expanduser())
        print(f"synced {n} origin cluster assignment(s) from {args.matrix}")
        return 0

    if args.cmd == "quote":
        raw = sys.stdin.read() if args.evidence == "-" else Path(args.evidence).read_text(encoding="utf-8")
        entry = attach_quote(path, args.id, args.text, raw)
        print(f"[{entry['id']}] evidence attached ({len(entry.get('quotes', []))} quote(s))")
        return 0

    data = load_ledger(path)
    sources = sorted(data["sources"], key=lambda s: s["id"])
    known_ids = {s["id"] for s in sources}

    if args.cmd == "list":
        if args.json:
            print(json.dumps(sources, indent=2, ensure_ascii=False))
        elif not sources:
            print(f"ledger is empty: {path}")
        else:
            for s in sources:
                title = f"  {s['title']}" if s.get("title") else ""
                st = f" [{s['read_status']}]" if s.get("read_status") else ""
                cl = f" ({s['origin_cluster']})" if s.get("origin_cluster") else ""
                nq = len(s.get("quotes", []))
                mark = f"  ({nq} quote{'s' if nq != 1 else ''})" if nq else ""
                print(f"[{s['id']}] {s['url']}{title}{st}{cl}{mark}")
        return 0

    if args.cmd == "render":
        only = _parse_only(args.only)
        draft_for_ids = args.replace_in or args.cited_in
        if draft_for_ids:
            draft = Path(draft_for_ids).read_text(encoding="utf-8")
            prose, _ = _split_draft(draft)
            cited = set(_extract_cites(prose, known_ids))
            only = cited if only is None else (only & cited)
        block = render_sources(sources, style=args.style, only=only)
        if not block:
            print("no sources to render", file=sys.stderr)
            return 1
        if args.replace_in:
            target = Path(args.replace_in)
            body = _strip_sources_block(target.read_text(encoding="utf-8"))
            target.write_text(body.rstrip("\n") + "\n\n" + block + "\n", encoding="utf-8")
            print(f"Sources block rewritten in {target}")
            return 0
        print(block)
        return 0

    if args.cmd == "verify":
        draft_path = Path(args.draft)
        if not draft_path.is_file():
            print(f"error: no such draft: {draft_path}", file=sys.stderr)
            return 2
        code, errors, warnings = verify_draft(
            draft_path,
            sources,
            strict=args.strict,
            min_coverage=args.min_coverage,
            require_evidence=args.evidence,
            allow_unread=args.allow_unread,
        )
        for w in warnings:
            prefix = "info" if w.startswith("stats: ") else "warn"
            print(f"{prefix}: {w}")
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        print("citations OK" if code == 0 else "verification failed")
        return code

    return 2


if __name__ == "__main__":
    sys.exit(main())
