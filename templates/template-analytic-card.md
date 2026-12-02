# Analytic Section Plan: <report-slug> <section-id>

> Built in Phase 3 from `research/synthesis-matrix.md` and frozen BEFORE drafting.
> Output path: `plans/sections.md` (`Standard`) or `plans/<section-id>.md` (`Deep`).
> Gate: `python3 scripts/check_plan.py --tier <standard|deep> [--mode <mode>] <this-file>`.
> Spec: `references/methodology/analytic-card.md`.

## Section Metadata

- **id:** <section-id>
- **title:** <section title>
- **mode:** <scoping | comparative | causal | mlr>
- **target words:** <sum of subsection budgets>
- **matrix source:** `research/synthesis-matrix.md`

## Entries

### <section-id>.<n> <subsection title>

- **question:** <one analytical question this subsection answers>
- **claim:** <one qualified verdict or finding sentence, bottom line up front>
- **warrant:** <causal mechanism or analytical bridge linking evidence to claim>
- **evidence:** <independent ledger/pack IDs, voices, WoE ratings, exact numbers with units, and collapsed echoes>
- **rebuttal:** <strongest counter-evidence, competing hypothesis, or boundary condition; or `none: <reason>` if purely descriptive>
- **confidence:** <high | moderate | low> (<CERQual rationale>; key assumption and falsifier)
- **worked_case:** <concrete dated example, sizing calculation, or comparison walkthrough; or `none: <reason>`>
- **boundary:** <what this subsection excludes and where that material lives>
- **budget:** <integer word target: 150 to 900 for standard, 250 to 1200 for deep>
- **file:** <outputs/sections/subsections/<id>.<n>-<slug>.md or target section anchor>

(repeat one `### <id> <title>` card per subsection)

## Open Questions and Risks

- <remaining evidence gaps or assumptions that could shift before delivery>

## Freeze Checklist

- [ ] Every card was populated from `research/synthesis-matrix.md`, not drafted before Phase 2
- [ ] Every card states a falsifiable/checkable `claim` and explicit `warrant`
- [ ] At least one card carries a substantive `rebuttal` (and >= 1 substantive `worked_case` in `comparative`/actionable runs)
- [ ] `python3 scripts/check_plan.py` exits 0
