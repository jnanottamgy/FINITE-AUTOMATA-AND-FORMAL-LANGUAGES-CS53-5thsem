"""SEE Unit 2 answer book: REs, eliminations, R_ij values, pumping splits and minimisations are all checked here."""
import math
import re

from fa import (Diagram, EPS, all_strings, check_lang, dfa_accepts, nfa_accepts, partition_refinement, re_accepts, sname,
                table_filling, reachable)
from figs_see1 import see_dfa, see_table, see_trace, see_nfa, M as M1D  # noqa: F401  (also widens side-loop labels)
from figs_dfa import mk_dfa, table, trace, verify
from figs_nfa import mk_nfa, nfa_table
from figs_conv import (M1, c10_ex1_dfa, c10_ex1_min, c10_ex1_mintable, c10_ex1_pi, merged_dfa, min_table,  # noqa: F401
                       partition_html, rounds_list)
from figs_re import (rehtml, se_ex1, se_ex1_b, se_ex1_b2, se_formula, se_two_state, th_basis, th_concat,  # noqa: F401
                     th_union)
from figs_re import th_star as _th_star
from figs_pl import is_prime, next_prime_at_least, pl_loop, pl_pigeon  # noqa: F401


def th_star():
    return re.sub(r"<figcaption>.*?</figcaption>", "<figcaption><b>R*</b>: the top ε skips R. The bottom ε goes back to repeat R.</figcaption>", _th_star())


def loop_small():
    d = Diagram({"q0": (0, 0), "p": (170, 0), "f": (340, 0)}, start="q0", finals={"f"}, R=20)
    d.edge("q0", "p", "x").edge("p", "p", "y", loop=-90).edge("p", "f", "z")
    return d.render(scale=.85)


def sub(s):
    return re.sub(r"q(\d)", r"q<sub>\1</sub>", s)


def rx(*r):
    return rehtml(" ".join(r))


# ------------------------------------------------ regular expressions asked in the papers
RES = [
    ("(a+b)(a+b)(a+b)*", "ab", lambda w: len(w) >= 2),
    ("0(0+1)*1", "01", lambda w: len(w) > 1 and w[0] == "0" and w[-1] == "1"),
    ("((0+1)(0+1)(0+1))*", "01", lambda w: len(w) % 3 == 0),
    ("(aa)*(bb)*+a(aa)*b(bb)*", "ab", lambda w: re.fullmatch("a*b*", w) and len(w) % 2 == 0),
    ("1*01*(01*01*)*", "01", lambda w: w.count("0") % 2 == 1),
    ("1*(ε+0)1*(ε+0)1*", "01", lambda w: w.count("0") <= 2),
    ("(1+01)*(ε+0)", "01", lambda w: "00" not in w),
    ("(1+01)*(ε+0+00)(1+10)*", "01", lambda w: sum(w[i:i + 2] == "00" for i in range(len(w))) <= 1),
    ("(0+11*00)*(ε+11*+11*0)", "01", lambda w: "101" not in w),
    ("(a+b)(a+b)", "ab", lambda w: len(w) == 2), ("(ε+a+b)(ε+a+b)", "ab", lambda w: len(w) <= 2),
    ("a+ab+abb", "ab", lambda w: w in ("a", "ab", "abb")), ("a(ε+b+bb)", "ab", lambda w: w in ("a", "ab", "abb")),
    ("(a+b)*ab", "ab", lambda w: w.endswith("ab")),
]
for r_, s_, p_ in RES:
    check_lang(s_, 11, lambda w: re_accepts(r_, w), p_, r_)

# ------------------------------------------------ Thompson machines
Z = set()


def tnfa(edges, final, sig, rgx):
    n = mk_nfa({str(q): [Z] * (len(sig) + 1) for q in range(final + 1)}, "0", {str(final)}, list(sig) + [EPS])
    for s, a, t in edges:
        n["delta"].setdefault((str(s), a), set()).add(str(t))
    check_lang(sig, 8 if len(sig) < 3 else 7, lambda w: nfa_accepts(n, w, True), lambda w: re_accepts(rgx, w), rgx)
    return n


E_ = EPS
STARAB = [(0, E_, 1), (1, E_, 2), (1, E_, 4), (2, "a", 3), (4, "b", 5), (3, E_, 6), (5, E_, 6), (6, E_, 1), (6, E_, 7), (0, E_, 7)]
STAR01 = [(s, {"a": "0", "b": "1"}.get(a, a), t) for s, a, t in STARAB]
T = {
    "t26": (tnfa(STARAB + [(7, "a", 8), (8, "b", 9)], 9, "ab", "(a+b)*ab"),
            {0: (0, 80), 1: (90, 80), 2: (175, 20), 3: (265, 20), 4: (175, 140), 5: (265, 140), 6: (350, 80), 7: (440, 80), 8: (530, 80), 9: (620, 80)}),
    "t27": (tnfa([(0, "a", 1), (1, E_, 2), (2, E_, 3), (2, E_, 5), (3, "b", 4), (5, "c", 6), (4, E_, 7), (6, E_, 7), (7, E_, 2), (7, E_, 8), (1, E_, 8)],
                 8, "abc", "a(b+c)*"),
            {0: (0, 80), 1: (90, 80), 2: (180, 80), 3: (265, 20), 4: (355, 20), 5: (265, 140), 6: (355, 140), 7: (440, 80), 8: (530, 80)}),
    "t28": (tnfa(STAR01 + [(7, "1", 8), (8, E_, 9), (8, E_, 11), (9, "0", 10), (11, "1", 12), (10, E_, 13), (12, E_, 13)], 13, "01", "(0+1)*1(0+1)"),
            {0: (0, 80), 1: (80, 80), 2: (155, 20), 3: (235, 20), 4: (155, 140), 5: (235, 140), 6: (310, 80), 7: (390, 80), 8: (470, 80),
             9: (545, 20), 10: (625, 20), 11: (545, 140), 12: (625, 140), 13: (700, 80)}),
}
BND = {"t26": {(6, 1): -.8, (0, 7): -.5}, "t27": {(7, 2): -.8, (1, 8): -.5}, "t28": {(6, 1): -.8, (0, 7): -.5}}


def thom(k):
    n, pos = T[k]
    f = next(iter(n["finals"]))
    d = Diagram({str(q): p for q, p in pos.items()}, start="0", finals={f}, R=17, font=14)
    for (s, a), ts in n["delta"].items():
        for t in ts:
            d.edge(s, t, a, bend=BND[k].get((int(s), int(t)), 0))
    return d.render(maxw=660)


def thom_table(k):
    return nfa_table(T[k][0])


# ------------------------------------------------ state elimination: even a's and even b's
EV = mk_dfa({"q0": ["q1", "q3"], "q1": ["q0", "q2"], "q2": ["q3", "q1"], "q3": ["q2", "q0"]}, "q0", {"q0"}, "ab")
EVRE = "(aa+bb+(ab+ba)(aa+bb)*(ab+ba))*"
check_lang("ab", 12, lambda w: re_accepts(EVRE, w), lambda w: dfa_accepts(EV, w), "even-even")
verify(EV, lambda w: w.count("a") % 2 == 0 and w.count("b") % 2 == 0, "even-even")


def ev(step):
    P = {"q0": (0, 0), "q1": (190, 0), "q3": (0, 140), "q2": (190, 140)}
    b = dict(bend=.16)
    if step == "0":
        d = Diagram(P, start="q0", finals={"q0"}, R=22)
        for s, t, a in [("q0", "q1", "a"), ("q1", "q0", "a"), ("q0", "q3", "b"), ("q3", "q0", "b"), ("q1", "q2", "b"), ("q2", "q1", "b"),
                        ("q2", "q3", "a"), ("q3", "q2", "a")]:
            d.edge(s, t, a, **b)
        return d.render(scale=.95)
    if step == "1":
        P = {"q0": (0, 0), "q2": (280, 0), "q3": (140, 130)}
        d = Diagram(P, start="q0", finals={"q0"}, R=22)
        d.edge("q0", "q0", "aa", loop=-90).edge("q2", "q2", "bb", loop=-90)
        d.edge("q0", "q2", "ab", **b).edge("q2", "q0", "ba", **b)
        d.edge("q0", "q3", "b", **b).edge("q3", "q0", "b", **b).edge("q2", "q3", "a", **b).edge("q3", "q2", "a", **b)
        return d.render(scale=.95)
    d = Diagram({"q0": (0, 0), "q2": (280, 0)}, start="q0", finals={"q0"}, R=22)
    d.edge("q0", "q0", "aa+bb", loop=-90).edge("q2", "q2", "bb+aa", loop=-90)
    d.edge("q0", "q2", "ab+ba", **b).edge("q2", "q0", "ba+ab", **b)
    return d.render(scale=.95)


def ev_table():
    return table(EV)


# ------------------------------------------------ Kleene R_ij^(k)
K = {"k1": (mk_nfa({"q1": [{"q2"}, {"q1"}], "q2": [{"q2"}, {"q2"}]}, "q1", {"q2"}, "01"), "1*0(0+1)*"),
     "k2": (mk_nfa({"q1": [{"q2"}, {"q1"}], "q2": [{"q3"}, {"q1"}], "q3": [{"q3"}, {"q2"}]}, "q1", {"q3"}, "01"), "(1+01)*00(0+10+11(1+01)*00)*"),
     "k3": (mk_nfa({"q1": [{"q2"}, {"q1"}], "q2": [Z, {"q3"}], "q3": [{"q3"}, {"q2"}]}, "q1", {"q3"}, "01"), "1*01(0+11)*")}
for n_, r_ in K.values():
    check_lang("01", 12, lambda w: nfa_accepts(n_, w), lambda w: re_accepts(r_, w), r_)
RIJ = {
    "k1": {"11": ("ε+1", "1*"), "12": ("0", "1*0"), "21": ("∅", "∅"), "22": ("ε+0+1", "ε+0+1")},
    "k2": {"11": ("ε+1", "1*"), "12": ("0", "1*0"), "13": ("∅", "∅", "1*0(11*0)*0"), "21": ("1", "11*"), "22": ("ε", "ε+11*0"),
           "23": ("0", "0"), "31": ("∅", "∅"), "32": ("1", "1"), "33": ("ε+0", "ε+0", "ε+0+1(11*0)*0")},
    "k3": {"11": ("ε+1", "1*"), "12": ("0", "1*0"), "13": ("∅", "∅", "1*01"), "21": ("∅", "∅"), "22": ("ε", "ε"), "23": ("1", "1"),
           "31": ("∅", "∅"), "32": ("1", "1"), "33": ("ε+0", "ε+0", "ε+0+11")},
}


def _path(n, i, j, k, w):
    q = i
    for m, c in enumerate(w):
        t = n["delta"].get((f"q{q}", c))
        if not t:
            return False
        q = int(next(iter(t))[1:])
        if m < len(w) - 1 and q > k:
            return False
    return q == j


for k_, tb in RIJ.items():
    for ij, vals in tb.items():
        for k, r in enumerate(vals):
            check_lang("01", 9, lambda w: r != "∅" and re_accepts(r, w), lambda w: _path(K[k_][0], int(ij[0]), int(ij[1]), k, w), f"{k_} {ij} {k}")
check_lang("01", 12, lambda w: re_accepts("1*0(11*0)*0(ε+0+1(11*0)*0)*", w), lambda w: re_accepts(K["k2"][1], w), "k2 forms")


def rij(k):
    rows = "".join(f'<tr><th class="st">R<sub>{ij}</sub></th><td>{rehtml(v[0])}</td><td>{rehtml(v[1])}</td></tr>' for ij, v in RIJ[k].items())
    return f'<table class="tt"><thead><tr><th class="corner"></th><th>k = 0</th><th>k = 1</th></tr></thead><tbody>{rows}</tbody></table>'


def kfa(k):
    n = K[k][0]
    st = n["states"]
    d = Diagram({q: (i * 170, 0) for i, q in enumerate(st)}, start="q1", finals=n["finals"], R=22)
    m = {}
    for (s, a), ts in n["delta"].items():
        for t in ts:
            m.setdefault((s, t), []).append(a)
    for (s, t), a in m.items():
        d.edge(s, t, ", ".join(sorted(a)), **(dict(loop=-90) if s == t else dict(bend=.2 if (t, s) in m else 0)))
    return d.render(scale=.95)


def kfa_table(k):
    return nfa_table(K[k][0])


# ------------------------------------------------ pumping lemma: every allowed split is broken by the chosen pump
def pump(inL, w_of, k_of, ns=range(1, 8)):
    for n in ns:
        w = w_of(n)
        assert inL(w) and len(w) >= n
        for j in range(1, n + 1):
            for i in range(j):
                x, y, z = w[:i], w[i:j], w[j:]
                assert not inL(x + y * k_of(n, len(y), len(w)) + z), (n, i, j)


def ab(w):
    return (w.count("a"), w.count("b")) if re.fullmatch("a*b*", w) else None


pump(lambda w: ab(w) and ab(w)[0] == ab(w)[1], lambda n: "a" * n + "b" * n, lambda n, y, m: 0)
pump(lambda w: len(w) % 2 == 0 and w == w[::-1], lambda n: "a" * n + "bb" + "a" * n, lambda n, y, m: 0)
pump(lambda w: len(w) % 2 == 0 and w[:len(w) // 2] == w[len(w) // 2:], lambda n: ("a" * n + "b") * 2, lambda n, y, m: 0)
pump(lambda w: is_prime(len(w)), lambda n: "0" * next_prime_at_least(n + 2), lambda n, y, m: m - y)
pump(lambda w: ab(w) and ab(w)[0] > ab(w)[1], lambda n: "a" * (n + 1) + "b" * n, lambda n, y, m: 0)
pump(lambda w: ab(w) and ab(w)[0] != ab(w)[1], lambda n: "a" * n + "b" * (n + math.factorial(n)), lambda n, y, m: 1 + math.factorial(n) // y, range(1, 6))
FACT = {math.factorial(m) for m in range(1, 9)}
pump(lambda w: len(w) in FACT, lambda n: "a" * math.factorial(n), lambda n, y, m: 2, range(2, 7))

# ------------------------------------------------ closure pictures
HAS0 = mk_dfa({"p": ["q", "p"], "q": ["q", "q"]}, "p", {"q"}, "01")
HAS1 = mk_dfa({"r": ["r", "s"], "s": ["s", "s"]}, "r", {"s"}, "01")
PROD = mk_dfa({"pr": ["qr", "ps"], "ps": ["qs", "ps"], "qr": ["qr", "qs"], "qs": ["qs", "qs"]}, "pr", {"qs"}, "01")
verify(PROD, lambda w: "0" in w and "1" in w, "product")
for (x, y) in [(x, y) for x in "pq" for y in "rs"]:
    for a in "01":
        assert PROD["delta"][(x + y, a)] == HAS0["delta"][(x, a)] + HAS1["delta"][(y, a)]


def prod_parts():
    a = Diagram({"p": (0, 0), "q": (140, 0)}, start="p", finals={"q"}, R=21)
    a.edge("p", "p", "1", loop=-90).edge("p", "q", "0").edge("q", "q", "0, 1", loop=-90)
    b = Diagram({"r": (0, 0), "s": (140, 0)}, start="r", finals={"s"}, R=21)
    b.edge("r", "r", "0", loop=-90).edge("r", "s", "1").edge("s", "s", "0, 1", loop=-90)
    return f'<div class="row"><div>{a.render(scale=.95, caption="L: strings with at least one 0")}</div><div>{b.render(scale=.95, caption="M: strings with at least one 1")}</div></div>'


def prod_dfa():
    d = Diagram({"pr": (0, 0), "ps": (190, 0), "qr": (0, 125), "qs": (190, 125)}, start="pr", finals={"qs"}, R=22)
    d.edge("pr", "ps", "1").edge("pr", "qr", "0", side=-1).edge("ps", "ps", "1", loop=0).edge("ps", "qs", "0").edge("qr", "qr", "0", loop=180)
    d.edge("qr", "qs", "1").edge("qs", "qs", "0, 1", loop=0)
    return d.render(scale=.95, caption="Product DFA for L ∩ M. Only qs is final, because q and s are both final.")


def prod_table():
    return table(PROD)


def comp_pair():
    out = []
    for f, c in (({"q1"}, "L: strings ending in 1"), ({"q0"}, "Complement of L: strings not ending in 1")):
        d = Diagram({"q0": (0, 0), "q1": (150, 0)}, start="q0", finals=f, R=21)
        d.edge("q0", "q0", "0", loop=-90).edge("q1", "q1", "1", loop=-90).edge("q0", "q1", "1", bend=.2).edge("q1", "q0", "0", bend=.2)
        out.append(f"<div>{d.render(scale=.95, caption=c)}</div>")
    return f'<div class="row">{"".join(out)}</div>'


REV = mk_nfa({"r": [Z, {"q"}], "q": [{"p"}, Z], "p": [{"p"}, {"p"}]}, "r", {"p"}, "01")
check_lang("01", 10, lambda w: nfa_accepts(REV, w), lambda w: w[::-1].endswith("01"), "reversal")


def rev_pair():
    a = Diagram({"p": (0, 0), "q": (125, 0), "r": (250, 0)}, start="p", finals={"r"}, R=21)
    a.edge("p", "p", "0, 1", loop=-90).edge("p", "q", "0").edge("q", "r", "1")
    b = Diagram({"p": (0, 0), "q": (125, 0), "r": (250, 0)}, start="r", finals={"p"}, R=21, start_dir=0)
    b.edge("p", "p", "0, 1", loop=-90).edge("q", "p", "0", side=-1).edge("r", "q", "1", side=-1)
    return (f'<div class="row"><div>{a.render(scale=.95, caption="L: strings ending in 01")}</div>'
            f'<div>{b.render(scale=.95, caption="Reverse of L: strings starting with 10")}</div></div>')


# homomorphism examples
assert "".join({"0": "ab", "1": ""}[c] for c in "0011") == "abab"
check_lang("ab", 8, lambda w: re.fullmatch("(00|1)*", "".join({"a": "01", "b": "10"}[c] for c in w)), lambda w: re_accepts("(ba)*", w), "inverse hom")


def eq_pair():
    a = Diagram({"A": (0, 0), "B": (150, 0)}, start="A", finals={"A"}, R=21)
    a.edge("A", "A", "0", loop=-90).edge("B", "B", "1", loop=-90).edge("A", "B", "1", bend=.2).edge("B", "A", "0", bend=.2)
    b = Diagram({"C": (0, 0), "D": (150, 0), "E": (75, 115)}, start="C", finals={"C", "D"}, R=21)
    b.edge("C", "D", "0").edge("D", "D", "0", loop=-90).edge("C", "E", "1", bend=.18).edge("E", "C", "0", bend=.18).edge("D", "E", "1").edge("E", "E", "1", loop=0)
    return f'<div class="row"><div>{a.render(scale=.95, caption="DFA 1")}</div><div>{b.render(scale=.95, caption="DFA 2")}</div></div>'


_1 = mk_dfa({"A": ["A", "B"], "B": ["A", "B"]}, "A", {"A"}, "01")
_2 = mk_dfa({"C": ["D", "E"], "D": ["D", "E"], "E": ["C", "E"]}, "C", {"C", "D"}, "01")
check_lang("01", 11, lambda w: dfa_accepts(_1, w), lambda w: dfa_accepts(_2, w), "equivalent DFAs")

# ------------------------------------------------ minimisation
MN = {"m37": (mk_dfa({"q0": ["q1", "q3"], "q1": ["q2", "q4"], "q2": ["q1", "q4"], "q3": ["q2", "q4"], "q4": ["q4", "q4"]}, "q0", {"q4"}, "01"),
              [["q0"], ["q1", "q2", "q3"], ["q4"]]),
      "m38": (mk_dfa({"q0": ["q1", "q2"], "q1": ["q3", "q4"], "q2": ["q5", "q5"], "q3": ["q3", "q4"], "q4": ["q5", "q5"], "q5": ["q6", "q5"],
                      "q6": ["q6", "q6"]}, "q0", {"q1", "q2", "q3", "q4"}, "01"), [["q0"], ["q1", "q3"], ["q2", "q4"], ["q5", "q6"]]),
      "m38b": (mk_dfa({"q0": ["q1", "q5"], "q1": ["q0", "q3"], "q2": ["q1", "q4"], "q3": ["q5", "q5"], "q4": ["q3", "q3"], "q5": ["q5", "q5"]},
                      "q0", {"q3", "q5"}, "ab"), [["q0", "q1"], ["q3", "q5"]])}
MR = {}
for k_, (d_, want) in MN.items():
    st_ = reachable(d_)
    mk_, cl_ = table_filling(d_, st_)
    assert sorted(cl_) == want, cl_
    md_ = merged_dfa(d_, cl_)
    check_lang(d_["sigma"], 11, lambda w: dfa_accepts(md_, w), lambda w: dfa_accepts(d_, w), k_)
    MR[k_] = (st_, mk_, cl_, md_)


def mtable(k):
    return table(MN[k][0])


def mtf(k):
    return sub(min_table(MN[k][0], MR[k][0], MR[k][1]))


def mrounds(k):
    return sub(rounds_list(MN[k][0], MR[k][1], MR[k][0]))


def _nm(s):
    q = re.findall(r"q\d", s)
    return "{" + ",".join(q) + "}"


def mmin(k):
    md = MR[k][3]
    pos = {"m37": {"q0": (0, 0), "q1q2q3": (150, 0), "q4": (150, 100)},
           "m38": {"q0": (0, 0), "q1q3": (165, 0), "q2q4": (165, 105), "q5q6": (0, 105)},
           "m38b": {"q0q1": (0, 0), "q3q5": (200, 0)}}[k]
    d = Diagram(pos, start=md["start"], finals=md["finals"], R=22, labels={s: _nm(s) for s in pos})
    m = {}
    for (s, a), t in md["delta"].items():
        m.setdefault((s, t), []).append(a)
    for (s, t), a in m.items():
        d.edge(s, t, ", ".join(a), **(dict(loop=180 if s in ("q5q6", "q4") else -90) if s == t else dict(side=1)))
    return d.render(scale=.95)


def mmintable(k):
    from fa import trans_table
    md = MR[k][3]
    nm = lambda s: "{" + ", ".join(sname(q) for q in re.findall(r"q\d", s)) + "}"  # noqa: E731
    return trans_table(md["states"], md["sigma"], lambda q, a: nm(md["delta"][(q, a)]), md["start"], md["finals"], rowlabel=nm)
