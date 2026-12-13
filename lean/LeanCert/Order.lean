import Mathlib

/-!
# Order-theoretic lemmas of the rigidity argument

Combinatorial cores of Temerev–Doria Lemma A.2 (endpoint peeling) and Lemma A.9 (anchored sweep),
as used in §6 of `proof_thin_triangles.md`.

## Endpoint peeling
Hull vertices are labelled by natural numbers in their (counterclockwise) boundary order. Two chords
`{a, b}`, `{u, v}` of a strictly convex polygon with four distinct endpoints cross iff their endpoints
alternate around the boundary, i.e. iff exactly one of `u, v` lies strictly between `min a b` and
`max a b`. A standard path is simple, so it has no crossing pair of non-adjacent edges.

Conclusion: every step of the path joins two vertices that are cyclically adjacent among the vertices not
yet visited (the deque order).
-/

namespace LIF

/-- `u` lies strictly inside the arc between `a` and `b` (linear representation of the cycle). -/
def Inside (a b u : ℕ) : Prop := min a b < u ∧ u < max a b

/-- Chords `{a,b}` and `{u,v}` alternate (cross). -/
def Cross (a b u v : ℕ) : Prop := ¬ (Inside a b u ↔ Inside a b v)

/-- No edge crosses a non-adjacent later edge. Recursive form: the first edge `(a, b)` crosses no edge of
`rest`, and the tail is non-crossing. -/
def NC : List ℕ → Prop
  | a :: b :: rest => (∀ p ∈ rest.zip rest.tail, ¬ Cross a b p.1 p.2) ∧ NC (b :: rest)
  | _ => True

/-- `a, b` are cyclically adjacent in the finite set `S` (one of the two open arcs is empty). -/
def Adj (S : List ℕ) (a b : ℕ) : Prop :=
  (∀ x ∈ S, ¬ Inside a b x) ∨ (∀ x ∈ S, x ≠ a → x ≠ b → Inside a b x)

/-- Discrete intermediate value theorem on lists. -/
theorem exists_switch {p : ℕ → Prop} [DecidablePred p] :
    ∀ L : List ℕ, (∃ x ∈ L, p x) → (∃ y ∈ L, ¬ p y) → ∃ q ∈ L.zip L.tail, ¬ (p q.1 ↔ p q.2)
  | [], ⟨x, hx, _⟩, _ => absurd hx (List.not_mem_nil)
  | [c], ⟨x, hx, hpx⟩, ⟨y, hy, hpy⟩ => by
    simp at hx hy; subst hx; subst hy; exact absurd hpx hpy
  | c :: d :: L, hx, hy => by
    by_cases h : (p c ↔ p d)
    · -- the switch happens in the tail `d :: L`
      have hx' : ∃ x ∈ d :: L, p x := by
        obtain ⟨x, hx, hpx⟩ := hx
        rcases List.mem_cons.1 hx with rfl | hx
        · exact ⟨d, List.mem_cons_self .., h.1 hpx⟩
        · exact ⟨x, hx, hpx⟩
      have hy' : ∃ y ∈ d :: L, ¬ p y := by
        obtain ⟨y, hy, hpy⟩ := hy
        rcases List.mem_cons.1 hy with rfl | hy
        · exact ⟨d, List.mem_cons_self .., fun hd => hpy (h.2 hd)⟩
        · exact ⟨y, hy, hpy⟩
      obtain ⟨q, hq, hq'⟩ := exists_switch (d :: L) hx' hy'
      exact ⟨q, by simp only [List.tail_cons, List.zip_cons_cons, List.mem_cons]; exact Or.inr hq, hq'⟩
    · exact ⟨(c, d), by simp, h⟩

/-- **First edge lemma** (T–D Lemma A.2, first step): in a non-crossing Hamiltonian path through
distinct boundary vertices, the first two vertices are cyclically adjacent. -/
theorem first_edge_adj (a b : ℕ) (rest : List ℕ) (hnd : (a :: b :: rest).Nodup)
    (hnc : NC (a :: b :: rest)) : Adj (a :: b :: rest) a b := by
  classical
  by_contra hnot
  simp only [Adj, not_or, not_forall, exists_prop, not_not] at hnot
  obtain ⟨⟨x, hxS, hxin⟩, ⟨y, hyS, hya, hyb, hyout⟩⟩ := hnot
  -- x and y are in `rest`
  have hab : a ≠ b := by
    intro h; subst h; simp at hnd
  have hx : x ∈ rest := by
    rcases List.mem_cons.1 hxS with rfl | hxS
    · simp [Inside] at hxin; omega
    rcases List.mem_cons.1 hxS with rfl | hxS
    · simp [Inside] at hxin; omega
    exact hxS
  have hy : y ∈ rest := by
    rcases List.mem_cons.1 hyS with rfl | hyS
    · exact absurd rfl hya
    rcases List.mem_cons.1 hyS with rfl | hyS
    · exact absurd rfl hyb
    exact hyS
  obtain ⟨q, hq, hsw⟩ := exists_switch (p := Inside a b) rest ⟨x, hx, hxin⟩ ⟨y, hy, hyout⟩
  exact hnc.1 q hq hsw

/-- Non-crossing is inherited by the tail. -/
theorem NC.tail {a : ℕ} {L : List ℕ} (h : NC (a :: L)) : NC L := by
  cases L with
  | nil => trivial
  | cons b rest => exact h.2

/-- **Deque order** (T–D Lemma A.2): every step of a non-crossing Hamiltonian path joins two vertices that
are cyclically adjacent among the vertices not yet visited. -/
theorem every_step_adj : ∀ (L : List ℕ), L.Nodup → NC L →
    ∀ (pre : List ℕ) (c d : ℕ) (post : List ℕ), L = pre ++ c :: d :: post → Adj (c :: d :: post) c d
  | L, hnd, hnc, [], c, d, post, h => by
    subst h; exact first_edge_adj c d post hnd hnc
  | L, hnd, hnc, e :: pre, c, d, post, h => by
    subst h
    have hnd' : (pre ++ c :: d :: post).Nodup := (List.nodup_cons.1 hnd).2
    exact every_step_adj (pre ++ c :: d :: post) hnd' (NC.tail hnc) pre c d post rfl

/-!
## Anchored sweep (T–D Lemma A.9)

Positions `0 … m` along the complementary hull chain from `F` (position 0) to `T` (position m), temporal ranks
`t`, three phases `F ↘ tmin ↗ tmax ↘ T` with phase changes at `L ≤ H`, and anchors `z1 ≤ zM ≤ z2` with
`t F < t z1`, `t z2 < t T`.
-/

section Sweep
variable {α : Type*} [LinearOrder α] (t : ℕ → α) (m L H z1 zM z2 : ℕ)

structure ThreePhase : Prop where
  hLH : L ≤ H
  hHm : H ≤ m
  dec1 : ∀ x y, x ≤ y → y ≤ L → t y ≤ t x
  inc : ∀ x y, L ≤ x → x ≤ y → y ≤ H → t x ≤ t y
  dec2 : ∀ x y, H ≤ x → x ≤ y → y ≤ m → t y ≤ t x

structure Anchors : Prop where
  h1 : z1 ≤ zM
  h2 : zM ≤ z2
  h3 : z2 ≤ m
  hF : t 0 < t z1
  hT : t z2 < t m

variable {t m L H z1 zM z2}

/-- Both anchors lie strictly inside the increasing phase. -/
theorem anchors_central (P : ThreePhase t m L H) (A : Anchors t m z1 zM z2) : L < z1 ∧ z2 < H := by
  constructor
  · by_contra h; push_neg at h
    exact absurd (P.dec1 0 z1 (Nat.zero_le _) h) (not_le.2 A.hF)
  · by_contra h; push_neg at h
    exact absurd (P.dec2 z2 m h A.h3 le_rfl) (not_le.2 A.hT)

/-- Early out-of-order contacts (`t x ≤ t F`, before `z1`) form one prefix. -/
theorem prefix_closed (P : ThreePhase t m L H) (A : Anchors t m z1 zM z2) (x x' : ℕ)
    (hx' : x' ≤ x) (hx : x ≤ z1) (htx : t x ≤ t 0) : t x' ≤ t 0 := by
  obtain ⟨hL, hH⟩ := anchors_central P A
  by_cases h : x' ≤ L
  · exact P.dec1 0 x' (Nat.zero_le _) h
  · push_neg at h
    have : t x' ≤ t x := P.inc x' x h.le hx' (by have := A.h1; have := A.h2; omega)
    exact this.trans htx

/-- Late out-of-order contacts (`t x ≥ t T`, after `z2`) form one suffix. -/
theorem suffix_closed (P : ThreePhase t m L H) (A : Anchors t m z1 zM z2) (x x' : ℕ)
    (hx : z2 ≤ x) (hxx' : x ≤ x') (hx'm : x' ≤ m) (htx : t m ≤ t x) : t m ≤ t x' := by
  obtain ⟨hL, hH⟩ := anchors_central P A
  by_cases h : H ≤ x'
  · exact P.dec2 x' m h hx'm le_rfl
  · push_neg at h
    have : t x ≤ t x' := P.inc x x' (by have := A.h1; have := A.h2; omega) hxx' h.le
    exact htx.trans this

/-- Every remaining contact lies in the increasing phase, so remaining contacts occur in weak fan order. -/
theorem remaining_central (P : ThreePhase t m L H) (A : Anchors t m z1 zM z2) (x : ℕ) (hxm : x ≤ m)
    (hpre : ¬ (x ≤ z1 ∧ t x ≤ t 0)) (hsuf : ¬ (z2 ≤ x ∧ t m ≤ t x)) : L ≤ x ∧ x ≤ H := by
  obtain ⟨hL, hH⟩ := anchors_central P A
  constructor
  · by_contra h; push_neg at h
    exact hpre ⟨by omega, P.dec1 0 x (Nat.zero_le _) h.le⟩
  · by_contra h; push_neg at h
    exact hsuf ⟨by omega, P.dec2 x m h.le hxm le_rfl⟩

/-- Weak fan order on the remaining contacts. -/
theorem remaining_ordered (P : ThreePhase t m L H) (A : Anchors t m z1 zM z2) (x y : ℕ) (hxy : x ≤ y)
    (hym : y ≤ m)
    (hpx : ¬ (x ≤ z1 ∧ t x ≤ t 0)) (hsx : ¬ (z2 ≤ x ∧ t m ≤ t x))
    (hpy : ¬ (y ≤ z1 ∧ t y ≤ t 0)) (hsy : ¬ (z2 ≤ y ∧ t m ≤ t y)) : t x ≤ t y := by
  obtain ⟨hx1, _⟩ := remaining_central P A x (hxy.trans hym) hpx hsx
  obtain ⟨_, hy2⟩ := remaining_central P A y hym hpy hsy
  exact P.inc x y hx1 hxy hy2

end Sweep

/-!
## From the deque order to the three phases (T–D (A.15))

Label the hull vertices `0, 1, …, m` counterclockwise starting from the path's initial vertex. Then every
remaining set is an interval whose current vertex is an endpoint. Hence no vertex is visited before both of its
neighbours on either side (no valley), so the visiting times are unimodal. Cutting the cycle at the gap, with `F`
the earlier gap endpoint, gives the three phases `F ↘ tmin ↗ tmax ↘ T`.
-/

theorem inside_of_lt {a b x : ℕ} (h : a < b) : Inside a b x ↔ a < x ∧ x < b := by
  simp [Inside, min_eq_left h.le, max_eq_right h.le]

theorem inside_of_gt {a b x : ℕ} (h : b < a) : Inside a b x ↔ b < x ∧ x < a := by
  simp [Inside, min_eq_right h.le, max_eq_left h.le]

/-- `S` is the integer interval `[l, r]` and `c` is one of its endpoints. -/
def IvlHead (S : List ℕ) (c : ℕ) : Prop :=
  ∃ l r, (∀ x, x ∈ S ↔ l ≤ x ∧ x ≤ r) ∧ (c = l ∨ c = r)

theorem step_ivl (b c : ℕ) (post : List ℕ) (hnd : (b :: c :: post).Nodup)
    (hI : IvlHead (b :: c :: post) b) (hA : Adj (b :: c :: post) b c) : IvlHead (c :: post) c := by
  obtain ⟨l, r, hS, hb⟩ := hI
  have hbS : b ∉ c :: post := (List.nodup_cons.1 hnd).1
  have hc := (hS c).1 (by simp)
  have hcb : c ≠ b := fun h => hbS (h ▸ List.mem_cons_self ..)
  have hmem : ∀ x, x ∈ c :: post ↔ (l ≤ x ∧ x ≤ r) ∧ x ≠ b := by
    intro x; constructor
    · intro hx; exact ⟨(hS x).1 (List.mem_cons_of_mem _ hx), fun h => hbS (h ▸ hx)⟩
    · rintro ⟨hx, hxb⟩
      rcases List.mem_cons.1 ((hS x).2 hx) with h | h
      · exact absurd h hxb
      · exact h
  rcases hb with rfl | rfl
  · -- `b = l`: the remaining set is `[b+1, r]`
    have hbc : b < c := by omega
    refine ⟨b + 1, r, fun x => by rw [hmem]; omega, ?_⟩
    rcases hA with h | h
    · left
      by_contra hne
      exact h (b + 1) ((hS _).2 ⟨by omega, by omega⟩) ((inside_of_lt hbc).2 ⟨by omega, by omega⟩)
    · right
      by_contra hne
      have := (inside_of_lt hbc).1 (h r ((hS r).2 ⟨by omega, le_rfl⟩) (by omega) (Ne.symm hne))
      omega
  · -- `b = r`: the remaining set is `[l, b-1]`
    have hcb' : c < b := by omega
    refine ⟨l, b - 1, fun x => by rw [hmem]; omega, ?_⟩
    rcases hA with h | h
    · right
      by_contra hne
      exact h (b - 1) ((hS _).2 ⟨by omega, by omega⟩) ((inside_of_gt hcb').2 ⟨by omega, by omega⟩)
    · left
      by_contra hne
      have := (inside_of_gt hcb').1 (h l ((hS l).2 ⟨le_rfl, by omega⟩) (by omega) (Ne.symm hne))
      omega

section Path
variable (m : ℕ) (rest : List ℕ)

/-- Hypotheses on a standard path: it starts at label `0`, visits every label `0..m` exactly once, and is
non-crossing. -/
structure StdPath : Prop where
  nodup : (0 :: rest).Nodup
  nc : NC (0 :: rest)
  mem : ∀ x, x ∈ (0 :: rest) ↔ x ≤ m

variable {m rest}

theorem suffix_ivl (hp : StdPath m rest) :
    ∀ (pre : List ℕ) (c : ℕ) (post : List ℕ), 0 :: rest = pre ++ c :: post → IvlHead (c :: post) c := by
  intro pre
  induction pre using List.reverseRecOn with
  | nil =>
    intro c post h
    simp only [List.nil_append] at h
    rw [← h]
    obtain ⟨hc, -⟩ := List.cons.inj h
    exact ⟨0, m, fun x => by rw [hp.mem x]; omega, Or.inl hc.symm⟩
  | append_singleton pre' b ih =>
    intro c post h
    rw [List.append_assoc, List.singleton_append] at h
    have hI := ih b (c :: post) h
    have hA := every_step_adj _ hp.nodup hp.nc pre' b c post h
    have hnd : (b :: c :: post).Nodup := by
      have := hp.nodup; rw [h] at this; exact (List.nodup_append.1 this).2.1
    exact step_ivl b c post hnd hI hA

/-- Visiting time of a label. -/
def tm (rest : List ℕ) (x : ℕ) : ℕ := (0 :: rest).idxOf x

theorem idx_split {w pre post : List ℕ} {y : ℕ} (hnd : w.Nodup) (hw : w = pre ++ y :: post) :
    w.idxOf y = pre.length ∧ ∀ x ∈ w, pre.length < w.idxOf x → x ∈ post := by
  have hy : y ∉ pre := by
    intro h; rw [hw] at hnd
    exact (List.nodup_append.1 hnd).2.2 y h y (List.mem_cons_self ..) rfl
  refine ⟨by rw [hw, List.idxOf_append_of_notMem hy]; simp, ?_⟩
  intro x hx hlt
  by_cases hxp : x ∈ pre
  · rw [hw, List.idxOf_append_of_mem hxp] at hlt
    exact absurd (List.idxOf_lt_length_of_mem hxp) (by omega)
  · have hx' : x ∈ y :: post := by
      rw [hw] at hx; rcases List.mem_append.1 hx with h | h
      · exact absurd h hxp
      · exact h
    rcases List.mem_cons.1 hx' with rfl | h
    · rw [hw, List.idxOf_append_of_notMem hy] at hlt; simp at hlt
    · exact h

/-- **No valley**: no label is visited before both of its neighbours on either side. -/
theorem no_valley (hp : StdPath m rest) (x y z : ℕ) (hxy : x < y) (hyz : y < z) (hz : z ≤ m) :
    ¬ (tm rest y < tm rest x ∧ tm rest y < tm rest z) := by
  rintro ⟨h1, h2⟩
  have hy : y ∈ 0 :: rest := (hp.mem y).2 (by omega)
  obtain ⟨pre, post, hw⟩ := List.append_of_mem hy
  obtain ⟨hidx, hafter⟩ := idx_split hp.nodup hw
  have hx : x ∈ post := hafter x ((hp.mem x).2 (by omega)) (by unfold tm at h1; omega)
  have hz' : z ∈ post := hafter z ((hp.mem z).2 hz) (by unfold tm at h2; omega)
  obtain ⟨l, r, hS, hyl⟩ := suffix_ivl hp pre y post hw
  have := (hS x).1 (List.mem_cons_of_mem _ hx)
  have := (hS z).1 (List.mem_cons_of_mem _ hz')
  omega

/-- **Unimodality**: the visiting times increase up to a peak `j` and then decrease. -/
theorem unimodal (hp : StdPath m rest) :
    ∃ j ≤ m, (∀ a b, a ≤ b → b ≤ j → tm rest a ≤ tm rest b) ∧
      (∀ a b, j ≤ a → a ≤ b → b ≤ m → tm rest b ≤ tm rest a) := by
  obtain ⟨j, hj, hmax⟩ := Finset.exists_max_image (Finset.range (m + 1)) (tm rest) ⟨0, by simp⟩
  simp only [Finset.mem_range] at hj hmax
  refine ⟨j, by omega, ?_, ?_⟩
  · intro a b hab hbj
    by_contra h; push_neg at h
    rcases Nat.lt_or_ge a b with hlt | hge
    · rcases Nat.lt_or_ge b j with hbj' | hbj'
      · exact no_valley hp a b j hlt hbj' (by omega) ⟨h, lt_of_lt_of_le h (hmax a (by omega))⟩
      · have : b = j := by omega
        subst this; exact absurd (hmax a (by omega)) (not_le.2 h)
    · have : a = b := by omega
      subst this; exact lt_irrefl _ h
  · intro a b hja hab hbm
    by_contra h; push_neg at h
    rcases Nat.lt_or_ge a b with hlt | hge
    · rcases Nat.lt_or_ge j a with hja' | hja'
      · exact no_valley hp j a b hja' hlt hbm ⟨lt_of_lt_of_le h (hmax b (by omega)), h⟩
      · have : a = j := by omega
        subst this; exact absurd (hmax b (by omega)) (not_le.2 h)
    · have : a = b := by omega
      subst this; exact lt_irrefl _ h

theorem tm_zero_min (x : ℕ) : tm rest 0 ≤ tm rest x := by simp [tm]

end Path

/-! ### Cutting at the gap: the three cases -/

section Cut
variable {α : Type*} [LinearOrder α] {t : ℕ → α} {n j : ℕ}

/-- Gap `(g, g+1)` on the increasing branch (`g + 1 ≤ j`): `F = g`, `T = g + 1`, and the complementary chain
runs `g, g-1, …, 0, n-1, …, g+1`. -/
theorem threePhase_inc_gap (g : ℕ) (incr : ∀ a b, a ≤ b → b ≤ j → t a ≤ t b)
    (decr : ∀ a b, j ≤ a → a ≤ b → b ≤ n - 1 → t b ≤ t a) (t0 : ∀ a, t 0 ≤ t a)
    (hg : g + 1 ≤ j) (hj : j ≤ n - 1) :
    ThreePhase (fun p => t (if p ≤ g then g - p else n + g - p)) (n - 1) g (n + g - j) where
  hLH := by omega
  hHm := by omega
  dec1 x y hxy hy := by
    simp only [if_pos (show x ≤ g by omega), if_pos hy]
    exact incr _ _ (by omega) (by omega)
  inc x y hx hxy hy := by
    by_cases hxg : x ≤ g
    · have : x = g := by omega
      subst this; simp only [le_refl, if_true, Nat.sub_self]; exact t0 _
    · simp only [if_neg hxg, if_neg (show ¬ y ≤ g by omega)]
      exact decr _ _ (by omega) (by omega) (by omega)
  dec2 x y hx hxy hy := by
    simp only [if_neg (show ¬ x ≤ g by omega), if_neg (show ¬ y ≤ g by omega)]
    exact incr _ _ (by omega) (by omega)

/-- Gap `(g, g+1)` on the decreasing branch (`j ≤ g`): `F = g + 1`, `T = g`, and the complementary chain runs
`g+1, …, n-1, 0, 1, …, g`. -/
theorem threePhase_dec_gap (g : ℕ) (incr : ∀ a b, a ≤ b → b ≤ j → t a ≤ t b)
    (decr : ∀ a b, j ≤ a → a ≤ b → b ≤ n - 1 → t b ≤ t a) (t0 : ∀ a, t 0 ≤ t a)
    (hg : j ≤ g) (hgn : g + 1 ≤ n - 1) :
    ThreePhase (fun p => t (if p ≤ n - 2 - g then g + 1 + p else p - (n - 1 - g))) (n - 1) (n - 1 - g)
      (n - 1 - g + j) where
  hLH := by omega
  hHm := by omega
  dec1 x y hxy hy := by
    by_cases hy' : y ≤ n - 2 - g
    · simp only [if_pos (show x ≤ n - 2 - g by omega), if_pos hy']
      exact decr _ _ (by omega) (by omega) (by omega)
    · have : y = n - 1 - g := by omega
      subst this
      simp only [if_neg hy', Nat.sub_self]
      exact t0 _
  inc x y hx hxy hy := by
    simp only [if_neg (show ¬ x ≤ n - 2 - g by omega), if_neg (show ¬ y ≤ n - 2 - g by omega)]
    exact incr _ _ (by omega) (by omega)
  dec2 x y hx hxy hy := by
    simp only [if_neg (show ¬ x ≤ n - 2 - g by omega), if_neg (show ¬ y ≤ n - 2 - g by omega)]
    exact decr _ _ (by omega) (by omega) (by omega)

/-- Gap `(n-1, 0)`: `F = 0`, `T = n - 1`, and the chain is `0, 1, …, n-1`. -/
theorem threePhase_wrap_gap (incr : ∀ a b, a ≤ b → b ≤ j → t a ≤ t b)
    (decr : ∀ a b, j ≤ a → a ≤ b → b ≤ n - 1 → t b ≤ t a) (hj : j ≤ n - 1) :
    ThreePhase t (n - 1) 0 j where
  hLH := Nat.zero_le _
  hHm := hj
  dec1 x y hxy hy := by
    have : x = 0 := by omega
    have : y = 0 := by omega
    subst_vars; exact le_rfl
  inc x y _ hxy hy := incr x y hxy hy
  dec2 x y hx hxy hy := decr x y hx hxy hy

end Cut

/-- **Three phases from a standard path** (T–D (A.15), all gap positions). Labels `0..m` start at the path's
initial vertex; whichever hull edge is the gap, the visiting times along the complementary chain from the
earlier gap endpoint `F` to the later one `T` are decreasing, then increasing, then decreasing. -/
theorem three_phase_of_path {m : ℕ} {rest : List ℕ} (hp : StdPath m rest) : ∃ j ≤ m,
    (∀ g, g + 1 ≤ j → ThreePhase (fun p => tm rest (if p ≤ g then g - p else (m + 1) + g - p))
        (m + 1 - 1) g ((m + 1) + g - j)) ∧
    (∀ g, j ≤ g → g + 1 ≤ m + 1 - 1 →
      ThreePhase (fun p => tm rest (if p ≤ (m + 1) - 2 - g then g + 1 + p else p - ((m + 1) - 1 - g)))
        (m + 1 - 1) ((m + 1) - 1 - g) ((m + 1) - 1 - g + j)) ∧
    ThreePhase (tm rest) (m + 1 - 1) 0 j := by
  obtain ⟨j, hjm, incr, decr⟩ := unimodal hp
  have decr' : ∀ a b, j ≤ a → a ≤ b → b ≤ m + 1 - 1 → tm rest b ≤ tm rest a :=
    fun a b h1 h2 h3 => decr a b h1 h2 (by omega)
  refine ⟨j, hjm, fun g hg => ?_, fun g hg hgn => ?_, ?_⟩
  · exact threePhase_inc_gap g incr decr' tm_zero_min hg (by omega)
  · exact threePhase_dec_gap g incr decr' tm_zero_min hg hgn
  · exact threePhase_wrap_gap incr decr' (by omega)

end LIF
