import LeanCert.Basic

/-!
# Non-convex exclusion for the trapezoids of Theorem T (Lemma NC): definitions, checker, soundness

Configuration (proof notes §13, Lemma NC): `F = (0,0)`, `T = (xT, 0)`, `M = (xM, h)` and the leg-support points
`L, R` (gap on the base line) and `L', R'` (gap on the top line), with variables
`v = (xM, xT, xL, yL, xR, yR, xLp, yLp, xRp, yRp, h) : Fin 11 → ℝ`.
Constraints (`cons`): `0 ≤ y ≤ h` for the four support points, `0 ≤ xT`, `h ≤ Hq`, and
G1: `(xR - xL) + x1 yL + xr yR ≥ b`, G2: `(b - l) h + (xR' - xL') - x1 yR' - xr yL' ≥ b`, with `xr = b - x1 - l`.
A certificate for a visiting order `o` is `λ ∈ [0,1]`, chain vectors `w_k` with `|w_k| ≤ λ`, and multipliers
`y ≥ 0` with the exact identity of linear forms `∑ w_k·(P_{o(k+1)} - P_{o(k)}) + (1-λ) r h = ∑ y_j a_j` and
`∑ y_j β_j > Zq`. Then `Zq < λ·chain + (1-λ) r h ≤ max(chain, (1+√2) h)`.
-/

set_option linter.unusedSimpArgs false

namespace LIF.NC

open Real

inductive L7 | F | M | T | L | R | Lp | Rp
  deriving DecidableEq, Repr

def ixX : L7 → Option (Fin 11)
  | .F => none | .M => some 0 | .T => some 1 | .L => some 2 | .R => some 4 | .Lp => some 6 | .Rp => some 8

def ixY : L7 → Option (Fin 11)
  | .F => none | .M => some 10 | .T => none | .L => some 3 | .R => some 5 | .Lp => some 7 | .Rp => some 9

def get (v : Fin 11 → ℝ) : Option (Fin 11) → ℝ
  | none => 0
  | some i => v i

def pt (v : Fin 11 → ℝ) (p : L7) : ℝ × ℝ := (get v (ixX p), get v (ixY p))

/-- Indicator form of a coordinate. -/
def ind (o : Option (Fin 11)) (i : Fin 11) : ℚ := if o = some i then 1 else 0

def ev (a : Fin 11 → ℚ) (v : Fin 11 → ℝ) : ℝ := ∑ i, (a i : ℝ) * v i

theorem ev_ind (o : Option (Fin 11)) (v : Fin 11 → ℝ) : ev (ind o) v = get v o := by
  cases o with
  | none => simp [ev, ind, get]
  | some j => simp only [ev, ind, get, Option.some.injEq]; simp only [apply_ite (fun q : ℚ => (q : ℝ)), Rat.cast_one, Rat.cast_zero, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.sum_ite_eq', Finset.mem_univ, ite_true]

theorem ev_add (a b : Fin 11 → ℚ) (v : Fin 11 → ℝ) : ev (a + b) v = ev a v + ev b v := by
  simp [ev, add_mul, Finset.sum_add_distrib]

theorem ev_smul (c : ℚ) (a : Fin 11 → ℚ) (v : Fin 11 → ℝ) : ev (c • a) v = c * ev a v := by
  simp [ev, Finset.mul_sum, mul_assoc]

theorem ev_sub (a b : Fin 11 → ℚ) (v : Fin 11 → ℝ) : ev (a - b) v = ev a v - ev b v := by
  simp [ev, sub_mul, Finset.sum_sub_distrib]

theorem ev_zero (v : Fin 11 → ℝ) : ev 0 v = 0 := by simp [ev]

theorem ev_neg (a : Fin 11 → ℚ) (v : Fin 11 → ℝ) : ev (-a) v = -ev a v := by
  simp [ev, Finset.sum_neg_distrib]

theorem ev_sum (l : List (Fin 11 → ℚ)) (v : Fin 11 → ℝ) : ev l.sum v = (l.map (ev · v)).sum := by
  induction l with
  | nil => simp [ev_zero]
  | cons a l ih => simp [ev_add, ih]

/-- The form of `w · (P_q - P_p)`. -/
def segForm (w : ℚ × ℚ) (p q : L7) : Fin 11 → ℚ :=
  w.1 • (ind (ixX q) - ind (ixX p)) + w.2 • (ind (ixY q) - ind (ixY p))

theorem ev_segForm (w : ℚ × ℚ) (p q : L7) (v : Fin 11 → ℝ) :
    ev (segForm w p q) v = w.1 * ((pt v q).1 - (pt v p).1) + w.2 * ((pt v q).2 - (pt v p).2) := by
  simp [segForm, ev_add, ev_smul, ev_sub, ev_ind, pt]

/-- Consecutive pairs of an order. -/
def segs : List L7 → List (L7 × L7)
  | a :: b :: t => (a, b) :: segs (b :: t)
  | _ => []

noncomputable def chain7 (o : List L7) (v : Fin 11 → ℝ) : ℝ :=
  ((segs o).map fun s => dist2 (pt v s.1) (pt v s.2)).sum

def chainForm (o : List L7) (w : List (ℚ × ℚ)) : Fin 11 → ℚ :=
  ((segs o).zipWith (fun s wk => segForm wk s.1 s.2) w).sum

/-- Per-chord Cauchy–Schwarz with `|w| ≤ λ`. -/
theorem seg_le (w : ℚ × ℚ) (lam : ℚ) (hl : 0 ≤ lam) (hw : w.1 ^ 2 + w.2 ^ 2 ≤ lam ^ 2) (a b : ℝ × ℝ) :
    (w.1 : ℝ) * (b.1 - a.1) + w.2 * (b.2 - a.2) ≤ lam * dist2 a b := by
  have hw' : ((w.1 : ℝ)) ^ 2 + (w.2 : ℝ) ^ 2 ≤ (lam : ℝ) ^ 2 := by exact_mod_cast hw
  have hl' : (0 : ℝ) ≤ lam := by exact_mod_cast hl
  set d := dist2 a b
  have hd : d ^ 2 = (b.1 - a.1) ^ 2 + (b.2 - a.2) ^ 2 := by
    simp only [d, dist2]; rw [sq_sqrt (by positivity)]
  have hd0 : 0 ≤ d := sqrt_nonneg _
  have key : ((w.1 : ℝ) * (b.1 - a.1) + w.2 * (b.2 - a.2)) ^ 2 ≤ (lam * d) ^ 2 := by
    rw [mul_pow, hd]
    nlinarith [sq_nonneg ((w.1 : ℝ) * (b.2 - a.2) - w.2 * (b.1 - a.1)),
      mul_nonneg (sub_nonneg.2 hw') (add_nonneg (sq_nonneg (b.1 - a.1)) (sq_nonneg (b.2 - a.2)))]
  exact (abs_le_of_sq_le_sq' key (by positivity)).2

theorem chainForm_le (o : List L7) (w : List (ℚ × ℚ)) (lam : ℚ) (hl : 0 ≤ lam)
    (hw : ∀ x ∈ w, x.1 ^ 2 + x.2 ^ 2 ≤ lam ^ 2) (hlen : w.length = (segs o).length)
    (v : Fin 11 → ℝ) : ev (chainForm o w) v ≤ lam * chain7 o v := by
  unfold chainForm chain7
  rw [ev_sum]
  generalize segs o = S at hlen
  induction S generalizing w with
  | nil => simp at hlen; subst hlen; simp
  | cons s S ih =>
    cases w with
    | nil => simp at hlen
    | cons x w =>
      simp only [List.zipWith_cons_cons, List.map_cons, List.sum_cons, mul_add]
      have h1 := seg_le x lam hl (hw x (by simp)) (pt v s.1) (pt v s.2)
      rw [ev_segForm]
      have h2 := ih w (fun y hy => hw y (by simp [hy])) (by simpa using hlen)
      linarith

/-! ### Checker -/

/-- A data literal: an integer over the common denominator `10^10`. -/
def d (n : Int) : ℚ := mkRat n 10000000000

structure Cert where
  order : List L7
  lam : ℚ
  y : List ℚ
  w : List (ℚ × ℚ)

/-- `∑ y_j a_j` -/
def combo (cs : List ((Fin 11 → ℚ) × ℚ)) (y : List ℚ) : Fin 11 → ℚ :=
  (cs.zipWith (fun c yj => yj • c.1) y).sum

def rhs (cs : List ((Fin 11 → ℚ) × ℚ)) (y : List ℚ) : ℚ :=
  (cs.zipWith (fun c yj => yj * c.2) y).sum

def eh : Fin 11 → ℚ := fun i => if i = 10 then 1 else 0

def certOK (cs : List ((Fin 11 → ℚ) × ℚ)) (r Zq : ℚ) (c : Cert) : Bool :=
  decide (0 ≤ c.lam) && decide (c.lam ≤ 1) && c.y.all (fun x => decide (0 ≤ x)) &&
  c.w.all (fun x => decide (x.1 ^ 2 + x.2 ^ 2 ≤ c.lam ^ 2)) &&
  decide (c.w.length = (segs c.order).length) && decide (c.y.length = cs.length) &&
  decide (∀ i, chainForm c.order c.w i + ((1 - c.lam) * r) * eh i = combo cs c.y i) &&
  decide (Zq < rhs cs c.y)

theorem ev_combo_ge (cs : List ((Fin 11 → ℚ) × ℚ)) (y : List ℚ) (hy : ∀ x ∈ y, 0 ≤ x)
    (v : Fin 11 → ℝ) (hv : ∀ c ∈ cs, (c.2 : ℝ) ≤ ev c.1 v) :
    (rhs cs y : ℝ) ≤ ev (combo cs y) v := by
  unfold rhs combo
  rw [ev_sum]
  induction cs generalizing y with
  | nil => simp
  | cons c cs ih =>
    cases y with
    | nil => simp
    | cons x y =>
      simp only [List.zipWith_cons_cons, List.sum_cons, List.map_cons, Rat.cast_add, Rat.cast_mul]
      have hx : (0 : ℝ) ≤ x := by exact_mod_cast hy x (by simp)
      have h1 : (x : ℝ) * c.2 ≤ ev (x • c.1) v := by
        rw [ev_smul]; exact mul_le_mul_of_nonneg_left (hv c (by simp)) hx
      have h2 := ih y (fun z hz => hy z (by simp [hz])) (fun d hd => hv d (by simp [hd]))
      push_cast at h2 ⊢
      linarith

theorem ev_eh (v : Fin 11 → ℝ) : ev eh v = v 10 := by
  simp only [ev, eh]; simp only [apply_ite (fun q : ℚ => (q : ℝ)), Rat.cast_one, Rat.cast_zero, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.sum_ite_eq', Finset.mem_univ, ite_true]

/-- Soundness of one certificate. -/
theorem cert_sound (cs : List ((Fin 11 → ℚ) × ℚ)) (r Zq : ℚ) (c : Cert) (hc : certOK cs r Zq c = true)
    (hr : (r : ℝ) ≤ 1 + √2) (v : Fin 11 → ℝ) (hv : ∀ x ∈ cs, (x.2 : ℝ) ≤ ev x.1 v) (hh : 0 ≤ v 10) :
    (Zq : ℝ) < max (chain7 c.order v) ((1 + √2) * v 10) := by
  simp only [certOK, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at hc
  obtain ⟨⟨⟨⟨⟨⟨⟨hl0, hl1⟩, hy⟩, hw⟩, hlen⟩, -⟩, hid⟩, hZ⟩ := hc
  have hform : chainForm c.order c.w + ((1 - c.lam) * r) • eh = combo cs c.y := by
    funext i; simpa [smul_eq_mul] using hid i
  have e1 := chainForm_le c.order c.w c.lam hl0 hw hlen v
  have e2 := ev_combo_ge cs c.y hy v hv
  have e3 : ev (combo cs c.y) v = ev (chainForm c.order c.w) v + ((1 - c.lam) * r : ℚ) * v 10 := by
    rw [← hform, ev_add, ev_smul, ev_eh]
  have hl0' : (0 : ℝ) ≤ c.lam := by exact_mod_cast hl0
  have hl1' : (c.lam : ℝ) ≤ 1 := by exact_mod_cast hl1
  have hZ' : (Zq : ℝ) < rhs cs c.y := by exact_mod_cast hZ
  have e4 : ((1 - c.lam) * r : ℚ) * v 10 ≤ (1 - (c.lam : ℝ)) * ((1 + √2) * v 10) := by
    push_cast
    have : (r : ℝ) * v 10 ≤ (1 + √2) * v 10 := mul_le_mul_of_nonneg_right hr hh
    nlinarith
  have hc0 : (0 : ℝ) ≤ chain7 c.order v := by
    unfold chain7; exact List.sum_nonneg (by simp; intro a b _; exact sqrt_nonneg _)
  set m := max (chain7 c.order v) ((1 + √2) * v 10)
  have m1 : chain7 c.order v ≤ m := le_max_left _ _
  have m2 : (1 + √2) * v 10 ≤ m := le_max_right _ _
  have : (c.lam : ℝ) * chain7 c.order v + (1 - c.lam) * ((1 + √2) * v 10) ≤ m := by
    nlinarith [mul_le_mul_of_nonneg_left m1 hl0', mul_le_mul_of_nonneg_left m2 (sub_nonneg.2 hl1')]
  linarith

/-! ### The constraint system and the orders -/

def var (i : Fin 11) : Fin 11 → ℚ := fun j => if j = i then 1 else 0

/-- Constraints `a·v ≥ β` for a trapezoid `(b, l, x1)` with height cap `H`. Order as in `gen/nc_certs.py`. -/
def cons (b l x1 H : ℚ) : List ((Fin 11 → ℚ) × ℚ) :=
  let xr := b - x1 - l
  [ (var 3, 0), (var 10 - var 3, 0), (var 5, 0), (var 10 - var 5, 0),
    (var 7, 0), (var 10 - var 7, 0), (var 9, 0), (var 10 - var 9, 0),
    (var 1, 0), (-(var 10), -H),
    (var 4 - var 2 + x1 • var 3 + xr • var 5, b),
    ((b - l) • var 10 + var 8 - var 6 - x1 • var 9 - xr • var 7, b) ]

def base7 : List L7 := [.F, .M, .T, .L, .R, .Lp, .Rp]

def admissible (o : List L7) : Bool :=
  decide (o.idxOf .F < o.idxOf .M) && decide (o.idxOf .M < o.idxOf .T)

def orders7 : List (List L7) := (base7.permutations).filter admissible

structure TrapCert where
  b : ℚ
  l : ℚ
  x1 : ℚ
  certs : List Cert

def trapOK (H r Zq : ℚ) (t : TrapCert) : Bool :=
  orders7.all fun o => t.certs.any fun c => decide (c.order = o) && certOK (cons t.b t.l t.x1 H) r Zq c

/-- The hypotheses of Lemma NC, in coordinates. -/
def Config (b l x1 H : ℝ) (v : Fin 11 → ℝ) : Prop :=
  0 ≤ v 3 ∧ v 3 ≤ v 10 ∧ 0 ≤ v 5 ∧ v 5 ≤ v 10 ∧ 0 ≤ v 7 ∧ v 7 ≤ v 10 ∧ 0 ≤ v 9 ∧ v 9 ≤ v 10 ∧
  0 ≤ v 1 ∧ v 10 ≤ H ∧
  b ≤ (v 4 - v 2) + x1 * v 3 + (b - x1 - l) * v 5 ∧
  b ≤ (b - l) * v 10 + (v 8 - v 6) - x1 * v 9 - (b - x1 - l) * v 7

theorem ev_var (i : Fin 11) (v : Fin 11 → ℝ) : ev (var i) v = v i := by
  simp only [ev, var]; simp only [apply_ite (fun q : ℚ => (q : ℝ)), Rat.cast_one, Rat.cast_zero, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.sum_ite_eq', Finset.mem_univ, ite_true]

theorem cons_hold (b l x1 H : ℚ) (v : Fin 11 → ℝ) (hv : Config b l x1 H v) :
    ∀ x ∈ cons b l x1 H, (x.2 : ℝ) ≤ ev x.1 v := by
  obtain ⟨h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12⟩ := hv
  intro x hx
  simp only [cons, List.mem_cons, List.mem_nil_iff, or_false] at hx
  rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    simp only [ev_add, ev_sub, ev_smul, ev_var, ev_neg, Rat.cast_zero, Rat.cast_neg] <;>
    first | linarith | (push_cast at *; linarith)

end LIF.NC
