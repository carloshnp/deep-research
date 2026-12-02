# Appraisal and Synthesis Rules (Phase 2)

Load this file after Phase 1 packs land and before writing Analytic Section Cards. Detailed rubrics and matrix examples: `references/methodology/appraisal-and-ach.md`.

## Mandatory Gate Between Reading and Writing

- **`Standard` and `Deep`:** always produce `research/synthesis-matrix.md` (`templates/template-synthesis-matrix.md`) before writing `plans/` or drafting prose. Never jump directly from raw source packs to prose.
- **`Scout`:** perform the same checks inline (verify source independence, apply quick WoE judgment, separate evidence from inference) without creating a separate matrix file.

## Source Appraisal Rules

- **Rate sources on three orthogonal axes (Gough WoE A/B/C -> D):**
  - **WoE A (Methodological quality):** internal rigor, sample/controls, reproducibility, conflict of interest (apply Garousi et al. 2019 checks for vendor bias on grey literature).
  - **WoE B (Methodological appropriateness):** is this evidence type capable of answering this exact question?
  - **WoE C (Context relevance):** match to target version, hardware, population, jurisdiction, and freshness window.
  - **Never rank solely by format:** a reproducible independent audit (`grey-independent`, WoE High) outranks a promotional vendor claim or underpowered paper.
- **Deduplicate dependent sources (anti-Woozle check):** trace every key claim to its primary origin and assign an **Origin Cluster ID** (`O1`, `O2`, ...). Five articles echoing one release or post equal 1 independent observation, never 5.
- **Code beats prose when describing software:** a repository's source tree and machine-readable indexes (manifests, registries, config files) govern actual behavior; documentation governs stated intent. When they conflict, cite both by commit/version and let code decide behavior.
- **Check arithmetic and conventions before synthesis:** verify that study arm totals add up, check whether figures include or exclude correction/safety factors consistently across both sides of a ratio, keep confidence intervals attached (a null interval spanning zero is not a positive gain), and recompute any derived table produced by a child worker.

## Synthesis Matrix and Bias Mitigation

- **Synthesize by concept or hypothesis, never by source:** build a **Concept Matrix** (dimensions across columns, independent origin clusters across rows) for `scoping` and `mlr`, and an **ACH / Criteria Matrix** (evidence rows x competing hypotheses or options) for `causal` and `comparative`.
- **Ban naive vote counting:** never conclude "X is true because 6 of 8 sources say X" (Popay et al. 2006). Weight by WoE and independence.
- **Explain heterogeneity explicitly:** when credible sources disagree, test whether the split comes from version/date, metric/denominator, workload/cohort context, or commercial bias. Carry resolved moderators into the claim's qualifier; if unresolved, report the conflict openly and lower confidence.
- **Test diagnosticity (ACH):** in `causal` and `comparative` runs, identify which evidence items *refute* or *separate* competing hypotheses (`-` or `--`), not merely which items are vaguely consistent with a favorite conclusion.
- **Run a Key Assumptions Check (KAC):** list the load-bearing assumptions on which the main conclusion depends and specify concrete **falsifiers / signposts** (what observation would overturn the verdict). Mandatory in `Deep` and in `comparative`/`causal` `Standard` runs.

## Confidence Calibration (GRADE-CERQual + ICD 203)

- Grade each major synthesized finding as `high`, `moderate`, or `low` confidence based on the four CERQual components: **methodological limitations**, **coherence**, **adequacy of data**, and **relevance**.
- **Separate likelihood from confidence:** state how probable an outcome is separately from how solid the evidence behind that assessment is.
- **Separate evidence, assumptions, and judgments:** make clear in the matrix what was directly observed, what is assumed, and what is inferred so the Phase 3 cards preserve that boundary.
