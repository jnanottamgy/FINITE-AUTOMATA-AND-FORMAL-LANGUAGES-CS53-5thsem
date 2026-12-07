"""Finite-automata algorithms + an SVG renderer used to build the FAFL guide.

Every worked example in the guide is computed here (not typed by hand), and the
results are cross-checked by brute force so the PDF cannot contain a wrong table.
"""
import html
import itertools
import math
import re

from PIL import ImageFont

EPS = "ε"

# --------------------------------------------------------------------------
# Algorithms
# --------------------------------------------------------------------------


def fs(*xs):
    return frozenset(xs)


def eclose(delta, states):
    """ε-closure of a set of states. delta maps (q, sym) -> set."""
    stack = list(states)
    seen = set(states)
    while stack:
        q = stack.pop()
        for r in delta.get((q, EPS), ()):
            if r not in seen:
                seen.add(r)
                stack.append(r)
    return frozenset(seen)


def move(delta, S, a):
    out = set()
    for p in S:
        out |= set(delta.get((p, a), ()))
    return frozenset(out)


def subset_construction(nfa, eps=False):
    """Lazy subset construction. Returns dict with ordered DFA states, rows, finals.

    nfa = dict(states, sigma, delta{(q,a):set}, start, finals)
    rows: list of (S, {a: (raw_move, result)}) in discovery order (BFS by row).
    """
    sigma = nfa["sigma"]
    d = nfa["delta"]
    start = eclose(d, {nfa["start"]}) if eps else fs(nfa["start"])
    order = [start]
    rows = []
    i = 0
    discovered_at = {start: (None, None)}
    while i < len(order):
        S = order[i]
        row = {}
        for a in sigma:
            m = move(d, S, a)
            T = eclose(d, m) if eps else m
            row[a] = (m, T)
            if T not in discovered_at:
                discovered_at[T] = (S, a)
                order.append(T)
        rows.append((S, row))
        i += 1
    finals = [S for S in order if S & set(nfa["finals"])]
    return dict(order=order, rows=rows, finals=finals, start=start, discovered_at=discovered_at)


def dfa_from_subsets(sc, sigma):
    delta = {}
    for S, row in sc["rows"]:
        for a in sigma:
            delta[(S, a)] = row[a][1]
    return dict(states=list(sc["order"]), sigma=list(sigma), delta=delta,
                start=sc["start"], finals=set(sc["finals"]))


def dfa_run(dfa, w):
    q = dfa["start"]
    for c in w:
        q = dfa["delta"][(q, c)]
    return q


def dfa_accepts(dfa, w):
    return dfa_run(dfa, w) in dfa["finals"]


def nfa_accepts(nfa, w, eps=False):
    d = nfa["delta"]
    S = eclose(d, {nfa["start"]}) if eps else fs(nfa["start"])
    for c in w:
        S = move(d, S, c)
        if eps:
            S = eclose(d, S)
    return bool(S & set(nfa["finals"]))


def all_strings(sigma, maxlen):
    for n in range(maxlen + 1):
        for t in itertools.product(sigma, repeat=n):
            yield "".join(t)


def reachable(dfa):
    seen = {dfa["start"]}
    stack = [dfa["start"]]
    while stack:
        q = stack.pop()
        for a in dfa["sigma"]:
            r = dfa["delta"][(q, a)]
            if r not in seen:
                seen.add(r)
                stack.append(r)
    return [q for q in dfa["states"] if q in seen]


def table_filling(dfa, states=None):
    """Myhill–Nerode table filling. Returns (marks, classes).

    marks: {(p,q): (round, reason)} reason = None for round 0, else (a, (p',q')).
    Pairs keyed in the order of `states` (p earlier than q).
    """
    Q = states or dfa["states"]
    idx = {q: i for i, q in enumerate(Q)}
    F = dfa["finals"]

    def key(p, q):
        return (p, q) if idx[p] < idx[q] else (q, p)

    marks = {}
    for p, q in itertools.combinations(Q, 2):
        if (p in F) != (q in F):
            marks[key(p, q)] = (0, None)
    rnd = 0
    while True:
        rnd += 1
        new = {}
        for p, q in itertools.combinations(Q, 2):
            k = key(p, q)
            if k in marks:
                continue
            for a in dfa["sigma"]:
                pp, qq = dfa["delta"][(p, a)], dfa["delta"][(q, a)]
                if pp != qq and key(pp, qq) in marks:
                    new[k] = (rnd, (a, key(pp, qq)))
                    break
        if not new:
            break
        marks.update(new)
    # classes
    classes = []
    for q in Q:
        for c in classes:
            if key(c[0], q) not in marks:
                c.append(q)
                break
        else:
            classes.append([q])
    return marks, classes


def partition_refinement(dfa, states=None):
    """Returns list of partitions π0, π1, ... (each a list of blocks, block = list)."""
    Q = states or dfa["states"]
    F = dfa["finals"]
    nonf = [q for q in Q if q not in F]
    fin = [q for q in Q if q in F]
    P = [b for b in (nonf, fin) if b]
    history = [P]
    while True:
        def block_of(q):
            for i, b in enumerate(P):
                if q in b:
                    return i
        newP = []
        for b in P:
            groups = {}
            for q in b:
                sig = tuple(block_of(dfa["delta"][(q, a)]) for a in dfa["sigma"])
                groups.setdefault(sig, []).append(q)
            newP.extend(groups.values())
        history.append(newP)
        if len(newP) == len(P):
            break
        P = newP
    return history


def regex_to_py(r):
    """Translate textbook RE syntax (+ for union, ε) into Python regex."""
    r = r.replace(" ", "")
    r = r.replace(EPS, "")
    r = r.replace("+", "|")
    # '∅' only appears in identities, never in checked REs
    return r


def re_accepts(r, w):
    return re.fullmatch(regex_to_py(r), w) is not None


def check_lang(sigma, maxlen, f, g, what=""):
    for w in all_strings(sigma, maxlen):
        if bool(f(w)) != bool(g(w)):
            raise AssertionError(f"Mismatch {what!r} on {w!r}: {f(w)} vs {g(w)}")
    return True


# --------------------------------------------------------------------------
# SVG rendering
# --------------------------------------------------------------------------

_FONT_CACHE = {}
_UID = 0


def _font(size, weight="Regular"):
    k = (size, weight)
    if k not in _FONT_CACHE:
        _FONT_CACHE[k] = ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf", size)
    return _FONT_CACHE[k]


def text_w(s, size=14, weight="SemiBold"):
    return _font(size, weight).getlength(s)


COL = dict(
    stroke="#334155", edge="#64748b", label="#0f172a",
    plain_fill="#ffffff",
    start_fill="#e0e7ff", start_stroke="#4f46e5",
    final_fill="#dcfce7", final_stroke="#16a34a",
    both_fill="#d1fae5",
    dead_fill="#fee2e2", dead_stroke="#dc2626",
    eps="#c026d3", hl="#f97316", new_fill="#fef9c3", text="#0f172a", comma="#64748b",
)


def state_label_parts(name):
    """Split a state name into [(text, is_sub)] so q0 renders as q₀ (real subscript)."""
    parts = []
    if name == "qf":
        return [("q", False), ("f", True)]
    for m in re.finditer(r"([A-Za-z])(\d+)|([^A-Za-z\d]+|[A-Za-z]+|\d+)", name):
        if m.group(1):
            parts.append((m.group(1), False))
            parts.append((m.group(2), True))
        else:
            parts.append((m.group(0), False))
    return parts


def label_width(name, size=15):
    w = 0
    for t, sub in state_label_parts(name):
        w += text_w(t, size * 0.72 if sub else size, "SemiBold")
    return w


def svg_text_parts(name, size=15):
    out = []
    for t, sub in state_label_parts(name):
        t2 = html.escape(t)
        if sub:
            out.append(f'<tspan font-size="{size*0.72:.1f}" dy="4">{t2}</tspan><tspan dy="-4"></tspan>')
        else:
            out.append(f"<tspan>{t2}</tspan>")
    return "".join(out)


class Diagram:
    """A hand-laid-out automaton drawing.

    states: {name: (x, y)}; kinds via start/finals/dead; labels default to name.
    edges:  list of dict(s=, t=, label=, bend=0, loop=None|angle_deg, side=1, eps=False, hl=False, lpos=0.5)
    """

    def __init__(self, states, start=None, finals=(), dead=(), labels=None, R=21, font=15,
                 start_dir=180, start_label=True, highlight=(), newstates=(), theme=None, svgclass=""):
        self.theme = theme or {}
        self.svgclass = svgclass
        self.pos = dict(states)
        self.start = start
        self.finals = set(finals)
        self.dead = set(dead)
        self.labels = labels or {}
        self.R = R
        self.font = font
        self.edges = []
        self.start_dir = start_dir
        self.start_label = start_label
        self.highlight = set(highlight)
        self.newstates = set(newstates)
        self.extra = []
        self.notes = []
        self.shape = {}
        for s in self.pos:
            lab = self.labels.get(s, s)
            w = label_width(lab, font)
            if w + 14 <= 2 * R:
                self.shape[s] = (0.0, float(R))  # half straight length, radius
            else:
                self.shape[s] = ((w + 18 - 2 * R) / 2.0, float(R))

    def note(self, x, y, text, color="#334155", size=12, weight=700, anchor="middle", family="Plus Jakarta Sans"):
        self.notes.append((x, y, text, color, size, weight, anchor, family))
        return self

    def edge(self, s, t, label, **kw):
        self.edges.append(dict(s=s, t=t, label=label, **kw))
        return self

    # geometry -------------------------------------------------------------
    def _dist_to_core(self, s, px, py):
        cx, cy = self.pos[s]
        hs, r = self.shape[s]
        dx = min(max(px - cx, -hs), hs)
        return math.hypot(px - cx - dx, py - cy)

    def boundary(self, s, ang, pad=0.0):
        """Point on state boundary in direction ang (radians)."""
        cx, cy = self.pos[s]
        hs, r = self.shape[s]
        ux, uy = math.cos(ang), math.sin(ang)
        lo, hi = 0.0, hs + r + 50
        for _ in range(40):
            mid = (lo + hi) / 2
            if self._dist_to_core(s, cx + ux * mid, cy + uy * mid) < r + pad:
                lo = mid
            else:
                hi = mid
        return cx + ux * lo, cy + uy * lo

    def toward(self, s, x, y, pad=0.0):
        cx, cy = self.pos[s]
        return self.boundary(s, math.atan2(y - cy, x - cx), pad)

    # rendering ------------------------------------------------------------
    def render(self, scale=0.9, caption=None, maxw=None):
        col = {**COL, **self.theme}
        global _UID
        _UID += 1
        uid = f"m{_UID}"
        els = []
        bbox = [1e9, 1e9, -1e9, -1e9]

        def grow(x, y, mx=0, my=0):
            bbox[0] = min(bbox[0], x - mx)
            bbox[1] = min(bbox[1], y - my)
            bbox[2] = max(bbox[2], x + mx)
            bbox[3] = max(bbox[3], y + my)

        labels_svg = []

        def put_label(x, y, text, eps=False, hl=False, ux=0.0, uy=0.0, shift=None):
            if isinstance(text, (list, tuple)):
                # multi-line label (PDA / TM transitions): no comma splitting, ε highlighted
                lines = [str(t) for t in text]
                lh = 15.0
                maxw = max(len(l) for l in lines) * 7.6
                h = lh * len(lines)
                cx = x + ux * max(0.0, maxw / 2 - 8)
                cy = y + uy * max(0.0, (h - lh) / 2)
                if shift:
                    cx += shift[0]
                    cy += shift[1]
                grow(cx, cy, maxw / 2 + 4, h / 2 + 3)
                y0 = cy - (h - lh) / 2
                for k, line in enumerate(lines):
                    segs = line.split(EPS)
                    spans = []
                    for j, seg in enumerate(segs):
                        if j:
                            spans.append(f'<tspan fill="{col["eps"]}" font-weight="700">{EPS}</tspan>')
                        if seg:
                            spans.append(f'<tspan fill="{col["hl"] if hl else col["label"]}">{html.escape(seg)}</tspan>')
                    labels_svg.append(
                        f'<text x="{cx:.1f}" y="{y0 + k * lh:.1f}" class="el ml" text-anchor="middle" '
                        f'dominant-baseline="central">' + "".join(spans) + "</text>")
                return
            txt = str(text)
            parts = [p.strip() for p in txt.split(",")] if txt not in (",",) else [txt]
            # estimate width (mono 13px ≈ 7.8px per char)
            w = sum(len(p) for p in parts) * 7.9 + (len(parts) - 1) * 7.9
            if shift:
                x += shift[0]
                y += shift[1]
            grow(x, y, w / 2 + 3, 11)
            spans = []
            for i, p in enumerate(parts):
                if i:
                    spans.append(f'<tspan fill="{col["comma"]}">,</tspan>')
                c = col["eps"] if p == EPS else (col["hl"] if hl else col["label"])
                wt = "700" if p == EPS else "600"
                spans.append(f'<tspan fill="{c}" font-weight="{wt}">{html.escape(p)}</tspan>')
            labels_svg.append(
                f'<text x="{x:.1f}" y="{y:.1f}" class="el" text-anchor="middle" dominant-baseline="central">'
                + "".join(spans) + "</text>")

        for e in self.edges:
            s, t = e["s"], e["t"]
            is_eps = e.get("eps") or (not isinstance(e["label"], (list, tuple)) and str(e["label"]).strip() == EPS)
            hl = e.get("hl", False)
            color = col["eps"] if is_eps else (col["hl"] if hl else col["edge"])
            width = 2.6 if hl else 1.6
            dash = ' stroke-dasharray="5 3.5"' if is_eps else ""
            marker = (f"arrE{uid}" if is_eps else (f"arrH{uid}" if hl else f"arr{uid}"))
            if s == t:
                ang = math.radians(e.get("loop", -90))
                alpha = math.radians(e.get("spread", 28))
                beta = math.radians(e.get("spread", 28) + 6)
                hs, r = self.shape[s]
                cx, cy = self.pos[s]
                p0 = self.boundary(s, ang - alpha)
                p3 = self.boundary(s, ang + alpha, pad=1.5)
                bx, by = self.boundary(s, ang)
                L = e.get("size", 40)
                ext = math.hypot(bx - cx, by - cy) + L
                p1 = (cx + ext * math.cos(ang - beta), cy + ext * math.sin(ang - beta))
                p2 = (cx + ext * math.cos(ang + beta), cy + ext * math.sin(ang + beta))
                els.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} C{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" '
                           f'fill="none" stroke="{color}" stroke-width="{width}"{dash} marker-end="url(#{marker})"/>')
                mx = (p0[0] + 3 * p1[0] + 3 * p2[0] + p3[0]) / 8
                my = (p0[1] + 3 * p1[1] + 3 * p2[1] + p3[1]) / 8
                for p in (p0, p1, p2, p3):
                    grow(p[0], p[1], 2, 2)
                off = e.get("loff", 11)
                lx, ly = mx + off * math.cos(ang), my + off * math.sin(ang)
                put_label(lx, ly, e["label"], is_eps, hl, math.cos(ang), math.sin(ang), e.get("lshift"))
                continue
            (x1, y1), (x2, y2) = self.pos[s], self.pos[t]
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy)
            nx, ny = dy / dist, -dx / dist  # normal (left of direction when y-down)
            bend = e.get("bend", 0.0)
            if abs(bend) < 1e-9:
                a = self.toward(s, x2, y2)
                b = self.toward(t, x1, y1, pad=1.5)
                els.append(f'<path d="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}" fill="none" stroke="{color}" '
                           f'stroke-width="{width}"{dash} marker-end="url(#{marker})"/>')
                lp = e.get("lpos", 0.5)
                mx, my = a[0] + (b[0] - a[0]) * lp, a[1] + (b[1] - a[1]) * lp
                side = e.get("side", 1)
                off = e.get("loff", 11)
                # make default side "above" for horizontal-ish edges
                sx, sy = nx * side, ny * side
                put_label(mx + sx * off, my + sy * off, e["label"], is_eps, hl, sx, sy, e.get("lshift"))
                grow(a[0], a[1]); grow(b[0], b[1])
            else:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                cxp, cyp = mx + nx * bend * dist, my + ny * bend * dist
                a = self.toward(s, cxp, cyp)
                b = self.toward(t, cxp, cyp, pad=1.5)
                els.append(f'<path d="M{a[0]:.1f},{a[1]:.1f} Q{cxp:.1f},{cyp:.1f} {b[0]:.1f},{b[1]:.1f}" fill="none" '
                           f'stroke="{color}" stroke-width="{width}"{dash} marker-end="url(#{marker})"/>')
                lp = e.get("lpos", 0.5)
                qx = (1 - lp) ** 2 * a[0] + 2 * (1 - lp) * lp * cxp + lp ** 2 * b[0]
                qy = (1 - lp) ** 2 * a[1] + 2 * (1 - lp) * lp * cyp + lp ** 2 * b[1]
                sgn = 1 if bend > 0 else -1
                off = e.get("loff", 10)
                put_label(qx + nx * sgn * off, qy + ny * sgn * off, e["label"], is_eps, hl, nx * sgn, ny * sgn, e.get("lshift"))
                grow(a[0], a[1]); grow(b[0], b[1]); grow(qx, qy, 4, 4)

        # start arrow
        if self.start is not None:
            ang = math.radians(self.start_dir)
            bx, by = self.boundary(self.start, ang, pad=1.5)
            L = 34
            ax, ay = bx + L * math.cos(ang), by + L * math.sin(ang)
            els.append(f'<path d="M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}" stroke="{col["start_stroke"]}" stroke-width="2.2" '
                       f'fill="none" marker-end="url(#arrS{uid})"/>')
            grow(ax, ay, 2, 2)
            if self.start_label:
                tx, ty = (ax + bx) / 2, (ay + by) / 2
                if abs(math.cos(ang)) > 0.5:
                    ty -= 9
                else:
                    tx -= 18
                labels_svg.append(f'<text x="{tx:.1f}" y="{ty:.1f}" class="sl" text-anchor="middle">start</text>')
                grow(tx, ty, 16, 8)

        # states
        st_svg = []
        for s, (x, y) in self.pos.items():
            hs, r = self.shape[s]
            is_f = s in self.finals
            is_s = s == self.start
            is_d = s in self.dead
            if is_d:
                fill, strokec = col["dead_fill"], col["dead_stroke"]
            elif is_f and is_s:
                fill, strokec = col["both_fill"], col["final_stroke"]
            elif is_f:
                fill, strokec = col["final_fill"], col["final_stroke"]
            elif is_s:
                fill, strokec = col["start_fill"], col["start_stroke"]
            else:
                fill, strokec = col["plain_fill"], col["stroke"]
            if s in self.newstates:
                fill = col["new_fill"]
            sw = 2.0
            if s in self.highlight:
                strokec, sw = col["hl"], 3.0

            def shape_el(rr, fillc, stroke, swd):
                if hs < 0.5:
                    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="{fillc}" stroke="{stroke}" stroke-width="{swd}"/>'
                return (f'<rect x="{x-hs-rr:.1f}" y="{y-rr:.1f}" width="{2*(hs+rr):.1f}" height="{2*rr:.1f}" rx="{rr:.1f}" '
                        f'fill="{fillc}" stroke="{stroke}" stroke-width="{swd}"/>')

            st_svg.append(shape_el(r, fill, strokec, sw))
            if is_f:
                st_svg.append(shape_el(r - 4.2, "none", strokec, 1.5))
            lab = self.labels.get(s, s)
            st_svg.append(f'<text x="{x:.1f}" y="{y:.1f}" class="sn" text-anchor="middle" dominant-baseline="central" '
                          f'fill="{col["dead_stroke"] if is_d else col["text"]}">{svg_text_parts(lab, self.font)}</text>')
            grow(x, y, hs + r + 2, r + 2)

        for ex in self.extra:
            els.append(ex)
        for (x, y, text, color, size, weight, anchor, family) in self.notes:
            w = len(text) * size * 0.55
            if anchor == "middle":
                grow(x, y, w / 2 + 2, size * 0.7)
            elif anchor == "start":
                grow(x, y, 0, size * 0.7); grow(x + w, y, 2, size * 0.7)
            else:
                grow(x, y, 0, size * 0.7); grow(x - w, y, 2, size * 0.7)
            labels_svg.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" dominant-baseline="central" '
                              f'font-family="{family}" font-weight="{weight}" font-size="{size}" fill="{color}">{html.escape(text)}</text>')

        pad = 8
        x0, y0, x1, y1 = bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad
        W, H = x1 - x0, y1 - y0
        dispw = W * scale
        if maxw and dispw > maxw:
            dispw = maxw
        defs = (
            '<defs>'
            f'<marker id="arr{uid}" viewBox="0 0 10 10" refX="9.2" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 L2.6,5 z" fill="{col["edge"]}"/></marker>'
            f'<marker id="arrE{uid}" viewBox="0 0 10 10" refX="9.2" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 L2.6,5 z" fill="{col["eps"]}"/></marker>'
            f'<marker id="arrH{uid}" viewBox="0 0 10 10" refX="9.2" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 L2.6,5 z" fill="{col["hl"]}"/></marker>'
            f'<marker id="arrS{uid}" viewBox="0 0 10 10" refX="9.2" refY="5" markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 L2.6,5 z" fill="{col["start_stroke"]}"/></marker>'
            '</defs>')
        svg = (f'<svg class="fa {self.svgclass}" xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {W:.1f} {H:.1f}" '
               f'width="{dispw:.0f}" height="{H*dispw/W:.0f}">' + defs + "".join(els) + "".join(st_svg)
               + "".join(labels_svg) + "</svg>")
        cap = f'<figcaption>{caption}</figcaption>' if caption else ""
        return f'<figure class="fa-fig">{svg}{cap}</figure>'


# --------------------------------------------------------------------------
# HTML helpers for tables
# --------------------------------------------------------------------------


def sname(q):
    """HTML for a state name: q0 -> q<sub>0</sub>."""
    out = []
    for t, sub in state_label_parts(str(q)):
        out.append(f"<sub>{html.escape(t)}</sub>" if sub else html.escape(t))
    return "".join(out)


def set_html(S, order=None, empty="∅"):
    if not S:
        return f'<span class="dead">{empty}</span>'
    items = sorted(S, key=(lambda q: order.index(q)) if order else str)
    return "{" + ", ".join(sname(q) for q in items) + "}"


def trans_table(states, sigma, cell, start, finals, dead=(), cls="tt", head="δ", rowlabel=None, eps_col=False,
                highlight_rows=()):
    sym_head = "".join(
        f'<th class="{"eps" if a == EPS else ""}">{html.escape(a)}</th>' for a in sigma)
    rows = []
    for q in states:
        mark = ""
        if q == start:
            mark += '<span class="mk-s">→</span>'
        if q in finals:
            mark += '<span class="mk-f">*</span>'
        rl = rowlabel(q) if rowlabel else sname(q)
        rcls = []
        if q in dead:
            rcls.append("deadrow")
        if q in highlight_rows:
            rcls.append("hlrow")
        cells = "".join(f'<td class="{"eps" if a == EPS else ""}">{cell(q, a)}</td>' for a in sigma)
        rows.append(f'<tr class="{" ".join(rcls)}"><th class="st">{mark}{rl}</th>{cells}</tr>')
    return (f'<table class="{cls}"><thead><tr><th class="corner">{head}</th>{sym_head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')
