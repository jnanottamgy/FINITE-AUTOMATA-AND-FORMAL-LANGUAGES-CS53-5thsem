"""Chapter 2 (DFA) and Chapter 3 (designing DFAs): diagrams, tables, traces — all verified."""
import html

from fa import (Diagram, EPS, all_strings, check_lang, dfa_accepts, sname, trans_table)

VERIFY_LEN = 11


def mk_dfa(rows, start, finals, sigma):
    """rows: {state: [targets in sigma order]}"""
    delta = {}
    for q, ts in rows.items():
        for a, t in zip(sigma, ts):
            delta[(q, a)] = t
    return dict(states=list(rows), sigma=list(sigma), delta=delta, start=start, finals=set(finals))


def verify(d, pred, what, maxlen=VERIFY_LEN):
    check_lang(d["sigma"], maxlen, lambda w: dfa_accepts(d, w), pred, what)


def trace(d, w, label=None):
    q = d["start"]
    parts = [f'<span class="w">{html.escape(label or ("“" + (w or "ε") + "”"))}</span>']

    def chip(q, first=False):
        cls = "s"
        if q in d["finals"]:
            cls += " f"
        if str(q) in ("D", "∅", "dead"):
            cls += " d"
        return f'<span class="{cls}">{sname(q)}</span>'

    parts.append(chip(q, True))
    for c in w:
        q = d["delta"][(q, c)]
        parts.append(f'<span class="a">{html.escape(c)}</span>')
        parts.append(chip(q))
    ok = q in d["finals"]
    parts.append(f'<span class="verdict {"ok" if ok else "no"}">{"ACCEPT ✓" if ok else "REJECT ✗"}</span>')
    return f'<div class="trace">{"".join(parts)}</div>'


def table(d, dead=()):
    return trans_table(d["states"], d["sigma"], lambda q, a: sname(d["delta"][(q, a)]), d["start"], d["finals"],
                       dead=dead)


# ------------------------------------------------------------------ Chapter 2

def light_switch():
    d = Diagram({"OFF": (0, 0), "ON": (190, 0)}, start="OFF", finals={"ON"}, R=24)
    d.edge("OFF", "ON", "p", bend=0.28)
    d.edge("ON", "OFF", "p", bend=0.28)
    return d.render(caption="A light bulb with one button <code>p</code>. Each press flips the state. "
                            "The machine accepts when the light ends ON, i.e. after an odd number of presses.")


EX21 = mk_dfa({"q0": ["q2", "q0"], "q2": ["q2", "q1"], "q1": ["q1", "q1"]}, "q0", {"q1"}, "01")
verify(EX21, lambda w: "01" in w, "HMU Ex 2.1")


def ex21_diagram():
    d = Diagram({"q0": (0, 0), "q2": (160, 0), "q1": (320, 0)}, start="q0", finals={"q1"})
    d.edge("q0", "q0", "1", loop=-90)
    d.edge("q0", "q2", "0")
    d.edge("q2", "q2", "0", loop=-90)
    d.edge("q2", "q1", "1")
    d.edge("q1", "q1", "0, 1", loop=-90)
    return d.render(caption="DFA A accepting all strings that contain <code>01</code> somewhere (Hopcroft Example 2.1).")


def ex21_table():
    return table(EX21)


def ex21_traces():
    return trace(EX21, "1001") + trace(EX21, "1100") + trace(EX21, "0")


def dhat_table():
    w = "1001"
    rows = ['<tr><td>$\\dhat(q_0, \\varepsilon)$</td><td>basis</td><td><b>q<sub>0</sub></b></td></tr>']
    q = "q0"
    for i, c in enumerate(w):
        prev = w[:i]
        nq = EX21["delta"][(q, c)]
        lhs = f"$\\dhat(q_0, {w[:i+1]})$"
        mid = f"$\\delta(\\dhat(q_0, {prev or '\\varepsilon'}), {c}) = \\delta({q[0]}_{q[1:]}, {c})$"
        rows.append(f"<tr><td>{lhs}</td><td>{mid}</td><td><b>{sname(nq)}</b></td></tr>")
        q = nq
    return ('<table class="grid c"><thead><tr><th>Compute</th><th>Rule used</th><th>Result</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>")


STARTA = mk_dfa({"q0": ["q1", "D"], "q1": ["q1", "q1"], "D": ["D", "D"]}, "q0", {"q1"}, "ab")
verify(STARTA, lambda w: w.startswith("a"), "starts with a")


def dead_demo():
    d = Diagram({"q0": (0, 0), "q1": (170, 0), "D": (0, 120)}, start="q0", finals={"q1"}, dead={"D"})
    d.edge("q0", "q1", "a")
    d.edge("q1", "q1", "a, b", loop=0)
    d.edge("q0", "D", "b", side=-1)
    d.edge("D", "D", "a, b", loop=0)
    return d.render(caption="Strings that start with <code>a</code>. Once a <code>b</code> comes first there is no hope, "
                            "so the machine falls into the red dead state D forever.")


def dead_table():
    return table(STARTA, dead={"D"})


# ------------------------------------------------------------------ Chapter 3 patterns

P = {}

P["startab"] = mk_dfa({"q0": ["q1", "D"], "q1": ["D", "q2"], "q2": ["q2", "q2"], "D": ["D", "D"]}, "q0", {"q2"}, "ab")
verify(P["startab"], lambda w: w.startswith("ab"), "starts ab")

P["endab"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q1", "q2"], "q2": ["q1", "q0"]}, "q0", {"q2"}, "ab")
verify(P["endab"], lambda w: w.endswith("ab"), "ends ab")

P["abb"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q1", "q2"], "q2": ["q1", "q3"], "q3": ["q3", "q3"]}, "q0", {"q3"}, "ab")
verify(P["abb"], lambda w: "abb" in w, "contains abb")

P["notabb"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q1", "q2"], "q2": ["q1", "q3"], "q3": ["q3", "q3"]}, "q0",
                     {"q0", "q1", "q2"}, "ab")
verify(P["notabb"], lambda w: "abb" not in w, "not contains abb")

P["evena"] = mk_dfa({"E": ["O", "E"], "O": ["E", "O"]}, "E", {"E"}, "ab")
verify(P["evena"], lambda w: w.count("a") % 2 == 0, "even a")

P["mod3a"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q2", "q1"], "q2": ["q0", "q2"]}, "q0", {"q0"}, "ab")
verify(P["mod3a"], lambda w: w.count("a") % 3 == 0, "a mod 3")

P["len3"] = mk_dfa({"q0": ["q1", "q1"], "q1": ["q2", "q2"], "q2": ["q0", "q0"]}, "q0", {"q0"}, "ab")
verify(P["len3"], lambda w: len(w) % 3 == 0, "len mod 3")

P["evenevn"] = mk_dfa({"EE": ["OE", "EO"], "OE": ["EE", "OO"], "EO": ["OO", "EE"], "OO": ["EO", "OE"]}, "EE", {"EE"}, "ab")
verify(P["evenevn"], lambda w: w.count("a") % 2 == 0 and w.count("b") % 2 == 0, "even a even b")

P["div3"] = mk_dfa({"0": ["0", "1"], "1": ["2", "0"], "2": ["1", "2"]}, "0", {"0"}, "01")
verify(P["div3"], lambda w: (int(w, 2) if w else 0) % 3 == 0, "binary div 3")

P["exact2a"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q2", "q1"], "q2": ["D", "q2"], "D": ["D", "D"]}, "q0", {"q2"}, "ab")
verify(P["exact2a"], lambda w: w.count("a") == 2, "exactly 2 a")
P["atleast2a"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q2", "q1"], "q2": ["q2", "q2"]}, "q0", {"q2"}, "ab")
verify(P["atleast2a"], lambda w: w.count("a") >= 2, "at least 2 a")
P["atmost2a"] = mk_dfa({"q0": ["q1", "q0"], "q1": ["q2", "q1"], "q2": ["D", "q2"], "D": ["D", "D"]}, "q0",
                       {"q0", "q1", "q2"}, "ab")
verify(P["atmost2a"], lambda w: w.count("a") <= 2, "at most 2 a")

P["same"] = mk_dfa({"q0": ["q1", "q3"], "q1": ["q1", "q2"], "q2": ["q1", "q2"], "q3": ["q4", "q3"], "q4": ["q4", "q3"]},
                   "q0", {"q1", "q3"}, "ab")
verify(P["same"], lambda w: len(w) >= 1 and w[0] == w[-1], "same start end")

P["second1"] = mk_dfa({"00": ["00", "01"], "01": ["10", "11"], "10": ["00", "01"], "11": ["10", "11"]}, "00",
                      {"10", "11"}, "01")
verify(P["second1"], lambda w: len(w) >= 2 and w[-2] == "1", "second last 1")


def p_startab():
    d = Diagram({"q0": (0, 0), "q1": (150, 0), "q2": (300, 0), "D": (150, 115)}, start="q0", finals={"q2"}, dead={"D"})
    d.edge("q0", "q1", "a")
    d.edge("q1", "q2", "b")
    d.edge("q2", "q2", "a, b", loop=0)
    d.edge("q0", "D", "b", side=-1)
    d.edge("q1", "D", "a", side=-1)
    d.edge("D", "D", "a, b", loop=0)
    return d.render()


def p_endab():
    d = Diagram({"q0": (0, 0), "q1": (160, 0), "q2": (320, 0)}, start="q0", finals={"q2"})
    d.edge("q0", "q0", "b", loop=-90)
    d.edge("q0", "q1", "a")
    d.edge("q1", "q1", "a", loop=-90)
    d.edge("q1", "q2", "b", bend=0.2)
    d.edge("q2", "q1", "a", bend=0.2)
    d.edge("q2", "q0", "b", bend=0.42)
    return d.render()


def _abb(finals, caption=""):
    d = Diagram({"q0": (0, 0), "q1": (140, 0), "q2": (280, 0), "q3": (420, 0)}, start="q0", finals=finals)
    d.edge("q0", "q0", "b", loop=-90)
    d.edge("q0", "q1", "a")
    d.edge("q1", "q1", "a", loop=-90)
    d.edge("q1", "q2", "b")
    d.edge("q2", "q1", "a", bend=0.32)
    d.edge("q2", "q3", "b")
    d.edge("q3", "q3", "a, b", loop=-90)
    return d.render(caption=caption)


def p_abb():
    return _abb({"q3"})


def p_notabb():
    return _abb({"q0", "q1", "q2"}, "Same machine, final and non-final states swapped.")


def p_evena():
    d = Diagram({"E": (0, 0), "O": (170, 0)}, start="E", finals={"E"})
    d.edge("E", "E", "b", loop=-90)
    d.edge("O", "O", "b", loop=-90)
    d.edge("E", "O", "a", bend=0.25)
    d.edge("O", "E", "a", bend=0.25)
    return d.render()


def p_mod3a():
    d = Diagram({"q0": (0, 0), "q1": (180, 0), "q2": (90, 135)}, start="q0", finals={"q0"})
    d.edge("q0", "q1", "a")
    d.edge("q1", "q2", "a")
    d.edge("q2", "q0", "a")
    d.edge("q0", "q0", "b", loop=-90)
    d.edge("q1", "q1", "b", loop=-45)
    d.edge("q2", "q2", "b", loop=90)
    return d.render()


def p_len3():
    d = Diagram({"q0": (0, 0), "q1": (180, 0), "q2": (90, 135)}, start="q0", finals={"q0"})
    d.edge("q0", "q1", "a, b")
    d.edge("q1", "q2", "a, b")
    d.edge("q2", "q0", "a, b")
    return d.render()


def p_evenevn():
    d = Diagram({"EE": (0, 0), "OE": (200, 0), "EO": (0, 150), "OO": (200, 150)}, start="EE", finals={"EE"}, R=22)
    d.edge("EE", "OE", "a", bend=0.18)
    d.edge("OE", "EE", "a", bend=0.18)
    d.edge("EO", "OO", "a", bend=0.18)
    d.edge("OO", "EO", "a", bend=0.18)
    d.edge("EE", "EO", "b", bend=0.18)
    d.edge("EO", "EE", "b", bend=0.18)
    d.edge("OE", "OO", "b", bend=0.18)
    d.edge("OO", "OE", "b", bend=0.18)
    return d.render(caption="State name = (parity of a's, parity of b's). E = even, O = odd.")


def p_div3():
    d = Diagram({"0": (0, 0), "1": (180, 0), "2": (360, 0)}, start="0", finals={"0"})
    d.edge("0", "0", "0", loop=-90)
    d.edge("0", "1", "1", bend=0.22)
    d.edge("1", "0", "1", bend=0.22)
    d.edge("1", "2", "0", bend=0.22)
    d.edge("2", "1", "0", bend=0.22)
    d.edge("2", "2", "1", loop=-90)
    return d.render(caption="State = remainder so far. Reading bit b in state r goes to (2r + b) mod 3.")


def p_counts():
    d1 = Diagram({"q0": (0, 0), "q1": (120, 0), "q2": (240, 0), "D": (360, 0)}, start="q0", finals={"q2"}, dead={"D"}, R=19)
    for q in ("q0", "q1", "q2"):
        d1.edge(q, q, "b", loop=-90)
    d1.edge("q0", "q1", "a"); d1.edge("q1", "q2", "a"); d1.edge("q2", "D", "a")
    d1.edge("D", "D", "a, b", loop=-90)
    d2 = Diagram({"q0": (0, 0), "q1": (120, 0), "q2": (240, 0)}, start="q0", finals={"q2"}, R=19)
    d2.edge("q0", "q0", "b", loop=-90); d2.edge("q1", "q1", "b", loop=-90)
    d2.edge("q0", "q1", "a"); d2.edge("q1", "q2", "a")
    d2.edge("q2", "q2", "a, b", loop=-90)
    d3 = Diagram({"q0": (0, 0), "q1": (120, 0), "q2": (240, 0), "D": (360, 0)}, start="q0", finals={"q0", "q1", "q2"},
                 dead={"D"}, R=19)
    for q in ("q0", "q1", "q2"):
        d3.edge(q, q, "b", loop=-90)
    d3.edge("q0", "q1", "a"); d3.edge("q1", "q2", "a"); d3.edge("q2", "D", "a")
    d3.edge("D", "D", "a, b", loop=-90)
    return (f'<div class="row">{d1.render(caption="<b>exactly</b> two a’s")}{d2.render(caption="<b>at least</b> two a’s")}</div>'
            f'<div class="row" style="max-width:56%;margin:0 auto">{d3.render(caption="<b>at most</b> two a’s")}</div>')


def p_same():
    d = Diagram({"q0": (0, 75), "q1": (160, 0), "q2": (320, 0), "q3": (160, 150), "q4": (320, 150)}, start="q0",
                finals={"q1", "q3"})
    d.edge("q0", "q1", "a")
    d.edge("q0", "q3", "b", side=-1)
    d.edge("q1", "q1", "a", loop=-90)
    d.edge("q1", "q2", "b", bend=0.2)
    d.edge("q2", "q1", "a", bend=0.2)
    d.edge("q2", "q2", "b", loop=-90)
    d.edge("q3", "q3", "b", loop=90)
    d.edge("q3", "q4", "a", bend=0.2)
    d.edge("q4", "q3", "b", bend=0.2)
    d.edge("q4", "q4", "a", loop=90)
    return d.render(caption="Top branch: started with a. Bottom branch: started with b. "
                            "Green = the last symbol matches the first.")


def p_second1():
    d = Diagram({"00": (0, 70), "01": (175, 0), "11": (350, 70), "10": (175, 140)}, start="00", finals={"10", "11"}, R=22)
    d.edge("00", "00", "0", loop=-90)
    d.edge("00", "01", "1")
    d.edge("01", "11", "1")
    d.edge("11", "11", "1", loop=0)
    d.edge("01", "10", "0", bend=0.18)
    d.edge("10", "01", "1", bend=0.18)
    d.edge("11", "10", "0")
    d.edge("10", "00", "0")
    return d.render(caption="State name = the last two symbols seen. Accept when the older one is 1.")


def p_trace(name, *ws):
    return "".join(trace(P[name], w if w != "eps" else "") for w in ws)


def p_table(name):
    d = P[name]
    dead = {q for q in d["states"] if q == "D"}
    return table(d, dead=dead)
