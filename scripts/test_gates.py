#!/usr/bin/env python3
"""Self-test suite for deep-research v1.0.0 gates, scripts, and skill integrity.

Run with:
    python3 -B -S scripts/test_gates.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
PYTHON = sys.executable


def run_script(name: str, *args: str, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [PYTHON, "-B", "-S", str(SCRIPTS_DIR / name), *args],
        capture_output=True,
        text=True,
        env=env,
    )


VALID_CARD = """# Analytic Section Plan: demo 1

### 1.1 KV cache quantization on 24 GB GPUs

- **question:** Does 4-bit KV quantization prevent OOM better than weight shrinking at 32k context?
- **claim:** At concurrency >= 4 and 32k context, 4-bit KV quantization prevents OOM more effectively than shrinking weights from Q6_K to Q4_K_M.
- **warrant:** Weights stay fixed while KV memory grows linearly with batch size and active tokens.
- **evidence:** [1] official formula (grey-official, WoE High) and [2] independent benchmark (grey-independent, WoE High, O2).
- **rebuttal:** At batch 1 under 8k context, KV stays below 1.5 GB so weight precision dominates VRAM headroom.
- **confidence:** high (CERQual: reproducible independent benchmarks match exact formula; falsifier: MLA cuts KV 4x).
- **worked_case:** Qwen2.5-14B on 24 GB VRAM: 4x32k FP16 KV uses 24.6 GB (OOM) vs Q4_0 KV at 6.9 GB (fits).
- **boundary:** Excludes multi-GPU tensor parallelism (covered in 1.2).
- **budget:** 450
- **file:** outputs/sections/subsections/1.1-kv-quant.md
"""


class TestCheckPlan(unittest.TestCase):
    def test_valid_deep_and_standard(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sections.md"
            p.write_text(VALID_CARD, encoding="utf-8")
            r_deep = run_script("check_plan.py", "--tier", "deep", "--mode", "comparative", str(p))
            self.assertEqual(r_deep.returncode, 0, r_deep.stdout + r_deep.stderr)
            r_std = run_script("check_plan.py", "--tier", "standard", "--mode", "comparative", str(p))
            self.assertEqual(r_std.returncode, 0, r_std.stdout + r_std.stderr)

    def test_blank_template_fails(self):
        tpl = SKILL_ROOT / "templates" / "template-analytic-card.md"
        r = run_script("check_plan.py", str(tpl))
        self.assertEqual(r.returncode, 1)
        self.assertIn("unedited template", r.stdout)

    def test_legacy_pedagogical_card_fails(self):
        legacy = """### 1.1 Old style
- **question:** Why does X work?
- **reader:** Knows Y.
- **entry:** Section 0.1.
- **point:** X works because Z.
- **chain:** A then B.
- **principle:** Conservation law.
- **instance:** 10 kg sample.
- **limit:** Fails above 500 C.
- **budget:** 400
- **boundary:** Excludes W.
- **source:** research/pack.md
- **file:** outputs/1.1.md
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "legacy.md"
            p.write_text(legacy, encoding="utf-8")
            r = run_script("check_plan.py", str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("retired pedagogical field", r.stdout)

    def test_all_none_rebuttal_fails(self):
        no_reb = VALID_CARD.replace(
            "- **rebuttal:** At batch 1 under 8k context, KV stays below 1.5 GB so weight precision dominates VRAM headroom.",
            "- **rebuttal:** none: purely descriptive section",
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "noreb.md"
            p.write_text(no_reb, encoding="utf-8")
            r = run_script("check_plan.py", "--tier", "standard", str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("rebuttal='none'", r.stdout)

    def test_comparative_requires_worked_case(self):
        no_wc = VALID_CARD.replace(
            "- **worked_case:** Qwen2.5-14B on 24 GB VRAM: 4x32k FP16 KV uses 24.6 GB (OOM) vs Q4_0 KV at 6.9 GB (fits).",
            "- **worked_case:** none: qualitative summary only",
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "nowc.md"
            p.write_text(no_wc, encoding="utf-8")
            r_scoping = run_script("check_plan.py", "--tier", "standard", "--mode", "scoping", str(p))
            self.assertEqual(r_scoping.returncode, 0, r_scoping.stdout)
            r_comp = run_script("check_plan.py", "--tier", "standard", "--mode", "comparative", str(p))
            self.assertEqual(r_comp.returncode, 1)
            self.assertIn("worked_case='none'", r_comp.stdout)

    def test_uncalibrated_confidence_and_budget_bounds(self):
        bad = VALID_CARD.replace(
            "- **confidence:** high (CERQual: reproducible independent benchmarks match exact formula; falsifier: MLA cuts KV 4x).",
            "- **confidence:** high",
        ).replace("- **budget:** 450", "- **budget:** 180")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.md"
            p.write_text(bad, encoding="utf-8")
            r = run_script("check_plan.py", "--tier", "deep", str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("confidence must start with", r.stdout)
            self.assertIn("outside 250 to 1200", r.stdout)

    def test_bare_none_rejected_in_rebuttal_and_worked_case(self):
        bad = VALID_CARD.replace(
            "- **rebuttal:** At batch 1 under 8k context, KV stays below 1.5 GB so weight precision dominates VRAM headroom.",
            "- **rebuttal:** none",
        ).replace(
            "- **worked_case:** Qwen2.5-14B on 24 GB VRAM: 4x32k FP16 KV uses 24.6 GB (OOM) vs Q4_0 KV at 6.9 GB (fits).",
            "- **worked_case:** none",
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bare_none.md"
            p.write_text(bad, encoding="utf-8")
            r = run_script("check_plan.py", "--tier", "standard", str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("bare 'none' in rebuttal", r.stdout)
            self.assertIn("bare 'none' in worked_case", r.stdout)


class TestCheckReportStyle(unittest.TestCase):
    def test_valid_en_all_checks_ran_and_subagent_domain_topic(self):
        report = """# Designing Reliable AI Subagent Architectures

Written on 2026-11-24. All verification checks ran and passed against primary documentation and independent benchmarks.

## Bottom Line

Multi-agent orchestration with specialized subagents improves recall on decomposed tasks when each subagent owns a disjoint output contract [1]. Confidence in this finding is moderate because published benchmarks use small task suites.

```yaml
Status: running
Confidence: 0.91
```

## Sources

[1] https://example.com/paper - Paper with — dash in title
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "report_en.md"
            p.write_text(report, encoding="utf-8")
            r = run_script("check_report_style.py", str(p), "--lang", "en")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_valid_pt_report_with_accents_and_abbreviations(self):
        report = """# Arquiteturas de Busca Semantica em 2026

Escrito em 2026-11-24. Todas as verificações foram executadas com revisão independente de citações e recomputação dos custos.

## Síntese

Segundo Popay et al. a contagem ingênua de fontes distorce a síntese. Índices híbridos superam busca vetorial pura em consultas com códigos de erro exatos [1]. A confiança nessa conclusão é alta porque três benchmarks independentes convergem.

## Fontes

[1] https://example.com/pt - Benchmark Hibrido
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "report_pt.md"
            p.write_text(report, encoding="utf-8")
            r = run_script("check_report_style.py", str(p), "--lang", "pt")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_catches_process_leak_label_dash_and_long_para(self):
        long_para = " ".join(["word"] * 185) + "."
        bad = f"""# First Title

# Second Title

Written today. One check was skipped because the API was offline.

Status: draft
This references S2.1 from wave 2 and the verifier subagent BRIEFING — with an em dash.

{long_para}
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.md"
            p.write_text(bad, encoding="utf-8")
            r = run_script("check_report_style.py", str(p), "--lang", "en")
            self.assertEqual(r.returncode, 1)
            for needle in [
                "second level-1 heading",
                "label line: Status:",
                "internal section ID: S2.1",
                "wave/onda N",
                "orchestration subagent role",
                "BRIEFING",
                "em or en dash",
                "paragraph of 185 words",
            ]:
                self.assertIn(needle, r.stdout)


class TestSourcesAndPacks(unittest.TestCase):
    def test_count_sources_markdown_links_parentheses_and_clusters(self):
        pack1 = """| ID | URL | Title | Voice | Cluster | Read Status |
|:---|:---|:---|:---|:---|:---|
| S1 | [Primary Paper](https://example.com/paper) | Primary Paper | formal | O1 | (read) |
| S2 | https://example.com/docs/ | Official Docs | grey-official | O2 | (lido) |
| S3 | <https://example.com/paywall> | Closed PDF | formal | O3 | (verified, not read in full) |
| S4 | [Snippet](https://example.com/blog) | Blog | grey-practitioner | O1 | discovery-only |
"""
        pack2 = """| ID | Source | Voice | Cluster | Status de leitura |
|:---|:---|:---|:---|:---|
| S1 | [Duplicate Paper](https://www.example.com/paper/) | formal | O1 | (read) |
| S2 | https://example.com/audit | grey-independent | O4 | (verificado, não lido) |
"""
        with tempfile.TemporaryDirectory() as td:
            p1, p2 = Path(td) / "T1.md", Path(td) / "T2.md"
            p1.write_text(pack1, encoding="utf-8")
            p2.write_text(pack2, encoding="utf-8")
            r = run_script("count_sources.py", "--json", str(p1), str(p2))
            self.assertEqual(r.returncode, 0, r.stderr)
            data = json.loads(r.stdout)
            self.assertEqual(data["rows"], 6)
            self.assertEqual(data["distinct_urls"], 5)
            self.assertEqual(data["distinct_origin_clusters"], 4)
            self.assertEqual(data["read"], 3)
            self.assertEqual(data["verified_unread"], 2)
            self.assertEqual(data["discovery"], 1)

    def test_build_ledger_from_packs_and_sources_end_to_end(self):
        pack1 = """| ID | URL | Title | Read Status |
|:---|:---|:---|:---|
| S1 | [Alpha Study](https://example.com/alpha) | Alpha Study | (read) |
| S2 | https://example.com/beta | Beta Spec | (read) |
"""
        pack2 = """| ID | URL | Title | Read Status |
|:---|:---|:---|:---|
| S1 | https://example.com/alpha/ | Alpha Duplicate | (read) |
"""
        with tempfile.TemporaryDirectory() as td:
            t1, t2 = Path(td) / "T1-a.md", Path(td) / "T2-b.md"
            t1.write_text(pack1, encoding="utf-8")
            t2.write_text(pack2, encoding="utf-8")
            ledger = Path(td) / "ledger.json"
            map_out = Path(td) / "map.json"
            r = run_script(
                "build_ledger_from_packs.py",
                "--ledger",
                str(ledger),
                "--map-out",
                str(map_out),
                str(t1),
                str(t2),
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("2 distinct sources", r.stdout)
            self.assertIn("1 rows resolved", r.stdout)

            page = Path(td) / "alpha.txt"
            page.write_text("Alpha reduced memory usage by 42% on the 24 GB card.", encoding="utf-8")
            rq = run_script(
                "sources.py",
                "--ledger",
                str(ledger),
                "quote",
                "1",
                "--text",
                "Alpha reduced memory usage by 42% on the 24 GB card.",
                "--from",
                str(page),
            )
            self.assertEqual(rq.returncode, 0, rq.stdout + rq.stderr)

            draft = Path(td) / "draft.md"
            draft.write_text(
                "# Demo\n\nAlpha cut VRAM usage by 42% on 24 GB GPUs [1].\n\n## Fontes\n\n[1] https://example.com/alpha - Alpha Study\n",
                encoding="utf-8",
            )
            rv = run_script(
                "sources.py",
                "--ledger",
                str(ledger),
                "verify",
                str(draft),
                "--evidence",
                "--min-coverage",
                "0.5",
            )
            self.assertEqual(rv.returncode, 0, rv.stdout + rv.stderr)

    def test_post_write_cleanup(self):
        sample = "# Heading \u2014 Title\n\nEntre 3\u20135 amostras, o valor \u2014 medido \u2014 foi $3.77e-04$.\n\n```\nkeep \u2014 dash\n```\n"
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "doc.md"
            f.write_text(sample, encoding="utf-8")
            r = run_script("post_write_cleanup.py", "--lang", "pt", str(f))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            out = f.read_text(encoding="utf-8")
            self.assertIn("# Heading: Title", out)
            self.assertIn("Entre 3 e 5 amostras", out)
            self.assertIn("3{,}77 \\times 10^{-4}", out)
            self.assertIn("keep \u2014 dash", out)


class TestSkillIntegrity(unittest.TestCase):
    def test_skill_md_is_compact_router(self):
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        words = len(text.split())
        self.assertLessEqual(len(lines), 160, f"SKILL.md has {len(lines)} lines (limit 160)")
        self.assertLessEqual(words, 1600, f"SKILL.md has {words} words (limit 1600)")

    def test_referenced_paths_exist(self):
        path_re = re.compile(r"`((?:rules|references|templates|scripts)/[A-Za-z0-9_./-]+\.(?:md|py))`")
        checked_files = [
            SKILL_ROOT / "SKILL.md",
            SKILL_ROOT / "AGENTS.md",
            SKILL_ROOT / "README.md",
            *(SKILL_ROOT / "rules").glob("*.md"),
            *(SKILL_ROOT / "references").rglob("*.md"),
        ]
        missing = []
        for md in checked_files:
            text = md.read_text(encoding="utf-8")
            for match in path_re.finditer(text):
                rel = match.group(1)
                if "*" in rel or "<" in rel:
                    continue
                if not (SKILL_ROOT / rel).exists():
                    missing.append(f"{md.relative_to(SKILL_ROOT)} -> {rel}")
        self.assertEqual(missing, [], f"Broken paths: {missing}")

    def test_zero_em_or_en_dashes_in_live_markdown(self):
        bad = []
        for md in SKILL_ROOT.rglob("*.md"):
            if "_archive" in md.parts:
                continue
            text = md.read_text(encoding="utf-8")
            if "\u2014" in text or "\u2013" in text:
                bad.append(str(md.relative_to(SKILL_ROOT)))
        self.assertEqual(bad, [], f"Em/en dash found in: {bad}")

    def test_core_is_harness_agnostic(self):
        forbidden = [
            "obscura",
            "hound mcp",
            "portal_x_search",
            "desktop_preview",
            "x_bookmarks_",
            "invoke_subagent",
            "dynamo-chrome",
            "hermes:",
            "antigravity:",
        ]
        core_files = [
            SKILL_ROOT / "SKILL.md",
            SKILL_ROOT / "AGENTS.md",
            *(SKILL_ROOT / "rules").glob("*.md"),
            *(SKILL_ROOT / "references" / "methodology").glob("*.md"),
            SKILL_ROOT / "references" / "retrieval-and-channels.md",
            SKILL_ROOT / "references" / "subagent-orchestration.md",
        ]
        hits = []
        for f in core_files:
            low = f.read_text(encoding="utf-8").lower()
            for term in forbidden:
                if term in low:
                    hits.append(f"{f.relative_to(SKILL_ROOT)}: {term}")
        self.assertEqual(hits, [], f"Harness-specific leakage in core: {hits}")


    def test_missing_status_sentence_fails_both_languages(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "nostatus.md"
            p.write_text("# Title\n\nJust prose without any opening check line.\n", encoding="utf-8")
            for lang in ("en", "pt"):
                r = run_script("check_report_style.py", str(p), "--lang", lang)
                self.assertEqual(r.returncode, 1)
                self.assertIn("no verification status sentence", r.stdout)

    def test_all_cli_help_flags_work(self):
        for script in [
            "check_packs.py",
            "check_plan.py",
            "check_report_style.py",
            "count_sources.py",
            "build_ledger_from_packs.py",
            "sources.py",
            "post_write_cleanup.py",
            "build_and_gate.py",
        ]:
            r = run_script(script, "--help")
            self.assertEqual(r.returncode, 0, f"{script} --help failed: {r.stderr}")

    def test_v2_metadata_read_status_currency_and_unified_gate(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "research").mkdir()
            (root / "plans").mkdir()
            (root / "outputs").mkdir()
            pack = root / "research/T1-demo.md"
            pack.write_text(
                "| ID | Title | URL | Date | Voice | Cluster | Read Status |\n"
                "|:---|:---|:---|:---|:---|:---|:---|\n"
                "| S1 | Alpha \\| Study | https://en.wikipedia.org/wiki/Foo_(bar) | 2026-01 | formal | O1 | (read) |\n"
                "| S2 | Unread Item | https://example.org/unread | 2026-02 | grey-official | O1 | (URL verified, not read in full) |\n",
                encoding="utf-8",
            )
            rc_pk = run_script("check_packs.py", str(pack))
            self.assertEqual(rc_pk.returncode, 0, rc_pk.stdout + rc_pk.stderr)
            led = root / "research/ledger.json"
            rc_bl = run_script("build_ledger_from_packs.py", "--ledger", str(led), str(pack))
            self.assertEqual(rc_bl.returncode, 0, rc_bl.stdout + rc_bl.stderr)
            srcs = json.loads(led.read_text(encoding="utf-8"))["sources"]
            self.assertEqual(srcs[0]["title"], "Alpha | Study")
            self.assertEqual(srcs[0]["url"], "https://en.wikipedia.org/wiki/Foo_(bar)")
            self.assertEqual(srcs[0]["read_status"], "read")
            self.assertEqual(srcs[1]["read_status"], "verified_unread")

            plan = root / "plans/sections.md"
            plan.write_text(VALID_CARD, encoding="utf-8")
            rep = root / "outputs/demo.md"
            rep.write_text(
                "# Demo Report\n\nAll verification checks ran in [2026] on array a[0].\n\n"
                "## 1. Finding\n\nAlpha confirms the gain [1]. Confidence is high.\n\n"
                "> [!example] Alpha Sizing Walkthrough\n"
                "> **Scenario and Inputs:** 24 GB GPU running 4x32k context [1].\n>\n"
                "> **Assumptions and Applicability:** FP16 KV baseline, GQA 8 heads.\n>\n"
                "> **Qualitative Expectation:** Q4 KV should fit comfortably under 22.5 GB.\n>\n"
                "> **Verification:** Matches published benchmark within 2%.\n>\n"
                "> **Sensitivity and Perturbation:** Doubling concurrency to 8x32k pushes Q4 KV to 13.8 GB.\n",
                encoding="utf-8",
            )
            prov = root / "outputs/demo.provenance.md"
            rc_bg = run_script(
                "build_and_gate.py",
                "--report", str(rep), "--lang", "en", "--tier", "standard", "--mode", "comparative",
                "--ledger", str(led), "--packs", str(pack), "--plans", str(plan),
                "--write-provenance", str(prov),
            )
            self.assertEqual(rc_bg.returncode, 0, rc_bg.stdout + rc_bg.stderr)
            self.assertTrue(prov.is_file())
            self.assertIn("ALL GATES PASSED", rc_bg.stdout)

    def test_v2_autoresearch_regression_locks(self):
        """Lock in v2 AutoResearch fixes: [n]: colon cites, snowball/dash scrub, ISO BRL/USD, --section gate, xychart range, lexical words, italicized quotes."""
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import build_and_gate as bg
        import check_report_style as crs
        import post_write_cleanup as pwc
        import sources as S

        # 1. Inline [n]: colon citation must be extracted (not dropped as ref-link def)
        ids = S._extract_cites("Ticks de USD 0,10 [37]: MCO liquida [38].\n[99]: https://example.org\n", {37, 38, 99})
        self.assertEqual(ids, [37, 38])

        # 2. Snowball-tag scrub + bibliographic en-dash normalization in ## Sources
        rendered = S.render_sources([{"id": 1, "url": "https://a.example", "title": "Paper pp. 10\u201320 (Forward Snowball Hop 1 from S22)"}])
        self.assertNotIn("Snowball", rendered)
        self.assertNotIn("\u2013", rendered)
        self.assertIn("10-20", rendered)

        # 3. ISO BRL/USD auto-normalizer preserves verbatim quotes and $$ math blocks
        sample = 'Com R$ 200 e US$ 15, citando "taxa de R$ 25,21" [1]:\n$$\n\\text{BRL } 200 = 200\n$$\n'
        cleaned, _ = pwc.clean(sample, "pt")
        self.assertIn("BRL 200", cleaned)
        self.assertIn("USD 15", cleaned)
        self.assertIn('"taxa de R$ 25,21"', cleaned)

        # 4. xychart-beta >80x dynamic-range gate
        xy_errs = crs.check_mermaid_blocks([(1, [(2, "xychart-beta"), (3, 'x-axis ["A", "B"]'), (4, "bar [0.06, 57.66]")])])
        self.assertTrue(any("dynamic range" in m for _, m in xy_errs))

        # 5. Lexical body-word counter excludes Markdown pipe delimiters and Suggested PDFs
        body = "## 1. A\n\n| Col1 | Col2 |\n|:---|:---|\n| 10 | 20 |\n\n## Suggested PDFs/articles\n\n- Extra title\n"
        self.assertEqual(bg._lexical_body_words(body), 6)

        # 5b. Embedded verbatim quote counter catches plain, italicized, and parenthetical attributions
        q_sample = 'Plain "quoted evidence string here" [1], italic *"another quoted claim here"* (B3, [2]).\n'
        q_hits = re.findall(r'["\u201c][^"\u201d\n]{15,280}["\u201d][^"\u201c\u201d.\n]{0,30}\[\d+\]', q_sample)
        self.assertEqual(len(q_hits), 2)

        # 6. Deep --section fast-gate pass & fail
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            led = p / "ledger.json"
            led.write_text(json.dumps({"sources": [{"id": 1, "url": "https://a.example", "title": "A", "read_status": "read"}]}), encoding="utf-8")
            ok_sec = p / "01.1-ok.md"
            ok_sec.write_text("### 1.1 Ok\n\nCrisp finding [1] at BRL 200.\n", encoding="utf-8")
            r_ok = run_script("build_and_gate.py", "--section", str(ok_sec), "--lang", "en", "--ledger", str(led))
            self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)
            self.assertIn("SECTION GATE PASSED", r_ok.stdout)
            bad_sec = p / "01.2-bad.md"
            bad_sec.write_text("### 1.2 Bad\n\nNums 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 [99].\n", encoding="utf-8")
            r_bad = run_script("build_and_gate.py", "--section", str(bad_sec), "--lang", "en", "--ledger", str(led))
            self.assertEqual(r_bad.returncode, 1)
            self.assertIn("dangling citation [99]", r_bad.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
