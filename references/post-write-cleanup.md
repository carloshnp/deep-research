# Post-Write Cleanup Rules

Run `python3 scripts/post_write_cleanup.py <report.md> [--lang en|pt]` on the assembled report **before** `check_report_style.py` and **before** rendering the `## Sources` block. Use `--check` first to preview counts without writing.

## What the Script Changes

English is the default; `--lang pt` enables Brazilian Portuguese rules.

| Input | English (`en`) | Portuguese (`--lang pt`) |
|:---|:---|:---|
| Em dash in running text | comma and space | comma and space |
| Em dash in a table cell | removed (collapsed to one space) | same |
| Em dash in a heading | colon and space | colon and space |
| En dash range after "between" | `and` (`between 3 and 5`) | `a` (`3 a 5`) |
| En dash between two numbers | `to` (`3 to 5`) | `a` (`3 a 5`) |
| En dash range after "entre" | `to` (`3 to 5`) | `e` (`entre 3 e 5`) |
| Other en dash in running text | comma and space | `a` |
| Scientific notation inside math (`3.77e-04`) | `3.77 \times 10^{-4}` | `3{,}77 \times 10^{-4}` |

Lines with no dashes and no scientific notation are preserved byte for byte. Lines inside fenced code blocks (`` ``` `` or `~~~`) are never modified.

## Limits and Manual Checks

- Only decimal mantissas convert (`3.77e-04` converts; `3e-04` does not), and only inside `$...$` or `$$...$$` math spans.
- **Inline math parity:** the script warns if the count of single `$` signs is odd.
- **Currency signs:** the script warns on `US$` or `R$` followed by digits; escape literal currency signs as `&#36;` (or spell out `USD` / `BRL`) so markdown math parsers do not misread them.
- **Display math layout:** keep `$$` delimiters on standalone lines (`references/math-and-latex-style.md`).

## Order Inside the Rebuild Cycle

Always run cleanup at the right point in the assembly loop (`references/report-assembly.md`):

1. Edit the smallest owning source file (subsection fragment or plan).
2. Re-assemble the body into `outputs/<slug>.md`.
3. Run `python3 scripts/post_write_cleanup.py outputs/<slug>.md [--lang pt|en]`.
4. Run `python3 scripts/check_report_style.py outputs/<slug>.md [--lang pt|en]`.
5. Render `## Sources` last with `python3 scripts/sources.py render --cited-in outputs/<slug>.md --replace-in outputs/<slug>.md`.
6. Run `python3 scripts/sources.py verify outputs/<slug>.md`.

Never run cleanup *after* rendering `## Sources` if a registered title contains punctuation you do not want rewritten; cleaning the body first keeps the rendered Sources block untouched and byte-consistent with the ledger.
