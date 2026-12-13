import LeanCert.Main
import LeanCert.Constants

/-!
# The five-point exclusion stated for angles (no facts outside Lean)

For `φ, ψ` given by their defining properties, and any triangle angles `α, β` in the region
`α, β ≤ 2φ`, `α + β ≤ 2ψ`, every exceptional chain with gap height `h ≤ ζ/(1+√2)` is longer than `ζ`.
`fpe_of_kspace` turns any k-space certificate (the `native_decide` one here, or `five_point_exclusion_kernel`)
into the angle statement.
-/

namespace LIF

open Real

theorem Dom_mono {H H' : ℝ} (h : H ≤ H') {z : Vars ℝ} (hz : Dom H z) : Dom H' z := by
  obtain ⟨a, b, c, d, e, f, g, k⟩ := hz
  exact ⟨a, b, c, d, e, f, g, k.trans h⟩

theorem fpe_of_kspace
    (K : ∀ kL kR : ℝ, (152 / 100 : ℝ) ≤ kL → (152 / 100 : ℝ) ≤ kR →
      (69 / 100 : ℝ) * (kL + kR) ≤ kL * kR - 1 → ∀ o ∈ orders, ∀ z : Vars ℝ, Dom (95 / 100) z →
      (229 / 100 : ℝ) < chain o kL kR z)
    (φ ψ α β : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 2)
    (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0) (htan : tan ψ = 1 / (2 * cos φ))
    (hα : 0 < α) (hβ : 0 < β) (hαφ : α ≤ 2 * φ) (hβφ : β ≤ 2 * φ) (hsum : α + β ≤ 2 * ψ)
    (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ)
    (hz : Dom ((π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2)) z) :
    π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ) < chain o (cos α / sin α) (cos β / sin β) z := by
  obtain ⟨hζ, -, -⟩ := zalgaller_constants φ ψ hφ0 hφ1 hψ0 hψ1 hcub htan
  obtain ⟨hA, hB, hS⟩ := kregion_of_angles φ ψ α β hφ0 hφ1 hψ0 hψ1 hcub htan hα hβ hαφ hβφ hsum
  have hH : (π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2) ≤ 95 / 100 := by
    have := sqrt_two_bound
    have hpos : (0 : ℝ) < 1 + √2 := by positivity
    calc (π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2) ≤ (229 / 100) / (1 + √2) :=
          div_le_div_of_nonneg_right hζ.le hpos.le
      _ ≤ 95 / 100 := this
  have := K _ _ hA hB (by linarith) o ho z (Dom_mono hH hz)
  linarith

/-- **Outer-order exclusion for every triangle in the region**, from the defining properties of `φ, ψ` only. -/
theorem five_point_exclusion_angles (φ ψ α β : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ)
    (hψ1 : ψ < π / 2) (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0)
    (htan : tan ψ = 1 / (2 * cos φ)) (hα : 0 < α) (hβ : 0 < β) (hαφ : α ≤ 2 * φ) (hβφ : β ≤ 2 * φ)
    (hsum : α + β ≤ 2 * ψ) (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ)
    (hz : Dom ((π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2)) z) :
    π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ) < chain o (cos α / sin α) (cos β / sin β) z :=
  fpe_of_kspace (fun kL kR h1 h2 h3 o ho z hz => five_point_exclusion kL kR h1 h2 h3 o ho z hz)
    φ ψ α β hφ0 hφ1 hψ0 hψ1 hcub htan hα hβ hαφ hβφ hsum o ho z hz

end LIF
