import Mathlib

/-!
# Algebraic and trigonometric identities used in the proof of Theorem A

* (I1), (I2): with `s = sin φ`, `c = cos φ`, `t = tan ψ = 1/(2c)`, both
  `sin 2ψ = tan φ + tan ψ` and `cos 2ψ = 2 sin φ` are equivalent to Zalgaller's cubic
  `8 s^3 - 4 s^2 - 10 s + 3 = 0`.
* The corner identity: `sin(α+β) sin(2ψ-β) - sin α sin 2ψ = -sin(α+β-2ψ) sin β`.
* The corner state: `1 - |d₁ - r u|² = r (2 (d₁ · u) - r)` for a unit vector `d₁`.
* The mass identity `sin α + sin β = 2 sin((α+β)/2) cos((α-β)/2)`, so
  `(sin α + sin β) / sin(α+β) = cos((α-β)/2) / cos((α+β)/2)`.
-/

namespace LIF

open Real

/-- (I2) in half-angle form: `cos 2ψ = (1 - t²)/(1 + t²) = 2 s` with `t = 1/(2c)`. -/
theorem I2_of_cubic (s c : ℝ) (hc : 0 < c) (hsc : s ^ 2 + c ^ 2 = 1)
    (hcubic : 8 * s ^ 3 - 4 * s ^ 2 - 10 * s + 3 = 0) :
    (1 - (1 / (2 * c)) ^ 2) / (1 + (1 / (2 * c)) ^ 2) = 2 * s := by
  have hc2 : c ^ 2 = 1 - s ^ 2 := by linarith
  have hden : (4 * c ^ 2 + 1) ≠ 0 := by positivity
  rw [div_eq_iff (by positivity)]
  field_simp
  nlinarith [hc2, hcubic]

/-- (I1) in half-angle form: `sin 2ψ = 2t/(1+t²) = s/c + t` with `t = 1/(2c)`. -/
theorem I1_of_cubic (s c : ℝ) (hc : 0 < c) (hsc : s ^ 2 + c ^ 2 = 1)
    (hcubic : 8 * s ^ 3 - 4 * s ^ 2 - 10 * s + 3 = 0) :
    2 * (1 / (2 * c)) / (1 + (1 / (2 * c)) ^ 2) = s / c + 1 / (2 * c) := by
  have hc2 : c ^ 2 = 1 - s ^ 2 := by linarith
  rw [div_eq_iff (by positivity)]
  field_simp
  nlinarith [hc2, hcubic]

/-- The corner identity (with `x = 2ψ`). -/
theorem corner_identity (a b x : ℝ) :
    sin (a + b) * sin (x - b) - sin a * sin x = -(sin (a + b - x) * sin b) := by
  simp only [sin_add, sin_sub, cos_add, cos_sub]
  linear_combination (sin a * sin x) * (sin_sq_add_cos_sq b)

/-- The corner state: removing `r u` from a unit vector `d`. -/
theorem corner_state (d1 d2 u1 u2 r : ℝ) (hd : d1 ^ 2 + d2 ^ 2 = 1) (hu : u1 ^ 2 + u2 ^ 2 = 1) :
    1 - ((d1 - r * u1) ^ 2 + (d2 - r * u2) ^ 2) = r * (2 * (d1 * u1 + d2 * u2) - r) := by
  linear_combination (-1 : ℝ) * hd - r ^ 2 * hu

/-- Sum-to-product for the side-sector mass. -/
theorem mass_identity (a b : ℝ) :
    sin a + sin b = 2 * sin ((a + b) / 2) * cos ((a - b) / 2) := by
  have h1 : a = (a + b) / 2 + (a - b) / 2 := by ring
  have h2 : b = (a + b) / 2 - (a - b) / 2 := by ring
  conv_lhs => rw [h1, h2]
  simp only [sin_add, sin_sub]
  ring

end LIF
