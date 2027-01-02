# Verification and Delivery Rules (Phase 4)

Load this file after drafting is complete, before final delivery. Orchestration mechanics for multi-agent audits: `references/subagent-orchestration.md`. Assembly order: `references/report-assembly.md`. Gate design: `references/report-gates.md`.

## Dual Independent Review (Standard and Deep)

Never let the drafting agent stand in as sole reviewer for `Standard` or `Deep`. Run two distinct roles (in parallel in `Standard`, or as audit waves in `Deep`), handing both the draft, source packs, synthesis matrix, and any user-supplied basis document:

1. **Factual Verifier (Citation Precision, Recall, and Arithmetic):**
   - Check **citation precision** (Liu et al. 2023): does the exact fetched source text actually support the specific molecular claim (with qualifiers intact, Gunjal and Durrett 2024), or does the sentence over-extrapolate? When `protocol.md` sets `save_downloads: no`, raw files are intentionally absent from `research/downloads/`; audit against `research/T*.md` excerpts and re-fetch selectively if needed rather than flagging missing downloads as a defect.
   - Check **citation recall**: flag any load-bearing factual claim lacking a read source or explicit `[unverified]` marker.
   - Verify verbatim quotes, timestamps, software/model versions, and that cited studies reflect their final amended or pre-registered arm rather than a superseded pilot.
   - Recompute derived numbers, totals, ratios, and tables in Python; flag boundary cells inside error bars rather than presenting them as sharp cutoffs.
   - Confirm summary sentences still match the tables they restate.
2. **Adversarial Reviewer / Red-Team (ICD 203 & Epistemic Rigor):**
   - Check whether each major claim survives the strongest counter-example inside the report's own evidence.
   - Flag **circular reporting** (dependent echoes presented as independent corroboration) and **naive vote-counting**.
   - Flag **assumption-as-fact drift**, missing **falsifiers**, or confidence ratings inflated above what CERQual supports.
   - Walk the deliverable as a stranger: verify headlines match the freshness window, actionable steps can actually be followed on Monday morning, and no process notes leaked.

Grade findings as `FATAL`, `MAJOR`, or `MINOR`. Fix every `FATAL` (and substantive `MAJOR`) before delivery. Keep a resolution log mapping each finding to the verification check used and its disposition. In `Scout`, the lead performs a compact self-review covering the same checklist into `outputs/.drafts/<slug>-verification.md`. If an independent review could not run, declare that explicitly in the report's opening status sentence.

## Smallest-File Edits and Proof of Landing

- **Edit the smallest owning file** (subsection fragment, card, or pack) and rebuild; never hand-edit an assembled report alone.
- **Verify every multi-change fix on disk:** never trust a fixer's summary report. Assert **both** directions per change: presence of the replacement wording AND absence of the removed wording (checking exact target uniqueness before writing). Re-run counts and re-verify pack/ledger IDs after edits.

## Deterministic Release Gate Sequence (One-Shot Unified CLI)

Run the unified release gate on the assembled report (`outputs/<slug>.md`) and require exit 0:

```bash
python3 scripts/build_and_gate.py \
  --report outputs/<slug>.md --lang <en|pt> \
  --tier <scout|standard|deep> --mode <scoping|comparative|causal|mlr> \
  --ledger research/ledger.json --matrix research/synthesis-matrix.md \
  --write-provenance outputs/<slug>.provenance.md
```

(Add `--assemble --title "<Report Title>"` for `Deep` subsection assembly, and `--evidence --min-coverage 0.5` in high-stakes fact-checking mode.) `build_and_gate.py` runs in exact order: `check_plan.py` -> optional assembly -> `sources.py sync-clusters` -> `post_write_cleanup.py` -> `sources.py render --replace-in` -> `check_report_style.py` (with error-first `-> FIX IN` routing) -> `sources.py verify` (blocking `discovery-only` and unread citations) -> `count_sources.py` -> exact byte count and SHA-256 `provenance.md`. Fix ONLY the exact `-> FIX IN` lines via targeted edits (never rewrite passing sections) and stop immediately when `ALL GATES PASSED` prints.

Note on section order: because `sources.py render --replace-in` rewrites from `## Sources` to EOF, place `## Suggested PDFs/articles for a possible second research pass` immediately **above** `## Sources` so re-rendering the Sources block stays idempotent and never wipes the follow-up list.

## Delivery Artifacts and Response Contract

- **Primary report:** `outputs/<slug>.md` (or `papers/<slug>.md` for paper-style drafts).
- **Provenance sidecar:** `outputs/<slug>.provenance.md` recording date, depth tier, research mode, rounds/waves, source counts from `count_sources.py` (naming rows, distinct URLs, read-status split, and origin clusters), retrieval routes, freshness window, verification status (`PASS`, `PASS WITH NOTES`, `BLOCKED`), artifact paths, final byte count, and SHA-256 hash.
- **Blocked or partial work still delivers artifacts on disk**, never chat-only output, with explicit gaps in the status sentence and provenance sidecar.
- **Chat response format:** verify every delivered file exists on disk before replying. Default to a concise summary with clickable file links and any blocked checks. If the user asks what was found or asks for an explanation, switch to a clear walkthrough (current state, what the evidence found, confidence/tensions, what to do next) with numbers inline and no process chatter.
- **Optional downstream variants:** for shipping a companion code/scaffold artifact, running a queued second pass, relocating the artifact tree, patching a live repo, or ingesting into an LLM wiki, load `references/addons/delivery-variants.md` or `references/addons/llm-wiki-ingestion.md`.
