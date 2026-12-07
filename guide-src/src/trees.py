"""SVG renderers for Units 3–5: parse trees, PDA model, Turing-machine tapes."""
import html

EPS = "ε"


def _label(s):
    if len(s) > 1 and s[0].isupper() and s[1:].isdigit():
        return f'{s[0]}<tspan font-size="9" dy="3">{s[1:]}</tspan>'
    return html.escape(s)


def tree_svg(tree, dx=40, dy=56, hl_paths=(), caption=None, scale=0.9, show_yield=True, var_col="#4f46e5"):
    """tree = (label, [children]) ; leaf = str. hl_paths: iterable of tuples of child indices."""
    nodes = []  # (path, label, is_leaf, x, y)
    leaves = [0]

    def lay(t, depth, path):
        if isinstance(t, str):
            x = leaves[0] * dx
            leaves[0] += 1
            nodes.append((path, t, True, x, depth * dy))
            return x
        label, kids = t
        xs = [lay(k, depth + 1, path + (i,)) for i, k in enumerate(kids)]
        x = (xs[0] + xs[-1]) / 2
        nodes.append((path, label, False, x, depth * dy))
        return x

    lay(tree, 0, ())
    pos = {p: (x, y) for p, _, _, x, y in nodes}
    hl = set()
    for hp in hl_paths:
        hp = tuple(hp)
        for k in range(len(hp) + 1):
            hl.add(hp[:k])
    els = []
    for p, label, leaf, x, y in nodes:
        if p:
            px, py = pos[p[:-1]]
            on = p in hl and p[:-1] in hl
            col = "#f97316" if on else "#94a3b8"
            w = 2.6 if on else 1.5
            els.append(f'<line x1="{px:.1f}" y1="{py + 13:.1f}" x2="{x:.1f}" y2="{y - (11 if leaf else 13):.1f}" '
                       f'stroke="{col}" stroke-width="{w}"/>')
    for p, label, leaf, x, y in nodes:
        on = p in hl
        if leaf:
            if label == EPS:
                els.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
                           f'font-family="JetBrains Mono" font-weight="700" font-size="15" fill="#c026d3">ε</text>')
            else:
                w = max(22, 9 * len(label) + 10)
                els.append(f'<rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w:.1f}" height="22" rx="6" '
                           f'fill="{"#ffedd5" if on else "#ecfdf5"}" stroke="{"#f97316" if on else "#10b981"}" stroke-width="1.4"/>'
                           f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
                           f'font-family="JetBrains Mono" font-weight="700" font-size="14" fill="#065f46">{html.escape(label)}</text>')
        else:
            stroke = "#f97316" if on else var_col
            fill = "#fff7ed" if on else "#eef2ff"
            r = 13 if len(label) <= 2 else 16
            els.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                       f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
                       f'font-family="Inter" font-weight="700" font-size="14" fill="#1e1b4b">{_label(label)}</text>')
    xs = [n[3] for n in nodes]
    ys = [n[4] for n in nodes]
    x0, x1 = min(xs) - 26, max(xs) + 26
    y0, y1 = min(ys) - 20, max(ys) + 20
    if show_yield:
        word = "".join(l for _, l, leaf, _, _ in sorted([n for n in nodes if n[2]], key=lambda n: n[3]) if l != EPS)
        els.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{y1 + 10:.1f}" text-anchor="middle" font-family="Plus Jakarta Sans" '
                   f'font-weight="800" font-size="12" fill="#64748b">yield = {html.escape(word) if word else "ε"}</text>')
        y1 += 22
    W, H = x1 - x0, y1 - y0
    svg = (f'<svg class="tree" xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {W:.1f} {H:.1f}" '
           f'width="{W * scale:.0f}" height="{H * scale:.0f}">' + "".join(els) + "</svg>")
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="fa-fig">{svg}{cap}</figure>'


# ---------------------------------------------------------------- tapes

def cells_svg(x, y, symbols, cw=34, ch=34, head=None, state=None, fill="#ffffff", stroke="#334155",
              dots=True, hl=(), head_col="#ea580c", label=None, mark=None):
    """Draw a row of tape cells at (x, y). Returns (svg, width)."""
    out = []
    n = len(symbols)
    if dots:
        out.append(f'<text x="{x - 14}" y="{y + ch / 2}" text-anchor="middle" dominant-baseline="central" '
                   f'font-family="Inter" font-size="16" fill="#94a3b8">…</text>')
    for i, s in enumerate(symbols):
        cx = x + i * cw
        f = "#fef3c7" if i in hl else fill
        out.append(f'<rect x="{cx}" y="{y}" width="{cw}" height="{ch}" fill="{f}" stroke="{stroke}" stroke-width="1.6"/>')
        col = "#94a3b8" if s == "B" else ("#c026d3" if s in ("¢", "$") else "#0f172a")
        out.append(f'<text x="{cx + cw / 2}" y="{y + ch / 2}" text-anchor="middle" dominant-baseline="central" '
                   f'font-family="JetBrains Mono" font-weight="700" font-size="16" fill="{col}">{html.escape(s)}</text>')
    if dots:
        out.append(f'<text x="{x + n * cw + 14}" y="{y + ch / 2}" text-anchor="middle" dominant-baseline="central" '
                   f'font-family="Inter" font-size="16" fill="#94a3b8">…</text>')
    if label:
        out.append(f'<text x="{x - 30}" y="{y + ch / 2}" text-anchor="end" dominant-baseline="central" '
                   f'font-family="Plus Jakarta Sans" font-weight="800" font-size="12" fill="#475569">{label}</text>')
    if head is not None:
        hx = x + head * cw + cw / 2
        out.append(f'<path d="M{hx},{y + ch + 4} l-7,12 h14 z" fill="{head_col}"/>')
        if state:
            out.append(f'<text x="{hx}" y="{y + ch + 28}" text-anchor="middle" font-family="Inter" font-weight="800" '
                       f'font-size="13" fill="{head_col}">{state}</text>')
    return "".join(out), n * cw


def svg_wrap(body, W, H, caption=None, scale=0.9, x0=0, y0=0):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {W} {H}" width="{W * scale:.0f}" '
           f'height="{H * scale:.0f}">{body}</svg>')
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="fa-fig">{svg}{cap}</figure>'


def box(x, y, w, h, title, sub=None, col="#0f766e", bg="#f0fdfa"):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{bg}" stroke="{col}" stroke-width="2.2"/>'
         f'<text x="{x + w / 2}" y="{y + (h / 2 - 7 if sub else h / 2)}" text-anchor="middle" dominant-baseline="central" '
         f'font-family="Plus Jakarta Sans" font-weight="800" font-size="14" fill="{col}">{title}</text>')
    if sub:
        s += (f'<text x="{x + w / 2}" y="{y + h / 2 + 11}" text-anchor="middle" dominant-baseline="central" '
              f'font-family="Inter" font-size="11" fill="#475569">{sub}</text>')
    return s


def arrow(x1, y1, x2, y2, col="#64748b", w=2, mid=""):
    mid_id = f"a{abs(hash((x1, y1, x2, y2, col))) % 100000}"
    return (f'<defs><marker id="{mid_id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker></defs>'
            f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{col}" stroke-width="{w}" fill="none" marker-end="url(#{mid_id})"/>')


def text(x, y, s, size=12, col="#334155", weight=700, anchor="middle", family="Plus Jakarta Sans"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" dominant-baseline="central" font-family="{family}" '
            f'font-weight="{weight}" font-size="{size}" fill="{col}">{s}</text>')
