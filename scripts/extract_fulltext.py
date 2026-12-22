"""Turn each paper PDF into clean Markdown full text: content/publication/<slug>/<slug>.txt

The site shows that text on the paper's page, serves it as a plain-text file, and includes
it in /llms-full.txt, so search engines and AI tools can read papers without parsing PDFs.

Usage:  pip install pymupdf
        python3 scripts/extract_fulltext.py            # every paper
        python3 scripts/extract_fulltext.py <slug>...  # just these

Body text and footnotes are separated by font size. A paper added later works with no
settings; add an entry to CONFIG only if the output needs help. Read the output before
publishing it.
"""
import collections, glob, os, re, sys
import pymupdf

OUT = "content/publication"
# Papers whose posted PDF is not a final version. Replace the PDF, then take the paper off this list.
SKIP = {
    "all-models-are-wrong-but-are-risk-assessments-useful",  # publisher's uncorrected proof
    "how-algorithms-expose-the-law",                         # two drafts in one file (pp. 1-53, 53-105)
}
# skip: page indexes to drop (covers, contents). note: largest footnote font size.
# fix: literal replacements in the finished text.  ocr: scanned, so sizes are unreliable;
# split notes from body where the line spacing drops below this many points.
CONFIG = {
    "principles-of-pretrial-release": {"skip": [0]},
    "bail-reform-guide-for-policymakers": {"skip": [0, 1, 2]},
    "court-culture-and-criminal-law-reform": {"ocr": 10.8, "fix": {"Part HI": "Part III"}},
    "technical-flaws-of-pretrial-risk-assessments": {"fix": {
        "T E CHNICAL FLAWS OF PRETRIAL RISK A S S ESSMENTS R AISE GRAVE CONCERNS": "TECHNICAL FLAWS OF PRETRIAL RISK ASSESSMENTS RAISE GRAVE CONCERNS"}},
}
FLAG_SUPER, FLAG_BOLD = 1, 16
LIG = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "\u00a0": " ", "\u00ad": "", "\u2002": " ", "\u2003": " "}
WORDS = set()   # optional system word list; helps tell "state-by-state" from "commu-nity"
if os.path.exists("/usr/share/dict/words"):
    WORDS = {w.strip() for w in open("/usr/share/dict/words", encoding="utf-8")}
    WORDS -= {w for w in WORDS if len(w) < 3 and w not in {"by", "in", "of", "on", "to", "up", "no", "so"}}
END = re.compile(r'[.?!:;]["”’)\]]*(\[\^\w+\])*$')


def clean(t):
    for a, b in LIG.items():
        t = t.replace(a, b)
    return re.sub(r"[\x00-\x08\x0b-\x1f\ufffd]", "", t)


def read_lines(page, body):
    """Lines as dicts in reading order, with same-baseline fragments merged."""
    out = []
    for b in page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][0]) < 0.99:  # rotated text: margin stamps, chart axes, watermarks
                continue
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            main = max(s["size"] for s in spans)
            txt = ""
            for s in l["spans"]:
                t = clean(s["text"])
                raised = s["flags"] & FLAG_SUPER or (s["size"] < main * 0.75 and s["bbox"][3] < l["bbox"][3] - main * 0.15)
                if raised and re.fullmatch(r"\s*\d{1,3}\s*", t):
                    t = f"\x01{t.strip()}\x02" + (" " if t.endswith(" ") else "")
                txt += t
            weight = collections.Counter()
            for s in spans:
                weight[round(s["size"], 1)] += len(s["text"])
            bold = all(s["flags"] & FLAG_BOLD or re.search(r"Bold|Medi|Black|Semi", s["font"]) for s in spans)
            x0, y0, x1, y1 = l["bbox"]
            x0 = spans[0]["bbox"][0]
            cur = dict(t=txt, x0=x0, y0=y0, x1=x1, y1=y1, size=weight.most_common(1)[0][0], max=main, bold=bold, b=b["number"])
            p = out[-1] if out else None
            if p and abs(p["y1"] - y1) < 5 and -2 < x0 - p["x1"] < 40:
                p["t"] = p["t"].rstrip() + " " + cur["t"].lstrip()
                p["x1"], p["bold"] = x1, p["bold"] and bold
                if len(cur["t"]) > len(p["t"]) / 2:
                    p["size"] = max(p["size"], cur["size"])
                continue
            out.append(cur)
    return out


def join(a, b, vocab):
    """Join two lines, undoing end-of-line hyphenation when the whole word is known."""
    a, b = a.rstrip(), b.lstrip()
    m, n = re.search(r"([A-Za-z]+)-$", a), re.match(r"([a-z]+)", b)
    if m and n and not re.search(r"(https?://|www\.)\S*$", a):
        whole, hyph = (m[1] + n[1]).lower(), f"{m[1]}-{n[1]}".lower()
        compound = {m[1].lower(), n[1]} <= WORDS and whole not in WORDS
        if vocab[whole] or not (vocab[hyph] or compound):
            return a[:-1] + b
        return a + b
    if re.search(r"(https?://|www\.)\S*[/\-=_?&.%]$", a) or a.endswith(("—", "-")):
        return a + b
    return a + " " + b


def unsuper(t):
    out, dbl, sgl = "", 0, 0
    for k, c in enumerate(t):
        after = bool(out) and out[-1] in ".,;:)”’" and (k + 1 == len(t) or t[k + 1] in " \"*'’”")
        if c in "“‘":
            dbl, sgl = dbl + (c == "“"), sgl + (c == "‘")
        if c == "”":
            if not dbl and after: continue
            dbl = max(0, dbl - 1)
        elif c == "’" and after:
            if not sgl: continue
            sgl -= 1
        elif c in "*®°»'\"^" and after:
            continue
        out += c
    return out


def extract(path, cfg):
    doc = pymupdf.open(path)
    pages = [i for i in range(len(doc)) if i not in cfg.get("skip", [])]
    sizes = collections.Counter()
    data = {}
    for i in pages:
        data[i] = read_lines(doc[i], None)
        for l in data[i]:
            sizes[round(l["size"])] += len(l["t"])
    body = sizes.most_common(1)[0][0]
    note_max = cfg.get("note", body - 0.75)
    words = " ".join(l["t"].rstrip() + ("" if l["t"].rstrip().endswith("-") else " ") + "\n" for i in pages for l in data[i])
    vocab = collections.Counter(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*(?=[^\w-])", words))

    # running heads and folios: text recurring at page tops/bottoms, or bare numbers there
    norm = lambda t: re.sub(r"[\d\W]+", "", t).lower()
    edge = collections.Counter()
    H = {i: doc[i].rect.height for i in pages}
    at_edge = lambda l, i: l["y0"] < H[i] * 0.145 or l["y1"] > H[i] * 0.87
    for i in pages:
        for k in {norm(l["t"]) for l in data[i] if at_edge(l, i)}:
            edge[k] += 1

    paras, notes = [], []      # paras: [kind, text]
    prev, refs = None, False
    heading_pat = re.compile(r"^(?:[IVX]+\.|[A-Z]\.|\d+(?:\.\d+)*\.?)\s+\S")
    for i in pages:
        ls = [l for l in data[i] if not (at_edge(l, i) and (
            (edge[norm(l["t"])] >= min(3, len(pages)) and len(norm(l["t"])) > 6) or re.fullmatch(r"[\W\d\x01\x02]*(?:\[?Vol\. ?\d+[:\d\W]*)?", l["t"])))]
        ls = [l for l in ls if re.search(r"[A-Za-z0-9]", l["t"]) and not re.match(r"^\S+\.indd", l["t"])]
        split_y = None
        if cfg.get("ocr"):     # notes sit below a rule: find where line pitch tightens for good
            ys = sorted(ls, key=lambda l: l["y0"])
            pitch = [b["y0"] - a["y0"] for a, b in zip(ys, ys[1:])]
            for k, l in enumerate(ys):
                rest = sorted(p for p in pitch[k:] if p > 4)
                if rest and rest[len(rest) // 2] < cfg["ocr"] and max(rest) < cfg["ocr"] + 5 and l["y0"] > H[i] * 0.2:
                    split_y = l["y0"]; break
        # Notes sit at the foot of a column: small type with body type below it is a heading,
        # table, caption or block quote, and stays in the text.
        full = [l for l in ls if l["size"] > note_max and len(l["t"].strip()) > 25]
        for l in ls:
            l["mid"] = any(q["y0"] > l["y1"] and q["x0"] < l["x1"] and q["x1"] > l["x0"] for q in full)
        ls = [l for l in ls if not re.search(r"\.{8,}", l["t"])]      # contents-page dot leaders
        for l in ls:
            t = l["t"].strip()
            if re.fullmatch(r"(?:\d+\.?\s+)?(?:references|bibliography)", t, re.I):
                refs = True
            is_note = (l["y0"] >= split_y - 1) if split_y else (l["size"] <= note_max and not l["mid"] and not refs and not cfg.get("ocr"))
            if is_note:
                notes.append((i, l)); continue
            head = len(t) < 130 and not is_note and (
                (l["max"] >= body + 1.4 and not cfg.get("ocr")) or (l["bold"] and not cfg.get("ocr") and not t.endswith((",", ";"))) or
                (t.upper() == t and heading_pat.match(t) and re.search("[A-Z]{3}", t) is not None) or
                re.fullmatch(r"(?:INTRODUCTION|CONCLUSION|ABSTRACT|REFERENCES)", t) is not None)
            if not prev:
                new = True
            elif head != prev["head"]:
                new = True
            elif head:
                new = heading_pat.match(t) is not None or l["b"] != prev["b"] or i != prev["page"]
            else:
                same_col = i == prev["page"] and l["y0"] > prev["y0"]
                left = min(q["x0"] for q in ls if abs(q["x0"] - l["x0"]) < 40)
                indent = l["x0"] - left > 5
                if same_col:
                    gap = l["y0"] - prev["y1"] > (prev["y1"] - prev["y0"]) * 0.45
                    if refs:     # hanging indents: a flush-left line starts an entry
                        new = gap or (not indent) and (END.search(prev["t"].strip()) is not None)
                    else:
                        new = gap or (indent and l["x0"] - prev["x0"] > 5) or (indent and l["b"] != prev["b"])
                    if new and not refs and re.match(r"[a-z]", t) and not END.search(prev["t"].strip()):
                        new = False
                else:
                    new = (indent and not refs and l["x0"] - left < 30 and not re.match("[a-z]", t)) or (refs and not indent and END.search(prev["t"].strip()) is not None)
            if new:
                paras.append(["h" if head else "p", t])
            else:
                paras[-1][1] = join(paras[-1][1], t, vocab)
            prev = dict(l, head=head, page=i)

    # footnotes: numbered in sequence, continuing across pages
    out, extra, n = [], [], 0
    last_page = None
    for i, l in notes:
        t = l["t"].strip()
        m = re.match(r"^\x01?(\d{1,3})\x02?\.?\s*(.*)$", t, re.S)
        if m and n < int(m[1]) <= n + (3 if cfg.get("ocr") else 2) and (m[2] or "\x01" in t or t.isdigit()) and not (n == 0 and m[1] != "1"):
            n = int(m[1]); out.append([n, m[2]])
        elif re.match(r"^[*†‡∗]|^\x01?\d\x02", t) and (not out or n == 0):
            extra.append(t)
        elif out:
            out[-1][1] = join(out[-1][1], t, vocab)
        elif extra:
            extra[-1] = join(extra[-1], t, vocab)
        else:
            extra.append(t)
    have = {k for k, _ in out}
    used = set()

    def mark(m):
        k = int(m[1])
        if k in have and k not in used:
            used.add(k); return f"[^{k}]"
        return m[1] if k not in have else f" (note {k})"

    if cfg.get("ocr"):         # superscript note numbers scan as stray quotes and symbols
        for q in paras:
            q[1] = unsuper(q[1])
    esc = lambda t: re.sub(r"([*_<`])", r"\\\1", t)
    fin = lambda t: re.sub(r"[ \t]+", " ", re.sub(r" +(\[\^)", r"\1", t)).strip()
    md = []
    for k, t in paras:
        t = re.sub("\x01(\\d+)\x02", mark, esc(t))
        t = re.sub(r"(?<=[^\s(\[“])(\[\^\d+\])(?=[A-Za-z“(])", r"\1 ", t)
        t = fin(t)
        if k == "h":
            md.append("### " + t)
        else:
            md.append(re.sub(r"^(\d+)([.)]) ", r"\1\\\2 ", re.sub(r"^([#+\-]) ", r"\\\1 ", t)))
    strip = lambda t: fin(re.sub("[\x01\x02]", "", esc(t)))
    if extra:
        md.append("### Author notes, tables, and figure text"); md += [strip(t) for t in extra]
    if out:
        if len(used) >= 0.6 * len(out):
            loose = [(k, t) for k, t in out if k not in used]
            md += [f"[^{k}]: {strip(t)}" for k, t in out if k in used]
            if loose:
                md.insert(len(md) - len(used), "### Additional notes")
                for j, (k, t) in enumerate(loose):
                    md.insert(len(md) - len(used), f"Note {k}: {strip(t)}")
        else:
            md.append("### Notes"); md += [f"Note {k}: {strip(t)}" for k, t in out]
    text = "\n\n".join(md) + "\n"
    for a, b in cfg.get("fix", {}).items():
        text = text.replace(a, b)
    return text, len(out), n, len(used)


if __name__ == "__main__":
    want = sys.argv[1:]
    for f in sorted(glob.glob(f"{OUT}/*/*.pdf")):
        slug = os.path.basename(f)[:-4]
        if slug in SKIP or (want and slug not in want) or os.path.basename(os.path.dirname(f)) != slug:
            continue
        text, count, last, linked = extract(f, CONFIG.get(slug, {}))
        open(f"{OUT}/{slug}/{slug}.txt", "w").write(text)
        print(f"{slug}: {len(text.split())} words; notes found {count}, last number {last}, linked to text {linked}")
