"""Chapter 17: practice-question answer keys (all computed and verified)."""
from fa import (EPS, check_lang, dfa_accepts, nfa_accepts, re_accepts, subset_construction, table_filling, eclose)
from figs_conv import lazy_table, name_map, verify_sc, min_table, merged_dfa
from figs_dfa import mk_dfa
from figs_nfa import mk_nfa, nfa_table, eclose_table
from figs_pl import PROBLEMS  # noqa: F401  (ensures pumping checks ran)
from figs_dfa import EX21

# P1: Hopcroft Exercise 2.3.2
K1 = mk_nfa({"p": [{"q", "s"}, {"q"}], "q": [{"r"}, {"q", "r"}], "r": [{"s"}, {"p"}], "s": [set(), {"p"}]}, "p",
            {"q", "s"}, "01")
K1_SC = subset_construction(K1)
verify_sc(K1, K1_SC, False, "practice 2.3.2")
K1_NM = name_map(K1_SC)


def k1_nfa():
    return nfa_table(K1)


def k1_ans():
    return lazy_table(K1, K1_SC, names=K1_NM)


def k1_count():
    return str(len(K1_SC["order"]))


# P2: ε-NFA practice
K2 = mk_nfa({"A": [{"B"}, {"A"}, set()], "B": [set(), {"C"}, {"B"}], "C": [{"A"}, set(), {"C"}]}, "A", {"C"},
            [EPS, "a", "b"])
K2_SC = subset_construction(K2, eps=True)
verify_sc(K2, K2_SC, True, "practice eNFA", maxlen=9)
K2_NM = name_map(K2_SC)


def k2_nfa():
    return nfa_table(K2)


def k2_eclose():
    return eclose_table(K2)


def k2_ans():
    return lazy_table(K2, K2_SC, eps=True, names=K2_NM, show_move=True)


# P3: minimise a 6-state DFA (two copies of the divisible-by-3 machine)
_names = {(0, 0): "A", (1, 0): "B", (2, 0): "C", (0, 1): "D", (1, 1): "E", (2, 1): "F"}
_rows = {}
for (r, c), nm in _names.items():
    _rows[nm] = [_names[((2 * r + b) % 3, 1 - c)] for b in (0, 1)]
K3 = mk_dfa({k: _rows[k] for k in "ABCDEF"}, "A", {"A", "D"}, "01")
check_lang("01", 12, lambda w: dfa_accepts(K3, w), lambda w: (int(w, 2) if w else 0) % 3 == 0, "practice min")
K3_marks, K3_classes = table_filling(K3)
assert sorted(map(sorted, K3_classes)) == [["A", "D"], ["B", "E"], ["C", "F"]]
K3_min = merged_dfa(K3, K3_classes)
check_lang("01", 12, lambda w: dfa_accepts(K3_min, w), lambda w: dfa_accepts(K3, w), "practice min result")


def k3_table():
    from fa import trans_table
    return trans_table(K3["states"], K3["sigma"], lambda q, a: K3["delta"][(q, a)], "A", K3["finals"])


def k3_tf():
    return min_table(K3, K3["states"], K3_marks)


# P4: state elimination on the "contains 01" DFA
K4_RE = "1*00*1(0+1)*"
check_lang("01", 12, lambda w: re_accepts(K4_RE, w), lambda w: dfa_accepts(EX21, w), "practice SE")

# P5, P6: extra pumping problems (checked like the 10 main ones)
EXTRA = {
    "0n12n": dict(L=lambda s: (lambda n0: s == "0" * n0 + "1" * (2 * n0))(s.count("0")),
                  w=lambda n: "0" * n + "1" * (2 * n), k=0),
    "anbm_n_gt_m": dict(L=lambda s: (lambda i, j: s == "a" * i + "b" * j and i > j)(s.count("a"), s.count("b")),
                        w=lambda n: "a" * (n + 1) + "b" * n, k=0),
}
for name, P_ in EXTRA.items():
    for n in range(1, 9):
        w = P_["w"](n)
        assert P_["L"](w) and len(w) >= n
        for j in range(1, n + 1):
            for i in range(j):
                assert not P_["L"](w[:i] + w[i:j] * P_["k"] + w[j:]), (name, n, i, j)

# P7, P8: RE writing
K7 = "(ε+a+b)(ε+a+b)(ε+a+b)"
check_lang("ab", 8, lambda w: re_accepts(K7, w), lambda w: len(w) <= 3, "len<=3")
K8 = "(0+10)*(ε+1)"
check_lang("01", 12, lambda w: re_accepts(K8, w), lambda w: "11" not in w, "no 11")
