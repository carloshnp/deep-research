# The Deep-Research Pipeline (SALSA + MLR)

End-to-end 5-phase methodology for source-heavy investigations at three depths (`Scout`, `Standard`, `Deep`) and four inquiry modes. Grounded in `references/methodology/research-evidence.md`. Each phase has named inputs, concrete artifacts, and exit checks. Do not reorder phases: in open research, section plans are written **after** evidence appraisal and synthesis, never before retrieval.

## Source-of-Truth Chain

```text
<run-root>/
  protocol.md                                  Phase 0: Research Protocol (approved before heavy search)
  research/
    _common.md                                 Phase 0/1: shared environment facts and save_downloads policy
    downloads/<thread>/                        optional raw fetched files (default on in Scout; opt-in in Standard/Deep)
    T<n>-<angle>.md                            Phase 1: source packs with read-status and verbatim excerpts
    synthesis-matrix.md                        Phase 2: WoE appraisal, independence clusters, Concept/ACH matrix, CERQual
  plans/
    sections.md                                Phase 3 (Standard): Analytic Section Cards, frozen before drafting
    <section-id>.md                            Phase 3 (Deep): one frozen Analytic Section Card file per section
    v<n>/                                      archived superseded plans on revision
  BRIEFING.md, BRIEFING-<wave>.md              Phase 3 (Deep): standing specs for worker waves
  outputs/
    .drafts/<slug>-*.md                        working drafts, lead direct notes, verification logs
    sections/subsections/<id>.<n>-<slug>.md    Phase 3 (Deep): working prose, one file per subsection
    <slug>.md                                  Phase 4: final verified report (delivered artifact)
    <slug>.provenance.md                       Phase 4: provenance sidecar (counts, routes, hashes, checks)
```

Pick a durable run root outside temporary scratch directories (for example `~/research/<slug>/`) before the first write. On revision, edit the smallest owning file (pack, matrix, card, or subsection) and rebuild; never patch an assembled report in place without updating its source files.

## Research Modes (Select in Phase 0)

Choose the primary inquiry mode (or a clearly stated hybrid) in `protocol.md`. The mode governs search angles, synthesis matrix shape, and mandatory deliverables:

| Mode | Best For | Primary Methodology | Mandatory Synthesis Artifact |
|:---|:---|:---|:---|
| `scoping` | Mapping an unfamiliar landscape, taxonomy, ecosystem, or state of a field | Scoping review (Grant and Booth 2009; JBI PCC) | Concept Matrix (Webster and Watson 2002) with explicit coverage gaps |
| `comparative` | Choosing between tools, architectures, policies, or strategies under constraints | Decision synthesis + ACH + worked case (Booth SPICE; Heuer) | Criteria x Options Matrix + ACH trade-offs + >= 1 concrete `worked_case` |
| `causal` | Investigating why X happens, debugging root causes, auditing disputed claims or controversies | ACH + Key Assumptions Check + Popay heterogeneity analysis | ACH Evidence x Hypothesis Matrix + explicit falsifiers/signposts |
| `mlr` | Combining academic state-of-the-art with practitioner state-of-the-practice (engineering, ML, security) | Multivocal Literature Review (Garousi et al. 2019) | Concept Matrix tagging formal vs. grey voice + WoE A/B/C appraisal |

## Fractal Depth Tiers (`Scout`, `Standard`, `Deep`)

The same SALSA epistemology governs all three tiers. Depth scales execution shape and artifact granularity, never epistemic honesty.

| Dimension | `Scout` (lightweight) | `Standard` (mandatory, compact) | `Deep` (mandatory, full) |
|:---|:---|:---|:---|
| **Use for** | Single fact, narrow question, quick verification, "what is X" | Comparisons, surveys, decision briefs, multi-facet questions | Publication-grade, architecture-grade, or high-stakes investigations |
| **Phase 0: Protocol** | Inline mini-protocol (3 to 5 lines in notes: question, mode, disconfirming angle, `save_downloads: yes` by default) | `protocol.md` + channel/host probes + user approval (scope forks + save-downloads question) | Full `protocol.md` + probes + schedule/envelope check + user approval (scope forks + save-downloads question) |
| **Phase 1: Search** | Lead only; >= 3 distinct angles including >= 1 disconfirming angle + SIFT | 2 to 4 parallel perspective workers + explicit disconfirming pass + 1 snowballing hop | Iterative waves until evidential saturation; backward + forward snowballing; full MLR coverage |
| **Phase 2: Appraisal & Synthesis** | Inline checks inside brief (source independence, quick WoE sanity check) | `research/synthesis-matrix.md` (WoE A/B/C, independence clustering, Concept/ACH matrix, CERQual) | Full `research/synthesis-matrix.md` + KAC (assumptions/falsifiers) + coverage map |
| **Phase 3: Plan & Draft** | Single brief using `templates/template-scout-brief.md` (mini-Toulmin structure) | Frozen `plans/sections.md` (`check_plan.py --tier standard`), lead synthesizes & drafts | Frozen `plans/<id>.md` per section (`check_plan.py --tier deep`), subsection writers + mechanical assembly |
| **Phase 4: Verify & Deliver** | Self-review + `sources.py verify` + `post_write_cleanup.py` + `check_report_style.py` | Independent Factual Verifier + Adversarial Reviewer (parallel) + all deterministic gates | Wave audits (factual + adversarial) -> fixers -> assertion check -> rebuild -> all gates |

Never inflate a `Scout` run with subagents unless the user asks for comprehensive coverage, multi-option comparison, or production sizing. Never downgrade a `Standard` or `Deep` run by skipping `synthesis-matrix.md`, Analytic Section Cards, or independent verification.

## The Five Phases

### Phase 0: Scope, Probes, and Research Protocol
1. Clarify ambiguous product surfaces or constraints before probing deeply.
2. Run lightweight probes: check which retrieval channels work in the current environment, and (if sizing hardware or software runs) probe the local host read-only. Never run heavy scraping or full downloads before approval.
3. Persist any user-attached documents verbatim into `research/attached/` with fetch provenance so downstream workers can read them directly.
4. Write `protocol.md` (`templates/template-protocol.md`) naming the structured question, Research Mode, Depth Tier, inclusion/exclusion criteria, freshness window, initial perspectives/hypotheses, mandatory disconfirming angles, and scope forks.
5. **Approval gate (`Standard` and `Deep`):** stop and present `protocol.md` plus at most 2 concrete scope forks (recommended option first) and an explicit question on saving raw downloaded source files under `research/downloads/` (recommended: `no`, packs only; skip asking if already stated; default to `no` if approval arrives unanswered). Wait for approval. On explicit "run the plan" or post-revision "yes"/"go", proceed immediately. In `Scout`, do not ask and default to `save_downloads: yes` under `research/downloads/`.

### Phase 1: Multi-Perspective Search and Capture (S)
1. Dispatch queries along distinct analytical perspectives (STORM) rather than repeating paraphrases of one query.
2. Include at least one explicit **disconfirming pass** (failures, limitations, negative replications, counter-arguments).
3. Apply **SIFT / lateral reading** on unfamiliar publishers before trusting claims; run backward and forward **snowballing** from seed sources (`Standard`: 1 hop; `Deep`: iterative to saturation).
4. Record every source in a pack under `research/` with canonical URL, date, route, voice (`formal` / `grey-official` / `grey-independent` / `grey-practitioner`), read-status (`(read)`, `(URL verified, not read in full)`, `discovery-only`), and verbatim excerpts for load-bearing claims. Persist raw downloaded files under `research/downloads/<thread>/` only when `save_downloads: yes` (opt-in in `Standard`/`Deep`, default in `Scout`); otherwise discard temp fetches outside `<run-root>` after writing each pack.
5. Register packs in the citation ledger (`scripts/build_ledger_from_packs.py`) and measure real counts (`scripts/count_sources.py`).

### Phase 2: Appraisal and Synthesis Matrix (A + S)
1. Appraise every load-bearing source on **WoE A** (methodological rigor), **WoE B** (fitness for this question), and **WoE C** (context/version relevance) -> **WoE D** (`High` / `Medium` / `Low`).
2. Group dependent sources into **independence clusters** so echoing coverage of one press release or tweet is counted as 1 independent observation, never `N`.
3. Build `research/synthesis-matrix.md` (`templates/template-synthesis-matrix.md`):
   - **Concept Matrix** (Dimensions x Sources) for `scoping` and `mlr`.
   - **ACH / Criteria Matrix** (Evidence x Hypotheses or Options) for `comparative` and `causal`, prioritizing **diagnostic** evidence that rules out alternatives.
4. Reconcile contradictions via heterogeneity analysis (Popay et al. 2006) without naive vote counting.
5. Assign a **GRADE-CERQual** confidence rating (`high`, `moderate`, `low`) to each major finding with its four-component rationale, and record **Key Assumptions** and **Falsifiers** (what new evidence would flip the conclusion).

### Phase 3: Analytic Section Cards and Drafting (A)
1. Translate the verified synthesis matrix into frozen 10-field **Analytic Section Cards** (`references/methodology/analytic-card.md`):
   - `Standard`: `plans/sections.md`, gated by `python3 scripts/check_plan.py --tier standard [--mode <mode>] plans/sections.md`.
   - `Deep`: `plans/<id>.md` per section, gated by `python3 scripts/check_plan.py --tier deep [--mode <mode>] plans/*.md`.
2. Draft prose strictly from frozen cards and verified packs (`rules/writing-and-citations.md`): lead synthesizes in `Standard`; subsection writers draft under `BRIEFING.md` in `Deep` while the lead owns assembly and cross-section coherence.
3. Cite exclusively via ledger IDs (`scripts/sources.py`) or agreed canonical inline links; record any lead-fetched figure in `outputs/.drafts/<slug>-research-direct.md` so verifiers can trace it.

### Phase 4: Adversarial Verification, Gates, and Delivery
1. Run two distinct checks in parallel (`Standard`) or in audit waves (`Deep`):
   - **Factual Verifier:** checks citation precision and recall, verbatim quote fidelity, arithmetic/table recomputation, version/date attribution, and superseding study amendments.
   - **Adversarial Reviewer (Red-Team):** checks ICD 203 analytic standards, hidden counter-evidence, vote-counting, assumption-as-fact drift, actionability for a stranger, and whether the headline matches the stated freshness window.
2. Apply fixes in the smallest owning files, verify both presence of replacement and absence of removed text, and rebuild.
3. Run the deterministic release sequence in exact order:
   1. `python3 scripts/post_write_cleanup.py outputs/<slug>.md [--lang pt|en]`
   2. `python3 scripts/check_report_style.py outputs/<slug>.md [--lang pt|en]`
   3. `python3 scripts/sources.py render --cited-in outputs/<slug>.md --replace-in outputs/<slug>.md` (or `--style evidence` in fact-checking mode)
   4. `python3 scripts/sources.py verify outputs/<slug>.md [--evidence --min-coverage 0.5]`
4. Write `outputs/<slug>.provenance.md` with computed source counts, routes, verification outcomes, final byte count, and SHA-256 hash. End the report with `## Suggested PDFs/articles for a possible second research pass` (follow-ups only, never counted as consulted evidence).
