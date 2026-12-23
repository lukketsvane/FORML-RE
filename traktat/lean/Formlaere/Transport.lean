import Formlaere.Choice

/-! Eit transportproblem der ingen kan sende til seg sjølv.
Reelle vekter og endeleg mange mottakarar. Eit inngrep tømmer
ein plass på diagonalen utan å fylle nokon tom plass der. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Transport
open Finset
variable {I : Type} [Fintype I]

structure Table (r c : I → ℝ) (X : I → I → ℝ) : Prop where
  nn : ∀ i j, 0 ≤ X i j
  rows : ∀ i, ∑ j, X i j = r i
  cols : ∀ j, ∑ i, X i j = c j

variable {r c : I → ℝ} {M : ℝ} {X : I → I → ℝ}

theorem first (hr : ∀ i, 0 ≤ r i) (hc : ∀ i, 0 ≤ c i)
    (rs : ∑ i, r i = M) (cs : ∑ i, c i = M) :
    ∃ X, Table r c X := by
  by_cases z : M = 0
  · have rz (i : I) := single_le_sum (f := r) (s := univ) (fun j _ => hr j) (mem_univ i)
    have cz (i : I) := single_le_sum (f := c) (s := univ) (fun j _ => hc j) (mem_univ i)
    refine ⟨fun _ _ => 0,fun _ _ => le_rfl,?_,?_⟩
    · exact fun i => by simp only [sum_const_zero]; linarith [hr i,rz i]
    · exact fun i => by simp only [sum_const_zero]; linarith [hc i,cz i]
  · have m : 0 ≤ M := rs ▸ sum_nonneg fun i _ => hr i
    have factor (f : I → ℝ) : ∑ i, f i / M = (∑ i, f i) / M := by
      simp only [div_eq_mul_inv,sum_mul]
    refine ⟨fun i j => r i * c j / M,fun i j => div_nonneg (mul_nonneg (hr i) (hc j)) m,?_,?_⟩
    · intro i
      rw [factor,← mul_sum,cs,mul_div_cancel_right₀ _ z]
    · intro j
      rw [factor,← sum_mul,rs,mul_div_cancel_left₀ _ z]

theorem exclusion (T : Table r c X) (rs : ∑ i, r i = M)
    (z : ∀ i, X i i = 0) (k : I) : r k + c k ≤ M := by
  classical
  have a : ∀ i, (if i = k then r i else 0) + X i k ≤ r i := by
    intro i
    by_cases q : i = k
    · simp [q,z]
    · simp only [if_neg q,zero_add]
      exact (single_le_sum (f := X i) (s := univ) (fun _ _ => T.nn _ _) (mem_univ k)).trans_eq (T.rows i)
  have b := sum_le_sum (s := univ) fun i _ => a i
  simpa [sum_add_distrib,T.cols,rs] using b

variable [DecidableEq I]

def move (r c : I → ℝ) (M : ℝ) (k : I) (a : ℝ)
    (X : I → I → ℝ) (i j : I) :=
  (1-a)*X i j + a*((if i=k then c j else 0) + (if j=k then r i else 0)
    - (if i=k then if j=k then M else 0 else 0))

theorem move_row (T : Table r c X) (cs : ∑ i, c i = M)
    (k : I) (a : ℝ) (i : I) : ∑ j, move r c M k a X i j = r i := by
  by_cases ik : i = k
  · subst i
    simp [move,sum_sub_distrib,sum_add_distrib,← mul_sum,cs,T.rows]
    ring
  · simp [move,ik,sum_add_distrib,← mul_sum,T.rows]
    ring

theorem move_col (T : Table r c X) (rs : ∑ i, r i = M)
    (k : I) (a : ℝ) (j : I) : ∑ i, move r c M k a X i j = c j := by
  by_cases jk : j = k
  · subst j
    simp [move,sum_sub_distrib,sum_add_distrib,← mul_sum,rs,T.cols]
    ring
  · simp [move,jk,sum_add_distrib,← mul_sum,T.cols]
    ring

theorem empty_spot (hr : ∀ i, 0 ≤ r i) (hc : ∀ i, 0 ≤ c i)
    (rs : ∑ i, r i = M) (cs : ∑ i, c i = M)
    (b : ∀ i, r i + c i ≤ M) (T : Table r c X) (k : I) :
    ∃ Y, Table r c Y ∧ Y k k = 0 ∧ ∀ i, X i i = 0 → Y i i = 0 := by
  rcases (T.nn k k).eq_or_lt with q|q
  · exact ⟨X,T,q.symm,fun _ h => h⟩
  let d := X k k + M - r k - c k
  let a := X k k / d
  have low : X k k ≤ d := by unfold d; linarith [b k]
  have pos := q.trans_le low
  have nn : 0 ≤ a := (div_pos q pos).le
  have cap : a ≤ 1 := (div_le_one pos).mpr low
  have stop : move r c M k a X k k = 0 := by
    have e : a*d = X k k := div_mul_cancel₀ _ pos.ne'
    unfold d at e
    simp only [move,if_true]
    nlinarith
  refine ⟨move r c M k a X,⟨?_,move_row T cs k a,move_col T rs k a⟩,stop,?_⟩
  · intro i j
    by_cases ik : i = k
    · subst i
      by_cases jk : j = k
      · subst j; exact stop.ge
      · simp only [move,if_true,if_neg jk,add_zero,sub_zero]
        exact add_nonneg (mul_nonneg (sub_nonneg.mpr cap) (T.nn _ _)) (mul_nonneg nn (hc _))
    · simp only [move,if_neg ik,zero_add,sub_zero]
      exact add_nonneg (mul_nonneg (sub_nonneg.mpr cap) (T.nn _ _))
        (mul_nonneg nn (by split; exact hr _; exact le_rfl))
  · intro i e
    by_cases ik : i = k
    · subst i; exact stop
    · simp [move,ik,e]

omit [DecidableEq I] in
--@ 6.7045 6.7046 | P | Skal ingen sende til seg sjølv, må det ein sender og tek imot til saman vere høgst det alle sender. Med like store totalar er desse grensene òg nok.
theorem off_diagonal (hr : ∀ i, 0 ≤ r i) (hc : ∀ i, 0 ≤ c i)
    (rs : ∑ i, r i = M) (cs : ∑ i, c i = M) :
    (∃ X, Table r c X ∧ ∀ i, X i i = 0) ↔ ∀ i, r i + c i ≤ M := by
  classical
  constructor
  · rintro ⟨X,T,z⟩
    exact exclusion T rs z
  intro b
  have sweep (s : Finset I) : ∃ X, Table r c X ∧ ∀ i ∈ s, X i i = 0 := by
    induction s using Finset.induction_on with
    | empty =>
      obtain ⟨X,T⟩ := first hr hc rs cs
      exact ⟨X,T,by simp⟩
    | @insert k s _ ih =>
      obtain ⟨X,T,z⟩ := ih
      obtain ⟨Y,U,e,old⟩ := empty_spot hr hc rs cs b T k
      refine ⟨Y,U,?_⟩
      intro i hi
      rcases mem_insert.mp hi with rfl|t
      · exact e
      · exact old i (z i t)
  obtain ⟨X,T,z⟩ := sweep univ
  exact ⟨X,T,fun i => z i (mem_univ i)⟩

end Transport
end Formlaere
