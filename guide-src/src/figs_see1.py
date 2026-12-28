"""SEE Unit 1 answer book: every machine is checked against its language before it is drawn."""
import html
import re

from fa import (Diagram, EPS, check_lang, eclose, move, nfa_accepts, set_html, subset_construction, trans_table, sname)
from figs_dfa import mk_dfa, table, trace, verify
from figs_nfa import eclose_table, mk_nfa, nfa_table, sets_trace
from figs_conv import lazy_table, mapping_list, name_map, renamed_table, sc_diagram, verify_sc
from figs_conv import (N231, NM231, SC231, c8_ex3_lazy, c8_ex3_map, c8_ex3_nfa, c8_ex3_nfa_table,  # noqa: F401
                       c9_ex2_diagram, c9_ex2_eclose, c9_ex2_lazy, c9_ex2_nfa, c9_ex2_table,  # noqa: F401
                       c9_ex3_diagram, c9_ex3_eclose, c9_ex3_lazy, c9_ex3_nfa, c9_ex3_table)  # noqa: F401

_edge = Diagram.edge


def _edge_side_loops(self, s, t, label, **kw):
    """Push the label of a sideways loop clear of the loop line."""
    if s == t and kw.get("loop") in (0, 180) and "lshift" not in kw and isinstance(label, str):
        kw["lshift"] = ((1 if kw["loop"] == 0 else -1) * max(0, len(label) * 3.9 - 3), 0)
    return _edge(self, s, t, label, **kw)


Diagram.edge = _edge_side_loops

M = {}      # DFAs
DEAD = {}


def add(k, rows, start, finals, sigma, pred, dead=(), maxlen=11):
    d = mk_dfa({q: t.split() for q, t in rows.items()}, start, finals, sigma)
    verify(d, pred, k, maxlen)
    M[k], DEAD[k] = d, dead


val = lambda w: int(w, 2) if w else 0  # noqa: E731
na, nb = (lambda w: w.count("a")), (lambda w: w.count("b"))
add("end1", {"q0": "q0 q1", "q1": "q0 q1"}, "q0", {"q1"}, "01", lambda w: w.endswith("1"))
add("sub01", {"q0": "q1 q0", "q1": "q1 q2", "q2": "q2 q2"}, "q0", {"q2"}, "01", lambda w: "01" in w)
add("enda", {"q0": "q1 q0", "q1": "q1 q0"}, "q0", {"q1"}, "ab", lambda w: w.endswith("a"))
add("end001", {"q0": "q1 q0", "q1": "q2 q0", "q2": "q2 q3", "q3": "q1 q0"}, "q0", {"q3"}, "01", lambda w: w.endswith("001"))
SAEB = {"q0": "q1 D", "q1": "q1 q2", "q2": "q1 q2", "D": "D D"}
add("ab", SAEB, "q0", {"q2"}, "ab", lambda w: w[:1] == "a" and w[-1:] == "b", ("D",))
add("notab", SAEB, "q0", {"q0", "q1", "D"}, "ab", lambda w: w[:1] != "a" or w[-1:] != "b")
add("abba", {"q0": "q1 D", "q1": "D q2", "q2": "q3 q2", "q3": "q4 q2", "q4": "q4 q2", "D": "D D"}, "q0", {"q3"}, "ab",
    lambda w: w.startswith("ab") and w.endswith("ba"), ("D",))
add("div3", {"r0": "r0 r1", "r1": "r2 r0", "r2": "r1 r2"}, "r0", {"r0"}, "01", lambda w: val(w) % 3 == 0)
add("div5", {f"r{r}": f"r{2*r%5} r{(2*r+1)%5}" for r in range(5)}, "r0", {"r0"}, "01", lambda w: val(w) % 5 == 0)
add("div4", {"S": "D A", "A": "B A", "B": "C A", "C": "C A", "D": "D D"}, "S", {"C"}, "01",
    lambda w: w[:1] == "1" and val(w) % 4 == 0, ("D",))
add("div35", {f"r{r}": f"r{2*r%15} r{(2*r+1)%15}" for r in range(15)}, "r0", {f"r{r}" for r in range(15) if r % 3 == 0 or r % 5 == 0},
    "01", lambda w: val(w) % 3 == 0 or val(w) % 5 == 0, maxlen=12)
add("len3", {"q0": "q1 q1", "q1": "q2 q2", "q2": "q0 q0"}, "q0", {"q0"}, "ab", lambda w: len(w) % 3 == 0)
add("na3", {"q0": "q1 q0", "q1": "q2 q1", "q2": "q0 q2"}, "q0", {"q0"}, "ab", lambda w: na(w) % 3 == 0)
add("e01", {"q0": "q1 D", "q1": "D q2", "q2": "q3 q3", "q3": "q2 q2", "D": "D D"}, "q0", {"q2"}, "01",
    lambda w: len(w) % 2 == 0 and w.startswith("01"), ("D",))
add("e10", {"q0": "D q1", "q1": "q2 D", "q2": "q3 q3", "q3": "q2 q2", "D": "D D"}, "q0", {"q2"}, "01",
    lambda w: len(w) % 2 == 0 and w.startswith("10"), ("D",))
add("parity", {"EE": "OE EO", "OE": "EE OO", "EO": "OO EE", "OO": "EO OE"}, "EE", {"EO"}, "ab",
    lambda w: na(w) % 2 == 0 and nb(w) % 2 == 1)
add("a2evb", {"q0": "q1 q0", "q1": "q2 q1", "q2": "q2 q3", "q3": "q2 q2"}, "q0", {"q2"}, "ab",
    lambda w: na(w) >= 2 and (len(w) - len(w.rstrip("b"))) % 2 == 0)
add("odd2b", {"0e": "0o 1o", "0o": "0e 1e", "1o": "1e 2e", "1e": "1o 2o", "2e": "2o D", "2o": "2e D", "D": "D D"}, "0e", {"2o"},
    "ab", lambda w: len(w) % 2 == 1 and nb(w) == 2, ("D",))
add("oddab", {"q0": "q1 q0", "q1": "q1 q2", "q2": "q3 q2", "q3": "q3 q0"}, "q0", {"q2", "q3"}, "ab",
    lambda w: w.count("ab") % 2 == 1)
add("abbba", {"q0": "q1 q2", "q1": "q1 q4", "q2": "q1 q3", "q3": "q4 q3", "q4": "q4 q4"}, "q0", {"q4"}, "ab",
    lambda w: "ab" in w or "bba" in w)

# layout: positions + per-edge options
LAY = {
    "end1": ({"q0": (0, 0), "q1": (170, 0)}, {("q0", "q1"): dict(bend=.22), ("q1", "q0"): dict(bend=.22)}),
    "sub01": ({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, {}),
    "enda": ({"q0": (0, 0), "q1": (170, 0)}, {("q0", "q1"): dict(bend=.22), ("q1", "q0"): dict(bend=.22)}),
    "end001": ({"q0": (0, 0), "q1": (150, 0), "q2": (300, 0), "q3": (450, 0)},
               {("q0", "q1"): dict(bend=.2), ("q1", "q0"): dict(bend=.2), ("q3", "q1"): dict(bend=.25), ("q3", "q0"): dict(bend=.36)}),
    "ab": ({"q0": (0, 0), "q1": (160, 0), "q2": (330, 0), "D": (0, 115)},
           {("q1", "q2"): dict(bend=.2), ("q2", "q1"): dict(bend=.2), ("q0", "D"): dict(side=-1), ("D", "D"): dict(loop=0)}),
    "abba": ({"q0": (0, 0), "q1": (125, 0), "q2": (250, 0), "q3": (390, 0), "q4": (530, 0), "D": (62, 120)},
             {("q2", "q3"): dict(bend=.2), ("q3", "q2"): dict(bend=.2), ("q4", "q2"): dict(bend=.3), ("q0", "D"): dict(side=-1),
              ("D", "D"): dict(loop=0)}),
    "div3": ({"r0": (0, 0), "r1": (160, 0), "r2": (320, 0)},
             {("r0", "r1"): dict(bend=.2), ("r1", "r0"): dict(bend=.2), ("r1", "r2"): dict(bend=.2), ("r2", "r1"): dict(bend=.2)}),
    "div5": ({"r0": (0, 0), "r1": (160, 0), "r2": (160, 150), "r3": (330, 0), "r4": (330, 150)},
             {("r3", "r2"): dict(lpos=.5), ("r2", "r0"): dict(side=1), ("r3", "r1"): dict(bend=.2), ("r1", "r3"): dict(bend=.2),
              ("r1", "r2"): dict(side=-1), ("r4", "r4"): dict(loop=0), ("r4", "r3"): dict(side=1), ("r2", "r4"): dict(side=-1)}),
    "div4": ({"S": (0, 0), "A": (150, 0), "B": (300, 0), "C": (450, 0), "D": (0, 115)},
             {("A", "B"): dict(bend=.2), ("B", "A"): dict(bend=.2), ("C", "A"): dict(bend=.32), ("S", "D"): dict(side=-1),
              ("D", "D"): dict(loop=0)}),
    "len3": ({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, {("q2", "q0"): dict(bend=.25)}),
    "na3": ({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, {("q2", "q0"): dict(bend=.25)}),
    "e01": ({"q0": (0, 0), "q1": (150, 0), "q2": (300, 0), "q3": (450, 0), "D": (75, 115)},
            {("q2", "q3"): dict(bend=.2), ("q3", "q2"): dict(bend=.2), ("q0", "D"): dict(side=-1), ("D", "D"): dict(loop=0)}),
    "parity": ({"EE": (0, 0), "OE": (190, 0), "EO": (0, 140), "OO": (190, 140)},
               {**{e: dict(bend=.15) for e in [("EE", "OE"), ("OE", "EE"), ("EO", "OO"), ("OO", "EO"), ("EE", "EO"), ("EO", "EE"),
                                               ("OE", "OO"), ("OO", "OE")]}}),
    "a2evb": ({"q0": (0, 0), "q1": (150, 0), "q2": (300, 0), "q3": (460, 0)}, {("q2", "q3"): dict(bend=.2), ("q3", "q2"): dict(bend=.2)}),
    "odd2b": ({"0e": (0, 0), "1o": (150, 0), "2e": (300, 0), "0o": (0, 130), "1e": (150, 130), "2o": (300, 130), "D": (440, 65)},
              {**{e: dict(bend=.17) for e in [("0e", "0o"), ("0o", "0e"), ("1e", "1o"), ("1o", "1e"), ("2e", "2o"), ("2o", "2e")]},
               ("D", "D"): dict(loop=0), ("2o", "D"): dict(side=-1), ("0o", "1e"): dict(side=-1), ("1e", "2o"): dict(side=-1)}),
    "oddab": ({"q0": (0, 0), "q1": (180, 0), "q2": (180, 130), "q3": (0, 130)},
              {("q2", "q2"): dict(loop=0), ("q3", "q3"): dict(loop=180), ("q1", "q1"): dict(loop=0), ("q2", "q3"): dict(side=1)}),
    "abbba": ({"q0": (0, 65), "q1": (170, 0), "q2": (170, 130), "q3": (330, 130), "q4": (330, 0)},
              {("q0", "q2"): dict(side=-1), ("q3", "q3"): dict(loop=0), ("q4", "q4"): dict(loop=0), ("q2", "q3"): dict(side=-1),
               ("q3", "q4"): dict(side=-1), ("q2", "q1"): dict(side=1)}),
}
LAY["notab"] = LAY["ab"]
LAY["e10"] = LAY["e01"]


def see_dfa(k, *cap):
    d = M[k]
    pos, opts = LAY[k]
    g = Diagram(pos, start=d["start"], finals=d["finals"], dead=DEAD[k], R=22)
    merged = {}
    for q in d["states"]:
        for a in d["sigma"]:
            merged.setdefault((q, d["delta"][(q, a)]), []).append(a)
    for (s, t), sy in merged.items():
        o = dict(opts.get((s, t), {}))
        if s == t:
            o.setdefault("loop", -90)
        g.edge(s, t, ", ".join(sy), **o)
    return g.render(scale=.95, caption=" ".join(cap).replace("_", " ") or None)


def see_table(k):
    return table(M[k], dead=DEAD[k])


def see_trace(k, *ws):
    return "".join(trace(M[k], "" if w == "eps" else w) for w in ws)


def see_div35():
    d = M["div35"]
    half = [f"r{r}" for r in range(15)]

    def part(sts):
        return trans_table(sts, d["sigma"], lambda q, a: sname(d["delta"][(q, a)]), "r0", d["finals"])
    return '<div class="row top">' + "".join(f'<div class="auto">{part(half[i:i+5])}</div>' for i in (0, 5, 10)) + "</div>"


# ---------------------------------------------------------------- NFAs
B, Z = {"q0", "q1"}, set()
N = {
    "sec1": mk_nfa({"q0": [{"q0"}, {"q0", "q1"}], "q1": [{"q2"}, {"q2"}], "q2": [Z, Z]}, "q0", {"q2"}, "01"),
    "one00": mk_nfa({"q0": [{"q0"}, {"q1"}], "q1": [{"q2"}, Z], "q2": [{"q0"}, Z]}, "q0", {"q0"}, "01"),
    "c101": mk_nfa({"q0": [{"q0"}, {"q0", "q1"}], "q1": [{"q2"}, {"q3"}], "q2": [Z, {"q4"}], "q3": [{"q4"}, Z], "q4": [{"q4"}, {"q4"}]},
                   "q0", {"q4"}, "01"),
    "z2e11": mk_nfa({"q0": [{"q1"}, {"q0"}], "q1": [{"q2"}, {"q1"}], "q2": [{"q2"}, {"q2", "q3"}], "q3": [Z, {"q4"}], "q4": [Z, Z]},
                    "q0", {"q4"}, "01"),
    "o2e00": mk_nfa({"q0": [{"q0"}, {"q1"}], "q1": [{"q1"}, {"q2"}], "q2": [{"q2", "q3"}, {"q2"}], "q3": [{"q4"}, Z], "q4": [Z, Z]},
                    "q0", {"q4"}, "01"),
    "end01": mk_nfa({"p": [{"p", "q"}, {"p"}], "q": [Z, {"r"}], "r": [Z, Z]}, "p", {"r"}, "01"),
    "aug25": mk_nfa({"p": [{"p", "r"}, {"q"}], "q": [{"r", "s"}, {"p"}], "r": [{"p", "s"}, {"r"}], "s": [{"q", "r"}, Z]}, "p",
                    {"r", "s"}, "01"),
}
PR = {"sec1": lambda w: len(w) > 1 and w[-2] == "1",
      "one00": lambda w: re.fullmatch("(0|100)*", w) is not None,
      "c101": lambda w: "101" in w or "110" in w,
      "z2e11": lambda w: w.count("0") >= 2 and w.endswith("11"),
      "o2e00": lambda w: w.count("1") >= 2 and w.endswith("00"),
      "end01": lambda w: w.endswith("01")}
for _k, _p in PR.items():
    check_lang("01", 11, lambda w: nfa_accepts(N[_k], w), _p, _k)
NL = {
    "sec1": ({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, {}),
    "one00": ({"q0": (0, 0), "q1": (190, 0), "q2": (95, 110)}, {("q1", "q2"): dict(side=-1), ("q2", "q0"): dict(side=-1)}),
    "c101": ({"q0": (0, 0), "q1": (140, 0), "q2": (280, -60), "q3": (280, 60), "q4": (420, 0)},
             {("q1", "q3"): dict(side=-1), ("q3", "q4"): dict(side=-1), ("q4", "q4"): dict(loop=0)}),
    "z2e11": ({f"q{i}": (i * 130, 0) for i in range(5)}, {}),
    "o2e00": ({f"q{i}": (i * 130, 0) for i in range(5)}, {}),
    "end01": ({"p": (0, 0), "q": (160, 0), "r": (320, 0)}, {}),
    "aug25": ({"p": (0, 0), "q": (220, 0), "r": (0, 170), "s": (220, 170)},
              {("p", "q"): dict(bend=.14), ("q", "p"): dict(bend=.14), ("p", "r"): dict(bend=.14), ("r", "p"): dict(bend=.14),
               ("q", "s"): dict(bend=.14), ("s", "q"): dict(bend=.14), ("r", "s"): dict(bend=.14), ("s", "r"): dict(bend=.14),
               ("r", "r"): dict(loop=90), ("q", "r"): dict(lpos=.5)}),
}


def see_nfa(k, *cap):
    n = N[k]
    pos, opts = NL[k]
    g = Diagram(pos, start=n["start"], finals=n["finals"], R=22)
    merged = {}
    for q in n["states"]:
        for a in n["sigma"]:
            for t in sorted(n["delta"].get((q, a), ())):
                merged.setdefault((q, t), []).append(a)
    for (s, t), sy in merged.items():
        o = dict(opts.get((s, t), {}))
        if s == t:
            o.setdefault("loop", -90)
        g.edge(s, t, ", ".join(sy), **o)
    return g.render(scale=.95, caption=" ".join(cap).replace("_", " ") or None)


def see_ntable(k):
    return nfa_table(N[k])


def see_ntrace(k, *ws):
    return "".join(sets_trace(N[k], w) for w in ws)


SC01b = subset_construction(N["end01"])
verify_sc(N["end01"], SC01b, False, "see 17")
NM01b = name_map(SC01b)
assert len(SC01b["order"]) == 3


def q17_table():
    return lazy_table(N["end01"], SC01b, names=NM01b)


def q17_dfa():
    pos = {"{p}": (0, 0), "{p,q}": (190, 0), "{p,r}": (390, 0)}
    return sc_diagram(N["end01"], SC01b, pos, {("{p,q}", "{p,r}"): dict(bend=.2), ("{p,r}", "{p,q}"): dict(bend=.2),
                                               ("{p,r}", "{p}"): dict(bend=.32)}, caption="The DFA. {p,r} is final because it contains r.")


def q17b_dfa():
    pos = {"A": (0, 80), "B": (140, 0), "C": (290, 0), "E": (440, 0), "D": (140, 160), "F": (440, 160), "G": (590, 80), "H": (590, 240)}
    opts = {("F", "G"): dict(bend=0.2), ("G", "F"): dict(bend=0.2), ("H", "H"): dict(loop=0), ("D", "A"): dict(side=1)}
    return sc_diagram(N231, SC231, pos, opts, use_names=NM231, caption="The 8-state DFA. Green states contain s.")


SCA = subset_construction(N["aug25"])
verify_sc(N["aug25"], SCA, False, "see 17c")
NMA = name_map(SCA)
assert len(SCA["order"]) == 10


def q17c_table():
    return lazy_table(N["aug25"], SCA, names=NMA)


def q17c_short():
    return renamed_table(N["aug25"], SCA, NMA)


def q17c_edges():
    m = {}
    for S, row in SCA["rows"]:
        for a in "01":
            m.setdefault((NMA[S], NMA[row[a][1]]), []).append(a)
    return m


POSC = {"A": (0, 240), "B": (0, 120), "C": (155, 360), "D": (155, 0), "E": (0, 0), "F": (155, 240), "G": (155, 120),
        "H": (310, 240), "I": (310, 120), "J": (465, 240)}


def q17c_dfa():
    e = q17c_edges()
    opts = {k: dict(bend=.14) for k in e if (k[1], k[0]) in e and k[0] != k[1]}
    opts.update(OPTC)
    return sc_diagram(N["aug25"], SCA, POSC, opts, use_names=NMA, R=20,
                      caption="The 10-state DFA. Every state except A and C is final.")


OPTC = {("G", "G"): dict(loop=180), ("H", "H"): dict(loop=90), ("I", "I"): dict(loop=0)}

# ---------------------------------------------------------------- ε-NFAs
EP = mk_nfa({"p": [{"q"}, {"p"}, Z, Z], "q": [{"r"}, Z, {"q"}, Z], "r": [Z, Z, Z, {"r"}]}, "p", {"r"}, [EPS, "a", "b", "c"])
check_lang("abc", 8, lambda w: nfa_accepts(EP, w, True), lambda w: re.fullmatch("a*b*c*", w) is not None, "abc")
E012 = mk_nfa({"q0": [{"q1"}, {"q0"}, Z, Z], "q1": [{"q2"}, Z, {"q1"}, Z], "q2": [Z, Z, Z, {"q2"}]}, "q0", {"q2"}, [EPS, "0", "1", "2"])
SCP, SC012 = subset_construction(EP, eps=True), subset_construction(E012, eps=True)
verify_sc(EP, SCP, True, "abc dfa", maxlen=8)
verify_sc(E012, SC012, True, "012 dfa", maxlen=8)
NMP, NM012 = name_map(SCP), name_map(SC012)


def see_enfa(which="abc"):
    st, sy = (("p", "q", "r"), "abc") if which == "abc" else (("q0", "q1", "q2"), "012")
    g = Diagram({s: (i * 165, 0) for i, s in enumerate(st)}, start=st[0], finals={st[2]}, R=22)
    for s, a in zip(st, sy):
        g.edge(s, s, a, loop=-90)
    g.edge(st[0], st[1], EPS)
    g.edge(st[1], st[2], EPS)
    return g.render(scale=.95, caption="Pink dashed arrows are free ε-moves.")


def see_etable(which="abc"):
    return nfa_table(EP if which == "abc" else E012)


def see_ecl(which="abc"):
    return eclose_table(EP if which == "abc" else E012)


def see_etrace(*ws):
    return "".join(sets_trace(EP, "" if w == "eps" else w, eps=True) for w in ws)


def q19_table():
    rows = {}
    for q in EP["states"]:
        rows[q] = [set(eclose(EP["delta"], move(EP["delta"], eclose(EP["delta"], {q}), a))) for a in "abc"]
    n = mk_nfa(rows, "p", {q for q in "pqr" if "r" in eclose(EP["delta"], {q})}, "abc")
    check_lang("abc", 8, lambda w: nfa_accepts(n, w), lambda w: nfa_accepts(EP, w, True), "19")
    assert n["finals"] == set("pqr")
    return nfa_table(n)


def q19_nfa():
    g = Diagram({"p": (0, 0), "q": (180, 0), "r": (360, 0)}, start="p", finals=set("pqr"), R=22)
    g.edge("p", "p", "a", loop=-90).edge("q", "q", "b", loop=-90).edge("r", "r", "c", loop=-90)
    g.edge("p", "q", "a, b").edge("q", "r", "b, c").edge("p", "r", "a, b, c", bend=-.28)
    return g.render(scale=.95, caption="NFA without ε-moves for a*b*c*. All three states are final.")


def q20_table(which="abc"):
    return lazy_table(EP, SCP, eps=True, names=NMP, show_move=True) if which == "abc" else \
        lazy_table(E012, SC012, eps=True, names=NM012, show_move=True)


def q20_dfa(which="abc"):
    n, sc = (EP, SCP) if which == "abc" else (E012, SC012)
    x, y, z = n["states"]
    A_, B_, C_ = f"{{{x},{y},{z}}}", f"{{{y},{z}}}", f"{{{z}}}"
    return sc_diagram(n, sc, {A_: (0, 0), B_: (200, 0), C_: (385, 0), "∅": (200, 120)},
                      {(A_, C_): dict(bend=.42), (A_, "∅"): dict(side=-1), ("∅", "∅"): dict(loop=0)},
                      caption="Three final states and the dead state ∅.")


# ---------------------------------------------------------------- pictures
def fa_model():
    cells = "".join(f'<rect x="{60+i*44}" y="16" width="44" height="38" fill="{"#fef9c3" if i==2 else "#fff"}" stroke="#334155" stroke-width="1.6"/>'
                    f'<text x="{82+i*44}" y="36" text-anchor="middle" dominant-baseline="central" font-family="JetBrains Mono" font-weight="700" font-size="17">{c}</text>'
                    for i, c in enumerate("01101"))
    return ('<figure class="fa-fig"><svg class="fa" viewBox="0 0 520 190" width="430" height="157">'
            '<defs><marker id="amodel" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#4f46e5"/></marker></defs>'
            + cells +
            '<text x="300" y="36" dominant-baseline="central" font-family="Plus Jakarta Sans" font-weight="700" font-size="14" fill="#475569">← input tape (the string)</text>'
            '<path d="M170,112 L170,60" stroke="#4f46e5" stroke-width="2.4" marker-end="url(#amodel)"/>'
            '<text x="182" y="86" dominant-baseline="central" font-family="Plus Jakarta Sans" font-weight="700" font-size="14" fill="#4f46e5">reading head (moves right only)</text>'
            '<rect x="95" y="114" width="150" height="58" rx="12" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>'
            '<text x="170" y="137" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="15" fill="#312e81">Finite control</text>'
            '<text x="170" y="157" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="600" font-size="12.5" fill="#4338ca">(current state)</text>'
            '<path d="M245,143 L330,143" stroke="#4f46e5" stroke-width="2.4" marker-end="url(#amodel)"/>'
            '<text x="340" y="143" dominant-baseline="central" font-family="Plus Jakarta Sans" font-weight="800" font-size="15" fill="#16a34a">Accept / Reject</text>'
            '</svg><figcaption>Block diagram of a finite automaton.</figcaption></figure>')


def lockstep(kind="nfa"):
    s0 = "{q₀}" if kind == "nfa" else "ECLOSE(q₀)"
    last = "union of δ(pᵢ, a)" if kind == "nfa" else "ECLOSE of the union"
    top, bot = ("NFA N", "DFA D") if kind == "nfa" else ("ε-NFA E", "DFA D")

    def pill(x, y, w, t, c, f):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="19" fill="{f}" stroke="{c}" stroke-width="2"/>'
                f'<text x="{x+w/2}" y="{y+20}" text-anchor="middle" dominant-baseline="central" font-family="Inter" font-weight="600" font-size="14">{t}</text>')
    out = ['<figure class="fa-fig"><svg class="fa" viewBox="0 0 640 176" width="560" height="154"><defs><marker id="ls%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#64748b"/></marker></defs>' % kind]
    for y, nm, c, f in ((14, top, "#c026d3", "#fdf4ff"), (104, bot, "#4f46e5", "#eef2ff")):
        out.append(f'<text x="0" y="{y+20}" dominant-baseline="central" font-family="Plus Jakarta Sans" font-weight="800" font-size="15" fill="{c}">{nm}</text>')
        out.append(pill(80, y, 110, s0, c, f) + pill(265, y, 120, "{p₁, …, pₖ}", c, f) + pill(455, y, 178, last, c, f))
        for a, b, t in ((192, 262, "read x"), (387, 452, "read a")):
            out.append(f'<path d="M{a},{y+19} L{b},{y+19}" stroke="#64748b" stroke-width="2" marker-end="url(#ls{kind})"/>'
                       f'<text x="{(a+b)/2}" y="{y+8}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="11.5" fill="#ea580c">{t}</text>')
    for x in (135, 325, 544):
        out.append(f'<text x="{x}" y="80" text-anchor="middle" dominant-baseline="central" font-family="Plus Jakarta Sans" font-weight="800" font-size="15" fill="#16a34a">= same set</text>')
    out.append('</svg><figcaption>Both machines always hold the same set of states, so they accept the same strings.</figcaption></figure>')
    return "".join(out)
