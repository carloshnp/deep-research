# Appraisal and Synthesis Matrix: <topic-slug>

> Built in Phase 2 after source packs land and BEFORE writing Analytic Section Cards (`plans/`).
> Output path: `<run-root>/research/synthesis-matrix.md`.
> Rubrics: `references/methodology/appraisal-and-ach.md`.

## 1. Source Appraisal and Independence Clusters (WoE A/B/C -> D)

Assign each independent primary origin an Origin Cluster ID (`O1`, `O2`, ...). Multiple sources echoing the same release or study share one Origin Cluster ID.

| Ledger ID | Source (short title) | Voice | Read Status | Origin Cluster | WoE A (Rigor) | WoE B (Fit) | WoE C (Context) | WoE D (Overall) | Notes / Bias / Limits |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| [1] | <source> | <formal / grey-official / grey-independent / grey-practitioner> | (read) | O1 | H | H | H | High | <key caveat> |

## 2. Synthesis Matrix

Choose the matrix matching your Research Mode (or include both when hybrid):

### 2A. Concept-Centric Matrix (`scoping` / `mlr`)

| Origin Cluster / Sources | Voice | WoE D | <Dimension 1> | <Dimension 2> | <Dimension 3> |
|:---|:---|:---|:---|:---|:---|
| O1 ([1], [4]) | formal | High | <finding with unit> | <finding> | <gap> |

### 2B. Competing Hypotheses / Criteria Matrix (`causal` / `comparative`)

Mark cells `++` (strongly consistent), `+` (consistent), `0` (non-diagnostic), `-` (inconsistent), `--` (refutes). Decide on diagnostic rows (`-` / `--`), never naive vote counts.

| Evidence Item (Origin Cluster) | WoE D | H1 / Option A | H2 / Option B | H3 / Option C | Diagnosticity Note |
|:---|:---|:---|:---|:---|:---|
| <observable evidence> (O1) | High | + | -- | 0 | <why this separates H1 from H2> |

## 3. Contradictions and Heterogeneity Reconciliation

Explain every major disagreement across credible sources (version/date shift, metric/denominator difference, workload/cohort context, commercial bias, or genuinely unresolved):

- **Tension 1:** <Source A> vs. <Source B> -> **Driver:** <resolved moderator or unresolved gap>

## 4. Key Assumptions Check (KAC) and Falsifiers

| Load-Bearing Assumption | Supporting Basis | What Breaks If False | Falsifier / Signpost to Watch |
|:---|:---|:---|:---|
| <assumption> | <evidence or assumed input> | <which conclusion shifts> | <concrete observation that overturns it> |

## 5. Finding-Level Confidence Summary (GRADE-CERQual)

| Finding ID | Synthesized Finding (Qualified Claim) | Independent Clusters | Methodological Limits | Coherence | Adequacy | Relevance | Confidence (`high` / `moderate` / `low`) |
|:---|:---|:---|:---|:---|:---|:---|:---|
| F1 | <qualified claim> | O1, O2 | <minor/moderate/serious> | <high/mixed> | <rich/thin> | <direct/indirect> | <level + 1-line rationale> |
