"""Build the SEE answer book: python3 src/build_see.py 1   (two passes so the question list gets page numbers)"""
import html as H
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
sys.path.insert(0, str(SRC))

UNIT = sys.argv[1] if len(sys.argv) > 1 else "1"
figs = __import__(f"figs_see{UNIT}")
OUT = ROOT.parent / "SEE" / f"FAFL_SEE_Unit{UNIT}_Answers.pdf"
TITLE = f"FAFL SEE: Unit {UNIT} answers"
BADGE = {"g": '<span class="bd g">🟢 LEARN FIRST</span>', "s": '<span class="bd s">⭐ TOP PYQ</span>', "n": '<span class="bd n">IF TIME</span>'}
CSS = """
@page { size: A4; margin: 11mm 13mm 13mm 13mm;
  @bottom-left { content: "FAFL · CS53 · Unit @U answers"; font: 600 9pt 'Plus Jakarta Sans'; color: #94a3b8; }
  @bottom-right { content: counter(page); font: 800 11pt 'Plus Jakarta Sans'; color: #0f766e; } }
:root { --acc: #0f766e; --acc-bg: #f0fdfa; --acc-bd: #99f6e4; --acc2: #0369a1; }
body { font-size: 12.2pt; line-height: 1.5; }
p { margin-bottom: 5px; } figure { margin: 3px 0 4px; } .box { margin: 8px 0 9px; padding: 7px 14px 6px; } .ans { margin: 8px 0 10px; } table { margin: 5px auto 8px; } ol.steps > li { padding-bottom: 4px; } .trace { margin: 3px 0 4px; }
section.u { break-before: page; } section.u:first-of-type { break-before: auto; }
.hero { background: linear-gradient(120deg, #0f766e, #0369a1); color: #fff; border-radius: 16px; padding: 20px 26px 16px; margin-bottom: 14px; }
.hero h1 { font: 800 30pt/1.1 'Plus Jakarta Sans'; margin: 4px 0 6px; } .hero p { font-size: 13pt; margin: 0; color: #e0f2fe; }
.hero .ey { font: 800 9.5pt 'Plus Jakarta Sans'; letter-spacing: .18em; color: #99f6e4; }
.part { font: 800 12pt 'Plus Jakarta Sans'; letter-spacing: .12em; color: #fff; background: #0f766e; border-radius: 10px; padding: 8px 16px; margin: 0 0 14px; break-after: avoid; }
.qh { border: 1.5px solid #cbd5e1; border-left: 7px solid #94a3b8; border-radius: 12px; padding: 9px 14px 9px; margin: 18px 0 9px; break-inside: avoid; break-after: avoid; background: #f8fafc; }
.qh.g { border-color: #86efac; border-left-color: #16a34a; background: #f0fdf4; } .qh.s { border-color: #fcd34d; border-left-color: #f59e0b; background: #fffbeb; }
.qh .t { font: 800 15.5pt/1.25 'Plus Jakarta Sans'; color: #0f172a; margin: 5px 0 5px; } .qh .t b { color: #0f766e; margin-right: 6px; }
.qh .i { font-size: 11pt; color: #334155; display: flex; flex-wrap: wrap; gap: 3px 16px; } .qh .i b { color: #0f172a; }
.bd { display: inline-block; font: 800 9pt 'Plus Jakarta Sans', 'Noto Color Emoji'; letter-spacing: .05em; border-radius: 999px; padding: 2px 10px; white-space: nowrap; }
.bd.g { background: #dcfce7; color: #166534; } .bd.s { background: #fef3c7; color: #92400e; } .bd.n { background: #e2e8f0; color: #475569; }
.mk { display: inline-block; font: 800 9.4pt 'Plus Jakarta Sans'; color: #fff; background: #be185d; border-radius: 6px; padding: 1px 7px; margin: 0 5px 0 4px; white-space: nowrap; }
.q0 { border-left: 5px solid #0369a1; background: #f0f9ff; border-radius: 8px; padding: 8px 14px; margin: 10px 0; break-inside: avoid; break-after: avoid; }
.ans { padding: 36px 16px 10px 40px; } .ans::after { top: 30px; } .ans .ah { font-size: 11.4pt; top: 5px; text-transform: none; letter-spacing: .01em; } .ans .ah .r { color: #be185d; }
.ans p, .ans li { color: #1e293b; } .ans b { color: #0f172a; }
.box .bh { font-size: 11.4pt; text-transform: none; letter-spacing: .01em; } .box.mem .bh { font-size: 19pt; }
h2 { font-size: 18pt; } h3 { font-size: 13.6pt; margin: 12px 0 5px; }
table.tt, table.grid, table.cmp { font-size: 11.4pt; } table.tt td, table.tt th.st { font-size: 11pt; } table.cmp thead th { font-size: 11.4pt; }
table.tt th, table.tt td { padding: 4px 9px; } .mv + .cellres { margin-left: -2px; } .qh.pb { margin-top: 0; }
.newb { font-size: 7.6pt; } .mv { font-size: 9pt; } .trace { font-size: 11.2pt; } .verdict { font-size: 9.6pt; } figcaption { font-size: 10.4pt; } .small { font-size: 11pt; }
ol.steps > li > b:first-child { color: #0f766e; }
table.list { width: 100%; font-size: 11pt; margin: 2px 0 0; } table.list td { padding: 2.6px 5px; border-bottom: 1px solid #e2e8f0; } table.list tr { break-inside: avoid; }
table.list td:first-child { font-weight: 800; color: #0f766e; white-space: nowrap; } table.list td.a { color: #475569; font-size: 9.8pt; } table.list td.p { text-align: right; font-weight: 800; }
.gram .pr { font-size: 12.6pt; line-height: 1.6; } .gram .bar { margin: 0; } .gram .bd { display: inline; font: inherit; letter-spacing: 0; padding: 0; border-radius: 0; } .deriv { font-size: 11.8pt; line-height: 1.75; } .deriv .dar sub { font-size: 7.4pt; } .gbox { break-inside: avoid; }
table.idt { font-size: 11pt; } table.idt th, table.idt td { padding: 2px 9px; } ol.dl { font-size: 11.4pt; } .row ol.dl { columns: 1; } table.idt td.rl { font-size: 10pt; } table.idt th { font-size: 10pt; } table.idt td.n { font-size: 10pt; } .row > * > .gbox { margin-left: 0; }
ol.idl { font-size: 11.6pt; line-height: 1.7; } ol.idl.c3 { columns: 3; column-gap: 14px; } ol.idl .idn { font-size: 9pt; } table.tt.tmt td { font-size: 9.9pt; padding: 3px 4px; } table.tt.tmt th { padding: 3px 6px; } .gbox .gtitle { font-size: 10pt; text-transform: none; letter-spacing: 0; }
.rounds { list-style: none; padding-left: 0; } .rounds li { margin: 4px 0; } table.mt { font-size: 11.6pt; } table.mt td, table.mt th { width: 38px; height: 31px; } .rex { font-size: 1.06em; }
"""
items = []


def head(m):
    no, b, t, asked, marks, rep = [x.strip() for x in m.group(1).split("|")]
    pb = ' pb' if no[0] == '!' else ''
    no = no.lstrip('!')
    items.append((no, b, t, asked, marks))
    return (f'<div class="qh {b}{pb}" id="q{no}"><div>{BADGE[b]}</div><div class="t"><b>Q{no}.</b>{t}</div>'
            f'<div class="i"><span><b>Asked:</b> {asked}</span><span><b>Marks:</b> {marks}</span><span><b>Note:</b> {rep}</span></div></div>')


def build(pages):
    items.clear()
    t = (SRC / "see" / f"unit{UNIT}.html").read_text()
    t = re.sub(r"\[\[Q ([^\]]*)\]\]", head, t)
    t = re.sub(r"\[\[(\d+)M\]\]", r'<span class="mk">\1M</span>', t)
    t = re.sub(r"\{\{(\w+)([^}]*)\}\}", lambda m: getattr(figs, m.group(1))(*m.group(2).split()), t)
    rows = "".join(f'<tr><td><a href="#q{n}">Q{n}</a></td><td>{ {"g": "🟢", "s": "⭐", "n": ""}[b]}</td><td><a href="#q{n}">{ti}</a></td><td class="a">{a}</td>'
                   f'<td class="p">{pages.get(n, "")}</td></tr>' for n, b, ti, a, _ in items)
    t = t.replace("<!--LIST-->", f'<table class="list"><tbody>{rows}</tbody></table>')
    (ROOT / f"see{UNIT}.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title>
<link rel="stylesheet" href="fonts.css"><link rel="stylesheet" href="node_modules/katex/dist/katex.min.css"><link rel="stylesheet" href="src/style.css"><style>{CSS.replace("@U", UNIT)}</style>
<script src="node_modules/katex/dist/katex.min.js"></script><script src="node_modules/katex/dist/contrib/auto-render.min.js"></script></head><body>{t}<script>
renderMathInElement(document.body, {{delimiters: [{{left: '$', right: '$', display: false}}], throwOnError: true,
 macros: {{"\\\\dhat": "\\\\hat{{\\\\delta}}", "\\\\E": "\\\\text{{ECLOSE}}"}}}}); document.body.setAttribute('data-ready', '1');</script></body></html>""")
    OUT.parent.mkdir(exist_ok=True)
    subprocess.run(["node", str(ROOT / "print.js"), str(ROOT / f"see{UNIT}.html"), str(OUT)], check=True, cwd=ROOT)
    res = {}
    for i, p in enumerate(PdfReader(str(OUT)).pages):
        tx = " ".join((p.extract_text() or "").split())
        for n, b, ti, *_ in items:
            if n not in res and re.search(rf"(LEARN FIRST|TOP PYQ|IF TIME) ?Q{n}\.", tx):
                res[n] = i + 1
    return res


pg = build({})
assert len(pg) == len(items), set(x[0] for x in items) - set(pg)
pg2 = build(pg)
assert pg == pg2
w = PdfWriter(clone_from=PdfReader(str(OUT)))
w.add_metadata({"/Title": TITLE, "/Author": "jnanottamgy", "/Subject": f"FAFL (CS53) Unit {UNIT} PYQ answers"})
w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
w.write(str(OUT))
print(len(w.pages), "pages", pg)
