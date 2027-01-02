# Retrieval Strategy and Channel Playbook (Harness-Agnostic)

Use the search, page-fetch, browser, and HTTP capabilities available in your runtime. Probe available channels once in Phase 0 before writing `protocol.md`, record which routes work or are blocked, and pass those observed limits plus the `save_downloads` policy to any parallel workers via `research/_common.md`.

## 1. Capability Order

Prefer the highest-fidelity route that actually returns complete, readable primary text:

1. **Direct primary API or machine-readable index:** GitHub REST API / `raw.githubusercontent.com`, package registries (`npm view`, `pip index versions`, PyPI JSON), scholarly metadata APIs (`references/scholarly-metadata-apis.md`), public JSON/CSV endpoints for live platform data. Never scrape a secondary blog when a live primary endpoint exists.
2. **Rendered page extraction (browser or markdown/text fetch tool):** use full rendering for client-side JavaScript apps and tabbed pages where plain HTTP returns an empty shell.
3. **Structured web search + targeted fetch:** run one broad query per analytical perspective first, inspect results, then fetch only high-relevance primary targets. Never search for a URL already in hand; never fetch every link blindly.
4. **Public fallbacks when a primary extractor fails or rate-limits:**
   - Markdown reader proxies (for example `https://r.jina.ai/<url>`) for readable articles.
   - Wayback Machine CDX API (`https://web.archive.org/cdx/search/cdx?url=<url>&output=json&limit=5`) for vanished or moved pages.
   - Lightweight HTML search endpoints (for example DuckDuckGo HTML) when API search is unavailable or rate-limited.
   - Local shallow clone (`git clone --depth 1 <repo>`) when auditing a whole codebase, citing by commit hash, file path, and line range (clone under `research/downloads/<thread>/` when `save_downloads: yes`, or in an OS temp directory deleted after reading when `no`).
   - For long fetched documents, read in slices rather than re-fetching: persist under `research/downloads/<thread>/` when `save_downloads: yes` (default in `Scout`), or stage in an OS temp directory outside `<run-root>` and delete after extracting excerpts when `no`.

Never retry a CAPTCHA or hard bot wall more than twice; pivot to metadata APIs, open-access repositories, or alternative primary sources, and record the blocked source honestly.

## 2. Channel Selection by Source Type

Match channels to the Research Mode rather than forcing every query through one fixed ladder:

- **Academic and scientific claims (`scoping`, `causal`, `mlr`):** search beyond preprints alone. Combine web/scholar search with OpenAlex, Crossref, Unpaywall, Semantic Scholar single-DOI lookups, and arXiv (`references/scholarly-metadata-apis.md`). Run backward and forward snowballing from seed papers. If a paper is paywalled with no open-access copy, cite abstract-level metadata explicitly as full-text blocked; never imply an unread PDF was read.
- **Software, libraries, and technical specs (`comparative`, `mlr`):** check the repository's source tree, release tags, config/workflow files, and package registry JSON live. Docs state vendor intent; code and manifests state actual behavior. When a pack pins a version and live registry data disagrees, keep the pin, cite it, and record the newer version explicitly.
- **Live platform data (pricing, quotas, schedules, markets):** pull the platform's own public endpoint or current pricing/status page, check for "upcoming changes" banners and "program ended" notices further down the page, and date every figure on the day it was read.
- **Practitioner and social signal (engineering forums, GitHub issues, X/social, Reddit, Hacker News):** treat as high-value discovery and operational failure signal when the domain lives there (software releases, ML tooling, production incidents, current events). Verify every cited social post directly via its canonical permalink or public metadata endpoint (such as `api.fxtwitter.com/i/status/<id>`), check post timestamps (for X status IDs, `((id >> 22) + 1288834974657)` gives UTC milliseconds), inspect author replies where corrections and artifact links often sit, and downgrade AI-generated summaries or promotional repackaging to secondhand. Corroborate technical claims with primary docs, code, or independent benchmarks before letting them carry load.

## 3. Lateral Reading and Verification (SIFT)

When encountering an unfamiliar site, benchmark, or viral claim:
1. **Stop:** do not copy striking figures from a snippet or summary.
2. **Investigate the source:** run a quick external query on the author, organization, funding, or commercial affiliation rather than reading their "About" page alone.
3. **Find better coverage:** check whether independent benchmarks, replication studies, or official specifications confirm or contradict the claim.
4. **Trace to origin:** follow links upstream to the original paper, commit, dataset, or press release, and record the Origin Cluster ID so echoing articles are not double-counted as independent corroboration.

## 4. Handling Stale, Stub, or Blocked Sources

- A 404 or empty body from a plain HTTP fetch on a client-rendered site is not proof the page is gone; verify via a rendered fetch before marking unavailable.
- Check abstracts for study structure: if a paper reports a pilot and then an amended pre-registered scale-up, cite the final pre-registered arm as the finding and label the pilot as superseded context.
- Carry confidence intervals, sample sizes, and correction factors alongside every number; never divide a post-correction figure by a pre-correction one.
- Record every failed or blocked URL with its exact reason in the source pack and provenance sidecar instead of silently substituting a weaker aggregator.
