# BRIEFING: <report-slug>

Standing specification for all Phase 3 and Phase 4 workers (`Deep` tier). Read this file first, then read `research/_common.md` and your assigned Analytic Section Card under `plans/`. Never write outside the run root.

Run root: <absolute path>

## 1. Purpose, Mode, and Target Reader

- **Research Mode:** <scoping | comparative | causal | mlr>
- **Target Reader:** <who reads this report, what technical vocabulary they already hold, and what decision or mental model it must support>
- **Binding Constraint:** <whether validity/completeness or a fixed delivery deadline governs scope>
- **Freshness Window:** <exact date bounds>

## 2. Operative Rules (Load Only What Your Phase Needs)

- Phase 3 writers: `rules/writing-and-citations.md`, `references/methodology/analytic-card.md`, and prose guide (`references/writing-contract-en.md` for EN or `references/report-prose-style-pt.md` for PT; `references/math-and-latex-style.md` for math).
- Phase 4 verifiers/reviewers: `rules/verification-and-delivery.md` and `references/methodology/appraisal-and-ach.md`.

## 3. Hard Writing and Citation Invariants

- **Language:** <EN | PT-BR>. Zero em dashes and zero en dashes anywhere in prose. Ranges read `N to M` / `between N and M` (EN) or `N a M` / `entre N e M` (PT).
- **Prose:** one idea per sentence with subject named, active voice, concrete numbers with units, paragraphs under 180 words, no filler openers, no pasted form labels (`Confidence:`, `Verdict:`, `Status:`, `Mechanism:`).
- **Epistemic discipline:** follow your frozen Analytic Section Card (`claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`). Express confidence and uncertainty in natural prose with its CERQual rationale. Separate observed evidence, assumptions, and judgments. Never hide counter-evidence or vote-count weak sources.
- **Allowed number sources:** <list exact allowed sources: ledger packs, `research/synthesis-matrix.md`, saved command outputs, `outputs/.drafts/<slug>-research-direct.md`, explicitly labelled computed arithmetic>. Every figure carries its basis (`measured`, `computed`, `documented`, `recalled`).
- **Citation style:** <numeric ledger IDs `[n]` mapped from `build_ledger_from_packs.py` (default) | canonical inline links>. Never cite pack-local labels (`S1`, `S2`) directly.

## 4. Scope Map and Assembly Order

| Section | Title | Core Analytical Question | Card File |
|:---|:---|:---|:---|
| 1 | <title> | <question> | `plans/01.md` |

## 5. Workspace Layout

```text
protocol.md                             Phase 0 approved protocol
research/_common.md                     shared channel/environment facts and save_downloads policy
research/downloads/                     optional raw fetched files (if enabled in protocol.md; default on in Scout)
research/T*.md                          Phase 1 source packs
research/synthesis-matrix.md            Phase 2 WoE, independence, Concept/ACH matrix, CERQual
plans/<section-id>.md                   Phase 3 frozen Analytic Section Cards
outputs/sections/subsections/           Phase 3 subsection drafts (source of truth)
outputs/.drafts/                        lead notes, verification logs, resolution logs
outputs/<slug>.md                       Phase 4 assembled report
outputs/<slug>.provenance.md            Phase 4 provenance sidecar
```

## 6. Done Criteria for Every Worker

- Output saved at the exact path named in the assigned card or wave brief.
- Every factual claim cited with verified ledger IDs from read packs; zero invented figures or URLs.
- Word count sits within the card's `budget` band, heading matches the card title verbatim, and internal headings stay at `####` or deeper.
- Return a brief status listing: file path, word count, citation count, and any evidence blocker encountered.
