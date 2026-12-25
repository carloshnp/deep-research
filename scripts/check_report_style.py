#!/usr/bin/env python3
"""Report style gate: blocks assembled reports with process leaks, dashes, math/currency defects, or format violations.

Hard errors (exit 1):
- zero or more than one level-1 heading (# ) outside code fences;
- no plain-prose verification status sentence in the first 1200 characters (EN or PT);
- internal plan section IDs (S2.1, S5.5), leaked pack IDs (T1:S2, T3-24), or internal draft paths;
- orchestration process words (BRIEFING, Lead check, wave N, onda N, worker/verifier subagent);
- pasted form-label lines, plain OR bolded (Confidence:, **Confidence:**, - **Verdict:**, Status:, etc.);
- any em dash, en dash, or ASCII ' -- ' dash workaround in prose outside code fences and Sources;
- raw unescaped R$/US$ currency collisions with math, unbalanced inline $, numbered align/equation,
  or unbraced PT decimal commas in math ($2,7$ instead of $2{,}7$) when --lang pt;
- EN/PT filler openers (It is worth noting, Vale ressaltar, Cabe destacar, etc.);
- broken Mermaid blocks (HTML tags <br/>/&gt;, xychart-beta array length mismatch or PT commas);
- collapsed callouts (> [!example]-) or duplicate callout prefixes (> [!example] Exemplo:);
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
    (re.compile(r"outputs/\.drafts/\S+"), "internal draft path leak"),
]
INTERNAL_ID = re.compile(r"\bS\d+\.\d+\b")
PACK_LABEL_LEAK = re.compile(r"\bT\d+[:\-]S?\d+\b")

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
        r"todas as verifica[cç][oõ]es|verifica[cç][oõ]es (?:executadas?|realizadas?|rodaram|passaram)|"
        r"verifica[cç][aã]o (?:completa|executada|realizada|rodou|passou)|"
        r"checagens? (?:executadas?|realizadas?|rodaram|passaram)|"
        r"auto-?revis[aã]o|revis[aã]o independente"
        r")\b"
    ),
}

LABELS = {
    "en": re.compile(
        r"^\s*(?:[-*]\s*)?(?:\*\*)?"
        r"(Confidence|Basis|Verdict|Decision|Status|Mechanism|Cause|Effect|Consequence|Falsifier)"
        r"(?:\*\*)?:\s|^\s*(?:[-*]\s*)?\*\*"
        r"(Confidence|Basis|Verdict|Decision|Status|Mechanism|Cause|Effect|Consequence|Falsifier):\*\*\s"
    ),
    "pt": re.compile(
        r"^\s*(?:[-*]\s*)?(?:\*\*)?"
        r"(Confian[cç]a|Base|Veredito|Decis[aã]o|Status|Mecanismo|Causa|Efeito|Consequ[eê]ncia|Falseador)"
        r"(?:\*\*)?:\s|^\s*(?:[-*]\s*)?\*\*"
        r"(Confian[cç]a|Base|Veredito|Decis[aã]o|Status|Mecanismo|Causa|Efeito|Consequ[eê]ncia|Falseador):\*\*\s"
    ),
}

FILLERS = {
    "en": re.compile(
        r"\b(it is worth noting|it should be emphasized|it is important to note|"
        r"needless to say|highlighting that|underscoring the importance of|"
        r"emphasizing the role of|studies show that|experts agree that)\b",
        re.I,
    ),
    "pt": re.compile(
        r"\b([ée] importante notar|vale ressaltar|vale notar|vale destacar|cabe destacar|"
        r"de suma import[âa]ncia|no final do dia|em outras palavras|"
        r"destacando que|ressaltando a import[âa]ncia|evidenciando o papel|"
        r"estudos mostram que|[ée] sabido que)\b",
        re.I,
    ),
}

RAW_CURRENCY = re.compile(r"(?<!\\)(?:US|R)\$\s*\d")
PT_COMMA_MATH = re.compile(r"(?<!\$)\$(?!\$)([^$\n]*\d,\d[^$\n]*)(?<!\$)\$(?!\$)")
NUMBERED_LATEX = re.compile(r"\\begin\{(align|equation|gather)\}")
DUP_CALLOUT_BADGE = re.compile(
    r"^>\s*\[!(?:example|warning|obs|note|summary|tip|info)\]\s*"
    r"(?:Exemplo|Example|Aten[cç][aã]o|Warning|Observa[cç][aã]o|Note|Resumo|Summary)\s*:",
    re.I,
)
COLLAPSED_CALLOUT = re.compile(r"^>\s*\[![a-zA-Z0-9_-]+\]-")
BULLET = re.compile(r"^\s*([-*]|\d+\.)\s")
ABBREV = re.compile(
    r"\b(?:et al|fig|figs|tab|eq|dr|prof|mr|mrs|ms|vs|e\.g|i\.e|no|vol|pp|ca|approx|art|inc|ltd|st|sr|sra)\.$",
    re.I,
)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\u00c0-\u00dd(])")


def parse_body_and_mermaid(text):
    """Return (prose_lines, mermaid_blocks) outside Sources block."""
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
    prose_lines = []
    mermaid_blocks = []
    in_fence = False
    in_mermaid = False
    cur_m_start = 0
    cur_m_lines = []

    for i, line in enumerate(raw_lines[:cutoff], 1):
        s = line.lstrip()
        if s.startswith(("```", "~~~")):
            if not in_fence:
                in_fence = True
                if s.lower().startswith("```mermaid"):
                    in_mermaid = True
                    cur_m_start = i
                    cur_m_lines = []
            else:
                if in_mermaid:
                    mermaid_blocks.append((cur_m_start, cur_m_lines))
                    in_mermaid = False
                in_fence = False
            continue
        if in_fence:
            if in_mermaid:
                cur_m_lines.append((i, line))
        else:
            prose_lines.append((i, line))
    return prose_lines, mermaid_blocks


def check_mermaid_blocks(mermaid_blocks):
    errs = []
    for start_line, mlines in mermaid_blocks:
        body = "\n".join(ln for _, ln in mlines)
        for ln_no, ln in mlines:
            if re.search(r"<br\s*/?>|&gt;|&lt;|&amp;", ln, re.I):
                errs.append((ln_no, "mermaid HTML tag/entity (<br/> or &gt;): use plain text or quoted labels"))
        if "stateDiagram" in body:
            for ln_no, ln in mlines:
                if re.search(r'\b\w+\["[^"]+"\]', ln):
                    errs.append((ln_no, "mermaid stateDiagram does not support id[\"label\"]: use flowchart LR/TD"))
        if "xychart-beta" in body:
            x_len = None
            for ln_no, ln in mlines:
                xm = re.search(r"x-axis\b.*?\[([^\]]+)\]", ln)
                if xm:
                    x_len = len([x.strip() for x in xm.group(1).split(",") if x.strip()])
                lm = re.match(r"^\s*(?:line|bar)\s*\[([^\]]+)\]", ln)
                if lm:
                    raw_arr = lm.group(1)
                    if re.search(r"\d,\d", raw_arr) and not re.search(r"\d,\s+\d", raw_arr):
                        errs.append((ln_no, "mermaid xychart-beta array uses PT decimal comma; use ASCII dots"))
                    vals = [x.strip() for x in raw_arr.split(",") if x.strip()]
                    if x_len is not None and len(vals) != x_len:
                        errs.append((ln_no, f"mermaid xychart-beta series has {len(vals)} points vs {x_len} x-axis ticks"))
    return errs


def split_sentences(line):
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
    for i, line in lines:
        s = line.strip()
        if not s or s.startswith(("#", "|", "<", "!")):
            continue
        if s.startswith(">"):
            s = s.lstrip("> ").strip()
            if not s or s.startswith("[!"):
                continue
        for part in split_sentences(s):
            n = len(part.split())
            if n:
                yield i, n


def check(path, lang):
    text = open(path, encoding="utf-8").read()
    errors, warnings = [], []
    lines, mermaid_blocks = parse_body_and_mermaid(text)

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
        m_pk = PACK_LABEL_LEAK.search(ln)
        if m_pk:
            errors.append((i, f"leaked pack label: {m_pk.group(0)} (cite ledger [n] instead)"))
        m_lbl = LABELS[lang].match(ln)
        if m_lbl:
            lbl = m_lbl.group(1) or m_lbl.group(2)
            errors.append((i, f"label line: {lbl}: (write natural prose without form labels)"))
        if EM in ln or EN in ln:
            errors.append((i, "em or en dash in prose: run scripts/post_write_cleanup.py"))
        if " -- " in ln and not ln.lstrip().startswith("|"):
            errors.append((i, "ASCII ' -- ' dash workaround in prose: use comma, colon, or parentheses"))
        m_fil = FILLERS[lang].search(ln)
        if m_fil:
            errors.append((i, f"filler opener/rider ({m_fil.group(1)!r}): delete and state the point directly"))
        if DUP_CALLOUT_BADGE.match(ln):
            errors.append((i, "redundant callout prefix (e.g. '[!example] Exemplo:'): write descriptive title only"))
        if COLLAPSED_CALLOUT.match(ln):
            errors.append((i, "collapsed callout ('[!type]-'): keep callouts expanded"))

        no_code = re.sub(r"`[^`]*`", "", ln)
        if RAW_CURRENCY.search(no_code):
            errors.append((i, "raw currency '$' (R$/US$) collides with LaTeX math: use BRL/USD or R\\$/US\\$ or &#36;"))
        no_disp = no_code.replace("$$", "")
        if no_disp.count("$") % 2 == 1:
            errors.append((i, "unbalanced inline '$' math delimiter on line"))
        if lang == "pt" and PT_COMMA_MATH.search(no_code):
            errors.append((i, "unbraced PT decimal comma in math ($2,7$): write $2{,}7$"))
        m_nl = NUMBERED_LATEX.search(no_code)
        if m_nl:
            errors.append((i, f"numbered LaTeX environment \\begin{{{m_nl.group(1)}}}: use starred {m_nl.group(1)}*"))

    errors.extend(check_mermaid_blocks(mermaid_blocks))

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
    for i, msg in sorted(warnings)[:25]:
        print(f"WARN line {i}: {msg}")
    if len(warnings) > 25:
        print(f"WARN ... ({len(warnings) - 25} more warnings omitted)")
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
