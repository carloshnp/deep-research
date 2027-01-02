# BRIEFING WAVE: <wave-name>

> Sibling wave brief for `Deep` runs. Overrides nothing in `BRIEFING.md`; scopes one wave only.

- **Parent briefing:** `BRIEFING.md`
- **Shared environment facts:** `research/_common.md`
- **Save downloaded files:** <yes (disjoint research/downloads/<task>/) | no (packs only; discard temp files outside run root)>
- **Wave type:** <source-pack | write | audit | fixer | build>
- **Goal:** <one sentence stating what this wave produces and why>

## Inputs (Verified Present on Disk)

- <list exact files this wave reads, verified present before dispatch>

## Deliverables (Disjoint Paths)

| Worker / Task | Assigned Scope | Exact Output Path | Acceptance Check |
|:---|:---|:---|:---|
| <task-1> | <card or perspective> | <exact path> | <mechanical check or assertion> |

## Do Not Touch

- <files outside this wave's ownership; never edit an assembled report directly during a write or fixer wave>

## Exit Gate

- <exact command(s) that must exit 0 before this wave is accepted>
