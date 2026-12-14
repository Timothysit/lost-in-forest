import LeanCert.NCData.List
import LeanCert.Constants

/-!
# Lemma NC for the 19 trapezoids of Theorem T

`nonconvex_exclusion`: for each trapezoid `(b, l, x1)` in `ncParams`, every admissible visiting order `o` of the
seven witness points (`F` before `M` before `T`), and every configuration satisfying the constraints of Lemma NC
with height `h ≤ 95/100`: `229/100 < max(chain, (1+√2) h)`.

`nonconvex_exclusion_zeta`: the same with `ζ` (from the defining properties of `φ, ψ`) in place of `229/100`, for
`h ≤ ζ/(1+√2)`.

The finite check (`ncAll`) is evaluated with `native_decide`.
-/

namespace LIF.NC

open Real

theorem ncAll : ncTraps.all (trapOK (95 / 100) (2414 / 1000) (229 / 100)) = true := by native_decide

theorem ncParams_eq : ncTraps.map (fun t => (t.b, t.l, t.x1)) = ncParams := by native_decide

theorem r_le : ((2414 / 1000 : ℚ) : ℝ) ≤ 1 + √2 := by
  have h : (1414 / 1000 : ℝ) < √2 := by rw [Real.lt_sqrt (by norm_num)]; norm_num
  push_cast; linarith

theorem mem_orders7 (o : List L7) : o ∈ orders7 ↔ o.Perm base7 ∧ admissible o = true := by
  simp [orders7, List.mem_filter, List.mem_permutations]

theorem nonconvex_exclusion (t : TrapCert) (ht : t ∈ ncTraps) (o : List L7) (ho : o ∈ orders7)
    (v : Fin 11 → ℝ) (hv : Config t.b t.l t.x1 (95 / 100) v) :
    (229 / 100 : ℝ) < max (chain7 o v) ((1 + √2) * v 10) := by
  have h1 := List.all_eq_true.1 ncAll t ht
  obtain ⟨c, -, hc⟩ := List.any_eq_true.1 (List.all_eq_true.1 h1 o ho)
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hc
  obtain ⟨rfl, hc⟩ := hc
  have hh : 0 ≤ v 10 := le_trans hv.1 hv.2.1
  have hv' : Config ((t.b : ℚ) : ℝ) (t.l : ℝ) (t.x1 : ℝ) (((95 / 100 : ℚ)) : ℝ) v := by
    simpa using hv
  have := cert_sound _ _ _ c hc r_le v (cons_hold t.b t.l t.x1 (95 / 100) v hv') hh
  simpa using this

/-- Lemma NC with `ζ`: for `h ≤ ζ/(1+√2)` the seven-point chain (or `(1+√2) h`) exceeds `ζ`. -/
theorem nonconvex_exclusion_zeta (φ ψ : ℝ) (hφ0 : 0 < φ) (hφ1 : φ < π / 2) (hψ0 : 0 < ψ) (hψ1 : ψ < π / 2)
    (hcub : 8 * sin φ ^ 3 - 4 * sin φ ^ 2 - 10 * sin φ + 3 = 0) (htan : tan ψ = 1 / (2 * cos φ))
    (t : TrapCert) (ht : t ∈ ncTraps) (o : List L7) (ho : o ∈ orders7) (v : Fin 11 → ℝ)
    (hv : Config t.b t.l t.x1 ((π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2)) v) :
    π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ) < max (chain7 o v) ((1 + √2) * v 10) := by
  obtain ⟨hζ, -, -⟩ := LIF.zalgaller_constants φ ψ hφ0 hφ1 hψ0 hψ1 hcub htan
  have hH : (π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2) ≤ 95 / 100 := by
    have := LIF.sqrt_two_bound
    have hpos : (0 : ℝ) < 1 + √2 := by positivity
    calc (π - 2 * φ - 4 * ψ + 2 * sin (2 * ψ)) / (1 + √2) ≤ (229 / 100) / (1 + √2) :=
          div_le_div_of_nonneg_right hζ.le hpos.le
      _ ≤ 95 / 100 := this
  obtain ⟨a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12⟩ := hv
  have := nonconvex_exclusion t ht o ho v ⟨a1, a2, a3, a4, a5, a6, a7, a8, a9, a10.trans hH, a11, a12⟩
  linarith

end LIF.NC
