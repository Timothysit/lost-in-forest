import LeanCert.Order

/-!
# Λ-configuration for standard paths (Lemma A.6′ of `proof_thin_triangles.md`)

Hull vertices `0, …, m` counterclockwise from the path's start; edge `e_g` joins `g` and `nxt m g`
(`e_m` joins `m` and `0`); `θ g` is its outward-normal angle, lifted so that vertex `k ≥ 1` has normal cone
`[θ (k-1), θ k]`. The exterior angle at the start, `θ 0 + 2π - θ m`, and at every other vertex,
`θ k - θ (k-1)`, is `< π`.

Frontier argument: while the unvisited vertices form the interval `[l, r]`, the quantity
`θ (l-1) + π - θ r` only increases. It is `< 0` at the start and `> 0` at the last vertex. At its first sign
change, the vertex just visited supports the antipode of the stationary frontier edge, and that edge is a gap whose
two ends are visited before and after it.
-/

namespace LIF

open Real

/-- The far endpoint of edge `e_g`. -/
def nxt (m g : ℕ) : ℕ := if g = m then 0 else g + 1

/-- Conclusion: a gap `e_g` with endpoints `F ≺ T`, and a vertex `M` visited strictly between them whose normal
cone contains the antipode of `e_g`'s normal (`θ g ± π`). -/
def LambdaConf (m : ℕ) (rest : List ℕ) (θ : ℕ → ℝ) : Prop :=
  ∃ g M F T : ℕ, 1 ≤ M ∧ g ≤ m ∧ ((F = g ∧ T = nxt m g) ∨ (F = nxt m g ∧ T = g)) ∧
    tm rest F < tm rest M ∧ tm rest M < tm rest T ∧
    ((θ (M - 1) ≤ θ g - π ∧ θ g - π ≤ θ M) ∨ (θ (M - 1) ≤ θ g + π ∧ θ g + π ≤ θ M))

variable {m : ℕ} {rest : List ℕ}

/-- Visiting times relative to a split `0 :: rest = pre ++ c :: post`. -/
theorem tm_split (hp : StdPath m rest) {pre post : List ℕ} {c : ℕ} (hw : 0 :: rest = pre ++ c :: post) :
    (∀ x ∈ pre, tm rest x < pre.length) ∧ tm rest c = pre.length ∧
      (∀ x ∈ post, pre.length < tm rest x) := by
  have hnd := hp.nodup
  rw [hw] at hnd
  obtain ⟨_, hnd2, hdisj⟩ := List.nodup_append.1 hnd
  refine ⟨fun x hx => ?_, ?_, fun x hx => ?_⟩
  · unfold tm; rw [hw, List.idxOf_append_of_mem hx]; exact List.idxOf_lt_length_of_mem hx
  · exact (idx_split hp.nodup hw).1
  · have hxp : x ∉ pre := fun h => hdisj x h x (List.mem_cons_of_mem _ hx) rfl
    have hxc : c ≠ x := by
      intro h; subst h; exact (List.nodup_cons.1 hnd2).1 hx
    unfold tm; rw [hw, List.idxOf_append_of_notMem hxp, List.idxOf_cons_ne _ hxc]; omega

/-- Elements of the path that are not in the current remaining set were visited earlier. -/
theorem mem_pre_of_not_mem (hp : StdPath m rest) {pre post : List ℕ} {c x : ℕ}
    (hw : 0 :: rest = pre ++ c :: post) (hx : x ≤ m) (hn : x ∉ c :: post) : x ∈ pre := by
  have := (hp.mem x).2 hx
  rw [hw] at this
  rcases List.mem_append.1 this with h | h
  · exact h
  · exact absurd h hn

theorem cross_aux (hp : StdPath m rest) (θ : ℕ → ℝ)
    (hturn : ∀ k, 1 ≤ k → k ≤ m → θ k - θ (k - 1) < π) :
    ∀ (post pre : List ℕ) (c l r : ℕ), 0 :: rest = pre ++ c :: post →
      (∀ x, x ∈ c :: post ↔ l ≤ x ∧ x ≤ r) → (c = l ∨ c = r) → 1 ≤ l → r ≤ m →
      θ (l - 1) + π < θ r → LambdaConf m rest θ := by
  intro post
  induction post with
  | nil =>
    intro pre c l r _ hS _ hl hr hf
    have hc := (hS c).1 (List.mem_singleton_self _)
    have hlc : l = c := List.mem_singleton.1 ((hS l).2 ⟨le_rfl, hc.1.trans hc.2⟩)
    have hrc : r = c := List.mem_singleton.1 ((hS r).2 ⟨hc.1.trans hc.2, le_rfl⟩)
    rw [hlc] at hl hf; rw [hrc] at hr hf
    have := hturn c hl hr
    linarith
  | cons d post' ih =>
    intro pre c l r hw hS hcend hl hr hf
    have hnd : (c :: d :: post').Nodup := by
      have := hp.nodup; rw [hw] at this; exact (List.nodup_append.1 this).2.1
    have hcn : c ∉ d :: post' := (List.nodup_cons.1 hnd).1
    have hmem : ∀ x, x ∈ d :: post' ↔ (l ≤ x ∧ x ≤ r) ∧ x ≠ c := by
      intro x; constructor
      · intro hx; exact ⟨(hS x).1 (List.mem_cons_of_mem _ hx), fun h => hcn (h ▸ hx)⟩
      · rintro ⟨hx, hxc⟩
        rcases List.mem_cons.1 ((hS x).2 hx) with h | h
        · exact absurd h hxc
        · exact h
    have hw' : 0 :: rest = (pre ++ [c]) ++ d :: post' := by rw [hw]; simp
    obtain ⟨l', r', hS', hd⟩ := suffix_ivl hp (pre ++ [c]) d post' hw'
    have hdm := (hS' d).1 (List.mem_cons_self ..)
    have hdmem := (hmem d).1 (List.mem_cons_self ..)
    obtain ⟨hpre, htc, hpost⟩ := tm_split hp hw
    rcases hcend with rfl | rfl
    · -- `c = l` was visited: the remaining interval becomes `[l+1, r]`
      have key : ∀ x, (l' ≤ x ∧ x ≤ r') ↔ (c + 1 ≤ x ∧ x ≤ r) := by
        intro x; rw [← hS', hmem]; omega
      have e1 : l' = c + 1 := by
        have h1 := (key l').1 ⟨le_rfl, by omega⟩
        have h2 := (key (c + 1)).2 ⟨le_rfl, by omega⟩
        omega
      have e2 : r' = r := by
        have h1 := (key r').1 ⟨by omega, le_rfl⟩
        have h2 := (key r).2 ⟨by omega, le_rfl⟩
        omega
      subst e1; subst e2
      by_cases hf' : θ (c + 1 - 1) + π < θ r'
      · exact ih (pre ++ [c]) d (c + 1) r' hw' hS' hd (by omega) hr hf'
      · -- crossing: vertex `c` supports the antipode of the lower frontier edge `e_r`
        push_neg at hf'
        simp only [Nat.add_sub_cancel] at hf'
        have hrpost : r' ∈ d :: post' := (hmem r').2 ⟨⟨by omega, le_rfl⟩, by omega⟩
        refine ⟨r', c, nxt m r', r', by omega, hr, Or.inr ⟨rfl, rfl⟩, ?_, ?_, Or.inl ⟨by linarith, by linarith⟩⟩
        · have hF : nxt m r' ∈ pre := by
            apply mem_pre_of_not_mem hp hw
            · unfold nxt; split_ifs <;> omega
            · intro h; have := (hS _).1 h; unfold nxt at this; split_ifs at this <;> omega
          rw [htc]; exact hpre _ hF
        · rw [htc]; exact hpost _ hrpost
    · -- `c = r` was visited: the remaining interval becomes `[l, r-1]`
      have key : ∀ x, (l' ≤ x ∧ x ≤ r') ↔ (l ≤ x ∧ x ≤ c - 1) := by
        intro x; rw [← hS', hmem]; omega
      have e1 : l' = l := by
        have h1 := (key l').1 ⟨le_rfl, by omega⟩
        have h2 := (key l).2 ⟨le_rfl, by omega⟩
        omega
      have e2 : r' = c - 1 := by
        have h1 := (key r').1 ⟨by omega, le_rfl⟩
        have h2 := (key (c - 1)).2 ⟨by omega, le_rfl⟩
        omega
      subst e1; subst e2
      by_cases hf' : θ (l' - 1) + π < θ (c - 1)
      · exact ih (pre ++ [c]) d l' (c - 1) hw' hS' hd hl (by omega) hf'
      · -- crossing: vertex `c` supports the antipode of the upper frontier edge `e_{l-1}`
        push_neg at hf'
        have hlpost : l' ∈ d :: post' := (hmem l').2 ⟨⟨le_rfl, by omega⟩, by omega⟩
        have hnxt : nxt m (l' - 1) = l' := by unfold nxt; split_ifs <;> omega
        refine ⟨l' - 1, c, l' - 1, l', by omega, by omega, Or.inl ⟨rfl, hnxt.symm⟩, ?_, ?_,
          Or.inr ⟨by linarith, by linarith⟩⟩
        · have hF : l' - 1 ∈ pre := by
            apply mem_pre_of_not_mem hp hw (by omega)
            intro h; have := (hS _).1 h; omega
          rw [htc]; exact hpre _ hF
        · rw [htc]; exact hpost _ hlpost

/-- **Λ-configuration theorem for standard paths** (Lemma A.6′). -/
theorem lambda_configuration (hp : StdPath m rest) (hm : 1 ≤ m) (θ : ℕ → ℝ)
    (hstart : θ 0 + π < θ m) (hturn : ∀ k, 1 ≤ k → k ≤ m → θ k - θ (k - 1) < π) :
    LambdaConf m rest θ := by
  cases rest with
  | nil => have := (hp.mem m).2 le_rfl; simp at this; omega
  | cons c post =>
    have hw : 0 :: c :: post = [0] ++ c :: post := rfl
    have hnd := hp.nodup
    have h0 : (0 : ℕ) ∉ c :: post := (List.nodup_cons.1 hnd).1
    have hS : ∀ x, x ∈ c :: post ↔ 1 ≤ x ∧ x ≤ m := by
      intro x; constructor
      · intro hx
        have := (hp.mem x).1 (List.mem_cons_of_mem _ hx)
        have : x ≠ 0 := fun h => h0 (h ▸ hx)
        omega
      · rintro ⟨h1, h2⟩
        rcases List.mem_cons.1 ((hp.mem x).2 h2) with h | h
        · omega
        · exact h
    obtain ⟨l', r', hS', hd⟩ := suffix_ivl hp [0] c post hw
    have e1 : l' = 1 := by
      have a := (hS' l').2 ⟨le_rfl, by have := (hS' c).1 (List.mem_cons_self ..); omega⟩
      have b := (hS' 1).1 ((hS 1).2 ⟨le_rfl, hm⟩)
      have := (hS l').1 a; omega
    have e2 : r' = m := by
      have a := (hS' r').2 ⟨by have := (hS' c).1 (List.mem_cons_self ..); omega, le_rfl⟩
      have b := (hS' m).1 ((hS m).2 ⟨hm, le_rfl⟩)
      have := (hS r').1 a; omega
    rw [e1, e2] at hd
    exact cross_aux hp θ hturn post [0] c 1 m hw hS hd le_rfl le_rfl (by simpa using hstart)

end LIF
