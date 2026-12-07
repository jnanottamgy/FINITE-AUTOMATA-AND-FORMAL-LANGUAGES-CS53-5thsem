"""Turing machines: simulation with HMU-style instantaneous descriptions."""
import html
import itertools

BLANK = "B"


class TM:
    def __init__(self, delta, start="q0", finals=("q4",), blank=BLANK):
        self.delta = dict(delta)  # (q, X) -> (p, Y, D)
        self.start, self.finals, self.B = start, set(finals), blank

    def run(self, w, max_steps=20000):
        tape = {i: c for i, c in enumerate(w)}
        q, h = self.start, 0
        ids = [self.idstr(tape, q, h)]
        steps = []
        for _ in range(max_steps):
            if q in self.finals:
                return True, ids, steps
            X = tape.get(h, self.B)
            if (q, X) not in self.delta:
                return False, ids, steps
            p, Y, D = self.delta[(q, X)]
            steps.append((q, X, p, Y, D))
            tape[h] = Y
            h += 1 if D == "R" else -1
            q = p
            ids.append(self.idstr(tape, q, h))
        raise RuntimeError("TM did not halt")

    def idstr(self, tape, q, h):
        cells = [i for i, c in tape.items() if c != self.B]
        lo = min(cells + [h]) if cells else h
        hi = max(cells + [h]) if cells else h
        left = [tape.get(i, self.B) for i in range(lo, h)]
        right = [tape.get(i, self.B) for i in range(h, hi + 1)]
        return (left, q, right)

    def accepts(self, w):
        return self.run(w)[0]


def qhtml(q):
    if len(q) > 1 and q[0].isalpha() and q[1:].isdigit():
        return f"q<sub>{q[1:]}</sub>" if q[0] == "q" else f"{q[0]}<sub>{q[1:]}</sub>"
    return html.escape(q)


def id_html(idt):
    left, q, right = idt
    l = "".join(html.escape(c) for c in left)
    r = "".join(html.escape(c) for c in right)
    return f"<span class='tl'>{l}</span><span class='tq'>{qhtml(q)}</span><span class='tr'>{r}</span>"


def check(tm, sigma, maxlen, pred, what=""):
    for k in range(maxlen + 1):
        for t in itertools.product(sigma, repeat=k):
            w = "".join(t)
            if tm.accepts(w) != bool(pred(w)):
                raise AssertionError(f"{what}: TM wrong on {w!r}")
    return True
