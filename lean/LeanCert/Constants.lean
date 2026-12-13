import LeanCert.Identities

/-!
# Zalgaller's constants, and the link from the angle region to the k-space certificate

Hypotheses only: `φ ∈ (0, π/2)` with `sin φ` a root of Zalgaller's cubic `8s³ − 4s² − 10s + 3 = 0`, and
`ψ ∈ (0, π/2)` with `tan ψ = 1/(2 cos φ)`. From these alone:
* `ζ = π − 2φ − 4ψ + 2 sin 2ψ < 2.29`,
* `cot 2φ ≥ 1.52`, `cot 2ψ ≥ 0.69`,
* `2.29 / (1 + √2) ≤ 0.95`,
and every `(α, β)` in the region `α, β ≤ 2φ`, `α + β ≤ 2ψ` has `(cot α, cot β)` in the k-region of `Main.lean`.
-/

namespace LIF

open Real

/-- The cubic pins `s = sin φ` to `(0.28599, 0.286)`. -/
theorem cubic_root_bounds (s : ℝ) (h0 : 0 < s) (h1 : s < 1)
    (h : 8 * s ^ 3 - 4 * s ^ 2 - 10 * s + 3 = 0) : 28599 / 100000 < s ∧ s < 286 / 1000 := by
  constructor
  · by_contra hc; push_neg at hc
    -- f(s) - f(a) = (s - a) * Q(s) with Q < 0 on (0,1), so s ≤ a forces f(s) ≥ f(a) > 0
    have hQ : 8 * (s ^ 2 + s * (28599 / 100000) + (28599 / 100000) ^ 2) - 4 * (s + 28599 / 100000) - 10 < 0 := by
      nlinarith
    nlinarith [mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.2 hc) hQ.le]
  · by_contra hc; push_neg at hc
    have hQ : 8 * (s ^ 2 + s * (286 / 1000) + (286 / 1000) ^ 2) - 4 * (s + 286 / 1000) - 10 < 0 := by
      nlinarith
    nlinarith [mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.2 hc) hQ.le]

theorem sin_upper (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : sin x ≤ x - x ^ 3 / 6 + x ^ 5 / 100 := by
  have := (abs_le.1 (Real.sin_bound (by rw [abs_of_nonneg hx0]; exact hx1))).2
  rw [abs_of_nonneg hx0] at this; linarith

theorem sin_lower (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : x - x ^ 3 / 6 - x ^ 5 / 100 ≤ sin x := by
  have := (abs_le.1 (Real.sin_bound (by rw [abs_of_nonneg hx0]; exact hx1))).1
  rw [abs_of_nonneg hx0] at this; linarith

theorem cos_lower (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : 1 - x ^ 2 / 2 - x ^ 4 * (5 / 96) ≤ cos x := by
  have := (abs_le.1 (Real.cos_bound (by rw [abs_of_nonneg hx0]; exact hx1))).1
  rw [abs_of_nonneg hx0] at this; linarith

/-- `tan(0.4807) < 0.52178`, via the half angle `a = 0.24035`. -/
theorem tan_y0_lt : tan (4807 / 10000) < 52178 / 100000 := by
  set a : ℝ := 4807 / 20000 with ha
  have h2a : (4807 / 10000 : ℝ) = 2 * a := by rw [ha]; norm_num
  have hsu := sin_upper a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hsl := sin_lower a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hcl := cos_lower a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hc1 : cos a ≤ 1 := cos_le_one a
  set sa := sin a; set ca := cos a
  have hsa0 : 0 < sa := by
    have : (0:ℝ) < a - a ^ 3 / 6 - a ^ 5 / 100 := by rw [ha]; norm_num
    linarith
  have hca0 : (97094 / 100000 : ℝ) < ca := by
    have : (97094 / 100000 : ℝ) < 1 - a ^ 2 / 2 - a ^ 4 * (5 / 96) := by rw [ha]; norm_num
    linarith
  have hsaU : sa < 23805 / 100000 := by
    have : a - a ^ 3 / 6 + a ^ 5 / 100 < (23805 / 100000 : ℝ) := by rw [ha]; norm_num
    linarith
  -- T0 = 0.23805 / 0.97094 ≈ 0.245175; with X = 0.52178: X - X T0^2 - 2 T0 > 0
  have hcap : 0 < ca := by linarith
  have hT : sa * 97094 < 23805 * ca := by nlinarith
  have hden : 0 < ca ^ 2 - sa ^ 2 := by nlinarith
  have key : 2 * sa * ca < 52178 / 100000 * (ca ^ 2 - sa ^ 2) := by
    nlinarith [mul_pos hcap hcap, mul_pos (by linarith : (0:ℝ) < 23805 * ca - sa * 97094) hcap]
  rw [h2a, tan_eq_sin_div_cos, sin_two_mul, cos_two_mul', div_lt_iff₀ hden]
  linarith

/-- **Zalgaller's constants**, from their defining properties only. -/
theorem zalgaller_constants (φ ψ : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 2)
    (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0) (htan : tan ψ = 1 / (2 * cos φ)) :
    π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ) < 229 / 100 ∧
    152 / 100 ≤ cos (2 * φ) / sin (2 * φ) ∧ 69 / 100 ≤ cos (2 * ψ) / sin (2 * ψ) := by
  have hpi := Real.pi_gt_three
  set s := sin φ with hs; set c := cos φ with hc
  have hs0 : 0 < s := sin_pos_of_pos_of_lt_pi hφ0 (by linarith)
  have hc0 : 0 < c := cos_pos_of_mem_Ioo ⟨by linarith, hφ1⟩
  have hsc : s ^ 2 + c ^ 2 = 1 := sin_sq_add_cos_sq φ
  have hs1 : s < 1 := by nlinarith
  obtain ⟨hslo, hshi⟩ := cubic_root_bounds s hs0 hs1 hcub
  have hclo : (9582 / 10000 : ℝ) < c := by nlinarith
  have hchi : c < (95825 / 100000 : ℝ) := by nlinarith
  -- φ > 0.29
  have hφlo : (29 / 100 : ℝ) < φ := by
    by_contra hcon; push_neg at hcon
    have hmono : sin φ ≤ sin (29 / 100) := by
      rcases hcon.lt_or_eq with h | h
      · exact (sin_lt_sin_of_lt_of_le_pi_div_two (by linarith) (by linarith) h).le
      · rw [h]
    have := sin_upper (29 / 100) (by norm_num) (by norm_num)
    have : (29 / 100 : ℝ) - (29 / 100) ^ 3 / 6 + (29 / 100) ^ 5 / 100 < 28599 / 100000 := by norm_num
    linarith
  -- ψ > 0.4807
  have ht : tan ψ = 1 / (2 * c) := htan
  have hψlo : (4807 / 10000 : ℝ) < ψ := by
    by_contra hcon; push_neg at hcon
    have hmono : tan ψ ≤ tan (4807 / 10000) := by
      rcases hcon.lt_or_eq with h | h
      · exact (tan_lt_tan_of_lt_of_lt_pi_div_two (by linarith) (by linarith) h).le
      · rw [h]
    have h1 := tan_y0_lt
    have h2 : (52178 / 100000 : ℝ) < 1 / (2 * c) := by
      rw [lt_div_iff₀ (by linarith)]; nlinarith
    linarith
  -- sin 2ψ and cos 2ψ through t = tan ψ
  have hcψ : 0 < cos ψ := cos_pos_of_mem_Ioo ⟨by linarith, hψ1⟩
  set t := 1 / (2 * c) with htdef
  have hsψ : sin ψ = t * cos ψ := by
    have h := tan_eq_sin_div_cos ψ
    rw [ht] at h
    rw [h, div_mul_cancel₀ _ hcψ.ne']
  have hpyth : sin ψ ^ 2 + cos ψ ^ 2 = 1 := sin_sq_add_cos_sq ψ
  have hcos2 : cos ψ ^ 2 * (1 + t ^ 2) = 1 := by rw [hsψ] at hpyth; nlinarith
  have hsin2ψ : sin (2 * ψ) = 2 * t / (1 + t ^ 2) := by
    rw [sin_two_mul, hsψ, eq_div_iff (by positivity)]
    linear_combination 2 * t * hcos2
  have hI1 := I1_of_cubic s c hc0 hsc hcub
  have hsin2ψ' : sin (2 * ψ) = s / c + t := by rw [hsin2ψ]; exact hI1
  have ht0 : 0 < t := by rw [htdef]; positivity
  refine ⟨?_, ?_, ?_⟩
  · -- ζ bound
    have hpi6 := Real.pi_lt_d6
    have hb : s / c + t < 8203 / 10000 := by
      rw [htdef, div_add_div _ _ (by linarith) (by linarith), div_lt_iff₀ (by positivity)]
      nlinarith
    rw [hsin2ψ']; linarith
  · -- cot 2φ ≥ 1.52
    have hsin2 : sin (2 * φ) = 2 * s * c := sin_two_mul φ
    have hcos2φ : cos (2 * φ) = c ^ 2 - s ^ 2 := cos_two_mul' φ
    rw [hsin2, hcos2φ, le_div_iff₀ (by positivity)]
    nlinarith [mul_pos hs0 hc0]
  · -- cot 2ψ ≥ 0.69: cot 2ψ = (1 - t²)/(2t) = c - 1/(4c)
    have hcos2ψ : cos (2 * ψ) = (1 - t ^ 2) / (1 + t ^ 2) := by
      rw [cos_two_mul', hsψ]; field_simp; nlinarith
    rw [hcos2ψ, hsin2ψ]
    have hpos : 0 < 1 + t ^ 2 := by positivity
    rw [div_div_div_cancel_right₀ hpos.ne', le_div_iff₀ (by positivity), htdef]
    field_simp
    nlinarith

theorem sqrt_two_bound : (229 / 100 : ℝ) / (1 + √2) ≤ 95 / 100 := by
  have h : (1414 / 1000 : ℝ) < √2 := by
    rw [Real.lt_sqrt (by norm_num)]; norm_num
  rw [div_le_iff₀ (by positivity)]; nlinarith

/-- `cot` is antitone on `(0, π)`. -/
theorem cot_anti {x y : ℝ} (hx : 0 < x) (hxy : x ≤ y) (hy : y < π) :
    cos y / sin y ≤ cos x / sin x := by
  have hsx : 0 < sin x := sin_pos_of_pos_of_lt_pi hx (by linarith)
  have hsy : 0 < sin y := sin_pos_of_pos_of_lt_pi (by linarith) hy
  rw [div_le_div_iff₀ hsy hsx]
  have : 0 ≤ sin (y - x) := sin_nonneg_of_nonneg_of_le_pi (by linarith) (by linarith)
  rw [sin_sub] at this; linarith

/-- The cot addition formula, in the form used by the k-region. -/
theorem cot_add_form {a b : ℝ} (ha : 0 < sin a) (hb : 0 < sin b) (hab : 0 < sin (a + b)) :
    cos a / sin a * (cos b / sin b) - 1 = cos (a + b) / sin (a + b) * (cos a / sin a + cos b / sin b) := by
  rw [cos_add, sin_add] at *
  field_simp
  ring

/-- **Angle region ⊆ k-region.** -/
theorem kregion_of_angles (φ ψ α β : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 2)
    (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0) (htan : tan ψ = 1 / (2 * cos φ))
    (hα : 0 < α) (hβ : 0 < β) (hαφ : α ≤ 2 * φ) (hβφ : β ≤ 2 * φ) (hsum : α + β ≤ 2 * ψ) :
    152 / 100 ≤ cos α / sin α ∧ 152 / 100 ≤ cos β / sin β ∧
    69 / 100 * (cos α / sin α + cos β / sin β) ≤ cos α / sin α * (cos β / sin β) - 1 := by
  obtain ⟨_, h2φ, h2ψ⟩ := zalgaller_constants φ ψ hφ0 hφ1 hψ0 hψ1 hcub htan
  have hpi := Real.pi_gt_three
  have hA := cot_anti hα hαφ (by linarith)
  have hB := cot_anti hβ hβφ (by linarith)
  have hS := cot_anti (by linarith) hsum (by linarith)
  have hsa : 0 < sin α := sin_pos_of_pos_of_lt_pi hα (by linarith)
  have hsb : 0 < sin β := sin_pos_of_pos_of_lt_pi hβ (by linarith)
  have hsab : 0 < sin (α + β) := sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
  have hcA : 0 < cos α / sin α := by linarith
  have hcB : 0 < cos β / sin β := by linarith
  refine ⟨by linarith, by linarith, ?_⟩
  rw [cot_add_form hsa hsb hsab]
  exact mul_le_mul_of_nonneg_right (by linarith) (by linarith)

end LIF
