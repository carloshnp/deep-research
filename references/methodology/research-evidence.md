# What the evidence says makes deep research reliable

Status: ADOPTED (v1.0.0). The operative contracts live in `rules/` and `references/methodology/` (`pipeline.md`, `analytic-card.md`, `appraisal-and-ach.md`). This file is the empirical and methodological evidence base behind those rules: keep it for the mechanisms and citations, and change operative rules in `rules/` rather than here.

Why it exists: most agent research workflows optimize retrieval plumbing (search retries, scrapers, token caps) while leaving inquiry design, appraisal, and synthesis unguided. The literature below supplies the epistemic half, showing what actually separates trustworthy synthesis from fluent collage.

## 1. Inquiry design precedes retrieval

- Different questions require different review architectures. Grant and Booth (2009) classify 14 review types along four explicit stages, **SALSA** (**S**earch, **A**ppraisa**L**, **S**ynthesis, **A**nalysis), demonstrating that a scoping map, a comparative evaluation, and a causal investigation cannot share one search or appraisal protocol.
- Structured question framing (PICO/PICOS for empirical causality; PCC from the Joanna Briggs Institute for scoping reviews; SPICE from Booth 2006 for decision and policy comparisons) prevents scope drift and turns inclusion/exclusion criteria into checkable boundaries before heavy retrieval begins.
- In fast-moving engineering and applied domains, peer-reviewed papers capture state-of-the-art while grey literature (official docs, source trees, post-mortems, practitioner benchmarks, technical forums) captures state-of-the-practice. Garousi, Felderer and Mantyla (2019) formalize **Multivocal Literature Reviews (MLR)** so both voices are combined transparently rather than conflated or excluded.

## 2. Search must counter tunnel vision and confirmation bias

- Real information seeking is non-linear and iterative, not a single static query. Bates (1989) describes **berrypicking**: each read source reshapes vocabulary, boundaries, and next queries.
- Keyword searches miss seminal work when communities use different terminology. Wohlin (2014) shows that systematic **backward snowballing** (checking references of seed papers) and **forward snowballing** (checking newer work that cites or refutes seed papers) match or outperform pure keyword strings.
- Multi-perspective pre-writing retrieval outperforms outline-first RAG. Shao et al. (2024, **STORM**, NAACL) show that enumerating distinct stakeholder or analytical perspectives before querying improves organization (+25% absolute) and breadth of coverage (+10%) on long-form synthesis, while flagging residual risks of source-bias transfer and over-association of unrelated facts.
- Credibility is assessed laterally, not vertically. Wineburg and McGrew (2019) found that professional fact-checkers immediately leave an unfamiliar page to check publisher reputation, funding, and independent corroboration (**lateral reading**), whereas domain experts reading vertically inside the page are routinely fooled by polished design. Caulfield (2019) operationalizes this as **SIFT**: Stop, Investigate the source, Find better coverage, Trace claims and quotes back to their primary origin.
- Stopping rules based on arbitrary source counts encourage premature closure or padding. Theoretical and evidential **saturation** (stopping when additional perspectives and snowballing iterations stop changing hypotheses or exposing new tensions) is a better stopping criterion than fixed query quotas.

## 3. Source appraisal is multidimensional, not a fixed channel ladder

- Ranking sources solely by venue or format breaks down under real evidence: a weak primary paper or promotional vendor whitepaper outranks a reproducible independent benchmark if format alone decides weight.
- Gough (2007) separates appraisal into three orthogonal axes in the **Weight of Evidence (WoE)** framework:
  - **WoE A (Methodological quality):** intrinsic rigor of the study, benchmark, or report in its own terms (sample, controls, reproducibility, commercial conflict of interest; complemented by Garousi et al. 2019 for grey literature).
  - **WoE B (Methodological appropriateness):** fitness of this evidence type for the specific question (a practitioner thread has high WoE B for live failure modes and low WoE B for causal efficacy).
  - **WoE C (Focus and context relevance):** match to the target version, hardware, population, geography, and timeframe.
  - Combined into an overall weight (**WoE D**) per source.
- **Source independence (anti-Woozle check):** multiple articles or social posts repeating a single primary release or tweet are one observation, not independent corroboration. Appraisal must trace claims to their origin (SIFT) and cluster dependent echoes before counting support.

## 4. Synthesis explains tensions instead of counting votes

- Author-centric summaries ("Source A says X; Source B says Y") produce book reports rather than synthesis. Webster and Watson (2002, *MIS Quarterly*) establish the **concept-centric matrix** (concepts/dimensions as columns, sources as rows) as the structural bridge between reading and writing.
- When statistical meta-analysis is infeasible, Popay et al. (2006, ESRC *Guidance on the Conduct of Narrative Synthesis*) and Cochrane's **SWiM** reporting guidelines warn against naive **vote counting** (tallying how many sources agree regardless of rigor, sample size, or independence). Rigorous narrative synthesis builds a causal or conceptual model, tabulates patterns, actively **explores heterogeneity** (explaining why sources disagree: methods, versions, cohorts, incentives), and tests robustness.
- Confirmation bias is the dominant analytical failure mode. Heuer (1999) and Heuer and Pherson establish **Structured Analytic Techniques (SATs)**, led by **Analysis of Competing Hypotheses (ACH)** and **Key Assumptions Check (KAC)**: enumerate mutually exclusive hypotheses or alternatives, populate an Evidence by Hypothesis matrix, and weigh evidence by **diagnosticity** (what *refutes* or separates alternatives) rather than consistency with a favorite narrative.
- **Analytic transparency (ODNI ICD 203):** credible analytic products (1) describe source quality and credibility, (2) express and explain uncertainty while separating **likelihood** from **analytic confidence**, (3) distinguish observed evidence from assumptions and inferences, (4) examine alternatives, and (5) state indicators or **falsifiers** that would change the judgment.
- **Confidence across a body of evidence:** **GRADE-CERQual** (Lewin et al., 2018, *Implementation Science*) grades confidence in each synthesized finding (`high`, `moderate`, `low`, `very low`) across four explicit components: **methodological limitations**, **coherence** (absence of unexplained contradictions), **adequacy of data** (richness and volume), and **relevance** to the review question.

## 5. Argument structure, prose placement, and verification limits

- A research section is a defensible argument, not a textbook lesson. Toulmin (1958/2003) structures practical arguments into six functional elements: **Claim** (verdict), **Qualifier** (scope/uncertainty), **Grounds** (evidence), **Warrant** (mechanism linking grounds to claim), **Backing** (why the warrant holds), and **Rebuttal** (strongest counter-evidence or exception). The 10-field Analytic Section Card (`references/methodology/analytic-card.md`) encodes these elements before drafting.
- Reader comprehension depends on sentence placement rather than readability formulas (Gopen and Swan 1990; Davison and Kantor 1982): keep subject and verb close, open with known context, land the new point in the end stress position, and keep causal connectives when splitting long sentences.
- **Citation verifiability in LLMs:** Liu, Zhang and Liang (2023) audit generative search systems on **citation recall** (share of claims supported by citations) and **citation precision** (share of citations that actually support the attached claim), showing high rates of fluent but misattributed citations even when real URLs are cited.
- **Verification granularity:** Min et al. (2023, **FActScore**) demonstrate decompose-then-verify checking on long-form outputs, while Gunjal and Durrett (2024, **Molecular Facts**) show that over-atomized facts lose qualifiers and produce false verification results. Claims must be verified at the **molecular** level: standalone and minimal, with scope qualifiers attached.
- **Division of labor in verification:**
  - **Script-detectable (deterministic gates):** plan completeness, confidence calibration presence, rebuttal minimums, dash and formatting rules, source counts, ledger registration, verbatim quote matching, and citation-to-ledger resolution.
  - **Independent agent-detectable (Verifier and Adversarial Reviewer):** citation precision (does the cited quote actually support the inference?), arithmetic/unit recomputation, circular reporting, hidden counter-evidence, vote-counting, and assumption-as-fact drift.
  - **Human-only:** domain judgment on unstated trade-offs, tacit organizational constraints, and final decision ownership.
