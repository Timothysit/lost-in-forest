"""Tiny exact multivariate polynomial arithmetic, used to find linear_combination coefficients for the Lean
identities of Theorem P (IdentitiesP.lean). Polynomials: dict {exponent tuple: Fraction}.
reduce_pyth(E) writes E = e1*(sa^2+ca^2-1) + e2*(sb^2+cb^2-1) + R with R free of sa^2, sb^2 and returns (e1, e2, R)."""
from fractions import Fraction as Fr
VARS = ["sa", "ca", "sb", "cb", "a", "k"]
N = len(VARS)


class P:
    def __init__(self, d=None):
        self.d = {m: c for m, c in (d or {}).items() if c != 0}
    @staticmethod
    def var(name):
        e = [0] * N; e[VARS.index(name)] = 1; return P({tuple(e): Fr(1)})
    @staticmethod
    def const(c):
        return P({(0,) * N: Fr(c)})
    def __add__(self, o):
        o = o if isinstance(o, P) else P.const(o); d = dict(self.d)
        for m, c in o.d.items(): d[m] = d.get(m, 0) + c
        return P(d)
    __radd__ = __add__
    def __neg__(self): return P({m: -c for m, c in self.d.items()})
    def __sub__(self, o): return self + (-(o if isinstance(o, P) else P.const(o)))
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, o):
        o = o if isinstance(o, P) else P.const(o); d = {}
        for m1, c1 in self.d.items():
            for m2, c2 in o.d.items():
                m = tuple(x + y for x, y in zip(m1, m2)); d[m] = d.get(m, 0) + c1 * c2
        return P(d)
    __rmul__ = __mul__
    def __pow__(self, n):
        r = P.const(1)
        for _ in range(n): r = r * self
        return r
    def lean(self):
        if not self.d: return "0"
        terms = []
        for m, c in sorted(self.d.items()):
            mono = " * ".join(f"{v}" if e == 1 else f"{v} ^ {e}" for v, e in zip(VARS, m) if e)
            cs = f"({c.numerator}/{c.denominator})" if c.denominator != 1 else f"({c.numerator})"
            terms.append(cs + (" * " + mono if mono else ""))
        return " + ".join(terms)


def reduce_pyth(E):
    e = [P(), P()]
    R = P(E.d)
    for idx, (s, c) in enumerate([(0, 1), (2, 3)]):
        while True:
            hit = [(m, co) for m, co in R.d.items() if m[s] >= 2]
            if not hit: break
            for m, co in hit:
                mp = list(m); mp[s] -= 2; mp = tuple(mp)
                q = P({mp: co})
                e[idx] = e[idx] + q
                cvar = [0] * N; cvar[c] = 2
                # sa^2 m' = m'(sa^2+ca^2-1) - m' ca^2 + m'
                R = R - P({m: co}) - q * P({tuple(cvar): Fr(1)}) + q
    return e[0], e[1], R


sa, ca, sb, cb, a, k = (P.var(v) for v in VARS)
