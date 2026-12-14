"""Writes LeanCert/IdentitiesP.lean (Theorem P identities); linear_combination coefficients from polyred.py."""
from polyred import *

ren = lambda t: (t.replace("sa", "sin α").replace("ca", "cos α").replace("sb", "sin β").replace("cb", "cos β"))
k0 = ca * (2 * cb + a * sb) - 1
ss, cs = sa * cb + ca * sb, ca * cb - sa * sb
sd, cd = sa * cb - ca * sb, ca * cb + sa * sb
S2a, C2a, S2b, C2b = 2 * sa * ca, 2 * ca**2 - 1, 2 * sb * cb, 2 * cb**2 - 1
A = 1 - cs * cd + ss * sd
B = 1 - cs * cd - ss * sd
C0 = -(a - 2 * ss) * cd - 2 * ss + a * cs
Poly = S2b * A * (k0 - C2a) + S2a * B * (k0 + a * sd - C2b) + S2a * S2b * C0
e1, e2, R = reduce_pyth(Poly); assert not R.d
LEN_E1, LEN_E2 = ren(e1.lean()), ren(e2.lean())
LEN_A, LEN_B = ren(((2 * sb * cb) * A).lean()), ren(((2 * sa * ca) * B).lean())

src = open("IdentitiesP.template.lean").read()
src = src.replace("@LEN_E1@", LEN_E1).replace("@LEN_E2@", LEN_E2).replace("@LEN_A@", LEN_A).replace("@LEN_B@", LEN_B)
open("../LeanCert/IdentitiesP.lean", "w").write(src)
print("wrote ../LeanCert/IdentitiesP.lean")
