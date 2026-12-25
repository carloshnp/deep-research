#!/usr/bin/env python3
"""Count the sources a research run consulted, from its source pack files.

Each pack carries a markdown source table whose rows have a URL (bare URL,
angle-bracket URL, or markdown link [title](url)) and a read-status label.
Ignores non-source data tables (rows without URLs). Prints rows, distinct URLs,
read-status split, and distinct origin clusters (from pack tables and optionally
from Phase 2 synthesis-matrix.md).

Usage:
    python3 count_sources.py research/T*.md
    python3 count_sources.py --json [--matrix research/synthesis-matrix.md] research/T*.md

Exit: 0 on success, 2 on usage error. This is a measurement, not a gate.
"""
import glob
import json
import re
import sys
from pathlib import Path

MD_LINK = re.compile(r"\[[^\]]*\]\((https?://(?:[^()\s]|\([^()]*\))+)\)", re.I)
BARE_URL = re.compile(r"<?(https?://[^\s>|`'\"]+)>?", re.I)
SEP = re.compile(r"^[:\-\s]+$")
CLUSTER = re.compile(r"\bO\d+\b")
TRAIL = ".,;:]"


def split_md_row(line):
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", inner)]


def extract_url(cell):
    """Extract a URL from a bare URL, <url>, or markdown link cell (preserving balanced parens)."""
    m = MD_LINK.search(cell)
    if m:
        url = m.group(1).strip()
        while url and url[-1] in TRAIL:
            url = url[:-1]
        return url
    m = BARE_URL.search(cell)
    if m:
        url = m.group(1).strip()
        while url and url[-1] in TRAIL:
            url = url[:-1]
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]
        return url
    return ""


def classify(cell):
    """Map a read-status cell to read, verified_unread, discovery, or unknown."""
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


def rows_in(path):
    """Yield (url, status, clusters_list) for every source-table row carrying a URL."""
    in_fence = False
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or not line.lstrip().startswith("|"):
            continue
        cells = split_md_row(line)
        if len(cells) < 2:
            continue
        if all(SEP.match(c) or not c for c in cells):
            continue
        url = ""
        for c in cells:
            u = extract_url(c)
            if u:
                url = u
                break
        # Ignore non-source data tables that carry no URL
        if not url:
            continue
        status_cell = next((c for c in cells if classify(c) != "unknown"), "")
        clusters = []
        for c in cells:
            if extract_url(c):
                continue
            for cl in CLUSTER.findall(c):
                if cl not in clusters:
                    clusters.append(cl)
        yield url, classify(status_cell), clusters


def clusters_in_matrix(matrix_path):
    found = set()
    p = Path(matrix_path)
    if not p.is_file():
        return found
    in_fence = False
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or not line.lstrip().startswith("|"):
            continue
        for cl in CLUSTER.findall(line):
            found.add(cl)
    return found


def norm(url):
    u = url.strip()
    if "#" in u:
        u = u.split("#", 1)[0]
    u = re.sub(r"^https?://(www\.)?", "", u.lower()).rstrip("/")
    return u


def main(argv):
    if any(a in ("-h", "--help") for a in argv[1:]):
        print(__doc__)
        return 0
    as_json = False
    matrix_path = None
    args = []
    it = iter(argv[1:])
    for a in it:
        if a == "--json":
            as_json = True
        elif a == "--matrix":
            matrix_path = next(it, None)
        elif a.startswith("--"):
            print(f"unknown option: {a}", file=sys.stderr)
            return 2
        else:
            args.append(a)
    if not args:
        print(__doc__)
        return 2
    paths = []
    for a in args:
        hits = sorted(glob.glob(a))
        paths.extend(hits or [a])

    per_file = {}
    all_urls = set()
    all_clusters = set()
    totals = {"read": 0, "verified_unread": 0, "discovery": 0, "unknown": 0}
    rows = no_url_total = 0

    for p in paths:
        try:
            triples = list(rows_in(p))
        except OSError as exc:
            print(f"cannot read {p}: {exc}", file=sys.stderr)
            return 2
        rows += len(triples)
        no_url_total += sum(1 for u, _, _ in triples if not u)
        urls = {norm(u) for u, _, _ in triples if u}
        clusters = {cl for _, _, cls in triples for cl in cls}
        all_urls |= urls
        all_clusters |= clusters
        counts = {"read": 0, "verified_unread": 0, "discovery": 0, "unknown": 0}
        for _, st, _ in triples:
            counts[st] += 1
            totals[st] += 1
        per_file[p] = {
            "rows": len(triples),
            "distinct_urls": len(urls),
            "origin_clusters": len(clusters),
            **counts,
        }

    if matrix_path:
        all_clusters |= clusters_in_matrix(matrix_path)

    result = {
        "files": len(paths),
        "rows": rows,
        "distinct_urls": len(all_urls),
        "distinct_origin_clusters": len(all_clusters),
        "rows_without_url": no_url_total,
        **totals,
        "per_file": per_file,
    }

    if as_json:
        print(json.dumps(result, indent=1))
        return 0

    width = max((len(p) for p in per_file), default=10)
    print(f"{'file':<{width}}  rows  urls  read  unread  disc")
    for p, v in per_file.items():
        print(
            f"{p:<{width}}  {v['rows']:>4}  {v['distinct_urls']:>4}  {v['read']:>4}  "
            f"{v['verified_unread']:>6}  {v['discovery']:>4}"
        )
    print()
    cluster_note = f" | origin clusters {len(all_clusters)}" if all_clusters else ""
    print(
        f"TOTAL rows {rows} | distinct URLs {len(all_urls)}{cluster_note} | "
        f"read {totals['read']} | verified unread {totals['verified_unread']} | "
        f"discovery only {totals['discovery']} | unlabelled {totals['unknown']}"
    )
    print("Quote the unit with the number: rows, distinct URLs and rows marked read are three")
    print("different counts about the same run.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
