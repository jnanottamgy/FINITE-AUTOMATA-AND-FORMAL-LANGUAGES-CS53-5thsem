"""SEE Unit 3 answer book: every grammar, derivation, tree and PDA is checked before it is drawn."""
import itertools
import re

import figs_see1  # noqa: F401  (widens side-loop labels)
from cfg import EPS, Grammar, check_pred, derivation_html, lmd, rmd, tree_from_lmd
from fa import Diagram
from figs_u3 import (F_LR_L, F_LR_R, G_LR, PDA_2C, PDA_A2B, PDA_ABC, PDA_ANBN, _blocks, count_lmds, det_trace, gbox,  # noqa: F401
                     u3_2c_delta, u3_2c_g, u3_2c_trace, u3_a2b_diag, u3_a2b_trace, u3_abc_delta, u3_abc_diag, u3_abc_trace,
                     u3_amb_expr_d1, u3_amb_expr_d2, u3_amb_expr_g, u3_amb_expr_trees, u3_g_lr, u3_lmd_aabb, u3_pda_anbn_delta,
                     u3_pda_anbn_diag, u3_pda_anbn_trace, u3_pda_model, u3_pyq2b_d1, u3_pyq2b_d2, u3_pyq2b_g, u3_pyq2b_trees,
                     u3_rmd_aabb, u3_tree_aabb)
from pda import PDA, check as pcheck, delta_list_html, from_cfg, trace_table
from trees import tree_svg

G = {k: Grammar.parse(t) for k, t in {
    "aAS": "S -> a A S | a\nA -> S b A | S S | b a",
    "aB": "S -> a B | b A\nA -> a S | b A A | a\nB -> b S | a B B | b",
    "abc": "S -> A B C\nA -> a A | ε\nB -> b B | ε\nC -> c C | ε",
    "xy": "E -> E + E | E * E | E - E | x | y",
    "Sa": "S -> a | S a | b S S | S S b | S b S",
    "op": "S -> S + S | S - S | S * S | ( S ) | a",
    "ABA": "S -> A B A\nA -> a A | ε\nB -> b B | ε",
    "ABAu": "S -> a S | T | ε\nT -> b T | b U\nU -> a U | ε",
    "anbn": "S -> a S b | ε", "wwr": "S -> a S a | b S b | ε",
    "neq": "S -> A C | C B\nC -> a C b | ε\nA -> a A | a\nB -> b B | b",
    "awwrb": "S -> a S b | a A b\nA -> a A a | b A b | ε",
    "same": "S -> 0 A 0 | 1 A 1 | 0 | 1\nA -> 0 A | 1 A | ε",
    "mid0": "S -> 0 S 0 | 0 S 1 | 1 S 0 | 1 S 1 | 0",
    "one": "S -> E a E\nE -> a E b E | b E a E | ε",
    "nanb": "S -> P | Q\nP -> E a P | E a E\nQ -> E b Q | E b E\nE -> a E b E | b E a E | ε",
    "jik": "S -> A B C\nA -> 0 A 1 | ε\nB -> 1 B | 1\nC -> 1 C 0 | ε",
    "ijk": "S -> X C | A Y\nX -> a X b | D | F\nD -> a D | a\nF -> b F | b\nC -> c C | ε\nA -> a A | ε\nY -> b Y c | F | H\nH -> c H | c",
    "p1": "S -> a A\nA -> a A | b A | a | b", "p2": "S -> a A B C\nA -> a B | a\nB -> b A | b\nC -> a",
    "p3": "S -> a A B A | a B B\nA -> b A | b\nB -> c B | c", "p4": "S -> a A B B | a A A\nA -> a B B | a\nB -> b B B | A\nC -> a",
    "back": "S -> P\nP -> a Q T\nQ -> a Q R | b\nR -> b\nT -> ε",
}.items()}
na, nb = (lambda w: w.count("a")), (lambda w: w.count("b"))


def _anwwr(w):
    for n in range(1, len(w) // 2 + 1):
        m = w[n:len(w) - n]
        if w[:n] == "a" * n and w[len(w) - n:] == "b" * n and len(m) % 2 == 0 and m == m[::-1]:
            return True
    return False


def B(w, s):
    return _blocks(w, s)


for k_, s_, n_, p_ in [
    ("anbn", "ab", 9, lambda w: w == "a" * (len(w) // 2) + "b" * (len(w) // 2)), ("wwr", "ab", 9, lambda w: len(w) % 2 == 0 and w == w[::-1]),
    ("neq", "ab", 9, lambda w: B(w, "ab") and B(w, "ab")[0] != B(w, "ab")[1]), ("awwrb", "ab", 9, _anwwr),
    ("same", "01", 8, lambda w: w and w[0] == w[-1]), ("mid0", "01", 8, lambda w: len(w) % 2 == 1 and w[len(w) // 2] == "0"),
    ("one", "ab", 8, lambda w: na(w) == nb(w) + 1), ("nanb", "ab", 8, lambda w: na(w) != nb(w)),
    ("jik", "01", 8, lambda w: any(w == "0" * i + "1" * j + "0" * k for i in range(9) for k in range(9) for j in range(i + k + 1, 9))),
    ("ijk", "abc", 6, lambda w: (lambda c: c and (c[0] != c[1] or c[1] != c[2]))(B(w, "abc"))),
    ("abc", "abc", 6, lambda w: B(w, "abc") is not None),
    ("ABA", "ab", 7, lambda w: re.fullmatch("a*b*a*", w)), ("ABAu", "ab", 7, lambda w: re.fullmatch("a*b*a*", w)),
    ("back", "ab", 9, lambda w: w and w == "a" * (len(w) // 2) + "b" * (len(w) // 2)),
]:
    check_pred(G[k_], s_, n_, p_, k_)
assert not G["abc"].accepts("aabbba")
assert all(count_lmds(G["ABAu"], "".join(t)) <= 1 for n in range(7) for t in itertools.product("ab", repeat=n))


def pr(*steps):
    out = []
    for s in steps:
        h, b = s.split(">")
        out.append((h, " ".join(b) if b != "e" else EPS))
    return out


DV = {  # leftmost derivations
    "aabbaa": ("aAS", pr("S>aAS", "A>SbA", "S>a", "A>ba", "S>a")), "aaaa": ("aAS", pr("S>aAS", "A>SS", "S>a", "S>a", "S>a")),
    "long": ("aB", pr("S>aB", "B>aBB", "B>aBB", "B>bS", "S>bA", "A>a", "B>b", "B>bS", "S>bA", "A>a")),
    "aabbbc": ("abc", pr("S>ABC", "A>aA", "A>aA", "A>e", "B>bB", "B>bB", "B>bB", "B>e", "C>cC", "C>e")),
    "xy": ("xy", pr("E>E-E", "E>E+E", "E>x", "E>E*E", "E>y", "E>x", "E>y")),
    "am1": ("aB", pr("S>aB", "B>aBB", "B>bS", "S>aB", "B>b", "B>b")), "am2": ("aB", pr("S>aB", "B>aBB", "B>b", "B>aBB", "B>b", "B>b")),
    "sa1": ("Sa", pr("S>SSb", "S>a", "S>Sa", "S>a")), "sa2": ("Sa", pr("S>SSb", "S>Sa", "S>a", "S>a")),
    "op1": ("op", pr("S>S+S", "S>a", "S>S-S", "S>(S)", "S>S*S", "S>a", "S>a", "S>a")),
    "op2": ("op", pr("S>S-S", "S>S+S", "S>a", "S>(S)", "S>S*S", "S>a", "S>a", "S>a")),
    "ab1": ("ABA", pr("S>ABA", "A>aA", "A>e", "B>e", "A>e")), "ab2": ("ABA", pr("S>ABA", "A>e", "B>e", "A>aA", "A>e")),
    "neq": ("neq", pr("S>AC", "A>a", "C>aCb", "C>e")), "awwrb": ("awwrb", pr("S>aSb", "S>aAb", "A>bAb", "A>e")),
    "same": ("same", pr("S>0A0", "A>1A", "A>e")), "mid0": ("mid0", pr("S>1S0", "S>0S1", "S>0")),
    "one": ("one", pr("S>EaE", "E>bEaE", "E>e", "E>e", "E>e")), "nanb": ("nanb", pr("S>P", "P>EaP", "E>e", "P>EaE", "E>e", "E>e")),
    "jik": ("jik", pr("S>ABC", "A>0A1", "A>e", "B>1", "C>1C0", "C>e")), "ijk": ("ijk", pr("S>XC", "X>aXb", "X>D", "D>a", "C>cC", "C>e")),
    "anbn": ("anbn", pr("S>aSb", "S>aSb", "S>e")), "wwr": ("wwr", pr("S>aSa", "S>bSb", "S>e")),
}
for a_, b_, w_ in [("am1", "am2", "aababb"), ("sa1", "sa2", "aaab"), ("op1", "op2", "a+(a*a)-a"), ("ab1", "ab2", "a")]:
    fa_, fb_ = lmd(G[DV[a_][0]], DV[a_][1]), lmd(G[DV[b_][0]], DV[b_][1])
    assert "".join(fa_[-1]) == "".join(fb_[-1]) == w_ and tree_from_lmd(G[DV[a_][0]], DV[a_][1]) != tree_from_lmd(G[DV[b_][0]], DV[b_][1])
for k_, w_ in [("aabbaa", "aabbaa"), ("aaaa", "aaaa"), ("long", "aaabbabbba"), ("aabbbc", "aabbbc"), ("xy", "x+y*x-y"), ("neq", "aab"), ("awwrb", "aabbbb"),
               ("same", "010"), ("mid0", "10010"), ("one", "baa"), ("nanb", "aa"), ("jik", "01110"), ("ijk", "aabc")]:
    assert "".join(lmd(G[DV[k_][0]], DV[k_][1])[-1]) == w_, (k_, lmd(G[DV[k_][0]], DV[k_][1])[-1])


def gr(k):
    return gbox(G[k])


def dl(k):
    return derivation_html(lmd(G[DV[k][0]], DV[k][1]))


def _rp(t):
    lab, kids = t
    yield lab, " ".join(k if isinstance(k, str) else k[0] for k in kids)
    for k in reversed(kids):
        if not isinstance(k, str):
            yield from _rp(k)


def dr(k):
    g = G[DV[k][0]]
    forms = rmd(g, list(_rp(tree_from_lmd(g, DV[k][1]))))
    assert forms[-1] == lmd(g, DV[k][1])[-1]
    return derivation_html(forms, lm=False)


def tr(k, dx="36", dy="48"):
    return tree_svg(tree_from_lmd(G[DV[k][0]], DV[k][1]), dx=int(dx), dy=int(dy), scale=.95)


def two(a, b, dx="34", dy="46"):
    return f'<div class="row top"><div>{tr(a, dx, dy)}</div><div>{tr(b, dx, dy)}</div></div>'


# ---------------------------------------------------------------- PDAs
Z = "Z0"


def mk(txt, finals, accept="final", start="q0"):
    d = {}
    for t in txt.split(";"):
        l, r = t.split("=")
        q, a, X = l.strip().split(",")
        p, g = r.strip().split(",")
        sy = tuple(Z if c == "Z" else c for c in g) if g != "e" else ()
        d.setdefault((q, EPS if a == "e" else a, Z if X == "Z" else X), []).append((p, sy))
    return PDA(d, start, finals=finals, accept=accept)


PD = {
    "wwr": (mk("q0,0,Z=q0,0Z;q0,1,Z=q0,1Z;q0,0,0=q0,00;q0,0,1=q0,01;q0,1,0=q0,10;q0,1,1=q0,11;q0,e,Z=q1,Z;q0,e,0=q1,0;q0,e,1=q1,1;"
               "q1,0,0=q1,e;q1,1,1=q1,e;q1,e,Z=q2,Z", {"q2"}), "01", 8, lambda w: len(w) % 2 == 0 and w == w[::-1]),
    "eq": (mk("q0,a,Z=q1,AZ;q0,b,Z=q1,BZ;q1,a,A=q1,AA;q1,b,B=q1,BB;q1,a,B=q1,e;q1,b,A=q1,e;q1,e,Z=q0,Z", {"q0"}), "ab", 9, lambda w: na(w) == nb(w)),
    "a2b1": (mk("q0,a,Z=q0,aaZ;q0,a,a=q0,aaa;q0,b,Z=q2,Z;q0,b,a=q1,e;q1,b,a=q1,e;q1,b,Z=q2,Z", {"q2"}), "ab", 10,
             lambda w: (lambda c: c and c[1] == 2 * c[0] + 1)(B(w, "ab"))),
    "mck": (mk("q0,a,Z=q0,aaZ;q0,a,a=q0,aaa;q0,b,a=q1,e;q1,b,a=q1,e;q1,c,Z=q2,Z;q2,c,Z=q3,Z;q3,c,Z=q3,Z", {"q3"}), "abc", 8,
            lambda w: (lambda c: c and c[0] >= 1 and c[1] == 2 * c[0] and c[2] >= 2)(B(w, "abc"))),
    "more": (mk("q0,a,Z=q1,Z;q0,b,Z=q0,BZ;q0,a,B=q0,e;q0,b,B=q0,BB;q1,a,Z=q1,AZ;q1,b,Z=q0,Z;q1,a,A=q1,AA;q1,b,A=q1,e", {"q1"}), "ab", 9,
             lambda w: na(w) > nb(w)),
    "a2": (mk("q0,a,Z=q0,AZ;q0,a,A=q0,AA;q0,a,B=q0,e;q0,b,Z=q0,BBZ;q0,b,B=q0,BBB;q0,b,A=q1,e;q1,e,A=q0,e;q1,e,Z=q0,BZ;q0,e,Z=q2,Z", {"q2"}), "ab", 9,
           lambda w: na(w) == 2 * nb(w)),
}
for k_, (m_, s_, n_, p_) in PD.items():
    pcheck(m_, s_, n_, p_, k_)
assert not PD["wwr"][0].accepts("1101")
CF = {k: from_cfg(G[k]) for k in ("p1", "p2", "p3", "p4")}
for k_, s_ in (("p1", "ab"), ("p2", "ab"), ("p3", "abc"), ("p4", "ab")):
    pcheck(CF[k_], s_, 6 if s_ == "abc" else 7, G[k_].accepts, k_)


def _m(k):
    return CF[k] if k in CF else PD[k][0]


def pdl(k):
    m = _m(k)
    if k in CF:
        return delta_list_html(m, [x for x in m.delta if x[1] == EPS] + [x for x in m.delta if x[1] != EPS])
    return delta_list_html(m)


def ptr(k, w):
    return trace_table(_m(k), w)


def anbn_reject():
    assert not PDA_ANBN.accepts("aabbb")
    return det_trace(PDA_ANBN, "aabbb")


def _lab(a, X, g):
    s = lambda t: "".join("Z₀" if c == Z else c for c in t) or EPS  # noqa: E731
    return f"{a}, {s((X,))} / {s(g)}"


PL = {
    "wwr": ({"q0": (0, 0), "q1": (240, 0), "q2": (440, 0)}, {}),
    "eq": ({"q0": (0, 0), "q1": (270, 0)}, {("q0", "q1"): dict(bend=.2), ("q1", "q0"): dict(bend=.2), ("q1", "q1"): dict(loop=0)}),
    "a2b1": ({"q0": (0, 0), "q1": (220, 0), "q2": (430, 0)}, {("q0", "q2"): dict(bend=-.3)}),
    "mck": ({"q0": (0, 0), "q1": (180, 0), "q2": (350, 0), "q3": (520, 0)}, {}),
    "more": ({"q0": (0, 0), "q1": (270, 0)}, {("q0", "q1"): dict(bend=.2), ("q1", "q0"): dict(bend=.2)}),
    "a2": ({"q0": (0, 0), "q1": (270, 0), "q2": (0, 130)}, {("q0", "q1"): dict(bend=.14), ("q1", "q0"): dict(bend=.14), ("q0", "q2"): dict(side=-1)}),
}


def pdg(k):
    m = PD[k][0]
    pos, opts = PL[k]
    d = Diagram(pos, start="q0", finals=m.finals, R=22)
    ed = {}
    for (q, a, X), v in m.delta.items():
        for p, g in v:
            ed.setdefault((q, p), []).append(_lab(a, X, g))
    for (s, t), l in ed.items():
        o = dict(opts.get((s, t), {}))
        if s == t:
            o.setdefault("loop", -90)
        d.edge(s, t, l, **o)
    return d.render(scale=.95)


def pf_pic():
    """P_F simulates P_N (HMU Fig. 6.4)."""
    d = Diagram({"p0": (0, 0), "q0": (190, 0), "r1": (330, -38), "r2": (330, 38), "pf": (520, 0)}, start="p0", finals={"pf"}, R=20,
                labels={"p0": "p0", "q0": "q0", "r1": "", "r2": "", "pf": "pf"})
    d.edge("p0", "q0", ["ε, X₀ / Z₀X₀"]).edge("r1", "pf", ["ε, X₀ / ε"]).edge("r2", "pf", ["ε, X₀ / ε"], side=-1)
    d.extra.append('<rect x="155" y="-78" width="212" height="156" rx="22" fill="#eef2ff" fill-opacity="0.3" stroke="#4f46e5" stroke-width="1.8" stroke-dasharray="6 4"/>')
    d.note(228, -60, "PN (all its moves)", "#4f46e5", 13, 800)
    d.note(260, 84, " ", "#4f46e5")
    d.note(260, -84, " ", "#4f46e5")
    return d.render(scale=.95, caption="P<sub>F</sub>: put X₀ under the stack, run P<sub>N</sub>, and go to p<sub>f</sub> when X₀ is seen again.")
