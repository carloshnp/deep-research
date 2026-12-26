#!/usr/bin/env python3
"""Unified Phase 4 release gate: optional Deep assembly, cleanup, style, citation render/verify, counts, and SHA-256 provenance.

Runs the entire deterministic Phase 4 release sequence in one command with error-first
actionable output and optional automatic provenance sidecar generation.

Usage:
    python3 build_and_gate.py --report outputs/<slug>.md --lang en|pt
                              [--ledger research/ledger.json]
                              [--matrix research/synthesis-matrix.md]
                              [--packs research/T*.md]
                              [--plans plans/sections.md]
                              [--tier standard|deep] [--mode scoping|comparative|causal|mlr]
                              [--evidence] [--min-coverage 0.5]
                              [--write-provenance outputs/<slug>.provenance.md]
                              [--assemble --title "Report Title" --intro outputs/sections/00-intro.md]
Exit: 0 all gates passed, 1 defects found, 2 usage error.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import io
import json
import re
import subprocess
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import check_plan as CP  # noqa: E402
import check_report_style as CRS  # noqa: E402
import count_sources as CS  # noqa: E402
import post_write_cleanup as PWC  # noqa: E402
import sources as S  # noqa: E402


def _demote_inner_h3(text: str) -> str:
    """Demote inner ### headings to #### outside fenced code blocks."""
    out = []
    in_fence = False
    first_heading_seen = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence and line.startswith("### "):
            if not first_heading_seen:
                first_heading_seen = True
                out.append(line)
            else:
                out.append("#" + line)
            continue
        out.append(line)
    return "\n".join(out)


def assemble_deep(report_path: Path, title: str, plan_paths: list[Path], intro_path: Path | None, followup_path: Path | None) -> list[tuple[int, int, str]]:
    """Mechanically assemble Deep subsection files from frozen plans, returning line->file map."""
    parts: list[tuple[str, str]] = [("header", f"# {title}\n")]
    if intro_path and intro_path.is_file():
        parts.append((str(intro_path), intro_path.read_text(encoding="utf-8").strip() + "\n"))

    for pp in plan_paths:
        txt = pp.read_text(encoding="utf-8")
        m_title = re.search(r"^\s*[-*]\s*\*\*title:?\*\*\s*:?\s*(.+)$", txt, re.M | re.I)
        m_id = re.search(r"^\s*[-*]\s*\*\*id:?\*\*\s*:?\s*(\S+)$", txt, re.M | re.I)
        if m_title:
            sec_id = (m_id.group(1).lstrip("0") or "1") if m_id else ""
            sec_hdr = f"## {sec_id}. {m_title.group(1).strip()}" if sec_id else f"## {m_title.group(1).strip()}"
            parts.append((str(pp), sec_hdr + "\n"))
        for cid, fields, _ in CP.entries(txt):
            fpath = Path(fields.get("file", "").strip().strip("`"))
            if fpath.is_file():
                body = _demote_inner_h3(fpath.read_text(encoding="utf-8").strip())
                parts.append((str(fpath), body + "\n"))

    if followup_path and followup_path.is_file():
        parts.append((str(followup_path), followup_path.read_text(encoding="utf-8").strip() + "\n"))

    line_map: list[tuple[int, int, str]] = []
    chunks: list[str] = []
    cur_line = 1
    for src_name, content in parts:
        n_lines = content.count("\n")
        line_map.append((cur_line, cur_line + n_lines, src_name))
        chunks.append(content)
        cur_line += n_lines + 1
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(chunks).rstrip() + "\n", encoding="utf-8")
    return line_map


def _map_line(line_no: int, line_map: list[tuple[int, int, str]], default_file: str) -> str:
    for lo, hi, fname in line_map:
        if lo <= line_no <= hi:
            return f"{fname} (assembled L{line_no}, local ~L{max(1, line_no - lo + 1)})"
    return f"{default_file}:{line_no}"


def _lexical_body_words(prose_body: str) -> int:
    """Count lexical words excluding fenced blocks, closing Suggested PDFs list, and pure Markdown delimiters (|, :---, >, #)."""
    no_fence = re.sub(r"```.*?```", "", prose_body, flags=re.S)
    m_sug = re.search(r"(?im)^##\s+(?:Suggested\s+PDFs|Sugest[õo]es\s+de\s+leitura)\b", no_fence)
    if m_sug:
        no_fence = no_fence[: m_sug.start()]
    return sum(1 for w in no_fence.split() if not re.fullmatch(r"[|\-:>#*$`]+", w))


def _write_provenance(
    prov_path: Path,
    report_path: Path,
    tier: str,
    mode: str,
    lang: str,
    count_data: dict | None,
    ledger_sources: list[dict],
    cited_count: int,
    planned_words: int,
    actual_body_words: int,
    prose_quotes_count: int,
    status_label: str,
) -> None:
    raw_bytes = report_path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    led_read = sum(1 for s in ledger_sources if s.get("read_status") == "read")
    led_unread = sum(1 for s in ledger_sources if s.get("read_status") == "verified_unread")
    led_disc = sum(1 for s in ledger_sources if s.get("read_status") == "discovery")
    led_unk = len(ledger_sources) - led_read - led_unread - led_disc
    led_clusters = len({s.get("origin_cluster") for s in ledger_sources if s.get("origin_cluster")})
    quoted = sum(1 for s in ledger_sources if s.get("quotes"))

    lines = [
        f"# Provenance: {report_path.stem}",
        "",
        f"- **Date:** {time.strftime('%Y-%m-%d')}",
        f"- **Depth Tier:** `{tier}`",
        f"- **Research Mode:** `{mode}`",
        f"- **Language:** `{lang}`",
        f"- **Verification Status:** `{status_label}`",
        f"- **Primary Report:** `{report_path}`",
        f"- **Final Byte Count:** {len(raw_bytes)}",
        f"- **SHA-256:** `{sha}`",
    ]
    if planned_words > 0:
        ratio = actual_body_words / planned_words
        lines.append(
            f"- **Word Budget Calibration:** planned={planned_words} words, actual_body={actual_body_words} words ({ratio:.2f}x)"
        )
    else:
        lines.append(f"- **Actual Body Words:** {actual_body_words}")
    if count_data:
        lines.extend([
            "",
            "## Pack Row Counts (Non-Deduplicated Rows via `count_sources.py`)",
            f"- **Pack files:** {count_data['files']}",
            f"- **Source table rows:** {count_data['rows']} (read={count_data['read']}, verified_unread={count_data['verified_unread']}, discovery_only={count_data['discovery']}, unlabelled={count_data['unknown']})",
            f"- **Distinct canonical URLs across packs:** {count_data['distinct_urls']}",
            f"- **Distinct Origin Clusters (packs + matrix):** {max(count_data['distinct_origin_clusters'], led_clusters)}",
        ])
    lines.extend([
        "",
        "## Distinct Canonical URL Ledger Summary (Deduplicated)",
        f"- **Distinct sources in ledger:** {len(ledger_sources)} (read={led_read}, verified_unread={led_unread}, discovery_only={led_disc}, unlabelled={led_unk})",
        f"- **Distinct sources cited in report:** {cited_count}",
        f"- **Ledger sources with harvested verbatim quotes:** {quoted}",
        f"- **Cited verbatim quotes embedded in report prose:** {prose_quotes_count}",
    ])
    prov_path.parent.mkdir(parents=True, exist_ok=True)
    prov_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _run_section_gate(sec_path: Path, lang: str, ledger_path: Path | None, allow_unread: bool) -> int:
    """Fast single-subsection gate for Deep-tier parallel section writers."""
    if not sec_path.is_file():
        print(f"=== SECTION GATE FAILED: file not found: {sec_path} ===")
        return 1
    errors: list[str] = []
    warnings: list[str] = []
    # 1. Clean dashes/sci/currency in-place
    orig = sec_path.read_text(encoding="utf-8")
    cleaned, _ = PWC.clean(orig, lang)
    if cleaned != orig:
        sec_path.write_text(cleaned, encoding="utf-8")
    # 2. Section style check with inline LINE excerpts
    buf = io.StringIO()
    with redirect_stdout(buf):
        CRS.check_section(str(sec_path), lang)
    raw_lines = sec_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for ln in buf.getvalue().splitlines():
        if ln.startswith("ERROR line "):
            m = re.match(r"ERROR line (\d+): (.+)", ln)
            if m:
                lno = int(m.group(1))
                msg = m.group(2)
                loc = f"{sec_path}:{lno}" if lno > 0 else str(sec_path)
                excerpt = ""
                if 1 <= lno <= len(raw_lines):
                    sn = raw_lines[lno - 1].strip()
                    excerpt = f"\n      LINE: {sn[:157] + '...' if len(sn) > 160 else sn}"
                errors.append(f"[style] -> FIX IN {loc}: {msg}{excerpt}")
            else:
                errors.append(f"[style] {ln}")
        elif ln.startswith("WARN "):
            warnings.append(f"[style] {ln}")
    # 3. Check citations against ledger (dangling / unread / discovery-only)
    if ledger_path and ledger_path.is_file():
        srcs = S.load_ledger(ledger_path).get("sources", [])
        by_id = {s["id"]: s for s in srcs}
        known = set(by_id)
        txt = sec_path.read_text(encoding="utf-8", errors="replace")
        # Raw numeric [n] citations outside code blocks
        body_nf = re.sub(r"```.*?```", "", txt, flags=re.S)
        raw_ids = sorted({int(x) for x in re.findall(r"(?<![\[!])\[(\d{1,4})\](?!\()", body_nf)})
        for cid in raw_ids:
            if cid not in known:
                errors.append(f"[cite] -> FIX IN {sec_path}: dangling citation [{cid}] not in ledger")
            else:
                st = (by_id[cid].get("read_status") or "").lower()
                if st == "discovery-only":
                    errors.append(f"[cite] -> FIX IN {sec_path}: cited discovery-only source [{cid}]")
                elif st == "verified_unread" and not allow_unread:
                    errors.append(f"[cite] -> FIX IN {sec_path}: cited unread source [{cid}] (read_status=verified_unread)")
    if errors:
        print(f"=== SECTION GATE FAILED: {len(errors)} ERROR(S) (fix ONLY listed lines; NEVER rewrite whole file) ===")
        for e in errors[:25]:
            print(f"  {e}")
        return 1
    words = len(re.sub(r"```.*?```", "", sec_path.read_text(encoding="utf-8", errors="replace"), flags=re.S).split())
    print(f"=== SECTION GATE PASSED — STOP IMMEDIATELY ({sec_path}, {words} words, {len(warnings)} warnings) ===")
    for w in warnings[:5]:
        print(f"  {w}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report", help="path to assembled report markdown (required unless --section is set)")
    ap.add_argument("--section", help="fast single-subsection gate mode for Deep-tier parallel writers")
    ap.add_argument("--lang", choices=["en", "pt"], default="en")
    ap.add_argument("--ledger", help="path to citation ledger JSON (defaults to research/ledger.json)")
    ap.add_argument("--matrix", help="optional path to research/synthesis-matrix.md for cluster sync")
    ap.add_argument("--packs", nargs="*", help="source pack paths/globs (default: research/T*.md if present)")
    ap.add_argument("--plans", nargs="*", help="plan files to validate (default: plans/*.md if present)")
    ap.add_argument("--tier", choices=["scout", "standard", "deep"], default="standard")
    ap.add_argument("--mode", choices=["scoping", "comparative", "causal", "mlr"], default="comparative")
    ap.add_argument("--style", choices=["markdown", "evidence", "plain", "footnotes"], default="markdown")
    ap.add_argument("--evidence", action="store_true", help="require verbatim quotes per cited source")
    ap.add_argument("--min-coverage", type=float, help="required cited-sentence share")
    ap.add_argument("--allow-unread", action="store_true", help="downgrade verified_unread citations to warnings")
    ap.add_argument("--write-provenance", help="write verified provenance sidecar to this path after passing")
    ap.add_argument("--assemble", action="store_true", help="mechanically assemble Deep subsections from plans")
    ap.add_argument("--title", default="Research Report", help="H1 title for --assemble")
    ap.add_argument("--intro", help="optional intro fragment for --assemble")
    ap.add_argument("--followup", help="optional follow-up list fragment placed above Sources for --assemble")
    args = ap.parse_args(argv)

    ledger_path = S.resolve_ledger_path(args.ledger)
    if args.section:
        return _run_section_gate(Path(args.section), args.lang, ledger_path, args.allow_unread)
    if not args.report:
        ap.error("--report is required unless --section is specified")
    report_path = Path(args.report)
    matrix_path = Path(args.matrix) if args.matrix else (Path("research/synthesis-matrix.md") if Path("research/synthesis-matrix.md").is_file() else None)

    plan_paths: list[Path] = []
    if args.plans:
        for p in args.plans:
            hits = sorted(glob.glob(p))
            plan_paths.extend(Path(h) for h in (hits or [p]))
    elif args.tier in ("standard", "deep") and Path("plans").is_dir():
        plan_paths = sorted(Path("plans").glob("*.md"))

    pack_paths: list[str] = []
    if args.packs:
        for p in args.packs:
            hits = sorted(glob.glob(p))
            pack_paths.extend(hits or [p])
    elif Path("research").is_dir():
        pack_paths = sorted(glob.glob("research/T*.md"))

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Plan check (if standard/deep and plans present)
    if args.tier in ("standard", "deep") and plan_paths:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc_p = CP.main(["--tier", args.tier, "--mode", args.mode] + [str(p) for p in plan_paths])
        if rc_p != 0:
            errors.append("[check_plan] " + buf.getvalue().strip())

    # 2. Optional Deep assembly
    line_map: list[tuple[int, int, str]] = []
    if args.assemble:
        if not plan_paths:
            errors.append("[assemble] --assemble requires plan files under plans/")
        else:
            line_map = assemble_deep(
                report_path,
                args.title,
                plan_paths,
                Path(args.intro) if args.intro else None,
                Path(args.followup) if args.followup else None,
            )

    if not report_path.is_file():
        print(f"FAIL: report not found: {report_path}", file=sys.stderr)
        return 1

    # 3. Sync Origin Clusters from synthesis-matrix.md into ledger (if both exist)
    if matrix_path and matrix_path.is_file() and ledger_path.is_file():
        S.sync_clusters_from_matrix(ledger_path, matrix_path)

    # 4. Cleanup dashes & sci-notation (before style & before Sources render)
    buf_clean = io.StringIO()
    with redirect_stdout(buf_clean):
        PWC.main(["post_write_cleanup.py", "--lang", args.lang, str(report_path)])

    # 5. Render Sources block mechanically (if ledger exists)
    sources_list: list[dict] = []
    if ledger_path.is_file():
        sources_list = sorted(S.load_ledger(ledger_path)["sources"], key=lambda s: s["id"])
        render_style = "evidence" if args.evidence else args.style
        r_ren = subprocess.run(
            [sys.executable, str(HERE / "sources.py"), "--ledger", str(ledger_path),
             "render", "--style", render_style, "--replace-in", str(report_path)],
            capture_output=True, text=True,
        )
        if r_ren.returncode != 0:
            errors.append(f"[sources.render] {(r_ren.stderr or r_ren.stdout).strip()}")
    else:
        errors.append(f"[ledger] missing ledger file: {ledger_path}")

    # 6. Report style gate (error-first with -> FIX IN routing + inline offending line excerpts!)
    need_wc = args.mode in ("comparative", "causal", "mlr") and args.tier in ("standard", "deep")
    buf_style = io.StringIO()
    with redirect_stdout(buf_style):
        rc_style = CRS.check(str(report_path), args.lang, require_worked_case=need_wc)
    raw_report_lines = report_path.read_text(encoding="utf-8", errors="replace").splitlines()
    style_lines = buf_style.getvalue().splitlines()
    for ln in style_lines:
        if ln.startswith("ERROR line "):
            m = re.match(r"ERROR line (\d+): (.+)", ln)
            if m:
                lno = int(m.group(1))
                msg = m.group(2)
                loc = _map_line(lno, line_map, str(report_path)) if lno > 0 else str(report_path)
                excerpt = ""
                if 1 <= lno <= len(raw_report_lines):
                    raw_snip = raw_report_lines[lno - 1].strip()
                    if len(raw_snip) > 160:
                        raw_snip = raw_snip[:157] + "..."
                    excerpt = f"\n      LINE: {raw_snip}"
                elif lno == 0 and "too many long sentences" in msg:
                    # Inline up to 20 offending long-sentence line previews so zero ad-hoc python or rewrite is needed
                    hit_nums = [int(x) for x in re.findall(r"L(\d+)\(\d+w\)", msg)][:20]
                    previews = []
                    for hn in hit_nums:
                        if 1 <= hn <= len(raw_report_lines):
                            sn = raw_report_lines[hn - 1].strip()
                            if len(sn) > 130:
                                sn = sn[:127] + "..."
                            previews.append(f"\n      L{hn}: {sn}")
                    excerpt = "".join(previews)
                errors.append(f"[style] -> FIX IN {loc}: {msg}{excerpt}")
            else:
                errors.append(f"[style] {ln}")
        elif ln.startswith("WARN "):
            warnings.append(f"[style] {ln}")

    # 6b. Check body-word drift vs frozen plan budget (if plans/sections.md or --plans exists)
    plan_sum_words = 0
    cand_plans = list(args.plans) if getattr(args, "plans", None) else (["plans/sections.md"] if Path("plans/sections.md").is_file() else [])
    for pf in cand_plans:
        pp = Path(pf)
        if pp.is_file():
            for bm in re.finditer(r"^\s*-\s+\*\*budget:\*\*\s+(\d+)", pp.read_text(encoding="utf-8", errors="replace"), re.M):
                plan_sum_words += int(bm.group(1))
    if plan_sum_words > 0:
        prose_only, _ = S._split_draft(report_path.read_text(encoding="utf-8", errors="replace"))
        body_no_fence = re.sub(r"```.*?```", "", prose_only, flags=re.S)
        body_w = _lexical_body_words(prose_only)
        ratio = body_w / plan_sum_words
        if ratio > 1.25:
            # Show top 3 largest H2 sections so overruns are immediately actionable
            sec_parts = re.split(r"(?m)^(?=## )", body_no_fence)
            sec_sizes = []
            for sp in sec_parts:
                if sp.startswith("## "):
                    hdr = sp.splitlines()[0].strip()[:36]
                    sec_sizes.append((len(sp.split()), hdr))
            sec_sizes.sort(reverse=True)
            top3 = ", ".join(f"{h!r}({w}w)" for w, h in sec_sizes[:3])
            warnings.append(
                f"[budget] body prose is {body_w}w vs frozen plan sum {plan_sum_words}w ({ratio:.2f}x > 1.25x); largest: {top3}"
            )
        elif ratio < 0.70:
            warnings.append(
                f"[budget] body prose is {body_w}w vs frozen plan sum {plan_sum_words}w ({ratio:.2f}x < 0.70x): check for thin sections"
            )

    # 7. Citation verify gate
    cited_count = 0
    if sources_list:
        rc_ver, ver_errs, ver_warns = S.verify_draft(
            report_path,
            sources_list,
            min_coverage=args.min_coverage,
            require_evidence=args.evidence,
            allow_unread=args.allow_unread,
        )
        for e in ver_errs:
            errors.append(f"[sources.verify] {e}")
        for w in ver_warns:
            warnings.append(f"[sources.verify] {w}")
        prose, _ = S._split_draft(report_path.read_text(encoding="utf-8"))
        cited_count = len(set(S._extract_cites(prose, {s["id"] for s in sources_list})))

    # 8. Source counts
    count_data = None
    if pack_paths:
        cmd_cs = [sys.executable, str(HERE / "count_sources.py"), "--json"]
        if matrix_path and matrix_path.is_file():
            cmd_cs.extend(["--matrix", str(matrix_path)])
        cmd_cs.extend(pack_paths)
        r_cs = subprocess.run(cmd_cs, capture_output=True, text=True)
        if r_cs.returncode == 0:
            try:
                count_data = json.loads(r_cs.stdout)
            except Exception:
                pass

    # Print ERROR-FIRST compact summary
    if errors:
        print(f"=== RELEASE GATE FAILED: {len(errors)} ERROR(S) (fix ONLY listed lines; NEVER rewrite whole files) ===")
        for e in errors[:25]:
            print("  " + e)
        if len(errors) > 25:
            print(f"  ... ({len(errors) - 25} more errors)")
        if warnings:
            print(f"--- {len(warnings)} warning(s) (showing first 5) ---")
            for w in warnings[:5]:
                print("  " + w)
        return 1

    # Write provenance sidecar if requested (strictly AFTER last edit/render!)
    sha = hashlib.sha256(report_path.read_bytes()).hexdigest()
    nbytes = report_path.stat().st_size
    prose_body, _ = S._split_draft(report_path.read_text(encoding="utf-8"))
    prose_no_fence = re.sub(r"```.*?```", "", prose_body, flags=re.S)
    actual_body_words = _lexical_body_words(prose_body)
    prose_quotes_count = len(
        re.findall(r'["\u201c][^"\u201d\n]{15,280}["\u201d][^"\u201c\u201d.\n]{0,30}\[\d+\]', prose_no_fence)
    )
    planned_words = 0
    for pp in plan_paths:
        if pp.is_file():
            for _, flds, _ in CP.entries(pp.read_text(encoding="utf-8")):
                bm = re.match(r"^(\d+)", flds.get("budget", ""))
                if bm:
                    planned_words += int(bm.group(1))
    if planned_words > 0 and actual_body_words > planned_words * 1.30:
        warnings.append(
            f"[budget] actual body {actual_body_words}w exceeds frozen plan sum {planned_words}w by "
            f"+{(actual_body_words / planned_words - 1) * 100:.0f}% (calibrate card budgets honestly in plans/)"
        )
    if args.write_provenance:
        _write_provenance(
            Path(args.write_provenance),
            report_path,
            args.tier,
            args.mode,
            args.lang,
            count_data,
            sources_list,
            cited_count,
            planned_words,
            actual_body_words,
            prose_quotes_count,
            "PASS" if not warnings else "PASS WITH NOTES",
        )

    print(f"=== ALL GATES PASSED — STOP IMMEDIATELY (do NOT rewrite passing files) ===")
    print(f"report={report_path} bytes={nbytes} sha256={sha}")
    if count_data:
        print(
            f"sources: rows={count_data['rows']} urls={count_data['distinct_urls']} "
            f"clusters={count_data['distinct_origin_clusters']} read={count_data['read']} "
            f"unread={count_data['verified_unread']} disc={count_data['discovery']} cited={cited_count}"
        )
    if args.write_provenance:
        print(f"provenance written: {args.write_provenance}")
    if warnings:
        print(f"warnings ({len(warnings)}, first 5):")
        for w in warnings[:5]:
            print("  " + w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
