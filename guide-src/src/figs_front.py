"""Figures for the cover, the front matter and Chapter 1."""
from fa import Diagram, EPS

COVER_THEME = dict(
    plain_fill="rgba(255,255,255,0.06)", stroke="rgba(255,255,255,0.85)", edge="rgba(255,255,255,0.75)",
    label="#fde68a", text="#ffffff", start_fill="rgba(255,255,255,0.14)", start_stroke="#fde68a",
    final_fill="rgba(110,231,183,0.22)", final_stroke="#6ee7b7", both_fill="rgba(110,231,183,0.22)",
    comma="#c7d2fe", eps="#f9a8d4",
)


def cover_art():
    d = Diagram({"0": (0, 0), "1": (250, 0), "2": (500, 0)}, start="0", finals={"0"}, R=36, font=26,
                theme=COVER_THEME, svgclass="cov")
    d.edge("0", "0", "0", loop=-90, size=58)
    d.edge("0", "1", "1", bend=0.22)
    d.edge("1", "0", "1", bend=0.22)
    d.edge("1", "2", "0", bend=0.22)
    d.edge("2", "1", "0", bend=0.22)
    d.edge("2", "2", "1", loop=-90, size=58)
    svg = d.render(maxw=640)
    return svg.replace('<figure class="fa-fig">', '<figure class="fa-fig cover-fig">')


def _mini(states, **kw):
    d = Diagram(states, R=20, **kw)
    return d


def legend_diagram():
    items = []
    d = Diagram({"q1": (0, 0)}, R=20); items.append((d.render(), "normal state"))
    d = Diagram({"q0": (0, 0)}, start="q0", R=20); items.append((d.render(), "<b class='c-start'>start</b> state (blue, arrow in)"))
    d = Diagram({"q2": (0, 0)}, finals={"q2"}, R=20); items.append((d.render(), "<b class='c-final'>final</b> state (green, double ring)"))
    d = Diagram({"q0": (0, 0)}, start="q0", finals={"q0"}, R=20); items.append((d.render(), "start <i>and</i> final"))
    d = Diagram({"∅": (0, 0)}, dead={"∅"}, R=20); items.append((d.render(), "<b class='c-dead'>dead</b> / trap state (red)"))
    cells = "".join(f'<div class="lg-it">{svg}<div>{cap}</div></div>' for svg, cap in items)
    e1 = Diagram({"p": (0, 0), "q": (130, 0)}, R=17); e1.edge("p", "q", "a")
    e2 = Diagram({"p": (0, 0), "q": (130, 0)}, R=17); e2.edge("p", "q", EPS)
    e3 = Diagram({"p": (0, 0), "q": (130, 0)}, R=17); e3.edge("p", "q", "b", hl=True)
    edges = [(e1.render(), "normal move on symbol <code>a</code>"),
             (e2.render(), "<b class='c-eps'>ε-move</b>: free jump, reads nothing (pink, dashed)"),
             (e3.render(), "<b class='c-hl'>highlighted</b> path being traced (orange)")]
    cells2 = "".join(f'<div class="lg-it">{svg}<div>{cap}</div></div>' for svg, cap in edges)
    return f'<div class="lg-grid">{cells}</div><div class="lg-grid e">{cells2}</div>'


def bigpicture():
    # tape -> machine -> verdict, drawn by hand
    cells = "abba"
    x0 = 10
    parts = []
    for i, c in enumerate(cells):
        x = x0 + i * 38
        parts.append(f'<rect x="{x}" y="40" width="38" height="38" rx="4" fill="#fff" stroke="#0f766e" stroke-width="2"/>'
                     f'<text x="{x+19}" y="66" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="19" fill="#0f172a">{c}</text>')
    parts.append('<path d="M29,20 L29,36" stroke="#ea580c" stroke-width="3" marker-end="url(#bpA)"/>'
                 '<text x="29" y="14" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="10" fill="#ea580c">read head →</text>')
    parts.append('<text x="86" y="100" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="700" font-size="11" fill="#64748b">input string (read left → right, once)</text>')
    parts.append('<path d="M172,59 L222,59" stroke="#94a3b8" stroke-width="2.5" marker-end="url(#bpG)"/>')
    # machine
    parts.append('<rect x="228" y="18" width="190" height="82" rx="16" fill="#f0fdfa" stroke="#0d9488" stroke-width="2.5"/>'
                 '<text x="323" y="44" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="15" fill="#0f766e">FINITE AUTOMATON</text>'
                 '<text x="323" y="64" text-anchor="middle" font-family="Inter" font-size="11" fill="#334155">a few states = tiny memory</text>'
                 '<circle cx="290" cy="82" r="8" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>'
                 '<circle cx="323" cy="82" r="8" fill="#fff" stroke="#334155" stroke-width="2"/>'
                 '<circle cx="356" cy="82" r="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/><circle cx="356" cy="82" r="5" fill="none" stroke="#16a34a" stroke-width="1.3"/>')
    parts.append('<path d="M424,46 L470,30" stroke="#16a34a" stroke-width="2.5" marker-end="url(#bpOK)"/>'
                 '<path d="M424,74 L470,90" stroke="#dc2626" stroke-width="2.5" marker-end="url(#bpNO)"/>')
    parts.append('<rect x="476" y="12" width="132" height="34" rx="9" fill="#16a34a"/>'
                 '<text x="542" y="34" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="13" fill="#fff">✓ ACCEPT (YES)</text>'
                 '<rect x="476" y="74" width="132" height="34" rx="9" fill="#dc2626"/>'
                 '<text x="542" y="96" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="13" fill="#fff">✗ REJECT (NO)</text>')
    defs = ('<defs>'
            '<marker id="bpA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ea580c"/></marker>'
            '<marker id="bpG" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#94a3b8"/></marker>'
            '<marker id="bpOK" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#16a34a"/></marker>'
            '<marker id="bpNO" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#dc2626"/></marker>'
            '</defs>')
    return (f'<figure class="fa-fig"><svg viewBox="0 0 620 112" width="620" height="112" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{"".join(parts)}</svg><figcaption>The whole subject in one picture: a machine reads a string and answers YES or NO.</figcaption></figure>')


def _box(x, y, w, h, title, sub, fill, stroke):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>'
            f'<text x="{x+w/2}" y="{y+h/2-2}" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="17" fill="{stroke}">{title}</text>'
            f'<text x="{x+w/2}" y="{y+h/2+15}" text-anchor="middle" font-family="Inter" font-size="10" fill="#475569">{sub}</text>')


def _lab(x, y, t, col="#334155", size=10.5, weight=700, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Plus Jakarta Sans" font-weight="{weight}" '
            f'font-size="{size}" fill="{col}" paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round">{t}</text>')


def roadmap():
    W, H = 660, 352
    p = []
    p.append('<rect x="6" y="6" width="648" height="282" rx="22" fill="#f8fafc" stroke="#cbd5e1" stroke-dasharray="6 5" stroke-width="1.6"/>')
    p.append(_lab(330, 276, "THE REGULAR-LANGUAGE CLUB: all four describe exactly the same languages (Kleene's theorem)", "#64748b", 9.5, 800))
    p.append(_box(40, 52, 150, 62, "DFA", "one move per symbol", "#eef2ff", "#4f46e5"))
    p.append(_box(470, 52, 150, 62, "NFA", "0, 1 or many moves", "#ecfeff", "#0891b2"))
    p.append(_box(470, 186, 150, 62, "ε-NFA", "free ε-moves allowed", "#fdf4ff", "#c026d3"))
    p.append(_box(40, 186, 150, 62, "RE", "regular expression", "#fff7ed", "#ea580c"))
    a = 'marker-end="url(#rmA)"'
    # NFA -> DFA
    p.append(f'<path d="M466,74 L196,74" stroke="#7c3aed" stroke-width="2.6" fill="none" {a}/>')
    p.append(_lab(331, 66, "Subset construction  ·  Ch 8", "#7c3aed"))
    # DFA -> NFA (trivial)
    p.append(f'<path d="M194,94 L464,94" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4 3" fill="none" {a}/>')
    p.append(_lab(331, 110, "every DFA already is an NFA", "#94a3b8", 9, 600))
    # NFA -> eNFA trivial
    p.append(f'<path d="M545,118 L545,182" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4 3" fill="none" {a}/>')
    p.append(_lab(552, 154, "every NFA is an ε-NFA", "#94a3b8", 9, 600, "start"))
    # eNFA -> DFA diagonal
    p.append(f'<path d="M466,196 L196,108" stroke="#7c3aed" stroke-width="2.6" fill="none" {a}/>')
    p.append(_lab(352, 148, "ECLOSE subset construction · Ch 9", "#7c3aed"))
    # RE -> eNFA
    p.append(f'<path d="M196,226 L466,226" stroke="#ea580c" stroke-width="2.6" fill="none" {a}/>')
    p.append(_lab(331, 218, "RE → ε-NFA (Kleene / Thompson) · Ch 13", "#ea580c"))
    # DFA -> RE
    p.append(f'<path d="M100,118 L100,182" stroke="#ea580c" stroke-width="2.6" fill="none" {a}/>')
    p.append(_lab(108, 146, "State elimination", "#ea580c", 10.5, 700, "start"))
    p.append(_lab(108, 160, "· Ch 14", "#ea580c", 10.5, 700, "start"))
    # DFA self loop: minimisation
    p.append(f'<path d="M70,50 C40,6 150,6 120,48" stroke="#16a34a" stroke-width="2.4" fill="none" {a}/>')
    p.append(_lab(160, 40, "Minimise · Ch 10", "#16a34a", 10.5, 800, "start"))
    # pumping lemma
    p.append('<rect x="120" y="304" width="420" height="42" rx="12" fill="#fff1f2" stroke="#e11d48" stroke-width="2"/>')
    p.append(_lab(330, 322, "PUMPING LEMMA · Ch 15", "#e11d48", 11, 800))
    p.append(_lab(330, 338, "the bouncer that throws languages like a<tspan baseline-shift=\"super\" font-size=\"7\">n</tspan>b<tspan baseline-shift=\"super\" font-size=\"7\">n</tspan> OUT of the club", "#9f1239", 9.5, 600))
    p.append(f'<path d="M330,302 L330,291" stroke="#e11d48" stroke-width="2" fill="none" {a}/>')
    cols = dict(V="#7c3aed", G="#94a3b8", O="#ea580c", Gr="#16a34a", R="#e11d48")
    defs = "<defs>" + "".join(
        f'<marker id="rm{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" '
        f'orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 L2.6,5 z" fill="{v}"/></marker>'
        for k, v in cols.items()) + "</defs>"
    body = "".join(p)
    for k, v in cols.items():
        body = body.replace(f'stroke="{v}" stroke-width="2.6" fill="none" {a}', f'stroke="{v}" stroke-width="2.6" fill="none" marker-end="url(#rm{k})"')
        body = body.replace(f'stroke="{v}" stroke-width="2.4" fill="none" {a}', f'stroke="{v}" stroke-width="2.4" fill="none" marker-end="url(#rm{k})"')
        body = body.replace(f'stroke="{v}" stroke-width="2" fill="none" {a}', f'stroke="{v}" stroke-width="2" fill="none" marker-end="url(#rm{k})"')
        body = body.replace(f'stroke="{v}" stroke-width="1.6" stroke-dasharray="4 3" fill="none" {a}', f'stroke="{v}" stroke-width="1.6" stroke-dasharray="4 3" fill="none" marker-end="url(#rm{k})"')
    p = [body]
    return (f'<figure class="fa-fig"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{"".join(p)}</svg><figcaption>Your map of Units 1 &amp; 2. Every arrow is a conversion you will learn; '
            f'the chapter number tells you where.</figcaption></figure>')
