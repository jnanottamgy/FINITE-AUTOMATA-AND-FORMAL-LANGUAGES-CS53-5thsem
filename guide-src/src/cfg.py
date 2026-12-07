"""Context-free grammar toolkit used to compute and verify every Unit 3/4 example.

Grammars are written with space-separated symbols, e.g. "S -> a S b | ε".
A symbol is a variable if it starts with an upper-case letter (S, A, C0, D1, S').
"""
import html
import itertools

EPS = "ε"


class Grammar:
    def __init__(self, rules, start="S", order=None):
        # rules: {head: [tuple(body), ...]}, empty tuple = ε
        self.rules = {h: [tuple(b) for b in bs] for h, bs in rules.items()}
        self.start = start
        self.order = order or list(self.rules)

    @classmethod
    def parse(cls, text, start=None):
        rules, order = {}, []
        for line in text.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            head, rhs = [x.strip() for x in line.replace("→", "->").split("->", 1)]
            if head not in rules:
                rules[head] = []
                order.append(head)
            for alt in rhs.split("|"):
                toks = alt.split()
                body = tuple(t for t in toks if t != EPS)
                if body not in rules[head]:
                    rules[head].append(body)
        return cls(rules, start or order[0], order)

    # -- basic sets ---------------------------------------------------------
    @staticmethod
    def is_var(sym):
        return sym[:1].isupper()

    @property
    def variables(self):
        vs = set(self.rules)
        for bs in self.rules.values():
            for b in bs:
                vs |= {s for s in b if self.is_var(s)}
        return vs

    @property
    def terminals(self):
        ts = set()
        for bs in self.rules.values():
            for b in bs:
                ts |= {s for s in b if not self.is_var(s)}
        return ts

    def productions(self):
        for h in self.order:
            for b in self.rules.get(h, []):
                yield h, b

    # -- the classic algorithms --------------------------------------------
    def nullable(self, trace=False):
        N = set()
        rounds = []
        changed = True
        while changed:
            changed = False
            new = []
            for h, b in self.productions():
                if h not in N and all(s in N for s in b):
                    new.append(h)
            new = [x for x in dict.fromkeys(new) if x not in N]
            if new:
                N |= set(new)
                rounds.append(new)
                changed = True
        return (N, rounds) if trace else N

    def generating(self, trace=False):
        G = set(self.terminals)
        rounds = []
        changed = True
        while changed:
            changed = False
            new = [h for h, b in self.productions() if h not in G and all(s in G for s in b)]
            new = list(dict.fromkeys(new))
            if new:
                G |= set(new)
                rounds.append(new)
                changed = True
        return (G, rounds) if trace else G

    def reachable(self):
        R = {self.start}
        stack = [self.start]
        while stack:
            v = stack.pop()
            for b in self.rules.get(v, []):
                for s in b:
                    if s not in R:
                        R.add(s)
                        if self.is_var(s):
                            stack.append(s)
        return R

    def unit_pairs(self):
        V = [v for v in self.order if v in self.variables] + sorted(self.variables - set(self.order))
        pairs = {(v, v) for v in V}
        changed = True
        while changed:
            changed = False
            for (a, b) in list(pairs):
                for body in self.rules.get(b, []):
                    if len(body) == 1 and self.is_var(body[0]) and (a, body[0]) not in pairs:
                        pairs.add((a, body[0]))
                        changed = True
        return pairs

    def eliminate_eps(self):
        N = self.nullable()
        rules = {}
        for h in self.order:
            out = []
            for b in self.rules.get(h, []):
                idx = [i for i, s in enumerate(b) if s in N]
                variants = []
                for k in range(len(idx) + 1):
                    for drop in itertools.combinations(idx, k):
                        kept = tuple(i for i in range(len(b)) if i not in drop)
                        variants.append(kept)
                variants.sort(key=lambda kept: (-len(kept), kept))
                for kept in variants:
                    nb = tuple(b[i] for i in kept)
                    if nb and nb not in out:
                        out.append(nb)
            rules[h] = out
        return Grammar(rules, self.start, list(self.order))

    def eliminate_units(self):
        pairs = self.unit_pairs()
        rules = {}
        for a in self.order:
            out = []
            for b in [x for x in self.order if (a, x) in pairs]:
                for body in self.rules.get(b, []):
                    if len(body) == 1 and self.is_var(body[0]):
                        continue
                    if body not in out:
                        out.append(body)
            rules[a] = out
        return Grammar(rules, self.start, list(self.order))

    def remove_useless(self):
        G = self.generating()
        r1 = {}
        for h in self.order:
            if h not in G:
                continue
            r1[h] = [b for b in self.rules.get(h, []) if all(s in G for s in b)]
        g1 = Grammar(r1, self.start, [h for h in self.order if h in r1])
        R = g1.reachable()
        r2 = {h: bs for h, bs in g1.rules.items() if h in R}
        return Grammar(r2, self.start, [h for h in g1.order if h in r2])

    def is_cnf(self):
        for h, b in self.productions():
            if len(b) == 1 and not self.is_var(b[0]):
                continue
            if len(b) == 2 and all(self.is_var(s) for s in b):
                continue
            return False
        return True

    # -- membership (Earley, with the nullable fix) --------------------------
    def accepts(self, w):
        toks = list(w)
        n = len(toks)
        N = self.nullable()
        chart = [set() for _ in range(n + 1)]
        agenda = []

        def add(i, item):
            if item not in chart[i]:
                chart[i].add(item)
                if i == cur[0]:
                    agenda.append(item)

        cur = [0]
        for b in self.rules.get(self.start, []):
            add(0, (self.start, b, 0, 0))
        for i in range(n + 1):
            cur[0] = i
            agenda[:] = list(chart[i])
            while agenda:
                head, body, dot, org = agenda.pop()
                if dot < len(body):
                    sym = body[dot]
                    if self.is_var(sym):
                        for b in self.rules.get(sym, []):
                            add(i, (sym, b, 0, i))
                        if sym in N:
                            add(i, (head, body, dot + 1, org))
                    elif i < n and toks[i] == sym:
                        chart[i + 1].add((head, body, dot + 1, org))
                else:
                    for (h2, b2, d2, o2) in list(chart[org]):
                        if d2 < len(b2) and b2[d2] == head:
                            add(i, (h2, b2, d2 + 1, o2))
        return any(h == self.start and d == len(b) and o == 0 for (h, b, d, o) in chart[n])

    def language(self, sigma, maxlen):
        out = set()
        for k in range(maxlen + 1):
            for t in itertools.product(sigma, repeat=k):
                w = "".join(t)
                if self.accepts(w):
                    out.add(w)
        return out

    # -- HTML -------------------------------------------------------------------
    def html(self, highlight=(), cls="gram"):
        rows = []
        for h in self.order:
            bodies = self.rules.get(h, [])
            if not bodies and h not in self.rules:
                continue
            alts = " <span class='bar'>|</span> ".join(body_html(b) for b in bodies) if bodies else "<i>(none)</i>"
            hcls = " hl" if h in highlight else ""
            rows.append(f"<div class='pr{hcls}'><span class='hd'>{sym_html(h)}</span><span class='ar'>→</span>"
                        f"<span class='bd'>{alts}</span></div>")
        return f"<div class='{cls}'>" + "".join(rows) + "</div>"


def sym_html(s):
    if s == EPS:
        return "<span class='ep'>ε</span>"
    if Grammar.is_var(s):
        base = s[0]
        rest = s[1:]
        if rest.isdigit():
            return f"<span class='v'>{base}<sub>{rest}</sub></span>"
        return f"<span class='v'>{html.escape(s)}</span>"
    return f"<span class='t'>{html.escape(s)}</span>"


def body_html(b):
    if not b:
        return "<span class='ep'>ε</span>"
    return "".join(sym_html(s) for s in b)


def form_html(form):
    return body_html(form) if form else "<span class='ep'>ε</span>"


def check_same(g1, g2, sigma, maxlen, drop_eps=False, what=""):
    for k in range(maxlen + 1):
        for t in itertools.product(sigma, repeat=k):
            w = "".join(t)
            if drop_eps and w == "":
                continue
            a, b = g1.accepts(w), g2.accepts(w)
            if a != b:
                raise AssertionError(f"{what}: grammars differ on {w!r}: {a} vs {b}")
    return True


def check_pred(g, sigma, maxlen, pred, what=""):
    for k in range(maxlen + 1):
        for t in itertools.product(sigma, repeat=k):
            w = "".join(t)
            if g.accepts(w) != bool(pred(w)):
                raise AssertionError(f"{what}: grammar wrong on {w!r}: grammar={g.accepts(w)} pred={pred(w)}")
    return True


# -- derivations and parse trees ---------------------------------------------

def lmd(g, prods):
    """Apply productions (head, body-string) as a LEFTMOST derivation; verify each step.
    Returns list of sentential forms (tuples)."""
    form = (g.start,)
    forms = [form]
    for head, body in prods:
        body = tuple(t for t in body.split() if t != EPS)
        i = next(k for k, s in enumerate(form) if g.is_var(s))
        assert form[i] == head, f"leftmost variable is {form[i]}, not {head}"
        assert body in g.rules[head], f"{head} -> {body} is not a production"
        form = form[:i] + body + form[i + 1:]
        forms.append(form)
    assert all(not g.is_var(s) for s in form), "derivation did not finish"
    return forms


def rmd(g, prods):
    form = (g.start,)
    forms = [form]
    for head, body in prods:
        body = tuple(t for t in body.split() if t != EPS)
        i = max(k for k, s in enumerate(form) if g.is_var(s))
        assert form[i] == head, f"rightmost variable is {form[i]}, not {head}"
        assert body in g.rules[head]
        form = form[:i] + body + form[i + 1:]
        forms.append(form)
    assert all(not g.is_var(s) for s in form)
    return forms


def tree_from_lmd(g, prods):
    it = iter(prods)

    def expand(var):
        head, body = next(it)
        assert head == var
        toks = [t for t in body.split() if t != EPS]
        if not toks:
            return (var, [EPS])
        return (var, [expand(t) if g.is_var(t) else t for t in toks])
    t = expand(g.start)
    rest = list(it)
    assert not rest
    return t


def derivation_html(forms, arrow="⇒", lm=True, wrap=6):
    sub = "<sub>lm</sub>" if lm else "<sub>rm</sub>"
    parts = [form_html(forms[0])]
    for f in forms[1:]:
        parts.append(f"<span class='dar'>{arrow}{sub}</span>{form_html(f)}")
    return "<div class='deriv'>" + " ".join(parts) + "</div>"
