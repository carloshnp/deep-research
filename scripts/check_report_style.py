#!/usr/bin/env python3
"""Report style gate: blocks assembled reports with process leaks, dashes, or format defects.

Hard errors (exit 1):
- zero or more than one level-1 heading (# ) outside code fences;
- no plain-prose verification status sentence in the first 1200 characters (EN or PT,
  accepting either 'all checks ran' or explicit skipped/blocked check declarations);
- internal plan section IDs (S2.1, S5.5);
- orchestration process words (BRIEFING, Lead check, wave N, onda N, worker/verifier subagent);
- pasted form-label lines (Confidence:, Basis:, Verdict:, Decision:, Status:, Mechanism:, etc.)
  strictly outside fenced code blocks;
- any em dash or en dash in prose outside code fences and outside the Sources block;
- any prose paragraph over 180 words.

Warnings (exit 0):
- a prose sentence over 40 words (Unicode-aware, skipping common abbreviations);
- list density above 25 bullets per 1000 prose words once there are at least 12 bullets.

Usage:
    python3 check_report_style.py report.md [--lang en|pt]
Exit: 0 passes (warnings allowed), 1 hard defects, 2 usage error.
"""
import re
import sys

PARA_MAX_WORDS = 180
SENT_WARN_WORDS = 40
BULLETS_MIN, BULLETS_PER_1000 = 12, 25
STATUS_WINDOW = 1200
EM = "\u2014"
EN = "\u2013"

SOURCES_HEADER = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(?:sources|fontes):?(?:\*\*)?\s*$",
    re.I,
)

PROCESS = [
    (re.compile(r"\bBRIEFING\b"), "BRIEFING (process word)"),
    (re.compile(r"\bLead check\b"), "Lead check (process note)"),
    (re.compile(r"\b(?:wave|onda)\s+\d+\b", re.I), "wave/onda N (process word)"),
    (
        re.compile(
            r"\b(?:researcher|verifier|reviewer|writer|fixer|audit)\s+subagents?\b",
            re.I,
        ),
        "orchestration subagent role (process word)",
    ),
    (
        re.compile(r"\bsubagents?\s+(?:batch|wave|brief|output|pack)\b", re.I),
        "subagent orchestration artifact (process word)",
    ),
    (re.compile(r"\bplan gate\b", re.I), "plan gate (process word)"),
]
INTERNAL_ID = re.compile(r"\bS\d+\.\d+\b")

STATUS = {
    "en": re.compile(
        r"(?i)\b("
        r"did not run|not run|not checked|skipped|blocked|"
        r"all (?:verification )?checks? (?:ran|passed|completed)|"
        r"verification (?:status|checks?|ran|passed|completed)|"
        r"checks? (?:that )?ran|verified against|self-review"
        r")\b"
    ),
    "pt": re.compile(
        r"(?i)\b("
        r"n[aã]o (?:executad[oa]s?|rodou|rodaram|verificad[oa]s?|foi executad[oa])|"
        r"pulad[oa]s?|ignorad[oa]s?|bloquead[oa]s?|"
        r"todas as verifica[cç][oõ]es|verifica[cç][aã]o (?:completa|executada|realizada|rodou|passou)|"
        r"checagens? (?:executadas?|realizadas?|rodaram|passaram)|"
        r"auto-?revis[aã]o|revis[aã]o independente"
        r")\b"
    ),
}

LABELS = {
    "en": re.compile(
        r"^(Confidence|Basis|Verdict|Decision|Status|Mechanism|Cause|Effect|Consequence):\s"
    ),
    "pt": re.compile(
        r"^(Confian[cç]a|Base|Veredito|Decis[aã]o|Status|Mecanismo|Causa|Efeito|Consequ[eê]ncia):\s"
    ),
}

BULLET = re.compile(r"^\s*([-*]|\d+\.)\s")
ABBREV = re.compile(
    r"\b(?:et al|fig|figs|tab|eq|dr|prof|mr|mrs|ms|vs|e\.g|i\.e|no|vol|pp|ca|approx)\.$",
    re.I,
)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\u00c0-\u00dd(])")


def body_prose_lines(text):
    """Yield (line_no, line) outside fenced code blocks and before the final Sources block."""
    raw_lines = text.splitlines()
    sources_idx = -1
    in_fence = False
    for idx, line in enumerate(raw_lines):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if not in_fence and SOURCES_HEADER.match(line):
            sources_idx = idx

    cutoff = sources_idx if sources_idx >= 0 else len(raw_lines)
    in_fence = False
    for i, line in enumerate(raw_lines[:cutoff], 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield i, line


def split_sentences(line):
    """Split a prose line into sentences while preserving common abbreviations."""
    s = re.sub(r"`[^`]*`", "x", line.strip())
    parts = SENT_SPLIT.split(s)
    merged = []
    for p in parts:
        if merged and ABBREV.search(merged[-1]):
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    return merged


def sentences(lines):
    """Yield (line_no, word_count) for prose sentences."""
    for i, line in lines:
        s = line.strip()
        if not s or s.startswith(("#", "|", "<", "!")):
            continue
        for part in split_sentences(s):
            n = len(part.split())
            if n:
                yield i, n


def check(path, lang):
    text = open(path, encoding="utf-8").read()
    errors, warnings = [], []
    lines = list(body_prose_lines(text))

    titles = [i for i, ln in lines if ln.startswith("# ")]
    if not titles:
        errors.append((0, "no level-1 title"))
    elif len(titles) > 1:
        errors.append((titles[1], "second level-1 heading: the report has one title"))

    opening = "\n".join(ln for _, ln in lines)[:STATUS_WINDOW]
    if not STATUS[lang].search(opening):
        errors.append(
            (
                0,
                f"no verification status sentence in the first {STATUS_WINDOW} characters "
                f"(lang={lang}) naming checks that ran or were skipped",
            )
        )

    for i, ln in lines:
        for pat, name in PROCESS:
            if pat.search(ln):
                errors.append((i, f"process note: {name}"))
        m_id = INTERNAL_ID.search(ln)
        if m_id:
            errors.append((i, f"internal section ID: {m_id.group(0)}"))
        m_lbl = LABELS[lang].match(ln)
        if m_lbl:
            errors.append((i, f"label line: {m_lbl.group(0).strip()}"))
        if EM in ln or EN in ln:
            errors.append((i, "em or en dash in prose: run scripts/post_write_cleanup.py"))

    for i, ln in lines:
        s = ln.strip()
        if not s or s.startswith(("#", "|", "<", "!", ">")) or BULLET.match(ln):
            continue
        words = len(s.split())
        if words > PARA_MAX_WORDS:
            errors.append((i, f"paragraph of {words} words: split it (limit {PARA_MAX_WORDS})"))

    for i, n in sentences(lines):
        if n > SENT_WARN_WORDS:
            warnings.append((i, f"sentence of {n} words (warn above {SENT_WARN_WORDS})"))

    bullets = sum(1 for _, ln in lines if BULLET.match(ln))
    prose_words = sum(len(ln.split()) for _, ln in lines)
    if bullets >= BULLETS_MIN and prose_words and bullets * 1000 / prose_words > BULLETS_PER_1000:
        warnings.append(
            (
                0,
                f"list density: {bullets} bullet lines in {prose_words} prose words "
                f"(warn above {BULLETS_PER_1000} per 1000)",
            )
        )

    print(f"== {path} ==")
    for i, msg in sorted(errors):
        print(f"ERROR line {i}: {msg}")
    for i, msg in sorted(warnings):
        print(f"WARN line {i}: {msg}")
    print(f"-- {len(errors)} errors, {len(warnings)} warnings, {prose_words} prose words --")
    return 1 if errors else 0


def main(argv):
    lang = "en"
    args = []
    it = iter(argv[1:])
    for a in it:
        if a == "--lang":
            lang = next(it, "")
        elif a == "--report":
            continue
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            args.append(a)
    if len(args) != 1 or lang not in LABELS:
        print(__doc__)
        return 2
    return check(args[0], lang)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
