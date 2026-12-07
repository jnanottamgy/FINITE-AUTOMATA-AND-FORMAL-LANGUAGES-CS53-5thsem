"""Unit 5 figures: Turing machines (aⁿbⁿ, aⁿbⁿcⁿ, multitrack adder) and the 7 TM variants. All simulated."""
import html
import itertools

from fa import Diagram
from tm import TM, check as tm_check, id_html, qhtml
from trees import cells_svg, svg_wrap, box, text, arrow

STATES_AB = ["q0", "q1", "q2", "q3", "q4"]
D_AB = {("q0", "a"): ("q1", "X", "R"),
        ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "b"): ("q2", "Y", "L"),
        ("q2", "a"): ("q2", "a", "L"), ("q2", "Y"): ("q2", "Y", "L"), ("q2", "X"): ("q0", "X", "R"),
        ("q0", "Y"): ("q3", "Y", "R"),
        ("q3", "Y"): ("q3", "Y", "R"), ("q3", "B"): ("q4", "B", "R")}
TM_AB = TM(D_AB, "q0", finals={"q4"})
tm_check(TM_AB, "ab", 10, lambda w: len(w) >= 2 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "TM anbn")

STATES_ABC = ["q0", "q1", "q2", "q3", "q4", "q5"]
D_ABC = {("q0", "a"): ("q1", "X", "R"),
         ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "b"): ("q2", "Y", "R"),
         ("q2", "b"): ("q2", "b", "R"), ("q2", "Z"): ("q2", "Z", "R"), ("q2", "c"): ("q3", "Z", "L"),
         ("q3", "Z"): ("q3", "Z", "L"), ("q3", "b"): ("q3", "b", "L"), ("q3", "Y"): ("q3", "Y", "L"),
         ("q3", "a"): ("q3", "a", "L"), ("q3", "X"): ("q0", "X", "R"),
         ("q0", "Y"): ("q4", "Y", "R"),
         ("q4", "Y"): ("q4", "Y", "R"), ("q4", "Z"): ("q4", "Z", "R"), ("q4", "B"): ("q5", "B", "R")}
TM_ABC = TM(D_ABC, "q0", finals={"q5"})
tm_check(TM_ABC, "abc", 9, lambda w: len(w) >= 3 and len(w) % 3 == 0 and
         w == "a" * (len(w) // 3) + "b" * (len(w) // 3) + "c" * (len(w) // 3), "TM anbncn")


def ttable(delta, states, symbols, finals):
    head = "".join(f"<th>{html.escape(s)}</th>" for s in symbols)
    rows = []
    for q in states:
        cells = []
        for X in symbols:
            if (q, X) in delta:
                p, Y, D = delta[(q, X)]
                cells.append(f"<td>({qhtml(p)}, {html.escape(Y)}, {D})</td>")
            else:
                cells.append("<td class='mt0'>–</td>")
        mark = ('<span class="mk-s">→</span>' if q == "q0" else "") + ('<span class="mk-f">*</span>' if q in finals else "")
        rows.append(f"<tr><th class='st'>{mark}{qhtml(q)}</th>{''.join(cells)}</tr>")
    return (f"<table class='tt tmt'><thead><tr><th class='corner'>δ</th>{head}</tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


def id_list(tm, w, cols=2):
    acc, ids, steps = tm.run(w)
    items = []
    for i, idt in enumerate(ids):
        pre = "" if i == 0 else "⊢ "
        items.append(f"<li><span class='idn'>{i}</span>{pre}{id_html(idt)}</li>")
    verdict = ("<span class='verdict ok'>ACCEPT ✓</span> halts in a final state"
               if acc else "<span class='verdict no'>REJECT ✗</span> halts (no move) in a non-final state")
    return (f"<ol class='idl c{cols}'>{''.join(items)}</ol><p class='small'>{verdict} after {len(steps)} moves.</p>")


def rounds_fig(tm, w, title_states=True):
    """Tape snapshot at the start of each round (every time the machine is in q0) and at the end."""
    acc, ids, steps = tm.run(w)
    snaps = [(i, idt) for i, idt in enumerate(ids) if idt[1] == "q0"]
    snaps.append((len(ids) - 1, ids[-1]))
    body = []
    y = 10
    for k, (i, (left, q, right)) in enumerate(snaps):
        cells = left + right
        while len(cells) < len(w) + 1:
            cells.append("B")
        cells = cells[: max(len(w) + 1, len(left) + 1)]
        label = f"round {k + 1}" if k < len(snaps) - 1 else ("accept" if acc else "reject")
        s, wdt = cells_svg(110, y, cells, cw=32, ch=30, head=len(left), state=None, dots=False,
                           label=label)
        body.append(s)
        body.append(text(110 + len(cells) * 32 + 16, y + 15, f"state {qhtml(q).replace('<sub>', '').replace('</sub>', '')}",
                         11, "#ea580c", 800, "start"))
        y += 62
    W = 110 + (len(w) + 1) * 32 + 110
    return svg_wrap("".join(body), W, y, caption="Tape at the start of every round (head ▲). Each round crosses off one "
                                                "symbol from every block.")


# ---------------------------------------------------------------- a^n b^n

def u5_ab_table():
    return ttable(D_AB, STATES_AB, ["a", "b", "X", "Y", "B"], {"q4"})


def u5_ab_diag():
    d = Diagram({"q0": (0, 0), "q1": (250, 0), "q2": (250, 175), "q3": (0, 175), "q4": (0, 330)},
                start="q0", finals={"q4"}, R=22)
    d.edge("q0", "q1", ["a / X, R"])
    d.edge("q1", "q1", ["a / a, R", "Y / Y, R"], loop=-90, size=42)
    d.edge("q1", "q2", ["b / Y, L"], side=1)
    d.edge("q2", "q2", ["a / a, L", "Y / Y, L"], loop=0, size=42)
    d.edge("q2", "q0", ["X / X, R"], side=1, lpos=0.55)
    d.edge("q0", "q3", ["Y / Y, R"], side=-1)
    d.edge("q3", "q3", ["Y / Y, R"], loop=180, size=40)
    d.edge("q3", "q4", ["B / B, R"], side=-1)
    return d.render(caption="Transition diagram. Label “X / Y, D”: reading X, write Y and move D (L or R).")


def u5_ab_ids():
    return id_list(TM_AB, "aaabbb")


def u5_ab_rounds():
    return rounds_fig(TM_AB, "aaabbb")


def u5_ab_reject():
    return id_list(TM_AB, "aab", cols=1)


# ---------------------------------------------------------------- a^n b^n c^n

def u5_abc_table():
    return ttable(D_ABC, STATES_ABC, ["a", "b", "c", "X", "Y", "Z", "B"], {"q5"})


def u5_abc_diag():
    d = Diagram({"q0": (0, 0), "q1": (240, 0), "q2": (480, 0), "q3": (240, 190), "q4": (0, 190), "q5": (0, 340)},
                start="q0", finals={"q5"}, R=22)
    d.edge("q0", "q1", ["a / X, R"])
    d.edge("q1", "q1", ["a / a, R", "Y / Y, R"], loop=-90, size=42)
    d.edge("q1", "q2", ["b / Y, R"])
    d.edge("q2", "q2", ["b / b, R", "Z / Z, R"], loop=-90, size=42)
    d.edge("q2", "q3", ["c / Z, L"], side=1)
    d.edge("q3", "q3", ["Z / Z, L", "b / b, L", "Y / Y, L", "a / a, L"], loop=90, size=44)
    d.edge("q3", "q0", ["X / X, R"], side=1)
    d.edge("q0", "q4", ["Y / Y, R"], side=-1)
    d.edge("q4", "q4", ["Y / Y, R", "Z / Z, R"], loop=180, size=42)
    d.edge("q4", "q5", ["B / B, R"], side=-1)
    return d.render(caption="Transition diagram for aⁿbⁿcⁿ.")


def u5_abc_ids():
    return id_list(TM_ABC, "aabbcc")


def u5_abc_rounds():
    return rounds_fig(TM_ABC, "aabbcc")


def u5_abc_reject():
    return id_list(TM_ABC, "aabc", cols=1)


# ---------------------------------------------------------------- model figure

def u5_tm_model():
    b = []
    s, _ = cells_svg(70, 30, ["B", "a", "a", "b", "b", "B", "B"], head=1, dots=True)
    b.append(s)
    b.append(text(70 + 3.5 * 34, 14, "infinite tape: read AND write, move left AND right", 11, "#64748b", 700))
    b.append(box(140, 118, 200, 70, "Finite control", "current state q", "#0f766e", "#f0fdfa"))
    b.append(f'<path d="M{70 + 34 + 17},{82} L{240},{116}" stroke="#ea580c" stroke-width="2.4" stroke-dasharray="5 3"/>')
    b.append(text(400, 132, "each move:", 12, "#0f766e", 800, "start"))
    b.append(text(400, 150, "① read the symbol under the head", 11, "#334155", 600, "start"))
    b.append(text(400, 166, "② write a symbol, ③ move L or R", 11, "#334155", 600, "start"))
    b.append(text(400, 182, "④ change state", 11, "#334155", 600, "start"))
    return svg_wrap("".join(b), 620, 210, caption="A Turing machine: a finite control plus a tape it can read, write and "
                                                 "move along in both directions.")


# ---------------------------------------------------------------- multitrack adder

def _add_delta():
    d = {}
    for x, y in itertools.product("01", repeat=2):
        d[("s", (x, y, "B"))] = ("s", (x, y, "B"), "R")
        for c in (0, 1):
            t = int(x) + int(y) + c
            d[(f"c{c}", (x, y, "B"))] = (f"c{t // 2}", (x, y, str(t % 2)), "L")
    d[("s", ("B", "B", "B"))] = ("c0", ("B", "B", "B"), "L")
    d[("c0", ("B", "B", "B"))] = ("f", ("B", "B", "B"), "R")
    d[("c1", ("B", "B", "B"))] = ("f", ("B", "B", "1"), "R")
    return d


D_ADD = _add_delta()


def run_adder(xs, ys, keep=False):
    BL = ("B", "B", "B")
    tape = {i: (a, b, "B") for i, (a, b) in enumerate(zip(xs, ys))}
    q, h = "s", 0
    snaps = []
    for _ in range(200):
        if keep:
            snaps.append((dict(tape), q, h))
        if q == "f":
            break
        X = tape.get(h, BL)
        p, Y, D = D_ADD[(q, X)]
        tape[h] = Y
        h += 1 if D == "R" else -1
        q = p
    lo = min(list(tape) + [h])
    hi = max(list(tape) + [h])
    res = "".join(tape.get(i, BL)[2] for i in range(lo, hi + 1)).replace("B", "")
    return res, snaps


for _a, _b in itertools.product(range(8), repeat=2):
    _x, _y = format(_a, "03b"), format(_b, "03b")
    _r, _ = run_adder(_x, _y)
    assert int(_r, 2) == _a + _b, (_x, _y, _r)


def u5_add_table():
    rows = []
    for c in (0, 1):
        for x, y in itertools.product("01", repeat=2):
            t = int(x) + int(y) + c
            rows.append(f"<tr><td>{qhtml('c' + str(c))}</td><td>[{x}, {y}, B]</td><td>{qhtml('c' + str(t // 2))}</td>"
                        f"<td>[{x}, {y}, <b>{t % 2}</b>]</td><td>L</td></tr>")
    rows.append(f"<tr><td>{qhtml('c0')}</td><td>[B, B, B]</td><td>f</td><td>[B, B, B]</td><td>R</td></tr>")
    rows.append(f"<tr><td>{qhtml('c1')}</td><td>[B, B, B]</td><td>f</td><td>[B, B, <b>1</b>]</td><td>R</td></tr>")
    return ("<table class='grid c'><thead><tr><th>state</th><th>reads [t₁, t₂, t₃]</th><th>new state</th>"
            "<th>writes</th><th>move</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")


def _track_cells(x, y, cols, head=None, cw=34, rh=26, state=None, labels=("x", "y", "sum")):
    out = []
    n = len(cols)
    for r in range(3):
        out.append(text(x - 12, y + r * rh + rh / 2, labels[r], 11, "#475569", 800, "end"))
    for i, col in enumerate(cols):
        cx = x + i * cw
        for r in range(3):
            s = col[r]
            fill = "#fef3c7" if (head == i) else ("#f8fafc" if r == 2 else "#ffffff")
            out.append(f'<rect x="{cx}" y="{y + r * rh}" width="{cw}" height="{rh}" fill="{fill}" stroke="#334155" stroke-width="1.3"/>')
            col_ = "#94a3b8" if s == "B" else ("#0f766e" if r == 2 else "#0f172a")
            out.append(text(cx + cw / 2, y + r * rh + rh / 2, s, 14, col_, 800, family="JetBrains Mono"))
    out.append(f'<rect x="{x}" y="{y}" width="{n * cw}" height="{3 * rh}" fill="none" stroke="#0f172a" stroke-width="2"/>')
    if head is not None:
        hx = x + head * cw + cw / 2
        out.append(f'<path d="M{hx},{y + 3 * rh + 4} l-7,12 h14 z" fill="#ea580c"/>')
        if state:
            out.append(text(hx, y + 3 * rh + 26, state, 12, "#ea580c", 800))
    return "".join(out)


def u5_add_steps():
    xs, ys = "101", "011"
    res, snaps = run_adder(xs, ys, keep=True)
    assert res == "1000"
    keep = [s for s in snaps if s[1] != "s" or s[2] == 0]
    body = []
    y = 10
    BL = ("B", "B", "B")
    for tape, q, h in keep:
        cols = [tape.get(i, BL) for i in range(-1, 4)]
        body.append(_track_cells(80, y, cols, head=h + 1, state=qhtml(q).replace("<sub>", "").replace("</sub>", "")))
        body.append(text(270, y + 39, {"s": "seek the right end", "c0": "carry 0", "c1": "carry 1", "f": "done ✓"}[q],
                         12, "#0f766e", 800, "start"))
        y += 118
    return svg_wrap("".join(body), 430, y, caption="5 + 3 = 8: 101 + 011 = 1000. The carry is stored in the STATE "
                                                  "(c₀ or c₁), and the answer is written on track 3.")


# ---------------------------------------------------------------- the 7 variants

def u5_v_twoway():
    s, _ = cells_svg(60, 20, ["B", "B", "a", "b", "b", "B", "B"], head=2, dots=True)
    b = s + text(60 + 3.5 * 34, 8, "no left end: blanks forever in BOTH directions", 11, "#64748b", 700)
    b += text(30, 37, "◀ ∞", 12, "#0f766e", 800) + text(60 + 7 * 34 + 32, 37, "∞ ▶", 12, "#0f766e", 800)
    return svg_wrap(b, 360, 90)


def u5_v_multitape():
    b = []
    tapes = [["a", "b", "b", "a", "B"], ["X", "Y", "B", "B", "B"], ["1", "0", "1", "B", "B"]]
    heads = [1, 2, 0]
    for k, (t, hd) in enumerate(zip(tapes, heads)):
        s, _ = cells_svg(90, 10 + k * 64, t, head=hd, dots=True, label=f"tape {k + 1}")
        b.append(s)
    b.append(box(330, 70, 120, 56, "Control", "one state", "#0f766e", "#f0fdfa"))
    for k, hd in enumerate(heads):
        hx = 90 + hd * 34 + 17
        b.append(f'<path d="M{hx},{10 + k * 64 + 50} C{hx + 60},{10 + k * 64 + 60} 300,{98} 328,{98}" stroke="#94a3b8" '
                 f'stroke-width="1.4" fill="none" stroke-dasharray="3 3"/>')
    return svg_wrap("".join(b), 470, 210)


def u5_v_ntm():
    b = []
    b.append(box(10, 60, 120, 44, "ID₀", None, "#0f766e", "#f0fdfa"))
    for k, y in enumerate([10, 110]):
        b.append(box(190, y, 110, 40, f"ID₁{'ab'[k]}", None, "#7c3aed", "#f5f3ff"))
        b.append(arrow(132, 82, 186, y + 20, "#7c3aed"))
    for k, (y0, y1, ok) in enumerate([(30, 0, False), (30, 50, True), (130, 110, False), (130, 160, False)]):
        col = "#16a34a" if ok else "#94a3b8"
        b.append(box(360, y1 - 2, 110, 36, "accept ✓" if ok else "…", None, col, "#f0fdf4" if ok else "#f8fafc"))
        b.append(arrow(302, y0, 356, y1 + 16, col))
    b.append(text(240, 196, "δ(q, X) = {(p₁, Y₁, D₁), (p₂, Y₂, D₂), …}: a set of choices", 11, "#475569", 700))
    return svg_wrap("".join(b), 490, 210)


def u5_v_offline():
    b = []
    s, _ = cells_svg(110, 12, ["¢", "a", "b", "b", "a", "$"], head=2, dots=False, label="input (read-only) 🔒")
    b.append(s)
    s, _ = cells_svg(110, 96, ["X", "1", "0", "B", "B", "B"], head=1, dots=True, label="work tape (read/write)")
    b.append(s)
    b.append(box(360, 50, 110, 56, "Control", None, "#0f766e", "#f0fdfa"))
    return svg_wrap("".join(b), 490, 175)


def u5_v_2d():
    b = []
    grid = [["B", "a", "b", "B"], ["a", "1", "0", "b"], ["B", "b", "a", "B"]]
    for r, row in enumerate(grid):
        for c, s in enumerate(row):
            x, y = 40 + c * 40, 20 + r * 40
            fill = "#fef3c7" if (r, c) == (1, 1) else "#fff"
            b.append(f'<rect x="{x}" y="{y}" width="40" height="40" fill="{fill}" stroke="#334155" stroke-width="1.4"/>')
            b.append(text(x + 20, y + 20, s, 15, "#94a3b8" if s == "B" else "#0f172a", 800, family="JetBrains Mono"))
    cx, cy = 40 + 1 * 40 + 20, 20 + 1 * 40 + 20
    for dx, dy, t in [(0, -1, "U"), (0, 1, "D"), (-1, 0, "L"), (1, 0, "R")]:
        b.append(arrow(cx + dx * 12, cy + dy * 12, cx + dx * 34, cy + dy * 34, "#ea580c", 2.4))
    b.append(text(260, 50, "head moves", 12, "#ea580c", 800, "start"))
    b.append(text(260, 68, "Up, Down, Left, Right", 12, "#ea580c", 800, "start"))
    b.append(text(260, 98, "tape = a 2-D grid,", 11, "#475569", 700, "start"))
    b.append(text(260, 114, "infinite in all directions", 11, "#475569", 700, "start"))
    return svg_wrap("".join(b), 420, 150)


def u5_v_multihead():
    s, _ = cells_svg(40, 16, ["a", "a", "b", "b", "a", "a", "B"], head=0, state="head 1", dots=True, head_col="#ea580c")
    hx = 40 + 5 * 34 + 17
    s += f'<path d="M{hx},{16 + 34 + 4} l-7,12 h14 z" fill="#7c3aed"/>'
    s += text(hx, 16 + 34 + 28, "head 2", 13, "#7c3aed", 800, family="Inter")
    return svg_wrap(s, 320, 90)


def u5_v_multitrack():
    b = []
    tracks = [["a", "a", "b", "b", "B"], ["✓", "", "✓", "", ""], ["0", "1", "1", "0", "B"]]
    cw, rh = 36, 28
    for r, tr in enumerate(tracks):
        b.append(text(60, 14 + r * rh + rh / 2, f"track {r + 1}", 11, "#475569", 800, "end"))
        for c, s in enumerate(tr):
            x, y = 70 + c * cw, 14 + r * rh
            fill = "#fef3c7" if c == 1 else "#fff"
            b.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{rh}" fill="{fill}" stroke="#334155" stroke-width="1.3"/>')
            if s:
                b.append(text(x + cw / 2, y + rh / 2, s, 14, "#16a34a" if s == "✓" else ("#94a3b8" if s == "B" else "#0f172a"),
                              800, family="JetBrains Mono"))
    b.append(f'<rect x="70" y="14" width="{5 * cw}" height="{3 * rh}" fill="none" stroke="#0f172a" stroke-width="2"/>')
    b.append(f'<rect x="{70 + cw}" y="14" width="{cw}" height="{3 * rh}" fill="none" stroke="#ea580c" stroke-width="2.6"/>')
    hx = 70 + cw + cw / 2
    b.append(f'<path d="M{hx},{14 + 3 * rh + 4} l-7,12 h14 z" fill="#ea580c"/>')
    b.append(text(hx + 70, 14 + 3 * rh + 14, "one head reads the whole column [a, ␣, 1]", 11, "#ea580c", 800, "start"))
    return svg_wrap("".join(b), 520, 130)


__all__ = [n for n in dir() if n.startswith("u5_")]
