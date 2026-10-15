"""Assemble the FAFL guide: chapters/*.html + generated figures -> book.html -> PDF.

Usage: python3 build.py            (two passes: second pass fills TOC page numbers)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
CH_DIR = SRC / "chapters"
OUT_HTML = ROOT / "book.html"
OUT_PDF = ROOT / "FAFL_CIE1_Survival_Guide.pdf"
PAGES_JSON = ROOT / "pages.json"

sys.path.insert(0, str(SRC))
import figs  # noqa: E402

PARTS = {
    "I": dict(name="Foundations", acc="#0d9488", acc2="#0e7490", bg="#f0fdfa", bd="#99f6e4"),
    "II": dict(name="Finite Automata", acc="#4f46e5", acc2="#7c3aed", bg="#eef2ff", bd="#c7d2fe"),
    "III": dict(name="Conversions & Minimisation", acc="#7c3aed", acc2="#c026d3", bg="#f5f3ff", bd="#ddd6fe"),
    "IV": dict(name="Regular Expressions", acc="#ea580c", acc2="#db2777", bg="#fff7ed", bd="#fed7aa"),
    "V": dict(name="Pumping Lemma", acc="#e11d48", acc2="#9333ea", bg="#fff1f2", bd="#fecdd3"),
    "VI": dict(name="Theorems & Exam Kit", acc="#0369a1", acc2="#0d9488", bg="#f0f9ff", bd="#bae6fd"),
}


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
    part = PARTS[meta["part"]]
    stars = int(meta.get("stars", "1"))
    star_txt = "★" * stars + "☆" * (3 - stars)
    weight = {1: "Short answers", 2: "Likely question", 3: "Sure-shot question"}[stars]
    learn = [x.strip() for x in meta.get("learn", "").split(";;") if x.strip()]
    learn_html = "".join(f"<li>{x}</li>" for x in learn)
    sub = meta.get("subtitle", "")
    return f"""
<header class="opener">
  <div class="part">Part {meta['part']} · {part['name']} · Chapter {chno:02d}</div>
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
    part = PARTS[meta["part"]]
    short = meta.get("short", meta["title"]).replace('"', '\\"')
    return f"""
@page {pid} {{
  @top-right {{ content: "{short}"; font: 800 7.6pt 'Plus Jakarta Sans', sans-serif; color: {part['acc']}; letter-spacing: .04em; vertical-align: bottom; padding-bottom: 4mm; }}
  @bottom-right {{ content: counter(page); font: 800 9pt 'Plus Jakarta Sans', sans-serif; color: {part['acc']}; vertical-align: top; padding-top: 4mm; }}
  @right-middle {{ content: ""; border-right: 3.2mm solid {part['acc']}; }}
}}
"""


BASE_PAGE_CSS = """
@page {
  size: A4;
  margin: 19mm 17mm 17mm 16mm;
  @top-left { content: "FAFL · CIE-1 Survival Guide"; font: 700 7.4pt 'Plus Jakarta Sans', sans-serif; color: #94a3b8; letter-spacing: .06em; vertical-align: bottom; padding-bottom: 4mm; }
  @bottom-left { content: "CS53 · Units 1 & 2 · Finite Automata & Regular Expressions"; font: 600 7pt 'Plus Jakarta Sans', sans-serif; color: #cbd5e1; vertical-align: top; padding-top: 4mm; }
  @bottom-right { content: counter(page); font: 800 9pt 'Plus Jakarta Sans', sans-serif; color: #475569; vertical-align: top; padding-top: 4mm; }
}
@page cover { margin: 0; @top-left { content: none; } @bottom-left { content: none; } @bottom-right { content: none; } }
@page front {
  @right-middle { content: ""; border-right: 3.2mm solid #6366f1; }
}
"""


def build(pages=None):
    pages = pages or {}
    files = sorted(CH_DIR.glob("*.html"))
    body = []
    css_extra = [BASE_PAGE_CSS]
    toc_entries = []
    chno = 0
    for f in files:
        meta, text = parse_meta(f.read_text())
        kind = meta.get("kind", "chapter")
        if kind == "chapter":
            chno += 1
            pid = f"ch{chno:02d}"
            part = PARTS[meta["part"]]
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
<title>FAFL CIE-1 Survival Guide — Units 1 & 2</title>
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
    OUT_HTML.write_text(doc)
    return toc_entries


def toc_html(entries, pages):
    out = ['<div class="toc">']
    last_part = None
    for e in entries:
        if e["part"] != last_part:
            p = PARTS[e["part"]]
            out.append(f'<div class="part-h" style="background:{p["acc"]}">Part {e["part"]} · {p["name"]}</div>')
            last_part = e["part"]
        p = PARTS[e["part"]]
        pg = pages.get(e["pid"], "··")
        stars = "★" * e["stars"] + "☆" * (3 - e["stars"])
        out.append(
            f'<a class="ent" href="#{e["pid"]}"><span class="no" style="color:{p["acc"]}">{e["no"]:02d}</span>'
            f'<span class="t">{e["title"]}<small>{e["sub"]}</small></span>'
            f'<span class="st">{stars}</span><span class="pg">{pg}</span></a>')
    out.append("</div>")
    return "\n".join(out)


def print_pdf():
    subprocess.run(["node", str(ROOT / "print.js"), str(OUT_HTML), str(OUT_PDF)], check=True, cwd=ROOT)


def find_pages():
    r = PdfReader(str(OUT_PDF))
    res = {}
    for i, page in enumerate(r.pages):
        t = page.extract_text() or ""
        for m in re.finditer(r"CHAPTER\s*(\d\d)", t, re.I):
            pid = f"ch{m.group(1)}"
            if pid not in res and re.search(r"PART\s+[IVX]+", t, re.I):
                res[pid] = i + 1
    return res


def set_metadata():
    r = PdfReader(str(OUT_PDF))
    w = PdfWriter(clone_from=r)
    w.add_metadata({
        "/Title": "FAFL CIE-1 Survival Guide — Units 1 & 2",
        "/Author": "jnanottamgy",
        "/Subject": "Finite Automata & Formal Languages (CS53): DFA, NFA, ε-NFA, conversions, minimisation, "
                    "regular expressions, state elimination, pumping lemma",
        "/Keywords": "FAFL, DFA, NFA, epsilon-NFA, subset construction, minimization, regular expression, "
                     "state elimination, pumping lemma, Kleene",
        "/Creator": "jnanottamgy",
        "/Producer": "jnanottamgy",
    })
    for page in w.pages:
        page.compress_content_streams(level=9)
    w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    with open(OUT_PDF, "wb") as fh:
        w.write(fh)


if __name__ == "__main__":
    build(json.loads(PAGES_JSON.read_text()) if PAGES_JSON.exists() else None)
    print_pdf()
    pages = find_pages()
    old = json.loads(PAGES_JSON.read_text()) if PAGES_JSON.exists() else None
    PAGES_JSON.write_text(json.dumps(pages, indent=1))
    if pages != old:
        print("TOC page numbers changed -> second pass")
        build(pages)
        print_pdf()
    set_metadata()
    print("pages:", len(PdfReader(str(OUT_PDF)).pages), pages)
