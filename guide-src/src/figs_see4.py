"""SEE Unit 4 answer book: simplifications, CNFs, pumping choices and DPDAs are all checked here."""
import math
import re

from cfg import EPS, Grammar, check_same
from figs_see3 import PD, det_trace, gr as _gr3, mk, pdg as _pdg, pdl as _pdl, ptr as _ptr, PL  # noqa: F401
from figs_u3 import PDA_ANBN, u3_pda_anbn_delta, u3_pda_anbn_diag, u3_pda_anbn_trace, u3_wcwr_diag  # noqa: F401
from figs_u4 import (gbox, pump_check, u4_3b_g, u4_3b_new, u4_3b_null, u4_3c_g, u4_3c_new, u4_3c_pairs, u4_1b_cnf, u4_1b_g,  # noqa: F401
                     u4_1b_s2, u4_c3_cnf, u4_c3_e, u4_c3_g, u4_c3_u, u4_pl_tree)
from pda import check as pcheck
from trees import arrow, box, svg_wrap, text

SRC = {
    "use": ("S -> A B a | B C\nA -> a C | B C C\nC -> a\nB -> b C C\nD -> E\nE -> d\nF -> e", "abde"),
    "useb": ("S -> A B | a\nA -> b", "ab"),
    "un1": ("S -> A B\nA -> a\nB -> D\nD -> E\nE -> b\nF -> c", "abc"),
    "un2": ("S -> A | B\nA -> 0 | 1 2 | B\nB -> 1 1 | ε", "012"),
    "BaB": ("S -> A B C | B a B\nA -> a A | B a C | a a a\nB -> b B b | a | D\nC -> C A | A C\nD -> ε", "ab"),
    "ASB": ("S -> A S B | ε\nA -> a A S | a\nB -> S b S | A | b b", "ab"),
    "aSa": ("S -> a S a | b S b | A | ε\nA -> a | b | ε", "ab"),
    "AaB": ("S -> A B | a B\nA -> a a b | ε\nB -> b b A", "ab"),
    "ASA": ("S -> A S A | a B\nA -> B | S\nB -> b | ε", "ab"),
    "0A0": ("S -> 0 A 0 | 1 B 1 | B B\nA -> C\nB -> S | A\nC -> S | ε", "01"),
}
CNF = {
    "BaB": "S -> B X1 | B Ca | Ca B | a\nX1 -> Ca B\nB -> Cb X2 | Cb Cb | a\nX2 -> B Cb\nCa -> a\nCb -> b",
    "ASB": "S -> A X1 | A B\nX1 -> S B\nA -> Ca X2 | Ca A | a\nX2 -> A S\nB -> S X3 | S Cb | Cb S | b | Cb Cb | Ca X2 | Ca A | a\nX3 -> Cb S\nCa -> a\nCb -> b",
    "aSa": "S -> Ca X1 | Ca Ca | Cb X2 | Cb Cb | a | b\nX1 -> S Ca\nX2 -> S Cb\nCa -> a\nCb -> b",
    "AaB": "S -> A B | Ca B | Cb X1 | Cb Cb\nX1 -> Cb A\nA -> Ca X2\nX2 -> Ca Cb\nB -> Cb X1 | Cb Cb\nCa -> a\nCb -> b",
    "ASA": "S -> A X1 | A S | S A | Ca B | a\nX1 -> S A\nA -> A X1 | A S | S A | Ca B | a | b\nB -> b\nCa -> a",
    "0A0": "S -> C0 X1 | C0 C0 | C1 X2 | C1 C1 | B B\nA -> C0 X1 | C0 C0 | C1 X2 | C1 C1 | B B\nB -> C0 X1 | C0 C0 | C1 X2 | C1 C1 | B B\n"
           "X1 -> A C0\nX2 -> B C1\nC0 -> 0\nC1 -> 1",
}
G, ST = {}, {}
for k_, (t_, sig_) in SRC.items():
    g_ = Grammar.parse(t_)
    e_ = g_.eliminate_eps()
    dead_ = {h for h in e_.order if not e_.rules[h]}     # a variable whose only rule was ε
    e_ = Grammar({h: [b for b in bs if not set(b) & dead_] for h, bs in e_.rules.items() if h not in dead_}, "S", [h for h in e_.order if h not in dead_])
    u_ = e_.eliminate_units()
    x_ = u_.remove_useless()
    G[k_], ST[k_] = g_, dict(e=e_, u=u_, x=x_, ub=g_.eliminate_units())
    n_ = 7 if len(sig_) < 3 else 5
    for s_ in (e_, u_, x_):
        check_same(g_, s_, sig_, n_, drop_eps=True, what=k_)
    check_same(g_, ST[k_]["ub"], sig_, n_, what=k_ + " unit only")
    if k_ in CNF:
        c_ = Grammar.parse(CNF[k_])
        assert c_.is_cnf(), k_
        check_same(g_, c_, sig_, 9, drop_eps=True, what=k_ + " cnf")
        ST[k_]["c"] = c_
assert G["BaB"].nullable() == {"B", "D"} and "C" not in ST["BaB"]["u"].generating()
assert G["ASB"].nullable() == {"S"} and G["0A0"].nullable() == {"S", "A", "B", "C"}


def gr(k):
    return gbox(G[k])


def _cs(h):
    return re.sub(r"<span class='v'>C([ab])</span>", r"<span class='v'>C<sub>\1</sub></span>", h)


def st(k, step, *title):
    return _cs(gbox(ST[k][step], " ".join(title).replace("_", " ") or None))


def pl_tree():
    return re.sub(r'viewBox="0 0 640 310" width="(\d+)"', r'viewBox="0 0 700 310" width="560"', u4_pl_tree()).replace('height="279"', 'height="248"')


def gb(txt_key):
    return gbox(Grammar.parse({"use1": "S -> A B a | B C\nA -> a C | B C C\nB -> b C C\nC -> a", "un1x": "S -> A B\nA -> a\nB -> b"}[txt_key]))


check_same(G["use"], Grammar.parse("S -> A B a | B C\nA -> a C | B C C\nB -> b C C\nC -> a"), "ab", 7)

# pumping: perfect squares, over every allowed split
_sq = lambda s: math.isqrt(len(s)) ** 2 == len(s)  # noqa: E731
pump_check(_sq, lambda n: "a" * (n * n), lambda n, *p: 2, range(1, 6))

# ---------------------------------------------------------------- DPDAs
PD.update({
    "zmn": (mk("q0,0,Z=q0,0Z;q0,0,0=q0,00;q0,1,0=q1,e;q1,1,0=q1,e;q1,1,Z=q2,1Z;q2,1,1=q2,11;q2,0,1=q3,e;q3,0,1=q3,e;q3,e,Z=q4,Z", {"q4"}), "01", 10,
            lambda w: any(w == "0" * n + "1" * (n + m) + "0" * m for n in range(1, 9) for m in range(1, 9))),
    "br": (mk("q0,{,Z=q1,{Z;q0,[,Z=q1,[Z;q1,{,{=q1,{{;q1,{,[=q1,{[;q1,[,{=q1,[{;q1,[,[=q1,[[;q1,},{=q1,e;q1,],[=q1,e;q1,e,Z=q0,Z", {"q0"}), "{}[]", 6,
           lambda w: _bal(w)),
    "m1n": (mk("q0,0,Z=q1,Z;q1,0,Z=q1,Z;q1,1,Z=q2,Z;q2,1,Z=q2,Z", {"q2"}), "01", 9, lambda w: w.lstrip("0").strip("1") == "" and "0" in w and "1" in w),
    "mltn": (mk("q0,0,Z=q0,0Z;q0,0,0=q0,00;q0,1,0=q1,e;q1,1,0=q1,e;q1,1,Z=q2,Z;q2,1,Z=q2,Z", {"q2"}), "01", 10,
             lambda w: any(w == "0" * m + "1" * n for m in range(1, 9) for n in range(m + 1, 10))),
})


def _bal(w):
    p = None
    while p != w:
        p, w = w, w.replace("{}", "").replace("[]", "")
    return w == ""


def deterministic(m):
    return all(len(v) == 1 for v in m.delta.values()) and not any(
        a == EPS and any(k[0] == q and k[2] == X and k[1] != EPS for k in m.delta) for q, a, X in m.delta)


for k_ in ("zmn", "br", "m1n", "mltn"):
    m_, s_, n_, p_ = PD[k_]
    pcheck(m_, s_, n_, p_, k_)
assert all(deterministic(PD[k][0]) for k in ("eq", "more", "zmn", "br", "m1n", "mltn")) and deterministic(PDA_ANBN)
PL.update({
    "zmn": ({f"q{i}": (i * 165, 0) for i in range(5)}, {}),
    "br": ({"q0": (0, 0), "q1": (270, 0)}, {("q0", "q1"): dict(bend=.2), ("q1", "q0"): dict(bend=.2), ("q1", "q1"): dict(loop=0)}),
    "m1n": ({f"q{i}": (i * 170, 0) for i in range(3)}, {}),
    "mltn": ({f"q{i}": (i * 190, 0) for i in range(3)}, {}),
})


def pdg(k):
    return _pdg(k)


def pdl(k):
    return _pdl(k)


def ptr(k, w):
    return _ptr(k, w)


def both():
    b = [box(10, 62, 90, 44, "input w", None, "#475569", "#f8fafc"), box(190, 10, 190, 52, "PDA P for L", "state q, stack", "#7c3aed", "#f5f3ff"),
         box(190, 110, 190, 52, "DFA A for R", "state p", "#0f766e", "#f0fdfa"), box(470, 58, 130, 52, "accept", "only if both do", "#16a34a", "#f0fdf4")]
    b += [arrow(102, 76, 186, 38), arrow(102, 94, 186, 134), arrow(382, 38, 466, 76), arrow(382, 134, 466, 94)]
    b.append(text(285, 86, "run together: state (q, p)", 13, "#ea580c", 800))
    return svg_wrap("".join(b), 612, 172)


def br_trace():
    return _ptr("br", "{[]}")
