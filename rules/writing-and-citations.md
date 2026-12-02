# Writing and Citation Rules (Phase 3)

Load this file when creating Analytic Section Cards and drafting the report. Full specs: `references/methodology/analytic-card.md`, `references/writing-contract-en.md`, `references/report-prose-style-pt.md`, `references/math-and-latex-style.md`, `references/fact-checking.md`.

## Analytic Section Cards (Freeze Before Drafting)

- **`Standard`:** write all 10-field Analytic Section Cards (`question`, `claim`, `warrant`, `evidence`, `rebuttal`, `confidence`, `worked_case`, `boundary`, `budget`, `file`) in `plans/sections.md` (`templates/template-analytic-card.md`) from `research/synthesis-matrix.md`. Freeze only after `python3 scripts/check_plan.py --tier standard [--mode <mode>] plans/sections.md` exits 0.
- **`Deep`:** write one file per section (`plans/<id>.md`) plus `BRIEFING.md` (`templates/template-briefing.md`). Freeze only after `python3 scripts/check_plan.py --tier deep [--mode <mode>] plans/*.md` exits 0.
- **`Scout`:** no separate plan file; write directly using `templates/template-scout-brief.md` (qualified BLUF verdict, independent evidence, counter-evidence/limits, confidence rationale, open questions, Sources).
- **If a gap closes before drafting starts**, update the pack, matrix, and card before freezing rather than leaving stale "source missing" notes that make writers draft around a hole already filled on disk.

## Synthesis Ownership and Structure

- **The lead owns synthesis:** in `Scout` and `Standard`, the lead writes the synthesis directly. In `Deep`, subsection writers draft individual `outputs/sections/subsections/<id>.<n>-<slug>.md` files strictly from frozen cards and `BRIEFING.md`, while the lead owns cross-section coherence and mechanical assembly (`references/report-assembly.md`).
- **Lead with the verdict (BLUF) and actionable start list when relevant:** when the user's goal is to act or build, open the report with an ordered 5 to 6 step start list pointing to the carrying sections. When a spec or rubric requires a concrete deliverable (comparison, migration plan, sizing table), instantiate one dated worked case rather than only describing how to build one.
- **Make evidence survive translation into action:** whenever the report gives commands or setup steps, include (1) exact repo/filename of every artifact, (2) every required flag/setting the evidence identified, (3) target binary/build/frontend matching the reader's starting point, and (4) a failure/relaxation path with identifying log lines.
- **Date headlines honestly:** when the evidence window is narrower or older than the claim's framing, state the date or coverage boundary right inside the headline or verdict sentence, not buried in a limitations section.

## Prose, Epistemic Clarity, and Formatting

- **Follow Gopen and Swan placement and clean prose rules:** one idea per sentence with subject named, active voice, concrete nouns with units, verb close to subject, new point at sentence end, causal connectives preserved when splitting sentences. No filler openers, no binary contrast cliches, no drama riders, no borrowed authority ("studies show"), no pasted scaffolding labels (`Mechanism:`, `Cause:`, `Effect:`, `Verdict:`, `Confidence:`, `Status:` followed by a colon at line start).
  - English reports: `references/writing-contract-en.md`.
  - Portuguese reports: `references/report-prose-style-pt.md`.
  - Math and LaTeX: `references/math-and-latex-style.md`.
- **Zero em dashes or en dashes anywhere in prose:** write ranges as `N to M` / `between N and M` (EN) or `N a M` / `entre N e M` (PT).
- **Keep paragraphs under 180 words** (one unwrapped line per paragraph in markdown).
- **Write uncertainty and confidence in natural prose, not form labels:** explain confidence level (high, moderate, or low) and its CERQual rationale inline (for example, "Confidence in this estimate is moderate because both benchmarks come from vendor hardware without independent replication"). Distinguish observed facts, assumptions, and analytical judgments.
- **Keep execution/process artifacts out of reader-facing prose:** never leak internal plan IDs (`S2.1`), wave numbers, `BRIEFING`, or orchestration status into the report body.
- **Open with a plain-prose verification status sentence** within the first 1,200 characters naming what verification checks ran and any checks that were skipped or blocked with reasons (never a `Status:` prefix line).
- **Attach basis provenance to every figure:** clearly distinguish `measured` (ran on the described device with saved output), `computed` (arithmetic over listed inputs and named profile), `documented` (from a read cited source), and `recalled` (unverified memory, never load-bearing). Never present a figure for hardware nobody ran on as `measured`.
- **Record lead-introduced facts on disk:** any source or number fetched directly by the lead goes into `outputs/.drafts/<slug>-research-direct.md` with URL and read-status so verifiers can trace it.

## Citation Ledger Discipline

- **Ledger owns all citations (`scripts/sources.py`):** register sources at retrieval time (`build_ledger_from_packs.py` or `sources.py add`), cite exclusively ledger IDs (`[n]`) or the briefing's agreed canonical inline-link convention, and never hand-type a `## Sources` block.
- **Never do pack-label arithmetic:** pack labels (`S1`, `S2`) are local to each file and shift when duplicate URLs collapse in the ledger. Always cite the mapped ledger ID.
- **Fact-checking mode (`references/fact-checking.md`):** for medical, legal, financial, safety, disputed, or high-stakes claims, attach verbatim quotes via `sources.py quote`, flag any unsourced background claim with `[unverified]`, and verify with `--evidence --min-coverage`.
- **Recompute every asserted count by script** (`scripts/count_sources.py`) after the last pack lands, naming the counting unit explicitly (rows vs. distinct URLs vs. read sources) and pooling aggregates rather than averaging per-file means.
