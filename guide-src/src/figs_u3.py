"""Unit 3 figures: CFGs, derivations, parse trees, ambiguity, PDAs, CFG -> PDA. All verified."""
import html

from cfg import Grammar, check_pred, lmd, rmd, tree_from_lmd, derivation_html, form_html, EPS
from pda import PDA, check as pda_check, trace_table, delta_list_html, from_cfg, id_html, rule_html
from fa import Diagram
from trees import tree_svg, cells_svg, svg_wrap, box, text

L = 9


def gbox(g, title=None, highlight=()):
    t = f"<div class='gtitle'>{title}</div>" if title else ""
    return f"<div class='gbox'>{t}{g.html(highlight=highlight)}</div>"


def count_lmds(g, w, cap=50):
    """Number of leftmost derivations (= parse trees) of w, by bounded search."""
    target = tuple(w)
    n = len(target)
    memo = {}

    def go(form):
        if form in memo:
            return memo[form]
        i = next((k for k, s in enumerate(form) if g.is_var(s)), None)
        if i is None:
            memo[form] = 1 if form == target else 0
            return memo[form]
        if form[:i] != target[:i]:
            memo[form] = 0
            return 0
        if sum(1 for s in form if not g.is_var(s)) > n or len(form) > 3 * n + 3:
            memo[form] = 0
            return 0
        tot = 0
        for b in g.rules[form[i]]:
            tot += go(form[:i] + b + form[i + 1:])
            if tot > cap:
                break
        memo[form] = tot
        return tot
    return go((g.start,))


# ======================================================== Chapter 1: grammars

G_AB1 = Grammar.parse("S -> a S b | a b")
check_pred(G_AB1, "ab", 10, lambda w: len(w) >= 2 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "anbn1")
P_AAABBB = [("S", "a S b"), ("S", "a S b"), ("S", "a b")]
F_AAABBB = lmd(G_AB1, P_AAABBB)


def u3_g_anbn():
    return gbox(G_AB1)


def u3_deriv_aaabbb():
    return derivation_html(F_AAABBB)


def u3_tree_aaabbb():
    return tree_svg(tree_from_lmd(G_AB1, P_AAABBB), caption="Parse tree of <b>aaabbb</b>. Read the leaves left to right to get the string.")


G_LR = Grammar.parse("""S -> A B
A -> a A | a
B -> b B | b""")
check_pred(G_LR, "ab", 9, lambda w: (lambda i: i >= 1 and len(w) - i >= 1 and w == "a" * i + "b" * (len(w) - i))(w.count("a")), "a+b+")
P_LR_L = [("S", "A B"), ("A", "a A"), ("A", "a"), ("B", "b B"), ("B", "b")]
P_LR_R = [("S", "A B"), ("B", "b B"), ("B", "b"), ("A", "a A"), ("A", "a")]
F_LR_L = lmd(G_LR, P_LR_L)
F_LR_R = rmd(G_LR, P_LR_R)
assert F_LR_L[-1] == F_LR_R[-1] == tuple("aabb")


def u3_g_lr():
    return gbox(G_LR)


def u3_lmd_aabb():
    return derivation_html(F_LR_L)


def u3_rmd_aabb():
    return derivation_html(F_LR_R, lm=False)


def u3_tree_aabb():
    return tree_svg(tree_from_lmd(G_LR, P_LR_L), caption="One parse tree. The leftmost and the rightmost derivation both build this same tree.")


G_PAL = Grammar.parse("S -> a S a | b S b | ε")
P_ABBA = [("S", "a S a"), ("S", "b S b"), ("S", "ε")]


def u3_tree_abba():
    return tree_svg(tree_from_lmd(G_PAL, P_ABBA), caption="A leaf may be ε (pink). It contributes nothing to the yield.")


# ======================================================== Chapter 2: constructing CFGs

PATTERNS = [
    ("a<sup>n</sup>b<sup>n</sup>, n ≥ 0", "S -> a S b | ε", "ab",
     lambda w: w == "a" * (len(w) // 2) + "b" * (len(w) // 2), [("S", "a S b"), ("S", "a S b"), ("S", "ε")],
     "Every a needs a matching b on the far side: wrap S in a…b. ε stops the recursion."),
    ("a<sup>n</sup>b<sup>n</sup>, n ≥ 1", "S -> a S b | a b", "ab",
     lambda w: len(w) >= 2 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), [("S", "a S b"), ("S", "a b")],
     "Same idea, but the smallest string is ab, so the base case is ab, not ε."),
    ("ww<sup>R</sup>, w ∈ {a,b}*", "S -> a S a | b S b | ε", "ab",
     lambda w: len(w) % 2 == 0 and w == w[::-1], [("S", "a S a"), ("S", "b S b"), ("S", "ε")],
     "Build the mirror from the outside in: the same letter on both ends."),
    ("ww<sup>R</sup>, |w| ≥ 1", "S -> a S a | b S b | a a | b b", "ab",
     lambda w: len(w) >= 2 and len(w) % 2 == 0 and w == w[::-1], [("S", "b S b"), ("S", "a a")],
     "ε is not allowed, so stop at the innermost pair aa or bb."),
    ("all palindromes", "S -> a S a | b S b | a | b | ε", "ab",
     lambda w: w == w[::-1], [("S", "a S a"), ("S", "b")],
     "Odd palindromes have one middle letter: add a and b as base cases."),
    ("a<sup>n</sup>b<sup>2n</sup>", "S -> a S b b | ε", "ab",
     lambda w: (lambda k: len(w) == 3 * k and w == "a" * k + "b" * (2 * k))(w.count("a")), [("S", "a S b b"), ("S", "ε")],
     "Each a brings two b's with it."),
    ("a<sup>n</sup>b<sup>m</sup>, n &gt; m", "S -> a S b | a A\nA -> a A | ε", "ab",
     lambda w: (lambda i: w == "a" * i + "b" * (len(w) - i) and i > len(w) - i)(w.count("a")),
     [("S", "a S b"), ("S", "a A"), ("A", "a A"), ("A", "ε")],
     "Match m pairs, then force at least one extra a with aA."),
    ("a<sup>n</sup>b<sup>m</sup>c<sup>m</sup>d<sup>n</sup>", "S -> a S d | A\nA -> b A c | ε", "abcd",
     lambda w: _blocks(w, "abcd") is not None and _blocks(w, "abcd")[0] == _blocks(w, "abcd")[3]
     and _blocks(w, "abcd")[1] == _blocks(w, "abcd")[2],
     [("S", "a S d"), ("S", "A"), ("A", "b A c"), ("A", "ε")],
     "Outer pair a…d, inner pair b…c: one variable per nesting level."),
    ("a<sup>n</sup>b<sup>m</sup>c<sup>n+m</sup>", "S -> a S c | A\nA -> b A c | ε", "abc",
     lambda w: _blocks(w, "abc") is not None and _blocks(w, "abc")[2] == _blocks(w, "abc")[0] + _blocks(w, "abc")[1],
     [("S", "a S c"), ("S", "A"), ("A", "b A c"), ("A", "ε")],
     "Write c<sup>n+m</sup> = c<sup>m</sup>c<sup>n</sup>: the a's match the outer c's, the b's match the inner c's."),
    ("equal number of a's and b's", "S -> a S b S | b S a S | ε", "ab",
     lambda w: w.count("a") == w.count("b"), [("S", "a S b S"), ("S", "ε"), ("S", "b S a S"), ("S", "ε"), ("S", "ε")],
     "Pair each a with a later b (or each b with a later a). This grammar is the ambiguous one in Chapter 3!"),
    ("(a+b)* — every string", "S -> a S | b S | ε", "ab", lambda w: True,
     [("S", "b S"), ("S", "a S"), ("S", "ε")], "Add one letter at a time on the left."),
    ("strings with at least one a", "S -> A a A\nA -> a A | b A | ε", "ab", lambda w: "a" in w,
     [("S", "A a A"), ("A", "b A"), ("A", "ε"), ("A", "ε")], "anything · a · anything (like (a+b)*a(a+b)*)."),
    ("balanced parentheses", "S -> ( S ) | S S | ε", "()",
     lambda w: _balanced(w), [("S", "S S"), ("S", "( S )"), ("S", "ε"), ("S", "( S )"), ("S", "ε")],
     "Either wrap a balanced string in ( ), or put two balanced strings side by side."),
]


def _blocks(w, letters):
    counts = []
    i = 0
    for ch in letters:
        j = i
        while j < len(w) and w[j] == ch:
            j += 1
        counts.append(j - i)
        i = j
    return counts if i == len(w) else None


def _balanced(w):
    d = 0
    for c in w:
        d += 1 if c == "(" else -1
        if d < 0:
            return False
    return d == 0


PAT_GRAMMARS = []
for _lang, _text, _sig, _pred, _prods, _why in PATTERNS:
    _g = Grammar.parse(_text)
    check_pred(_g, _sig, 8, _pred, f"pattern {_lang}")
    _forms = lmd(_g, _prods)
    PAT_GRAMMARS.append((_lang, _g, _forms, _why))


def u3_patterns():
    cards = []
    for i, (lang, g, forms, why) in enumerate(PAT_GRAMMARS, 1):
        cards.append(
            f"<div class='pat'><div class='ph'><span class='pn'>{i}</span><span class='pl'>L = {{ {lang} }}</span></div>"
            f"<div class='pbody'>{g.html()}<div class='pinfo'><div class='pw'>💡 {why}</div>"
            f"<div class='pd'><span class='lbl ex'>Check</span>{derivation_html(forms)}</div></div></div></div>")
    return "<div class='pats'>" + "".join(cards) + "</div>"


def u3_pyq1a_i():
    _, g, forms, _ = PAT_GRAMMARS[2]
    return gbox(g) + derivation_html(lmd(g, [("S", "a S a"), ("S", "b S b"), ("S", "ε")]))


def u3_pyq1a_ii():
    _, g, forms, _ = PAT_GRAMMARS[0]
    return gbox(g) + derivation_html(lmd(g, [("S", "a S b"), ("S", "a S b"), ("S", "a S b"), ("S", "ε")]))


# ======================================================== Chapter 3: ambiguity

G_EXPR = Grammar.parse("E -> E + E | E * E | id")
P_EX1 = [("E", "E + E"), ("E", "id"), ("E", "E * E"), ("E", "id"), ("E", "id")]
P_EX2 = [("E", "E * E"), ("E", "E + E"), ("E", "id"), ("E", "id"), ("E", "id")]
F_EX1, F_EX2 = lmd(G_EXPR, P_EX1), lmd(G_EXPR, P_EX2)
T_EX1, T_EX2 = tree_from_lmd(G_EXPR, P_EX1), tree_from_lmd(G_EXPR, P_EX2)
assert F_EX1[-1] == F_EX2[-1] and T_EX1 != T_EX2
assert count_lmds(G_EXPR, ["id", "+", "id", "*", "id"]) == 2


def u3_amb_expr_g():
    return gbox(G_EXPR)


def u3_amb_expr_d1():
    return derivation_html(F_EX1)


def u3_amb_expr_d2():
    return derivation_html(F_EX2)


def u3_amb_expr_trees():
    return (f"<div class='row top'><div>{tree_svg(T_EX1, caption='Tree 1: + at the root, means id + (id * id)')}</div>"
            f"<div>{tree_svg(T_EX2, caption='Tree 2: * at the root, means (id + id) * id')}</div></div>")


G_PYQ2B = Grammar.parse("S -> a S b S | b S a S | ε")
P_2B_1 = [("S", "a S b S"), ("S", "ε"), ("S", "a S b S"), ("S", "ε"), ("S", "ε")]
P_2B_2 = [("S", "a S b S"), ("S", "b S a S"), ("S", "ε"), ("S", "ε"), ("S", "ε")]
F_2B_1, F_2B_2 = lmd(G_PYQ2B, P_2B_1), lmd(G_PYQ2B, P_2B_2)
T_2B_1, T_2B_2 = tree_from_lmd(G_PYQ2B, P_2B_1), tree_from_lmd(G_PYQ2B, P_2B_2)
assert F_2B_1[-1] == F_2B_2[-1] == tuple("abab") and T_2B_1 != T_2B_2
N_ABAB = count_lmds(G_PYQ2B, "abab")
assert N_ABAB == 2


def u3_pyq2b_g():
    return gbox(G_PYQ2B)


def u3_pyq2b_d1():
    return derivation_html(F_2B_1)


def u3_pyq2b_d2():
    return derivation_html(F_2B_2)


def u3_pyq2b_trees():
    return (f"<div class='row top'><div>{tree_svg(T_2B_1, dx=34, caption='Tree 1: the second S of the root makes the second ab')}</div>"
            f"<div>{tree_svg(T_2B_2, dx=34, caption='Tree 2: the first S of the root makes the inner ba')}</div></div>")


G_SMALL = Grammar.parse("S -> a S | S a | a")
P_S1 = [("S", "a S"), ("S", "a")]
P_S2 = [("S", "S a"), ("S", "a")]
assert lmd(G_SMALL, P_S1)[-1] == lmd(G_SMALL, P_S2)[-1] == ("a", "a")
assert tree_from_lmd(G_SMALL, P_S1) != tree_from_lmd(G_SMALL, P_S2)


def u3_amb_small():
    return (f"<div class='row top'><div>{gbox(G_SMALL)}{derivation_html(lmd(G_SMALL, P_S1))}{derivation_html(lmd(G_SMALL, P_S2))}</div>"
            f"<div class='auto'>{tree_svg(tree_from_lmd(G_SMALL, P_S1), dx=34, show_yield=False)}</div>"
            f"<div class='auto'>{tree_svg(tree_from_lmd(G_SMALL, P_S2), dx=34, show_yield=False)}</div></div>")


G_UNAMB = Grammar.parse("""E -> E + T | T
T -> T * F | F
F -> id""")
P_UN = [("E", "E + T"), ("E", "T"), ("T", "F"), ("F", "id"), ("T", "T * F"), ("T", "F"), ("F", "id"), ("F", "id")]
F_UN = lmd(G_UNAMB, P_UN)
assert count_lmds(G_UNAMB, ["id", "+", "id", "*", "id"]) == 1


def u3_unamb_g():
    return gbox(G_UNAMB)


def u3_unamb_d():
    return derivation_html(F_UN)


def u3_unamb_tree():
    return tree_svg(tree_from_lmd(G_UNAMB, P_UN), dx=36, caption="The only parse tree of id + id * id: * sits lower, so it is done first.")


# ======================================================== Chapter 4: PDA model + a^n b^n

def u3_pda_model():
    body = []
    s, _ = cells_svg(40, 20, list("aaabbb") + ["B"], head=3, state=None)
    body.append(s)
    body.append(text(40 + 3.5 * 34, 8, "input tape (read left → right only)", 11, "#64748b", 700))
    body.append(box(150, 105, 170, 66, "Finite control", "states q₀, q₁, q₂ …", "#4f46e5", "#eef2ff"))
    body.append(f'<path d="M{40 + 3 * 34 + 17},{72} L{220},{103}" stroke="#ea580c" stroke-width="2.2" stroke-dasharray="4 3"/>')
    # stack
    sx, sy = 420, 70
    stack = ["a", "a", "a", "Z₀"]
    for i, sy_ in enumerate(stack):
        y = sy + i * 30
        fill = "#fef3c7" if i == 0 else ("#f1f5f9" if sy_ == "Z₀" else "#ffffff")
        body.append(f'<rect x="{sx}" y="{y}" width="56" height="30" fill="{fill}" stroke="#334155" stroke-width="1.6"/>')
        body.append(text(sx + 28, y + 15, sy_, 15, "#0f172a", 800, family="JetBrains Mono"))
    body.append(text(sx + 90, sy + 15, "← top", 12, "#ea580c", 800, "start"))
    body.append(text(sx + 90, sy + 105, "← bottom marker", 11, "#64748b", 700, "start"))
    body.append(text(sx + 28, sy - 16, "STACK", 12, "#334155", 800))
    body.append(f'<path d="M320,138 L{sx - 6},{sy + 15}" stroke="#4f46e5" stroke-width="2.2" fill="none"/>')
    body.append(text(370, 118, "push / pop", 11, "#4f46e5", 800))
    return svg_wrap("".join(body), 600, 210, caption="A PDA = an ε-NFA (finite control) + a STACK it can push to and pop from. "
                                                   "It reads the input once, left to right.")


D_ANBN = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "a", "a"): [("q0", ("a", "a"))],
          ("q0", "b", "a"): [("q1", ())], ("q1", "b", "a"): [("q1", ())],
          ("q1", EPS, "Z0"): [("q2", ("Z0",))]}
PDA_ANBN = PDA(D_ANBN, "q0", finals={"q2"})
pda_check(PDA_ANBN, "ab", 10, lambda w: len(w) >= 2 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "pda anbn")


def u3_pda_anbn_diag():
    d = Diagram({"q0": (0, 0), "q1": (220, 0), "q2": (420, 0)}, start="q0", finals={"q2"}, R=22)
    d.edge("q0", "q0", ["a, Z₀ / aZ₀", "a, a / aa"], loop=-90, size=44)
    d.edge("q0", "q1", ["b, a / ε"])
    d.edge("q1", "q1", ["b, a / ε"], loop=-90, size=40)
    d.edge("q1", "q2", ["ε, Z₀ / Z₀"])
    return d.render(caption="PDA for a<sup>n</sup>b<sup>n</sup> (n ≥ 1). Label “a, X / γ” means: read a, with X on top, replace X by γ.")


def u3_pda_anbn_delta():
    return delta_list_html(PDA_ANBN)


def u3_pda_anbn_trace():
    return trace_table(PDA_ANBN, "aaabbb")


def det_trace(pda, w):
    """Follow the (unique) moves of a deterministic PDA until it stops; show where it gets stuck."""
    cfg = (pda.start, w, (pda.z0,))
    rows = [(cfg, None)]
    for _ in range(50):
        mv = list(pda.moves(*cfg))
        if not mv:
            break
        cfg, rule = mv[0]
        rows.append((cfg, rule))
    out = []
    for i, (c, r) in enumerate(rows):
        out.append(f"<tr><td class='n'>{i}</td><td class='id'>{'⊢ ' if i else ''}{id_html(c)}</td><td class='rl'>{rule_html(r)}</td></tr>")
    return ("<table class='idt'><thead><tr><th>#</th><th class='l'>ID</th><th class='l'>Move used</th></tr></thead><tbody>"
            + "".join(out) + "</tbody></table>")


def u3_pda_anbn_reject():
    assert not PDA_ANBN.accepts("aab")
    return det_trace(PDA_ANBN, "aab")


# ======================================================== Chapter 5: more PDAs

D_WWR = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "b", "Z0"): [("q0", ("b", "Z0"))],
         ("q0", "a", "a"): [("q0", ("a", "a")), ("q1", ())], ("q0", "a", "b"): [("q0", ("a", "b"))],
         ("q0", "b", "a"): [("q0", ("b", "a"))], ("q0", "b", "b"): [("q0", ("b", "b")), ("q1", ())],
         ("q1", "a", "a"): [("q1", ())], ("q1", "b", "b"): [("q1", ())],
         ("q1", EPS, "Z0"): [("q2", ("Z0",))]}
PDA_WWR = PDA(D_WWR, "q0", finals={"q2"})
pda_check(PDA_WWR, "ab", 8, lambda w: len(w) >= 2 and len(w) % 2 == 0 and w == w[::-1], "pda wwr")


def u3_wwr_diag():
    d = Diagram({"q0": (0, 0), "q1": (250, 0), "q2": (460, 0)}, start="q0", finals={"q2"}, R=22)
    d.edge("q0", "q0", ["a, Z₀ / aZ₀", "b, Z₀ / bZ₀", "a, a / aa", "a, b / ab", "b, a / ba", "b, b / bb"], loop=-90, size=40)
    d.edge("q0", "q1", ["a, a / ε", "b, b / ε"])
    d.edge("q1", "q1", ["a, a / ε", "b, b / ε"], loop=-90, size=40)
    d.edge("q1", "q2", ["ε, Z₀ / Z₀"])
    return d.render(caption="PDA for ww<sup>R</sup>, |w| ≥ 1. The arrow q₀ → q₁ is the GUESS “I am at the middle now”.")


def u3_wwr_delta():
    return delta_list_html(PDA_WWR)


def u3_wwr_trace():
    return trace_table(PDA_WWR, "abba")


G_WWR1 = Grammar.parse("S -> a S a | b S b | a a | b b")


def u3_wwr_cfg():
    return gbox(G_WWR1)


D_WCWR = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "b", "Z0"): [("q0", ("b", "Z0"))],
          ("q0", "a", "a"): [("q0", ("a", "a"))], ("q0", "a", "b"): [("q0", ("a", "b"))],
          ("q0", "b", "a"): [("q0", ("b", "a"))], ("q0", "b", "b"): [("q0", ("b", "b"))],
          ("q0", "c", "Z0"): [("q1", ("Z0",))], ("q0", "c", "a"): [("q1", ("a",))], ("q0", "c", "b"): [("q1", ("b",))],
          ("q1", "a", "a"): [("q1", ())], ("q1", "b", "b"): [("q1", ())],
          ("q1", EPS, "Z0"): [("q2", ("Z0",))]}
PDA_WCWR = PDA(D_WCWR, "q0", finals={"q2"})
pda_check(PDA_WCWR, "abc", 7, lambda w: w.count("c") == 1 and w.index("c") * 2 + 1 == len(w)
          and w[:w.index("c")] == w[w.index("c") + 1:][::-1], "pda wcwr")


def u3_wcwr_diag():
    d = Diagram({"q0": (0, 0), "q1": (250, 0), "q2": (460, 0)}, start="q0", finals={"q2"}, R=22)
    d.edge("q0", "q0", ["a, Z₀ / aZ₀", "b, Z₀ / bZ₀", "a, a / aa", "a, b / ab", "b, a / ba", "b, b / bb"], loop=-90, size=40)
    d.edge("q0", "q1", ["c, Z₀ / Z₀", "c, a / a", "c, b / b"])
    d.edge("q1", "q1", ["a, a / ε", "b, b / ε"], loop=-90, size=40)
    d.edge("q1", "q2", ["ε, Z₀ / Z₀"])
    return d.render(caption="PDA for wcw<sup>R</sup>: the c announces the middle, so no guessing is needed. This PDA is deterministic.")


def u3_wcwr_trace():
    return trace_table(PDA_WCWR, "abcba")


D_ABC = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "a", "a"): [("q0", ("a", "a"))],
         ("q0", "b", "Z0"): [("q1", ("b", "Z0"))], ("q0", "b", "a"): [("q1", ("b", "a"))],
         ("q1", "b", "b"): [("q1", ("b", "b"))],
         ("q0", "c", "a"): [("q2", ())], ("q1", "c", "b"): [("q2", ())],
         ("q2", "c", "b"): [("q2", ())], ("q2", "c", "a"): [("q2", ())],
         ("q0", EPS, "Z0"): [("qf", ("Z0",))], ("q2", EPS, "Z0"): [("qf", ("Z0",))]}
PDA_ABC = PDA(D_ABC, "q0", finals={"qf"})


def _abc(w):
    c = _blocks(w, "abc")
    return c is not None and c[2] == c[0] + c[1]


pda_check(PDA_ABC, "abc", 8, _abc, "pda a^n b^m c^(n+m)")


def u3_abc_diag():
    d = Diagram({"q0": (0, 60), "q1": (230, 0), "q2": (230, 160), "qf": (460, 60)}, start="q0", finals={"qf"}, R=22,
                labels={"qf": "qf"})
    d.edge("q0", "q0", ["a, Z₀ / aZ₀", "a, a / aa"], loop=-90, size=40)
    d.edge("q0", "q1", ["b, Z₀ / bZ₀", "b, a / ba"])
    d.edge("q1", "q1", ["b, b / bb"], loop=-90, size=38)
    d.edge("q0", "q2", ["c, a / ε"], side=-1)
    d.edge("q1", "q2", ["c, b / ε"], side=-1)
    d.edge("q2", "q2", ["c, b / ε", "c, a / ε"], loop=90, size=40)
    d.edge("q2", "qf", ["ε, Z₀ / Z₀"], side=-1)
    d.edge("q0", "qf", ["ε, Z₀ / Z₀"], bend=0.62)
    return d.render(caption="PDA for a<sup>n</sup>b<sup>m</sup>c<sup>n+m</sup>: push every a and b, pop one symbol per c.")


def u3_abc_delta():
    return delta_list_html(PDA_ABC)


def u3_abc_trace():
    return trace_table(PDA_ABC, "abcc")


D_EQ = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "b", "Z0"): [("q0", ("b", "Z0"))],
        ("q0", "a", "a"): [("q0", ("a", "a"))], ("q0", "b", "b"): [("q0", ("b", "b"))],
        ("q0", "a", "b"): [("q0", ())], ("q0", "b", "a"): [("q0", ())],
        ("q0", EPS, "Z0"): [("q1", ("Z0",))]}
PDA_EQ = PDA(D_EQ, "q0", finals={"q1"})
pda_check(PDA_EQ, "ab", 9, lambda w: w.count("a") == w.count("b"), "pda equal")


def u3_eq_diag():
    d = Diagram({"q0": (0, 0), "q1": (260, 0)}, start="q0", finals={"q1"}, R=22)
    d.edge("q0", "q0", ["a, Z₀ / aZ₀", "b, Z₀ / bZ₀", "a, a / aa", "b, b / bb", "a, b / ε", "b, a / ε"], loop=-90, size=40)
    d.edge("q0", "q1", ["ε, Z₀ / Z₀"])
    return d.render(caption="Equal numbers of a's and b's: the stack holds whichever letter is “ahead”; the other letter cancels it.")


def u3_eq_trace():
    return trace_table(PDA_EQ, "abba")


D_A2B = {("q0", "a", "Z0"): [("q0", ("a", "a", "Z0"))], ("q0", "a", "a"): [("q0", ("a", "a", "a"))],
         ("q0", "b", "a"): [("q1", ())], ("q1", "b", "a"): [("q1", ())], ("q1", EPS, "Z0"): [("q2", ("Z0",))]}
PDA_A2B = PDA(D_A2B, "q0", finals={"q2"})
pda_check(PDA_A2B, "ab", 9, lambda w: (lambda k: k >= 1 and w == "a" * k + "b" * (2 * k))(w.count("a")), "pda a^n b^2n")


def u3_a2b_diag():
    d = Diagram({"q0": (0, 0), "q1": (220, 0), "q2": (420, 0)}, start="q0", finals={"q2"}, R=22)
    d.edge("q0", "q0", ["a, Z₀ / aaZ₀", "a, a / aaa"], loop=-90, size=44)
    d.edge("q0", "q1", ["b, a / ε"])
    d.edge("q1", "q1", ["b, a / ε"], loop=-90, size=40)
    d.edge("q1", "q2", ["ε, Z₀ / Z₀"])
    return d.render(caption="a<sup>n</sup>b<sup>2n</sup> (n ≥ 1): push TWO a's for every a, pop one per b.")


def u3_a2b_trace():
    return trace_table(PDA_A2B, "abb")


# ======================================================== Chapter 6: CFG <-> PDA

G_2C = Grammar.parse("""S -> A B C | b D
A -> B C | a
B -> b A | b
C -> d""")
PDA_2C = from_cfg(G_2C)
for _w in ["abd", "bdbd", "abad", "bbdbd"]:
    assert G_2C.accepts(_w) == PDA_2C.accepts(_w), _w
assert G_2C.accepts("abd") and G_2C.accepts("bdbd")


def u3_2c_g():
    return gbox(G_2C)


def u3_2c_delta():
    order = [k for k in PDA_2C.delta if k[1] == EPS] + [k for k in PDA_2C.delta if k[1] != EPS]
    return delta_list_html(PDA_2C, order)


def u3_2c_trace():
    return trace_table(PDA_2C, "abd")


PDA_WWR_CFG = from_cfg(G_WWR1)
pda_check(PDA_WWR_CFG, "ab", 7, lambda w: len(w) >= 2 and len(w) % 2 == 0 and w == w[::-1], "cfg->pda wwr")


def u3_wwr_cfg_delta():
    order = [k for k in PDA_WWR_CFG.delta if k[1] == EPS] + [k for k in PDA_WWR_CFG.delta if k[1] != EPS]
    return delta_list_html(PDA_WWR_CFG, order)


def u3_wwr_cfg_trace():
    return trace_table(PDA_WWR_CFG, "abba")


# PDA -> CFG: Hopcroft's if-else PDA (one state, empty stack)
PDA_IE = PDA({("q", "i", "Z"): [("q", ("Z", "Z"))], ("q", "e", "Z"): [("q", ())]}, "q", z0="Z", accept="empty", states=["q"])
G_IE = Grammar.parse("""S -> A
A -> i A A | e""")
for _k in range(0, 9):
    import itertools as _it
    for _t in _it.product("ie", repeat=_k):
        _w = "".join(_t)
        assert PDA_IE.accepts(_w) == G_IE.accepts(_w), _w


def u3_ie_delta():
    return delta_list_html(PDA_IE)


# practice (Chapter 2) — verified
PRACTICE_CFG = [
    ("a<sup>n</sup>b<sup>n+2</sup>, n ≥ 0", "S -> a S b | b b", "ab",
     lambda w: (lambda k: w == "a" * k + "b" * (k + 2))(w.count("a"))),
    ("a<sup>2n</sup>b<sup>n</sup>, n ≥ 0", "S -> a a S b | ε", "ab",
     lambda w: (lambda k: w == "a" * (2 * k) + "b" * k)(w.count("b"))),
    ("a<sup>n</sup>cb<sup>n</sup>, n ≥ 0", "S -> a S b | c", "abc",
     lambda w: w.count("c") == 1 and w == "a" * w.index("c") + "c" + "b" * w.index("c")),
]
for _l, _t, _s, _p in PRACTICE_CFG:
    check_pred(Grammar.parse(_t), _s, 8, _p, f"practice {_l}")


def u3_practice():
    items = []
    for l, t, s, p in PRACTICE_CFG:
        g = Grammar.parse(t)
        items.append(f"<li>L = {{ {l} }} → {g.html(cls='gram inl')}</li>")
    return "<ol>" + "".join(items) + "</ol>"


# variations box (Chapter 5) — verified
_V0 = dict(D_ANBN); _V0[("q0", EPS, "Z0")] = [("q2", ("Z0",))]
pda_check(PDA(_V0, "q0", finals={"q2"}), "ab", 9, lambda w: w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "anbn n>=0")
_V2 = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "a", "a"): [("q0", ("a", "a"))],
       ("q0", "b", "a"): [("r", ())], ("q1", "b", "a"): [("r", ())], ("r", EPS, "a"): [("q1", ())],
       ("q1", EPS, "Z0"): [("q2", ("Z0",))]}
pda_check(PDA(_V2, "q0", finals={"q2"}), "ab", 10,
          lambda w: (lambda k: k >= 1 and w == "a" * (2 * k) + "b" * k)(w.count("b")), "a^2n b^n")


__all__ = [n for n in dir() if n.startswith("u3_")]
