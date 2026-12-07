"""Pushdown automata: simulation, accepting-run search (for ID traces) and CFG -> PDA."""
import html
import itertools
from collections import deque

EPS = "ε"


class PDA:
    def __init__(self, delta, start, z0="Z0", finals=(), accept="final", states=None):
        """delta: {(q, a_or_EPS, X): [(p, push_tuple), ...]}; push tuple top-first."""
        self.delta = {k: [(p, tuple(g)) for p, g in v] for k, v in delta.items()}
        self.start, self.z0, self.finals, self.mode = start, z0, set(finals), accept
        self.states = states or sorted({k[0] for k in delta} | {p for v in delta.values() for p, _ in v} | set(finals),
                                       key=lambda q: (len(q), q))

    def moves(self, q, rest, stack):
        if not stack:
            return
        X = stack[0]
        if rest:
            for p, g in self.delta.get((q, rest[0], X), []):
                yield (p, rest[1:], g + stack[1:]), (q, rest[0], X, p, g)
        for p, g in self.delta.get((q, EPS, X), []):
            yield (p, rest, g + stack[1:]), (q, EPS, X, p, g)

    def accepting(self, cfg):
        q, rest, stack = cfg
        if rest:
            return False
        return (q in self.finals) if self.mode == "final" else (len(stack) == 0)

    def run(self, w, extra=4):
        start = (self.start, w, (self.z0,))
        parent = {start: None}
        dq = deque([start])
        limit = len(w) + extra
        while dq:
            c = dq.popleft()
            if self.accepting(c):
                path = []
                while c is not None:
                    path.append(c)
                    c = parent[c][0] if parent[c] else None
                path.reverse()
                # rebuild rules
                rules = [None]
                for a, b in zip(path, path[1:]):
                    rules.append(parent[b][1])
                return list(zip(path, rules))
            for nxt, rule in self.moves(*c):
                if len(nxt[2]) > limit:
                    continue
                if nxt not in parent:
                    parent[nxt] = (c, rule)
                    dq.append(nxt)
        return None

    def accepts(self, w):
        return self.run(w) is not None


def stack_html(stack):
    if not stack:
        return "<span class='ep'>ε</span>"
    return "".join(sym(s) for s in stack)


def sym(s):
    if s == "Z0":
        return "Z<sub>0</sub>"
    if len(s) > 1 and s[0].isalpha() and s[1:].isdigit():
        return f"{s[0]}<sub>{s[1:]}</sub>"
    return html.escape(s)


def state_html(q):
    if len(q) > 1 and q[0].isalpha() and q[1:].isdigit():
        return f"{q[0]}<sub>{q[1:]}</sub>"
    if q == "qf":
        return "q<sub>f</sub>"
    return html.escape(q)


def id_html(cfg):
    q, rest, stack = cfg
    inp = html.escape(rest) if rest else "<span class='ep'>ε</span>"
    return f"({state_html(q)}, {inp}, {stack_html(stack)})"


def rule_html(rule):
    if rule is None:
        return "<span class='muted'>start</span>"
    q, a, X, p, g = rule
    a_h = "<span class='ep'>ε</span>" if a == EPS else html.escape(a)
    return f"δ({state_html(q)}, {a_h}, {sym(X)}) ∋ ({state_html(p)}, {stack_html(g)})"


def trace_table(pda, w, title=None):
    run = pda.run(w)
    assert run is not None, f"{w} not accepted"
    rows = []
    for i, (c, r) in enumerate(run):
        rows.append(f"<tr><td class='n'>{i}</td><td class='id'>{'⊢ ' if i else ''}{id_html(c)}</td><td class='rl'>{rule_html(r)}</td></tr>")
    verdict = ("in a final state with all input read" if pda.mode == "final"
               else "with the stack empty and all input read")
    return (f"<table class='idt'><thead><tr><th>#</th><th class='l'>ID (state, remaining input, stack)</th>"
            f"<th class='l'>Move used</th></tr></thead><tbody>{''.join(rows)}</tbody></table>"
            f"<p class='small'><span class='verdict ok'>ACCEPT ✓</span> the PDA ends {verdict}.</p>")


def delta_list_html(pda, order=None):
    items = []
    keys = order or list(pda.delta)
    for k in keys:
        q, a, X = k
        rhs = ", ".join(f"({state_html(p)}, {stack_html(g)})" for p, g in pda.delta[k])
        a_h = "<span class='ep'>ε</span>" if a == EPS else html.escape(a)
        brace = rhs if len(pda.delta[k]) == 1 else "{" + rhs + "}"
        items.append(f"<li>δ({state_html(q)}, {a_h}, {sym(X)}) = {brace}</li>")
    return "<ol class='dl'>" + "".join(items) + "</ol>"


def from_cfg(g):
    """HMU Theorem 6.13: one state q, accept by empty stack, start stack symbol = S."""
    delta = {}
    for h, b in g.productions():
        delta.setdefault(("q", EPS, h), []).append(("q", tuple(b)))
    for a in sorted(g.terminals):
        delta[("q", a, a)] = [("q", ())]
    return PDA(delta, "q", z0=g.start, accept="empty", states=["q"])


def check(pda, sigma, maxlen, pred, what=""):
    for k in range(maxlen + 1):
        for t in itertools.product(sigma, repeat=k):
            w = "".join(t)
            if pda.accepts(w) != bool(pred(w)):
                raise AssertionError(f"{what}: PDA wrong on {w!r}: pda={pda.accepts(w)} pred={pred(w)}")
    return True
