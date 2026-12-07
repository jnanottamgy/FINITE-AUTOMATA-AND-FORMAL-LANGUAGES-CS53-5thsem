"""CIE-2 cover, front matter and Exam Kit. Every practice answer here is computed and checked by the code below."""
import html
import re

from cfg import Grammar, check_pred, check_same, lmd, tree_from_lmd, derivation_html, sym_html, body_html, EPS
from pda import PDA, check as pda_check, trace_table, delta_list_html, from_cfg, id_html as pda_id
from tm import TM, check as tm_check, id_html as tm_id
from fa import Diagram
from trees import tree_svg
from figs_u3 import count_lmds, gbox, PAT_GRAMMARS, G_PYQ2B, N_ABAB, G_WWR1, PDA_WWR, PDA_ABC, PDA_2C
from figs_u4 import pump_check, G_1B_CNF, G_3B, G_3B2, G_3C3
from figs_u5 import TM_AB, TM_ABC, D_AB, ttable, id_list

def _row(cells):
    return "<tr>" + "".join(cells) + "</tr>"


# ================================================================== cover

def c2_cover_art():
    """The aⁿbⁿ machine at the start of round 2 on aaabbb (a real ID from the simulation)."""
    acc, ids, _ = TM_AB.run("aaabbb")
    k = next(i for i, idt in enumerate(ids) if i > 0 and idt[1] == "q0")
    left, q, right = ids[k]
    assert (left, q, right) == (["X"], "q0", ["a", "a", "Y", "b", "b"]), ids[k]
    cells = ["B"] + left + right + ["B", "B"]
    head = 1 + len(left)
    cw, ch = 56, 56
    W, H = 640, 236
    x0 = (W - cw * len(cells)) / 2
    y0 = 34
    p = []
    for i, c in enumerate(cells):
        x = x0 + i * cw
        marked = c in "XY"
        fill = "rgba(253,230,138,0.20)" if marked else ("rgba(255,255,255,0.05)" if c == "B" else "rgba(255,255,255,0.12)")
        col = "#fde68a" if marked else ("rgba(255,255,255,0.45)" if c == "B" else "#ffffff")
        p.append(f'<rect x="{x:.1f}" y="{y0}" width="{cw}" height="{ch}" fill="{fill}" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>')
        p.append(f'<text x="{x + cw / 2:.1f}" y="{y0 + ch / 2 + 9:.1f}" text-anchor="middle" font-family="JetBrains Mono" '
                 f'font-weight="800" font-size="26" fill="{col}">{c}</text>')
    for xx in (x0 - 34, x0 + cw * len(cells) + 10):
        p.append(f'<text x="{xx:.1f}" y="{y0 + ch / 2 + 8:.1f}" font-family="Plus Jakarta Sans" font-weight="800" '
                 f'font-size="24" fill="rgba(255,255,255,0.7)">…</text>')
    hx = x0 + head * cw + cw / 2
    # head pointer + finite control
    p.append(f'<path d="M{hx - 11:.1f},{y0 + ch + 20} L{hx:.1f},{y0 + ch + 5} L{hx + 11:.1f},{y0 + ch + 20} z" fill="#6ee7b7"/>')
    p.append(f'<path d="M{hx:.1f},{y0 + ch + 20} L{hx:.1f},{y0 + ch + 44}" stroke="#6ee7b7" stroke-width="3"/>')
    bx, by, bw, bh = hx - 70, y0 + ch + 44, 140, 62
    p.append(f'<rect x="{bx:.1f}" y="{by}" width="{bw}" height="{bh}" rx="14" fill="rgba(255,255,255,0.12)" '
             f'stroke="#6ee7b7" stroke-width="2.4"/>')
    p.append(f'<text x="{hx:.1f}" y="{by + 33}" text-anchor="middle" font-family="Fraunces" font-weight="800" font-size="30" '
             f'fill="#6ee7b7">q<tspan font-size="18" dy="7">0</tspan></text>')
    p.append(f'<text x="{hx:.1f}" y="{by + 52}" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="700" '
             f'font-size="11" fill="#d1fae5">finite control</text>')
    # side notes
    p.append(f'<text x="{hx + 90:.1f}" y="{by + 26}" font-family="Plus Jakarta Sans" font-weight="700" font-size="12.5" '
             f'fill="#e0f2fe">read · write · move L/R</text>')
    p.append(f'<text x="{hx + 90:.1f}" y="{by + 44}" font-family="Plus Jakarta Sans" font-weight="700" font-size="12.5" '
             f'fill="#fde68a">X, Y = crossed off</text>')
    p.append(f'<text x="{x0:.1f}" y="{y0 - 12}" font-family="Plus Jakarta Sans" font-weight="800" font-size="11" '
             f'letter-spacing="2" fill="rgba(255,255,255,0.75)">INFINITE TAPE</text>')
    return (f'<figure class="fa-fig cover-fig"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(p)}</svg></figure>')


# ================================================================== front matter legend

def c2_legend():
    g = Grammar.parse("S -> a S b | ε")
    forms = lmd(g, [("S", "a S b"), ("S", "a S b"), ("S", "ε")])
    e1 = Diagram({"q0": (0, 0), "q1": (190, 0)}, R=18)
    e1.edge("q0", "q1", ["a, Z₀ / aZ₀"])
    e2 = Diagram({"q0": (0, 0), "q1": (170, 0)}, R=18)
    e2.edge("q0", "q1", ["a / X, R"])
    items = [
        (gbox(g), "Grammar: <b class='v'>variables</b> (capitals) in indigo, <b class='t'>terminals</b> in green, "
                  "<b class='ep'>ε</b> (empty string) in pink."),
        (derivation_html(forms), "Derivation: each ⇒ replaces one variable using one production "
                                 "(<sub>lm</sub> = leftmost)."),
        (e1.render(), "PDA move “<b>a, X / γ</b>”: read a, with X on top of the stack, replace X by γ."),
        (f"<div class='lgid'>{pda_id(('q0', 'abb', ('a', 'Z0')))}</div>",
         "PDA ID: (state, input still to read, stack with its <b>top on the left</b>)."),
        (e2.render(), "TM move “<b>X / Y, D</b>”: read X, write Y, move the head D (L or R)."),
        (f"<div class='lgid'>{tm_id((['X'], 'q0', ['a', 'Y', 'b']))}</div>",
         "TM ID: the state sits just <b>before the scanned symbol</b> (here the head is on a)."),
    ]
    cells = "".join(f"<div class='lg2'><div class='lgv'>{v}</div><div class='lgc'>{c}</div></div>" for v, c in items)
    return f"<div class='lg2grid'>{cells}</div>"


# ================================================================== Exam Kit: PYQ answer keys at a glance

def _inline(g):
    parts = []
    for h in g.order:
        bodies = g.rules.get(h, [])
        if not bodies:
            continue
        alts = " | ".join(body_html(b) for b in bodies)
        parts.append(f"<span class='nw'>{sym_html(h)} → {alts}</span>")
    return "<span class='ig'>" + " <span class='sep'>·</span> ".join(parts) + "</span>"


_, _G1A_I, _, _ = PAT_GRAMMARS[2]
_, _G1A_II, _, _ = PAT_GRAMMARS[0]
assert _G1A_I.rules == Grammar.parse("S -> a S a | b S b | ε").rules
assert _G1A_II.rules == Grammar.parse("S -> a S b | ε").rules
_ACC_AB, _IDS_AB, _STEPS_AB = TM_AB.run("aaabbb")
assert _ACC_AB and len(_STEPS_AB) == 25
assert N_ABAB == 2
assert PDA_WWR.accepts("abba") and not PDA_WWR.accepts("")
assert PDA_ABC.accepts("abcc")
assert PDA_2C.accepts("abd")
assert G_3B.nullable() == {"A", "B", "C", "S"}


def kt_pyq_keys():
    rows = [
        ("1a", "U3", "CFG for ww<sup>R</sup> and a<sup>n</sup>b<sup>n</sup> (n ≥ 0)",
         f"(i) {_inline(_G1A_I)} &nbsp; (ii) {_inline(_G1A_II)}", "2"),
        ("1b", "U4", "Convert to CNF",
         f"{_inline(G_1B_CNF)}", "8"),
        ("1c", "U5", "TM for a<sup>n</sup>b<sup>n</sup> (n ≥ 1), IDs for aaabbb",
         f"5 states q₀–q₄, mark a → X and b → Y each round. aaabbb is <b>accepted after {len(_STEPS_AB)} moves</b>, "
         f"ending <span class='nw'>{tm_id(_IDS_AB[-1])}</span>", "12"),
        ("2a", "U3", "PDA for ww<sup>R</sup>, |w| ≥ 1 (+ its CFG)",
         f"q₀ pushes, a nondeterministic guess on (a, a) / (b, b) jumps to q₁, q₁ pops matches, then ε, Z₀ → final q₂. "
         f"CFG: {_inline(G_WWR1)}", "5"),
        ("2b", "U3", "Show S → aSbS | bSaS | ε is ambiguous",
         f"The string <b>abab</b> has <b>{N_ABAB} different leftmost derivations</b> (2 parse trees), so G is ambiguous.", "3"),
        ("2c", "U3", "PDA for S → ABC | bD, …",
         "One state q, accept by empty stack: δ(q, ε, A) = {(q, α) | A → α} for every variable, and δ(q, a, a) = {(q, ε)} "
         "for every terminal. D has no production (a useless symbol), so S → bD never finishes.", "6"),
        ("3a", "U3", "PDA for a<sup>n</sup>b<sup>m</sup>c<sup>n+m</sup>, simulate abcc",
         "Push every a and every b, then pop one symbol per c, and go to q<sub>f</sub> on Z₀. abcc is <b>accepted</b>.", "5"),
        ("3b", "U4", "Define grammar, eliminate ε-productions",
         f"Nullable: B, C, then A, then S. {_inline(G_3B2)} (generates L(G) − {{ε}})", "7"),
        ("3c", "U4", "Define unit production, eliminate unit productions",
         f"{_inline(G_3C3)} (D and E become unreachable and are dropped).", "7"),
    ]
    out = []
    for q, u, what, ans, ch in rows:
        out.append(_row([f"<td class='q'><b>{q}</b></td>",
                         f"<td><span class='unit-chip {u.lower()}'>{u}</span></td>",
                         f"<td class='w'>{what}</td>", f"<td class='a'>{ans}</td>", f"<td class='c'>Ch {ch}</td>"]))
    return ("<table class='grid full keys'><thead><tr><th>Q</th><th>Unit</th><th class='l'>Asked</th>"
            "<th class='l'>Final answer (full working in the chapter)</th><th>Where</th></tr></thead><tbody>"
            + "".join(out) + "</tbody></table>")


# ================================================================== Practice Q1: ambiguity of S -> SS | a

G_K1 = Grammar.parse("S -> S S | a")
assert count_lmds(G_K1, "aaa") == 2
P_K1A = [("S", "S S"), ("S", "a"), ("S", "S S"), ("S", "a"), ("S", "a")]
P_K1B = [("S", "S S"), ("S", "S S"), ("S", "a"), ("S", "a"), ("S", "a")]
F_K1A, F_K1B = lmd(G_K1, P_K1A), lmd(G_K1, P_K1B)
T_K1A, T_K1B = tree_from_lmd(G_K1, P_K1A), tree_from_lmd(G_K1, P_K1B)
assert T_K1A != T_K1B


def kt_amb_d():
    return derivation_html(F_K1A) + derivation_html(F_K1B)


def kt_amb_trees():
    t1 = tree_svg(T_K1A, dx=36, dy=46, caption="Tree 1: a · (aa)", scale=0.8)
    t2 = tree_svg(T_K1B, dx=36, dy=46, caption="Tree 2: (aa) · a", scale=0.8)
    return f"<div class='row top'><div class='auto'>{t1}</div><div class='auto'>{t2}</div></div>"


# ================================================================== Practice Q2: CNF of S -> aSb | ab

G_K2 = Grammar.parse("S -> a S b | a b")
G_K2_S2 = Grammar.parse("""S -> Ca S Cb | Ca Cb
Ca -> a
Cb -> b""")
G_K2_CNF = Grammar.parse("""S -> Ca D1 | Ca Cb
D1 -> S Cb
Ca -> a
Cb -> b""")
assert G_K2_CNF.is_cnf() and not G_K2_S2.is_cnf()
check_same(G_K2, G_K2_S2, "ab", 12, what="kit CNF step 2")
check_same(G_K2, G_K2_CNF, "ab", 12, what="kit CNF")


def kt_cnf():
    return (f"<div class='gflow'>{gbox(G_K2, 'Given')}{gbox(G_K2_S2, 'Step 2: terminals out')}"
            f"{gbox(G_K2_CNF, 'Step 3: CNF ✓')}</div>")


# ================================================================== Practice Q3: build CFGs

def _blocks(w, letters):
    m = re.fullmatch("".join(f"({c}*)" for c in letters), w)
    return [len(x) for x in m.groups()] if m else None


G_K3A = Grammar.parse("""S -> a S | A
A -> a A b | ε""")
check_pred(G_K3A, "ab", 11, lambda w: (lambda b: b is not None and b[0] >= b[1])(_blocks(w, "ab")), "kit n>=m")
G_K3B = Grammar.parse("""S -> A B
A -> a A b | ε
B -> b B c | ε""")
check_pred(G_K3B, "abc", 8, lambda w: (lambda b: b is not None and b[1] == b[0] + b[2])(_blocks(w, "abc")), "kit j=i+k")


def kt_cfg_a():
    return gbox(G_K3A) + derivation_html(lmd(G_K3A, [("S", "a S"), ("S", "A"), ("A", "a A b"), ("A", "ε")]))


def kt_cfg_b():
    return gbox(G_K3B) + derivation_html(lmd(G_K3B, [("S", "A B"), ("A", "a A b"), ("A", "ε"), ("B", "b B c"),
                                                     ("B", "ε")]))


# ================================================================== Practice Q4: PDA by empty stack

D_K4 = {("q0", "a", "Z0"): [("q0", ("a", "Z0"))], ("q0", "a", "a"): [("q0", ("a", "a"))],
        ("q0", "b", "a"): [("q1", ())], ("q1", "b", "a"): [("q1", ())],
        ("q1", EPS, "Z0"): [("q1", ())]}
PDA_K4 = PDA(D_K4, "q0", accept="empty", states=["q0", "q1"])
pda_check(PDA_K4, "ab", 10, lambda w: len(w) >= 2 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "kit PDA empty")


def kt_pda_empty_delta():
    return delta_list_html(PDA_K4)


def kt_pda_empty_trace():
    return trace_table(PDA_K4, "aabb")


# ================================================================== Practice Q5: CFG -> PDA for wcw^R

G_K5 = Grammar.parse("S -> a S a | b S b | c")
PDA_K5 = from_cfg(G_K5)


def _wcwr(w):
    if w.count("c") != 1:
        return False
    x, y = w.split("c")
    return y == x[::-1]


pda_check(PDA_K5, "abc", 7, _wcwr, "kit CFG->PDA")


def kt_cfgpda_g():
    return gbox(G_K5)


def kt_cfgpda_delta():
    return delta_list_html(PDA_K5)


def kt_cfgpda_trace():
    return trace_table(PDA_K5, "abcba")


# ================================================================== Practice Q6: clean-up

G_K6A = Grammar.parse("""S -> A | b b
A -> B | b
B -> S | a""")
G_K6A_U = G_K6A.eliminate_units()
G_K6A_F = G_K6A_U.remove_useless()
assert all(len(b) != 1 or not Grammar.is_var(b[0]) for _, b in G_K6A_U.productions())
assert list(G_K6A_F.rules) == ["S"] and sorted(G_K6A_F.rules["S"]) == sorted([("b", "b"), ("b",), ("a",)])
check_same(G_K6A, G_K6A_F, "ab", 9, what="kit unit")

G_K6B = Grammar.parse("""S -> A a B | a a B
A -> ε
B -> b b A | ε""")
assert G_K6B.nullable() == {"A", "B"}
G_K6B_E = G_K6B.eliminate_eps()
G_K6B_F = G_K6B_E.remove_useless()
assert "A" not in G_K6B_F.rules
assert sorted(G_K6B_F.rules["S"]) == sorted([("a", "B"), ("a",), ("a", "a", "B"), ("a", "a")])
assert G_K6B_F.rules["B"] == [("b", "b")]
check_same(G_K6B, G_K6B_F, "ab", 9, what="kit eps")


def _drop_empty(g):
    return Grammar({h: bs for h, bs in g.rules.items() if bs}, g.start, [h for h in g.order if g.rules.get(h)])


def kt_unit():
    return (f"<div class='gflow'>{gbox(G_K6A, 'Given')}{gbox(G_K6A_U, 'Units removed')}"
            f"{gbox(G_K6A_F, 'Useless removed ✓')}</div>")


def kt_eps():
    return (f"<div class='gflow'>{gbox(G_K6B, 'Given')}{gbox(_drop_empty(G_K6B_E), 'ε removed (A has nothing left)')}"
            f"{gbox(G_K6B_F, 'Useless removed ✓')}</div>")


# ================================================================== Practice Q7: CFL pumping lemma

def _k7a(s):
    b = _blocks(s, "abc")
    return b is not None and b[0] == b[1] and b[2] <= b[0]


# case rule used in the written proof: pump UP if v or x contains a c, otherwise pump DOWN
pump_check(_k7a, lambda n: "a" * n + "b" * n + "c" * n, lambda n, u, v, w, x, y: 2 if "c" in v + x else 0, range(1, 7))


def _square(s):
    r = int(round(len(s) ** 0.5))
    return set(s) <= {"a"} and r * r == len(s)


pump_check(_square, lambda n: "a" * (n * n), lambda n, *p: 2, range(1, 9))


# ================================================================== Practice Q8: Turing machines

D_K8A = dict(D_AB)
D_K8A[("q0", "B")] = ("q4", "B", "R")
TM_K8A = TM(D_K8A, "q0", finals={"q4"})
tm_check(TM_K8A, "ab", 10, lambda w: len(w) % 2 == 0 and w == "a" * (len(w) // 2) + "b" * (len(w) // 2), "kit TM n>=0")

STATES_K8B = ["q0", "q1", "q2", "q3", "q4", "q5"]
D_K8B = {("q0", "a"): ("q1", "X", "R"), ("q0", "Y"): ("q4", "Y", "R"),
         ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "b"): ("q2", "Y", "R"),
         ("q2", "b"): ("q3", "Y", "L"),
         ("q3", "Y"): ("q3", "Y", "L"), ("q3", "a"): ("q3", "a", "L"), ("q3", "X"): ("q0", "X", "R"),
         ("q4", "Y"): ("q4", "Y", "R"), ("q4", "B"): ("q5", "B", "R")}
TM_K8B = TM(D_K8B, "q0", finals={"q5"})
tm_check(TM_K8B, "ab", 12, lambda w: (lambda b: b is not None and b[0] >= 1 and b[1] == 2 * b[0])(_blocks(w, "ab")),
         "kit TM a^n b^2n")
_ACC_K8B, _IDS_K8B, _STEPS_K8B = TM_K8B.run("abb")
assert _ACC_K8B
_ACC_AABB, _IDS_AABB, _STEPS_AABB = TM_AB.run("aabb")
assert _ACC_AABB


def kt_tm_a2b_table():
    return ttable(D_K8B, STATES_K8B, ["a", "b", "X", "Y", "B"], {"q5"})


def kt_tm_a2b_ids():
    return id_list(TM_K8B, "abb", cols=2)


def kt_tm_a2b_moves():
    return str(len(_STEPS_K8B))


def kt_tm_aabb_ids():
    return id_list(TM_AB, "aabb", cols=2)


def kt_tm_aabb_moves():
    return str(len(_STEPS_AABB))


def kt_moves(which, w):
    """Number of moves the chapter machines need to accept w (used in the cheat sheet)."""
    acc, _, steps = {"ab": TM_AB, "abc": TM_ABC}[which].run(w)
    assert acc
    return str(len(steps))


__all__ = [n for n in dir() if n.startswith(("c2_", "kt_"))]
