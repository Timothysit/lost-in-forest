import LeanCert.NCData.T0
import LeanCert.NCData.T1
import LeanCert.NCData.T2
import LeanCert.NCData.T3
import LeanCert.NCData.T4
import LeanCert.NCData.T5
import LeanCert.NCData.T6
import LeanCert.NCData.T7
import LeanCert.NCData.T8
import LeanCert.NCData.T9
import LeanCert.NCData.T10
import LeanCert.NCData.T11
import LeanCert.NCData.T12
import LeanCert.NCData.T13
import LeanCert.NCData.T14
import LeanCert.NCData.T15
import LeanCert.NCData.T16
import LeanCert.NCData.T17
import LeanCert.NCData.T18

namespace LIF.NC

/-- The 19 trapezoids of Theorem T with their certificates. -/
def ncTraps : List TrapCert := [trap0, trap1, trap2, trap3, trap4, trap5, trap6, trap7, trap8, trap9, trap10, trap11, trap12, trap13, trap14, trap15, trap16, trap17, trap18]

/-- Their parameters `(b, l, x1)`. -/
def ncParams : List (ℚ × ℚ × ℚ) := [((5/2 : ℚ), (4/5 : ℚ), (17/20 : ℚ)), ((3/1 : ℚ), (3/10 : ℚ), (27/20 : ℚ)), ((3/1 : ℚ), (4/5 : ℚ), (9167/10000 : ℚ)), ((3/1 : ℚ), (4/5 : ℚ), (11/10 : ℚ)), ((3/1 : ℚ), (4/5 : ℚ), (12833/10000 : ℚ)), ((3/1 : ℚ), (3/2 : ℚ), (3/4 : ℚ)), ((7/2 : ℚ), (3/10 : ℚ), (13333/10000 : ℚ)), ((7/2 : ℚ), (3/10 : ℚ), (8/5 : ℚ)), ((7/2 : ℚ), (3/10 : ℚ), (18667/10000 : ℚ)), ((7/2 : ℚ), (4/5 : ℚ), (9/10 : ℚ)), ((7/2 : ℚ), (4/5 : ℚ), (9/8 : ℚ)), ((7/2 : ℚ), (4/5 : ℚ), (27/20 : ℚ)), ((7/2 : ℚ), (4/5 : ℚ), (63/40 : ℚ)), ((7/2 : ℚ), (4/5 : ℚ), (9/5 : ℚ)), ((7/2 : ℚ), (3/2 : ℚ), (8333/10000 : ℚ)), ((7/2 : ℚ), (3/2 : ℚ), (1/1 : ℚ)), ((7/2 : ℚ), (3/2 : ℚ), (11667/10000 : ℚ)), ((39/10 : ℚ), (4/5 : ℚ), (31/40 : ℚ)), ((39/10 : ℚ), (4/5 : ℚ), (93/40 : ℚ))]

end LIF.NC
