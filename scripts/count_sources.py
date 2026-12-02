#!/usr/bin/env python3
"""Count the sources a research run consulted, from its source pack files.

Each pack carries a markdown source table whose rows have a URL (bare URL,
angle-bracket URL, or markdown link [title](url)) and a read-status label.
Prints rows, distinct URLs, read-status split, and distinct origin clusters
(when Origin Cluster IDs such as O1, O2 appear in the table).

Usage:
    python3 count_sources.py research/T*.md
    python3 count_sources.py --json research/T*.md

Exit: 0 on success, 2 on usage error. This is a measurement, not a gate.
"""
import glob
import json
import re
import sys

MD_LINK = re.compile(r"\[[^\]]*\]\((https?://[^\s)]+)\)", re.I)
BARE_URL = re.compile(r"<?(https?://[^\s>|`'\"]+(?<!\)))>?", re.I)
SEP = re.compile(r"^[:\-\s]+$")
HEADER = re.compile(r"^(?:read[\s\-_]*status|status de leitura)\b", re.I)
CLUSTER = re.compile(r"^O\d+$")
TRAIL = ".,;:)]"


def extract_url(cell):
    """Extract a URL from a bare URL, <url>, or markdown link cell."""
    m = MD_LINK.search(cell)
    if m:
        return m.group(1).rstrip(TRAIL)
    m = BARE_URL.search(cell)
    if m:
        return m.group(1).rstrip(TRAIL)
    return ""


def classify(cell):
    """Map a read-status cell to read, verified_unread, discovery, or unknown."""
    s = cell.strip().strip("()[]*_`").strip().lower()
    if not s:
        return "unknown"
    if ("verified" in s and "not read" in s) or ("verificad" in s and "n\u00e3o lid" in s) or ("verificad" in s and "nao lid" in s):
        return "verified_unread"
    if s.startswith(("discovery", "descoberta", "somente descoberta")):
        return "discovery"
    if s.startswith(("read", "lido", "lida")):
        return "read"
    return "unknown"


def rows_in(path):
    """Yield (url, status, cluster) for every source-table row in one file."""
    in_fence = False
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if all(SEP.match(c) or not c for c in cells):
            continue
        url = ""
        for c in cells:
            u = extract_url(c)
            if u:
                url = u
                break
        status_cell = next((c for c in cells if classify(c) != "unknown"), "")
        if not url and HEADER.match(status_cell.strip("()[]*_` ")):
            continue
        if not url and not status_cell:
            continue
        cluster = next((c for c in cells if CLUSTER.match(c)), "")
        yield url, classify(status_cell), cluster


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
    args = [a for a in argv[1:] if not a.startswith("--")]
    as_json = "--json" in argv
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
        clusters = {cl for _, _, cl in triples if cl}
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
