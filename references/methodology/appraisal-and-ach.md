# Appraisal, Synthesis Matrices, ACH, and Confidence Grading

Operative rubrics for Phase 2 (`research/synthesis-matrix.md`). Template: `templates/template-synthesis-matrix.md`. Evidence base: `references/methodology/research-evidence.md`.

## 1. Weight of Evidence (WoE A/B/C -> D)

Appraise every load-bearing source on three separate dimensions before relying on it (Gough 2007; Garousi et al. 2019 for grey literature):

| Axis | Question | High (`H`) | Medium (`M`) | Low (`L`) |
|:---|:---|:---|:---|:---|
| **WoE A: Methodological quality** | How rigorous and unbiased is this source on its own terms? | Transparent method, primary data or code, controls/intervals reported, conflicts disclosed | Plausible method with partial transparency, small sample, or minor vendor bias | Anecdotal, opaque method, promotional marketing, unverified secondary repost |
| **WoE B: Methodological appropriateness** | Is this evidence type fit to answer *our* specific question? | Direct fit (e.g., live API/code for current behavior; controlled study/reproducible benchmark for causal or performance claim) | Indirect fit (e.g., proxy metric, observational report, well-reasoned expert post-mortem) | Category mismatch (e.g., social opinion used for causal efficacy; stale blog used for live pricing) |
| **WoE C: Context relevance** | Does it match our exact version, hardware, population, and window? | Exact match to target scope and freshness window | Adjacent version, hardware, or cohort requiring explicit extrapolation | Different domain, obsolete version, or outside freshness window |

**Combining to WoE D:**
- `High`: no `L` on any axis, and at least two `H` (including `H` on WoE B or WoE C).
- `Medium`: mixed `H`/`M`, or one `L` on a non-fatal axis with explicit qualification.
- `Low`: `L` on WoE A (unreliable method) or `L` on both B and C. Never build a headline verdict on `Low` sources alone.

**Voice tag (MLR, Garousi et al. 2019):** Tag every source with its voice so academic consensus and practitioner reality stay visible:
- `formal`: peer-reviewed paper, standard, specification, official statistical release.
- `grey-official`: official vendor documentation, changelog, source code repository, public API endpoint.
- `grey-independent`: independent benchmark, audit, technical report, investigative journalism with primary artifacts.
- `grey-practitioner`: engineering blog, post-mortem, GitHub issue, forum/social thread from direct operators.

## 2. Source Independence Check (Anti-Woozle)

Before counting how many sources support a claim, trace each claim upstream (SIFT: Trace to origin) and assign an **Origin Cluster ID** (`O1`, `O2`, ...):
- Five blog posts and two social threads citing the same press release or benchmark belong to cluster `O1` = **1 independent observation**, not 7.
- Independent corroboration requires separate data collection, separate execution, or independent inspection of primary artifacts (for example, source code inspection + independent benchmark + production incident report).
- Report both counts when useful: "cited across 6 articles tracing back to 1 vendor release (`O1`), corroborated by 1 independent reproduction (`O2`)."

## 3. Choosing the Synthesis Matrix

### A. Concept-Centric Matrix (Default for `scoping` and `mlr`)
From Webster and Watson (2002). Organize by **analytical dimensions/concepts** across columns and **independent origin clusters / sources** across rows. Never organize a report as "Source 1 says..., Source 2 says...".

```markdown
| Source / Cluster | Voice | WoE (A/B/C -> D) | Dimension 1 (Latency) | Dimension 2 (Failure Modes) | Dimension 3 (Cost) |
|:---|:---|:---|:---|:---|:---|
| [1] Spec / O1 | grey-official | H/H/H -> H | Claims <50 ms p95 | Not reported | $0.40/1M tokens |
| [4] Audit / O2 | grey-independent | H/H/H -> H | Measured 110 ms p95 | OOM above 32k ctx | Confirms billing |
```

### B. Analysis of Competing Hypotheses (ACH) Matrix (Mandatory for `causal`, recommended for `comparative`)
From Heuer (1999). List mutually exclusive hypotheses (`H1`, `H2`, `H3`, ...) or candidate options across columns and key evidence items down the rows. Mark each cell:
- `++` strongly consistent / expected if hypothesis is true
- `+` consistent
- `0` neutral / non-diagnostic (fits all hypotheses equally; **ignore when deciding**)
- `-` inconsistent (weigh heavily)
- `--` strongly refutes / incompatible (high diagnosticity)

**Decision rule:** Focus on **diagnostic rows** (evidence that produces `-` or `--` against at least one hypothesis). The leading hypothesis is the one with the **fewest unexplained inconsistencies**, never the one with the longest list of confirming anecdotes.

## 4. Reconciling Contradictions (Popay et al. 2006)

When two credible sources disagree:
1. **Do not vote-count** ("3 say yes, 2 say no, therefore yes").
2. **Test heterogeneity drivers** in order:
   - Version or date mismatch (did the system or policy change between observations?).
   - Metric or denominator mismatch (pre-correction vs. post-correction; mean vs. median; pilot vs. final amended arm).
   - Context or workload mismatch (batch 1 vs. batch 8; synthetic microbenchmark vs. production traffic; cohort difference).
   - Incentive or methodological bias (vendor-tuned baseline vs. independent default run).
3. If the conflict resolves via a moderator, promote that moderator into the `claim` qualifier and `warrant`. If the conflict remains genuinely unresolved, state both readings, explain why they cannot yet be reconciled, and downgrade confidence.

## 5. Key Assumptions Check (KAC) and Falsifiers

Before freezing Analytic Section Cards (mandatory in `Deep` and `causal`/`comparative` `Standard`), list the 2 to 5 **load-bearing assumptions** behind the main conclusion:

| Assumption | Evidence Supporting It | What Breaks If False | Falsifier / Signpost to Watch |
|:---|:---|:---|:---|
| Model traffic averages >16k tokens | User brief estimate (unmeasured) | KV quantization advantage disappears | Production telemetry showing p90 < 4k tokens |

## 6. Confidence Grading (GRADE-CERQual + ICD 203)

Grade each major finding (`high`, `moderate`, `low`) starting from `high` and downgrading when concerns exist in any of the four CERQual components (Lewin et al. 2018):

1. **Methodological limitations:** Are the contributing sources weak on WoE A (small samples, unverified vendor claims, unreproducible tests)?
2. **Coherence:** Are there unexplained contradictions across independent sources, or plausible competing hypotheses that fit equally well?
3. **Adequacy of data:** Is the finding resting on a single thin observation or a single origin cluster?
4. **Relevance:** Does the evidence match the target version, hardware, jurisdiction, and timeframe (WoE C)?

**ICD 203 separation rule:** Keep **likelihood** (how probable an outcome is, e.g., "likely to exceed budget under peak load") strictly separate from **analytic confidence** (how solid the evidence base is, e.g., "low confidence because only one unverified vendor estimate exists"). Never print a bare percentage or bare `Confidence: High` label without the underlying reason in prose.
