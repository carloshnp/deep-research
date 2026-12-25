#!/usr/bin/env python3
"""Report style gate: blocks assembled reports with process leaks, dashes, math/currency defects, or readability/layout violations.

Hard errors (exit 1):
- zero or more than one level-1 heading (# ) outside code fences;
- no plain-prose verification status sentence in the first 1200 characters (EN or PT);
- internal plan section IDs (S2.1, S5.5), leaked pack IDs (T1:S2, T3-24), internal draft paths,
  or orchestration/ledger jargon leaks (BRIEFING, wave N, source-pack, run root, cluster O4);
- pasted form-label lines, plain OR bolded (Confidence:, **Confidence:**, - **Verdict:**, Status:, etc.);
- any em dash, en dash, or ASCII ' -- ' dash workaround in prose outside code fences and Sources;
- raw unescaped R$/US$ currency collisions with math, backtick currency spam (>5), unbalanced inline $,
  numbered align/equation, single-row align*, single-line $$...$$, or unbraced PT decimal commas ($2,7$);
- EN/PT filler openers/riders (It is worth noting, Vale ressaltar, Cabe destacar, etc.);
- broken Mermaid blocks (HTML tags <br/>/&gt;, stateDiagram id["..."], xychart-beta length/comma errors);
- collapsed callouts (> [!example]-), duplicate callout prefixes (> [!example] Exemplo:),
  or stacked back-to-back callouts without prose between them;
- any prose paragraph over 180 words, any single sentence over 55 words, or >12 sentences over 40 words;
- any ## or ### section exceeding 1,100 words with zero #### subheadings;
- markdown tables missing a standalone bold **Title** line above them (when tables are present);
- worked-case > [!example] blocks missing >=4/6 anatomy movements (or missing > [!example] when --require-worked-case).

Warnings (exit 0):
- individual prose sentences between 41 and 55 words (up to 12 allowed);
- list density above 25 bullets per 1000 prose words once there are at least 12 bullets;
- tables missing an italic *Note:*/*Nota:* caption below.

Usage:
    python3 check_report_style.py report.md [--lang en|pt] [--require-worked-case]
Exit: 0 passes (warnings allowed), 1 hard defects, 2 usage error.
"""
import re
import sys

PARA_MAX_WORDS = 180
SENT_WARN_WORDS = 40
SENT_HARD_WORDS = 55
MAX_WARN_SENTS = 12
LONG_SECTION_WORDS = 850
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
    (re.compile(r"\b(?:source-pack|run root|pacotes?\s+congelados?|frozen\s+packs?|non-standard\s+(?:source|pack)\s+labels?|evidence\s+freeze|pack\s+summary|task\s+brief|protocol\.md|primary\s+ledger)\b", re.I), "internal pipeline jargon leak"),
    (re.compile(r"research/attached/\S+"), "internal research/attached/ file path leak in prose"),
    (re.compile(r"\bcluster\s+`?O\d+`?\b", re.I), "internal Origin Cluster code (cluster O#) leaked into prose"),
    (re.compile(r"\[\d{1,4}\]\s*(?:-|\bto\b|\ba\b)\s*\[\d{1,4}\]", re.I), "inclusive citation range ([a]-[b] or [a] a [b]): list explicit IDs [a], [b]"),
    (re.compile(r'`"[^"\n]{15,280}"`\s*\[\d{1,4}\]'), "verbatim quote wrapped in code backticks (`\"...\"` [n]): write plain quotes \"...\" [n]"),
    (re.compile(r"`(?:measured|computed|documented|medido|calculado|documentado)`[a-z]{1,3}\b", re.I), "backticked basis tag glued to suffix: write plain prose words without backticks"),
]
INTERNAL_ID = re.compile(r"\bS\d+\.\d+\b")
PACK_LABEL_LEAK = re.compile(r"\bT\d+[:\-]S?\d+\b")

STATUS = {
    "en": re.compile(
        r"(?i)\b("
        r"did not run|not run|not checked|skipped|blocked|"
        r"all (?:verification )?checks? (?:ran|passed|completed)|"
        r"verification (?:status|checks?|ran|passed|completed)|"
        r"citation verification|arithmetic verification|independent (?:factual|adversarial|review)|"
        r"factual and adversarial|checks? (?:that )?ran|verified against|self-review"
        r")\b"
    ),
    "pt": re.compile(
        r"(?i)\b("
        r"n[aã]o (?:executad[oa]s?|rodou|rodaram|verificad[oa]s?|foi executad[oa])|"
        r"pulad[oa]s?|ignorad[oa]s?|bloquead[oa]s?|"
        r"todas as verifica[cç][oõ]es|verifica[cç][oõ]es (?:executadas?|realizadas?|rodaram|passaram)|"
        r"verifica[cç][aã]o (?:completa|executada|realizada|rodou|passou|independente|de cita[cç][oõ]es|aritm[eé]tica)|"
        r"passaram por verifica[cç][aã]o|auditoria (?:factual|adversarial|independente)|"
        r"revis[aã]o (?:factual|adversarial|independente)|checagens? (?:executadas?|realizadas?|rodaram|passaram)|"
        r"auto-?revis[aã]o|verificad[oa]s? contra"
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
        r"emphasizing the role of|studies show that|experts agree that)\b|"
        r"^(?:>\s*)?(Importantly|Crucially|Notably),\s",
        re.I,
    ),
    "pt": re.compile(
        r"\b([ée] importante notar|vale ressaltar|vale notar|vale destacar|cabe destacar|conv[ée]m notar|"
        r"de suma import[âa]ncia|no final do dia|em outras palavras|"
        r"destacando que|ressaltando a import[âa]ncia|evidenciando o papel|"
        r"estudos mostram que|[ée] sabido que)\b|"
        r"^(?:>\s*)?(Note que|Observe que|Importante notar que)\s",
        re.I,
    ),
}

RAW_CURRENCY = re.compile(r"(?<!\\)(?:US|R)\$\s*\d")
BACKTICK_CURRENCY = re.compile(r"`(?:R|US|BRL|USD)?\s*\$\s*\d[^`]*`")
PT_COMMA_MATH = re.compile(r"(?<!\$)\$(?!\$)([^$\n]*\d,\d[^$\n]*)(?<!\$)\$(?!\$)")
NUMBERED_LATEX = re.compile(r"\\begin\{(align|equation|gather)\}")
SINGLE_LINE_DISPLAY = re.compile(r"^\s*(?:>\s*)?\$\$\s*\S.+\S\s*\$\$\s*$")
DUP_CALLOUT_BADGE = re.compile(
    r"^>\s*\[!(?:example|warning|obs|note|summary|tip|info)\]\s*"
    r"(?:Exemplo|Example|Aten[cç][aã]o|Warning|Observa[cç][aã]o|Note|Resumo|Summary)\s*:",
    re.I,
)
COLLAPSED_CALLOUT = re.compile(r"^>\s*\[![a-zA-Z0-9_-]+\]-")
CALLOUT_START = re.compile(r"^>\s*\[!([a-zA-Z0-9_-]+)\]")
BULLET = re.compile(r"^\s*([-*]|\d+\.)\s")
ABBREV = re.compile(
    r"\b(?:et al|fig|figs|tab|eq|dr|prof|mr|mrs|ms|vs|e\.g|i\.e|no|vol|pp|ca|approx|art|inc|ltd|st|sr|sra)\.$",
    re.I,
)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\u00c0-\u00dd(])")
TABLE_SEP = re.compile(r"^\s*\|?[\s:\-]+\|[\s:\-|]+$")


def parse_body_and_mermaid(text):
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
    return prose_lines, mermaid_blocks, raw_lines[:cutoff]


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
                    nums = []
                    for v in vals:
                        try:
                            fv = float(v)
                            if fv > 0:
                                nums.append(fv)
                        except ValueError:
                            pass
                    if len(nums) >= 2 and max(nums) / min(nums) > 80.0:
                        ratio = max(nums) / min(nums)
                        errs.append((ln_no, f"mermaid xychart-beta dynamic range is {ratio:.0f}x ({min(nums)} to {max(nums)}): tiny bars collapse to slivers on linear axis; plot comparable-scale series or use a table"))
    return errs


def check_align_blocks(lines):
    """Detect single-row align* blocks (should be standalone $$...$$)."""
    errs = []
    in_align = False
    start_ln = 0
    rows = 0
    for i, ln in lines:
        s = ln.lstrip("> ").strip()
        if r"\begin{align*}" in s:
            in_align = True
            start_ln = i
            rows = 0
            continue
        if in_align:
            if r"\end{align*}" in s:
                if rows <= 1:
                    errs.append((start_ln, "single-row \\begin{align*}: use standalone multi-line $$...$$ instead"))
                in_align = False
                continue
            if s:
                rows += 1
    return errs


def check_tables_and_sections(lines):
    """Check bold table titles, italic captions, heading hierarchy, and subheadings in long (>1,100w) sections."""
    errs, warns = [], []
    # 1. Section length vs subheading presence + no skipped heading levels + no duplicate H2/H3 titles
    sec_start = 0
    sec_title = ""
    sec_words = 0
    sec_has_h4 = False
    sec_has_child_h3 = False
    last_heading_level = 1
    last_h2_norm = ""

    def _norm_h(h):
        t = re.sub(r"^#{2,4}\s+", "", h.strip())
        t = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", t)
        return re.sub(r"\s+", " ", t).strip().lower()

    for i, ln in lines:
        if ln.startswith("## ") or ln.startswith("### "):
            if sec_title and not sec_has_child_h3 and sec_words > LONG_SECTION_WORDS and not sec_has_h4:
                needed = "###" if sec_title.startswith("## ") else "####"
                errs.append((
                    sec_start,
                    f"section {sec_title!r} has {sec_words} words with zero {needed} subheadings (split sections > {LONG_SECTION_WORDS}w)",
                ))
            if ln.startswith("### ") and sec_title.startswith("## "):
                sec_has_child_h3 = True
            if ln.startswith("## "):
                last_heading_level = 2
                last_h2_norm = _norm_h(ln)
            else:
                if last_h2_norm and _norm_h(ln) == last_h2_norm:
                    errs.append((i, f"duplicate heading title repeats parent ## section verbatim: {ln.strip()!r}"))
                last_heading_level = 3
            sec_start = i
            sec_title = ln.strip()
            sec_words = 0
            sec_has_h4 = False
            sec_has_child_h3 = False
            continue
        if ln.startswith("#### "):
            if last_heading_level in (1, 2):
                parent_lbl = "#" if last_heading_level == 1 else "##"
                errs.append((i, f"skipped heading level (#### directly under {parent_lbl}): use ## under #, ### under ##, and #### only under ###"))
            sec_has_h4 = True
            last_heading_level = 4
        sec_words += len(ln.split())
    if sec_title and not sec_has_child_h3 and sec_words > LONG_SECTION_WORDS and not sec_has_h4:
        needed = "###" if sec_title.startswith("## ") else "####"
        errs.append((
            sec_start,
            f"section {sec_title!r} has {sec_words} words with zero {needed} subheadings (split sections > {LONG_SECTION_WORDS}w)",
        ))

    # 2. Markdown tables outside callouts: expect standalone bold **Title** above
    idx = 0
    n = len(lines)
    while idx < n:
        ln_no, ln = lines[idx]
        if idx + 1 < n and ln.lstrip().startswith("|") and TABLE_SEP.match(lines[idx + 1][1]):
            # Walk back over blank lines (up to 2) to check for bold title
            j = idx - 1
            while j >= 0 and not lines[j][1].strip():
                j -= 1
            prev = lines[j][1].strip() if j >= 0 else ""
            has_bold_title = prev.startswith("**") and prev.endswith("**") and len(prev) >= 6
            # Also allow heading immediately above only if it's a #### table heading? No, enforce **Title**!
            if not has_bold_title:
                errs.append((ln_no, "table missing standalone bold **Title** line above it"))
            # Advance to end of table and check optional *Note:* / *Nota:* caption
            k = idx + 2
            while k < n and lines[k][1].lstrip().startswith("|"):
                k += 1
            m = k
            while m < n and not lines[m][1].strip():
                m += 1
            nxt = lines[m][1].strip() if m < n else ""
            if re.match(r"^(?:Note|Nota|Fonte)\s*:", nxt, re.I):
                errs.append((lines[m][0], "table caption 'Note:'/'Nota:' must be italicized (*Note: ...* / *Nota: ...*)"))
            elif not (nxt.startswith("*") and ("note" in nxt[:15].lower() or "nota" in nxt[:15].lower() or "fonte" in nxt[:15].lower())):
                warns.append((ln_no, "table missing compact *Note:* / *Nota:* caption below"))
            idx = k
            continue
        idx += 1
    return errs, warns


def check_callouts_and_worked_cases(raw_body_lines, require_worked_case=False):
    """Check stacked callouts and 6-movement worked-case anatomy inside > [!example]."""
    errs = []
    # Walk raw lines outside fences to find callout blocks
    in_fence = False
    blocks = []  # (start_line, end_line, kind, text)
    idx = 0
    n = len(raw_body_lines)
    while idx < n:
        ln = raw_body_lines[idx]
        if ln.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            idx += 1
            continue
        if not in_fence:
            m = CALLOUT_START.match(ln)
            if m:
                kind = m.group(1).lower()
                start = idx + 1
                buf = [ln]
                idx += 1
                while idx < n and raw_body_lines[idx].lstrip().startswith(">"):
                    buf.append(raw_body_lines[idx])
                    idx += 1
                blocks.append((start, idx, kind, "\n".join(buf)))
                continue
        idx += 1

    # Check stacked back-to-back callouts without prose between them
    for prev_b, cur_b in zip(blocks, blocks[1:]):
        between = raw_body_lines[prev_b[1] : cur_b[0] - 1]
        if not any(b.strip() for b in between):
            errs.append((cur_b[0], f"stacked callout [!{cur_b[2]}] directly after [!{prev_b[2]}]: add linking prose between callouts"))

    # Check worked-case anatomy on every > [!example] + >=1 [!warning] in analytical modes
    ex_blocks = [b for b in blocks if b[2] == "example"]
    warn_blocks = [b for b in blocks if b[2] == "warning"]
    if require_worked_case and not ex_blocks:
        errs.append((0, "missing structured worked case (> [!example] block required for this mode/plan)"))
    if require_worked_case and not warn_blocks and len(" ".join(raw_body_lines).split()) >= 1500:
        errs.append((0, "missing operational warning callout (>= 1 concise > [!warning] highlighting a hard limit or falsifier required)"))
    for start, _, _, blk in ex_blocks:
        has_scope = bool(re.search(r"\*\*(?:Problema|Enunciado|Cen[áa]rio|Escopo|Dados|Problem|Scenario|Inputs|Scope)[^*\n]{0,35}:?\*\*", blk, re.I))
        has_assump = bool(re.search(r"\*\*(?:Aplicabilidade|Premissas|Hip[óo]teses|Applicability|Assumptions|Preconditions)[^*\n]{0,35}:?\*\*", blk, re.I))
        has_pred = bool(re.search(r"\*\*(?:Estrat[ée]gia|Previs[ãa]o|Expectativa|Prediction|Expectation|Strategy)[^*\n]{0,35}:?\*\*", blk, re.I))
        has_verif = bool(re.search(r"\*\*(?:Verifica[cç][ãa]o|Checagem|Sanity|Verification|Cross-?check)[^*\n]{0,35}:?\*\*", blk, re.I))
        has_pert = bool(re.search(r"\*\*(?:Perturba[cç][ãa]o|Sensibilidade|Falseador|Perturbation|Sensitivity|Falsifier)[^*\n]{0,35}:?\*\*", blk, re.I))
        missing = []
        if not has_scope:
            missing.append("Scenario/Inputs")
        if not has_assump:
            missing.append("Assumptions/Applicability")
        if not has_pred:
            missing.append("Qualitative Expectation")
        if not has_verif:
            missing.append("Verification")
        if not has_pert:
            missing.append("Sensitivity/Perturbation")
        if len(missing) >= 2:
            errs.append((start, f"worked-case [!example] missing movements: {', '.join(missing)}"))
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


def check(path, lang, require_worked_case=False):
    text = open(path, encoding="utf-8").read()
    errors, warnings = [], []
    lines, mermaid_blocks, raw_body = parse_body_and_mermaid(text)

    titles = [i for i, ln in lines if ln.startswith("# ")]
    if not titles:
        errors.append((0, "no level-1 title"))
    elif len(titles) > 1:
        errors.append((titles[1], "second level-1 heading: the report has one title"))

    opening = "\n".join(ln for _, ln in lines)[:STATUS_WINDOW]
    if not STATUS[lang].search(opening):
        hint = 'e.g. "citation verification and independent review ran"' if lang == "en" else 'e.g. "verificação de citações e revisão independente executadas"'
        errors.append(
            (
                0,
                f"no verification status sentence in the first {STATUS_WINDOW} characters "
                f"(lang={lang}) naming checks that ran or were skipped ({hint})",
            )
        )

    backtick_curr_count = 0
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
        no_code_arrow = re.sub(r"`[^`]*`|\$[^$]*\$", "", ln)
        if "->" in no_code_arrow and not ln.lstrip().startswith("<!--"):
            warnings.append((i, "ASCII arrow '->' in prose/table: use Unicode '→' or words"))
        m_fil = FILLERS[lang].search(ln)
        if m_fil:
            hit_f = m_fil.group(1) or m_fil.group(2)
            errors.append((i, f"filler opener/rider ({hit_f!r}): delete and state the point directly"))
        if DUP_CALLOUT_BADGE.match(ln):
            errors.append((i, "redundant callout prefix (e.g. '[!example] Exemplo:'): write descriptive title only"))
        if COLLAPSED_CALLOUT.match(ln):
            errors.append((i, "collapsed callout ('[!type]-'): keep callouts expanded"))
        if SINGLE_LINE_DISPLAY.match(ln):
            errors.append((i, "single-line $$...$$ display math: put $$ on its own opening/closing lines"))

        backtick_curr_count += len(BACKTICK_CURRENCY.findall(ln))
        no_code = re.sub(r"`[^`]*`", "", ln)
        if RAW_CURRENCY.search(no_code):
            errors.append((i, "raw currency '$' (R$/US$) collides with LaTeX math: write ISO BRL/USD"))
        no_disp = no_code.replace("$$", "")
        if no_disp.count("$") % 2 == 1:
            errors.append((i, "unbalanced inline '$' math delimiter on line"))
        if lang == "pt" and PT_COMMA_MATH.search(no_code):
            errors.append((i, "unbraced PT decimal comma in math ($2,7$): write $2{,}7$"))
        m_nl = NUMBERED_LATEX.search(no_code)
        if m_nl:
            errors.append((i, f"numbered LaTeX environment \\begin{{{m_nl.group(1)}}}: use starred {m_nl.group(1)}*"))

    if backtick_curr_count > 5:
        errors.append((0, f"backtick currency spam ({backtick_curr_count} occurrences like `R$ 200`): write plain ISO BRL/USD"))

    errors.extend(check_mermaid_blocks(mermaid_blocks))
    errors.extend(check_align_blocks(lines))
    t_errs, t_warns = check_tables_and_sections(lines)
    errors.extend(t_errs)
    warnings.extend(t_warns)
    errors.extend(check_callouts_and_worked_cases(raw_body, require_worked_case=require_worked_case))

    num_tok_re = re.compile(r"\b\d+(?:[.,]\d+)?%?(?:x|k|M|B)?\b")
    consec_num_run = []
    consec_para_run = []
    for i, ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith(("#", "|", "<", "!", ">", "$$")) or BULLET.match(ln):
            consec_num_run = []
            consec_para_run = []
            continue
        words = len(s.split())
        if words > PARA_MAX_WORDS:
            errors.append((i, f"paragraph of {words} words: split it (limit {PARA_MAX_WORDS})"))
        if words >= 45:
            consec_para_run.append(i)
            if len(consec_para_run) == 5:
                errors.append((consec_para_run[0], f"5 consecutive prose paragraphs without a subheading, table, list, or callout (L{consec_para_run[0]}-L{i}): add visual break"))
        else:
            consec_para_run = []
        clean_num = re.sub(r"\b(?:19|20)\d{2}\b", "", re.sub(r"\[\d+\]", "", s))
        n_nums = len(num_tok_re.findall(clean_num))
        if n_nums >= 15:
            errors.append((i, f"numeric-tuple prose wall ({n_nums} numbers in one paragraph): move into a compact Markdown table or bullet list"))
        elif n_nums >= 12:
            warnings.append((i, f"dense numeric paragraph ({n_nums} numbers): consider a compact table or bullet list"))
        if n_nums >= 9:
            consec_num_run.append((i, n_nums))
            if len(consec_num_run) == 3:
                tot_n = sum(x[1] for x in consec_num_run)
                errors.append((consec_num_run[0][0], f"3 consecutive numeric-heavy prose paragraphs ({tot_n} numbers across L{consec_num_run[0][0]}-L{i}): consolidate into a Markdown table"))
        else:
            consec_num_run = []

    warn_sent_hits = []
    for i, n in sentences(lines):
        if n > SENT_HARD_WORDS:
            errors.append((i, f"run-on sentence of {n} words (hard limit {SENT_HARD_WORDS}): split at connective"))
        elif n > SENT_WARN_WORDS:
            warn_sent_hits.append((i, n))
            warnings.append((i, f"sentence of {n} words (warn above {SENT_WARN_WORDS})"))
    if len(warn_sent_hits) > MAX_WARN_SENTS:
        lines_preview = ", ".join(f"L{ln}({w}w)" for ln, w in warn_sent_hits[:40])
        errors.append((
            0,
            f"too many long sentences ({len(warn_sent_hits)} sentences > {SENT_WARN_WORDS}w, max {MAX_WARN_SENTS}): split {lines_preview}",
        ))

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
    for i, msg in sorted(warnings)[:20]:
        print(f"WARN line {i}: {msg}")
    if len(warnings) > 20:
        print(f"WARN ... ({len(warnings) - 20} more warnings omitted)")
    print(f"-- {len(errors)} errors, {len(warnings)} warnings, {prose_words} prose words --")
    return 1 if errors else 0


def check_section(path, lang):
    """Fast single-subsection gate for Deep-tier parallel writers (no opening STATUS or ## Sources required)."""
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    lines, mermaid_blocks, raw_body = parse_body_and_mermaid(raw)
    errors, warnings = [], []
    backtick_curr_count = 0
    num_tok_re = re.compile(r"\b\d+(?:[.,]\d+)?%?(?:x|k|M|B)?\b")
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
        no_code_arrow = re.sub(r"`[^`]*`|\$[^$]*\$", "", ln)
        if "->" in no_code_arrow and not ln.lstrip().startswith("<!--"):
            warnings.append((i, "ASCII arrow '->' in prose/table: use Unicode '→' or words"))
        m_fil = FILLERS[lang].search(ln)
        if m_fil:
            hit_f = m_fil.group(1) or m_fil.group(2)
            errors.append((i, f"filler opener/rider ({hit_f!r}): delete and state the point directly"))
        if DUP_CALLOUT_BADGE.match(ln):
            errors.append((i, "redundant callout prefix (e.g. '[!example] Exemplo:'): write descriptive title only"))
        if COLLAPSED_CALLOUT.match(ln):
            errors.append((i, "collapsed callout ('[!type]-'): keep callouts expanded"))
        if SINGLE_LINE_DISPLAY.match(ln):
            errors.append((i, "single-line $$...$$ display math: put $$ on its own opening/closing lines"))
        backtick_curr_count += len(BACKTICK_CURRENCY.findall(ln))
        no_code = re.sub(r"`[^`]*`", "", ln)
        if RAW_CURRENCY.search(no_code):
            errors.append((i, "raw currency '$' (R$/US$) collides with LaTeX math: write ISO BRL/USD"))
        no_disp = no_code.replace("$$", "")
        if no_disp.count("$") % 2 == 1:
            errors.append((i, "unbalanced inline '$' math delimiter on line"))
        if lang == "pt" and PT_COMMA_MATH.search(no_code):
            errors.append((i, "unbraced PT decimal comma in math ($2,7$): write $2{,}7$"))
        m_nl = NUMBERED_LATEX.search(no_code)
        if m_nl:
            errors.append((i, f"numbered LaTeX environment \\begin{{{m_nl.group(1)}}}: use starred {m_nl.group(1)}*"))
        s_ln = ln.strip()
        if s_ln and not s_ln.startswith(("#", "|", ">", "-", "*", "$$")) and not re.match(r"^\d+\.\s", s_ln):
            clean_num = re.sub(r"\b(?:19|20)\d{2}\b", "", re.sub(r"\[\d+\]", "", s_ln))
            n_nums = len(num_tok_re.findall(clean_num))
            if n_nums >= 18:
                errors.append((i, f"numeric-tuple prose wall ({n_nums} numbers in one paragraph): move into a compact Markdown table or bullet list"))
    if backtick_curr_count > 3:
        errors.append((0, f"backtick currency spam ({backtick_curr_count} occurrences): write plain ISO BRL/USD"))
    errors.extend(check_mermaid_blocks(mermaid_blocks))
    errors.extend(check_align_blocks(lines))
    t_errs, t_warns = check_tables_and_sections(lines)
    errors.extend(t_errs)
    warnings.extend(t_warns)
    errors.extend(check_callouts_and_worked_cases(raw_body, require_worked_case=False))
    for i, ln in lines:
        s = ln.strip()
        if not s or s.startswith(("#", "|", "<", "!", ">", "$$")) or BULLET.match(ln):
            continue
        words = len(s.split())
        if words > PARA_MAX_WORDS:
            errors.append((i, f"paragraph of {words} words: split it (limit {PARA_MAX_WORDS})"))
    warn_hits = []
    for i, n in sentences(lines):
        if n > SENT_HARD_WORDS:
            errors.append((i, f"run-on sentence of {n} words (hard limit {SENT_HARD_WORDS}): split at connective"))
        elif n > SENT_WARN_WORDS:
            warn_hits.append((i, n))
            warnings.append((i, f"sentence of {n} words (warn above {SENT_WARN_WORDS})"))
    if len(warn_hits) > 4:
        lines_preview = ", ".join(f"L{ln}({w}w)" for ln, w in warn_hits[:20])
        errors.append((0, f"too many long sentences in subsection ({len(warn_hits)} > 4): split {lines_preview}"))
    prose_words = sum(len(ln.split()) for _, ln in lines)
    print(f"== {path} (section) ==")
    for i, msg in sorted(errors):
        print(f"ERROR line {i}: {msg}")
    for i, msg in sorted(warnings)[:10]:
        print(f"WARN line {i}: {msg}")
    print(f"-- {len(errors)} errors, {len(warnings)} warnings, {prose_words} prose words --")
    return 1 if errors else 0


def main(argv):
    lang = "en"
    require_worked_case = False
    args = []
    it = iter(argv[1:])
    for a in it:
        if a == "--lang":
            lang = next(it, "")
        elif a == "--require-worked-case":
            require_worked_case = True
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
    return check(args[0], lang, require_worked_case=require_worked_case)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
