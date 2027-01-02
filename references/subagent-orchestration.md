# Subagent Orchestration and Wave Discipline (Harness-Agnostic)

Use this guide for `Standard` (parallel perspective researchers + parallel verifier and adversarial reviewer) and `Deep` (sequenced waves of tasks). It assumes any agent runtime that can launch subagents or parallel worker tasks with isolated context.

## 1. Core Principles

- **Children inherit no session history.** Every worker brief is saved to disk before dispatch (`outputs/.drafts/<slug>-brief-T<n>.md` or `BRIEFING-<wave>.md`, keeping `plans/` strictly for Analytic Section Cards) and contains every input, constraint, and output path the worker needs.
- **One narrow question and one disjoint output path per worker.** No two concurrent workers ever write to the same file.
- **Cap concurrency.** Keep at most 4 workers in flight at once (or use a structured batch workflow for mechanical fan-outs) so failures surface early before burning budget.
- **Never trust a completion message as proof.** A worker's reply is a self-report. Inspect the file on disk and run the load-bearing check before accepting it.
- **Stop and ask the user on quota or capacity errors** rather than silently downgrading the plan.

## 2. Shared Context (`research/_common.md`)

When dispatching 3 or more workers, write observed Phase 0 environment facts once to `research/_common.md` and instruct every worker to read it first (also repeat a 4-line summary inline in each brief):
- Today's date and the active freshness window.
- Which retrieval channels work and which are unavailable/rate-limited in this session.
- Path to any persisted user-attached source files under `research/attached/`.
- `save_downloads` policy from `protocol.md`: `yes` (save raw fetched files under disjoint `research/downloads/<thread>/` subdirectories, never under `outputs/.drafts/fetched/`) or `no` (do not save raw downloads inside `<run-root>/research/` or `outputs/.drafts/fetched/`; stage any long file in an OS temp dir outside `<run-root>` and delete it after extracting pack excerpts).
- Mandatory output contract: exact table columns, voice tags, read-status labels, and the rule to state "what I could not find" plainly rather than inventing or padding.

Each URL passed inside a brief must come from an observed index or fetched link, never guessed from a feature name.

## 3. Standard Execution Shape

1. **Research batch (Phase 1):** write per-perspective briefs (`T1` to `T4`, including at least one explicit disconfirming angle) to disk, repeat the `save_downloads` policy inline in every brief (assigning disjoint `research/downloads/<T-id>/` paths when `yes`), and launch them in parallel. While they run, the lead inspects the single most load-bearing primary source firsthand and records verified baseline facts in `outputs/.drafts/<slug>-research-direct.md`.
2. **Parent-side spot-checks:** once packs land on disk, verify each file exists, check sample-size/table arithmetic, recompute one derived calculation, and run `scripts/count_sources.py` + `scripts/build_ledger_from_packs.py`.
3. **Synthesis and drafting (Phases 2 and 3):** the lead builds `research/synthesis-matrix.md`, writes and gates `plans/sections.md` (`check_plan.py --tier standard`), and writes the synthesis directly.
4. **Verification batch (Phase 4):** dispatch the **Factual Verifier** and **Adversarial Reviewer** in parallel (handing both the draft, packs, synthesis matrix, and any user basis file). Sequence them only if the reviewer depends on verifier fixes.

## 4. Deep Execution Shape (Waves)

`Deep` runs in sequential waves where each wave drains and passes its gate before the next begins:

1. **`source-pack` wave:** parallel perspective and snowballing workers until coverage/saturation. Record `save_downloads` explicitly in `BRIEFING-<wave>.md` (`yes`: disjoint `research/downloads/<task>/` per worker; `no`: discard temp fetches outside `<run-root>` after writing each pack).
2. **`synthesis-and-plan` phase (lead):** build `research/synthesis-matrix.md`, write `BRIEFING.md` (`templates/template-briefing.md`) and `plans/<id>.md` per section, and gate with `scripts/check_plan.py --tier deep`.
3. **`write` wave:** one writer per section or subsection writing strictly to `outputs/sections/subsections/<id>.<n>-<slug>.md` from its frozen Analytic Section Card and `BRIEFING.md`.
4. **`audit` wave:** parallel Factual Verifier and Adversarial Reviewer passes over section ranges (logging `FATAL`, `MAJOR`, `MINOR` findings).
5. **`fixer` wave:** gated behind its audit; edits only the owning subsection files.
6. **`build` and release gates:** assemble mechanically (`references/report-assembly.md`), run cleanup, style gate, citation render, citation verify, and provenance sidecar.

**First-task gate:** in `Deep`, run the first task of the first writer wave alone and verify its format, heading, citations, and word band before dispatching the rest of the wave.

Track wave tasks in `state.json` at the run root with fields: `task`, `status` (`pending` / `running` / `done` / `blocked`), `output`, and `check` (the mechanical check run and its result).

## 5. Mechanical Acceptance Audit After Writer and Fixer Waves

Before accepting a writer wave, run a quick mechanical check across every generated file:
- **Exact filename:** matches the card's `file` field.
- **Heading line:** starts with the card's exact ID and title; internal headings stay below subsection level.
- **Citation presence:** every file carries at least one ledger ID `[n]` or canonical inline link (writers drop links more often than prose).
- **Word band:** check actual words against each card's `budget` (half-band files usually indicate truncation, not conciseness).
- **Zero em/en dashes** outside code fences.

Before accepting a fixer wave, verify every claimed edit with a two-sided assertion script: **presence** of the replacement wording AND **absence** of the removed wording across all owning files, then re-assemble and re-run the release gates.
