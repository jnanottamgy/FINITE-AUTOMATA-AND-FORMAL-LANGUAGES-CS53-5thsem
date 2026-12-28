"""SEE Unit 5 answer book: every Turing machine is simulated against its language or function."""
import html
import re

import figs_see1  # noqa: F401
from fa import Diagram
from figs_u5 import (TM_AB, TM_ABC, id_list, ttable, u5_ab_diag, u5_ab_ids, u5_ab_table, u5_abc_diag, u5_abc_ids, u5_abc_table,  # noqa: F401
                     u5_tm_model, u5_v_2d, u5_v_multihead, u5_v_multitape, u5_v_multitrack, u5_v_ntm, u5_v_twoway)
from figs_u5 import u5_v_offline as _off
from tm import TM, check, id_html
from trees import arrow, box, svg_wrap, text


def P(t):
    d = {}
    for x in t.replace("\n", " ").split(";"):
        x = x.strip()
        if x:
            l, r = x.split("=")
            q, cs = l.strip().split(",", 1)
            w, m, p = r.strip().split(",")
            for c in cs.split("/"):
                d[(q, c)] = (p, c if w == "s" else w, m)
    return d


PALE = "q0,0=B,R,q1;q0,1=B,R,q2;q0,B=B,R,q6;q1,0/1=s,R,q1;q1,B=B,L,q3;q2,0/1=s,R,q2;q2,B=B,L,q4;q3,0=B,L,q5;q4,1=B,L,q5;q5,0/1=s,L,q5;q5,B=B,R,q0"
T = {
    "pale": (PALE, "q6", "01B", "01", 9, lambda w: len(w) % 2 == 0 and w == w[::-1]),
    "pal": (PALE + ";q3,B=B,R,q6;q4,B=B,R,q6", "q6", "01B", "01", 9, lambda w: w == w[::-1]),
    "eq": ("q0,a=X,R,q1;q0,b=X,R,q2;q0,X=X,R,q0;q0,B=B,R,q4;q1,a/X=s,R,q1;q1,b=X,L,q3;q2,b/X=s,R,q2;q2,a=X,L,q3;q3,a/b/X=s,L,q3;q3,B=B,R,q0", "q4",
           "abXB", "ab", 9, lambda w: w.count("a") == w.count("b")),
    "a2b": ("q0,a=X,R,q1;q0,Y=Y,R,q4;q1,a/Y=s,R,q1;q1,b=Y,R,q2;q2,b=Y,L,q3;q3,a/Y=s,L,q3;q3,X=X,R,q0;q4,Y=Y,R,q4;q4,B=B,R,q5", "q5", "abXYB", "ab", 10,
            lambda w: w and w == "a" * (len(w) // 3) + "b" * (2 * len(w) // 3) and len(w) % 3 == 0),
    "e101": ("q0,0=0,R,q0;q0,1=1,R,q1;q1,1=1,R,q1;q1,0=0,R,q2;q2,0=0,R,q0;q2,1=1,R,q3;q3,1=1,R,q1;q3,0=0,R,q2;q3,B=B,R,q4", "q4", "01B", "01", 9,
             lambda w: w.endswith("101")),
    "e011": ("q0,1=1,R,q0;q0,0=0,R,q1;q1,0=0,R,q1;q1,1=1,R,q2;q2,0=0,R,q1;q2,1=1,R,q3;q3,0=0,R,q1;q3,1=1,R,q0;q3,B=B,R,q4", "q4", "01B", "01", 9,
             lambda w: w.endswith("011")),
    "odd": ("q0,a/b/c=s,R,q1;q1,a/b/c=s,R,q0;q1,B=B,R,q2", "q2", "abcB", "abc", 7, lambda w: len(w) % 2 == 1),
    "nm": ("q0,0=X,R,q1;q0,Y=Y,R,q4;q1,0=0,R,q1;q1,1=Y,L,q3;q1,Y=Y,R,q2;q2,Y=Y,R,q2;q2,1=Y,L,q3;q2,B=B,R,q5;q3,0/Y=s,L,q3;q3,X=X,R,q0;"
           "q4,Y=Y,R,q4;q4,B=B,R,q5", "q5", "01XYB", "01", 10, lambda w: re.fullmatch("0+1+", w) and w.count("0") >= w.count("1")),
    "nmnm": ("q0,0=X,R,q1;q0,1=Z,R,q5;q1,0=0,R,q1;q1,1=1,R,q2;q2,1=1,R,q2;q2,Y=Y,R,q3;q2,0=Y,L,q4;q3,Y=Y,R,q3;q3,0=Y,L,q4;q4,0/1/Y=s,L,q4;q4,X=X,R,q0;"
             "q5,1=1,R,q5;q5,Y=Y,R,q6;q6,Y/Z=s,R,q6;q6,1=Z,L,q7;q7,Z=Z,L,q7;q7,Y=Y,L,q8;q8,Y/1=s,L,q8;q8,Z=Z,R,q9;q9,1=Z,R,q5;q9,Y=Y,R,q10;"
             "q10,Y/Z=s,R,q10;q10,B=B,R,q11", "q11", "01XYZB", "01", 12,
             lambda w: any(w == ("0" * n + "1" * m) * 2 for n in range(1, 6) for m in range(1, 6))),
    "a2n": ("q0,a=X,R,q1;q1,a=X,R,q2;q2,a=X,R,q3;q2,Y=Y,R,q6;q2,B=B,R,q7;q3,a/Y=s,R,q3;q3,b=Y,R,q4;q4,b=Y,L,q5;q5,a/Y=s,L,q5;q5,X=X,R,q2;"
            "q6,Y=Y,R,q6;q6,B=B,R,q7", "q7", "abXYB", "ab", 11, lambda w: any(w == "a" * (n + 2) + "b" * (2 * n) for n in range(6))),
}
TMS = {}
for k_, (d_, f_, sy_, sg_, n_, p_) in T.items():
    TMS[k_] = TM(P(d_), "q0", finals={f_})
    check(TMS[k_], sg_, n_, p_, k_)
MUL = TM(P("q0,0=B,R,q6;q6,0=0,R,q6;q6,1=1,R,q1;q1,0=X,R,q2;q1,1=1,L,q4;q2,0/1=s,R,q2;q2,B=0,L,q3;q3,0/1=s,L,q3;q3,X=X,R,q1;q4,X=0,L,q4;"
           "q4,1=1,R,q5;q5,0=0,L,q7;q7,1=1,L,q8;q8,0=0,L,q9;q8,B=B,R,q10;q9,0=0,L,q9;q9,B=B,R,q0;q10,1=B,R,q11;q11,0=B,R,q11;q11,1=B,R,q12"),
         "q0", finals={"q12"})
MON = TM(P("q0,0=B,R,q1;q0,1=B,R,q5;q1,0=0,R,q1;q1,1=1,R,q2;q2,1=1,R,q2;q2,0=1,L,q3;q2,B=B,L,q4;q3,0/1=s,L,q3;q3,B=B,R,q0;q4,1=B,L,q4;"
           "q4,0=0,L,q4;q4,B=0,R,q6;q5,0/1=B,R,q5;q5,B=B,R,q6"), "q0", finals={"q6"})


def _out(i):
    return "".join(i[0] + i[2]).replace("B", "")


for m_ in range(1, 6):
    for n_ in range(1, 6):
        a_, ids_, _ = MUL.run("0" * m_ + "1" + "0" * n_ + "1")
        assert a_ and _out(ids_[-1]) == "0" * (m_ * n_)
for m_ in range(7):
    for n_ in range(7):
        a_, ids_, _ = MON.run("0" * m_ + "1" + "0" * n_)
        assert a_ and _out(ids_[-1]) == "0" * max(m_ - n_, 0)
ALL = {**TMS, "mul": MUL, "mon": MON}
SY = {**{k: v[2] for k, v in T.items()}, "mul": "01XB", "mon": "01B"}


def tt(k):
    m = ALL[k]
    qs = sorted({q for q, _ in m.delta} | m.finals, key=lambda q: int(q[1:]))
    return ttable(m.delta, qs, list(SY[k]), m.finals)


def ids(k, w, cols="2"):
    return id_list(ALL[k], w, int(cols))


def key_ids(k, w, *states):
    """Only the moments when one of the given states is entered."""
    m = ALL[k]
    acc, I, steps = m.run(w)
    want, out, prev = set(states), [], None
    for i, d in enumerate(I):
        if d[1] in want and d[1] != prev:
            out.append(f"<li><span class='idn'>{i}</span>{'⊢* ' if i else ''}{id_html(d)}</li>")
        prev = d[1]
    assert acc
    return f"<ol class='idl c2'>{''.join(out)}</ol><p class='small'><span class='verdict ok'>HALT ✓</span> after {len(steps)} moves in total.</p>"


D = {
    "pale": ({"q0": (0, 0), "q1": (190, -85), "q3": (400, -85), "q2": (190, 85), "q4": (400, 85), "q5": (540, 0), "q6": (0, 150)}, 
             {("q5", "q0"): dict(lpos=.62), ("q0", "q6"): dict(side=-1), ("q2", "q2"): dict(loop=90), ("q0", "q2"): dict(side=-1), ("q4", "q5"): dict(side=-1),
              ("q2", "q4"): dict(side=-1), ("q5", "q5"): dict(loop=0)}),
    "eq": ({"q0": (0, 0), "q1": (230, -85), "q2": (230, 85), "q3": (450, 0), "q4": (0, 140)},
           {("q0", "q0"): dict(loop=-90), ("q0", "q4"): dict(side=-1), ("q2", "q2"): dict(loop=90), ("q0", "q2"): dict(side=-1), ("q2", "q3"): dict(side=-1), ("q3", "q3"): dict(loop=0), ("q3", "q0"): dict(lpos=.5)}),
    "a2b": ({"q0": (0, 0), "q1": (200, 0), "q2": (400, 0), "q3": (300, 140), "q4": (0, 140), "q5": (0, 260)},
            {("q3", "q0"): dict(lpos=.5), ("q0", "q4"): dict(side=-1), ("q4", "q4"): dict(loop=0), ("q4", "q5"): dict(side=-1), ("q3", "q3"): dict(loop=0), ("q2", "q3"): dict(side=1)}),
    "e101": ({"q0": (0, 0), "q1": (170, 0), "q2": (340, 0), "q3": (510, 0), "q4": (510, 120)},
             {("q2", "q3"): dict(bend=.2), ("q3", "q2"): dict(bend=.2), ("q2", "q0"): dict(bend=.25), ("q3", "q1"): dict(bend=-.42), ("q3", "q4"): dict(side=-1)}),
    "odd": ({"q0": (0, 0), "q1": (220, 0), "q2": (400, 0)}, {("q0", "q1"): dict(bend=.2), ("q1", "q0"): dict(bend=.2)}),
    "mon": ({"q0": (0, 0), "q1": (180, 0), "q2": (360, 0), "q3": (180, 130), "q4": (520, 0), "q5": (0, 260), "q6": (520, 260)},
            {("q3", "q0"): dict(side=1), ("q2", "q3"): dict(side=1), ("q3", "q3"): dict(loop=90), ("q0", "q5"): dict(side=-1), ("q5", "q5"): dict(loop=180), ("q4", "q6"): dict(side=1)}),
}


def tdg(k):
    m = ALL[k]
    pos, opts = D[k]
    d = Diagram(pos, start="q0", finals=m.finals, R=21)
    e = {}
    for (q, X), (p, Y, mv) in m.delta.items():
        e.setdefault((q, p), []).append(f"{X} / {Y}, {mv}")
    for (s, t), l in e.items():
        o = dict(opts.get((s, t), {}))
        if s == t:
            o.setdefault("loop", -90)
        d.edge(s, t, l, **o)
    return d.render(scale=.95)


def mul_copy():
    d = Diagram({"q1": (0, 0), "q2": (210, 0), "q3": (420, 0), "q4": (0, 125), "q5": (210, 125)}, start="q1", finals={"q5"}, R=21)
    d.edge("q1", "q2", ["0 / X, R"]).edge("q2", "q2", ["0 / 0, R", "1 / 1, R"], loop=-90).edge("q2", "q3", ["B / 0, L"])
    d.edge("q3", "q3", ["0 / 0, L", "1 / 1, L"], loop=-90).edge("q3", "q1", ["X / X, R"], bend=.3).edge("q1", "q4", ["1 / 1, L"], side=-1)
    d.edge("q4", "q4", ["X / 0, L"], loop=180).edge("q4", "q5", ["1 / 1, R"], side=-1)
    return d.render(scale=.95, caption="Subroutine Copy: q₁ is where it is called, and q₅ is where it returns.")


def mul_main():
    d = Diagram({"q0": (0, 0), "q6": (150, 0), "q1": (310, 0), "q5": (430, 0), "q7": (430, 120), "q8": (290, 120), "q9": (110, 120), "q10": (290, 230),
                 "q11": (430, 230), "q12": (570, 230)}, start="q0", finals={"q12"}, R=20)
    d.extra.append('<rect x="280" y="-36" width="180" height="72" rx="16" fill="#fff7ed" fill-opacity=".4" stroke="#ea580c" stroke-width="1.8" stroke-dasharray="6 4"/>')
    d.note(370, -48, "Copy", "#ea580c", 14, 800)
    d.edge("q0", "q6", ["0 / B, R"]).edge("q6", "q6", ["0 / 0, R"], loop=-90).edge("q6", "q1", ["1 / 1, R"]).edge("q5", "q7", ["0 / 0, L"])
    d.edge("q7", "q8", ["1 / 1, L"], side=-1).edge("q8", "q9", ["0 / 0, L"], side=-1).edge("q9", "q9", ["0 / 0, L"], loop=180).edge("q9", "q0", ["B / B, R"])
    d.edge("q8", "q10", ["B / B, R"], side=-1).edge("q10", "q11", ["1 / B, R"]).edge("q11", "q11", ["0 / B, R"], loop=-90).edge("q11", "q12", ["1 / B, R"])
    return d.render(scale=.95, caption="The main machine. It calls Copy once for each 0 of the first number.")


def bthp():
    b = [f'<rect x="120" y="8" width="430" height="124" rx="18" fill="#f8fafc" stroke="#475569" stroke-width="1.8" stroke-dasharray="6 4"/>',
         text(335, 24, "this would solve the halting problem", 12.5, "#475569", 800),
         box(150, 48, 150, 58, "Build M_w", "writes w, runs M", "#7c3aed", "#f5f3ff"), box(360, 48, 170, 58, "Blank-tape decider", "assumed to exist", "#dc2626", "#fef2f2"),
         text(48, 77, "(M, w)", 16, "#0f172a", 800), arrow(84, 77, 146, 77), arrow(302, 77, 356, 77), arrow(532, 66, 596, 46, "#16a34a"), arrow(532, 90, 596, 112, "#dc2626"),
         text(604, 42, "yes: halts", 13, "#16a34a", 800, "start"), text(604, 116, "no: loops", 13, "#dc2626", 800, "start")]
    return svg_wrap("".join(b), 690, 140)


def onetape():
    rows = [("contents 1", "abba"), ("head 1", " ▲  "), ("contents 2", "XY0B"), ("head 2", "  ▲ ")]
    b = []
    for r, (n, c) in enumerate(rows):
        b.append(text(112, 26 + r * 30, n, 12.5, "#475569", 800, "end"))
        for i, ch in enumerate(c):
            b.append(f'<rect x="{124+i*44}" y="{11+r*30}" width="44" height="30" fill="{"#fff7ed" if r % 2 else "#fff"}" stroke="#334155" stroke-width="1.3"/>')
            if ch != " ":
                b.append(text(146 + i * 44, 26 + r * 30, html.escape(ch), 15, "#ea580c" if ch == "▲" else "#0f172a", 800, family="JetBrains Mono"))
    b.append(text(318, 56, "2 tapes become", 13, "#0f766e", 800, "start"))
    b.append(text(318, 74, "4 tracks on one tape", 13, "#0f766e", 800, "start"))
    return svg_wrap("".join(b), 480, 140)


def u5_v_offline():
    return _off().replace('viewBox="0 0 490 175"', 'viewBox="-90 0 580 175"')


def abc_ids3():
    return id_list(TM_ABC, "aabbcc", 3)
