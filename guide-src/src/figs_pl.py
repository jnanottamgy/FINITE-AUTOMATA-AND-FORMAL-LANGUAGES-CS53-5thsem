"""Chapter 15: pumping lemma. For every one of the 10 problems we check, for small n, that the chosen
string w is in L, |w| >= n, and that for EVERY split w = xyz with |xy| <= n, |y| >= 1 the chosen pump
gives a string outside L. (A sanity check of the written proofs, not a replacement for them.)"""
import math

from fa import Diagram

FACT = {math.factorial(m) for m in range(1, 9)}


def is_prime(k):
    return k >= 2 and all(k % d for d in range(2, int(k ** 0.5) + 1))


def next_prime_at_least(k):
    while not is_prime(k):
        k += 1
    return k


def is_square(k):
    r = int(math.isqrt(k))
    return r * r == k


def is_pow2(k):
    return k >= 1 and (k & (k - 1)) == 0


PROBLEMS = {
    1: dict(L=lambda s: (lambda i: i >= 1 and s == "a" * i + "b" * i)(s.count("a")),
            w=lambda n: "a" * n + "b" * n, k=lambda n, x, y, z: 0, ns=range(1, 9)),
    2: dict(L=lambda s: (lambda i, j: s == "a" * i + "b" * j and i < j)(s.count("a"), s.count("b")),
            w=lambda n: "a" * n + "b" * (n + 1), k=lambda n, x, y, z: 2, ns=range(1, 9)),
    3: dict(L=lambda s: set(s) <= {"a"} and len(s) in FACT,
            w=lambda n: "a" * math.factorial(n), k=lambda n, x, y, z: 2, ns=range(2, 7)),
    4: dict(L=lambda s: set(s) <= {"a"} and is_prime(len(s)),
            w=lambda n: "a" * next_prime_at_least(n + 2),
            k=lambda n, x, y, z: len(x + y + z) - len(y), ns=range(1, 9)),
    5: dict(L=lambda s: s.count("a") < s.count("b"),
            w=lambda n: "a" * n + "b" * (n + 1), k=lambda n, x, y, z: 2, ns=range(1, 9)),
    6: dict(L=lambda s: s.count("a") == s.count("b"),
            w=lambda n: "a" * n + "b" * n, k=lambda n, x, y, z: 0, ns=range(1, 9)),
    7: dict(L=lambda s: len(s) % 2 == 0 and s[:len(s) // 2] == s[len(s) // 2:],
            w=lambda n: "a" * n + "b" + "a" * n + "b", k=lambda n, x, y, z: 2, ns=range(1, 9)),
    8: dict(L=lambda s: set(s) <= {"a"} and is_square(len(s)),
            w=lambda n: "a" * (n * n), k=lambda n, x, y, z: 2, ns=range(1, 9)),
    9: dict(L=lambda s: len(s) % 2 == 0 and s == s[::-1],
            w=lambda n: "a" * n + "bb" + "a" * n, k=lambda n, x, y, z: 0, ns=range(1, 9)),
    10: dict(L=lambda s: set(s) <= {"0"} and is_pow2(len(s)),
             w=lambda n: "0" * (2 ** n), k=lambda n, x, y, z: 2, ns=range(1, 9)),
}

for pid, P_ in PROBLEMS.items():
    for n in P_["ns"]:
        w = P_["w"](n)
        assert P_["L"](w), (pid, n, "w not in L")
        assert len(w) >= n, (pid, n, "w too short")
        for j in range(1, n + 1):          # j = |xy|
            for i in range(0, j):          # i = |x|, so |y| = j - i >= 1
                x, y, z = w[:i], w[i:j], w[j:]
                k = P_["k"](n, x, y, z)
                pumped = x + y * k + z
                assert not P_["L"](pumped), (pid, n, i, j, k, "pumped string still in L")


def pl_loop():
    d = Diagram({"q0": (0, 0), "p": (190, 0), "f": (380, 0)}, start="q0", finals={"f"}, R=22,
                labels={"q0": "q0", "p": "p", "f": "f"})
    d.edge("q0", "p", "x")
    d.edge("p", "p", "y", loop=-90, size=48)
    d.edge("p", "f", "z")
    d.note(190, 66, "the loop can be taken 0, 1, 2, … times", "#e11d48", 11.5, 800)
    return d.render(caption="Reading w = xyz: x leads to state p, y goes round a loop back to p, z leads to a final state. "
                            "Going round the loop k times gives xy<sup>k</sup>z, which is still accepted.")


def pl_pigeon():
    syms = ["a₁", "a₂", "a₃", "a₄", "a₅", "a₆"]
    states = ["p₀", "p₁", "p₂", "p₃", "p₄", "p₅", "p₆"]
    rep = {2: True, 5: True}
    cells = []
    for i, st in enumerate(states):
        cls = "s f" if i in rep else "s"
        cells.append(f'<span class="{cls}">{st}</span>')
        if i < len(syms):
            cells.append(f'<span class="a">{syms[i]}</span>')
    return ('<div class="trace" style="justify-content:center;font-size:10pt">' + "".join(cells) + "</div>"
            '<p class="center small muted">A DFA with n = 6 states reads 6 symbols and visits 7 states p₀…p₆, so two must be '
            'equal (pigeonhole). Here p₂ = p₅: y = a₃a₄a₅ is a loop.</p>')
