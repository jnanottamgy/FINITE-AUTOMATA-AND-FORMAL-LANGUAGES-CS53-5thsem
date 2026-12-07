"""Unit 4 figures: simplification (ε, unit, useless), CNF, pumping lemma for CFLs. All verified."""
import itertools
import math

from cfg import Grammar, check_same, check_pred, sym_html, body_html, EPS
from trees import svg_wrap, text

L = 8


def gbox(g, title=None, highlight=()):
    t = f"<div class='gtitle'>{title}</div>" if title else ""
    return f"<div class='gbox'>{t}{g.html(highlight=highlight)}</div>"


def set_html(xs, order=None):
    xs = list(xs)
    if order:
        xs.sort(key=lambda v: order.index(v) if v in order else 99)
    return "{" + ", ".join(sym_html(x) for x in xs) + "}"


# ======================================================== useless symbols

G_USE = Grammar.parse("""S -> A B | C A
A -> a
B -> B C | A B
C -> a B | b""")
GEN, GEN_ROUNDS = G_USE.generating(trace=True)
assert "B" not in GEN and {"S", "A", "C"} <= GEN
G_USE1 = Grammar({h: [b for b in bs if all(s in GEN for s in b)] for h, bs in G_USE.rules.items() if h in GEN},
                 "S", [h for h in G_USE.order if h in GEN])
REACH = G_USE1.reachable()
G_USE2 = G_USE.remove_useless()
check_same(G_USE, G_USE2, "ab", 8, what="useless")
assert sorted(G_USE2.productions()) == sorted([("S", ("C", "A")), ("A", ("a",)), ("C", ("b",))])


def u4_use_g():
    return gbox(G_USE)


def u4_use_gen():
    rows = ["<tr><td>Basis</td><td>every terminal is generating</td><td>{a, b}</td></tr>"]
    for i, r in enumerate(GEN_ROUNDS, 1):
        why = []
        for v in r:
            body = next(b for b in G_USE.rules[v] if all(s in GEN for s in b))
            why.append(f"{sym_html(v)} → {body_html(body)}")
        rows.append(f"<tr><td>Round {i}</td><td>{', '.join(why)}</td><td>add {set_html(r)}</td></tr>")
    return ("<table class='grid'><thead><tr><th>Step</th><th class='l'>Because of</th><th class='l'>Generating so far</th></tr></thead>"
            "<tbody>" + "".join(rows) + "</tbody></table>")


def u4_use_g1():
    return gbox(G_USE1, "after removing B (not generating)")


def u4_use_g2():
    return gbox(G_USE2, "after removing unreachable symbols = final")


G_ORD = Grammar.parse("""S -> A B | a
A -> b""")
G_ORD_OK = G_ORD.remove_useless()
assert list(G_ORD_OK.productions()) == [("S", ("a",))]


def u4_ord_g():
    return gbox(G_ORD)


# ======================================================== ε-productions (PYQ 3b)

G_3B = Grammar.parse("""S -> A B C | b D
A -> B C | b
B -> b | ε
C -> c | ε
D -> d""")
NULL_3B, NULL_ROUNDS = G_3B.nullable(trace=True)
G_3B2 = G_3B.eliminate_eps()
check_same(G_3B, G_3B2, "abcd", 7, drop_eps=True, what="PYQ 3b")
assert G_3B.accepts("") and not G_3B2.accepts("")
assert NULL_3B == {"S", "A", "B", "C"}


def u4_3b_g():
    return gbox(G_3B)


def u4_3b_null():
    rows = []
    for i, r in enumerate(NULL_ROUNDS):
        why = []
        for v in r:
            body = next(b for b in G_3B.rules[v] if all(s in NULL_3B for s in b))
            why.append(f"{sym_html(v)} → {body_html(body)}")
        label = "Basis" if i == 0 else f"Round {i}"
        rows.append(f"<tr><td>{label}</td><td>{', '.join(why)}</td><td>add {set_html(r)}</td></tr>")
    return ("<table class='grid'><thead><tr><th>Step</th><th class='l'>Because of</th><th class='l'>Nullable</th></tr></thead>"
            "<tbody>" + "".join(rows) + "</tbody></table>")


def u4_3b_new():
    return gbox(G_3B2, "ε-free grammar G₁")


# ======================================================== unit productions (PYQ 3c)

G_3C = Grammar.parse("""S -> A B
A -> a
B -> C | b
C -> D
D -> E | b C
E -> d | A b""")
PAIRS_3C = G_3C.unit_pairs()
G_3C2 = G_3C.eliminate_units()
check_same(G_3C, G_3C2, "abd", 8, what="PYQ 3c")
G_3C3 = G_3C2.remove_useless()
check_same(G_3C, G_3C3, "abd", 8, what="PYQ 3c useless")
assert ("B", "E") in PAIRS_3C and ("C", "E") in PAIRS_3C and ("S", "A") not in PAIRS_3C


def u4_3c_g():
    return gbox(G_3C)


def u4_3c_pairs():
    order = G_3C.order
    nontriv = sorted([p for p in PAIRS_3C if p[0] != p[1]], key=lambda p: (order.index(p[0]), order.index(p[1])))
    how = {
        ("B", "C"): "B → C", ("C", "D"): "C → D", ("D", "E"): "D → E",
        ("B", "D"): "B → C → D", ("C", "E"): "C → D → E", ("B", "E"): "B → C → D → E",
    }
    rows = "".join(f"<tr><td>({sym_html(a)}, {sym_html(b)})</td><td>{how.get((a, b), '')}</td></tr>" for a, b in nontriv)
    return ("<table class='grid c'><thead><tr><th>Unit pair</th><th>via unit productions</th></tr></thead><tbody>"
            + rows + "</tbody></table>")


def u4_3c_new():
    return gbox(G_3C2, "after eliminating unit productions")


def u4_3c_final():
    return gbox(G_3C3, "optional: D and E are now unreachable, so drop them")


# ======================================================== CNF

def cnf_check(g_orig, g_cnf, sigma, maxlen=8, what=""):
    assert g_cnf.is_cnf(), f"{what} is not in CNF"
    check_same(g_orig, g_cnf, sigma, maxlen, drop_eps=True, what=what)


G_1B = Grammar.parse("""S -> 0 A | 1 B
A -> 0 A A | 1 S | 1
B -> 1 B B | 0 S | 0""")
G_1B_S2 = Grammar.parse("""S -> C0 A | C1 B
A -> C0 A A | C1 S | 1
B -> C1 B B | C0 S | 0
C0 -> 0
C1 -> 1""")
G_1B_CNF = Grammar.parse("""S -> C0 A | C1 B
A -> C0 D1 | C1 S | 1
B -> C1 D2 | C0 S | 0
D1 -> A A
D2 -> B B
C0 -> 0
C1 -> 1""")
check_same(G_1B, G_1B_S2, "01", 10, what="1b step2")
cnf_check(G_1B, G_1B_CNF, "01", 10, "PYQ 1b")
check_pred(G_1B, "01", 10, lambda w: len(w) >= 2 and w.count("0") == w.count("1"), "1b language")


def u4_1b_g():
    return gbox(G_1B)


def u4_1b_s2():
    return gbox(G_1B_S2, "step 2: terminals in long bodies replaced", highlight=("C0", "C1"))


def u4_1b_cnf():
    return gbox(G_1B_CNF, "final CNF grammar", highlight=("D1", "D2", "A", "B"))


G_C2 = Grammar.parse("""S -> A B a
A -> a a b
B -> A c""")
G_C2_CNF = Grammar.parse("""S -> A D1
D1 -> B Ca
A -> Ca D2
D2 -> Ca Cb
B -> A Cc
Ca -> a
Cb -> b
Cc -> c""")
cnf_check(G_C2, G_C2_CNF, "abc", 12, "CNF ex2")
assert G_C2.accepts("aabaabca")


def u4_c2_g():
    return gbox(G_C2)


def u4_c2_cnf():
    return gbox(G_C2_CNF, "CNF")


G_C3 = Grammar.parse("""S -> a A b | B
A -> a A | ε
B -> b B | b""")
G_C3_E = G_C3.eliminate_eps()
G_C3_U = G_C3_E.eliminate_units()
G_C3_X = G_C3_U.remove_useless()
G_C3_CNF = Grammar.parse("""S -> Ca D1 | Ca Cb | Cb B | b
D1 -> A Cb
A -> Ca A | a
B -> Cb B | b
Ca -> a
Cb -> b""")
check_same(G_C3, G_C3_E, "ab", 9, drop_eps=True, what="c3 eps")
check_same(G_C3, G_C3_U, "ab", 9, drop_eps=True, what="c3 unit")
cnf_check(G_C3, G_C3_CNF, "ab", 10, "CNF ex3")
assert sorted(G_C3_U.rules["S"]) == sorted([("a", "A", "b"), ("a", "b"), ("b", "B"), ("b",)])


def u4_c3_g():
    return gbox(G_C3)


def u4_c3_e():
    return gbox(G_C3_E, "① after removing ε (A is nullable)")


def u4_c3_u():
    return gbox(G_C3_U, "② after removing the unit production S → B")


def u4_c3_cnf():
    return gbox(G_C3_CNF, "③ CNF (no useless symbols to remove)")


# ======================================================== pumping lemma for CFLs

def pump_check(L_, z_of_n, i_of, ns):
    """For each n, for every split z = uvwxy with |vwx| <= n, |vx| >= 1, the chosen pump must leave L."""
    for n in ns:
        z = z_of_n(n)
        assert L_(z) and len(z) >= n
        N = len(z)
        for s in range(N):                       # start of vwx
            for lv in range(0, n + 1):
                for lw in range(0, n + 1 - lv):
                    for lx in range(0, n + 1 - lv - lw):
                        if lv + lx == 0 or s + lv + lw + lx > N:
                            continue
                        u = z[:s]
                        v = z[s:s + lv]
                        w = z[s + lv:s + lv + lw]
                        x = z[s + lv + lw:s + lv + lw + lx]
                        y = z[s + lv + lw + lx:]
                        i = i_of(n, u, v, w, x, y)
                        pumped = u + v * i + w + x * i + y
                        assert not L_(pumped), (n, u, v, w, x, y, i)
    return True


def _anbncn(s):
    k = len(s) // 3
    return len(s) % 3 == 0 and s == "a" * k + "b" * k + "c" * k


pump_check(_anbncn, lambda n: "a" * n + "b" * n + "c" * n, lambda n, *p: 0, range(1, 6))
pump_check(_anbncn, lambda n: "a" * n + "b" * n + "c" * n, lambda n, *p: 2, range(1, 6))


def _ww(s):
    h = len(s) // 2
    return len(s) % 2 == 0 and s[:h] == s[h:]


pump_check(_ww, lambda n: "a" * n + "b" * n + "a" * n + "b" * n, lambda n, *p: 0, range(1, 5))


def _isprime(k):
    return k >= 2 and all(k % d for d in range(2, int(k ** 0.5) + 1))


def _next_prime(k):
    while not _isprime(k):
        k += 1
    return k


pump_check(lambda s: set(s) <= {"a"} and _isprime(len(s)), lambda n: "a" * _next_prime(n),
           lambda n, u, v, w, x, y: len(u + v + w + x + y) + 1, range(1, 6))


def u4_pl_tree():
    W, H = 640, 300
    b = []
    # outer triangle S
    b.append('<path d="M320,20 L40,260 L600,260 Z" fill="#fff7ed" stroke="#ea580c" stroke-width="2"/>')
    b.append('<path d="M320,95 L170,260 L470,260 Z" fill="#ffedd5" stroke="#db2777" stroke-width="2"/>')
    b.append('<path d="M320,170 L262,260 L378,260 Z" fill="#fce7f3" stroke="#9333ea" stroke-width="2"/>')
    for (x, y, t, c) in [(320, 32, "S", "#ea580c"), (320, 107, "A", "#db2777"), (320, 182, "A", "#9333ea")]:
        b.append(f'<circle cx="{x}" cy="{y}" r="14" fill="#fff" stroke="{c}" stroke-width="2.2"/>')
        b.append(text(x, y, t, 14, c, 800, family="Inter"))
    b.append('<path d="M320,46 L320,93" stroke="#94a3b8" stroke-dasharray="4 3" stroke-width="1.5"/>')
    b.append('<path d="M320,121 L320,168" stroke="#94a3b8" stroke-dasharray="4 3" stroke-width="1.5"/>')
    segs = [(40, 170, "u", "#ea580c"), (170, 262, "v", "#db2777"), (262, 378, "w", "#9333ea"),
            (378, 470, "x", "#db2777"), (470, 600, "y", "#ea580c")]
    for x1, x2, t, c in segs:
        b.append(f'<path d="M{x1 + 3},272 L{x2 - 3},272" stroke="{c}" stroke-width="5" stroke-linecap="round"/>')
        b.append(text((x1 + x2) / 2, 290, t, 17, c, 800, family="JetBrains Mono"))
    b.append(text(500, 120, "the same variable A", 12, "#db2777", 800, "start"))
    b.append(text(500, 136, "appears twice on one path", 12, "#db2777", 800, "start"))
    return svg_wrap("".join(b), W, H + 10, caption="A long string forces a long path in the parse tree, so some variable A "
                                                   "repeats. The part between the two A's (v…x) can be repeated or removed.")


__all__ = [n for n in dir() if n.startswith("u4_")]
