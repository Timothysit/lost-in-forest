import LeanCert.Soundness

/-!
# The rational checker and its soundness
-/

namespace LIF

def Zq : ℚ := 229 / 100
def Hq : ℚ := 95 / 100
def C1 : ℚ := 152 / 100
def C2 : ℚ := 69 / 100

def castV (z : Vars ℚ) : Vars ℝ := ⟨z.xF, z.d, z.yB, z.yD, z.s, z.h⟩
def castP (q : ℚ × ℚ) : ℝ × ℝ := ((q.1 : ℝ), (q.2 : ℝ))
def castQ (q : Q4 ℚ) : Q4 ℝ := ⟨castP q.q0, castP q.q1, castP q.q2, castP q.q3⟩

theorem P_cast (kL kR : ℚ) (z : Vars ℚ) (l : Lbl) :
    (((P kL kR z l).1 : ℚ) : ℝ) = (P (kL : ℝ) (kR : ℝ) (castV z) l).1 ∧
    (((P kL kR z l).2 : ℚ) : ℝ) = (P (kL : ℝ) (kR : ℝ) (castV z) l).2 := by
  cases l <;> simp [P, castV]

theorem dotsum_cast (o : Ord5) (q : Q4 ℚ) (kL kR : ℚ) (z : Vars ℚ) :
    ((dotsum o q kL kR z : ℚ) : ℝ) = dotsum o (castQ q) (kL : ℝ) (kR : ℝ) (castV z) := by
  simp only [dotsum, term, castQ, castP]
  push_cast
  rw [(P_cast kL kR z o.l0).1, (P_cast kL kR z o.l0).2, (P_cast kL kR z o.l1).1,
    (P_cast kL kR z o.l1).2, (P_cast kL kR z o.l2).1, (P_cast kL kR z o.l2).2,
    (P_cast kL kR z o.l3).1, (P_cast kL kR z o.l3).2, (P_cast kL kR z o.l4).1,
    (P_cast kL kR z o.l4).2]

def normOK (q : ℚ × ℚ) : Bool := decide (q.1 ^ 2 + q.2 ^ 2 ≤ 1)

def cornerOK (o : Ord5) (q : Q4 ℚ) (kL kR : ℚ) : Bool :=
  decide (0 ≤ dotsum o q kL kR exF - dotsum o q kL kR z0) &&
  decide (0 ≤ dotsum o q kL kR ed - dotsum o q kL kR z0) &&
  decide (0 ≤ dotsum o q kL kR es - dotsum o q kL kR z0) &&
  decide (Zq < dotsum o q kL kR z0) &&
  decide (Zq < dotsum o q kL kR z0 + Hq * ((dotsum o q kL kR eh - dotsum o q kL kR z0)
      + min 0 (dotsum o q kL kR eyB - dotsum o q kL kR z0)
      + min 0 (dotsum o q kL kR eyD - dotsum o q kL kR z0)))

def certOK (o : Ord5) (q : Q4 ℚ) (l1 u1 l2 u2 : ℚ) : Bool :=
  normOK q.q0 && normOK q.q1 && normOK q.q2 && normOK q.q3 &&
  cornerOK o q l1 l2 && cornerOK o q l1 u2 && cornerOK o q u1 l2 && cornerOK o q u1 u2

theorem castV_units :
    castV (z0 : Vars ℚ) = z0 ∧ castV (exF : Vars ℚ) = exF ∧ castV (ed : Vars ℚ) = ed ∧
    castV (eyB : Vars ℚ) = eyB ∧ castV (eyD : Vars ℚ) = eyD ∧ castV (es : Vars ℚ) = es ∧
    castV (eh : Vars ℚ) = eh := by
  simp [castV, z0, exF, ed, eyB, eyD, es, eh]

theorem cornerOK_sound (o : Ord5) (q : Q4 ℚ) (kL kR : ℚ) (h : cornerOK o q kL kR = true)
    (z : Vars ℝ) (hz : Dom (Hq : ℝ) z) :
    (Zq : ℝ) < dotsum o (castQ q) (kL : ℝ) (kR : ℝ) z := by
  simp only [cornerOK, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨hrF, hrd⟩, hrs⟩, hg0⟩, htop⟩ := h
  obtain ⟨u0, u1, u2, u3, u4, u5, u6⟩ := castV_units
  have c : ∀ w : Vars ℚ, dotsum o (castQ q) (kL : ℝ) (kR : ℝ) (castV w) =
      ((dotsum o q kL kR w : ℚ) : ℝ) := fun w => (dotsum_cast o q kL kR w).symm
  rw [dotsum_z_affine]
  rw [← u0, ← u1, ← u2, ← u3, ← u4, ← u5, ← u6, c, c, c, c, c, c, c]
  apply dom_bound (Zq : ℝ) (Hq : ℝ) _ _ _ _ _ _ _ z hz
  · exact_mod_cast hrF
  · exact_mod_cast hrd
  · exact_mod_cast hrs
  · exact_mod_cast hg0
  · have := htop
    exact_mod_cast this

theorem normOK_sound (q : ℚ × ℚ) (h : normOK q = true) : unitQ (castP q) := by
  simp only [normOK, decide_eq_true_eq] at h
  simp only [unitQ, castP]
  exact_mod_cast h

/-- A certified box: the chain exceeds `Zq` for every `(kL, kR)` in the box and `z` in the domain. -/
theorem certOK_sound (o : Ord5) (q : Q4 ℚ) (l1 u1 l2 u2 : ℚ) (h : certOK o q l1 u1 l2 u2 = true)
    (kL kR : ℝ) (h1 : (l1 : ℝ) ≤ kL) (h2 : kL ≤ u1) (h3 : (l2 : ℝ) ≤ kR) (h4 : kR ≤ u2)
    (z : Vars ℝ) (hz : Dom (Hq : ℝ) z) :
    (Zq : ℝ) < chain o kL kR z := by
  simp only [certOK, Bool.and_eq_true] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨n0, n1⟩, n2⟩, n3⟩, k11⟩, k12⟩, k21⟩, k22⟩ := h
  refine lt_of_lt_of_le ?_ (dotsum_le_chain o (castQ q) kL kR z (normOK_sound _ n0)
    (normOK_sound _ n1) (normOK_sound _ n2) (normOK_sound _ n3))
  have a := dotsum_k_affine o (castQ q) kL kR z
  have a11 := dotsum_k_affine o (castQ q) (l1 : ℝ) (l2 : ℝ) z
  have a12 := dotsum_k_affine o (castQ q) (l1 : ℝ) (u2 : ℝ) z
  have a21 := dotsum_k_affine o (castQ q) (u1 : ℝ) (l2 : ℝ) z
  have a22 := dotsum_k_affine o (castQ q) (u1 : ℝ) (u2 : ℝ) z
  have b11 := cornerOK_sound o q l1 l2 k11 z hz
  have b12 := cornerOK_sound o q l1 u2 k12 z hz
  have b21 := cornerOK_sound o q u1 l2 k21 z hz
  have b22 := cornerOK_sound o q u1 u2 k22 z hz
  rw [a]
  rw [a11] at b11; rw [a12] at b12; rw [a21] at b21; rw [a22] at b22
  exact box_bound _ _ _ _ _ _ _ _ kL kR h1 h2 h3 h4 b11 b12 b21 b22

/-! ### Box data and the global check -/

inductive Kind
  | empty
  | triv
  | cert (cs : List (Ord5 × Q4 ℚ))

structure Box where
  l1 : ℚ
  u1 : ℚ
  l2 : ℚ
  u2 : ℚ
  kind : Kind

def kindOK (orders : List Ord5) (b : Box) : Bool :=
  match b.kind with
  | .empty => decide (b.u1 * b.u2 - 1 - C2 * (b.u1 + b.u2) < 0) && decide (C1 ≤ b.l1) && decide (C1 ≤ b.l2)
      && decide (b.l1 ≤ b.u1) && decide (b.l2 ≤ b.u2)
  | .triv => decide (Zq < (b.l1 + b.l2) * (1 - Hq)) && decide (0 ≤ b.l1) && decide (0 ≤ b.l2)
  | .cert cs => orders.all (fun o => cs.any (fun c => decide (c.1 = o) && certOK o c.2 b.l1 b.u1 b.l2 b.u2))

/-- consecutive intervals of a breakpoint list -/
def ivs (L : List ℚ) : List (ℚ × ℚ) := L.zip L.tail

def coverOK (L : List ℚ) (boxes : List Box) : Bool :=
  (ivs L).all fun a => (ivs L).all fun b =>
    boxes.any fun e => decide (e.l1 = a.1) && decide (e.u1 = a.2) && decide (e.l2 = b.1) && decide (e.u2 = b.2)

/-- The coverage property used by the main proof. -/
def CoverProp (L : List ℚ) (boxes : List Box) : Prop :=
  ∀ a ∈ ivs L, ∀ b ∈ ivs L, ∃ e ∈ boxes, e.l1 = a.1 ∧ e.u1 = a.2 ∧ e.l2 = b.1 ∧ e.u2 = b.2

theorem coverOK_sound (L : List ℚ) (boxes : List Box) (h : coverOK L boxes = true) :
    CoverProp L boxes := by
  intro a ha b hb
  have hab := List.all_eq_true.1 (List.all_eq_true.1 h a ha) b hb
  obtain ⟨e, he, hm⟩ := List.any_eq_true.1 hab
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hm
  obtain ⟨⟨⟨e1, e2⟩, e3⟩, e4⟩ := hm
  exact ⟨e, he, e1, e2, e3, e4⟩

/-- All (interval, interval) pairs, row-major. -/
def pairs (L : List ℚ) : List ((ℚ × ℚ) × (ℚ × ℚ)) := (ivs L).flatMap fun a => (ivs L).map fun b => (a, b)

def boxKey (e : Box) : (ℚ × ℚ) × (ℚ × ℚ) := ((e.l1, e.u1), (e.l2, e.u2))

/-- Cheap coverage check: the boxes are exactly the interval pairs, in row-major order. -/
def coverOK2 (L : List ℚ) (boxes : List Box) : Bool := decide (pairs L = boxes.map boxKey)

theorem coverOK2_sound (L : List ℚ) (boxes : List Box) (h : coverOK2 L boxes = true) :
    CoverProp L boxes := by
  intro a ha b hb
  simp only [coverOK2, decide_eq_true_eq] at h
  have hmem : (a, b) ∈ pairs L := by
    simp only [pairs, List.mem_flatMap, List.mem_map]
    exact ⟨a, ha, b, hb, rfl⟩
  rw [h, List.mem_map] at hmem
  obtain ⟨e, he, hk⟩ := hmem
  simp only [boxKey, Prod.mk.injEq] at hk
  obtain ⟨h1, h2⟩ := hk
  subst h1 h2
  exact ⟨e, he, rfl, rfl, rfl, rfl⟩

/-- Every point of `[a, last]` lies in a consecutive interval of `a :: L`. -/
theorem cover_aux : ∀ (L : List ℚ) (a : ℚ) (x : ℝ), L ≠ [] → (a : ℝ) ≤ x → x ≤ (L.getLastD a : ℝ) →
    ∃ p ∈ ivs (a :: L), (p.1 : ℝ) ≤ x ∧ x ≤ p.2
  | [], _, _, h, _, _ => absurd rfl h
  | b :: L, a, x, _, ha, hx => by
    by_cases hb : x ≤ (b : ℝ)
    · exact ⟨(a, b), by simp [ivs], ha, hb⟩
    · push_neg at hb
      cases L with
      | nil => simp at hx; linarith
      | cons c L =>
        rw [List.getLastD_cons] at hx
        obtain ⟨p, hp, h1, h2⟩ := cover_aux (c :: L) b x (List.cons_ne_nil _ _) hb.le hx
        refine ⟨p, ?_, h1, h2⟩
        simp only [ivs, List.tail_cons, List.zip_cons_cons, List.mem_cons] at hp ⊢
        exact Or.inr hp

end LIF
