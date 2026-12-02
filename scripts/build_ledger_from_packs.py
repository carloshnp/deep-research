#!/usr/bin/env python3
"""Register the source tables of N research packs into one citation ledger.

Children write packs whose sources sit in markdown tables, each row carrying a
label local to that pack (S1, S2, S10) and a URL (bare URL, <url>, or markdown
link [Title](url)). Ledger ids come from sources.py at registration time, so a
pack label is not a ledger id: duplicate URLs collapse onto one id. Register
first, inspect the map, then cite ledger ids.

Usage:
    build_ledger_from_packs.py --ledger OUT.json research/T1.md research/T2.md
    build_ledger_from_packs.py --ledger OUT.json --append --map-out map.json PACKS
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import sources as L  # noqa: E402

SEP = re.compile(r"^[:\-\s]+$")
MD_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", re.I)
BARE_URL = re.compile(r"<?(https?://[^\s>|`'\"]+(?<!\)))>?", re.I)
TRAIL = ".,);:]"


def _extract_cell_url(cell: str) -> tuple[str, str]:
    """Return (url, link_title) if the cell contains a markdown link or bare URL."""
    m = MD_LINK.search(cell)
    if m:
        return m.group(2).strip().rstrip(TRAIL), m.group(1).strip()
    m = BARE_URL.search(cell)
    if m:
        return m.group(1).strip().rstrip(TRAIL), ""
    return "", ""


def parse_pack(path: Path) -> list[tuple[str, str, str]]:
    """Return (label, url, title) per table row outside fenced code blocks."""
    rows: list[tuple[str, str, str]] = []
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 2 or all(SEP.match(c) or not c for c in cells):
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
            continue

        label = cells[0].strip() if url_idx > 0 else "?"
        if not label or len(label) > 32:
            label = "?"

        title = link_title
        if not title:
            # Prefer the next cell after URL if it looks like a title; else an earlier non-label cell.
            if url_idx + 1 < len(cells) and cells[url_idx + 1]:
                title = cells[url_idx + 1]
            elif url_idx > 1 and cells[1]:
                title = cells[1]

        rows.append((label, url, title.strip()))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ledger", required=True, help="ledger file to create or extend")
    ap.add_argument(
        "--append",
        action="store_true",
        help="keep existing entries instead of resetting the ledger",
    )
    ap.add_argument("--map-out", help="write the pack-to-ledger map as JSON here")
    ap.add_argument("packs", nargs="+", help="pack markdown files, in reading order")
    args = ap.parse_args(argv)

    ledger = Path(args.ledger).expanduser()
    if not args.append:
        L.save_ledger(ledger, {"version": L.SCHEMA_VERSION, "sources": []})

    out: list[dict] = []
    first_seen: dict[str, str] = {}
    for p in args.packs:
        path = Path(p).expanduser()
        if not path.is_file():
            print(f"error: no such pack: {path}", file=sys.stderr)
            return 2
        tag = path.stem.split("-")[0][:8]
        for label, url, title in parse_pack(path):
            entry = L.add_sources(ledger, [url], title=title or None)[0]
            here = f"{path.name}:{label}"
            owner = first_seen.get(entry["url"], "")
            out.append(
                {
                    "pack": path.name,
                    "label": label,
                    "id": entry["id"],
                    "url": entry["url"],
                    "title": entry["title"],
                    "first_seen": owner,
                }
            )
            first_seen.setdefault(entry["url"], here)
            print(f"{tag}:{label:<8} -> [{entry['id']:>3}]  {entry['url']}")

    if not out:
        print("error: no table row with a URL parsed; check the table shape", file=sys.stderr)
        return 2

    total = len(L.load_ledger(ledger)["sources"])
    collapsed = sum(
        1 for r in out if r["first_seen"] and r["first_seen"] != f"{r['pack']}:{r['label']}"
    )
    print(
        f"\n{len(out)} table rows, {total} distinct sources, "
        f"{collapsed} rows resolved onto an id an earlier pack already owned"
    )
    if args.map_out:
        Path(args.map_out).expanduser().write_text(
            json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"map written: {args.map_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
