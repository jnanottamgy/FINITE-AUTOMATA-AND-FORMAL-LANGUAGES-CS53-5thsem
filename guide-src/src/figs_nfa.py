"""Chapters 4–7: NFA, ε-NFA, applications, differences. Everything verified by brute force."""
import html

from fa import (Diagram, EPS, check_lang, eclose, move, nfa_accepts, dfa_accepts, sname, set_html, trans_table)
from figs_dfa import mk_dfa, trace as dfa_trace

L = 11


def mk_nfa(rows, start, finals, sigma):
    """rows: {state: [sets in sigma order]} — sigma may include EPS."""
    delta = {}
    for q, ts in rows.items():
        for a, t in zip(sigma, ts):
            if t:
                delta[(q, a)] = set(t)
    return dict(states=list(rows), sigma=[a for a in sigma if a != EPS], delta=delta, start=start,
                finals=set(finals), cols=list(sigma))


def nfa_table(n, order=None):
    order = order or n["states"]
    return trans_table(n["states"], n["cols"], lambda q, a: set_html(n["delta"].get((q, a), set()), order),
                       n["start"], n["finals"])


def sets_trace(n, w, eps=False, order=None):
    order = order or n["states"]
    d = n["delta"]
    S = eclose(d, {n["start"]}) if eps else frozenset({n["start"]})

    def chip(S):
        cls = "s"
        if S & n["finals"]:
            cls += " f"
        if not S:
            cls += " d"
        return f'<span class="{cls}">{set_html(S, order)}</span>'

    parts = [f'<span class="w">“{html.escape(w or "ε")}”</span>', chip(S)]
    for c in w:
        S = move(d, S, c)
        if eps:
            S = eclose(d, S)
        parts.append(f'<span class="a">{html.escape(c)}</span>')
        parts.append(chip(S))
    ok = bool(S & n["finals"])
    parts.append(f'<span class="verdict {"ok" if ok else "no"}">{"ACCEPT ✓" if ok else "REJECT ✗"}</span>')
    return f'<div class="trace">{"".join(parts)}</div>'


# ------------------------------------------------------------------ Chapter 4: NFA

N01 = mk_nfa({"q0": [{"q0", "q1"}, {"q0"}], "q1": [set(), {"q2"}], "q2": [set(), set()]}, "q0", {"q2"}, "01")
check_lang("01", L, lambda w: nfa_accepts(N01, w), lambda w: w.endswith("01"), "NFA ends 01")


def nfa01_diagram():
    d = Diagram({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, start="q0", finals={"q2"})
    d.edge("q0", "q0", "0, 1", loop=-90)
    d.edge("q0", "q1", "0")
    d.edge("q1", "q2", "1")
    return d.render(caption="NFA accepting all strings that end in 01 (Hopcroft Example 2.6). "
                            "In q₀ reading 0 there are two choices: stay in q₀ or jump to q₁.")


def nfa01_table():
    return nfa_table(N01)


def nfa01_tree():
    w = "00101"
    rows = {"q0": 0, "q1": 62, "q2": 124}
    gap = 104
    pos, labels, finals = {}, {}, set()
    alive = [{"q0"}]
    for t, c in enumerate(w):
        nxt = set()
        for p in alive[-1]:
            nxt |= N01["delta"].get((p, c), set())
        alive.append(nxt)
    for t, S in enumerate(alive):
        for q in S:
            name = f"{q}@{t}"
            pos[name] = (t * gap, rows[q])
            labels[name] = q
            if t == len(w) and q in N01["finals"]:
                finals.add(name)
    d = Diagram(pos, start="q0@0", finals=finals, labels=labels, R=18, font=14, start_label=False)
    for t, c in enumerate(w):
        for p in alive[t]:
            targets = N01["delta"].get((p, c), set())
            for r in targets:
                d.edge(f"{p}@{t}", f"{r}@{t+1}", "")
            if not targets:
                x, y = pos[f"{p}@{t}"]
                d.note(x + 34, y, "✗ stuck", "#dc2626", 10.5, 800, "start")
    for t, c in enumerate(w):
        d.note(t * gap + gap / 2, -38, f"read {c}", "#ea580c", 11, 800)
    d.note(len(w) * gap + 32, 124, "← final ⇒ ACCEPT", "#16a34a", 11, 800, "start")
    return d.render(caption="All possible runs of the NFA on 00101 (like Hopcroft Fig. 2.10). Copies that get "
                            "<b style='color:#dc2626'>stuck</b> simply die. At the end one copy sits in the final "
                            "state q₂, so the string is accepted.")


def nfa01_sets():
    return sets_trace(N01, "00101") + sets_trace(N01, "0110")


def nfa01_dhat():
    w = "00101"
    rows = ['<tr><td>$\\dhat(q_0,\\varepsilon)$</td><td>basis</td><td>{q<sub>0</sub>}</td></tr>']
    S = frozenset({"q0"})
    for i, c in enumerate(w):
        T = move(N01["delta"], S, c)
        parts = " \\cup ".join(f"\\delta({q[0]}_{q[1:]},{c})" for q in sorted(S))
        rows.append(f"<tr><td>$\\dhat(q_0,{w[:i+1]})$</td><td>${parts}$</td><td>{set_html(T, N01['states'])}</td></tr>")
        S = T
    return ('<table class="grid c"><thead><tr><th>Compute</th><th>Union of moves from every current state</th>'
            '<th>Result</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


NSEC = mk_nfa({"p": [{"p"}, {"p", "q"}], "q": [{"r"}, {"r"}], "r": [set(), set()]}, "p", {"r"}, "01")
check_lang("01", L, lambda w: nfa_accepts(NSEC, w), lambda w: len(w) >= 2 and w[-2] == "1", "NFA second last 1")


def nfa_second1():
    d = Diagram({"p": (0, 0), "q": (160, 0), "r": (320, 0)}, start="p", finals={"r"})
    d.edge("p", "p", "0, 1", loop=-90)
    d.edge("p", "q", "1")
    d.edge("q", "r", "0, 1")
    return d.render(caption="3-state NFA: \"guess\" that the 1 you are reading is the second-last symbol.")


# ------------------------------------------------------------------ Chapter 5: ε-NFA

EABC = mk_nfa({"q0": [{"q0"}, set(), set(), {"q1"}], "q1": [set(), {"q1"}, set(), {"q2"}],
               "q2": [set(), set(), {"q2"}, set()]}, "q0", {"q2"}, ["a", "b", "c", EPS])
EABC["sigma"] = ["a", "b", "c"]
import re as _re  # noqa: E402
check_lang("abc", 9, lambda w: nfa_accepts(EABC, w, eps=True), lambda w: _re.fullmatch("a*b*c*", w) is not None, "abc")


def enfa_abc():
    d = Diagram({"q0": (0, 0), "q1": (170, 0), "q2": (340, 0)}, start="q0", finals={"q2"})
    d.edge("q0", "q0", "a", loop=-90)
    d.edge("q1", "q1", "b", loop=-90)
    d.edge("q2", "q2", "c", loop=-90)
    d.edge("q0", "q1", EPS)
    d.edge("q1", "q2", EPS)
    return d.render(caption="ε-NFA for a*b*c*: some a's, then some b's, then some c's (any of them may be zero). "
                            "The pink dashed arrows are free ε-moves.")


def enfa_abc_table():
    return nfa_table(EABC)


def eclose_table(n, order=None, highlight=None):
    order = order or n["states"]
    rows = []
    for q in n["states"]:
        E = eclose(n["delta"], {q})
        rows.append(f"<tr><td><b>{sname(q)}</b></td><td>{set_html(E, order)}</td></tr>")
    return ('<table class="grid c"><thead><tr><th>State q</th><th>ECLOSE(q)</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>")


def enfa_abc_eclose():
    return eclose_table(EABC)


ECL = {("1", EPS): {"2", "4"}, ("2", EPS): {"3"}, ("3", EPS): {"6"}, ("4", "a"): {"5"}, ("5", EPS): {"7"}}
assert eclose(ECL, {"1"}) == frozenset({"1", "2", "3", "4", "6"})
assert eclose(ECL, {"5"}) == frozenset({"5", "7"})


def eclose_demo():
    d = Diagram({"1": (0, 60), "2": (120, 0), "3": (240, 0), "6": (360, 0), "4": (120, 120), "5": (240, 120),
                 "7": (360, 120)}, start="1", highlight={"1", "2", "3", "4", "6"}, R=19)
    d.edge("1", "2", EPS)
    d.edge("2", "3", EPS)
    d.edge("3", "6", EPS)
    d.edge("1", "4", EPS, side=-1)
    d.edge("4", "5", "a")
    d.edge("5", "7", EPS)
    return d.render(caption="ECLOSE(1) = {1, 2, 3, 4, 6} (orange rings). We may follow ε-arrows as far as we like, "
                            "but the arrow 4 → 5 needs input <code>a</code>, so 5 and 7 are not included.")


def enfa_abc_traces():
    return sets_trace(EABC, "abbc", eps=True) + sets_trace(EABC, "ba", eps=True) + sets_trace(EABC, "", eps=True)


# ------------------------------------------------------------------ Chapter 6: applications

TEXT = {}


def text_search_nfa():
    d = Diagram({"1": (0, 70), "2": (125, 0), "3": (245, 0), "4": (365, 0), "5": (125, 140), "6": (245, 140),
                 "7": (365, 140), "8": (485, 140)}, start="1", finals={"4", "8"}, R=19)
    d.edge("1", "1", "Σ", loop=-90)
    d.edge("1", "2", "w")
    d.edge("2", "3", "e")
    d.edge("3", "4", "b")
    d.edge("1", "5", "e", side=-1)
    d.edge("5", "6", "b")
    d.edge("6", "7", "a")
    d.edge("7", "8", "y")
    return d.render(caption="Hopcroft Fig. 2.16: an NFA that searches a document for the keywords "
                            "<b>web</b> and <b>ebay</b>. State 1 loops on every symbol (Σ) and keeps "
                            "\"guessing\" where a keyword starts.")


DEC = mk_nfa({"q0": [{"q1"}, {"q1"}, set(), set(), {"q1"}],
              "q1": [set(), set(), {"q2"}, {"q1", "q4"}, set()],
              "q2": [set(), set(), set(), {"q3"}, set()],
              "q3": [set(), set(), set(), {"q3"}, {"q5"}],
              "q4": [set(), set(), {"q3"}, set(), set()],
              "q5": [set(), set(), set(), set(), set()]}, "q0", {"q5"}, ["+", "-", ".", "d", EPS])
DEC["sigma"] = ["+", "-", ".", "d"]
check_lang(["+", "-", ".", "d"], 7, lambda w: nfa_accepts(DEC, w, eps=True),
           lambda w: _re.fullmatch(r"[+\-]?(d+\.d*|d*\.d+)", w) is not None, "decimal")


def decimal_enfa():
    d = Diagram({"q0": (0, 0), "q1": (140, 0), "q2": (280, 0), "q3": (420, 0), "q5": (560, 0), "q4": (280, 115)},
                start="q0", finals={"q5"})
    d.edge("q0", "q1", "ε,+,-")
    d.edge("q1", "q1", "0..9", loop=-90)
    d.edge("q1", "q2", ".")
    d.edge("q2", "q3", "0..9")
    d.edge("q3", "q3", "0..9", loop=-90)
    d.edge("q3", "q5", EPS)
    d.edge("q1", "q4", "0..9", side=-1)
    d.edge("q4", "q3", ".", side=-1)
    return d.render(caption="Hopcroft Fig. 2.18: ε-NFA accepting decimal numbers such as 5.2, +.6, -12. or 3.14. "
                            "The ε on q₀ → q₁ makes the sign <b>optional</b>.")


# ------------------------------------------------------------------ Chapter 7: comparison

DFA01 = mk_dfa({"A": ["B", "A"], "B": ["B", "C"], "C": ["B", "A"]}, "A", {"C"}, "01")
check_lang("01", L, lambda w: dfa_accepts(DFA01, w), lambda w: w.endswith("01"), "DFA ends 01")
E01 = mk_nfa({"s0": [{"s0"}, {"s0"}, {"s1"}], "s1": [{"s2"}, set(), set()], "s2": [set(), {"s3"}, set()],
              "s3": [set(), set(), set()]}, "s0", {"s3"}, ["0", "1", EPS])
E01["sigma"] = ["0", "1"]
check_lang("01", L, lambda w: nfa_accepts(E01, w, eps=True), lambda w: w.endswith("01"), "eNFA ends 01")


def cmp_dfa():
    d = Diagram({"A": (0, 0), "B": (125, 0), "C": (250, 0)}, start="A", finals={"C"}, R=19)
    d.edge("A", "A", "1", loop=-90)
    d.edge("A", "B", "0")
    d.edge("B", "B", "0", loop=-90)
    d.edge("B", "C", "1", bend=0.22)
    d.edge("C", "B", "0", bend=0.22)
    d.edge("C", "A", "1", bend=0.45)
    return d.render(caption="DFA: 3 states, every arrow present")


def cmp_nfa():
    d = Diagram({"q0": (0, 0), "q1": (125, 0), "q2": (250, 0)}, start="q0", finals={"q2"}, R=19)
    d.edge("q0", "q0", "0, 1", loop=-90)
    d.edge("q0", "q1", "0")
    d.edge("q1", "q2", "1")
    return d.render(caption="NFA: choices allowed, missing arrows OK")


def cmp_enfa():
    d = Diagram({"s0": (0, 0), "s1": (105, 0), "s2": (210, 0), "s3": (315, 0)}, start="s0", finals={"s3"}, R=19)
    d.edge("s0", "s0", "0, 1", loop=-90)
    d.edge("s0", "s1", EPS)
    d.edge("s1", "s2", "0")
    d.edge("s2", "s3", "1")
    return d.render(caption="ε-NFA: may also jump for free on ε")
