import LeanCert.Data

/-!
# Main theorem: outer-order exclusion for thin triangles (k-space form)

For every `kL, kR ≥ C1` with `kL * kR - 1 ≥ C2 * (kL + kR)`, every point configuration `z` with height
`h ≤ Hq`, and every one of the 14 exceptional temporal orders, the four-chord chain through
`F, B, M, D, T` is longer than `Zq = 2.29`.

Link to the paper (outside Lean, elementary): `cot 2φ = 1.5260 ≥ C1`, `cot 2ψ = 0.6973 ≥ C2`, so the angle region
`{α, β ≤ 2φ, α + β ≤ 2ψ}` maps into this `k`-region; `ζ = 2.27829 < Zq` and `Zq / (1 + √2) = 0.94855 ≤ Hq`.
-/

namespace LIF

def Kmax : ℚ := Ktail.getLastD C1

def trivNormsOK : Bool :=
  trivTable.all fun p => normOK p.2.q0 && normOK p.2.q1 && normOK p.2.q2 && normOK p.2.q3

def checkAll : Bool :=
  coverOK (C1 :: Ktail) boxes && boxes.all (kindOK orders) && trivNormsOK &&
    decide (Zq < (Kmax + C1) * (1 - Hq)) && decide (Ktail ≠ []) && decide (Hq < 1)

/-- The trivial certificates evaluate to the horizontal separation `x_D - x_B`. -/
theorem triv_value : ∀ p ∈ trivTable, ∀ (kL kR : ℝ) (z : Vars ℝ),
    dotsum p.1 (castQ p.2) kL kR z = kL + kR - kR * z.yD - kL * z.yB := by
  intro p hp kL kR z
  simp only [trivTable, List.mem_cons, List.mem_nil_iff, or_false] at hp
  rcases hp with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    simp [dotsum, term, P, castQ, castP] <;> ring

theorem triv_bound (o : Ord5) (q : Q4 ℝ) (kL kR : ℝ) (z : Vars ℝ) (hz : Dom (Hq : ℝ) z)
    (hval : dotsum o q kL kR z = kL + kR - kR * z.yD - kL * z.yB)
    (n0 : unitQ q.q0) (n1 : unitQ q.q1) (n2 : unitQ q.q2) (n3 : unitQ q.q3)
    (hL : 0 ≤ kL) (hR : 0 ≤ kR) (S : ℝ) (hS : S ≤ kL + kR) (hk : (Zq : ℝ) < S * (1 - Hq))
    (hH : (Hq : ℝ) < 1) :
    (Zq : ℝ) < chain o kL kR z := by
  obtain ⟨_, _, _, hyB0, hyB, hyD0, hyD, hh⟩ := hz
  have := dotsum_le_chain o q kL kR z n0 n1 n2 n3
  rw [hval] at this
  have e1 : kL * z.yB ≤ kL * Hq := mul_le_mul_of_nonneg_left (by linarith) hL
  have e2 : kR * z.yD ≤ kR * Hq := mul_le_mul_of_nonneg_left (by linarith) hR
  have e3 : S * (1 - Hq) ≤ (kL + kR) * (1 - Hq) := mul_le_mul_of_nonneg_right hS (by linarith)
  nlinarith

theorem five_point_exclusion_of_facts (hcov : CoverProp (C1 :: Ktail) boxes)
    (hbox : boxes.all (kindOK orders) = true) (htn : trivNormsOK = true)
    (hlast : Zq < (Kmax + C1) * (1 - Hq)) (hne : Ktail ≠ []) (hH : Hq < 1) (kL kR : ℝ)
    (hL : (C1 : ℝ) ≤ kL) (hR : (C1 : ℝ) ≤ kR) (hreg : (C2 : ℝ) * (kL + kR) ≤ kL * kR - 1)
    (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ) (hz : Dom (Hq : ℝ) z) :
    (Zq : ℝ) < chain o kL kR z := by
  have hC1 : (0 : ℝ) ≤ C1 := by norm_num [C1]
  have hC12 : (C2 : ℝ) ≤ C1 := by norm_num [C1, C2]
  have hHr : (Hq : ℝ) < 1 := by exact_mod_cast hH
  obtain ⟨p, hp, rfl⟩ : ∃ p ∈ trivTable, p.1 = o := by
    simpa [orders] using ho
  -- the trivial certificate for this order
  have hpn : normOK p.2.q0 && normOK p.2.q1 && normOK p.2.q2 && normOK p.2.q3 = true :=
    List.all_eq_true.1 htn p hp
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hpn
  obtain ⟨⟨⟨t0, t1⟩, t2⟩, t3⟩ := hpn
  by_cases tail : (Kmax : ℝ) < kL ∨ (Kmax : ℝ) < kR
  · -- far tail: kL + kR > Kmax + C1
    refine triv_bound p.1 (castQ p.2) kL kR z hz (triv_value p hp kL kR z) (normOK_sound _ t0)
      (normOK_sound _ t1) (normOK_sound _ t2) (normOK_sound _ t3) (by linarith) (by linarith)
      ((Kmax : ℝ) + C1) ?_ (by exact_mod_cast hlast) hHr
    rcases tail with t | t <;> linarith
  · push_neg at tail
    obtain ⟨tL, tR⟩ := tail
    obtain ⟨a, ha, haL, haU⟩ := cover_aux Ktail C1 kL (by simpa using hne) hL (by simpa [Kmax] using tL)
    obtain ⟨b, hb, hbL, hbU⟩ := cover_aux Ktail C1 kR (by simpa using hne) hR (by simpa [Kmax] using tR)
    obtain ⟨e, he, e1, e2, e3, e4⟩ := hcov a ha b hb
    have hk := List.all_eq_true.1 hbox e he
    rw [← e1] at haL
    rw [← e2] at haU
    rw [← e3] at hbL
    rw [← e4] at hbU
    cases hkind : e.kind with
    | empty =>
      simp only [kindOK, hkind, Bool.and_eq_true, decide_eq_true_eq] at hk
      obtain ⟨⟨⟨⟨hneg, hl1⟩, hl2⟩, _⟩, _⟩ := hk
      have hneg' : (e.u1 : ℝ) * e.u2 - 1 - C2 * (e.u1 + e.u2) < 0 := by exact_mod_cast hneg
      have hl1' : (C1 : ℝ) ≤ e.l1 := by exact_mod_cast hl1
      have hl2' : (C1 : ℝ) ≤ e.l2 := by exact_mod_cast hl2
      exfalso
      nlinarith [mul_le_mul_of_nonneg_right (sub_nonneg.2 haU) (by linarith : (0 : ℝ) ≤ e.u2 - C2),
        mul_le_mul_of_nonneg_left (sub_nonneg.2 hbU) (by linarith : (0 : ℝ) ≤ kL - C2),
        mul_nonneg (sub_nonneg.2 haU) (by linarith : (0 : ℝ) ≤ e.u2 - C2),
        mul_nonneg (sub_nonneg.2 hbU) (by linarith : (0 : ℝ) ≤ kL - C2)]
    | triv =>
      simp only [kindOK, hkind, Bool.and_eq_true, decide_eq_true_eq] at hk
      obtain ⟨⟨hz2, _⟩, _⟩ := hk
      exact triv_bound p.1 (castQ p.2) kL kR z hz (triv_value p hp kL kR z) (normOK_sound _ t0)
        (normOK_sound _ t1) (normOK_sound _ t2) (normOK_sound _ t3) (by linarith) (by linarith)
        ((e.l1 : ℝ) + e.l2) (by linarith) (by exact_mod_cast hz2) hHr
    | cert cs =>
      simp only [kindOK, hkind] at hk
      have hp1 : p.1 ∈ orders := by simp only [orders, List.mem_map]; exact ⟨p, hp, rfl⟩
      obtain ⟨c, _, hc⟩ := List.any_eq_true.1 (List.all_eq_true.1 hk p.1 hp1)
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hc
      obtain ⟨hco, hcert⟩ := hc
      rw [← hco] at hcert ⊢
      exact certOK_sound c.1 c.2 e.l1 e.u1 e.l2 e.u2 hcert kL kR haL haU hbL hbU z hz

theorem five_point_exclusion_of_check (hc : checkAll = true) (kL kR : ℝ)
    (hL : (C1 : ℝ) ≤ kL) (hR : (C1 : ℝ) ≤ kR) (hreg : (C2 : ℝ) * (kL + kR) ≤ kL * kR - 1)
    (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ) (hz : Dom (Hq : ℝ) z) :
    (Zq : ℝ) < chain o kL kR z := by
  simp only [checkAll, Bool.and_eq_true, decide_eq_true_eq] at hc
  obtain ⟨⟨⟨⟨⟨hcov, hbox⟩, htn⟩, hlast⟩, hne⟩, hH⟩ := hc
  exact five_point_exclusion_of_facts (coverOK_sound _ _ hcov) hbox htn hlast hne hH kL kR hL hR hreg
    o ho z hz

/-- The global finite check, run by the compiler. -/
theorem checkAll_true : checkAll = true := by native_decide

/-- **Outer-order exclusion** (analogue of Temerev–Doria Lemma A.8) for every triangle in the region. -/
theorem five_point_exclusion (kL kR : ℝ)
    (hL : (152 / 100 : ℝ) ≤ kL) (hR : (152 / 100 : ℝ) ≤ kR)
    (hreg : (69 / 100 : ℝ) * (kL + kR) ≤ kL * kR - 1)
    (o : Ord5) (ho : o ∈ orders) (z : Vars ℝ) (hz : Dom (95 / 100 : ℝ) z) :
    (229 / 100 : ℝ) < chain o kL kR z := by
  have := five_point_exclusion_of_check checkAll_true kL kR (by simpa [C1] using hL)
    (by simpa [C1] using hR) (by simpa [C2] using hreg) o ho z (by simpa [Hq] using hz)
  simpa [Zq] using this

end LIF
