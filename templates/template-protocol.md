# Research Protocol: <topic-slug>

> Written in Phase 0 and approved before heavy search (`Standard` and `Deep`).
> Output path: `<run-root>/protocol.md`.

## 1. Inquiry Framing

- **Primary Research Question:** <one focused, answerable question>
- **Depth Tier:** <scout | standard | deep>
- **Research Mode:** <scoping | comparative | causal | mlr>
- **Target Reader and Purpose:** <who reads this report and what decision or model it must support>
- **Deadline vs. Build Envelope:** <fixed deadline if any; whether time or verification/validity binds scope>
- **Save Downloaded Source Files:** <no (standard/deep recommended default: packs only, discard temp files) | yes (save under research/downloads/<thread>/) | yes (scout default)>

## 2. Scope, Inclusion, and Exclusion Criteria

- **In Scope:** <exact product surfaces, versions, domains, populations, or systems included>
- **Out of Scope:** <explicitly excluded surfaces or adjacent topics>
- **Freshness Window:** <for example, 2025 to 2026 only, or unset for foundational questions>
- **Acceptable Evidence Voices:** <formal papers/specs, official docs/code, independent benchmarks, practitioner reports>
- **Exclusion Rules:** <what will be rejected, e.g., undated SEO mirrors, unverified promotional posts, superseded pilots>

## 3. Initial Perspectives, Hypotheses, and Disconfirming Angles

List the distinct analytical perspectives (STORM) or competing hypotheses (ACH) that govern Phase 1 threads:

| Thread | Perspective / Hypothesis | Primary Questions | Channel Focus |
|:---|:---|:---|:---|
| T1 | <official spec / primary literature> | <what does the primary evidence say?> | <docs, code, scholarly APIs> |
| T2 | <independent empirical / benchmark> | <what do independent measurements show?> | <papers, benchmarks, audits> |
| T3 | <practitioner / operational reality> | <what fails in practice or production?> | <issues, post-mortems, forums> |
| T4 (Disconfirming) | <counter-evidence / rival hypothesis> | <what evidence would refute the leading claim?> | <negative replications, critiques> |

## 4. Environment and Channel Probe Log (Observed Results Only)

Record only tool outputs already returned during Phase 0 probing (never expected outcomes):

| Probe | Target / Channel | Observed Result | Date |
|:---|:---|:---|:---|
| Web search | <search capability> | <working / rate-limited / unavailable> | <YYYY-MM-DD> |
| Page/PDF fetch | <fetch capability> | <working / JS-rendered ok / blocked> | <YYYY-MM-DD> |
| Scholarly APIs | <OpenAlex / Crossref / arXiv> | <working / N/A> | <YYYY-MM-DD> |
| Local host (if sizing) | <CPU / RAM / GPU / runtime> | <observed or N/A> | <YYYY-MM-DD> |

## 5. User-Attached Basis Materials

- <list every user-supplied document copied verbatim to `research/attached/` with path and `(read)` status, or `none`>

## 6. Scope Forks for Approval

Present at most two concrete forks that change downstream sections (recommended option first):

1. <Fork 1 question> (Recommended: <option A>; Alternative: <option B>)
2. <Fork 2 question, if any>

- **Downloaded source files (`Standard`/`Deep` only; `Scout` defaults to `yes`):** Save raw downloaded files (PDFs, HTML/text extracts, API JSON, shallow clones) under `research/downloads/`? (Recommended: `no`, keep `research/T*.md` packs only and discard temp downloads; Alternative: `yes`, persist under `research/downloads/<thread>/`. User-attached files in `research/attached/` are always kept.)
- **Approval Status:** <pending | approved on YYYY-MM-DD with choices ...; save_downloads: yes | no>
