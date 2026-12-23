import Formlaere.Risk

/-! Eit kortare stykke av sannsynsaksen kan etterliknast ved å
omsetje begge endane av eit lengre stykke med den same regelen.
Når stykka er ulike, er tapet i skiljeevne strengt ved kvart n > 0. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc
variable {s t l u : ℝ} {n : ℕ}

def recode (a c : ℝ) (i : Bool) := if i then a+c else c
def wire (n : ℕ) (a c : ℝ) (xs ys : Fin n → Bool) :=
  ∏ k, law (recode a c (xs k)) (ys k)

structure Rates (a c : ℝ) : Prop where
  slope : 0 ≤ a
  base : 0 ≤ c
  total : a+c ≤ 1

variable {a c : ℝ}
theorem allowed (h : Rates a c) (i : Bool) : Prob (recode a c i) := by
  unfold recode
  obtain ⟨l,r,u⟩ := h
  split <;> exact ⟨by linarith, by linarith⟩

theorem channel (h : Rates a c) (n : ℕ) : Channel (wire n a c) := by
  constructor
  · intro xs ys
    exact Finset.prod_nonneg (fun _ _ => nonneg (allowed h _) _)
  · intro xs
    have e := Fintype.prod_sum (κ := fun _ : Fin n => Bool)
      (fun i j => law (recode a c (xs i)) j)
    unfold wire
    rw [← e]
    apply Finset.prod_eq_one
    intro i _
    rw [Fintype.sum_bool]
    simp [law]

theorem shared_symbol (h : Rates a c) (lt : a < 1) (n : ℕ) :
    ∃ ys, ∀ xs, 0 < wire n a c xs ys := by
  obtain ⟨l,r,_⟩ := h
  rcases r.eq_or_lt with e|e
  · refine ⟨fun _ => false,fun xs => Finset.prod_pos ?_⟩
    intro i _
    simp only [law,recode,Bool.false_eq_true,if_false]
    split <;> linarith
  · refine ⟨fun _ => true,fun xs => Finset.prod_pos ?_⟩
    intro i _
    simp only [law,recode,if_true]
    split <;> linarith

theorem push (n : ℕ) (s a c : ℝ) :
    applyK (wire n a c) (joint n s) = joint n (a*s+c) := by
  funext ys
  have e := Fintype.prod_sum (κ := fun _ : Fin n => Bool)
      (fun i j => law s j * law (recode a c j) (ys i))
  simp only [applyK,wire,joint,← Finset.prod_mul_distrib]
  rw [← e]
  apply Finset.prod_congr rfl
  intro i _
  rw [Fintype.sum_bool]
  cases ys i <;> simp [law,recode] <;> ring

--@ 7.3217 7.3218 | P | For n positive, uavhengige forsøk aukar den minste feilsjansen strengt dersom ein flyttar dei to sannsyna inn i eit ekte delintervall.
theorem nesting (hs : Prob s) (ht : Prob t) (hn : 0 < n)
    (sl : s ≤ l) (lu : l ≤ u) (ut : u ≤ t) (proper : s < l ∨ u < t) :
    twice n s t < twice n l u := by
  have d : 0 < t-s := by rcases proper with h|h <;> linarith
  let a := (u-l)/(t-s)
  let c := l-a*s
  have low : 0 ≤ a := div_nonneg (sub_nonneg.mpr lu) d.le
  have high : a < 1 := by
    unfold a
    rw [div_lt_iff₀ d]
    rcases proper with h|h <;> linarith
  have exact_s : a*s+c = l := by unfold c; ring
  have exact_t : a*t+c = u := by
    have eq : a*(t-s) = u-l := div_mul_cancel₀ _ d.ne'
    linarith
  have ok : Rates a c := by
    refine ⟨low,?_,?_⟩
    · linarith [mul_nonneg (sub_nonneg.mpr high.le) hs.1]
    · linarith [mul_nonneg (sub_nonneg.mpr high.le) (sub_nonneg.mpr ht.2)]
  have lrg : ∃ xs, joint n s xs > joint n t xs := by
    refine ⟨fun _ => false,?_⟩
    rw [tails,tails]
    exact pow_lt_pow_left₀ (by linarith) (sub_nonneg.mpr ht.2) hn.ne'
  have sml : ∃ xs, joint n t xs > joint n s xs := by
    refine ⟨fun _ => true,?_⟩
    rw [heads,heads]
    exact pow_lt_pow_left₀ (by linarith) hs.1 hn.ne'
  have r := strictly (channel ok n) lrg sml (shared_symbol ok high n)
  rw [push,push,exact_s,exact_t] at r
  exact r

end Risk
end Formlaere
