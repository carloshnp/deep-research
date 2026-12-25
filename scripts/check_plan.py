#!/usr/bin/env python3
"""Plan gate: validate 10-field Analytic Section Cards before drafting.

Fails when a subsection card is missing a field, carries an empty or placeholder
value, states a budget outside the tier band, uses an uncalibrated confidence
rating (or omits a falsifier/assumption cue), cites raw pack labels (T1:S2)
instead of ledger IDs, repeats a duplicate output file path across cards, carries
legacy pedagogical fields, lacks any substantive rebuttal across the plan, or
lacks any substantive worked_case in comparative mode.

Usage:
    python3 check_plan.py [--tier standard|deep] [--mode scoping|comparative|causal|mlr]
                          [--require-worked-case] plans/sections.md [...]
Exit: 0 all cards complete, 1 defects found, 2 usage error.
"""
import argparse
import re
import sys

FIELDS = [
    ("question", "one analytical question this subsection answers"),
    ("claim", "qualified verdict or finding sentence, bottom line up front"),
    ("warrant", "causal mechanism or analytical bridge linking evidence to claim"),
    ("evidence", "independent ledger IDs, voices, WoE ratings, exact numbers"),
    ("rebuttal", "strongest counter-evidence/limit, or 'none: <reason>'"),
    ("confidence", "high/moderate/low (or alta/moderada/baixa) + CERQual rationale and falsifier"),
    ("worked_case", "concrete dated instantiation/calculation, or 'none: <reason>'"),
    ("boundary", "what this subsection excludes and where it lives"),
    ("budget", "integer target words within the tier band"),
    ("file", "output path or target section anchor"),
]

LEGACY_FIELDS = {"reader", "entry", "point", "chain", "principle", "instance", "limit", "source"}

TIER_BUDGETS = {
    "standard": (150, 1350),
    "deep": (250, 1200),
}

PLACEHOLDER = re.compile(r"^\s*(tbd|todo|n/a|\.\.\.|\u2026|<[^>]*>|x+)\s*$", re.I)
CARD_HEAD = re.compile(r"^###\s+(.+?)\s*$")
FIELD_LINE = re.compile(r"^\s*[-*]\s*\*\*([a-z_ ]+?):?\*\*\s*:?\s*(.*)$", re.I)
CONFIDENCE_RE = re.compile(
    r"^(high|moderate|low|alta|moderada|baixa)\b[\s:;,\(\-]*(.+)$",
    re.I,
)
FALSIFIER_CUE_RE = re.compile(
    r"\b(falsif|falsead|falseavel|false[áa]vel|overturn|invert|flip|refut|revers|mudar|"
    r"derrub|signpost|sinal|assump|premiss|hip[óo]tese|se\s+nov|if\s+new|if\s+future|caso\s+)\w*",
    re.I,
)
RAW_PACK_LABEL_RE = re.compile(r"\bT\d+[:\-]S\d+\b")
NONE_PREFIX = re.compile(r"^(none|nenhum|nenhuma)\b", re.I)
NONE_WITH_REASON = re.compile(r"^(none|nenhum|nenhuma)\s*:\s*(\S.+)$", re.I)


def _extract_card_id(heading_rest: str) -> str | None:
    """Match '1.1 Title', 'S1.1 Title', or 'Section 1: Title' / 'Seção 2: Title'."""
    tokens = heading_rest.split()
    if not tokens:
        return None
    if re.search(r"\d", tokens[0]):
        return tokens[0].rstrip(":")
    if len(tokens) >= 2 and re.search(r"\d", tokens[1]):
        return f"{tokens[0]} {tokens[1].rstrip(':')}"
    return None


def entries(text):
    """Yield (card_id, {field: value}, line_no) for each '### <id>' card."""
    cur, fields, start = None, {}, 0
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = CARD_HEAD.match(line)
        if m:
            cid = _extract_card_id(m.group(1))
            if cid:
                if cur:
                    yield cur, fields, start
                cur, fields, start = cid, {}, i
                continue
        if cur:
            f = FIELD_LINE.match(line)
            if f:
                key = f.group(1).strip().lower().replace(" ", "_")
                fields[key] = f.group(2).strip()
    if cur:
        yield cur, fields, start


def is_none_value(val):
    return bool(NONE_PREFIX.match(val.strip()))


def check_file(path, budget_min, budget_max, seen_files):
    text = open(path, encoding="utf-8").read()
    found = list(entries(text))
    problems = []
    substantive_rebuttals = 0
    substantive_worked_cases = 0

    if not found:
        if "<section-id>" in text or "<subsection title>" in text:
            problems.append(f"{path}: unedited template, no analytic cards filled in")
        else:
            problems.append(f"{path}: no '### <id>' subsection cards found")
        return found, problems, 0, 0

    valid_keys = {k for k, _ in FIELDS}
    for cid, fields, line in found:
        legacy_hits = sorted(set(fields) & LEGACY_FIELDS)
        if legacy_hits:
            problems.append(
                f"{path}:{line} card {cid}: retired pedagogical field(s) {legacy_hits}; "
                "migrate to 10-field Analytic Section Card (references/methodology/analytic-card.md)"
            )

        extra = sorted(set(fields) - valid_keys - LEGACY_FIELDS)
        if extra:
            problems.append(f"{path}:{line} card {cid}: unknown field(s) {extra}")

        for key, desc in FIELDS:
            if key not in fields:
                problems.append(f"{path}:{line} card {cid}: missing field '{key}' ({desc})")
                continue
            val = fields[key]
            if not val:
                problems.append(f"{path}:{line} card {cid}: field '{key}' is empty")
                continue
            if PLACEHOLDER.match(val):
                problems.append(f"{path}:{line} card {cid}: field '{key}' is a placeholder: {val!r}")
                continue

            if key == "budget":
                m = re.match(r"^(\d+)\b", val)
                if not m:
                    problems.append(f"{path}:{line} card {cid}: budget is not a number: {val!r}")
                elif not budget_min <= int(m.group(1)) <= budget_max:
                    problems.append(
                        f"{path}:{line} card {cid}: budget {m.group(1)} outside "
                        f"{budget_min} to {budget_max}"
                    )
            elif key == "evidence":
                raw_hits = sorted(set(RAW_PACK_LABEL_RE.findall(val)))
                if raw_hits:
                    problems.append(
                        f"{path}:{line} card {cid}: raw pack label(s) {raw_hits} in evidence; "
                        "cite mapped ledger IDs [n] instead of local pack labels"
                    )
            elif key == "confidence":
                cm = CONFIDENCE_RE.match(val)
                if not cm or len(cm.group(2).strip().split()) < 3:
                    problems.append(
                        f"{path}:{line} card {cid}: confidence must start with "
                        "high/moderate/low (or alta/moderada/baixa) followed by a CERQual "
                        f"rationale (got {val!r})"
                    )
                elif not FALSIFIER_CUE_RE.search(cm.group(2)):
                    problems.append(
                        f"{path}:{line} card {cid}: confidence missing key assumption or "
                        f"falsifier cue (got {val!r})"
                    )
            elif key == "file":
                norm_f = val.strip().strip("`")
                if norm_f in seen_files:
                    problems.append(
                        f"{path}:{line} card {cid}: duplicate file target {norm_f!r} "
                        f"(already owned by {seen_files[norm_f]})"
                    )
                else:
                    seen_files[norm_f] = f"{path}:{cid}"
            elif key == "rebuttal":
                if is_none_value(val):
                    if not NONE_WITH_REASON.match(val):
                        problems.append(
                            f"{path}:{line} card {cid}: bare 'none' in rebuttal; "
                            "write 'none: <explicit reason>'"
                        )
                else:
                    substantive_rebuttals += 1
            elif key == "worked_case":
                if is_none_value(val):
                    if not NONE_WITH_REASON.match(val):
                        problems.append(
                            f"{path}:{line} card {cid}: bare 'none' in worked_case; "
                            "write 'none: <explicit reason>'"
                        )
                else:
                    substantive_worked_cases += 1

    return found, problems, substantive_rebuttals, substantive_worked_cases


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--tier",
        choices=sorted(TIER_BUDGETS),
        default="deep",
        help="depth tier controlling budget bounds (default: deep)",
    )
    ap.add_argument(
        "--mode",
        choices=["scoping", "comparative", "causal", "mlr"],
        default=None,
        help="optional research mode for mode-specific requirements",
    )
    ap.add_argument(
        "--require-worked-case",
        action="store_true",
        help="require at least one substantive worked_case across the plan",
    )
    ap.add_argument("plans", nargs="+", help="plan markdown files to validate")
    args = ap.parse_args(argv)

    budget_min, budget_max = TIER_BUDGETS[args.tier]
    total_cards = 0
    total_rebuttals = 0
    total_worked_cases = 0
    all_problems = []
    seen_files = {}

    for path in args.plans:
        try:
            found, problems, rebuttals, worked = check_file(path, budget_min, budget_max, seen_files)
        except OSError as exc:
            all_problems.append(f"{path}: cannot read: {exc}")
            continue
        total_cards += len(found)
        total_rebuttals += rebuttals
        total_worked_cases += worked
        all_problems.extend(problems)

    if total_cards > 0 and total_rebuttals == 0:
        all_problems.append(
            "plan-level defect: every card has rebuttal='none'; at least one substantive "
            "rebuttal or counter-evidence card is required"
        )

    need_worked = args.require_worked_case or args.mode == "comparative"
    if total_cards > 0 and need_worked and total_worked_cases == 0:
        all_problems.append(
            "plan-level defect: every card has worked_case='none'; at least one concrete "
            "worked_case is required for comparative/actionable reports"
        )

    if all_problems:
        print(f"FAIL: {len(all_problems)} defect(s) across {total_cards} card(s)")
        for p in all_problems:
            print("  " + p)
        return 1

    print(
        f"OK: {total_cards} card(s) complete ({len(FIELDS)} fields each, tier={args.tier}, "
        f"rebuttals={total_rebuttals}, worked_cases={total_worked_cases})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
