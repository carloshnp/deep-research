---
name: deep-research
description: Use when asked for deep research, multi-source investigation, literature synthesis, or a cited, sourced analytical report.
version: 2.0.0
license: MIT
compatibility: Agent-agnostic (works on any coding or research agent with web/file tools and Python 3).
platforms: [linux, macos, windows]
metadata:
  tags: [research, deep-research, synthesis, salsa, mlr, ach, citations, verification]
---

# Deep Research

Runs a source-heavy, methodology-driven investigation built on the **SALSA** framework (Search, Appraisal, Synthesis, Analysis), **Multivocal Literature Reviews (MLR)**, **Weight of Evidence (WoE)**, **Analysis of Competing Hypotheses (ACH)**, **GRADE-CERQual** confidence calibration, and **Toulmin Analytic Section Cards**. Works on any agent runtime without tying methodology to specific search vendors.

Evidence base behind every rule: `references/methodology/research-evidence.md`. Full pipeline contract: `references/methodology/pipeline.md`.

## When to Use

Trigger when the user asks for: deep research, comprehensive analysis, comparative evaluation, literature review, multi-source investigation, fact-checked brief, "research X thoroughly", or "tell me everything about X". Skip for one-line trivia or local-only code explanations. Default to `Scout` for single-fact questions and `Standard` for multi-facet topics unless the user names a tier (`normal`/`standard` -> `Standard`; `deep` -> `Deep`).

## Research Modes and Depth Tiers

Select **both** a Research Mode and a Depth Tier in Phase 0:

| Mode | Use For | Mandatory Synthesis Backbone |
|:---|:---|:---|
| `scoping` | Mapping an ecosystem, taxonomy, or state of a field | Concept-Centric Matrix (`Dimensions x Origin Clusters`) |
| `comparative` | Choosing between options, architectures, or policies | Criteria x Options / ACH Matrix + `>= 1` dated `worked_case` |
| `causal` | Root-cause analysis, auditing disputed claims or mechanisms | ACH (`Evidence x Hypotheses`) + Key Assumptions and Falsifiers |
| `mlr` | Combining academic papers with practitioner/code reality | Concept Matrix tagging formal vs. grey voice + WoE A/B/C |

| Tier | Execution Shape | Protocol (Phase 0) | Matrix (Phase 2) | Analytic Cards (Phase 3) | Verification (Phase 4) |
|:---|:---|:---|:---|:---|:---|
| `Scout` | Lead only (no subagents) | Inline 3 to 5 lines (`>= 1` disconfirming angle) | Inline independence + WoE check | Inline mini-Toulmin brief (`template-scout-brief.md`) | Self-review + `sources.py verify` + style/cleanup gates |
| `Standard` | 2 to 4 perspective workers + Verifier & Adversarial Reviewer | `protocol.md` + probes + user approval | Mandatory `research/synthesis-matrix.md` | Mandatory `plans/sections.md` (`check_plan.py --tier standard`) | Parallel Factual Verifier + Adversarial Reviewer + gates |
| `Deep` | Sequenced worker waves (`source-pack`, `write`, `audit`, `fixer`, `build`) | Full `protocol.md` + probes + schedule/envelope + approval | Full `synthesis-matrix.md` + KAC + coverage map | Mandatory `plans/<id>.md` per section (`check_plan.py --tier deep`) | Wave factual + adversarial audits -> fixers -> rebuild + gates |

## The Five-Phase Pipeline

Run phases in strict order (never freeze section cards before Phase 2 appraisal):

0. **Protocol and Probes (`rules/protocol-and-search.md`).** Pick a durable run root (`~/research/<slug>/`), disambiguate scope, run read-only channel/host probes, persist user-attached files verbatim to `research/attached/`, write `protocol.md`, and wait for user approval (`Standard`/`Deep`), including whether to save downloaded source files under `research/downloads/` (`Scout` saves them by default without asking).
1. **Multi-Perspective Search (`rules/protocol-and-search.md`).** Search across distinct perspectives (STORM), run at least one explicit **disconfirming pass**, apply SIFT lateral reading and backward/forward snowballing (`Deep` to saturation), save read-status packs under `research/` (persisting raw downloaded files under `research/downloads/` only when enabled or in `Scout`), and register them in the ledger (`scripts/build_ledger_from_packs.py`).
2. **Appraisal and Synthesis Matrix (`rules/appraisal-and-synthesis.md`).** Score sources on **WoE A/B/C -> D**, deduplicate echoing sources into Origin Clusters (anti-Woozle), build `research/synthesis-matrix.md` (Concept Matrix or ACH), explain heterogeneity without naive vote-counting, run Key Assumptions Check, and grade findings via **GRADE-CERQual**.
3. **Analytic Section Cards and Drafting (`rules/writing-and-citations.md`).** Populate 10-field Analytic Section Cards (`question`, `claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`, `boundary`, `budget`, `file`) from the matrix, freeze via `scripts/check_plan.py`, and draft clean prose (lead owns synthesis in `Scout`/`Standard`; subsection writers under `BRIEFING.md` in `Deep`).
4. **Adversarial Verification and Delivery (`rules/verification-and-delivery.md`).** Run independent Factual Verifier (citation precision/recall, quotes, recomputation) + Adversarial Reviewer (ICD 203, counter-evidence, circular reporting), fix smallest owning files, and run one-shot `scripts/build_and_gate.py` (plan check, cleanup, style/LaTeX/Mermaid/worked-case gates, `sources.py render` + `verify`, script-computed counts, and SHA-256 `outputs/<slug>.provenance.md`).

## Universal Invariants

- **Standing execution limits:** run nothing on remote hosts; never run benchmarks/inference/downloads just to invent a number; never launch GUI apps; ask before installing packages or fetching weights.
- **Disconfirming evidence is mandatory:** every run at every tier actively searches for counter-evidence and states what observation (falsifier) would overturn its headline conclusion.
- **No vote counting, no circular reporting:** weight by WoE A/B/C and independent Origin Clusters; never treat N articles echoing one release as N independent sources.
- **Epistemic honesty in prose:** express confidence (`high`, `moderate`, `low`) and its CERQual rationale naturally in prose; separate observed evidence, assumptions, and judgments; attach basis provenance (`measured`, `computed`, `documented`, `recalled`) to figures; open with a plain-prose verification status sentence.
- **Prose, readability, and formatting contract:** zero em dashes, en dashes, or ASCII ` -- ` dashes; paragraphs 60 to 110 words (max 180w) and crisp sentences (target 15 to 28 words, max 55 words, `<= 12` sentences over 40 words); no filler openers or pasted form-label lines (plain or bolded); structured `> [!example]` worked cases (6 movements), disciplined `[!summary]`/`[!warning]`/`[!note]` callouts, bold-titled tables with `*Note:*`/`*Nota:*` captions (no dense numeric prose walls), `###`/`####` subheadings in long sections (`> 850w`), clean Mermaid visuals where helpful, and ISO currency (`BRL`/`USD`, never raw `$`, `R\$`, `R&#36;`, or backticked currency); no orchestration/pack/ledger jargon in reader-facing text.
- **Mechanical citations and counts:** `scripts/sources.py` owns all citations and the `## Sources` block; `scripts/count_sources.py` owns source totals; verify subagent files on disk instead of trusting self-reports.

## Phase Rules (Load Only What the Active Phase Needs)

> **Fast Path (Phases 2 to 4):** Once Phase 1 source packs are on disk, read **ONLY `SKILL.md` and `rules/authoring-contract.md`** (do NOT read `references/`, `templates/`, or `scripts/` unless running an optional add-on).

| Rule File | Load When | Covers |
|:---|:---|:---|
| `rules/protocol-and-search.md` | Phases 0 and 1 | protocol, probes, STORM perspectives, disconfirming pass, SIFT, snowballing, packs, execution limits |
| `rules/authoring-contract.md` | Phases 2, 3, and 4 (Fast Path) | single-read contract: precalc, synthesis matrix, 10-field cards, 6-movement `[!example]` worked cases, callouts, tables, Mermaid, citations, parallel audits, `build_and_gate.py` |
| `rules/appraisal-and-synthesis.md` | Phase 2 (detailed reference) | WoE A/B/C, Origin Clusters, Concept/ACH matrices, heterogeneity, anti-vote-counting, KAC, CERQual |
| `rules/writing-and-citations.md` | Phase 3 (detailed reference) | Analytic Section Cards, BLUF, prose rules, basis labels, ledger citations, fact-checking |
| `rules/verification-and-delivery.md` | Phase 4 (detailed reference) | Factual Verifier, Adversarial Reviewer, smallest-file edits, release gate order, provenance sidecar |

## References, Templates, and Scripts

- **Methodology (`references/methodology/`):** `research-evidence.md` (academic evidence base), `pipeline.md` (5-phase SALSA + fractal tiers), `analytic-card.md` (10-field card spec + worked example), `appraisal-and-ach.md` (WoE, ACH, KAC, CERQual rubrics).
- **Execution and Style (`references/`):** `retrieval-and-channels.md`, `scholarly-metadata-apis.md`, `subagent-orchestration.md`, `writing-contract-en.md`, `report-prose-style-pt.md`, `math-and-latex-style.md`, `fact-checking.md`, `post-write-cleanup.md`, `report-assembly.md`, `report-gates.md`.
- **Optional Add-ons (`references/addons/`):** `delivery-variants.md` (companion code/scaffold artifact, queued second pass, relocation, live repo patch), `llm-wiki-ingestion.md` (research-backed LLM wiki ingestion).
- **Templates (`templates/`):** `template-protocol.md`, `template-synthesis-matrix.md`, `template-analytic-card.md`, `template-scout-brief.md`, `template-briefing.md`, `template-briefing-wave.md`.
- **Scripts (`scripts/`):** `check_packs.py` (Phase 1 pack gate), `check_plan.py` (10-field Analytic Card gate), `check_report_style.py` (EN/PT report + math/currency/Mermaid gate), `sources.py` (citation ledger + read-status/cluster/quote verification), `build_ledger_from_packs.py`, `count_sources.py`, `post_write_cleanup.py`, `build_and_gate.py` (one-shot Phase 4 assembly, release gates, and SHA-256 provenance), `test_gates.py` (skill maintenance self-tests).

## Maintenance

Keep `SKILL.md` under ~160 lines and ~1,500 words: it is the router, not the manual. Edit rules in place inside `rules/` or their owning reference rather than appending session post-mortems here; remove retired material cleanly (git history preserves prior versions). After changing any script, template, or reference path, run `python3 scripts/test_gates.py`.
