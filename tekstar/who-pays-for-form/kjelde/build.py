"""Markdown manuscript -> LaTeX in the style of the reference PDF (helleristingar-som-sinn)."""
import re, json, pathlib, sys

ROOT = pathlib.Path("/home/claude/final")
md = (ROOT / "paper.md").read_text()
# Captions are cut to the reference's length (two to seven lines); the details stay in the text.
CAPS = {
 1: "Who pays for symmetric bands in the tile world. Each row is one payer's share of the mean log frequency per form at description length K, relative to K = 12; the rows sum to the observed row. The grammar pays 5.75 of 7.34 log units with the stamp tool and nothing with the stitch tool; the agents pay 1.6 in both; r is zero. Dashed: what ingression would add.",
 2: "The morphospace (schematic; positions invented). On the plane, the twelve tiles the stamp corpus makes most often; outlined, the adjacent possible one grammar step away; rings, the landscape Λ; hatched, the forbidden region V(t), with an open pocket beyond it that cannot be reached; the cone, one agent's light cone Γ(A).",
 3: "The bounded agent (schematic). (a) Care and capacity cross into the held axes H(A) and three ways to miss; P4 predicts that failures gather outside H(A). (b) One step of the kernel: the grammar proposes, the agent evaluates by its care-weighted estimate, and the step is accepted with probability min{1, exp(−βΔΦ_A)}. Habit acts on what is proposed, care on what is accepted.",
 4: "The five accounting tests of Table 2, each drawn from material in this paper: (a) tiles of the tile world, positions schematic; (b) the 357 chairs of Figure 11, spread as scaled median absolute deviation over the median; (c) description length with the stamp tool at full care (filled) and with care withdrawn (open); (d) the care paradox of section 5.6; (e) schematic.",
 5: "The kernel and the variance law. (a) Distance of generate-and-test chains (300,000 steps) from the exact distribution, beside an independent sample of the same size. (b) Measured variance against 1/(βWc) in 30 settings. (c) Variance below a forbidden boundary at distance δ; line, truncated-normal prediction.",
 6: "Light cones, traps and detours. (a) One run each from inside a cup with arm length 6. (b) Share of 12 runs escaping within 3,000 steps, for four arm lengths. (c) The minimum light cone, 2L + 5. (d) Steps to goal; open markers, most thermal runs failed within the cap.",
 7: "Style as swarm. (a) Final forms of one run, filled and open by policy. (b) Gap between the policies after 80 generations against curvature on the free axis (mean and SD of 20 runs); line, without copying. (c) Prediction error removed by the style label, for planted pulls κ (40 runs each; dashed, null 95th percentile). (d) Policies swapped at generation 40, with and without a planted pull; outlines, one SD.",
 8: "Care. (a, b) Mean description length as care is scaled from full (s = 1) to withdrawn (s = 0), for a preference acting through evaluation or through habit; dashed, the grammar alone. (c) True legibility error against priority, for a true and an inverted estimate.",
 9: "The ledger test. (a) One null corpus of 200,000 forms per tool. (b) False positives over 200 null corpora of 2,000 forms per tool, for measurement error 0, 0.1 and 0.25 from left to right; dashed, 5 %. (c) Share of corpora flagged by the two-tool rule against planted γ, for 8,000, 2,000 and 500 forms per tool from left to right. (d) γ estimated in each tool; bars, medians.",
 10: "The ship pilot (Finne 2026b). (a) Twenty-four Bronze Age ships from Tanum. (b) Sites with ships (filled) and Stone Age boats (open). (c) Summed date ranges. (d) A ring divided by one diameter is the shorter derivation, yet the chariot wheel's cross outnumbers it 88 to 4. Tracings from Petroglyf, mostly after SHFA; land from Natural Earth.",
 11: "The variance law in chairs. (a) 357 dated chairs from Nasjonalmuseet and the Victoria and Albert Museum, drawn at one scale and overlaid: the seats gather at 46 cm, the backs range from 58 to 144 cm. (b) Seat against overall height; Theil-Sen slope 0.09 here, 0.20 in the sealed round; dashed, growth in proportion. (c) Spread of five measures in the sealed round on 253 Rijksmuseum chairs.",
 12: "The decisive test of section 7. (a) The registered protocol as amended in sections 7.4 to 7.7: chains of makers with two tools swapped between sessions (stand-ins from the tile world), payers measured apart, corpora measured once stable, chains as the units. (b) The four outcomes, with invented 90 % intervals for stamp (filled) and stitch (open) against bounds of ±0.05; Plate 10 runs the rule on simulated studies.",
}
for n_, cap_ in CAPS.items():
    old_ = md[md.index(f"**Figure {n_}.**"):].split("\n", 1)[0]
    md = md.replace(old_, f"**Figure {n_}.** " + cap_)
md = md.replace("rules a → b wherever", "rules a→b wherever")
LISTRE = re.compile(r"^(- |\d+\. )")
TABSPEC = {1: (118, 112, 158), 3: (98, 172, 118), 4: (33, 95, 138, 110)}
T2LABELS = ["FORMLÆRE", "Functionalism", "Cultural attraction", "Autonomy of style"]

FIGFILES = {1: "concept1_ledger", 2: "concept2_morphospace", 3: "concept3_agent", 4: "concept4_tests",
            5: "fig1_kernel_variance", 6: "fig2_light_cone", 7: "fig3_style_swarm", 8: "fig4_care",
            9: "fig5_ledger", 10: "concept5_pilot_scales", 11: "concept7_chairs", 12: "concept6_decisive_test"}

GREEK = "αβγδεζηθικλμνξοπρστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩϕϑϵ"
OPS = "∝≈≤≥−×·∑∂∈∉∅⊆⊂→←∞′″⁻¹²³√∫∇⊕⟨⟩≠±∪∩₀₁₂₃₄₅₆₇₈₉𝕄𝒟"
SUBDIG = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
MATHCHARS = GREEK + OPS

# ---------------------------------------------------------------- inline math
FUNCS = {"exp": r"\exp", "log": r"\log", "ln": r"\ln", "min": r"\min", "max": r"\max", "Var": r"\mathrm{Var}", "Cov": r"\mathrm{Cov}", "cos": r"\cos"}

def sub_script(s):
    """Content of a subscript: multi-letter words upright, single symbols italic."""
    if re.fullmatch(r"[A-Za-z]{2,}", s):
        return r"\mathrm{" + s + "}"
    return s

def to_math(span):
    """Turn a plain-text formula fragment into LaTeX math (unicode-math keeps Greek as typed)."""
    t = span
    t = re.sub(r"([_^])\{([^{}]*)\}", lambda m: m.group(1) + "\x04" + m.group(2) + "\x05", t)
    t = t.replace("{", "\x02").replace("}", "\x03")
    t = t.replace("⁻¹", "^{-1}").replace("⁻⁶", "^{-6}").replace("²", "^{2}").replace("³", "^{3}")
    t = re.sub(r"[₀-₉]+", lambda m: "_\x04" + m.group(0).translate(SUBDIG) + "\x05", t)
    t = re.sub(r"(?<=[A-Za-z)])[*\x01]", "^{*}", t)
    t = re.sub(r"\bK\+(?=$|[\s,.)])", "K^{+}", t)
    t = t.replace("γ̂", r"\hat{γ}").replace("â", r"\hat{a}")
    t = t.replace("Λ̂", r"\hat{Λ}").replace("ê", r"\hat{e}").replace("Φ̂", r"\hat{Φ}")
    t = t.replace("″", "''").replace("′", "'")
    t = t.replace("Σ_", r"\sum_").replace("Σ ", r"\sum ")
    t = re.sub(r"(?<![A-Za-z\\])(exp|log|ln|min|max|Var|Cov|cos)(?![A-Za-z])", lambda m: FUNCS[m.group(1)], t)
    # subscripts: X_word or X_{...}
    def subrep(m):
        body = m.group(1)
        return "_{" + sub_script(body) + "}"
    t = re.sub(r"_\{([^}]*)\}", lambda m: "_{" + m.group(1) + "}", t)
    t = re.sub(r"_([A-Za-z0-9]+|[Α-ω])", subrep, t)
    t = re.sub(r"\^([A-Za-z]{2,})", lambda m: "^{\\mathrm{" + m.group(1) + "}}", t)
    t = re.sub(r"\^([A-Za-z0-9Α-ω])", r"^{\1}", t)
    t = t.replace("\x02", r"\{").replace("\x03", r"\}").replace("\x04", "{").replace("\x05", "}")
    t = t.replace("%", r"\%").replace("1[", r"\mathbb{1}[")
    return t

WORD_MATHY = re.compile(r"[" + re.escape(MATHCHARS) + r"]|_|\^")
OPWORDS = ("=", "+", "<", ">", "−", "×", "/", "∝", "≈", "≤", "≥", "→", "∈", "-")
VARS = {"r", "K", "x", "D", "Z", "V(t)", "H(A)", "P(x)", "r(x)", "K+", "U", "x′", "x'", "s", "L", "h", "N", "W", "c", "k", "i", "j", "T"}
ALWAYS = {"r", "K", "x", "D", "V(t)", "H(A)", "P(x)", "r(x)", "K+", "U", "x′"}

def is_file_like(w):
    return bool(re.search(r"\.(json|py|ipynb|md|csv|txt|png|pdf)\b", w))

def classify(tk):
    """Return (kind, core, pre, post) for a whitespace token."""
    core = tk; pre = post = ""
    while core and core[0] in "(“‘\"[" and not (core[0] == "(" and core.count("(") <= core.count(")") and not core.endswith(")")):
        pre += core[0]; core = core[1:]
    while core and (core[-1] in ",.;:”’\"" or (core[-1] in ")]" and core.count(core[-1]) > core.count("(" if core[-1] == ")" else "["))):
        post = core[-1] + post; core = core[:-1]
    if not core: return ("text", core, pre, post)
    if is_file_like(core) or core.startswith("\\") or "\x00" in core: return ("text", core, pre, post)
    if core in OPWORDS: return ("op", core, pre, post)
    if re.fullmatch(r"[−+±]?\d+(?:[.,]\d+)?", core): return ("num", core, pre, post)
    if WORD_MATHY.search(core): return ("math", core, pre, post)
    if core in VARS or re.fullmatch(r"\d+[A-Za-z]|[A-Za-z]\(x\)|[A-Z]\([A-Za-z]\)|[A-Za-z][′'*]", core): return ("var", core, pre, post)
    if re.fullmatch(r"\d+(?:[.,]\d+)?", core): return ("num", core, pre, post)
    return ("text", core, pre, post)

PROSE_OK = {"exp", "log", "min", "max", "Var", "Cov", "cos", "ln", "pred", "obs", "blind"}
def merge_parens(toks):
    out = []; i = 0
    while i < len(toks):
        t = toks[i]
        bal = lambda x: (x.count("(") - x.count(")")) + (x.count("[") - x.count("]")) + (x.count("{") - x.count("}"))
        if t and not t.isspace() and bal(t) > 0:
            j = i; acc = t
            while j + 2 < len(toks) and bal(acc) > 0 and j - i < 12:
                acc += toks[j + 1] + toks[j + 2]; j += 2
            words = re.findall(r"[A-Za-z]{3,}", acc)
            if bal(acc) <= 0 and WORD_MATHY.search(acc) and all(w in PROSE_OK for w in words):
                out.append(acc); i = j + 1; continue
        out.append(t); i += 1
    return out

def mathify(text):
    toks = merge_parens(re.split(r"(\s+)", text))
    items = []  # (orig, kind, core, pre, post)
    for tk in toks:
        if tk == "": continue
        if tk.isspace(): items.append((tk, "space", tk, "", "")); continue
        k, c, p, q = classify(tk); items.append((tk, k, c, p, q))
    out = []; i = 0; n = len(items)
    def nxt(j):
        j += 1
        while j < n and items[j][1] == "space": j += 1
        return j
    while i < n:
        orig, k, c, p, q = items[i]
        start_ok = k == "math" or (k in ("var",) and c in ALWAYS) or (k == "var" and nxt(i) < n and items[nxt(i)][1] == "op" and not items[i][4])
        if not start_ok or k == "space":
            out.append(orig); i += 1; continue
        # build a run from i
        run = [i]; j = i
        while True:
            if items[run[-1]][4]: break  # punctuation after the token ends the run
            j2 = nxt(run[-1])
            if j2 >= n: break
            k2 = items[j2][1]
            if k2 == "op":
                j3 = nxt(j2)
                if j3 < n and items[j3][1] in ("math", "var", "num") and not items[j2][3] and not items[j2][4]:
                    run += [j2, j3]; continue
                break
            if k2 == "math" and not items[j2][3]:
                run.append(j2); continue
            break
        first, last = run[0], run[-1]
        pre = items[first][3]; post = items[last][4]
        pieces = []
        for idx in range(first, last + 1):
            o, kk, cc, pp, qq = items[idx]
            if kk == "space": pieces.append(" "); continue
            seg = cc
            if idx != first and pp: seg = pp + seg
            if idx != last and qq: seg = seg + qq
            pieces.append(seg)
        core = "".join(pieces).strip()
        out.append(pre + "$" + to_math(core) + "$" + post)
        i = last + 1
    return "".join(out)

# ---------------------------------------------------------------- inline text
def esc_text(s):
    return (s.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")
             .replace("$", r"\$").replace("~", r"\textasciitilde{}").replace("_", r"\_").replace("^", r"\^{}"))

PH = {}
def protect(s):
    k = f"\x00{len(PH)}\x00"; PH[k] = s; return k

def inline(s, math=True):
    s = s.replace("\\_", "_").replace("\\[", "[").replace("\\]", "]").replace("\\*", "\x01").replace("\\~", "~")
    s = s.replace("&#91;", "[")
    if math: s = re.sub(r"(?<=[A-Za-z]) & (?=[A-Z])", " and ", s)
    # urls and dois
    s = re.sub(r"<https?://doi\.org/([^>]+)>", lambda m: protect("doi:" + esc_text(m.group(1))), s)
    s = re.sub(r"<(https?://[^>]+)>", lambda m: protect(r"\url{" + m.group(1) + "}"), s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", lambda m: m.group(1), s)
    # bare file-like tokens and urls stay text
    s = re.sub(r"\b[\w.-]+\.(?:json|py|ipynb|md|csv)\b", lambda m: protect(r"\textit{" + esc_text(m.group(0)) + "}"), s)
    s = re.sub(r"\b(?:huggingface\.co|traktat\.iverfinne\.no|github\.com)[\w/.-]*", lambda m: protect(esc_text(m.group(0))), s)
    # smart quotes
    s = re.sub(r'(^|(?<=[\s(\[]))"', "“", s); s = s.replace('"', "”")
    s = re.sub(r"(?<=\w)'(?=\w)", "’", s); s = re.sub(r"'(?=\w)", "‘", s); s = s.replace("'", "’")
    # emphasis -> placeholders so math detection sees words
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*\n]+\*)", s)
    res = []
    for p in parts:
        if p.startswith("**") and p.endswith("**") and len(p) > 4:
            res.append(r"\textbf{" + fmt_plain(p[2:-2], math) + "}")
        elif p.startswith("*") and p.endswith("*") and len(p) > 2:
            res.append(r"\textit{" + fmt_plain(p[1:-1], math) + "}")
        else:
            res.append(fmt_plain(p, math))
    out = "".join(res).replace("\x01", "*")
    for k, v in PH.items(): out = out.replace(k, v)
    return out

def fmt_plain(p, math):
    # ranges: digit-hyphen-digit -> en dash (DOIs are protected already)
    p = re.sub(r"(?<=\d)-(?=\d)", "–", p)
    if not math:
        return esc_text(p)
    # split protected keys out
    segs = re.split(r"(\x00\d+\x00)", p)
    out = []
    for sg in segs:
        if re.fullmatch(r"\x00\d+\x00", sg): out.append(sg); continue
        m = mathify(sg)
        # escape the text outside $...$
        pieces = re.split(r"(\$[^$]*\$)", m)
        out.append("".join(pc if pc.startswith("$") and pc.endswith("$") and len(pc) > 1 else esc_text(pc) for pc in pieces))
    return "".join(out)

def apa_to_pilot(t):
    m = re.match(r"^(.*?) \((\d{4}[a-z]?)\)\. (.*)$", t)
    if not m: return t
    authors, year, rest = m.groups()
    a = authors.replace(", & ", ", ").replace(" & ", ", ")
    toks = [x.strip() for x in a.split(", ")]
    if "et al." not in a and len(toks) % 2 == 0 and all(re.fullmatch(r"(?:[A-Z]\.(?:[ -]?[A-Z]\.)*)", toks[k]) for k in range(1, len(toks), 2)):
        names = [toks[k] + ", " + toks[k + 1] for k in range(0, len(toks), 2)]
        if len(names) > 3: authors = ", ".join(names[:3]) + " et al."
        elif len(names) > 1: authors = ", ".join(names[:-1]) + " and " + names[-1]
        else: authors = names[0]
    else:
        authors = a.replace(", et al.", " et al.")
    rest = re.sub(r"\*([^*]+)\*, (\d+)\(([^)]+)\), ([\w–-]+)\.", r"*\1* \2 (\3): \4.", rest)
    rest = re.sub(r"\*([^*]+)\*, (\d+), ([\w–-]+)\.", r"*\1* \2: \3.", rest)
    rest = re.sub(r"<https?://(?!doi\.org)([^>]+)>", lambda mm: mm.group(1).rstrip("/"), rest)
    return f"{authors} {year}. {rest}"

# ---------------------------------------------------------------- blocks
lines = md.splitlines()
blocks, i = [], 0
while i < len(lines):
    l = lines[i]
    if l.startswith("```"):
        j = i + 1; buf = []
        while not lines[j].startswith("```"): buf.append(lines[j]); j += 1
        blocks.append(("eq", "\n".join(buf))); i = j + 1; continue
    if l.startswith("|"):
        buf = []
        while i < len(lines) and lines[i].startswith("|"): buf.append(lines[i]); i += 1
        blocks.append(("table", buf)); continue
    if not l.strip():
        i += 1; continue
    if LISTRE.match(l):
        ordered = l[0].isdigit(); items = []
        while i < len(lines) and LISTRE.match(lines[i]):
            items.append(LISTRE.sub("", lines[i])); i += 1
        blocks.append(("list", (ordered, items))); continue
    buf = [l]; i += 1
    while i < len(lines) and lines[i].strip() and not lines[i].startswith(("```", "|", "#")) and not LISTRE.match(lines[i]):
        buf.append(lines[i]); i += 1
    blocks.append(("para", " ".join(buf)))

out = []
pending_table_caption = None
secno = None
SECS = []
fig_alt = None
in_refs = False
for kind, b in blocks:
    if kind == "para":
        t = b.strip()
        if t.startswith("# "): continue
        if re.match(r"^[A-Z][a-z]{2} \d+, \d{4} ·", t): continue
        if t.startswith("Manuscript draft"): continue
        if t.startswith("**Abstract.**") or t.startswith("**Keywords"): continue
        m = re.match(r"^## (\d+)\. (.*)$", t)
        if m:
            secno = m.group(1); SECS.append((secno, m.group(2)))
            if secno == "10": out.append("\\EndMatter")
            out.append(f"\\Sec{{{secno}}}{{{inline(m.group(2), False)}}}{{sec:{secno}}}"); continue
        if t == "## References":
            SECS.append(("", "References")); out.append("\\Sec{}{References}{sec:refs}"); in_refs = True; continue
        m = re.match(r"^## Appendix ([A-Z])\. (.*)$", t)
        if m:
            in_refs = False; SECS.append((m.group(1), m.group(2)))
            out.append(f"\\Sec{{Appendix {m.group(1)}}}{{{m.group(2)}}}{{sec:{m.group(1)}}}"); continue
        m = re.match(r"^### ([0-9A-Z]+\.\d+) (.*)$", t)
        if m:
            out.append(f"\\Sub{{{m.group(1)}\\enspace {inline(m.group(2))}}}"); continue
        m = re.match(r"^&#91;image: (.*)\\\]$", t)
        if m:
            fig_alt = m.group(1); continue
        m = re.match(r"^\*\*Figure (\d+)\.\*\* (.*)$", t)
        if m:
            n = int(m.group(1))
            out.append("\\figur{figs/" + FIGFILES[n] + ".pdf}{\\label{fig:" + str(n) + "}" + inline(m.group(2)) + "}{tp}")
            continue
        m = re.match(r"^\*\*Table (\d+)\.\*\* (.*)$", t)
        if m:
            pending_table_caption = (int(m.group(1)), m.group(2)); continue
        if in_refs:
            out.append("\\Bib " + inline(apa_to_pilot(t), False)); continue
        m = re.match(r"^\*\*([^*]+)\*\*\s+(.*)$", t)
        if m:
            out.append("\\Runin{" + inline(m.group(1)) + "} " + inline(m.group(2))); continue
        out.append(inline(t))
    elif kind == "list":
        ordered, items = b
        env = "numlist" if ordered else "bulllist"
        its = []
        for it in items:
            m = re.match(r"^\*\*([^*]+)\*\*\s*(.*)$", it)
            its.append("\\item " + ("\\textit{" + inline(m.group(1)) + "} " + inline(m.group(2)) if m else inline(it)))
        out.append("\\begin{" + env + "}\n" + "\n".join(its) + "\n\\end{" + env + "}")
    elif kind == "eq":
        body = b.strip()
        parts = [p.strip() for p in re.split(r"\\qquad", body)]
        if len(parts) > 1:
            out.append("\\begin{gather*}\n" + " \\\\\n".join(parts) + "\n\\end{gather*}")
        else:
            out.append("\\[\n" + body + "\n\\]")
    elif kind == "table":
        rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in b]
        head, body_rows = rows[0], [r for r in rows[2:]]
        n, cap = pending_table_caption
        if n in TABSPEC:
            ws = TABSPEC[n]; hdr = [r"\textit{" + inline(h) + "}" for h in head]
            rws = [" & ".join(inline(c) for c in r) + r" \\\hline" for r in body_rows]
        else:  # the five-theory table, turned so that each test heads a group of rows
            ws = (112, 282); hdr = [r"\textit{Theory}", r"\textit{Prediction}"]; rws = []
            for r in body_rows:
                rws.append(r"\multicolumn{2}{@{}l@{}}{\textit{" + inline(r[0]) + r"}} \\*\noalign{\hrule height\arrayrulewidth}")
                rws += [inline(lab) + " & " + inline(c) + r" \\\hline" for lab, c in zip(T2LABELS, r[1:])]
        spec = "@{}" + "".join(f"P{{{w}bp}}" for w in ws) + "@{}"
        hrow = " & ".join(hdr) + r" \\\hline"
        out.append("\\trengplass{9\\baselineskip}\n\\begin{longtable}{" + spec + "}\n\\TabCap{" + str(len(ws)) + "}{" + str(n) + "}{" + inline(cap) + "}\n"
                   + hrow + "\n\\endfirsthead\n" + hrow + "\n\\endhead\n" + "\n".join(rws) + "\n\\end{longtable}")
        pending_table_caption = None

body = "\n\n".join(out)
# Displays too wide for the 400 bp measure at 18 pt are broken at relations; the mathematics is unchanged.
EQFIX = {
    r"\min\{1,\ \exp(-\beta[\Phi_A(x') - \Phi_A(x)])\}": r"\min\bigl\{1,\ e^{-\beta[\Phi_A(x') - \Phi_A(x)]}\bigr\}",
    r"\pi(x)\,T(x,x') = Z^{-1}\,\mu(x)\,q(x,x')\,\min\{e^{-\beta\Phi(x)},\ e^{-\beta\Phi(x')}\} = \pi(x')\,T(x',x),":
        r"\begin{aligned}\pi(x)\,T(x,x') &= Z^{-1}\,\mu(x)\,q(x,x')\\ &\qquad\times\min\{e^{-\beta\Phi(x)},\ e^{-\beta\Phi(x')}\}\\ &= \pi(x')\,T(x',x),\end{aligned}",
    r"\frac{\partial\,\mathbb{E}_\theta[e_j]}{\partial\,\theta_k} = \sum_x e_j(x)\,P_\theta(x)\,\big(\mathbb{E}_\theta[\hat{e}_k] - \hat{e}_k(x)\big) = -\,\mathrm{Cov}_\theta(e_j,\ \hat{e}_k),":
        r"\begin{aligned}\frac{\partial\,\mathbb{E}_\theta[e_j]}{\partial\,\theta_k} &= \sum_x e_j(x)\,P_\theta(x)\,\big(\mathbb{E}_\theta[\hat{e}_k] - \hat{e}_k(x)\big)\\ &= -\,\mathrm{Cov}_\theta(e_j,\ \hat{e}_k),\end{aligned}",
    r"\log \mathbb{E}[n(x)] = \log N + \log \mu_{SG}(x) - \beta\big(\hat{a}_c\,c(x) + \hat{a}_L\,L(x)\big) + \alpha_{s(x)} - \gamma\,K(x) - \log Z,":
        r"\begin{aligned}\log \mathbb{E}[n(x)] = {}&\log N + \log \mu_{SG}(x)\\ &- \beta\big(\hat{a}_c\,c(x) + \hat{a}_L\,L(x)\big)\\ &+ \alpha_{s(x)} - \gamma\,K(x) - \log Z,\end{aligned}",
    r"exactly h* = $2L + 5$": r"exactly $h^{*} = 2L + 5$",
    r"cup with arm length L needs": r"cup with arm length $L$ needs",
    r"with probability p, proposes": r"with probability $p$, proposes",
    r"(p = ½)": r"($p = \tfrac12$)",
    r"(p = 0.1)": r"($p = 0.1$)",
    r"with probability p, remake": r"with probability $p$, remake",
    r"at p = ½": r"at $p = \tfrac12$",
    r"at p = 0.1": r"at $p = 0.1$",
}
# Full-page data plates, set as floats next to the sections they belong to.
PLATES = [
    (r"\Sub{5.1\enspace Set-up}", r"\Plate{plate_tiles}{1}{The possible and the made. All 4,096 tiles of the tile world, grouped by description length $K$ and ordered by how often the stamp tool makes them at full care. Black: the 70 tiles that make half the corpus; outlined: the rest. Left: tiles in each group and the group's share of the corpus.}"),
    (r"\Sub{5.4\enspace A light cone turns a trap into a detour}", r"\Plate[.78]{plate_cone}{2}{The foresight a form demands. (a) The smallest light cone with which each starting form reaches the goal (star) without an exploratory step; dots, 1. (b--e) Sixty runs each from the ring inside the cup.}"),
    (r"\Sub{5.5\enspace Styles form only where the landscape leaves freedom, and follow their agents}", r"\Plate[.78]{plate_ring}{3}{The ring is a band. Rows are generations of 24 makers, their bands side by side; squares, habits (filled, checker; open, stripes); dotted, habits swapped. (a) Copying where the landscape leaves freedom. (b) One band far cheaper. (c) No copying.}"),
    (r"\Sub{5.6\enspace Withdrawing care separates evaluation from habit}", r"\Plate[.82]{plate_isotype}{4}{Who pays for form, counted. Each glyph is 0.1 cell of description length saved against a band drawn uniformly at random (mean $K$ 10.59), payers added in the ledger's order. Right, twelve bands from each corpus.}"),
    (r"\Sub{5.8\enspace The ledger finds planted ingression where naive tests cannot}", r"\Plate{plate_ingression}{5}{What ingression would look like. Corpora of each tool with a planted tilt $\exp(-\gamma K)$; right, the share of 200 corpora of 2,000 forms per tool that the two-tool rule flags. A gap is the empty band.}"),
    (r"\Sub{5.9\enspace The occupied set grows by adjacency}", r"\Plate[.78]{plate_adjacent}{6}{The occupied set grows by adjacency. (a, b) Every band, by number of inked cells: filled, made; dot, not yet made; 9 to 12 cells forbidden until step 400. (c, d) Medians of 20 runs; filled, one step at a time; open, the null.}"),
    (r"\Sub{5.10\enspace A tool swap can be seen only where the agents leave freedom}", r"\Plate[.84]{plate_atlas}{7}{An atlas of corpora. Nine bands drawn from each exact distribution, by selection strength and care for symmetry, with mean $K$. Below, the gap in mean $K$ between the tools over a fine grid.}"),
    (r"\Sub{6.1\enspace A completed pilot: the ship in Nordic rock art}", r"\Plate[.84]{plate_petro}{8}{The occupied set in real material. Outlines of the Petroglyf database placed by silhouette similarity; each occupied cell shows the outline nearest its centre, hatched where the recorders' marks are the majority. (b, c) Without the marks.}"),
    (r"\Sub{6.2\enspace A registered calibration on chairs}", r"\Plate{plate_chairs}{9}{357 chairs, 1550 to 2025, drawn at one scale and laid over each other. The seats gather at 46 cm; the backs spread from 58 to 144 cm. The body holds the seat and leaves the back free.}"),
    (r"\Sub{7.4\enspace A dry run}", r"\Plate{plate_dryrun}{10}{The decisive test rehearsed: four true states, 200 simulated studies each. Middle, $\gamma$ in 25 studies with 90\,\% intervals and the bounds $\pm 0.05$; right, the share of studies in each outcome under the amended rule.}"),
    (r"\Sub{7.5\enspace The swap in time}", r"\Plate[.84]{plate_tradition}{12}{Tradition booked. (a) After the swap, bands made with the old tool (hatched) drain out of a workshop with strong tradition. (b) Their share, measured from tool marks. (c, d) The residual against the new tool's ledger (open) and with tradition booked (filled).}"),
    (r"\Sub{7.5\enspace The swap in time}", r"\Plate[.84]{plate_workshop}{11}{The swap in time. A workshop changes from the stamp to the stitch tool at generation 120. Old bands linger, and judged against the new tool's ledger they read as ingression until they are gone.}"),
    (r"\Sub{7.6\enspace Where the test works}", r"\Plate[.84]{plate_robust}{13}{Where the decisive test works: the amended rule in worlds whose true weights differ from the tile world's. It never claims ingression falsely; where it fails, it declines to decide.}"),
    (r"\Sub{7.7\enspace Chains, not forms, are the units}", r"\Plate[.84]{plate_chains}{14}{Chains, not forms, are the units. (a) Eight makers' bands over time, independent and in chains. (b) Design effect against forms per chain. (c) The registered rule with forms or chains as units, and with the corpus enlarged by the design effect.}"),
]
for anc, pl in PLATES:
    assert anc in body, anc
    body = body.replace(anc, anc + "\n\n" + pl, 1)
for a, b_ in EQFIX.items():
    assert a in body, a[:60]
    body = body.replace(a, b_)
(ROOT / "body.tex").write_text(body)
json.dump(SECS, open(ROOT / "secs.json", "w"))
spans = sorted(set(re.findall(r"\$[^$]+\$", body)))
noeq = re.sub(r"\\\[.*?\\\]|\\begin\{gather\*\}.*?\\end\{gather\*\}|\$[^$]*\$", "", body, flags=re.S)
bad = [noeq[max(0, m.start() - 30): m.end() + 20].replace("\n", " ") for m in re.finditer("[" + GREEK + "]", noeq)]
print("Greek outside math:", len(bad)); [print("   ", b) for b in bad[:25]]
(ROOT / "mathspans.txt").write_text("\n".join(spans))
print(len(body), "chars;", len(spans), "math spans;", len(SECS), "sections")
