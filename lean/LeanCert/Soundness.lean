import LeanCert.Basic

/-!
# Soundness of the linear certificates

1. `chain ≥ dotsum` whenever every certificate vector has norm ≤ 1 (Cauchy–Schwarz per chord).
2. `dotsum` is affine in `(kL, kR)` for fixed `z`, and affine in `z` for fixed `(kL, kR)`.
3. Hence a lower bound at the four corners of a `k`-box, plus nonnegative recession slopes and
   the closed-form minimum over the `(yB, yD, h)` pyramid, bounds `dotsum` on the whole box × domain.
-/

namespace LIF

open Real

theorem term_le_dist (q a b : ℝ × ℝ) (hq : unitQ q) : term q a b ≤ dist2 a b := by
  unfold term dist2 unitQ at *
  have h1 : (q.1 * (b.1 - a.1) + q.2 * (b.2 - a.2)) ^ 2 ≤ (b.1 - a.1) ^ 2 + (b.2 - a.2) ^ 2 := by
    nlinarith [sq_nonneg (q.1 * (b.2 - a.2) - q.2 * (b.1 - a.1)),
      mul_nonneg (sub_nonneg.2 hq) (add_nonneg (sq_nonneg (b.1 - a.1)) (sq_nonneg (b.2 - a.2)))]
  exact le_trans (le_abs_self _) (Real.abs_le_sqrt h1)

theorem dotsum_le_chain (o : Ord5) (q : Q4 ℝ) (kL kR : ℝ) (z : Vars ℝ)
    (h0 : unitQ q.q0) (h1 : unitQ q.q1) (h2 : unitQ q.q2) (h3 : unitQ q.q3) :
    dotsum o q kL kR z ≤ chain o kL kR z := by
  unfold dotsum chain
  have := term_le_dist _ (P kL kR z o.l0) (P kL kR z o.l1) h0
  have := term_le_dist _ (P kL kR z o.l1) (P kL kR z o.l2) h1
  have := term_le_dist _ (P kL kR z o.l2) (P kL kR z o.l3) h2
  have := term_le_dist _ (P kL kR z o.l3) (P kL kR z o.l4) h3
  linarith

/-! ### Affinity -/

section Affine
variable {K : Type*} [Field K]

theorem P_k_fst (kL kR : K) (z : Vars K) (l : Lbl) :
    (P kL kR z l).1 = (P 0 0 z l).1 + kL * ((P 1 0 z l).1 - (P 0 0 z l).1)
      + kR * ((P 0 1 z l).1 - (P 0 0 z l).1) := by
  cases l <;> simp [P] <;> ring

theorem P_k_snd (kL kR : K) (z : Vars K) (l : Lbl) :
    (P kL kR z l).2 = (P 0 0 z l).2 + kL * ((P 1 0 z l).2 - (P 0 0 z l).2)
      + kR * ((P 0 1 z l).2 - (P 0 0 z l).2) := by
  cases l <;> simp [P]

theorem dotsum_k_affine (o : Ord5) (q : Q4 K) (kL kR : K) (z : Vars K) :
    dotsum o q kL kR z = dotsum o q 0 0 z + kL * (dotsum o q 1 0 z - dotsum o q 0 0 z)
      + kR * (dotsum o q 0 1 z - dotsum o q 0 0 z) := by
  unfold dotsum term
  rw [P_k_fst kL kR z o.l0, P_k_fst kL kR z o.l1, P_k_fst kL kR z o.l2, P_k_fst kL kR z o.l3,
    P_k_fst kL kR z o.l4, P_k_snd kL kR z o.l0, P_k_snd kL kR z o.l1, P_k_snd kL kR z o.l2,
    P_k_snd kL kR z o.l3, P_k_snd kL kR z o.l4]
  ring

/-- Affine decomposition of a point in the variables `z`. -/
theorem P_z_fst (kL kR : K) (z : Vars K) (l : Lbl) :
    (P kL kR z l).1 = (P kL kR z0 l).1
      + z.xF * ((P kL kR exF l).1 - (P kL kR z0 l).1) + z.d * ((P kL kR ed l).1 - (P kL kR z0 l).1)
      + z.yB * ((P kL kR eyB l).1 - (P kL kR z0 l).1) + z.yD * ((P kL kR eyD l).1 - (P kL kR z0 l).1)
      + z.s * ((P kL kR es l).1 - (P kL kR z0 l).1) + z.h * ((P kL kR eh l).1 - (P kL kR z0 l).1) := by
  cases l <;> simp [P, z0, exF, ed, eyB, eyD, es, eh] <;> ring

theorem P_z_snd (kL kR : K) (z : Vars K) (l : Lbl) :
    (P kL kR z l).2 = (P kL kR z0 l).2
      + z.xF * ((P kL kR exF l).2 - (P kL kR z0 l).2) + z.d * ((P kL kR ed l).2 - (P kL kR z0 l).2)
      + z.yB * ((P kL kR eyB l).2 - (P kL kR z0 l).2) + z.yD * ((P kL kR eyD l).2 - (P kL kR z0 l).2)
      + z.s * ((P kL kR es l).2 - (P kL kR z0 l).2) + z.h * ((P kL kR eh l).2 - (P kL kR z0 l).2) := by
  cases l <;> simp [P, z0, exF, ed, eyB, eyD, es, eh]

theorem dotsum_z_affine (o : Ord5) (q : Q4 K) (kL kR : K) (z : Vars K) :
    dotsum o q kL kR z = dotsum o q kL kR z0
      + z.xF * (dotsum o q kL kR exF - dotsum o q kL kR z0)
      + z.d * (dotsum o q kL kR ed - dotsum o q kL kR z0)
      + z.yB * (dotsum o q kL kR eyB - dotsum o q kL kR z0)
      + z.yD * (dotsum o q kL kR eyD - dotsum o q kL kR z0)
      + z.s * (dotsum o q kL kR es - dotsum o q kL kR z0)
      + z.h * (dotsum o q kL kR eh - dotsum o q kL kR z0) := by
  unfold dotsum term
  rw [P_z_fst kL kR z o.l0, P_z_fst kL kR z o.l1, P_z_fst kL kR z o.l2, P_z_fst kL kR z o.l3,
    P_z_fst kL kR z o.l4, P_z_snd kL kR z o.l0, P_z_snd kL kR z o.l1, P_z_snd kL kR z o.l2,
    P_z_snd kL kR z o.l3, P_z_snd kL kR z o.l4]
  ring

end Affine

/-! ### Domain minimum (closed form) -/

theorem dom_bound (Z H g0 rF rd cB cD rs ch : ℝ) (z : Vars ℝ) (hz : Dom H z)
    (hrF : 0 ≤ rF) (hrd : 0 ≤ rd) (hrs : 0 ≤ rs) (hg0 : Z < g0)
    (htop : Z < g0 + H * (ch + min 0 cB + min 0 cD)) :
    Z < g0 + z.xF * rF + z.d * rd + z.yB * cB + z.yD * cD + z.s * rs + z.h * ch := by
  obtain ⟨hxF, hd, hs, hyB0, hyB, hyD0, hyD, hH⟩ := hz
  have hh : 0 ≤ z.h := le_trans hyB0 hyB
  have e1 : z.h * min 0 cB ≤ z.yB * cB := by
    rcases le_total 0 cB with c | c
    · rw [min_eq_left c]; nlinarith
    · rw [min_eq_right c]; nlinarith
  have e2 : z.h * min 0 cD ≤ z.yD * cD := by
    rcases le_total 0 cD with c | c
    · rw [min_eq_left c]; nlinarith
    · rw [min_eq_right c]; nlinarith
  have e3 : 0 ≤ z.xF * rF + z.d * rd + z.s * rs := by positivity
  set m := ch + min 0 cB + min 0 cD
  have e4 : Z < g0 + z.h * m := by
    rcases le_total 0 m with c | c
    · nlinarith
    · nlinarith
  nlinarith

/-! ### Box lemma: an affine function of `(kL, kR)` is bounded below by its corner values. -/

theorem box_bound (Z g00 a b l1 u1 l2 u2 kL kR : ℝ)
    (h1 : l1 ≤ kL) (h2 : kL ≤ u1) (h3 : l2 ≤ kR) (h4 : kR ≤ u2)
    (c11 : Z < g00 + l1 * a + l2 * b) (c12 : Z < g00 + l1 * a + u2 * b)
    (c21 : Z < g00 + u1 * a + l2 * b) (c22 : Z < g00 + u1 * a + u2 * b) :
    Z < g00 + kL * a + kR * b := by
  rcases le_total 0 a with ha | ha <;> rcases le_total 0 b with hb | hb
  · nlinarith [mul_nonneg (sub_nonneg.2 h1) ha, mul_nonneg (sub_nonneg.2 h3) hb]
  · nlinarith [mul_nonneg (sub_nonneg.2 h1) ha, mul_nonneg (sub_nonneg.2 h4) (neg_nonneg.2 hb)]
  · nlinarith [mul_nonneg (sub_nonneg.2 h2) (neg_nonneg.2 ha), mul_nonneg (sub_nonneg.2 h3) hb]
  · nlinarith [mul_nonneg (sub_nonneg.2 h2) (neg_nonneg.2 ha),
      mul_nonneg (sub_nonneg.2 h4) (neg_nonneg.2 hb)]

end LIF
