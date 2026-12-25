#!/usr/bin/env python3
"""Register the source tables of N research packs into one citation ledger.

Children write packs whose sources sit in markdown tables, each row carrying a
label local to that pack (S1, S2, S10), URL, title, voice, date, optional origin
cluster, and read-status label. Preserves all epistemic metadata in the ledger so
``sources.py verify`` can block unread/discovery-only factual citations and
same-cluster echo citations.

Usage:
    build_ledger_from_packs.py --ledger OUT.json research/T*.md
    build_ledger_from_packs.py --ledger OUT.json --matrix research/synthesis-matrix.md --harvest-quotes research/T*.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import sources as L  # noqa: E402

SEP = re.compile(r"^[:\-\s]+$")
MD_LINK = re.compile(r"\[([^\]]+)\]\((https?://(?:[^()\s]|\([^()]*\))+)\)", re.I)
BARE_URL = re.compile(r"<?(https?://[^\s>|`'\"]+)>?", re.I)
TRAIL = ".,;:]"
CLUSTER_RE = re.compile(r"\bO\d+\b")
DATE_LIKE_RE = re.compile(r"^\d{4}(?:[-/]\d{1,2}(?:[-/]\d{1,2})?)?$")
VOICE_RE = re.compile(r"\b(formal|grey-official|grey-independent|grey-practitioner|cinza-oficial|cinza-independente|cinza-praticante)\b", re.I)


def split_md_row(line: str) -> list[str]:
    """Split a markdown table row while respecting escaped pipes (\\|)."""
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", inner)]


def _extract_cell_url(cell: str) -> tuple[str, str]:
    m = MD_LINK.search(cell)
    if m:
        url = m.group(2).strip()
        while url and url[-1] in TRAIL:
            url = url[:-1]
        return url, m.group(1).strip()
    m = BARE_URL.search(cell)
    if m:
        url = m.group(1).strip()
        while url and url[-1] in TRAIL:
            url = url[:-1]
        # Strip unbalanced trailing ')'
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]
        return url, ""
    return "", ""


def classify_read_status(cell: str) -> str:
    s = cell.strip().strip("()[]*_`").strip().lower()
    if not s:
        return "unknown"
    if ("verified" in s and "not read" in s) or ("verificad" in s and ("não lid" in s or "nao lid" in s)):
        return "verified_unread"
    if s.startswith(("discovery", "descoberta", "somente descoberta")):
        return "discovery"
    if s.startswith(("read", "lido", "lida")):
        return "read"
    return "unknown"


def _detect_header_cols(cells: list[str]) -> dict[str, int]:
    cols: dict[str, int] = {}
    for idx, raw in enumerate(cells):
        h = raw.lower().strip("*_` ")
        if h in ("id", "local id", "label", "ref"):
            cols.setdefault("id", idx)
        elif any(k in h for k in ("title", "título", "titulo", "work", "paper", "descri")):
            cols.setdefault("title", idx)
        elif any(k in h for k in ("url", "link", "canonical")):
            cols.setdefault("url", idx)
        elif h in ("source", "fonte") and "url" not in cols:
            cols.setdefault("source", idx)
        elif any(k in h for k in ("date", "data", "year", "ano")):
            cols.setdefault("date", idx)
        elif any(k in h for k in ("voice", "voz", "tier", "tipo")):
            cols.setdefault("voice", idx)
        elif any(k in h for k in ("cluster", "origin", "origem")):
            cols.setdefault("cluster", idx)
        elif any(k in h for k in ("read", "status", "leitura")):
            cols.setdefault("status", idx)
    return cols


def parse_pack(path: Path) -> list[dict[str, str]]:
    """Return metadata dicts per source-table row outside fenced code blocks."""
    rows: list[dict[str, str]] = []
    in_fence = False
    cur_header: dict[str, int] = {}
    prev_cells: list[str] | None = None

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            prev_cells = None
            continue
        if in_fence:
            continue
        s = line.strip()
        if not s.startswith("|"):
            cur_header = {}
            prev_cells = None
            continue
        cells = split_md_row(s)
        if len(cells) < 2:
            continue
        if all(SEP.match(c) or not c for c in cells):
            if prev_cells:
                cur_header = _detect_header_cols(prev_cells)
            prev_cells = None
            continue

        url_idx = -1
        url = ""
        link_title = ""
        for idx, cell in enumerate(cells):
            u, lt = _extract_cell_url(cell)
            if u:
                url_idx, url, link_title = idx, u, lt
                break
        if url_idx < 0:
            prev_cells = cells
            continue

        label_idx = cur_header.get("id", 0)
        label = cells[label_idx].strip() if label_idx < len(cells) and label_idx != url_idx else "?"
        if not label or len(label) > 32:
            label = "?"

        # Header-aware title extraction (never pick a Date or Status cell as title)
        title = link_title
        t_idx = cur_header.get("title")
        if t_idx is not None and t_idx < len(cells) and cells[t_idx] and t_idx != url_idx:
            cand = cells[t_idx].strip()
            if not _extract_cell_url(cand)[0]:
                title = cand
        if not title:
            for cand_idx in (url_idx + 1, url_idx - 1, 1):
                if 0 <= cand_idx < len(cells) and cand_idx != url_idx and cand_idx != label_idx:
                    cand = cells[cand_idx].strip()
                    if (
                        cand
                        and not DATE_LIKE_RE.match(cand)
                        and classify_read_status(cand) == "unknown"
                        and not VOICE_RE.fullmatch(cand)
                        and not CLUSTER_RE.fullmatch(cand)
                    ):
                        title = cand
                        break

        read_status = "unknown"
        if "status" in cur_header and cur_header["status"] < len(cells):
            read_status = classify_read_status(cells[cur_header["status"]])
        if read_status == "unknown":
            for c in cells:
                st = classify_read_status(c)
                if st != "unknown":
                    read_status = st
                    break

        voice = ""
        if "voice" in cur_header and cur_header["voice"] < len(cells):
            voice = cells[cur_header["voice"]].strip()
        if not voice:
            for c in cells:
                vm = VOICE_RE.search(c)
                if vm:
                    voice = vm.group(1).lower()
                    break

        date = ""
        if "date" in cur_header and cur_header["date"] < len(cells):
            date = cells[cur_header["date"]].strip()
        if not date:
            for c in cells:
                if DATE_LIKE_RE.match(c.strip()):
                    date = c.strip()
                    break

        cluster = ""
        if "cluster" in cur_header and cur_header["cluster"] < len(cells):
            cm = CLUSTER_RE.search(cells[cur_header["cluster"]])
            if cm:
                cluster = cm.group(0)
        if not cluster:
            for c in cells:
                cm = CLUSTER_RE.fullmatch(c.strip().strip("()"))
                if cm:
                    cluster = cm.group(0)
                    break

        rows.append(
            {
                "label": label,
                "url": url,
                "title": title.strip(),
                "read_status": read_status,
                "voice": voice,
                "date": date,
                "origin_cluster": cluster,
            }
        )
        prev_cells = None
    return rows


def harvest_pack_quotes(ledger_path: Path, pack_path: Path, label_to_id: dict[str, int]) -> int:
    """Attach verbatim excerpts (> "..." or inline "...") in a pack to their linked ledger source."""
    text = pack_path.read_text(encoding="utf-8", errors="replace")
    attached = 0
    cur_label = ""
    heading_label_re = re.compile(r"\b(S\d+|T\d+[:\-]S?\d+|B\d+)\b")
    bq_quote_re = re.compile(r'^>\s*["\u201c]([^"\u201d]{25,400})["\u201d]')
    inline_quote_re = re.compile(r'["\u201c]([^"\u201d]{35,320})["\u201d]')

    def _resolve_lbl(raw_lbl: str) -> str:
        if raw_lbl in label_to_id:
            return raw_lbl
        for sep in (":", "-"):
            if sep in raw_lbl:
                tail = raw_lbl.split(sep, 1)[1]
                if tail in label_to_id:
                    return tail
                if tail.isdigit() and f"S{tail}" in label_to_id:
                    return f"S{tail}"
        return ""

    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("|"):
            continue
        m = heading_label_re.search(s)
        if m:
            resolved = _resolve_lbl(m.group(1))
            if resolved:
                cur_label = resolved
        if not cur_label or cur_label not in label_to_id:
            continue
        qm = bq_quote_re.match(s)
        cands = [qm.group(1).strip()] if qm else [im.group(1).strip() for im in inline_quote_re.finditer(s)]
        for qtxt in cands[:2]:
            if len(qtxt.split()) < 5 or "http://" in qtxt or "https://" in qtxt:
                continue
            try:
                L.attach_quote(ledger_path, label_to_id[cur_label], qtxt, text)
                attached += 1
                break
            except SystemExit:
                pass
    return attached


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ledger", required=True, help="ledger file to create or extend")
    ap.add_argument("--append", action="store_true", help="keep existing entries instead of resetting")
    ap.add_argument("--map-out", help="write the pack-to-ledger map as JSON here")
    ap.add_argument("--matrix", help="optional synthesis-matrix.md to sync Origin Cluster IDs from")
    ap.add_argument("--harvest-quotes", action="store_true", help="attach verbatim > \"...\" pack quotes to ledger")
    ap.add_argument("packs", nargs="+", help="pack markdown files, in reading order")
    args = ap.parse_args(argv)

    ledger = Path(args.ledger).expanduser()
    if not args.append:
        L.save_ledger(ledger, {"version": L.SCHEMA_VERSION, "sources": []})

    out: list[dict[str, Any]] = []
    first_seen: dict[str, str] = {}
    harvested = 0
    for p in args.packs:
        path = Path(p).expanduser()
        if not path.is_file():
            print(f"error: no such pack: {path}", file=sys.stderr)
            return 2
        tag = path.stem.split("-")[0][:8]
        pack_label_to_id: dict[str, int] = {}
        for row in parse_pack(path):
            entry = L.add_sources(
                ledger,
                [row["url"]],
                title=row["title"] or None,
                read_status=row["read_status"] if row["read_status"] != "unknown" else None,
                voice=row["voice"] or None,
                date=row["date"] or None,
                origin_cluster=row["origin_cluster"] or None,
            )[0]
            label = row["label"]
            if label != "?":
                pack_label_to_id[label] = entry["id"]
            here = f"{path.name}:{label}"
            owner = first_seen.get(entry["url"], "")
            out.append(
                {
                    "pack": path.name,
                    "label": label,
                    "id": entry["id"],
                    "url": entry["url"],
                    "title": entry["title"],
                    "read_status": entry.get("read_status", "unknown"),
                    "voice": entry.get("voice", ""),
                    "origin_cluster": entry.get("origin_cluster", ""),
                    "first_seen": owner,
                }
            )
            first_seen.setdefault(entry["url"], here)
            st_tag = entry.get("read_status", "?")
            print(f"{tag}:{label:<8} -> [{entry['id']:>3}] ({st_tag:<15}) {entry['url']}")
        if args.harvest_quotes and pack_label_to_id:
            harvested += harvest_pack_quotes(ledger, path, pack_label_to_id)

    if not out:
        print("error: no table row with a URL parsed; check the table shape", file=sys.stderr)
        return 2

    synced = 0
    if args.matrix:
        synced = L.sync_clusters_from_matrix(ledger, Path(args.matrix).expanduser())

    total = len(L.load_ledger(ledger)["sources"])
    collapsed = sum(
        1 for r in out if r["first_seen"] and r["first_seen"] != f"{r['pack']}:{r['label']}"
    )
    extra = ""
    if synced:
        extra += f", {synced} cluster(s) synced from matrix"
    if harvested:
        extra += f", {harvested} verbatim quote(s) harvested"
    print(
        f"\n{len(out)} table rows, {total} distinct sources, "
        f"{collapsed} rows resolved onto an id an earlier pack already owned{extra}"
    )
    if args.map_out:
        Path(args.map_out).expanduser().write_text(
            json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"map written: {args.map_out}")
    by_id = {s["id"]: s for s in L.load_ledger(ledger).get("sources", [])}
    lookup_path = ledger.with_name(ledger.stem + "-lookup.txt")
    lookup_lines = []
    for r in out:
        src = by_id.get(r["id"], {})
        qs = src.get("evidence_quotes") or []
        q_snip = ""
        if qs:
            q0 = str(qs[0]).replace("\n", " ").strip()
            if len(q0) > 105:
                q0 = q0[:102] + "..."
            q_snip = f' | Q: "{q0}"'
        lookup_lines.append(
            f"{r['pack'].split('-')[0]}:{r['label']:<6} -> [{r['id']:>3}] ({r['read_status']:<15}) {r['title'][:82]}{q_snip}"
        )
    lookup_path.write_text("\n".join(lookup_lines) + "\n", encoding="utf-8")
    print(f"lookup written: {lookup_path} ({len(lookup_lines)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
