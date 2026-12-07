"""Assemble a FAFL guide: chapters + generated figures -> HTML -> PDF.

Usage: python3 src/build.py [cie1|cie2]     (default cie1; two passes so the TOC gets page numbers)
"""
import html as _html
import json
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent

sys.path.insert(0, str(SRC))
import figs  # noqa: E402

BOOKS = {
    "cie1": dict(
        chapters="chapters",
        out="FAFL_CIE1_Survival_Guide.pdf",
        title="FAFL CIE-1 Survival Guide — Units 1 & 2",
        header="FAFL · CIE-1 Survival Guide",
        footer="CS53 · Units 1 & 2 · Finite Automata & Regular Expressions",
        front_strip="#6366f1",
        subject="Finite Automata & Formal Languages (CS53): DFA, NFA, ε-NFA, conversions, minimisation, "
                "regular expressions, state elimination, pumping lemma",
        keywords="FAFL, DFA, NFA, epsilon-NFA, subset construction, minimization, regular expression, "
                 "state elimination, pumping lemma, Kleene",
        parts={
            "I": dict(label="Part I", name="Foundations", acc="#0d9488", acc2="#0e7490", bg="#f0fdfa", bd="#99f6e4"),
            "II": dict(label="Part II", name="Finite Automata", acc="#4f46e5", acc2="#7c3aed", bg="#eef2ff", bd="#c7d2fe"),
            "III": dict(label="Part III", name="Conversions & Minimisation", acc="#7c3aed", acc2="#c026d3", bg="#f5f3ff",
                        bd="#ddd6fe"),
            "IV": dict(label="Part IV", name="Regular Expressions", acc="#ea580c", acc2="#db2777", bg="#fff7ed", bd="#fed7aa"),
            "V": dict(label="Part V", name="Pumping Lemma", acc="#e11d48", acc2="#9333ea", bg="#fff1f2", bd="#fecdd3"),
            "VI": dict(label="Part VI", name="Theorems & Exam Kit", acc="#0369a1", acc2="#0d9488", bg="#f0f9ff",
                       bd="#bae6fd"),
        },
    ),
    "cie2": dict(
        chapters="chapters_cie2",
        out="FAFL_CIE2_Survival_Guide.pdf",
        title="FAFL CIE-2 Survival Guide — Units 3, 4 & 5",
        header="FAFL · CIE-2 Survival Guide",
        footer="CS53 · Units 3, 4 & 5 · Grammars, PDA & Turing Machines",
        front_strip="#0e7490",
        subject="Finite Automata & Formal Languages (CS53): context-free grammars, ambiguity, pushdown automata, "
                "CFG to PDA, simplification, Chomsky normal form, pumping lemma for CFLs, Turing machines",
        keywords="FAFL, CFG, ambiguity, PDA, CNF, pumping lemma, CFL, Turing machine, multitrack, multitape",
        parts={
            "U3": dict(label="Unit 3", name="Context-Free Grammars & PDA", acc="#4f46e5", acc2="#7c3aed",
                       bg="#eef2ff", bd="#c7d2fe"),
            "U4": dict(label="Unit 4", name="Normal Forms & CFL Properties", acc="#ea580c", acc2="#db2777",
                       bg="#fff7ed", bd="#fed7aa"),
            "U5": dict(label="Unit 5", name="Turing Machines", acc="#0f766e", acc2="#0369a1", bg="#f0fdfa",
                       bd="#99f6e4"),
            "KIT": dict(label="Exam Kit", name="Revise & Practise", acc="#be185d", acc2="#7c3aed", bg="#fdf2f8",
                        bd="#fbcfe8"),
        },
    ),
}

BOOK = BOOKS["cie1"]
NAME = "cie1"


def paths():
    suffix = "" if NAME == "cie1" else f"_{NAME}"
    return (ROOT / f"book{suffix}.html", ROOT / BOOK["out"], ROOT / f"pages{suffix}.json")


def parse_meta(text):
    m = re.search(r"<!--meta(.*?)-->", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[: m.start()] + text[m.end():]
    return meta, text


PH = re.compile(r"\{\{\s*([a-zA-Z_][\w]*)((?:\s+[^}\s]+)*)\s*\}\}")


def expand(text):
    def rep(m):
        fn = getattr(figs, m.group(1), None)
        if fn is None:
            raise KeyError(f"Unknown placeholder {m.group(1)}")
        args = m.group(2).split()
        return fn(*args)
    return PH.sub(rep, text)


def number_h2(text, chno):
    k = 0

    def rep(m):
        nonlocal k
        k += 1
        return f'<h2{m.group(1)}><span class="sn">{chno}.{k}</span> '
    return re.sub(r"<h2([^>]*)>", rep, text)


def opener(meta, chno):
    part = BOOK["parts"][meta["part"]]
    stars = int(meta.get("stars", "1"))
    star_txt = "★" * stars + "☆" * (3 - stars)
    weight = {1: "Short answers", 2: "Likely question", 3: "Sure-shot question"}[stars]
    learn = [x.strip() for x in meta.get("learn", "").split(";;") if x.strip()]
    learn_html = "".join(f"<li>{x}</li>" for x in learn)
    sub = meta.get("subtitle", "")
    return f"""
<header class="opener">
  <div class="part">{part['label']} · {part['name']} · Chapter {chno:02d}</div>
  <div class="num">{chno:02d}</div>
  <h1>{meta['title']}<small>{sub}</small></h1>
  <div class="meta">
    <span class="chip star">{star_txt} &nbsp;{weight}</span>
    <span class="chip">⏱ {meta.get('time', '20 min')}</span>
    {''.join(f'<span class="chip">{t.strip()}</span>' for t in meta.get('chips', '').split('|') if t.strip())}
  </div>
</header>
<div class="learn"><div class="lh">🎯 After this chapter you can</div><ul>{learn_html}</ul></div>
"""


def page_css(pid, meta):
    part = BOOK["parts"][meta["part"]]
    short = _html.unescape(meta.get("short", meta["title"])).replace('"', '\\"')
    return f"""
@page {pid} {{
  @top-right {{ content: "{short}"; font: 800 7.6pt 'Plus Jakarta Sans', sans-serif; color: {part['acc']}; letter-spacing: .04em; vertical-align: bottom; padding-bottom: 4mm; }}
  @bottom-right {{ content: counter(page); font: 800 9pt 'Plus Jakarta Sans', sans-serif; color: {part['acc']}; vertical-align: top; padding-top: 4mm; }}
  @right-middle {{ content: ""; border-right: 3.2mm solid {part['acc']}; }}
}}
"""


def base_page_css():
    return f"""
@page {{
  size: A4;
  margin: 19mm 17mm 17mm 16mm;
  @top-left {{ content: "{BOOK['header']}"; font: 700 7.4pt 'Plus Jakarta Sans', sans-serif; color: #94a3b8; letter-spacing: .06em; vertical-align: bottom; padding-bottom: 4mm; }}
  @bottom-left {{ content: "{BOOK['footer']}"; font: 600 7pt 'Plus Jakarta Sans', sans-serif; color: #cbd5e1; vertical-align: top; padding-top: 4mm; }}
  @bottom-right {{ content: counter(page); font: 800 9pt 'Plus Jakarta Sans', sans-serif; color: #475569; vertical-align: top; padding-top: 4mm; }}
}}
@page cover {{ margin: 0; @top-left {{ content: none; }} @bottom-left {{ content: none; }} @bottom-right {{ content: none; }} }}
@page front {{
  @right-middle {{ content: ""; border-right: 3.2mm solid {BOOK['front_strip']}; }}
}}
"""


def build(pages=None):
    out_html, _, _ = paths()
    pages = pages or {}
    files = sorted((SRC / BOOK["chapters"]).glob("*.html"))
    body = []
    css_extra = [base_page_css()]
    toc_entries = []
    chno = 0
    for f in files:
        meta, text = parse_meta(f.read_text())
        kind = meta.get("kind", "chapter")
        if kind == "chapter":
            chno += 1
            pid = f"ch{chno:02d}"
            part = BOOK["parts"][meta["part"]]
            css_extra.append(page_css(pid, meta))
            text = number_h2(expand(text), chno)
            style = (f"page:{pid}; --acc:{part['acc']}; --acc2:{part['acc2']}; "
                     f"--acc-bg:{part['bg']}; --acc-bd:{part['bd']};")
            body.append(f'<section class="chapter" id="{pid}" style="{style}">{opener(meta, chno)}{text}</section>')
            toc_entries.append(dict(pid=pid, no=chno, part=meta["part"], title=meta["title"],
                                    sub=meta.get("toc", ""), stars=int(meta.get("stars", "1"))))
        else:
            body.append(expand(text))
    html = "\n".join(body)
    html = html.replace("<!--TOC-->", toc_html(toc_entries, pages))
    html = html.replace("☆", '<span class="soff">★</span>')
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{BOOK['title']}</title>
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<link rel="stylesheet" href="src/style.css">
<style>{''.join(css_extra)}</style>
<script src="node_modules/katex/dist/katex.min.js"></script>
<script src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
</head><body>
{html}
<script>
renderMathInElement(document.body, {{
  delimiters: [{{left: '$$', right: '$$', display: true}}, {{left: '$', right: '$', display: false}}],
  throwOnError: true,
  macros: {{"\\\\dhat": "\\\\hat{{\\\\delta}}", "\\\\E": "\\\\text{{ECLOSE}}"}}
}});
document.body.setAttribute('data-ready', '1');
</script>
</body></html>"""
    out_html.write_text(doc)
    return toc_entries


def toc_html(entries, pages):
    out = ['<div class="toc">']
    last_part = None
    for e in entries:
        p = BOOK["parts"][e["part"]]
        if e["part"] != last_part:
            out.append(f'<div class="part-h" style="background:{p["acc"]}">{p["label"]} · {p["name"]}</div>')
            last_part = e["part"]
        pg = pages.get(e["pid"], "··")
        stars = "★" * e["stars"] + "☆" * (3 - e["stars"])
        out.append(
            f'<a class="ent" href="#{e["pid"]}"><span class="no" style="color:{p["acc"]}">{e["no"]:02d}</span>'
            f'<span class="t">{e["title"]}<small>{e["sub"]}</small></span>'
            f'<span class="st">{stars}</span><span class="pg">{pg}</span></a>')
    out.append("</div>")
    return "\n".join(out)


def print_pdf():
    out_html, out_pdf, _ = paths()
    subprocess.run(["node", str(ROOT / "print.js"), str(out_html), str(out_pdf)], check=True, cwd=ROOT)


def find_pages():
    _, out_pdf, _ = paths()
    r = PdfReader(str(out_pdf))
    res = {}
    pats = [re.compile(rf"{re.escape(p['label'])}\s*·\s*{re.escape(_html.unescape(p['name']))}\s*·\s*CHAPTER\s*(\d\d)", re.I)
            for p in BOOK["parts"].values()]
    for i, page in enumerate(r.pages):
        t = " ".join((page.extract_text() or "").split())
        for pat in pats:
            for m in pat.finditer(t):
                pid = f"ch{m.group(1)}"
                if pid not in res:
                    res[pid] = i + 1
    return res


def set_metadata():
    _, out_pdf, _ = paths()
    r = PdfReader(str(out_pdf))
    w = PdfWriter(clone_from=r)
    w.add_metadata({
        "/Title": BOOK["title"],
        "/Author": "jnanottamgy",
        "/Subject": BOOK["subject"],
        "/Keywords": BOOK["keywords"],
        "/Creator": "jnanottamgy",
        "/Producer": "jnanottamgy",
    })
    for page in w.pages:
        page.compress_content_streams(level=9)
    w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    with open(out_pdf, "wb") as fh:
        w.write(fh)


def main(name="cie1"):
    global BOOK, NAME
    NAME = name
    BOOK = BOOKS[name]
    _, out_pdf, pages_json = paths()
    build(json.loads(pages_json.read_text()) if pages_json.exists() else None)
    print_pdf()
    pages = find_pages()
    old = json.loads(pages_json.read_text()) if pages_json.exists() else None
    pages_json.write_text(json.dumps(pages, indent=1))
    if pages != old:
        print("TOC page numbers changed -> second pass")
        build(pages)
        print_pdf()
    set_metadata()
    print("pages:", len(PdfReader(str(out_pdf)).pages), pages)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "cie1")
