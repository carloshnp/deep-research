# Writing and Citation Rules (Phase 3)

Load this file when creating Analytic Section Cards and drafting the report. Full specs: `references/methodology/analytic-card.md`, `references/writing-contract-en.md`, `references/report-prose-style-pt.md`, `references/math-and-latex-style.md`, `references/fact-checking.md`.

## Analytic Section Cards (Freeze Before Drafting)

- **`Standard`:** write all 10-field Analytic Section Cards (`question`, `claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`, `boundary`, `budget`, `file`) in `plans/sections.md` (`templates/template-analytic-card.md`) from `research/synthesis-matrix.md`. Freeze only after `python3 scripts/check_plan.py --tier standard [--mode <mode>] plans/sections.md` exits 0.
- **`Deep`:** write one file per section (`plans/<id>.md`) plus `BRIEFING.md` (`templates/template-briefing.md`). Freeze only after `python3 scripts/check_plan.py --tier deep [--mode <mode>] plans/*.md` exits 0.
- **`Scout`:** no separate plan file; write directly using `templates/template-scout-brief.md` (qualified BLUF verdict, independent evidence, counter-evidence/limits, confidence rationale, open questions, Sources).
- **Calibrate honest budgets and keep body prose aligned:** set card budgets to match real analytical scope (`150` to `1200` words per card) so final body prose stays within roughly `+/- 25%` of the frozen plan sum (note any deliberate shift in `provenance.md`). Cite mapped ledger IDs `[n]` in `evidence` (never raw pack labels like `T1:S2`), and state a concrete falsifier or key assumption inside `confidence`.
- **If a gap closes before drafting starts**, update the pack, matrix, and card before freezing rather than leaving stale notes on disk.

## Synthesis Ownership, BLUF, and Visual Scannability

- **The lead owns synthesis:** in `Scout` and `Standard`, the lead writes the synthesis directly. In `Deep`, subsection writers draft individual `outputs/sections/subsections/<id>.<n>-<slug>.md` files strictly from frozen cards and `BRIEFING.md`, while the lead owns cross-section coherence and mechanical assembly (`references/report-assembly.md`).
- **Lead with the verdict (BLUF) and actionable start list:** open Section 1 with a compact `> [!summary]` executive verdict callout (3 to 5 crisp causal bullets `<= 140` words citing `[n]`) followed by an ordered 5 to 6 step Monday-morning start list pointing to carrying sections. Include exact repo/filenames, required flags/settings, target build/environment, and explicit failure/fallback paths.
- **Date headlines honestly:** when the evidence window is narrower or older than the claim's framing, state the date or coverage boundary directly inside the headline or verdict sentence.
- **Disciplined Obsidian/GFM callouts (always expanded, zero stacked back-to-back callouts without prose between them, zero duplicate prefixes like `[!example] Exemplo:`, zero bolded callout titles):**
  - `> [!summary]` for Executive Verdict / BLUF (1 compact block near top, optional 1 closing takeaway).
  - `> [!example]` for every substantive `worked_case` (1 to 3 per report, following the 6-movement anatomy below).
  - `> [!warning]` for concise 2 to 4 line operational traps, hard limits, or concrete falsifiers/signposts.
  - `> [!note]` for concise 2 to 4 line term/method/context recaps right before first use (only when genuinely needed).
- **Heading granularity:** break any `##` or `###` section exceeding `850` words with at least two thematic `###`/`####` subheadings (never skip heading levels like `# -> ####` or `## -> ####`, and never create a redundant single `### X.1` wrapper).
- **Table-vs-prose separation (never dump `>= 4` numeric tuples inline in prose):** move multi-item quantitative comparisons (fee stacks, platform RPMs, study cohorts, benchmarks, option matrices) into Markdown tables. Format every table with:
  1. A standalone bold title line immediately above (`**Descriptive Table Title**` plus a blank line; never `Table 1:` / `Título da tabela:` stuffed into cell 1).
  2. An explicit **operational or decision interpretation column** alongside raw numbers.
  3. A compact italic caption line directly below (`*Note: ...*` in EN or `*Nota: ...*` in PT naming units, date window, and basis).
  4. Prose below interpreting **2 to 3 contrasting archetypes** rather than transcribing every row.
- **Deterministic Mermaid visuals (1 to 2 per report where clarity gains):**
  - Use ` ```mermaid ` `flowchart LR` or `flowchart TD` for decision trees, causal chains, or system architectures (quote labels with parentheses like `id["Label (info)"]`; zero `<br/>`, `&gt;`, or `stateDiagram` `id["..."]`).
  - Use ` ```mermaid ` `xychart-beta` (at most 1 per report when quantitative trade-offs, break-even curves, or comparative benchmarks clarify the verdict), backed by verified Python arrays (ASCII `.` decimals in `[...]`, array lengths matching `x-axis`, plus a 1-line `*Note: Series 1 = ..., Series 2 = ...*` legend below). Never hand-draw sloped 2D/3D ASCII plots.

## Structured Worked Cases (`> [!example]`, 6 Mandatory Movements)

Every substantive `worked_case` in a `Standard` or `Deep` report MUST appear inside ONE unified `> [!example] <Descriptive Title>` callout (250 to 650 words, zero skipped arithmetic, unit-conversion, or fee-chain steps), separated by blank `>` lines:

```markdown
> [!example] Descriptive Worked-Case Title (no "Example:"/"Exemplo:" prefix)
> **Scenario and Inputs:** (PT: **Cenário e dados:**) Self-contained dated scenario repeating all inputs, units, thresholds, and the exact question being tested [n].
>
> **Assumptions and Applicability:** (PT: **Premissas e aplicabilidade:**) Explicit preconditions, date/version bounds, and basis labels (`measured`, `computed`, `documented`).
>
> **Qualitative Expectation:** (PT: **Expectativa qualitativa:**) 1 to 2 sentences predicting direction, regime, or order of magnitude before computing (never paste exact post-hoc outputs).
>
> **[Descriptive Analytical Sub-Step]:** Explicit symbolic formula, unit conversions, and intermediate substitutions in multi-row `\begin{align*}` wrapped in `> $$` (or a clean breakdown table for comparative cases) with zero skipped steps.
>
> **Verification:** (PT: **Verificação:**) Independent sanity check (dimensional/ratio check, cross-formula confirmation, or reconciliation against an observed empirical benchmark).
>
> **Sensitivity and Perturbation:** (PT: **Perturbação e sensibilidade:**) Hold other inputs fixed, vary one load-bearing parameter or falsifier threshold, and compute the exact shift that confirms or flips the recommendation.
```

Verify all worked-case and table calculations in Python (stdlib `math`, `fractions`, `statistics`) before drafting so zero arithmetic errors reach Phase 4.

## Prose, Epistemic Clarity, and Formatting

- **Follow Gopen and Swan placement and crisp sentence rhythm:** one idea per sentence with subject named, active voice, concrete nouns with units, verb close to subject, new point at sentence end, causal connectives preserved when splitting. **Target 15 to 30 words per sentence; never exceed 55 words in a single sentence, and keep `> 40`-word sentences at `<= 10` across the entire report.**
  - English reports: `references/writing-contract-en.md`.
  - Portuguese reports: `references/report-prose-style-pt.md`.
  - Math and LaTeX: `references/math-and-latex-style.md`.
- **Zero banned surface defects (hard-gated):** zero em dashes, en dashes, or ASCII ` -- ` dash workarounds; paragraphs under 180 words (prefer 60 to 130 words); zero filler openers/riders (`It is worth noting`, `Vale ressaltar`, `Cabe destacar`, `É importante notar`); zero form-label lines (plain `Confidence:` or bold `**Verdict:**`, `- **Status:**`); zero internal process/pack/ledger leaks (`S2.1`, `T1:S2`, `BRIEFING`, `outputs/.drafts/`, `run root`, `source-pack`, `cluster O4`).
- **Acronyms and technical terms:** keep precise domain terminology, expand every technical acronym (`CTR`, `AVD`, `C2PA`, `DTE`, `TVL`, `SRS`, `KR-20`, etc.) in plain words on first appearance, and keep one consistent term per concept.
- **Currency and LaTeX hygiene (zero `$` collisions):**
  - Write currency with clean ISO codes (`BRL 200`, `USD 15`, `EUR 50`) consistently across prose, tables, and `\text{BRL}`/`\text{USD}` inside LaTeX math (bare `R$`/`US$` outside quotes is auto-normalized to `BRL`/`USD` by cleanup; preserve original symbols inside verbatim quotes `"..."`). **NEVER write raw unescaped `R$ 200` / `US$ 15`, `R\$` / `US\$`, `R&#36;`, or backticked currency (`` `R$ 200` ``).**
  - Balance every inline `$...$`; use braced PT decimal commas (`$2{,}7$`) in `--lang pt`; wrap multi-row `\begin{align*}` in outer `$$` lines; put single standalone equations on their own lines between `$$` (never 1-row `align*`, never single-line `$$...$$`, never numbered `\begin{align}`/`\begin{equation}`); write `$\le$`, `$\ge$`, `$\neq$` instead of ASCII `<=`, `>=`, `/=` in prose and tables.
- **Epistemic honesty and verbatim quotes in prose:** express confidence (`high`, `moderate`, `low`) and its CERQual rationale naturally in prose; distinguish observed evidence, assumptions, and judgments; attach basis provenance (`measured`, `computed`, `documented`, `recalled`) to figures; embed 2 to 4 short verbatim quotes (`"..." [n]`) from read packs on the highest-stakes legal, policy, or empirical claims; open within the first 1,200 characters with a plain-prose verification status sentence.
- **Record lead-introduced facts on disk:** any source or number fetched directly by the lead goes into `outputs/.drafts/<slug>-research-direct.md` with URL and read-status so verifiers can trace it.

## Citation Ledger Discipline

- **Ledger owns all citations (`scripts/sources.py`):** register packs into `research/ledger.json` (`build_ledger_from_packs.py --ledger research/ledger.json --matrix research/synthesis-matrix.md research/T*.md`), cite exclusively mapped ledger IDs `[n]` for `(read)` sources only (never cite `discovery-only` or `(URL verified, not read in full)` rows for body claims), ensure every analytical `##` section carries citations, and never hand-type `## Sources`.
- **Closing follow-up order:** place `## Suggested PDFs/articles for a possible second research pass` (PT: `## Leituras sugeridas para uma eventual segunda rodada`) immediately **above** `## Sources` so `build_and_gate.py` / `sources.py render --replace-in` stays idempotent.
- **Fact-checking mode (`references/fact-checking.md`):** for medical, legal, financial, safety, or disputed claims, harvest verbatim quotes (`build_ledger_from_packs.py --harvest-quotes` or `sources.py quote`), flag unsourced background claims with `[unverified]`, and verify with `--evidence --min-coverage`.
- **Recompute every asserted count by script** (`scripts/count_sources.py --matrix research/synthesis-matrix.md research/T*.md`), naming the counting unit explicitly (rows vs. distinct URLs vs. read sources vs. origin clusters).
