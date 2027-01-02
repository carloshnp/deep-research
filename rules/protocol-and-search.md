# Protocol and Search Rules (Phases 0 and 1)

Load this file during Phase 0 (Research Protocol) and Phase 1 (Multi-Perspective Search and Capture). Full rationale: `references/methodology/research-evidence.md`. Channel tactics: `references/retrieval-and-channels.md` and `references/scholarly-metadata-apis.md`.

## Phase 0: Protocol Before Heavy Search

- **Pick a durable run root first:** choose a persistent folder (such as `~/research/<slug>/`) with `research/`, `plans/`, and `outputs/` before the first write. Never place deliverables in ephemeral scratch or root directories.
- **Disambiguate scope upfront:** when the topic noun covers multiple product surfaces or interpretations, list each candidate surface in 1 line and include the scope fork in the approval prompt.
- **Select both Depth Tier and Research Mode:** record Depth (`scout`, `standard`, `deep`) and Mode (`scoping`, `comparative`, `causal`, `mlr`) in `protocol.md` (`templates/template-protocol.md`). Default to `scout` for single-fact queries and `standard` for multi-facet topics unless the user names a tier.
- **State explicit inclusion/exclusion criteria and freshness window:** specify date bounds, target versions/platforms, and what counts as out of scope before searching.
- **Probe channels and local host read-only before committing:** run one cheap probe per planned channel (web search, page fetch, scholarly API, practitioner channel) to verify what works in the current session, and probe local hardware/runtime read-only when sizing experiments. Record only observed tool outputs in the verification log; never write expected results.
- **Persist user-attached materials verbatim:** copy any document, PDF text, or file supplied by the user into `research/attached/` with URL/path, timestamp, and `(read)` label before delegating, since child workers inherit no session history. These user-supplied files are always persisted regardless of the downloaded-files setting below.
- **Separate deadline from build envelope:** if the deliverable has a fixed deadline, fetch the official schedule during probing, record the remaining time, and ask whether calendar time or agent-assisted build capacity governs scope.
- **Wait for approval (`Standard` and `Deep`):** present `protocol.md` bundled with at most 2 high-impact scope forks (recommended option first) **plus** an explicit question asking whether to save raw downloaded source files (PDFs, HTML/text extracts, API JSON, shallow clones) under `research/downloads/` during the run (recommended option: `no`, keeping only `research/T*.md` packs and discarding temp downloads; skip asking if the user already stated a preference in the prompt). Wait for approval before heavy fetching, downloads, or batch delegation. Explicit "run the plan", "yes", "go", or "proceed" counts as approval (if the download preference is left unanswered, default to `no` and record that in `protocol.md`). Record the choice as `save_downloads: yes | no` in `protocol.md` and pass it into `research/_common.md` and every worker brief. On revision, archive the superseded plan under `plans/v<n>/`.
- **Keep `Scout` lightweight:** write a 3 to 5 line inline mini-protocol (question, mode, freshness window, disconfirming angle, `save_downloads: yes`) in `outputs/.drafts/<slug>-research-direct.md` and proceed directly without waiting for formal sign-off unless scope is ambiguous. Do **not** ask about saving downloads in `Scout`: save fetched source files under `research/downloads/` by default unless the user explicitly opts out.

## Phase 1: Structured, Multi-Perspective Search

- **Decompose by perspective, not by keyword synonyms:** map distinct analytical or stakeholder angles (for example: official specification/source code, independent empirical benchmarks, production/practitioner failure reports, economic or regulatory constraints) before launching queries (STORM, Shao et al. 2024).
- **Mandatory disconfirming pass:** every run at every tier must include at least one explicit search angle designed to falsify the leading narrative (limitations, negative replications, post-mortems, breaking issues, counter-arguments).
- **Apply SIFT / lateral reading on unfamiliar sources:** before trusting an unfamiliar domain or claim, step off the page to check who publishes or funds it, check independent coverage, and trace statistics or quotes back to their primary origin (Wineburg and McGrew 2019; Caulfield 2019).
- **Run snowballing from seed sources:**
  - `Standard`: at least 1 backward/forward hop from the top seed sources (check cited primary papers/specs and newer critiques or superseding releases).
  - `Deep`: iterate backward and forward snowballing until **evidential saturation** (new queries stop altering hypotheses, dimensions, or contradictions).
- **Match channels to the Research Mode:** use scholarly metadata APIs (OpenAlex, Crossref, Unpaywall, Semantic Scholar, arXiv) for academic claims; source repositories and live package registries for software behavior and versions; public machine-readable endpoints for live platform figures; and practitioner/social channels when live operational signal matters for the topic. Never treat social channels as mandatory when the domain does not live there.
- **Catch stale official pages and superseded results:** check for "upcoming changes" banners, program-ended notices lower on the page, commit hashes for code, and whether a paper's abstract reports a superseded pilot alongside a pre-registered final arm.

## Source Pack Contract

- Write source packs under `research/` (one file per perspective thread in `Standard`, or per source/cluster in `Deep`) with a markdown source table carrying: local ID, canonical URL, title, date, route, voice (`formal`, `grey-official`, `grey-independent`, `grey-practitioner`), and mandatory read-status label:
  - `(read)`: fetched and read; content claims may come from it.
  - `(URL verified, not read in full)`: link confirmed live; no body-content claims.
  - `discovery-only`: snippet or search hit only; never cited for facts.
- Copy load-bearing numbers, units, confidence intervals, and verbatim quotes exactly as published. State "what was searched and not found" plainly instead of filling gaps.
- **Downloaded source files (`research/downloads/`, lead and all workers):** separate raw fetched artifacts from mandatory pipeline files (`research/T*.md`, `research/ledger*.json/txt`, `research/synthesis-matrix.md`, `research/_common.md`, `research/attached/`), which are always written.
  - When `save_downloads: yes` (opt-in in `Standard`/`Deep`, **default in `Scout`**): save fetched PDFs, HTML/text extracts, API/JSON payloads, and shallow clones under `research/downloads/` (using disjoint `research/downloads/<thread>/` subdirectories when parallel workers run; never stash them in `outputs/.drafts/fetched/`).
  - When `save_downloads: no` (`Standard`/`Deep` when declined or unanswered): do **not** save raw downloaded files, HTML/text dumps, JSON payloads, or cloned repositories inside `<run-root>/research/` or `outputs/.drafts/fetched/`. Read pages directly in context, or stage long files in an OS temporary directory outside `<run-root>` and delete them immediately after extracting verbatim excerpts, figures, URLs, dates, and read-status labels into `research/T*.md`.
- Validate packs with `python3 scripts/check_packs.py research/T*.md`, register all packs into the run-local citation ledger `research/ledger.json` via `python3 scripts/build_ledger_from_packs.py --ledger research/ledger.json --harvest-quotes --map-out research/ledger-map.json research/T*.md` (preserving `read_status`, `voice`, `date`, and `origin_cluster`, and emitting compact `research/ledger-lookup.txt`), and compute source totals with `python3 scripts/count_sources.py research/T*.md` (never hand-tally). For `Scout` tier, gate the finished brief with `python3 scripts/build_and_gate.py --tier scout --report outputs/<slug>.md --lang <en|pt> --ledger research/ledger.json`.

## Standing Execution Limits (All Phases)

Unless the user explicitly approves a specific run in the current session:
- Never execute commands on a remote host. Local read-only host probes are allowed.
- Never run inference, benchmarks, or model downloads just to produce a number; compute unmeasured target figures explicitly from a stated profile and label them `computed`.
- Never launch GUI applications to test deliverables; default to static/desk checks.
- Ask before installing packages or fetching large weights, stating disk space and time required.
- If the user withdraws approval, stop immediately, leave machine state intact, and report what ran and what did not.
