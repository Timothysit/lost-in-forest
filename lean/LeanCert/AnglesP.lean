import LeanCert.MainP
import LeanCert.Angles
import LeanCert.IdentitiesP

/-!
# Theorem P: the five-point exclusion stated for angles (no numeric facts outside Lean)

For Zalgaller's `φ, ψ` (given by their defining properties) and a triangle `T(α, β)` in the region of Theorem P,
  `s = α + β ≥ 2ψ`,  `2 sin t₁ = cos s` with `t₁ ∈ [0, π/2]`,  `α, β ≤ 2 t₁`,
every exceptional five-point chain whose gap height is at most `L(s)/(1 + √2)` is longer than
`L(s) = π − 2s − 2t₁ + 2 sin s` (`five_point_exclusion_P_angles`). Ingredients:
* `t1_le_phi`: `t₁ ≤ φ`, so `α, β ≤ 2φ` and the arms satisfy `cot ≥ 1.52`;
* `cot_s_lower`: `s ≤ 4t₁` forces `cot s ≥ 0.55`, the k-region of `MainP.lean` (true bound: `s ≤ 59.25°`,
  `cot s ≥ 0.5947`);
* `L_le`: `L(s) ≤ 2.29` for every `s ≥ arctan(4/3)` (`2ψ ≥ arctan(4/3)` since `tan ψ ≥ 1/2`).
-/

namespace LIF.P

open Real LIF

theorem cos_upper (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : cos x ≤ 1 - x ^ 2 / 2 + x ^ 4 * (5 / 96) := by
  have := (abs_le.1 (Real.cos_bound (by rw [abs_of_nonneg hx0]; exact hx1))).2
  rw [abs_of_nonneg hx0] at this; linarith

/-- `cot 1.05 ≥ 0.55`, via the half angle `0.525`. -/
theorem cot_105 : 55 / 100 * sin (105 / 100) ≤ cos (105 / 100) := by
  obtain ⟨a, ha⟩ : ∃ a : ℝ, a = 525 / 1000 := ⟨_, rfl⟩
  have h2 : (105 / 100 : ℝ) = 2 * a := by rw [ha]; norm_num
  have hsu := sin_upper a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hsl := sin_lower a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hcu := cos_upper a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hc0 : 0 ≤ cos a := cos_nonneg_of_mem_Icc ⟨by rw [ha]; linarith [pi_gt_three], by rw [ha]; linarith [pi_gt_three]⟩
  have hs0 : 0 ≤ sin a := le_trans (by rw [ha]; norm_num) hsl
  rw [h2, sin_two_mul, cos_two_mul, cos_sq']
  have e1 : sin a ≤ 5013 / 10000 := by
    have : a - a ^ 3 / 6 + a ^ 5 / 100 ≤ (5013 / 10000 : ℝ) := by rw [ha]; norm_num
    linarith
  have e2 : cos a ≤ 8662 / 10000 := by
    have : 1 - a ^ 2 / 2 + a ^ 4 * (5 / 96) ≤ (8662 / 10000 : ℝ) := by rw [ha]; norm_num
    linarith
  nlinarith [mul_le_mul e1 e2 hc0 (by norm_num), mul_le_mul e1 e1 hs0 (by norm_num)]

/-- `cos 1.05 ≤ 0.4991`. -/
theorem cos_105 : cos (105 / 100) ≤ 4991 / 10000 := by
  obtain ⟨a, ha⟩ : ∃ a : ℝ, a = 525 / 1000 := ⟨_, rfl⟩
  have h2 : (105 / 100 : ℝ) = 2 * a := by rw [ha]; norm_num
  have hsl := sin_lower a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have e : (50048 / 100000 : ℝ) ≤ sin a := by
    have : (50048 / 100000 : ℝ) ≤ a - a ^ 3 / 6 - a ^ 5 / 100 := by rw [ha]; norm_num
    linarith
  rw [h2, cos_two_mul, cos_sq']
  have hs0 : 0 ≤ sin a := le_trans (by norm_num) e
  nlinarith [mul_le_mul e e (by norm_num) hs0]

/-- `2 sin 0.2625 ≥ 0.5189`. -/
theorem sin_02625 : 5189 / 10000 ≤ 2 * sin (2625 / 10000) := by
  have := sin_lower (2625 / 10000) (by norm_num) (by norm_num)
  have h : (5189 / 20000 : ℝ) ≤ 2625 / 10000 - (2625 / 10000) ^ 3 / 6 - (2625 / 10000) ^ 5 / 100 := by norm_num
  linarith

/-- **The k-region of `MainP`.** If `s ≤ 4 t₁` and `2 sin t₁ = cos s` then `cot s ≥ 0.55`. -/
theorem cot_s_lower (s t1 : ℝ) (hs0 : 0 < s) (hs1 : s < π) (ht1 : t1 ≤ π / 2) (hst : s ≤ 4 * t1)
    (hsin : 2 * sin t1 = cos s) : 55 / 100 ≤ cos s / sin s := by
  have hpi := pi_gt_three
  have hss : 0 < sin s := sin_pos_of_pos_of_lt_pi hs0 hs1
  rw [le_div_iff₀ hss]
  by_contra hc; push_neg at hc
  have hgt : 105 / 100 < s := by
    by_contra hle; push_neg at hle
    have h := cot_anti hs0 hle (by linarith)
    have hs105 : 0 < sin (105 / 100) := sin_pos_of_pos_of_lt_pi (by norm_num) (by linarith)
    have := cot_105
    rw [div_le_div_iff₀ hs105 hss] at h
    nlinarith
  have ht : 2625 / 10000 < t1 := by linarith
  have h1 : sin (2625 / 10000) < sin t1 :=
    strictMonoOn_sin ⟨by linarith, by linarith⟩ ⟨by linarith, ht1⟩ ht
  have h2 : cos s < cos (105 / 100) := cos_lt_cos_of_nonneg_of_le_pi (by norm_num) hs1.le hgt
  linarith [sin_02625, cos_105]

/-- `tan 0.23145 ≤ 0.2358` (so `tan(4 · 0.23145) = tan 0.9258 ≤ 4/3`). -/
theorem tan_a_le : sin (23145 / 100000) ≤ 2358 / 10000 * cos (23145 / 100000) := by
  obtain ⟨a, ha⟩ : ∃ a : ℝ, a = 23145 / 100000 := ⟨_, rfl⟩
  rw [← ha]
  have hsu := sin_upper a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have hcl := cos_lower a (by rw [ha]; norm_num) (by rw [ha]; norm_num)
  have : a - a ^ 3 / 6 + a ^ 5 / 100 ≤ 2358 / 10000 * (1 - a ^ 2 / 2 - a ^ 4 * (5 / 96)) := by rw [ha]; norm_num
  nlinarith

/-- `arctan (4/3) ≥ 0.9258`. -/
theorem arctan_43 : 9258 / 10000 ≤ arctan (4 / 3) := by
  have hpi := pi_gt_three
  obtain ⟨a, ha⟩ : ∃ a : ℝ, a = 23145 / 100000 := ⟨_, rfl⟩
  have h4 : (9258 / 10000 : ℝ) = 4 * a := by rw [ha]; norm_num
  have hlt : (9258 / 10000 : ℝ) < π / 2 := by linarith
  rw [← arctan_tan (by linarith) hlt, arctan_le_arctan_iff, h4]
  have hT : sin a ≤ 2358 / 10000 * cos a := by rw [ha]; exact tan_a_le
  obtain ⟨sa, hsa_def⟩ : ∃ x, x = sin a := ⟨_, rfl⟩
  obtain ⟨ca, hca_def⟩ : ∃ x, x = cos a := ⟨_, rfl⟩
  rw [← hsa_def, ← hca_def] at hT
  have hca : 0 < ca := by rw [hca_def]; exact cos_pos_of_mem_Ioo ⟨by rw [ha]; linarith, by rw [ha]; linarith⟩
  have hsa : 0 ≤ sa := by
    rw [hsa_def]; exact sin_nonneg_of_nonneg_of_le_pi (by rw [ha]; norm_num) (by rw [ha]; linarith)
  have pyth : sa ^ 2 + ca ^ 2 = 1 := by rw [hsa_def, hca_def]; exact sin_sq_add_cos_sq a
  have hs4 : sin (4 * a) = 4 * sa * ca * (ca ^ 2 - sa ^ 2) := by
    rw [show 4 * a = 2 * (2 * a) by ring, sin_two_mul, sin_two_mul, cos_two_mul, ← hsa_def, ← hca_def]
    linear_combination (4 * sa * ca) * pyth
  have hc4 : cos (4 * a) = (ca ^ 2 - sa ^ 2) ^ 2 - 4 * sa ^ 2 * ca ^ 2 := by
    rw [show 4 * a = 2 * (2 * a) by ring, cos_two_mul, cos_two_mul, ← hca_def]
    linear_combination (7 * ca ^ 2 - sa ^ 2 - 1) * pyth
  -- with T = sa/ca ∈ [0, k], k = 0.2358: f(T) = T⁴ + 3T³ − 6T² − 3T + 1 ≥ f(k) > 0, i.e. 3 sin 4a ≤ 4 cos 4a
  set T := sa / ca with hTdef
  have hsT : sa = T * ca := by rw [hTdef]; field_simp
  have hT0 : 0 ≤ T := div_nonneg hsa hca.le
  have hTk : T ≤ 2358 / 10000 := by rw [hTdef, div_le_iff₀ hca]; linarith
  have hQ : -3 - 6 * (T + 2358 / 10000) + 3 * (T ^ 2 + T * (2358 / 10000) + (2358 / 10000) ^ 2)
      + (T ^ 3 + T ^ 2 * (2358 / 10000) + T * (2358 / 10000) ^ 2 + (2358 / 10000) ^ 3) ≤ 0 := by nlinarith
  have hf : 0 < T ^ 4 + 3 * T ^ 3 - 6 * T ^ 2 - 3 * T + 1 := by
    nlinarith [mul_nonneg (sub_nonneg.2 hTk) (neg_nonneg.2 hQ)]
  have hc4' : cos (4 * a) = ca ^ 4 * ((1 - T ^ 2) ^ 2 - 4 * T ^ 2) := by rw [hc4, hsT]; ring
  have hs4' : sin (4 * a) = ca ^ 4 * (4 * T * (1 - T ^ 2)) := by rw [hs4, hsT]; ring
  have hc4pos : 0 < cos (4 * a) := by
    rw [hc4']; apply mul_pos (by positivity); nlinarith
  rw [tan_eq_sin_div_cos, div_le_iff₀ hc4pos, hs4', hc4']
  have h4 : 0 < ca ^ 4 := by positivity
  nlinarith [mul_pos h4 hf]

/-- **`L(s) ≤ 2.29`** for `arctan(4/3) ≤ s ≤ π`, `t₁ ≥ 0`, `2 sin t₁ = cos s`. -/
theorem L_le (s t1 : ℝ) (hs : arctan (4 / 3) ≤ s) (ht0 : 0 ≤ t1) (hsin : 2 * sin t1 = cos s) :
    π - 2 * s - 2 * t1 + 2 * sin s ≤ 229 / 100 := by
  set s0 := arctan (4 / 3)
  have h5 : √(1 + (4 / 3 : ℝ) ^ 2) = 5 / 3 := by
    rw [show (1 + (4 / 3 : ℝ) ^ 2) = (5 / 3) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
  have hsin0 : sin s0 = 4 / 5 := by rw [sin_arctan, h5]; norm_num
  have hcos0 : cos s0 = 3 / 5 := by rw [cos_arctan, h5]; norm_num
  set h := s - s0
  have hsh : s = s0 + h := by simp [h]
  have e : 2 * sin s - cos s = cos h + 2 * sin h := by
    rw [hsh, sin_add, cos_add, hsin0, hcos0]; ring
  have hh : 0 ≤ h := by simp [h]; linarith
  have hsinh : sin h ≤ h := sin_le hh
  have hcosh : cos h ≤ 1 := cos_le_one h
  have ht : sin t1 ≤ t1 := sin_le ht0
  have hpi := pi_lt_d4
  have h43 := arctan_43
  nlinarith

/-- `2ψ ≥ arctan(4/3)`: from `tan ψ = 1/(2 cos φ) ≥ 1/2` and `2ψ < π/2`. -/
theorem two_psi_ge (φ ψ : ℝ) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 4) (htan : tan ψ = 1 / (2 * cos φ)) :
    arctan (4 / 3) ≤ 2 * ψ := by
  have hpi := pi_gt_three
  have hc : 0 < cos ψ := cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩
  have hcφ : cos φ ≤ 1 := cos_le_one φ
  have hT : 1 / 2 ≤ tan ψ := by
    rw [htan]
    rcases le_or_gt (cos φ) 0 with h | h
    · -- impossible: tan ψ > 0
      have : 0 < tan ψ := tan_pos_of_pos_of_lt_pi_div_two hψ0 (by linarith)
      rw [htan] at this
      have : 1 / (2 * cos φ) ≤ 0 := div_nonpos_of_nonneg_of_nonpos (by norm_num) (by linarith)
      linarith
    · rw [div_le_div_iff₀ (by norm_num) (by linarith)]; linarith
  have hT1 : tan ψ < 1 := by
    have := tan_lt_tan_of_lt_of_lt_pi_div_two (by linarith) (by linarith) hψ1
    rwa [tan_pi_div_four] at this
  rw [← arctan_tan (x := 2 * ψ) (by linarith) (by linarith), arctan_le_arctan_iff]
  have hs := sin_pos_of_pos_of_lt_pi hψ0 (by linarith)
  have pyth := sin_sq_add_cos_sq ψ
  have hden : 0 < cos ψ ^ 2 - sin ψ ^ 2 := by
    rw [tan_eq_sin_div_cos, div_lt_one hc] at hT1; nlinarith
  rw [tan_eq_sin_div_cos, le_div_iff₀ hc] at hT
  rw [tan_eq_sin_div_cos, sin_two_mul, cos_two_mul, cos_sq', le_div_iff₀ (by nlinarith)]
  nlinarith [mul_pos hc hc]

/-- (I2) in angle form: `cos 2ψ = 2 sin φ`. -/
theorem I2_angle (φ ψ : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 2)
    (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0) (htan : tan ψ = 1 / (2 * cos φ)) :
    cos (2 * ψ) = 2 * sin φ := by
  have hcφ : 0 < cos φ := cos_pos_of_mem_Ioo ⟨by linarith, hφ1⟩
  have hcψ : cos ψ ≠ 0 := (cos_pos_of_mem_Ioo ⟨by linarith, hψ1⟩).ne'
  have key := I2_of_cubic (sin φ) (cos φ) hcφ (sin_sq_add_cos_sq φ) hcub
  rw [← htan] at key
  rw [← key, cos_two_mul, ← inv_one_add_tan_sq hcψ]
  have : 0 < 1 + tan ψ ^ 2 := by positivity
  field_simp; ring

/-- In the region, `t₁ ≤ π/6`, so `s ≤ 4 t₁ < π`, and `t₁ ≤ φ`. -/
theorem t1_bounds (φ ψ s t1 : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ)
    (hI2 : cos (2 * ψ) = 2 * sin φ) (hs : 2 * ψ ≤ s) (hst : s ≤ 4 * t1)
    (ht1 : t1 ≤ π / 2) (hsin : 2 * sin t1 = cos s) :
    t1 ≤ π / 6 ∧ s < π ∧ t1 ≤ φ := by
  have hpi := pi_gt_three
  have h6 : t1 ≤ π / 6 := by
    by_contra h; replace h := not_le.mp h
    have := strictMonoOn_sin ⟨by linarith, by linarith⟩ ⟨by linarith, ht1⟩ h
    rw [sin_pi_div_six] at this
    linarith [cos_le_one s]
  have hsπ : s < π := by linarith
  have hcs : cos s ≤ cos (2 * ψ) := cos_le_cos_of_nonneg_of_le_pi (by linarith) hsπ.le hs
  refine ⟨h6, hsπ, ?_⟩
  by_contra h; replace h := not_le.mp h
  have := strictMonoOn_sin ⟨by linarith, hφ1.le⟩ ⟨by linarith, ht1⟩ h
  linarith

/-- **Five-point exclusion for Theorem P, in angle form.** No numeric facts outside Lean. -/
theorem five_point_exclusion_P_angles (φ ψ α β t1 : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ)
    (hψ1 : ψ < π / 2) (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0)
    (htan : tan ψ = 1 / (2 * cos φ)) (hα : 0 < α) (hβ : 0 < β) (hs : 2 * ψ ≤ α + β)
    (ht0 : 0 ≤ t1) (ht1 : t1 ≤ π / 2) (hsin : 2 * sin t1 = cos (α + β))
    (hαt : α ≤ 2 * t1) (hβt : β ≤ 2 * t1)
    (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ)
    (hz : Dom ((π - 2 * (α + β) - 2 * t1 + 2 * sin (α + β)) / (1 + √2)) z) :
    π - 2 * (α + β) - 2 * t1 + 2 * sin (α + β) < chain o (cos α / sin α) (cos β / sin β) z := by
  have hpi := pi_gt_three
  obtain ⟨-, h2φ, h2ψ⟩ := zalgaller_constants φ ψ hφ0 hφ1 hψ0 hψ1 hcub htan
  have hI2 := I2_angle φ ψ hφ0 hφ1 hψ0 hψ1 hcub htan
  obtain ⟨h6, hsπ, htφ⟩ := t1_bounds φ ψ (α + β) t1 hφ0 hφ1 hψ0 hI2 hs (by linarith) ht1 hsin
  -- ψ < π/4 (cot 2ψ ≥ 0.69 > 0)
  have hψ4 : ψ < π / 4 := by
    by_contra h; replace h := not_lt.mp h
    have hs2 : 0 < sin (2 * ψ) := sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
    have hc2 : cos (2 * ψ) ≤ 0 := cos_nonpos_of_pi_div_two_le_of_le (by linarith) (by linarith)
    have : cos (2 * ψ) / sin (2 * ψ) ≤ 0 := div_nonpos_of_nonpos_of_nonneg hc2 hs2.le
    linarith
  -- arms: cot ≥ 1.52
  have hA := cot_anti hα (show α ≤ 2 * φ by linarith) (by linarith)
  have hB := cot_anti hβ (show β ≤ 2 * φ by linarith) (by linarith)
  -- k-region: cot(α + β) ≥ 0.55
  have hS := cot_s_lower (α + β) t1 (by linarith) hsπ ht1 (by linarith) hsin
  have hsa : 0 < sin α := sin_pos_of_pos_of_lt_pi hα (by linarith)
  have hsb : 0 < sin β := sin_pos_of_pos_of_lt_pi hβ (by linarith)
  have hsab : 0 < sin (α + β) := sin_pos_of_pos_of_lt_pi (by linarith) hsπ
  have hreg : (55 / 100 : ℝ) * (cos α / sin α + cos β / sin β) ≤ cos α / sin α * (cos β / sin β) - 1 := by
    rw [cot_add_form hsa hsb hsab]
    exact mul_le_mul_of_nonneg_right hS (by linarith)
  -- L(s) ≤ 2.29 and the height bound
  have hL := L_le (α + β) t1 (le_trans (two_psi_ge φ ψ hψ0 hψ4 htan) hs) ht0 hsin
  have hH : (π - 2 * (α + β) - 2 * t1 + 2 * sin (α + β)) / (1 + √2) ≤ 95 / 100 := by
    have := sqrt_two_bound
    have hpos : (0 : ℝ) < 1 + √2 := by positivity
    calc (π - 2 * (α + β) - 2 * t1 + 2 * sin (α + β)) / (1 + √2) ≤ (229 / 100) / (1 + √2) :=
          div_le_div_of_nonneg_right hL hpos.le
      _ ≤ 95 / 100 := this
  have := five_point_exclusion_P _ _ (by linarith) (by linarith) hreg o ho z (Dom_mono hH hz)
  linarith

end LIF.P
