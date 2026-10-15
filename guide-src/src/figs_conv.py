"""Chapters 8–10: NFA→DFA, ε-NFA→DFA, minimisation. Every table is computed, every result verified."""
import itertools

from fa import (Diagram, EPS, check_lang, dfa_accepts, dfa_from_subsets, eclose, move, nfa_accepts,
                partition_refinement, reachable, sname, set_html, subset_construction, table_filling, trans_table)
from figs_dfa import mk_dfa, trace as dfa_trace
from figs_nfa import mk_nfa, nfa_table, N01, eclose_table, EABC, DEC, sets_trace

L = 11
LETTERS = "ABCDEFGHIJKLMNOP"


def set_label(S, order):
    if not S:
        return "∅"
    return "{" + ",".join(sorted(S, key=order.index)) + "}"


def name_map(sc):
    names = {}
    k = 0
    for S in sc["order"]:
        names[S] = LETTERS[k]
        k += 1
    return names


def verify_sc(nfa, sc, eps, what, sigma=None, maxlen=L):
    dfa = dfa_from_subsets(sc, nfa["sigma"])
    check_lang(sigma or nfa["sigma"], maxlen, lambda w: dfa_accepts(dfa, w), lambda w: nfa_accepts(nfa, w, eps), what)
    return dfa


def lazy_table(nfa, sc, eps=False, names=None, show_move=False):
    order = nfa["states"]
    seen = {sc["start"]}
    head = "".join(f"<th>{a}</th>" for a in nfa["sigma"])
    rows = []
    for S, row in sc["rows"]:
        mark = ""
        if S == sc["start"]:
            mark += '<span class="mk-s">→</span>'
        if S in sc["finals"]:
            mark += '<span class="mk-f">*</span>'
        nm = f'<span class="ren">{names[S]}</span>' if names else ""
        cells = []
        for a in nfa["sigma"]:
            m, T = row[a]
            badge = ""
            if T not in seen:
                seen.add(T)
                badge = '<span class="newb">NEW</span>'
            res = set_html(T, order)
            if show_move:
                cell = f'<span class="mv">{set_html(m, order)} ⇒</span> <span class="cellres">{res}</span>{badge}'
            else:
                cell = f'<span class="cellres">{res}</span>{badge}'
            cells.append(f"<td>{cell}</td>")
        cls = ' class="deadrow"' if not S else ""
        rows.append(f'<tr{cls}><th class="st">{mark}{nm}{set_html(S, order)}</th>{"".join(cells)}</tr>')
    return (f'<table class="tt"><thead><tr><th class="corner">DFA state</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


def renamed_table(nfa, sc, names):
    states = [names[S] for S in sc["order"]]
    inv = {names[S]: S for S in sc["order"]}
    dead = {names[S] for S in sc["order"] if not S}
    finals = {names[S] for S in sc["finals"]}
    rowmap = {S: row for S, row in sc["rows"]}

    def cell(q, a):
        return names[rowmap[inv[q]][a][1]]
    return trans_table(states, nfa["sigma"], cell, names[sc["start"]], finals, dead=dead)


def mapping_list(nfa, sc, names):
    order = nfa["states"]
    items = []
    for S in sc["order"]:
        cls = "blk f" if S in sc["finals"] else "blk"
        items.append(f'<span class="{cls}">{names[S]} = {set_html(S, order)}</span>')
    return '<div class="center">' + "".join(items) + "</div>"


def sc_diagram(nfa, sc, pos, edges_opts=None, use_names=None, caption=None, R=21):
    order = nfa["states"]
    lab = {}
    keyof = {}
    for S in sc["order"]:
        k = use_names[S] if use_names else set_label(S, order)
        keyof[S] = k
        lab[k] = k
    states = {keyof[S]: pos[keyof[S]] for S in sc["order"]}
    finals = {keyof[S] for S in sc["finals"]}
    dead = {keyof[S] for S in sc["order"] if not S}
    d = Diagram(states, start=keyof[sc["start"]], finals=finals, dead=dead, R=R)
    # merge parallel symbols
    merged = {}
    for S, row in sc["rows"]:
        for a in nfa["sigma"]:
            T = row[a][1]
            merged.setdefault((keyof[S], keyof[T]), []).append(a)
    opts = edges_opts or {}
    for (s, t), syms in merged.items():
        o = dict(opts.get((s, t), {}))
        if s == t and "loop" not in o:
            o["loop"] = -90
        d.edge(s, t, ", ".join(syms), **o)
    return d.render(caption=caption)


def full_subset_table(nfa):
    order = nfa["states"]
    sc = subset_construction(nfa)
    reach = set(sc["order"])
    subsets = []
    for k in range(len(order) + 1):
        for c in itertools.combinations(order, k):
            subsets.append(frozenset(c))
    rows = []
    for S in subsets:
        mark = ""
        if S == frozenset({nfa["start"]}):
            mark += '<span class="mk-s">→</span>'
        if S & nfa["finals"]:
            mark += '<span class="mk-f">*</span>'
        cells = "".join(f"<td>{set_html(move(nfa['delta'], S, a), order)}</td>" for a in nfa["sigma"])
        cls = "" if S in reach else ' class="unreach"'
        rows.append(f'<tr{cls}><th class="st">{mark}{set_html(S, order)}</th>{cells}</tr>')
    head = "".join(f"<th>{a}</th>" for a in nfa["sigma"])
    return (f'<table class="tt"><thead><tr><th class="corner">subset</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


# ======================================================== Chapter 8 examples

SC01 = subset_construction(N01)
D01 = verify_sc(N01, SC01, False, "ex1 ends01")
NM01 = name_map(SC01)


def c8_ex1_full():
    return full_subset_table(N01)


def c8_ex1_lazy():
    return lazy_table(N01, SC01, names=NM01)


def c8_ex1_renamed():
    return renamed_table(N01, SC01, NM01)


def c8_ex1_diagram():
    pos = {"{q0}": (0, 0), "{q0,q1}": (190, 0), "{q0,q2}": (380, 0)}
    opts = {("{q0,q1}", "{q0,q2}"): dict(bend=0.2), ("{q0,q2}", "{q0,q1}"): dict(bend=0.2),
            ("{q0,q2}", "{q0}"): dict(bend=0.42)}
    return sc_diagram(N01, SC01, pos, opts, caption="The DFA. Each state is a set of NFA states. "
                                                    "It is the same machine as the DFA in Chapter 7 (A, B, C).")


def c8_ex1_check():
    return sets_trace(N01, "00101") + dfa_trace(
        mk_dfa({NM01[S]: [NM01[r[a][1]] for a in N01["sigma"]] for S, r in SC01["rows"]},
               NM01[SC01["start"]], {NM01[S] for S in SC01["finals"]}, N01["sigma"]), "00101", "DFA on “00101”")


NSAB = mk_nfa({"q0": [{"q1"}, set()], "q1": [{"q1"}, {"q1", "q2"}], "q2": [set(), set()]}, "q0", {"q2"}, "ab")
check_lang("ab", L, lambda w: nfa_accepts(NSAB, w), lambda w: len(w) >= 2 and w[0] == "a" and w[-1] == "b", "sab")
SCSAB = subset_construction(NSAB)
DSAB = verify_sc(NSAB, SCSAB, False, "ex2 starts a ends b")
NMSAB = name_map(SCSAB)


def c8_ex2_nfa():
    d = Diagram({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, start="q0", finals={"q2"})
    d.edge("q0", "q1", "a")
    d.edge("q1", "q1", "a, b", loop=-90)
    d.edge("q1", "q2", "b")
    return d.render(caption="NFA: strings that start with a and end with b.")


def c8_ex2_nfa_table():
    return nfa_table(NSAB)


def c8_ex2_lazy():
    return lazy_table(NSAB, SCSAB, names=NMSAB)


def c8_ex2_diagram():
    pos = {"{q0}": (0, 0), "{q1}": (170, 0), "{q1,q2}": (350, 0), "∅": (0, 125)}
    opts = {("{q1}", "{q1,q2}"): dict(bend=0.2), ("{q1,q2}", "{q1}"): dict(bend=0.2),
            ("{q0}", "∅"): dict(side=-1), ("∅", "∅"): dict(loop=0), ("{q1,q2}", "{q1,q2}"): dict(loop=0)}
    return sc_diagram(NSAB, SCSAB, pos, opts, caption="The DFA. The empty set ∅ shows up as a state: it is the dead state.")


def c8_ex2_renamed():
    return renamed_table(NSAB, SCSAB, NMSAB)


N231 = mk_nfa({"p": [{"p", "q"}, {"p"}], "q": [{"r"}, {"r"}], "r": [{"s"}, set()], "s": [{"s"}, {"s"}]}, "p", {"s"}, "01")
SC231 = subset_construction(N231)
D231 = verify_sc(N231, SC231, False, "HMU 2.3.1")
NM231 = name_map(SC231)
check_lang("01", L, lambda w: nfa_accepts(N231, w), lambda w: any(w[i:i + 3] in ("000", "010") for i in range(len(w))),
           "2.3.1 language")


def c8_ex3_nfa_table():
    return nfa_table(N231)


def c8_ex3_nfa():
    d = Diagram({"p": (0, 0), "q": (150, 0), "r": (300, 0), "s": (450, 0)}, start="p", finals={"s"})
    d.edge("p", "p", "0, 1", loop=-90)
    d.edge("p", "q", "0")
    d.edge("q", "r", "0, 1")
    d.edge("r", "s", "0")
    d.edge("s", "s", "0, 1", loop=-90)
    return d.render(caption="NFA of Hopcroft Exercise 2.3.1.")


def c8_ex3_lazy():
    return lazy_table(N231, SC231, names=NM231)


def c8_ex3_renamed():
    return renamed_table(N231, SC231, NM231)


def c8_ex3_map():
    return mapping_list(N231, SC231, NM231)


def c8_ex3_diagram():
    pos = {"A": (0, 75), "B": (140, 0), "C": (290, 0), "E": (440, 0), "D": (140, 160), "F": (440, 160),
           "G": (590, 80), "H": (590, 240)}
    opts = {("F", "G"): dict(bend=0.2), ("G", "F"): dict(bend=0.2), ("A", "A"): dict(loop=180),
            ("E", "E"): dict(loop=-90), ("H", "H"): dict(loop=0), ("D", "A"): dict(side=-1)}
    return sc_diagram(N231, SC231, pos, opts, use_names=NM231,
                      caption="The 8-state DFA (A–H as in the mapping above). Green states contain s.")


# ======================================================== Chapter 9 examples

SCABC = subset_construction(EABC, eps=True)
DABC = verify_sc(EABC, SCABC, True, "abc", maxlen=9)
NMABC = name_map(SCABC)


def c9_ex1_lazy():
    return lazy_table(EABC, SCABC, eps=True, names=NMABC, show_move=True)


def c9_ex1_diagram():
    pos = {"{q0,q1,q2}": (0, 0), "{q1,q2}": (200, 0), "{q2}": (380, 0), "∅": (200, 125)}
    opts = {("{q0,q1,q2}", "{q2}"): dict(bend=0.42), ("{q0,q1,q2}", "∅"): dict(side=-1),
            ("∅", "∅"): dict(loop=0), ("{q2}", "∅"): dict(side=1)}
    return sc_diagram(EABC, SCABC, pos, opts, caption="DFA for a*b*c*. Three green states and the dead state ∅.")


def c9_ex1_renamed():
    return renamed_table(EABC, SCABC, NMABC)


E251 = mk_nfa({"p": [set(), {"p"}, {"q"}, {"r"}], "q": [{"p"}, {"q"}, {"r"}, set()], "r": [{"q"}, {"r"}, set(), {"p"}]},
              "p", {"r"}, [EPS, "a", "b", "c"])
SC251 = subset_construction(E251, eps=True)
D251 = verify_sc(E251, SC251, True, "2.5.1", maxlen=8)
NM251 = name_map(SC251)
ACC251 = [w for n in range(4) for w in map("".join, itertools.product("abc", repeat=n)) if nfa_accepts(E251, w, True)]
check_lang("abc", 8, lambda w: nfa_accepts(E251, w, True), lambda w: "c" in w or w.count("b") >= 2, "2.5.1 char")


def c9_ex2_nfa():
    d = Diagram({"p": (0, 0), "q": (210, 0), "r": (105, 150)}, start="p", finals={"r"})
    d.edge("p", "p", "a", loop=-90)
    d.edge("q", "q", "a", loop=-90)
    d.edge("r", "r", "a", loop=90)
    d.edge("p", "q", "b", bend=0.18)
    d.edge("q", "p", EPS, bend=0.18)
    d.edge("q", "r", "b", bend=0.18)
    d.edge("r", "q", EPS, bend=0.18)
    d.edge("p", "r", "c", bend=0.18)
    d.edge("r", "p", "c", bend=0.18)
    return d.render(caption="ε-NFA of Hopcroft Exercise 2.5.1.")


def c9_ex2_table():
    return nfa_table(E251)


def c9_ex2_eclose():
    return eclose_table(E251)


def c9_ex2_lazy():
    return lazy_table(E251, SC251, eps=True, names=NM251, show_move=True)


def c9_ex2_diagram():
    pos = {"{p}": (0, 0), "{p,q}": (200, 0), "{p,q,r}": (400, 0)}
    opts = {("{p}", "{p,q,r}"): dict(bend=-0.3)}
    return sc_diagram(E251, SC251, pos, opts, caption="DFA for Exercise 2.5.1.")


def c9_ex2_short():
    short = [w for w in ACC251]
    return ", ".join(f"<code>{w}</code>" for w in short)


def c9_ex2_count():
    return str(len(ACC251))


E252 = mk_nfa({"p": [{"q", "r"}, set(), {"q"}, {"r"}], "q": [set(), {"p"}, {"r"}, {"p", "q"}], "r": [set(), set(), set(), set()]},
              "p", {"r"}, [EPS, "a", "b", "c"])
SC252 = subset_construction(E252, eps=True)
D252 = verify_sc(E252, SC252, True, "2.5.2", maxlen=8)
NM252 = name_map(SC252)


def c9_ex3_nfa():
    d = Diagram({"p": (0, 0), "q": (200, 0), "r": (100, 140)}, start="p", finals={"r"})
    d.edge("p", "q", "ε, b", bend=0.2)
    d.edge("q", "p", "a, c", bend=0.2)
    d.edge("q", "q", "c", loop=-90)
    d.edge("p", "r", "ε, c", side=-1)
    d.edge("q", "r", "b", side=1)
    return d.render(caption="ε-NFA of Hopcroft Exercise 2.5.2.")


def c9_ex3_table():
    return nfa_table(E252)


def c9_ex3_eclose():
    return eclose_table(E252)


def c9_ex3_lazy():
    return lazy_table(E252, SC252, eps=True, names=NM252, show_move=True)


def c9_ex3_diagram():
    pos = {"{p,q,r}": (0, 0), "{q,r}": (210, 0), "{r}": (400, 0), "∅": (400, 120)}
    opts = {("{p,q,r}", "{q,r}"): dict(bend=0.2), ("{q,r}", "{p,q,r}"): dict(bend=0.2),
            ("∅", "∅"): dict(loop=0), ("{p,q,r}", "{p,q,r}"): dict(loop=-90)}
    return sc_diagram(E252, SC252, pos, opts, caption="DFA for Exercise 2.5.2.")


SCDEC = subset_construction(DEC, eps=True)
DDEC = verify_sc(DEC, SCDEC, True, "decimal", maxlen=7)
NMDEC = name_map(SCDEC)


def c9_ex4_lazy():
    return lazy_table(DEC, SCDEC, eps=True, names=NMDEC, show_move=False)


def c9_ex4_diagram():
    pos = {"{q0,q1}": (0, 60), "{q1}": (170, 150), "{q1,q4}": (200, 0), "{q2}": (370, 150),
           "{q2,q3,q5}": (420, 0), "{q3,q5}": (590, 75), "∅": (0, 200)}
    keep = {"∅"}
    opts = {("{q0,q1}", "{q1}"): dict(side=-1), ("{q1,q4}", "{q1,q4}"): dict(loop=-90),
            ("{q3,q5}", "{q3,q5}"): dict(loop=0), ("{q1}", "{q1,q4}"): dict(side=-1),
            ("{q1,q4}", "{q2,q3,q5}"): dict(), ("{q2,q3,q5}", "{q3,q5}"): dict(),
            ("{q2}", "{q3,q5}"): dict(side=-1)}
    # draw without the dead state to keep it readable (as Hopcroft does)
    order = DEC["states"]
    states = {k: v for k, v in pos.items() if k != "∅"}
    d = Diagram(states, start="{q0,q1}", finals={set_label(S, order) for S in SCDEC["finals"]}, R=21)
    merged = {}
    for S, row in SCDEC["rows"]:
        for a in DEC["sigma"]:
            T = row[a][1]
            if not S or not T:
                continue
            merged.setdefault((set_label(S, order), set_label(T, order)), []).append("0..9" if a == "d" else a)
    for (s, t), syms in merged.items():
        o = dict(opts.get((s, t), {}))
        if s == t and "loop" not in o:
            o["loop"] = -90
        d.edge(s, t, ", ".join(syms), **o)
    return d.render(caption="DFA for decimal numbers (Hopcroft Fig. 2.22). Every missing arrow goes to the dead state ∅, "
                            "which is left out of the drawing to keep it readable.")


def c9_enfa_to_nfa():
    order = EABC["states"]
    rows = []
    for q in order:
        cells = []
        for a in EABC["sigma"]:
            T = eclose(EABC["delta"], move(EABC["delta"], eclose(EABC["delta"], {q}), a))
            cells.append(f"<td>{set_html(T, order)}</td>")
        mark = ('<span class="mk-s">→</span>' if q == EABC["start"] else "") + (
            '<span class="mk-f">*</span>' if eclose(EABC["delta"], {q}) & EABC["finals"] else "")
        rows.append(f'<tr><th class="st">{mark}{sname(q)}</th>{"".join(cells)}</tr>')
    head = "".join(f"<th>{a}</th>" for a in EABC["sigma"])
    return (f'<table class="tt"><thead><tr><th class="corner">δ′</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>')


# check the ε-NFA → NFA construction really is equivalent
_nfa_noeps = {}
for _q in EABC["states"]:
    for _a in EABC["sigma"]:
        _nfa_noeps[(_q, _a)] = set(eclose(EABC["delta"], move(EABC["delta"], eclose(EABC["delta"], {_q}), _a)))
_N2 = dict(states=EABC["states"], sigma=EABC["sigma"], delta=_nfa_noeps, start="q0",
           finals={q for q in EABC["states"] if eclose(EABC["delta"], {q}) & EABC["finals"]})
check_lang("abc", 9, lambda w: nfa_accepts(_N2, w), lambda w: nfa_accepts(EABC, w, True), "eNFA->NFA")


# ======================================================== Chapter 10 examples

def min_table(dfa, states, marks):
    idx = {q: i for i, q in enumerate(states)}

    def key(p, q):
        return (p, q) if idx[p] < idx[q] else (q, p)
    rows = []
    for i, q in enumerate(states[1:], start=1):
        cells = []
        for j, p in enumerate(states[:-1]):
            if j < i:
                k = key(p, q)
                if k in marks:
                    r = marks[k][0]
                    cells.append(f'<td class="c r{min(r, 3)}">×<sub>{r}</sub></td>')
                else:
                    cells.append('<td class="c eq">≡</td>')
            else:
                cells.append('<td class="blank"></td>')
        rows.append(f"<tr><th>{q}</th>{''.join(cells)}</tr>")
    foot = "<tr><th></th>" + "".join(f"<th>{p}</th>" for p in states[:-1]) + "</tr>"
    return f'<table class="mt"><tbody>{"".join(rows)}{foot}</tbody></table>'


def rounds_list(dfa, marks, states):
    by = {}
    for k, (r, why) in marks.items():
        by.setdefault(r, []).append((k, why))
    idx = {q: i for i, q in enumerate(states)}
    out = []
    for r in sorted(by):
        items = sorted(by[r], key=lambda kv: (idx[kv[0][0]], idx[kv[0][1]]))
        if r == 0:
            txt = ", ".join(f"({p},{q})" for (p, q), _ in items)
            out.append(f'<li><span class="rn r0">0</span> <b>Final vs non-final:</b> {txt}</li>')
        else:
            parts = []
            for (p, q), (a, (x, y)) in items:
                parts.append(f"({p},{q}) since on <b>{a}</b> → ({x},{y}) is marked")
            out.append(f'<li><span class="rn r{min(r, 3)}">{r}</span> ' + "; ".join(parts) + "</li>")
    return '<ul class="rounds">' + "".join(out) + "</ul>"


def partition_html(hist, finals):
    out = ['<div class="pi">']
    for i, P in enumerate(hist):
        blocks = "".join(
            f'<span class="blk{" f" if set(b) & finals else ""}">{{{", ".join(b)}}}</span>' for b in P)
        out.append(f'<div class="pl">π<sub>{i}</sub></div><div>{blocks}</div>')
    out.append("</div>")
    return "".join(out)


def merged_dfa(dfa, classes):
    rep = {}
    names = {}
    for c in classes:
        nm = "".join(c) if len(c) > 1 else c[0]
        for q in c:
            rep[q] = nm
        names[nm] = c
    rows = {}
    for nm, c in names.items():
        rows[nm] = [rep[dfa["delta"][(c[0], a)]] for a in dfa["sigma"]]
    finals = {rep[q] for q in dfa["finals"] if q in rep}
    return mk_dfa(rows, rep[dfa["start"]], finals, dfa["sigma"])


# --- Ex 1: dragon-book DFA for (a|b)*abb
M1 = mk_dfa({"A": ["B", "C"], "B": ["B", "D"], "C": ["B", "C"], "D": ["B", "E"], "E": ["B", "C"]}, "A", {"E"}, "ab")
check_lang("ab", L, lambda w: dfa_accepts(M1, w), lambda w: w.endswith("abb"), "M1")
M1_marks, M1_classes = table_filling(M1)
M1_hist = partition_refinement(M1)
M1_min = merged_dfa(M1, M1_classes)
check_lang("ab", L, lambda w: dfa_accepts(M1_min, w), lambda w: dfa_accepts(M1, w), "M1 min")
assert sorted(map(sorted, M1_classes)) == [["A", "C"], ["B"], ["D"], ["E"]]


def c10_ex1_dfa():
    d = Diagram({"A": (0, 60), "B": (150, 0), "C": (150, 130), "D": (300, 0), "E": (450, 60)}, start="A", finals={"E"})
    d.edge("A", "B", "a")
    d.edge("A", "C", "b", side=-1)
    d.edge("B", "B", "a", loop=-150)
    d.edge("B", "D", "b")
    d.edge("C", "B", "a", side=-1)
    d.edge("C", "C", "b", loop=90)
    d.edge("D", "B", "a", bend=0.3)
    d.edge("D", "E", "b")
    d.edge("E", "B", "a", bend=-0.3)
    d.edge("E", "C", "b", side=-1)
    return d.render(caption="DFA for strings ending in abb (5 states, final E).")


def c10_ex1_table():
    return trans_table(M1["states"], M1["sigma"], lambda q, a: M1["delta"][(q, a)], "A", M1["finals"])


def c10_ex1_tf():
    return min_table(M1, M1["states"], M1_marks)


def c10_ex1_rounds():
    return rounds_list(M1, M1_marks, M1["states"])


def c10_ex1_pi():
    return partition_html(M1_hist, M1["finals"])


def c10_ex1_min():
    d = Diagram({"AC": (0, 0), "B": (160, 0), "D": (320, 0), "E": (480, 0)}, start="AC", finals={"E"})
    d.edge("AC", "AC", "b", loop=-90)
    d.edge("AC", "B", "a")
    d.edge("B", "B", "a", loop=-150)
    d.edge("B", "D", "b")
    d.edge("D", "B", "a", bend=0.28)
    d.edge("D", "E", "b")
    d.edge("E", "B", "a", bend=-0.36)
    d.edge("E", "AC", "b", bend=0.4)
    return d.render(caption="Minimised DFA: A and C merged into one state {A, C}. 5 states became 4.")


def c10_ex1_mintable():
    return trans_table(M1_min["states"], M1_min["sigma"], lambda q, a: M1_min["delta"][(q, a)], M1_min["start"],
                       M1_min["finals"])


# --- Ex 2: Hopcroft Fig 4.8
M2 = mk_dfa({"A": ["B", "F"], "B": ["G", "C"], "C": ["A", "C"], "D": ["C", "G"], "E": ["H", "F"], "F": ["C", "G"],
             "G": ["G", "E"], "H": ["G", "C"]}, "A", {"C"}, "01")
M2_reach = reachable(M2)
assert M2_reach == ["A", "B", "C", "E", "F", "G", "H"]
M2r = dict(M2, states=M2_reach)
M2_marks, M2_classes = table_filling(M2r, M2_reach)
M2_min = merged_dfa(M2r, M2_classes)
check_lang("01", L, lambda w: dfa_accepts(M2_min, w), lambda w: dfa_accepts(M2, w), "M2 min")
assert sorted(map(sorted, M2_classes)) == [["A", "E"], ["B", "H"], ["C"], ["F"], ["G"]]
# Hopcroft keeps D in the table: D ≡ F there
_m_all, _c_all = table_filling(M2)
assert ["D", "F"] in [sorted(c) for c in _c_all]


def c10_ex2_table():
    return trans_table(M2["states"], M2["sigma"], lambda q, a: M2["delta"][(q, a)], "A", M2["finals"],
                       highlight_rows=("D",))


def c10_ex2_dfa():
    d = Diagram({"A": (0, 0), "B": (140, 0), "C": (280, 0), "D": (420, 0), "E": (0, 140), "F": (140, 140),
                 "G": (280, 140), "H": (420, 140)}, start="A", finals={"C"}, R=20)
    d.edge("A", "B", "0")
    d.edge("A", "F", "1", side=-1, lpos=0.3)
    d.edge("B", "G", "0", side=-1, lpos=0.3)
    d.edge("B", "C", "1")
    d.edge("C", "A", "0", bend=-0.35)
    d.edge("C", "C", "1", loop=-90)
    d.edge("D", "C", "0")
    d.edge("D", "G", "1", side=1, lpos=0.3)
    d.edge("E", "H", "0", bend=0.45, lpos=0.5)
    d.edge("E", "F", "1")
    d.edge("F", "C", "0", side=-1, lpos=0.3)
    d.edge("F", "G", "1")
    d.edge("G", "G", "0", loop=90)
    d.edge("G", "E", "1", bend=0.3)
    d.edge("H", "G", "0")
    d.edge("H", "C", "1", side=-1, lpos=0.3)
    return d.render(caption="Hopcroft Fig. 4.8. D (yellow row in the table) can never be reached from A.")


def c10_ex2_tf():
    return min_table(M2r, M2_reach, M2_marks)


def c10_ex2_rounds():
    return rounds_list(M2r, M2_marks, M2_reach)


def c10_ex2_min():
    d = Diagram({"AE": (0, 80), "BH": (170, 0), "F": (170, 160), "C": (340, 0), "G": (340, 160)}, start="AE",
                finals={"C"})
    merged = {}
    for q in M2_min["states"]:
        for a in M2_min["sigma"]:
            merged.setdefault((q, M2_min["delta"][(q, a)]), []).append(a)
    opts = {("C", "C"): dict(loop=0), ("G", "G"): dict(loop=0), ("C", "AE"): dict(bend=-0.3),
            ("G", "AE"): dict(bend=0.3), ("AE", "F"): dict(side=-1), ("BH", "G"): dict(lpos=0.25),
            ("F", "C"): dict(lpos=0.25, side=-1)}
    for (s_, t), syms in merged.items():
        o = dict(opts.get((s_, t), {}))
        if s_ == t and "loop" not in o:
            o["loop"] = -90
        d.edge(s_, t, ", ".join(syms), **o)
    return d.render(caption="Minimum DFA: {A,E}, {B,H}, {C}, {F}, {G}. 8 states (7 reachable) became 5.")


def c10_ex2_mintable():
    return trans_table(M2_min["states"], M2_min["sigma"], lambda q, a: M2_min["delta"][(q, a)], M2_min["start"],
                       M2_min["finals"])


# --- Ex 3: Hopcroft Exercise 4.4.2 by partitions
M3 = mk_dfa({"A": ["B", "E"], "B": ["C", "F"], "C": ["D", "H"], "D": ["E", "H"], "E": ["F", "I"], "F": ["G", "B"],
             "G": ["H", "B"], "H": ["I", "C"], "I": ["A", "E"]}, "A", {"C", "F", "I"}, "01")
M3_hist = partition_refinement(M3)
M3_marks, M3_classes = table_filling(M3)
M3_min = merged_dfa(M3, M3_classes)
check_lang("01", L, lambda w: dfa_accepts(M3_min, w), lambda w: dfa_accepts(M3, w), "M3 min")
assert sorted(map(sorted, M3_classes)) == [["A", "D", "G"], ["B", "E", "H"], ["C", "F", "I"]]


def c10_ex3_table():
    return trans_table(M3["states"], M3["sigma"], lambda q, a: M3["delta"][(q, a)], "A", M3["finals"])


def c10_ex3_pi():
    return partition_html(M3_hist, M3["finals"])


def c10_ex3_min():
    d = Diagram({"ADG": (0, 0), "BEH": (190, 0), "CFI": (380, 0)}, start="ADG", finals={"CFI"}, R=22)
    d.edge("ADG", "BEH", "0, 1", bend=0.2)
    d.edge("BEH", "CFI", "0, 1", bend=0.2)
    d.edge("CFI", "ADG", "0", bend=0.38)
    d.edge("CFI", "BEH", "1", bend=0.2)
    return d.render(caption="Nine states collapse to just three.")


def c10_ex3_mintable():
    return trans_table(M3_min["states"], M3_min["sigma"], lambda q, a: M3_min["delta"][(q, a)], M3_min["start"],
                       M3_min["finals"])


def c10_ex3_tf():
    return min_table(M3, M3["states"], M3_marks)


# --- Practice: Hopcroft Exercise 4.4.1
M4 = mk_dfa({"A": ["B", "A"], "B": ["A", "C"], "C": ["D", "B"], "D": ["D", "A"], "E": ["D", "F"], "F": ["G", "E"],
             "G": ["F", "G"], "H": ["G", "D"]}, "A", {"D"}, "01")
M4_reach = reachable(M4)
assert M4_reach == ["A", "B", "C", "D"]
M4_marks, M4_classes = table_filling(dict(M4, states=M4_reach), M4_reach)
assert len(M4_classes) == 4


def c10_prac_table():
    return trans_table(M4["states"], M4["sigma"], lambda q, a: M4["delta"][(q, a)], "A", M4["finals"])


def c10_prac_tf():
    return min_table(dict(M4, states=M4_reach), M4_reach, M4_marks)
