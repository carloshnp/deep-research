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
   This auto-writes compact `research/ledger-lookup.txt` (`<pack>:<label> -> [<id>] (<read_status>) <title> | Q: "..."`). Read `research/ledger-lookup.txt` directly instead of running ad-hoc JSON inspection scripts.
2. **Turn 2 (Merged Parallel Pre-Calc + Matrix + Telegraphic Plan):** Write ALL THREE in parallel in ONE turn:
   - `<run-root>/scripts/precalc.py`: **stdlib-only** (`math`, `fractions`, `statistics`, never `sympy`/`numpy`), asserting every derived ratio, broker/venue-specific tax and fee chain (consistent compounding across legs, explicit unit-size vs lot-size checks), capacity/token budget, `xychart-beta` curve array (harmonized single-scale denominators matching rounded prose values), and threshold inequality. **Never mention this script filename in reader-facing report prose.**
   - `research/synthesis-matrix.md`: compact, high-signal tables with (1) Source Appraisal & Origin Clusters (`O1..Ok`, collapsing echoing mirrors onto one ID), (2) Concept Matrix (`scoping`/`mlr`) or ACH/Criteria Matrix (`comparative`/`causal`, marking diagnostic `-`/`--` rows), (3) Contradictions & Heterogeneity Reconciliation, (4) Key Assumptions Check (KAC) & concrete Falsifiers, and (5) GRADE-CERQual Confidence Summary (`high`/`moderate`/`low`).
   - `plans/sections.md`: **6 to 8 telegraphic 10-field Analytic Section Cards** (10 to 25 words per field; calibrate total plan sum honestly to **5,400 to 6,600 words** with per-card cap `1,350w`, targeting crisp **5,800 to 7,200 body words** within `+/- 15%` of the plan sum; check `target words:` equals the exact sum of budgets).
3. **Turn 3 (Combined Pre-Calc + Cluster Sync + Plan Freeze):** Run ONE combined command:
   ```bash
   python3 scripts/precalc.py && \
   python3 <SKILL_DIR>/scripts/sources.py --ledger research/ledger.json sync-clusters research/synthesis-matrix.md && \
   python3 <SKILL_DIR>/scripts/check_plan.py --tier standard --mode <mode> plans/sections.md
   ```
   Fix any card defect via surgical edit and re-run once.
4. **Turn 4 (Clean Pass-1 Draft + First Gate Check):** Write `outputs/<slug>.md` adhering strictly to Sections 2 to 4 below: keep each analytical `##` section crisp (**3 to 4 paragraphs of 60 to 95 words + 1 compact table or worked case = 750 to 1,050 words max per section**, landing total body cleanly at **5,800 to 7,000 words**, `<= 1.20x` plan sum) and keep sentences punchy (`<= 35w`) so the gate passes on Shot 1! Then run `build_and_gate.py` ONCE. If any `[style] -> FIX IN` error prints with inline `LINE:` excerpts, patch ONLY those exact lines via surgical edits (**NEVER rewrite the whole report with a full file overwrite!**).
5. **Turn 5 (Parallel Dual Independent Review):** Dispatch **two independent workers in parallel** (inline compact prompts, zero extra brief-file turns; hand both the report path, `research/T*.md`, `research/synthesis-matrix.md`, and `research/attached/`):
   - **Factual Verifier:** checks (a) citation precision/recall and verbatim quotes, (b) source-direction fidelity, causal-vs-observational precision (never turn an observational stat like "saw >25%" into a causal guarantee "generates >25%"), operational-heuristic vs primary-source attribution, secondary-summary disclosure for paywalled primary tables, and subgroup-vs-overall effect-size attribution, (c) illustrative pack commentary vs primary source attribution, (d) unit-size vs lot-size multipliers, printed-string reproducibility for any character count, and venue-specific tax/fee recomputation (never silently borrow another broker's tax rate), (e) harmonized `xychart-beta` scales/locale formatting and visual traceability between Executive Summary headline bounds and analytical tables, and (f) zero unread/`discovery-only` factual citations and zero stale self-reported source counts.
   - **Adversarial Reviewer:** checks protocol scope alignment (declaring any explicit task override without leaking filenames), circular reporting (no same-cluster echo inflation), heterogeneity/reconciliations carried from matrix into prose, KAC/falsifiers, CERQual confidence calibration across sections, word-budget discipline (`<= 1.25x` plan), and Monday-morning actionability.
   Both return concise `FATAL` / `MAJOR` / `MINOR` lists (save to `outputs/.drafts/audit-factual.md` and `audit-adversarial.md` if helpful).
6. **Turn 6 (Surgical Fixes + One-Shot Final Gate & Provenance):** Patch ONLY genuine `FATAL`/`MAJOR` findings and any flagged `LINE:` defects via surgical edits (**NEVER rewrite passing sections or overwrite the whole report!**) and run ONE final command:
   ```bash
   python3 <SKILL_DIR>/scripts/build_and_gate.py \
     --report outputs/<slug>.md --lang <en|pt> --tier standard --mode <mode> \
     --ledger research/ledger.json --matrix research/synthesis-matrix.md \
     --write-provenance outputs/<slug>.provenance.md
   ```
   **Once `ALL GATES PASSED` prints, STOP IMMEDIATELY and report.**

### Deep Tier (Sequenced Parallel Waves)
- **Wave 1 (Coordinator):** Read packs + run combined ledger/count command (creates `research/ledger-lookup.txt`) + write `<run-root>/scripts/precalc.py`, `research/synthesis-matrix.md`, telegraphic `plans/01..NN.md` (one file per section), and compact `BRIEFING.md` (`<= 250w`: target reader, language, ISO currency rule, ledger map summary). Validate via `python3 scripts/precalc.py && python3 <SKILL_DIR>/scripts/sources.py --ledger research/ledger.json sync-clusters research/synthesis-matrix.md && python3 <SKILL_DIR>/scripts/check_plan.py --tier deep --mode <mode> plans/*.md`.
- **Wave 2 (Parallel Section Writers with Fast Per-Section Gate):** Dispatch parallel section writers (max 4 concurrent) writing disjoint `outputs/sections/subsections/<id>.<n>-<slug>.md` files directly from their frozen `plans/<id>.md`, `BRIEFING.md`, `research/ledger-lookup.txt`, and cited packs. Each writer verifies ONLY its own file with:
  ```bash
  python3 <SKILL_DIR>/scripts/build_and_gate.py --section outputs/sections/subsections/<file>.md --lang <en|pt> --ledger research/ledger.json
  ```
  and **STOPS IMMEDIATELY** once `SECTION GATE PASSED` prints.
- **Wave 3 (Assembly -> Parallel Audits -> Surgical Fix -> One-Shot Release):** Assemble with `build_and_gate.py --assemble --title "<Title>" ...`, run parallel Factual Verifier + Adversarial Reviewer, apply surgical edits ONLY in owning subsection files, and re-run `build_and_gate.py --assemble ... --write-provenance outputs/<slug>.provenance.md`. Stop immediately on `ALL GATES PASSED`.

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
- **budget:** <integer 150..1350; calibrate total plan sum honestly to 5400..6600w for Standard>
- **file:** <outputs/slug.md#sec-1-1 or outputs/sections/subsections/01.1-slug.md>
```

- **Hard card gates:** unique `file` per card; NEVER write raw pack labels (`T1:S2`) in `evidence` (use mapped ledger IDs `[n]`); EVERY `confidence` must name a falsifier or key assumption; `>= 1` substantive `rebuttal` across the plan; `>= 1` substantive `worked_case` in `comparative`/`causal`/`mlr`. Stay disciplined per section (`<= 1.15x` each card budget) so total body prose lands at a crisp **5,800 to 7,200 words** (`<= 1.25x` frozen plan sum; never drift to 8,500+ words).

---

## 3. Final-Report Structure, Worked Cases, Tables & Visuals

- **Opening (first 1,200 chars):**
  1. Single `# <Report Title>` (dated honestly to the evidence window).
  2. **Two crisp sentences (`<= 30w` each, NEVER a single 60-word run-on!)** stating verification status (citation verification, arithmetic verification, independent factual and adversarial review), any blocked/unread channels, and **any explicit scope/language override relative to the initial research protocol** (use "initial protocol" or "initial scope", never the word `briefing`), without leaking internal filenames or pipeline jargon (`protocol.md`, `primary ledger`, `run root`, `source-pack`, `frozen packs`, `pacotes congelados`, `evidence freeze`, `pack summary`, `task brief`, `outputs/.drafts/`, `research/attached/`).
  3. One compact **`> [!summary]` Executive Verdict callout** (3 to 5 crisp causal bullets `<= 140w` citing `[n]`; ensure every headline number/bound also appears directly in its corresponding analytical table), followed by an ordered **5 to 6 step Monday-morning start list** with exact repo/filenames, required flags/settings, target environment, and failure/fallback paths.
- **Disciplined Callouts (always expanded, zero stacked back-to-back callouts without prose between them, zero duplicate prefixes like `[!example] Exemplo:`, zero bold titles):**
  - `> [!summary]` (1 BLUF at top, optional 1 closing synthesis).
  - `> [!example]` (1 to 3 concrete worked cases following the 6 movements below).
  - `> [!warning]` (`>= 1` required: concise 2 to 4 line operational trap, hard deadline/limit, or concrete falsifier).
  - `> [!note]` (concise 2 to 4 line term/method recap right before first use, only when needed).
- **Structured Worked Cases (`> [!example]`, 6 Mandatory Movements, 250 to 500 words):** Every substantive `worked_case` promised in `plans/sections.md` MUST appear as its own standalone 6-movement `> [!example]` block (one case per box, never pack 3 sub-cases into one callout or compress into a 1-paragraph snippet), and any character/string count MUST match the exact printed string shown inside the box.
  ```markdown
  > [!example] Descriptive Title (no "Example:"/"Exemplo:" prefix)
  > **Scenario and Inputs:** (PT: **Cenário e dados:**) Self-contained dated inputs, units, exact strings/parameters, and target question [n].
  >
  > **Assumptions and Applicability:** (PT: **Premissas e aplicabilidade:**) Preconditions, date/version bounds, and plain unbackticked basis (measured/computed/documented; PT: medido/calculado/documentado).
  >
  > **Qualitative Expectation:** (PT: **Expectativa qualitativa:**) 1 to 2 sentences predicting direction/regime/order of magnitude before computing.
  >
  > **[Descriptive Step-by-Step Analysis]:** Explicit symbolic formula, unit conversions, and intermediate substitutions in multi-row `\begin{align*}` wrapped in `> $$` (or clean breakdown table), zero skipped steps.
  >
  > **Verification:** (PT: **Verificação:**) Independent sanity check (dimensional/ratio check, cross-formula check, or reconciliation against an observed case).
  >
  > **Sensitivity and Perturbation:** (PT: **Perturbação e sensibilidade:**) 2 to 4 crisp bullet points (`> - `) varying one load-bearing parameter at a time (never a 130-word wall!) showing the exact threshold that confirms or flips the verdict.
  ```
- **Table-vs-Prose Separation (NEVER pack `>= 15` numeric values in one paragraph or 3 consecutive numeric-heavy paragraphs: hard gate error!):**
  - Keep **one clean schema per table** (never merge two unrelated datasets with slash-combined column headers) and put multi-item comparisons (fees, RPMs, benchmarks, cohorts, Key Assumptions, options, contradictions) into clean Markdown tables (or compact bullets) with: (1) standalone bold `**Descriptive Table Title**` + blank line above, (2) an **operational/decision interpretation column**, (3) compact `*Note: ...*` / `*Nota: ...*` caption below (units, date, and plain unbackticked basis stated once for the table), and (4) prose below interpreting **2 to 3 contrasting archetypes** instead of reciting every row.
- **Heading Hierarchy & Paragraph Rhythm:**
  - **Never skip heading levels or create redundant single-child wrappers:** use `##` directly under `#` (never `# -> ####`!), `###` under `##`, and `####` only under `###`. Never create a redundant single `### X.1` wrapper directly under `## X.` with zero sibling `### X.2`: either put prose under `## X.` and split sections `> 800w` with **2+ thematic `###` subheadings**, or split `## X.` into 2+ sibling `###` subsections (using `####` inside any `###` `> 800w`; hard fail `> 850w` without subheadings).
  - Keep each analytical section crisp (**3 to 4 paragraphs of 60 to 95 words** + 1 compact table or worked case = **750 to 1,050 words max**; hard paragraph cap `180w`) and sentences punchy (**15 to 28 words**; hard fail `> 55w`; hard fail if `> 12` sentences exceed `40w`). Aim for `<= 8` sentences over `35w` on Pass 1 so zero style retries are needed.
- **Deterministic Mermaid Visuals (1 `flowchart LR/TD` + 1 `xychart-beta` per report where clarity gains):**
  - Proper accents/Unicode in titles and labels (`mês`, `ação`, `opção`, `≤`, `≥`); quote flowchart labels with parens `id["Label (info)"]`; zero `<br/>`, `&gt;`, or `stateDiagram` `id["..."]`.
  - In `xychart-beta`: plot **only directly comparable metrics on one exact unit/scale** within `< 80x` dynamic range (never collapse 0.1% bars against a 60% bar on one linear axis), **name every plotted series directly inside `title "..."`** as well as the 1-line `*Note: ...*` legend below, match exact rounded values to prose, use ASCII `.` decimals in `[...]`, match `x-axis` length, and state sample size `n` if small.

---

## 4. Prose, Epistemic, Citation & Formatting Hard Gates (Pass on Shot 1)

- **Epistemic honesty in prose:** express `high`/`moderate`/`low` (`alta`/`moderada`/`baixa`) confidence and rationale naturally inside **every major analytical section** (carry every `moderate`/`low` caveat and every heterogeneity reconciliation from `synthesis-matrix.md` into the body). State evidentiary basis naturally in the report language (`measured`/`computed`/`documented` in EN; `medido`/`calculado`/`documentado` in PT) once per table or worked-case caption rather than repeating `(basis: ...)` throughout prose or wrapping basis words in backticks. Embed **2 to 4 short plain verbatim quotes** (`"..." [n]`, never backticked `` `"..."` ``) on the highest-stakes legal, policy, or empirical claims. Never invent external form names, clauses, or specs absent from the read packs.
- **Citations:** verify each `[n]` against `research/ledger-lookup.txt` before citing (never guess a neighbor ID for a study absent from the ledger); cite ONLY `(read)` ledger IDs `[n]` (never `discovery-only`, never `(URL verified, not read in full)`, never inclusive ranges like `[8]-[12]` or `[8] a [12]`, max 3 citations per sentence). Every analytical `##` section must carry citations. Do not double-cite echoing sources from the same Origin Cluster on one line as if independent.
- **Closing order (fixed for idempotent `render --replace-in`):** place `## Suggested PDFs/articles for a possible second research pass` (PT: `## Sugestões de leitura para uma segunda rodada`) immediately **above** `## Sources`, listing **concrete unread/paywalled titles, DOIs, or official portal URLs** (never generic TODO topics).
- **Zero surface defects:**
  - Zero em/en dashes or ASCII ` -- `; zero filler openers/riders (`It is worth noting`, `Importantly,`, `Crucially,`, `Notably,`, `Vale ressaltar`, `Cabe destacar`, `Note que`, `Observe que`); zero form-label lines (plain `Confidence:` or bold `**Verdict:**`, `- **Status:**`); zero leaked pack/plan/cluster IDs (`S2.1`, `T1:S2`, `cluster O4`, `BRIEFING`).
  - Expand every technical acronym AND never leave framework shorthand (`WoE`, `KAC`, `ACH`, `CERQual`) or specialized abbreviations (`PET-PEESE`, `SLIM`, `NOTO`, `EAV`, `C2PA`, `DTE`, `TVL`, `SRS`, `KR-20`) unexpanded on first appearance (prefer plain words like "Weight of Evidence" and "Key Assumptions").
  - **Currency (clean ISO everywhere):** write ISO **`BRL 200` / `USD 15`** consistently across prose, tables, and `\text{BRL}`/`\text{USD}` inside LaTeX math (zero `$` math collisions, zero `R&#36;` raw HTML entities, zero `R\$`, and **NEVER backtick currency** like `` `R$ 200` ``; bare `R$`/`US$` outside quotes is auto-normalized to `BRL`/`USD` by cleanup). Preserve original symbols inside direct verbatim quotes `"..."`.
  - **LaTeX:** balanced inline `$...$`, braced PT decimal commas (`$2{,}7$`) in `--lang pt`, outer `$$` lines around multi-row `\begin{align*}`, standalone multi-line `$$...$$` for single equations (never 1-row `align*`, never single-line `$$...$$`, never numbered `\begin{align}`/`\begin{equation}`), use `$\le$`/`$\ge$`/`$\neq$` over ASCII `<=`/`>=`/`/=`.
