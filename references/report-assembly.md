# Assembling a Section-per-File Report

In `Deep` runs, writers draft one file per subsection under `outputs/sections/subsections/`, and the lead assembles the final report mechanically. Keep subsection files as the single source of truth so fixes rebuild cleanly.

## Order of Operations (Fixed)

1. Verify every subsection file against its Analytic Section Card (`references/subagent-orchestration.md`).
2. Assemble the report body in plan order, applying the heading contract below.
3. Run `python3 scripts/post_write_cleanup.py outputs/<slug>.md [--lang pt|en]` to strip dashes and normalize math notation.
4. Run `python3 scripts/check_report_style.py outputs/<slug>.md [--lang pt|en]` and resolve every hard error in the owning subsection file (then rebuild).
5. Ensure currency dollar signs are written as `&#36;` (or avoid bare `$` outside math) and confirm final counts in the opening verification sentence.
6. Place `## Suggested PDFs/articles for a possible second research pass` immediately **above** the Sources block so re-rendering Sources stays idempotent.
7. Register/verify all sources in the ledger and render the `## Sources` block last:
   `python3 scripts/sources.py render --cited-in outputs/<slug>.md --replace-in outputs/<slug>.md`
8. Run `python3 scripts/sources.py verify outputs/<slug>.md [--evidence --min-coverage 0.5]`.

Running cleanup before `sources.py render` ensures URLs, titles, and rendered citation lines are never modified by prose cleanup. Always provide a title for every registered ledger source so rendered lines stay clean and readable.

## Heading Contract

- Document title: one `# <title>` at the top.
- Sections: `## <n>. <title>`.
- Subsections: `### <n>.<k> <title>`.
- Internal headings inside a subsection body: `####` or deeper.

Let the assembler emit the canonical `### <n>.<k> <title>` line from the frozen plan and demote any `###` headings inside a subsection body to `####`, **strictly skipping fenced code blocks** (`` ``` `` or `~~~`). Key demotion on heading level and fence state, never on a prefix pattern like `^### (?!S\d)`.

## Mechanical Guards for Text Passes

- **Always track fence state** in any script or regex pass over markdown; otherwise `#` comments inside code blocks become headings and diagram labels like `A[Text]` inside Mermaid blocks get corrupted.
- **Edit subsection files, never only the assembled report:** a patch applied only to `outputs/<slug>.md` disappears on the next rebuild. After rebuilding, re-run the full release gate sequence (steps 3 to 8).
- **Keep `## Sources` last:** `sources.py render --replace-in` replaces everything from the last `## Sources` (or `## Fontes`) header to end of file.

## Inline Markdown Links vs. Numeric `[n]` Citations

Numeric `[n]` citations mapped through `scripts/sources.py` are the default because `sources.py verify` checks every inline reference and optional verbatim quote automatically. If a run chooses canonical inline markdown links (`[label](url)`) in `BRIEFING.md`, state that convention in `outputs/<slug>.provenance.md`, still register every source in the ledger to render `## Sources`, and run `sources.py verify` without `--strict`.
