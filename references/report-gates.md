# Report and Plan Gates: Design and Calibration (v2.0.0)

Reference for maintaining the deterministic gates in `scripts/`: `check_packs.py` (Phase 1 source-pack gate), `build_ledger_from_packs.py` (ledger + `ledger-lookup.txt` + quote harvester), `check_plan.py` (Phase 3 plan gate), `post_write_cleanup.py` (dash/sci/ISO currency normalizer), `check_report_style.py` (Phase 4 style/LaTeX/Mermaid/worked-case gate), `sources.py` (citation render + verify), `count_sources.py`, and `build_and_gate.py` (one-shot Phase 4 orchestrator, Deep `--section` fast-gate, and SHA-256 provenance writer).

## Design Principles

1. **Derive every pattern from the skill's own contract.** Match what `rules/` and `references/methodology/analytic-card.md` actually require rather than inventing extra syntax in script code.
2. **Write defective and passing fixtures in `scripts/test_gates.py`.** Whenever a gate changes, add regression tests covering both false negatives (missed defects) and false positives (valid domain prose wrongly blocked), and run `python3 scripts/test_gates.py`.
3. **Never confuse domain vocabulary with process leakage.** A report researching AI subagents legitimately uses the word "subagent". Flag only clear orchestration leakage (`BRIEFING`, `Lead check`, `wave N`, `onda N`, `researcher/verifier/reviewer/writer subagent`, `subagent batch/wave/brief`, `source-pack`, `run root`, `frozen packs`, `evidence freeze`, `protocol.md`, `primary ledger`, `outputs/.drafts/`, `research/attached/`, `cluster O#`, `T1:S2`, `S2.1`).
4. **Skip fenced code blocks everywhere.** Style, dash, currency, label, and word-count checks operate strictly outside `` ``` `` and `~~~` code fences (and currency normalization also skips `$$` display-math blocks and direct verbatim quotes `"..."`).

## Pack Gate (`scripts/check_packs.py`)

Runs at the end of Phase 1 before `build_ledger_from_packs.py`:

- Validates that every `research/T*.md` pack contains valid markdown source tables, canonical URLs (preserving balanced parentheses such as Wikipedia URLs), escaped-pipe cell integrity, and explicit read-status labels (`(read)`, `(URL verified, not read in full)`, `discovery-only`).

## Plan Gate (`scripts/check_plan.py`)

Validates the 10-field Analytic Section Card (`question`, `claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`, `boundary`, `budget`, `file`):

- **Hard failures (exit 1):**
  - Unedited template (`templates/template-analytic-card.md`) or zero `### <id>` cards found.
  - Missing, empty, placeholder (`TBD`, `TODO`, `N/A`, `...`, `<...>`), or unknown fields (explicitly flags retired pedagogical fields `reader`, `entry`, `principle`, `instance`).
  - `budget` outside tier bounds (`150` to `1350` for `--tier standard`; `250` to `1200` for `--tier deep`).
  - Duplicate `file` targets across cards or raw pack labels (`T1:S2`) inside `evidence` instead of mapped ledger IDs `[n]`.
  - `confidence` not starting with a calibrated level (`high`, `moderate`, `low` / `alta`, `moderada`, `baixa`) followed by a rationale naming a falsifier or key assumption.
  - Zero substantive `rebuttal` cards across the checked plan (all cards set to `none`).
  - Zero substantive `worked_case` cards when `--mode comparative|causal|mlr` or `--require-worked-case` is set.

## One-Shot Phase 4 Gate & Deep Fast-Gate (`scripts/build_and_gate.py`)

- **Full report mode (`--report`):** Runs in strict order: `check_plan.py` -> optional `--assemble` (Deep subsection assembly) -> `sources.py sync-clusters` -> `post_write_cleanup.py` -> `sources.py render --replace-in` -> `check_report_style.py` (printing inline `LINE:` previews and up to 20 long-sentence previews) -> `sources.py verify` (blocking dangling, `verified_unread`, and `discovery-only` citations; extracting inline `[n]:` colon citations properly; scrubbing bibliographic en-dashes and snowball tags in `## Sources`) -> `count_sources.py` -> lexical body-word & italicized verbatim-quote SHA-256 `provenance.md`. Prints `ALL GATES PASSED` and stops immediately on success.
- **Deep subsection fast-gate (`--section <file>`):** Runs cleanup, `check_report_style.check_section()`, and ledger dangling/unread citation checks on one subsection file in ~0.1s so parallel Deep writers verify independently and stop immediately.

## Report Style Gate (`scripts/check_report_style.py`)

Runs inside `build_and_gate.py` (or standalone after `post_write_cleanup.py`):

- **Hard failures (exit 1):**
  - Zero or more than one level-1 heading (`# `).
  - Missing verification status sentence within the first 1,200 characters (broadened zero-FP EN/PT matcher with phrasing hint on failure).
  - Internal plan/section/pack/cluster IDs, pipeline jargon, inclusive citation ranges (`[8]-[12]`), backticked cited quotes (`` `"..."` [n] ``), or glued backticked basis tags.
  - Pasted form-label lines (plain or bolded `Confidence:`, `Verdict:`, etc.), filler openers/riders (`It is worth noting`, `Importantly,`, `Vale ressaltar`, `Note que`, `Convém notar`, etc.), em/en dashes, or ASCII ` -- ` dashes.
  - Currency & LaTeX collisions: raw `R$`/`US$` outside code/quotes (cleanup auto-normalizes to ISO `BRL`/`USD`), backtick currency spam (`> 5`), unbalanced inline `$`, unbraced PT decimal commas in math (`$2,7$`), numbered `\begin{align}`/`\begin{equation}`, single-row `align*`, or single-line `$$...$$`.
  - Mermaid defects: `<br/>`/`&gt;`, `stateDiagram` `id["..."]`, PT decimal commas or length mismatches in `xychart-beta`, or `> 80x` linear dynamic range in `xychart-beta`.
  - Structure & craft defects: missing `> [!example]` (6-movement anatomy) or `>= 1 > [!warning]` (on full reports `>= 1,500w`) in analytical modes; stacked callouts; duplicate callout badges; collapsed `[!type]-` callouts; tables missing standalone bold `**Title**` above or using non-italic `Note:`/`Nota:` below; sections `> 850w` without `###`/`####` subheadings; skipped heading levels (`# -> ####` or `## -> ####`) or duplicate `##`/`###` titles; paragraphs `> 180w`; numeric-tuple prose walls (`>= 15` numbers in 1 paragraph or 3 consecutive paragraphs `>= 9`); 5 consecutive prose paragraphs (`>= 45w`) without a visual break; any sentence `> 55w` or `> 12` sentences `> 40w`.
- **Warnings (exit 0):**
  - Individual sentences `41` to `55` words, dense numeric paragraphs (`12` to `14` numbers), missing `*Note:*`/`*Nota:*` table captions, ASCII `->` arrows, bullet density above `25` per `1,000` words (`>= 12` bullets), and body-vs-plan lexical budget drift (`> 1.25x` or `< 0.70x`).
