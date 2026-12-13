import Mathlib

/-!
# Five-point outer-order exclusion: definitions

Width-normalised triangle (minimum width 1), longest side on `y = 0`, left arm `x = kL * y`,
right arm `x = kL + kR - kR * y` (`kL = cot α`, `kR = cot β`).
Points of a competitor, parametrised by `z = (xF, d, yB, yD, s, h)`:
`F = (xF, 0)`, `T = (xF + d, 0)`, `B = (kL yB, yB)` (left-arm support), `D = (kL + kR - kR yD, yD)`
(right-arm crossing), `M = (kL h + s, h)` (opposite support).
-/

namespace LIF

inductive Lbl | F | B | M | D | T
  deriving DecidableEq, Repr

structure Vars (K : Type*) where
  xF : K
  d : K
  yB : K
  yD : K
  s : K
  h : K

/-- A temporal order of the five labels. -/
structure Ord5 where
  l0 : Lbl
  l1 : Lbl
  l2 : Lbl
  l3 : Lbl
  l4 : Lbl
  deriving DecidableEq, Repr

/-- Four certificate vectors, one per chord. -/
structure Q4 (K : Type*) where
  q0 : K × K
  q1 : K × K
  q2 : K × K
  q3 : K × K

section Generic
variable {K : Type*} [Field K]

def P (kL kR : K) (z : Vars K) : Lbl → K × K
  | .F => (z.xF, 0)
  | .T => (z.xF + z.d, 0)
  | .B => (kL * z.yB, z.yB)
  | .D => (kL + kR - kR * z.yD, z.yD)
  | .M => (kL * z.h + z.s, z.h)

/-- `q · (b - a)` -/
def term (q a b : K × K) : K := q.1 * (b.1 - a.1) + q.2 * (b.2 - a.2)

/-- The linear lower bound `∑ q_i · (P_{i+1} - P_i)`. -/
def dotsum (o : Ord5) (q : Q4 K) (kL kR : K) (z : Vars K) : K :=
  term q.q0 (P kL kR z o.l0) (P kL kR z o.l1) + term q.q1 (P kL kR z o.l1) (P kL kR z o.l2) +
  term q.q2 (P kL kR z o.l2) (P kL kR z o.l3) + term q.q3 (P kL kR z o.l3) (P kL kR z o.l4)

def z0 : Vars K := ⟨0, 0, 0, 0, 0, 0⟩
def exF : Vars K := ⟨1, 0, 0, 0, 0, 0⟩
def ed : Vars K := ⟨0, 1, 0, 0, 0, 0⟩
def eyB : Vars K := ⟨0, 0, 1, 0, 0, 0⟩
def eyD : Vars K := ⟨0, 0, 0, 1, 0, 0⟩
def es : Vars K := ⟨0, 0, 0, 0, 1, 0⟩
def eh : Vars K := ⟨0, 0, 0, 0, 0, 1⟩

end Generic

/-- Euclidean distance in `ℝ²`. -/
noncomputable def dist2 (a b : ℝ × ℝ) : ℝ := Real.sqrt ((b.1 - a.1) ^ 2 + (b.2 - a.2) ^ 2)

/-- Length of the four-chord chain through the five points in the order `o`. -/
noncomputable def chain (o : Ord5) (kL kR : ℝ) (z : Vars ℝ) : ℝ :=
  dist2 (P kL kR z o.l0) (P kL kR z o.l1) + dist2 (P kL kR z o.l1) (P kL kR z o.l2) +
  dist2 (P kL kR z o.l2) (P kL kR z o.l3) + dist2 (P kL kR z o.l3) (P kL kR z o.l4)

/-- The variable domain, with height cap `H`. -/
def Dom (H : ℝ) (z : Vars ℝ) : Prop :=
  0 ≤ z.xF ∧ 0 ≤ z.d ∧ 0 ≤ z.s ∧ 0 ≤ z.yB ∧ z.yB ≤ z.h ∧ 0 ≤ z.yD ∧ z.yD ≤ z.h ∧ z.h ≤ H

def unitQ (q : ℝ × ℝ) : Prop := q.1 ^ 2 + q.2 ^ 2 ≤ 1

end LIF
