# deep-research (v1.0.0)

Agent-agnostic, methodology-driven deep research skill grounded in academic synthesis and intelligence-analysis literature (**SALSA**, **Multivocal Literature Reviews**, **Weight of Evidence**, **STORM**, **SIFT**, **Snowballing**, **Concept Matrix**, **Analysis of Competing Hypotheses**, **GRADE-CERQual**, **ICD 203**, and **Toulmin** argument structure).

Read `AGENTS.md` for repository rules and `SKILL.md` as the operational router.

## Requirements

- **Python 3** (standard library only; all scripts run under `python3 -B -S`).
- Any agent runtime with file read/write, shell execution, and web search/fetch capabilities (plus parallel subagent/worker delegation for `Standard` and `Deep` tiers).
- Public scholarly/web endpoints referenced in `references/scholarly-metadata-apis.md` and `references/retrieval-and-channels.md` (OpenAlex, Crossref, Unpaywall, Semantic Scholar, arXiv, Wayback Machine) are keyless HTTP services; follow each provider's terms and polite contact-email headers.

## Core Methodology and Structure

- **4 Research Modes:** `scoping`, `comparative`, `causal`, `mlr` (Multivocal Literature Review combining formal papers and grey practitioner evidence).
- **3 Fractal Depth Tiers:** `Scout` (lightweight inline brief), `Standard` (mandatory `protocol.md`, `synthesis-matrix.md`, `plans/sections.md`, parallel Factual Verifier + Adversarial Reviewer), and `Deep` (sequenced worker waves, per-section frozen cards, subsection assembly, audit/fixer waves).
- **5-Phase Pipeline:**
  0. Protocol and read-only probes (`rules/protocol-and-search.md`)
  1. Multi-perspective search, disconfirming pass, SIFT, snowballing, and packs
  2. Appraisal (WoE A/B/C), Origin Cluster deduplication, Concept/ACH matrix, KAC, and CERQual (`rules/appraisal-and-synthesis.md`)
  3. 10-field Analytic Section Cards (`check_plan.py`) and drafting (`rules/writing-and-citations.md`)
  4. Factual Verifier + Adversarial Reviewer, deterministic release gates, and provenance sidecar (`rules/verification-and-delivery.md`)

## Scripts

All scripts use Python 3 stdlib only:

- `scripts/check_plan.py`: validates 10-field Analytic Section Cards (`--tier standard|deep`, `--mode scoping|comparative|causal|mlr`), enforces calibrated CERQual confidence, plan-level `rebuttal` minimums, and `worked_case` minimums in comparative mode.
- `scripts/check_report_style.py`: bilingual (`--lang en|pt`) report gate checking title, opening verification status sentence, orchestration leakage, form labels, em/en dashes, paragraph length (<= 180 words), sentence length warnings (Unicode-aware), and bullet density strictly outside fenced code blocks and the `## Sources` block.
- `scripts/sources.py`: citation ledger with deterministic IDs, verbatim quote verification (`quote`, `verify --evidence --min-coverage`), and mechanical Sources rendering (`render --replace-in`).
- `scripts/build_ledger_from_packs.py`: registers source tables from multiple research packs (supporting bare URLs, `<url>`, and markdown links `[title](url)`) into one ledger and reports deduplicated rows.
- `scripts/count_sources.py`: computes rows, distinct URLs, read-status split (EN and PT, bare or parenthesized), and Origin Cluster counts across pack tables.
- `scripts/post_write_cleanup.py`: replaces em/en dashes and normalizes scientific notation inside math spans while leaving code fences untouched.
- `scripts/test_gates.py`: automated self-test suite covering all scripts, negative/positive fixtures, skill path integrity, `SKILL.md` size cap, and the zero-dash invariant.

## Install

Clone or copy this repository into your agent's skills directory, keeping the folder name `deep-research`:

```bash
git clone https://github.com/carloshnp/deep-research.git <your-agent-skills-dir>/deep-research
```

## Verification

Before completing any change to this skill, run:

```bash
python3 -B -S scripts/test_gates.py
```

## License and History

MIT License (`LICENSE`). Originally adapted from upstream `companion-inc/feynman` and evolved through v0.4.x; redesigned in v1.0.0 as a harness-agnostic, evidence-based methodology skill. Superseded pre-v1.0.0 harness-coupled files are preserved in git history.
