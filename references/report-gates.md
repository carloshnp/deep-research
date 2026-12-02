# Report and Plan Gates: Design and Calibration

Reference for maintaining the deterministic gates in `scripts/`: `check_plan.py` (Phase 3 plan gate, run before drafting), `check_report_style.py` (Phase 4 report gate, run after cleanup and before the Sources block), `count_sources.py`, `build_ledger_from_packs.py`, `sources.py`, and `post_write_cleanup.py`.

## Design Principles

1. **Derive every pattern from the skill's own contract.** Match what `rules/` and `references/methodology/analytic-card.md` actually require rather than inventing extra syntax in script code.
2. **Write defective and passing fixtures in `scripts/test_gates.py`.** Whenever a gate changes, add regression tests covering both false negatives (missed defects) and false positives (valid domain prose wrongly blocked), and run `python3 scripts/test_gates.py`.
3. **Never confuse domain vocabulary with process leakage.** A report researching AI subagents legitimately uses the word "subagent". Flag only clear orchestration leakage (`BRIEFING`, `Lead check`, `wave N`, `onda N`, `researcher/verifier/reviewer/writer subagent`, `subagent batch/wave/brief`).
4. **Skip fenced code blocks everywhere.** Style, dash, label, and word-count checks must operate strictly outside `` ``` `` and `~~~` code fences.

## Plan Gate (`scripts/check_plan.py`)

Validates the 10-field Analytic Section Card (`question`, `claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`, `boundary`, `budget`, `file`):

- **Hard failures (exit 1):**
  - Unedited template (`templates/template-analytic-card.md`) or zero `### <id>` cards found.
  - Missing, empty, placeholder (`TBD`, `TODO`, `N/A`, `...`, `<...>`), or unknown fields (explicitly flags retired pedagogical fields `reader`, `entry`, `principle`, `instance`).
  - `budget` outside tier bounds (`150` to `900` for `--tier standard`; `250` to `1200` for `--tier deep`).
  - `confidence` not starting with a calibrated level (`high`, `moderate`, `low` / `alta`, `moderada`, `baixa`) followed by a rationale.
  - Zero substantive `rebuttal` cards across the checked plan (all cards set to `none`).
  - Zero substantive `worked_case` cards when `--mode comparative` or `--require-worked-case` is set.

## Report Style Gate (`scripts/check_report_style.py`)

Runs after `post_write_cleanup.py` and before `sources.py render`:

- **Hard failures (exit 1):**
  - Zero or more than one level-1 heading (`# `).
  - Missing verification status sentence within the first 1,200 characters (supports both English and Portuguese, and accepts either "all checks ran" declarations or explicit naming of skipped/blocked checks).
  - Internal plan/section IDs (`S2.1`, `S5.5`) or orchestration process words in prose.
  - Pasted form-label lines (`Confidence:`, `Basis:`, `Verdict:`, `Decision:`, `Status:` in EN; `Confiança:`, `Base:`, `Veredito:`, `Decisão:`, `Status:` in PT) outside code fences.
  - Any single prose paragraph exceeding 180 words.
  - Any em dash (`\u2014`) or en dash (`\u2013`) in prose outside code fences and outside the `## Sources` block.
- **Warnings (exit 0):**
  - Any sentence over 40 words (Unicode-aware splitter ignoring common abbreviations like `et al.`, `Fig.`, `e.g.`, `i.e.`).
  - Bullet density above 25 bullets per 1,000 prose words once there are at least 12 bullets.
