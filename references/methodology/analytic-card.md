# Analytic Section Cards: Epistemic Blueprint Before Drafting

An Analytic Section Card is not a list of facts or a pedagogical lesson plan. It is a structured argument contract per subsection, written **after** Phase 2 appraisal (`research/synthesis-matrix.md`) and frozen **before** drafting begins. It prevents writers from slipping into source-by-source summaries, hiding counter-evidence, or overstating confidence.

Evidence base: `references/methodology/research-evidence.md` (Toulmin 1958/2003; Webster and Watson 2002; Heuer 1999; Lewin et al. 2018; ODNI ICD 203). Gate: `scripts/check_plan.py`. Template: `templates/template-analytic-card.md`.

## The Ten Fields

Every subsection card (`### <id> <title>`) carries all ten fields.

- **`question`**: the single analytical question this subsection answers, written as one sentence. If a subsection requires two distinct questions, split it into two cards.
- **`claim`**: the main finding, verdict, or takeaway, written as one qualified sentence (Toulmin *Claim + Qualifier*, bottom line up front). Never write a topic label ("Overview of latency"); write the actual finding.
- **`warrant`**: the causal mechanism, analytical rule, or logical bridge showing *why* the evidence supports the claim (Toulmin *Warrant*). A list of facts joined by "and" is not a warrant.
- **`evidence`**: the independent sources (by pack/ledger ID and range) that ground the claim, naming their voice (`formal`, `grey-official`, `grey-independent`, `grey-practitioner`) and WoE summary, plus key numbers with units copied verbatim so writers do not transcribe blindly. Note collapsed dependent echoes explicitly.
- **`rebuttal`**: the strongest counter-evidence, competing hypothesis, conflicting study, or boundary condition where the claim weakens or fails (Toulmin *Rebuttal* + Heuer ACH). Purely descriptive or definitional subsections may write `none: <explicit reason>`, **but at least one card in the plan must carry a substantive `rebuttal`**, enforced by `scripts/check_plan.py`.
- **`confidence`**: calibrated confidence rating starting with `high`, `moderate`, or `low` (or PT `alta`, `moderada`, `baixa`), followed by a concise CERQual rationale (methodological limitations, coherence, adequacy, relevance) AND the load-bearing assumption or **falsifier** (what observation would overturn the claim).
- **`worked_case`**: a concrete, dated instantiation that tests or applies the finding (a worked comparison table, sizing calculation with inputs, benchmark walkthrough, or concrete migration/decision example). Individual subsections may write `none: <explicit reason>`, **but `--mode comparative` (and actionable/build reports) require at least one substantive `worked_case` in the plan**, enforced by `scripts/check_plan.py`.
- **`boundary`**: what this subsection explicitly excludes and which sibling subsection owns it.
- **`budget`**: target prose word count for the subsection (`150` to `900` in `Standard`; `250` to `1200` in `Deep`), sized from argument complexity and whether it carries a worked case.
- **`file`**: output path (`outputs/sections/subsections/<id>.<n>-<slug>.md` for `Deep`; `outputs/<slug>.md#sec-<id>` or target section anchor for `Standard`).

Audience and reader mental model live once at the report level in `protocol.md` and `BRIEFING.md` so individual cards stay focused on the argument.

## Worked Analytic Card

### 2.1 KV-cache quantization versus model weight quantization on 24 GB GPUs

- **question:** On a single 24 GB GPU serving 32k-context prompts, does 4-bit KV-cache quantization reduce out-of-memory failures more effectively than shrinking model weights from Q6_K to Q4_K_M?
- **claim:** At concurrency >= 4 and 32k context, quantizing the KV cache from FP16 to Q8_0 or Q4_0 prevents OOM failures more effectively than shrinking 14B model weights from Q6_K to Q4_K_M, provided attention quality loss stays within the task's tolerance.
- **warrant:** Model weights occupy a fixed footprint regardless of batch size or sequence length, whereas FP16 KV-cache memory scales linearly with `batch_size * sequence_length * layers * kv_heads`. Once total active tokens cross ~64k across concurrent requests, KV growth overtakes the ~3.5 GB saved by dropping weight precision from Q6_K to Q4_K_M.
- **evidence:** Two independent sources plus computed sizing: [3] official runtime memory formula (grey-official, WoE High: A=H, B=H, C=H, lines 112 to 145) giving exact GQA KV bytes per token; [7] independent 2025 benchmark on RTX 4090 with reproducible scripts (grey-independent, WoE High: A=H, B=H, C=H) reporting 14B Q4_K_M weights at 9.0 GB and FP16 KV at 187.5 KB/token; [11] practitioner thread confirming OOM at 4x32k FP16 KV (grey-practitioner, WoE Medium, corroborated by [7]). Note: blogs [12] and [14] echo [7] and are not counted as independent.
- **rebuttal:** For single-user batch-1 workloads under 8k context, KV cache stays under 1.5 GB, so weight quantization dominates VRAM headroom and 4-bit KV quantization adds perplexity degradation (measured +0.18 PPL on long-needle recall in [9], formal paper, WoE High) for negligible memory gain.
- **confidence:** high (CERQual: high methodological rigor in reproducible benchmarks and exact formula, coherent across independent measurements, directly matches 24 GB target). Key assumption: GQA architecture with standard attention; falsifier: architectures using latent attention (MLA) or aggressive sliding-window attention cut KV growth by 4x to 8x and invert the crossover point.
- **worked_case:** Computed sizing for Qwen2.5-14B (48 layers, 8 KV heads, head_dim 128) on 24 GB VRAM (22.5 GB usable after CUDA context): weights Q6_K = 12.1 GB vs. Q4_K_M = 9.0 GB (saves 3.1 GB). Four concurrent 32k sessions = 131,072 tokens: FP16 KV = 24.6 GB (OOM on both weight quants); Q4_0 KV = ~6.9 GB (fits under both weight quants, leaving 3.5 GB headroom on Q6_K).
- **boundary:** Excludes multi-GPU tensor parallelism (covered in 2.3) and speculative decoding throughput effects (covered in 3.1).
- **budget:** 550
- **file:** outputs/sections/subsections/2.1-kv-vs-weight-quantization.md

## Rules for Writing Analytic Cards

1. **Populate cards from `research/synthesis-matrix.md`, never from memory.** If a card's `evidence` or `rebuttal` exposes a hole, go back to Phase 1/2 before freezing; never invent connective claims to fill a blank field.
2. **Write `question` and `claim` first.** If `claim` reads like a heading ("History of X") instead of a falsifiable or checkable statement, rewrite it.
3. **Name source independence explicitly.** List how many independent observations support the claim and flag echoing sources so writers cannot inflate consensus.
4. **Never write `confidence: high` without stating the falsifier or assumption.** Even strong conclusions hold within stated boundaries.
5. **Calibrate total report length as the sum of card budgets**, never as an arbitrary round number chosen upfront.
6. **Keep `Scout` lightweight.** `Scout` does not write separate card files; it applies the same logic inline inside `templates/template-scout-brief.md` (qualified verdict, evidence, counter-evidence, confidence/limits).

## Gate Contract (`scripts/check_plan.py`)

Run `python3 scripts/check_plan.py --tier <standard|deep> [--mode <mode>] <plan-files...>` before drafting. The gate exits 1 on:

- unedited template placeholders (`TBD`, `TODO`, `N/A`, `...`, `<...>`);
- missing, empty, or unknown fields (including legacy pedagogical fields `reader`, `entry`, `principle`, `instance`);
- `budget` outside the tier band (`150` to `900` for `standard`; `250` to `1200` for `deep`);
- `confidence` not starting with a calibrated level (`high`, `moderate`, `low` / `alta`, `moderada`, `baixa`) followed by a rationale;
- zero substantive `rebuttal` entries across the entire plan (all cards set to `none`);
- zero substantive `worked_case` entries when `--mode comparative` or `--require-worked-case` is set.
