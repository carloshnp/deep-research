#!/usr/bin/env python3
"""Phase 0-1 source pack validator: verifies pack tables, canonical URLs, read-status, and voice tags.

Usage:
    python3 check_packs.py research/T*.md
Exit: 0 all packs valid, 1 defects found, 2 usage error.
"""
from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import build_ledger_from_packs as BL  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("packs", nargs="+", help="source pack markdown files (e.g. research/T*.md)")
    ap.add_argument("--max-unlabelled", type=int, default=0, help="max allowed unlabelled read-status rows (default 0)")
    args = ap.parse_args(argv)

    paths: list[Path] = []
    for a in args.packs:
        hits = sorted(glob.glob(a))
        paths.extend(Path(h) for h in (hits or [a]))

    errors: list[str] = []
    warnings: list[str] = []
    total_rows = total_read = total_unread = total_disc = total_unk = 0

    for p in paths:
        if not p.is_file():
            errors.append(f"{p}: file not found")
            continue
        rows = BL.parse_pack(p)
        if not rows:
            errors.append(f"{p}: no valid source-table rows with URLs found")
            continue
        unk = sum(1 for r in rows if r["read_status"] == "unknown")
        rd = sum(1 for r in rows if r["read_status"] == "read")
        unr = sum(1 for r in rows if r["read_status"] == "verified_unread")
        dsc = sum(1 for r in rows if r["read_status"] == "discovery")
        no_title = sum(1 for r in rows if not r["title"])
        no_voice = sum(1 for r in rows if not r["voice"])
        total_rows += len(rows)
        total_read += rd
        total_unread += unr
        total_disc += dsc
        total_unk += unk
        if unk > args.max_unlabelled:
            errors.append(f"{p}: {unk} source row(s) missing explicit read-status label ((read), verified unread, or discovery-only)")
        if rd == 0:
            errors.append(f"{p}: 0 sources marked (read); every pack must contain at least one read source")
        if no_title:
            warnings.append(f"{p}: {no_title} row(s) missing clean title")
        if no_voice:
            warnings.append(f"{p}: {no_voice} row(s) missing voice tag (formal/grey-*)")

    for e in errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARN: {w}")
    print(
        f"-- packs={len(paths)} rows={total_rows} read={total_read} unread={total_unread} "
        f"disc={total_disc} unlabelled={total_unk} errors={len(errors)} warnings={len(warnings)} --"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
