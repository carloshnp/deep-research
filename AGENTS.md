# Agent Instructions

This directory holds the `deep-research` v1.0.0 skill (harness-agnostic, SALSA + MLR methodology). Read `SKILL.md` as the router and load only the active phase file from `rules/`.

## Architecture

- `SKILL.md`: compact router (keep under ~160 lines and ~1,500 words).
- `rules/`: phase-loaded operative contracts (`protocol-and-search.md`, `appraisal-and-synthesis.md`, `writing-and-citations.md`, `verification-and-delivery.md`).
- `references/methodology/`: academic evidence base (`research-evidence.md`), 5-phase SALSA pipeline (`pipeline.md`), 10-field Analytic Section Card (`analytic-card.md`), and WoE/ACH/CERQual rubrics (`appraisal-and-ach.md`).
- `references/`: harness-agnostic execution, retrieval, writing, citation, assembly, and gate guides; optional add-ons live in `references/addons/`.
- `templates/`: starter files for protocols, synthesis matrices, Analytic Section Cards, Scout briefs, and Deep briefings.
- `scripts/`: stdlib-only Python gates and tools, verified by `scripts/test_gates.py`.

## Rules for Edits

- Keep the core skill harness-agnostic: speak in abstract capabilities (web search, page/PDF fetch, scholarly APIs, parallel workers) rather than vendor-specific runtime tools.
- Keep em dashes and en dashes out of all markdown files and generated reports (the sole permitted en dash in code is inside the regex in `scripts/sources.py`).
- Never append one-session post-mortems to `SKILL.md`; refine the owning rule in `rules/` or `references/` in place.
- Run `python3 scripts/test_gates.py` before finishing any edit to scripts, templates, or referenced paths.
