"""Chapters 11–14: regular expressions, Kleene / Thompson, state elimination. All REs verified."""
import html
import itertools
import re

from fa import Diagram, EPS, all_strings, check_lang, dfa_accepts, nfa_accepts, re_accepts, regex_to_py
from figs_dfa import mk_dfa, P
from figs_nfa import mk_nfa

ML = 10  # verification length


def shortlex(r, sigma, n=8, limit=7):
    out = []
    for w in all_strings(sigma, n):
        if re_accepts(r, w):
            out.append(w)
            if len(out) >= limit:
                break
    return out


def show(ws):
    return ", ".join(f"<code>{w if w else 'ε'}</code>" for w in ws)


def rehtml(r):
    """Pretty RE: ε in pink, stars as superscripts."""
    s = html.escape(r)
    s = s.replace("ε", '<span class="c-eps">ε</span>')
    s = s.replace("*", "<sup>*</sup>")
    return f'<span class="rex">{s}</span>'


# ------------------------------------------------------------------ Chapter 11

L1 = ["0", "11"]
M1 = ["", "1"]
UNION = sorted(set(L1) | set(M1), key=lambda w: (len(w), w))
CONCAT = sorted({x + y for x in L1 for y in M1}, key=lambda w: (len(w), w))
STAR4 = [w for w in all_strings("01", 4) if re.fullmatch("(0|11)*", w)]
assert UNION == ["", "0", "1", "11"]
assert CONCAT == ["0", "01", "11", "111"]


def ops_example():
    return (f'<table class="grid full"><thead><tr><th class="l">Operation</th><th class="l">Meaning</th>'
            f'<th class="l">With L = {{0, 11}}, M = {{ε, 1}}</th></tr></thead><tbody>'
            f'<tr><td><b>Union</b> $L \\cup M$</td><td>strings in L <b>or</b> in M</td><td>{{{show(UNION)}}}</td></tr>'
            f'<tr><td><b>Concatenation</b> $LM$</td><td>a string of L <b>followed by</b> a string of M (every pair)</td><td>{{{show(CONCAT)}}}</td></tr>'
            f'<tr><td><b>Kleene star</b> $L^*$</td><td>glue <b>zero or more</b> strings of L together</td><td>{{{show(STAR4)}, …}} (all up to length 4)</td></tr>'
            f'</tbody></table>')


READ = [
    ("a*", "zero or more a's", "ab"),
    ("a(a)*", "one or more a's (also written a<sup>+</sup>)", "ab"),
    ("(a+b)*", "every string over {a, b}", "ab"),
    ("a+b*", "either a single a, or any number of b's (precedence!)", "ab"),
    ("(a+b)(a+b)", "every string of length exactly 2", "ab"),
    ("a*b*", "some a's, then some b's (a's never after b's)", "ab"),
    ("(ab)*", "ab repeated: ε, ab, abab, …", "ab"),
    ("ab*", "an a followed by any number of b's", "ab"),
    ("(a+b)*abb", "strings ending in abb", "ab"),
    ("0*10*", "exactly one 1", "01"),
    ("(0+1)*1(0+1)*", "at least one 1", "01"),
    ("(ε+0)(1+10)*", "strings with no two consecutive 0s", "01"),
]


def read_table():
    rows = []
    for r, meaning, sig in READ:
        rows.append(f"<tr><td>{rehtml(r)}</td><td>{meaning}</td><td>{show(shortlex(r, sig))}</td></tr>")
    return ('<table class="grid full"><thead><tr><th class="l">RE</th><th class="l">In words</th>'
            '<th class="l">Shortest strings in it</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


# sanity of the "in words" column
check_lang("01", ML, lambda w: re_accepts("(ε+0)(1+10)*", w), lambda w: "00" not in w, "no 00")
check_lang("ab", ML, lambda w: re_accepts("a+b*", w), lambda w: w == "a" or set(w) <= {"b"}, "a+b*")

WRITE = [
    ("All strings over {a, b}", "ab", lambda w: True, "(a+b)*", "Any symbol, any number of times."),
    ("Strings starting with a", "ab", lambda w: w[:1] == "a", "a(a+b)*", "Fix the first symbol, then anything."),
    ("Strings ending with ab", "ab", lambda w: w.endswith("ab"), "(a+b)*ab", "Anything, then fix the end."),
    ("Strings containing aa", "ab", lambda w: "aa" in w, "(a+b)*aa(a+b)*", "Anything · pattern · anything."),
    ("Strings that start and end with different symbols", "ab",
     lambda w: len(w) >= 2 and w[0] != w[-1], "a(a+b)*b+b(a+b)*a", "Two cases joined with +."),
    ("Strings that start and end with the same symbol", "ab",
     lambda w: len(w) >= 1 and w[0] == w[-1], "a+b+a(a+b)*a+b(a+b)*b", "Don't forget the 1-letter strings a and b!"),
    ("Exactly two a's", "ab", lambda w: w.count("a") == 2, "b*ab*ab*", "Place the two a's; b* fills every gap."),
    ("At least two a's", "ab", lambda w: w.count("a") >= 2, "(a+b)*a(a+b)*a(a+b)*", "Two a's somewhere, anything around."),
    ("At most two a's", "ab", lambda w: w.count("a") <= 2, "b*(ε+a)b*(ε+a)b*", "Each a is optional: (ε + a)."),
    ("Even length", "ab", lambda w: len(w) % 2 == 0, "((a+b)(a+b))*", "Blocks of 2, repeated."),
    ("Odd length", "ab", lambda w: len(w) % 2 == 1, "(a+b)((a+b)(a+b))*", "One symbol, then even length."),
    ("Length divisible by 3", "ab", lambda w: len(w) % 3 == 0, "((a+b)(a+b)(a+b))*", "Blocks of 3, repeated."),
    ("Even number of a's", "ab", lambda w: w.count("a") % 2 == 0, "b*(ab*ab*)*", "a's come in pairs, b's anywhere."),
    ("Number of a's divisible by 3", "ab", lambda w: w.count("a") % 3 == 0, "b*(ab*ab*ab*)*", "a's in groups of three."),
    ("No two consecutive a's", "ab", lambda w: "aa" not in w, "(b+ab)*(ε+a)", "Every a is followed by a b, except maybe the last one."),
    ("Third symbol from the right is a", "ab", lambda w: len(w) >= 3 and w[-3] == "a", "(a+b)*a(a+b)(a+b)",
     "Fix a, then exactly 2 more symbols."),
    ("At least one 0 and at least one 1", "01", lambda w: "0" in w and "1" in w,
     "(0+1)*0(0+1)*1(0+1)*+(0+1)*1(0+1)*0(0+1)*", "0 before 1, or 1 before 0."),
    ("Every 0 is immediately followed by a 1", "01", lambda w: re.search("0(?!1)", w) is None, "(1+01)*",
     "Building blocks: 1 and 01."),
    ("Alternating 0s and 1s (Hopcroft Ex 3.2)", "01", lambda w: "00" not in w and "11" not in w,
     "(ε+1)(01)*(ε+0)", "Optional 1 in front, (01)*, optional 0 at the end."),
]
for desc, sig, pred, r, _ in WRITE:
    check_lang(sig, ML, lambda w, r=r: re_accepts(r, w), pred, f"RE {desc}")


def write_table():
    rows = []
    for i, (desc, sig, pred, r, tip) in enumerate(WRITE, 1):
        rows.append(f"<tr><td class='center'><b>{i}</b></td><td>{desc}{'' if sig == 'ab' else ' <span class=muted>(Σ={0,1})</span>'}</td>"
                    f"<td>{rehtml(r)}</td><td class='small'>{tip}</td></tr>")
    return ('<table class="grid full"><thead><tr><th>#</th><th class="l">Language (Σ = {a, b} unless noted)</th>'
            '<th class="l">Regular expression</th><th class="l">How to think</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>")


IDS = [
    ("∅ + R = R + ∅ = R", "∅ is the identity for +", None),
    ("εR = Rε = R", "ε is the identity for concatenation", None),
    ("∅R = R∅ = ∅", "∅ is the annihilator for concatenation", None),
    ("R + S = S + R", "union is commutative", None),
    ("(R + S) + T = R + (S + T)", "union is associative", None),
    ("(RS)T = R(ST)", "concatenation is associative", None),
    ("R(S + T) = RS + RT", "left distributive law", ("a(b+c)", "ab+ac")),
    ("(S + T)R = SR + TR", "right distributive law", ("(b+c)a", "ba+ca")),
    ("R + R = R", "idempotent law", None),
    ("RS ≠ SR (in general)", "concatenation is NOT commutative", None),
    ("(R*)* = R*", "starring twice changes nothing", ("(a*)*", "a*")),
    ("∅* = ε", "zero strings glued = ε", None),
    ("ε* = ε", "ε glued to itself is still ε", None),
    ("R⁺ = RR* = R*R", "one or more", ("aa*", "a*a")),
    ("R* = ε + R⁺", "zero, or one-or-more", ("a*", "ε+aa*")),
    ("R*R* = R*", "two stars in a row = one star", ("a*a*", "a*")),
    ("(ε + R)* = R*", "an optional ε adds nothing", ("(ε+a)*", "a*")),
    ("(R + S)* = (R*S*)*", "the famous one", ("(a+b)*", "(a*b*)*")),
    ("(RS)*R = R(SR)*", "shifting law", ("(ab)*a", "a(ba)*")),
]
for ident, _, chk in IDS:
    if chk:
        check_lang("abc", 8, lambda w, x=chk[0]: re_accepts(x, w), lambda w, y=chk[1]: re_accepts(y, w), ident)
# a counterexample for RS = SR
assert not re_accepts("ab", "ba")


def ids_table():
    rows = []
    for ident, meaning, chk in IDS:
        pretty = html.escape(ident).replace("*", "<sup>*</sup>").replace("⁺", "<sup>+</sup>")
        rows.append(f"<tr><td class='mono' style='white-space:nowrap'><b>{pretty}</b></td><td>{meaning}</td></tr>")
    return ('<table class="grid full"><thead><tr><th class="l">Identity</th><th class="l">Meaning</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>")


# ------------------------------------------------------------------ Chapter 13: Thompson pieces

def _box(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#fff7ed" fill-opacity="0.55" '
            f'stroke="#ea580c" stroke-width="1.6" stroke-dasharray="5 4"/>'
            f'<text x="{x + w / 2}" y="{y + h / 2}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="Plus Jakarta Sans" font-weight="800" font-size="16" fill="#ea580c">{label}</text>')


def th_basis():
    d1 = Diagram({"s": (0, 0), "f": (120, 0)}, start="s", finals={"f"}, R=17, start_label=False)
    d1.edge("s", "f", EPS)
    d2 = Diagram({"s": (0, 0), "f": (120, 0)}, start="s", finals={"f"}, R=17, start_label=False)
    d3 = Diagram({"s": (0, 0), "f": (120, 0)}, start="s", finals={"f"}, R=17, start_label=False)
    d3.edge("s", "f", "a")
    return (f'<div class="row">{d1.render(caption="RE <b>ε</b>")}{d2.render(caption="RE <b>∅</b> (no path at all)")}'
            f'{d3.render(caption="RE <b>a</b>")}</div>')


def th_union():
    d = Diagram({"s": (0, 70), "r1": (110, 0), "r2": (250, 0), "t1": (110, 140), "t2": (250, 140), "f": (360, 70)},
                start="s", finals={"f"}, R=15, labels={"r1": "", "r2": "", "t1": "", "t2": "", "s": "", "f": ""},
                start_label=False)
    d.edge("s", "r1", EPS)
    d.edge("s", "t1", EPS, side=-1)
    d.edge("r2", "f", EPS)
    d.edge("t2", "f", EPS, side=-1)
    d.extra.append(_box(85, -26, 190, 52, "R"))
    d.extra.append(_box(85, 114, 190, 52, "S"))
    return d.render(caption="<b>R + S</b>: a new start state branches by ε into R or S, and both finish by ε in a new final state.")


def th_concat():
    d = Diagram({"r1": (0, 0), "r2": (130, 0), "t1": (230, 0), "t2": (360, 0)}, start="r1", finals={"t2"}, R=15,
                labels={"r1": "", "r2": "", "t1": "", "t2": ""}, start_label=False)
    d.edge("r2", "t1", EPS)
    d.extra.append(_box(-25, -26, 180, 52, "R"))
    d.extra.append(_box(205, -26, 180, 52, "S"))
    return d.render(caption="<b>RS</b>: the final state of R is joined by ε to the start state of S.")


def th_star():
    d = Diagram({"s": (0, 0), "r1": (110, 0), "r2": (250, 0), "f": (360, 0)}, start="s", finals={"f"}, R=15,
                labels={"r1": "", "r2": "", "s": "", "f": ""}, start_label=False)
    d.edge("s", "r1", EPS)
    d.edge("r2", "f", EPS)
    d.edge("r2", "r1", EPS, bend=0.55)
    d.edge("s", "f", EPS, bend=0.38)
    d.extra.append(_box(85, -26, 190, 52, "R"))
    return d.render(caption="<b>R*</b>: skip R entirely (bottom ε), or go through R and loop back (top ε) as often as you like.")


THOM = mk_nfa({
    "0": [set(), set(), {"1", "7"}], "1": [set(), set(), {"2", "4"}], "2": [{"3"}, set(), set()],
    "3": [set(), set(), {"6"}], "4": [set(), {"5"}, set()], "5": [set(), set(), {"6"}],
    "6": [set(), set(), {"1", "7"}], "7": [{"8"}, set(), set()], "8": [set(), {"9"}, set()],
    "9": [set(), {"10"}, set()], "10": [set(), set(), set()]}, "0", {"10"}, ["a", "b", EPS])
THOM["sigma"] = ["a", "b"]
check_lang("ab", ML, lambda w: nfa_accepts(THOM, w, eps=True), lambda w: w.endswith("abb"), "Thompson (a+b)*abb")


def th_example():
    d = Diagram({"0": (0, 80), "1": (95, 80), "2": (180, 20), "3": (270, 20), "4": (180, 140), "5": (270, 140),
                 "6": (360, 80), "7": (455, 80), "8": (545, 80), "9": (635, 80), "10": (725, 80)},
                start="0", finals={"10"}, R=17, font=14)
    d.edge("0", "1", EPS)
    d.edge("1", "2", EPS)
    d.edge("1", "4", EPS, side=-1)
    d.edge("2", "3", "a")
    d.edge("4", "5", "b")
    d.edge("3", "6", EPS)
    d.edge("5", "6", EPS, side=-1)
    d.edge("6", "1", EPS, bend=-0.78)
    d.edge("0", "7", EPS, bend=-0.5)
    d.edge("6", "7", EPS)
    d.edge("7", "8", "a")
    d.edge("8", "9", "b")
    d.edge("9", "10", "b")
    return d.render(caption="ε-NFA for <b>(a+b)*abb</b>, built piece by piece. States 1–6 are (a+b), "
                            "the outer ε-arrows (0→1, 6→1, 6→7, 0→7) make it starred, and 7→8→9→10 spell abb. "
                            "Verified: it accepts exactly the strings ending in abb.", maxw=640)


# ------------------------------------------------------------------ Chapter 14: state elimination

def se_formula():
    before = Diagram({"q": (0, 60), "s": (150, 0), "p": (300, 60)}, R=19)
    before.edge("q", "s", "R1")
    before.edge("s", "s", "R2", loop=-90)
    before.edge("s", "p", "R3")
    before.edge("q", "p", "R4", side=-1)
    after = Diagram({"q": (0, 0), "p": (300, 0)}, R=19)
    after.edge("q", "p", "R4 + R1 R2* R3")
    return (f'<div class="row"><div>{before.render(caption="Before: s is in the middle")}</div>'
            f'<div class="auto" style="font-size:24pt;color:#ea580c;font-weight:800">⟹</div>'
            f'<div>{after.render(caption="After eliminating s")}</div></div>')


def se_two_state():
    d = Diagram({"A": (0, 0), "B": (220, 0)}, start="A", finals={"B"}, R=20)
    d.edge("A", "A", "R", loop=-90)
    d.edge("A", "B", "S", bend=0.22)
    d.edge("B", "A", "T", bend=0.22)
    d.edge("B", "B", "U", loop=-90)
    return d.render(caption="The general 2-state picture. Answer: (R + SU*T)* SU*.")


def se_one_state():
    d = Diagram({"A": (0, 0)}, start="A", finals={"A"}, R=20)
    d.edge("A", "A", "R", loop=-90)
    return d.render(caption="Start = final: answer R*.")


# Example 1: ends with 1
SE1 = mk_dfa({"A": ["A", "B"], "B": ["A", "B"]}, "A", {"B"}, "01")
SE1_RE = "(0+11*0)*11*"
check_lang("01", 12, lambda w: re_accepts(SE1_RE, w), lambda w: dfa_accepts(SE1, w), "SE1")
check_lang("01", 12, lambda w: re_accepts("(0+1)*1", w), lambda w: dfa_accepts(SE1, w), "SE1 simple")


def se_ex1():
    d = Diagram({"A": (0, 0), "B": (200, 0)}, start="A", finals={"B"})
    d.edge("A", "A", "0", loop=-90)
    d.edge("A", "B", "1", bend=0.22)
    d.edge("B", "A", "0", bend=0.22)
    d.edge("B", "B", "1", loop=-90)
    return d.render(caption="DFA accepting strings that end in 1.")


def se_ex1_b():
    d = Diagram({"S": (0, 0), "A": (130, 0), "B": (310, 0), "F": (440, 0)}, start="S", finals={"F"}, R=19)
    d.edge("S", "A", EPS)
    d.edge("A", "A", "0", loop=-90)
    d.edge("A", "B", "1", bend=0.22)
    d.edge("B", "A", "0", bend=0.22)
    d.edge("B", "B", "1", loop=-90)
    d.edge("B", "F", EPS)
    return d.render(caption="Style B: add a new start S and a new final F, joined by ε.")


def se_ex1_b2():
    d = Diagram({"S": (0, 0), "A": (170, 0), "F": (340, 0)}, start="S", finals={"F"}, R=19)
    d.edge("S", "A", EPS)
    d.edge("A", "A", "0 + 11*0", loop=-90)
    d.edge("A", "F", "11*")
    return d.render(caption="After eliminating B: A→B→A becomes the loop 11*0, and A→B→F becomes 11*.")


# Example 2: Hopcroft Example 3.6
SE2 = mk_nfa({"A": [{"A"}, {"A", "B"}], "B": [{"C"}, {"C"}], "C": [{"D"}, {"D"}], "D": [set(), set()]}, "A",
             {"C", "D"}, "01")
SE2_RE = "(0+1)*1(0+1)+(0+1)*1(0+1)(0+1)"
check_lang("01", 12, lambda w: re_accepts(SE2_RE, w), lambda w: nfa_accepts(SE2, w), "SE2")
check_lang("01", 12, lambda w: re_accepts(SE2_RE, w), lambda w: "1" in w[-3:-1], "SE2 meaning")


def se_ex2_a():
    d = Diagram({"A": (0, 0), "B": (150, 0), "C": (300, 0), "D": (450, 0)}, start="A", finals={"C", "D"})
    d.edge("A", "A", "0, 1", loop=-90)
    d.edge("A", "B", "1")
    d.edge("B", "C", "0, 1")
    d.edge("C", "D", "0, 1")
    return d.render(caption="Hopcroft Example 3.6: a 1 in the 2nd or 3rd position from the end.")


def se_ex2_b():
    d = Diagram({"A": (0, 0), "B": (150, 0), "C": (300, 0), "D": (450, 0)}, start="A", finals={"C", "D"})
    d.edge("A", "A", "0+1", loop=-90)
    d.edge("A", "B", "1")
    d.edge("B", "C", "0+1")
    d.edge("C", "D", "0+1")
    return d.render(caption="Step 1: write the labels as REs (0,1 becomes 0+1).")


def se_ex2_c():
    d = Diagram({"A": (0, 0), "C": (230, 0), "D": (420, 0)}, start="A", finals={"C", "D"})
    d.edge("A", "A", "0+1", loop=-90)
    d.edge("A", "C", "1(0+1)")
    d.edge("C", "D", "0+1")
    return d.render(caption="Step 2: eliminate B (A→B→C becomes 1(0+1); B has no loop).")


def se_ex2_d():
    d1 = Diagram({"A": (0, 0), "C": (230, 0)}, start="A", finals={"C"})
    d1.edge("A", "A", "0+1", loop=-90)
    d1.edge("A", "C", "1(0+1)")
    d2 = Diagram({"A": (0, 0), "D": (260, 0)}, start="A", finals={"D"})
    d2.edge("A", "A", "0+1", loop=-90)
    d2.edge("A", "D", "1(0+1)(0+1)")
    return (f'<div class="row"><div>{d1.render(caption="For final C: eliminate D (it has no exit, so just drop it)")}</div>'
            f'<div>{d2.render(caption="For final D: eliminate C")}</div></div>')


# Example 3: binary divisible by 3
SE3_RE = "(0+1(01*0)*1)*"
check_lang("01", 13, lambda w: re_accepts(SE3_RE, w), lambda w: dfa_accepts(P["div3"], w), "SE3")


def se_ex3_a():
    d = Diagram({"0": (0, 0), "1": (180, 0), "2": (360, 0)}, start="0", finals={"0"})
    d.edge("0", "0", "0", loop=-90)
    d.edge("0", "1", "1", bend=0.22)
    d.edge("1", "0", "1", bend=0.22)
    d.edge("1", "2", "0", bend=0.22)
    d.edge("2", "1", "0", bend=0.22)
    d.edge("2", "2", "1", loop=-90)
    return d.render(caption="The divisible-by-3 DFA from Chapter 3.")


def se_ex3_b():
    d = Diagram({"0": (0, 0), "1": (200, 0)}, start="0", finals={"0"})
    d.edge("0", "0", "0", loop=-90)
    d.edge("0", "1", "1", bend=0.22)
    d.edge("1", "0", "1", bend=0.22)
    d.edge("1", "1", "01*0", loop=-90)
    return d.render(caption="Eliminate state 2: the path 1 →0→ 2 (loop 1) →0→ 1 becomes the loop 01*0 on state 1.")


def se_ex3_c():
    d = Diagram({"0": (0, 0)}, start="0", finals={"0"})
    d.edge("0", "0", "0 + 1(01*0)*1", loop=-90, size=46)
    return d.render(caption="Eliminate state 1: the path 0 →1→ 1 (loop 01*0) →1→ 0 adds 1(01*0)*1 to the loop on 0.")


def re_inline(r):
    return rehtml(r)


def se1_re():
    return rehtml(SE1_RE)


def se2_re():
    return rehtml(SE2_RE)


def se3_re():
    return rehtml(SE3_RE)

# identity proof used in Chapter 11 (verified)
check_lang("01", 12, lambda w: re_accepts("(1+00*1)+(1+00*1)(0+10*1)*(0+10*1)", w),
           lambda w: re_accepts("0*1(0+10*1)*", w), "identity proof")

# ------------------------------------------------------------------ Chapter 12: real-world patterns
REAL = [
    ("PAN card", r"[A-Z]{5}[0-9]{4}[A-Z]", "ABCDE1234F", "ABCD1234EF", "5 letters, 4 digits, 1 letter"),
    ("GSTIN", r"[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]", "27ABCDE1234F1Z5", "27ABCDE1234F1X5",
     "state code + PAN + entity no. + Z + check char"),
    ("Indian mobile number", r"[6-9][0-9]{9}", "9876543210", "5876543210", "starts with 6–9, then 9 digits"),
    ("PIN code", r"[1-9][0-9]{5}", "560054", "056005", "6 digits, first digit not 0"),
    ("Identifier (C/Java)", r"[A-Za-z_][A-Za-z0-9_]*", "total_2", "2total", "letter or _, then letters, digits, _"),
    ("Unsigned integer", r"[0-9]+", "2026", "20a6", "one or more digits"),
]
for name, rx, good, bad, _ in REAL:
    assert re.fullmatch(rx, good), name
    assert not re.fullmatch(rx, bad), name


def real_table():
    rows = []
    for name, rx, good, bad, meaning in REAL:
        rows.append(f"<tr><td><b>{name}</b><div class='small muted'>{meaning}</div></td><td><code>{html.escape(rx)}</code></td>"
                    f"<td><span class='badge-yes'>✓</span> <code>{good}</code><br><span class='badge-no'>✗</span> <code>{bad}</code></td></tr>")
    return ('<table class="grid full"><thead><tr><th class="l">Pattern</th><th class="l">UNIX-style RE</th>'
            '<th class="l">Matches / doesn\'t</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
