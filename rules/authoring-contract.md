# Deep-Research Authoring Fast-Path Contract (Phases 2 to 4)

> **Single self-contained specification for Phases 2, 3, and 4 once Phase 1 source packs are on disk.** After reading `SKILL.md` and this file, **do NOT run `find`/`ls` on the skill directory and do NOT read `references/*.md`, `templates/*.md`, or `scripts/*.py`** unless running an optional downstream add-on. Follow the exact syntax blocks and gates below to pass on Pass 1.

---

## 1. Execution Rhythm (High Rigor, Crisp Pace)

### Standard Tier (6-Turn Parallel Fast Path)
1. **Turn 1 (Read + Ledger in Parallel):** Read `protocol.md`, all `research/T*.md` packs, and any `research/attached/*` files in parallel. In the SAME turn (or immediately after reading), run ONE combined shell command:
   ```bash
   python3 <SKILL_DIR>/scripts/check_packs.py research/T*.md && \
   python3 <SKILL_DIR>/scripts/build_ledger_from_packs.py --ledger research/ledger.json --harvest-quotes --map-out research/ledger-map.json research/T*.md && \
   python3 <SKILL_DIR>/scripts/count_sources.py research/T*.md
   ```
2. **Turn 2 (Merged Parallel Pre-Calc + Matrix + Telegraphic Plan):** Write ALL THREE in parallel in ONE turn:
   - `<run-root>/scripts/precalc.py`: **stdlib-only** (`math`, `fractions`, `statistics`, never `sympy`/`numpy`), asserting every derived ratio, fee/spread/FX chain (consistent compounding across legs), capacity/token budget, `xychart-beta` curve array (harmonized denominators and matching rounded displays), and threshold inequality. **Never mention this script filename in reader-facing report prose.**
   - `research/synthesis-matrix.md`: compact, high-signal tables with (1) Source Appraisal & Origin Clusters (`O1..Ok`, collapsing echoing mirrors onto one ID), (2) Concept Matrix (`scoping`/`mlr`) or ACH/Criteria Matrix (`comparative`/`causal`, marking diagnostic `-`/`--` rows), (3) Contradictions & Heterogeneity Reconciliation, (4) Key Assumptions Check (KAC) & concrete Falsifiers, and (5) GRADE-CERQual Confidence Summary (`high`/`moderate`/`low`).
   - `plans/sections.md`: **6 to 8 telegraphic 10-field Analytic Section Cards** (10 to 25 words per field; sum of card budgets calibrated honestly to **4,800 to 6,200 words** so actual body prose stays within `+/- 20%` of the frozen plan sum; check `target words:` equals the exact sum of budgets).
3. **Turn 3 (Combined Pre-Calc + Cluster Sync + Plan Freeze):** Run ONE combined command:
   ```bash
   python3 scripts/precalc.py && \
   python3 <SKILL_DIR>/scripts/sources.py --ledger research/ledger.json sync-clusters research/synthesis-matrix.md && \
   python3 <SKILL_DIR>/scripts/check_plan.py --tier standard --mode <mode> plans/sections.md
   ```
   Fix any card defect via surgical edit and re-run once.
4. **Turn 4 (Clean Pass-1 Draft + First Gate Check):** Write `outputs/<slug>.md` adhering strictly to Sections 2 to 4 below, then run `build_and_gate.py` ONCE to catch any mechanical defect before verification.
5. **Turn 5 (Parallel Dual Independent Review):** Dispatch **two independent workers in parallel** (inline compact prompts, zero extra brief-file turns; hand both the report path, `research/T*.md`, `research/synthesis-matrix.md`, and `research/attached/`):
   - **Factual Verifier:** checks citation precision/recall, verbatim quotes, source-direction fidelity (no flipped conclusions), zero unread/`discovery-only` factual citations, and arithmetic/unit recomputation.
   - **Adversarial Reviewer:** checks circular reporting (no same-cluster echo inflation), heterogeneity/reconciliations carried from matrix into prose, KAC/falsifiers, CERQual confidence calibration across sections, and Monday-morning actionability.
   Both return concise `FATAL` / `MAJOR` / `MINOR` lists (save to `outputs/.drafts/audit-factual.md` and `audit-adversarial.md` if helpful).
6. **Turn 6 (Surgical Fixes + One-Shot Final Gate & Provenance):** Patch ONLY genuine `FATAL`/`MAJOR` findings via surgical edits (never rewrite passing sections!) and run ONE final command:
   ```bash
   python3 <SKILL_DIR>/scripts/build_and_gate.py \
     --report outputs/<slug>.md --lang <en|pt> --tier standard --mode <mode> \
     --ledger research/ledger.json --matrix research/synthesis-matrix.md \
     --write-provenance outputs/<slug>.provenance.md
   ```
   **Once `ALL GATES PASSED` prints, STOP IMMEDIATELY and report.**

### Deep Tier (Sequenced Parallel Waves)
- **Wave 1 (Coordinator):** Read packs + run combined ledger/count command + write `<run-root>/scripts/precalc.py`, `research/synthesis-matrix.md`, telegraphic `plans/01..NN.md` (one file per section), and compact `BRIEFING.md` (`<= 250w`: target reader, language, notation/currency rule, ledger map summary). Validate via `python3 scripts/precalc.py && python3 <SKILL_DIR>/scripts/sources.py --ledger research/ledger.json sync-clusters research/synthesis-matrix.md && python3 <SKILL_DIR>/scripts/check_plan.py --tier deep --mode <mode> plans/*.md`.
- **Wave 2 (Parallel Section Writers):** Dispatch parallel section writers (max 4 concurrent) writing disjoint `outputs/sections/subsections/<id>.<n>-<slug>.md` files directly from their frozen `plans/<id>.md`, `BRIEFING.md`, and cited packs.
- **Wave 3 (Parallel Audits -> Surgical Fix -> One-Shot Assembly):** Assemble with `build_and_gate.py --assemble --title "<Title>" ...`, run parallel Factual Verifier + Adversarial Reviewer, apply surgical edits ONLY in owning subsection files, and re-run `build_and_gate.py --assemble ... --write-provenance outputs/<slug>.provenance.md`. Stop immediately on `ALL GATES PASSED`.

---

## 2. Exact Phase 3 Plan Card Syntax (`plans/sections.md` or `plans/<id>.md`)

```markdown
### 1.1 <Subsection title>

- **question:** <one analytical question>
- **claim:** <one qualified verdict sentence, BLUF>
- **warrant:** <causal mechanism or analytical bridge>
- **evidence:** <[1], [4] formal/grey-official (WoE High, O1, O2) + key verified figures>
- **rebuttal:** <strongest counter-evidence or boundary; or `none: <reason>`>
- **confidence:** <high|moderate|low> (<CERQual rationale>; falsifier: <concrete observation that flips verdict>)
- **worked_case:** <dated numeric/comparative walkthrough spec; or `none: <reason>`>
- **boundary:** <what is excluded and which section owns it>
- **budget:** <integer 150..1200; calibrate total plan sum to 4800..6200w for Standard>
- **file:** <outputs/slug.md#sec-1-1 or outputs/sections/subsections/01.1-slug.md>
```

- **Hard card gates:** unique `file` per card; NEVER write raw pack labels (`T1:S2`) in `evidence` (use mapped ledger IDs `[n]`); EVERY `confidence` must name a falsifier or key assumption; `>= 1` substantive `rebuttal` across the plan; `>= 1` substantive `worked_case` in `comparative`/`causal`/`mlr`. Keep total actual body prose within `+/- 20%` of the frozen plan sum (aim for crisp **5,200 to 6,800 body words** in Standard; avoid bloated 8,500+ word walls).

---

## 3. Final-Report Structure, Worked Cases, Tables & Visuals

- **Opening (first 1,200 chars):**
  1. Single `# <Report Title>` (dated honestly to the evidence window).
  2. One plain-prose **verification status sentence** naming exact checks run (citation verification, arithmetic verification, independent factual and adversarial review) and any blocked/unread channels without leaking internal pipeline jargon (`run root`, `source-pack`, `frozen packs`, `pacotes congelados`, `outputs/.drafts/`, `research/attached/`).
  3. One compact **`> [!summary]` Executive Verdict callout** (3 to 5 crisp causal bullets `<= 140w` citing `[n]`), followed by an ordered **5 to 6 step Monday-morning start list** with exact repo/filenames, required flags/settings, target environment, and failure/fallback paths.
- **Disciplined Callouts (always expanded, zero stacked back-to-back callouts without prose between them, zero duplicate prefixes like `[!example] Exemplo:`, zero bold titles):**
  - `> [!summary]` (1 BLUF at top, optional 1 closing synthesis).
  - `> [!example]` (1 to 3 concrete worked cases following the 6 movements below).
  - `> [!warning]` (concise 2 to 4 line operational trap, hard limit, or concrete falsifier).
  - `> [!obs]` (concise 2 to 4 line term/method recap right before first use, only when needed).
- **Structured Worked Cases (`> [!example]`, 6 Mandatory Movements, 250 to 520 words):**
  ```markdown
  > [!example] Descriptive Title (no "Example:"/"Exemplo:" prefix)
  > **Scenario and Inputs:** (PT: **Cenário e dados:**) Self-contained dated inputs, units, exact strings/parameters, and target question [n].
  >
  > **Assumptions and Applicability:** (PT: **Premissas e aplicabilidade:**) Preconditions, date/version bounds, and basis (`measured`, `computed`, `documented`).
  >
  > **Qualitative Expectation:** (PT: **Expectativa qualitativa:**) 1 to 2 sentences predicting direction/regime/order of magnitude before computing.
  >
  > **[Descriptive Step-by-Step Analysis]:** Explicit symbolic formula, unit conversions, and intermediate substitutions in multi-row `\begin{align*}` wrapped in `> $$` (or clean breakdown table), zero skipped steps.
  >
  > **Verification:** (PT: **Verificação:**) Independent sanity check (dimensional/ratio check, cross-formula check, or reconciliation against an observed case).
  >
  > **Sensitivity and Perturbation:** (PT: **Perturbação e sensibilidade:**) 2 to 4 crisp bullet points (`> - `) varying one load-bearing parameter at a time (never a 130-word wall!) showing the exact threshold that confirms or flips the verdict.
  ```
- **Table-vs-Prose Separation (NEVER dump `>= 4` numeric tuples inline in a paragraph!):**
  - Put multi-item comparisons (fees, RPMs, benchmarks, cohorts, options, contradictions) into clean Markdown tables with: (1) standalone bold `**Descriptive Table Title**` + blank line above, (2) an **operational/decision interpretation column**, (3) compact `*Note: ...*` / `*Nota: ...*` caption below (units, date, basis), and (4) prose below interpreting **2 to 3 contrasting archetypes** instead of reciting every row.
- **Heading & Paragraph Rhythm:**
  - Break any section `> 950` words with **2+ thematic `####` subheadings** (hard fail `> 1,100w` with zero `####`).
  - Keep paragraphs crisp (**60 to 110 words**; hard cap `180w`) and sentences punchy (**15 to 28 words**; hard fail `> 55w`; hard fail if `> 12` sentences exceed `40w`).
- **Deterministic Mermaid Visuals (1 `flowchart LR/TD` + 1 `xychart-beta` per report where clarity gains):**
  - Proper accents/Unicode in titles and labels (`mês`, `ação`, `opção`, `≤`, `≥`); quote flowchart labels with parens `id["Label (info)"]`; zero `<br/>`, `&gt;`, or `stateDiagram` `id["..."]`.
  - In `xychart-beta`: harmonize all plotted bars/lines on the **same denominator/unit**, match exact rounded values to prose, use ASCII `.` decimals in `[...]`, match `x-axis` length, state sample size `n` if small, and place a 1-line `*Note: Series 1 = ..., Series 2 = ...*` legend below.

---

## 4. Prose, Epistemic, Citation & Formatting Hard Gates (Pass on Shot 1)

- **Epistemic honesty in prose:** express `high`/`moderate`/`low` (`alta`/`moderada`/`baixa`) CERQual confidence and rationale naturally inside **every major analytical section** (carry every `moderate`/`low` caveat and every heterogeneity reconciliation from `synthesis-matrix.md` into the body). Embed **2 to 4 short verbatim quotes** (`"..." [n]`) on the highest-stakes legal, policy, or empirical claims. Never invent external form names, clauses, or specs absent from the read packs.
- **Citations:** cite ONLY `(read)` ledger IDs `[n]` (never `discovery-only`, never `(URL verified, not read in full)`, never inclusive ranges like `[8]-[12]` or `[8] a [12]`, max 3 citations per sentence). Every analytical `##` section must carry citations. Do not double-cite echoing sources from the same Origin Cluster on one line as if independent.
- **Closing order (fixed for idempotent `render --replace-in`):** place `## Suggested PDFs/articles for a possible second research pass` (PT: `## Sugestões de leitura para uma segunda rodada`) immediately **above** `## Sources`.
- **Zero surface defects:**
  - Zero em/en dashes or ASCII ` -- `; zero filler openers/riders (`It is worth noting`, `Vale ressaltar`, `Cabe destacar`, `É importante notar`); zero form-label lines (plain `Confidence:` or bold `**Verdict:**`, `- **Status:**`); zero leaked pack/plan/cluster IDs (`S2.1`, `T1:S2`, `cluster O4`, `BRIEFING`).
  - Expand every technical acronym on first appearance (`CTR`, `AVD`, `C2PA`, `DTE`, `TVL`, `SRS`, `KR-20`, etc.).
  - **Currency:** use idiomatic escaped `R\$ 200` / `US\$ 15` (or ISO `BRL 200` / `USD 15` in tables); NEVER raw `R$ 200` / `US$ 15` (auto-escaped by cleanup) and **NEVER backticked currency** (`` `R$ 200` ``). Never alter currency symbols inside direct verbatim quotes.
  - **LaTeX:** balanced inline `$...$`, braced PT decimal commas (`$2{,}7$`) in `--lang pt`, outer `$$` lines around multi-row `\begin{align*}`, standalone multi-line `$$...$$` for single equations (never 1-row `align*`, never single-line `$$...$$`, never numbered `\begin{align}`/`\begin{equation}`), use `$\le$`/`$\ge$`/`$\neq$` over ASCII `<=`/`>=`/`/=`.
