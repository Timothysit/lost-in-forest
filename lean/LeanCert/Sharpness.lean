import LeanCert.Constants

/-!
# Identities behind the sharpness propositions (§9, §10 of `proof_thin_triangles.md`)

* Prop. S gain lemma: with `A = (sec φ, 0)`, `T₁' = A + u_{π-φ}`, `B = 0` and `θ = π - φ - δ`:
  `T₁'·u_θ - B·u_θ = tan φ · sin δ`.
* Prop. S cases 2 and 3: the point-pair widths `(A - B)·u_θ = sec φ cos θ` and
  `(C - B)·u_θ = sec ψ sin(θ + ψ)` with `C = (tan ψ, 1)`.
* Prop. C, Lemma C1: if `X = λ₁d₁ + λ₂d₂` with `X·d₁ = 1 - κ₁` and `X·d₂ = 1 - κ₂`, then
  `λ₁(1-κ₁) + λ₂(1-κ₂) = |X|²`.
* Prop. C, Lemma C3: `cos τ + tan ψ · |sin τ| = sec ψ · cos(|τ| - ψ)` for `|τ| ≤ π/2`.
* Prop. C, Step 1: `X = d₁ - qμ u_B = d₂ + pμ u_A`, from `d₁ - d₂ = μ (p u_A + q u_B)`.
-/

namespace LIF

open Real

/-- Prop. S gain lemma. -/
theorem gain_lemma (φ δ : ℝ) (hc : cos φ ≠ 0) :
    ((1 / cos φ + cos (π - φ)) * cos (π - φ - δ) + sin (π - φ) * sin (π - φ - δ)) - 0
      = tan φ * sin δ := by
  have e1 : cos (π - φ - δ) = -cos (φ + δ) := by rw [show π - φ - δ = π - (φ + δ) by ring, cos_pi_sub]
  have e2 : sin (π - φ - δ) = sin (φ + δ) := by rw [show π - φ - δ = π - (φ + δ) by ring, sin_pi_sub]
  rw [e1, e2, cos_pi_sub, sin_pi_sub, cos_add, sin_add, tan_eq_sin_div_cos]
  field_simp
  have := sin_sq_add_cos_sq φ
  linear_combination (cos δ * cos φ) * this

/-- Prop. S, case 2 width: `(A - B)·u_θ = sec φ · cos θ`. -/
theorem width_AB (φ θ : ℝ) : (1 / cos φ - 0) * cos θ + (0 - 0) * sin θ = cos θ / cos φ := by ring

/-- Prop. S, case 3 width: `(C - B)·u_θ = sec ψ · sin(θ + ψ)`. -/
theorem width_CB (ψ θ : ℝ) (hc : cos ψ ≠ 0) :
    (tan ψ - 0) * cos θ + (1 - 0) * sin θ = sin (θ + ψ) / cos ψ := by
  rw [sin_add, tan_eq_sin_div_cos]; field_simp; ring

/-- Lemma C1: the first-order length coefficient collapses to `|X|²`. -/
theorem C1_identity (l1 l2 k1 k2 X1 X2 d11 d12 d21 d22 : ℝ)
    (hX1 : X1 = l1 * d11 + l2 * d21) (hX2 : X2 = l1 * d12 + l2 * d22)
    (h1 : X1 * d11 + X2 * d12 = 1 - k1) (h2 : X1 * d21 + X2 * d22 = 1 - k2) :
    l1 * (1 - k1) + l2 * (1 - k2) = X1 ^ 2 + X2 ^ 2 := by
  rw [← h1, ← h2]; subst hX1 hX2; ring

/-- Lemma C3 closed form, `τ ≥ 0`. -/
theorem C3_closed_form_pos (ψ τ : ℝ) (hc : cos ψ ≠ 0) :
    cos τ + tan ψ * sin τ = cos (τ - ψ) / cos ψ := by
  rw [cos_sub, tan_eq_sin_div_cos]; field_simp

/-- Lemma C3 closed form, `τ ≤ 0`. -/
theorem C3_closed_form_neg (ψ τ : ℝ) (hc : cos ψ ≠ 0) :
    cos τ - tan ψ * sin τ = cos (-τ - ψ) / cos ψ := by
  rw [show -τ - ψ = -(τ + ψ) by ring, cos_neg, cos_add, tan_eq_sin_div_cos]; field_simp

/-- Lemma C3, the left-hand side: `max(0, sec φ sin τ) - tan ψ sin τ + cos τ`, using `sec φ = 2 tan ψ`. -/
theorem C3_psi0 (φ ψ τ : ℝ) (hsec : 1 / cos φ = 2 * tan ψ) (ht : 0 ≤ tan ψ) (hs : 0 ≤ sin τ) :
    max 0 (1 / cos φ * sin τ) + (-(tan ψ) * sin τ + cos τ) = cos τ + tan ψ * sin τ := by
  rw [hsec, max_eq_right (by positivity)]; ring

/-- Prop. C, Step 1: the two expressions for the ledger state agree. -/
theorem X_two_forms (d1 d2 uA uB : ℝ × ℝ) (p q μ : ℝ)
    (h : d1 - d2 = μ • (p • uA + q • uB)) : d1 - (q * μ) • uB = d2 + (p * μ) • uA := by
  have : d1 = d2 + μ • (p • uA + q • uB) := by rw [← h]; abel
  rw [this, smul_add, smul_smul, smul_smul, mul_comm μ p, mul_comm μ q]; abel

end LIF
