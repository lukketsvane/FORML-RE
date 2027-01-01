import Formlaere.Response

/-!
Kan eit sett av val fastsetje kvar fri vekt? Dette spørsmålet er
uendra om me byter sannsynsfordelinga som vert brukt til å rekne ut
kovariansane, så lenge ho har den same fulle støtta.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Identifiability
open Choice Response
variable {X J : Type} [Fintype X] [Fintype J]

def score (e : J → X → ℝ) (u : J → ℝ) (x : X) := ∑ j, u j * e j x
def form (p : X → ℝ) (e : J → X → ℝ) (u : J → ℝ) :=
  ∑ j, ∑ k, u j * u k * cov p (e j) (e k)
def definite (p : X → ℝ) (e : J → X → ℝ) := ∀ u, u ≠ 0 → 0 < form p e u
def visible (μ : X → ℝ) (e : J → X → ℝ) :=
  ∀ u v : J → ℝ, (∀ j, 0 < u j) → (∀ j, 0 < v j) →
    prob μ (score e u) 1 = prob μ (score e v) 1 → u = v

theorem linear (p : X → ℝ) (e : J → X → ℝ) (u : J → ℝ) (f : X → ℝ) :
    cov p f (score e u) = ∑ j, u j * cov p f (e j) := by
  have a : mean p (score e u) = ∑ j, u j * mean p (e j) := by
    unfold mean score
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro x _
    ring
  have b : mean p (fun x => f x * score e u x) =
      ∑ j, u j * mean p (fun x => f x * e j x) := by
    unfold mean score
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro x _
    ring
  simp only [cov,a,b,mul_sub,Finset.sum_sub_distrib,Finset.mul_sum]
  congr 1
  apply Finset.sum_congr rfl
  intro i _
  ring

theorem symmetry (p f g : X → ℝ) : cov p f g = cov p g f := by
  simp only [cov,mul_comm (mean p f),mul_comm (f _)]

--@ 6.6412 | P | Den kvadratiske forma til kovariansmatrisa langs ein vektor er variansen til den tilsvarande kombinasjonen av estimata.
theorem quadratic (p : X → ℝ) (e : J → X → ℝ) (u : J → ℝ) :
    form p e u = variance p (score e u) := by
  rw [variance,linear]
  apply Finset.sum_congr rfl
  intro j _
  rw [symmetry,linear,Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro k _
  ring

variable [Nonempty X] {p μ : X → ℝ}
--@ 6.634 | P | Ved positiv masse på kvar form er ein varians positiv nett når verdien varierer mellom minst to former.
theorem varies (hp : ∀ i, 0 < p i) (one : ∑ i, p i = 1) (f : X → ℝ) :
    0 < variance p f ↔ ¬ (∃ c, ∀ x, f x = c) := by
  constructor
  · rintro pos ⟨c,h⟩
    have e := cov_expand p f f one
    simp only [h,sub_self,mul_zero,Finset.sum_const_zero] at e
    unfold variance at pos
    linarith
  · intro non
    obtain ⟨i⟩ := ‹Nonempty X›
    obtain ⟨j,hj⟩ : ∃ j, f j ≠ f i := by
      by_contra! h
      exact non ⟨f i,h⟩
    let a := fun x y => p x * p y * ((f x-f y)*(f x-f y))
    have nn (x y) : 0 ≤ a x y := mul_nonneg (mul_pos (hp _) (hp _)).le (mul_self_nonneg _)
    have r : 0 < a j i := mul_pos (mul_pos (hp j) (hp i)) (mul_self_pos.mpr (sub_ne_zero.mpr hj))
    have s : 0 < ∑ y, a j y := r.trans_le (Finset.single_le_sum (fun y _ => nn j y) (Finset.mem_univ _))
    have t : 0 < ∑ x, ∑ y, a x y := s.trans_le (Finset.single_le_sum
      (fun x _ => Finset.sum_nonneg (fun y _ => nn x y)) (Finset.mem_univ _))
    unfold a at t
    rw [cov_expand p f f one] at t
    unfold variance
    linarith

omit [Nonempty X] [Fintype X] in
theorem difference (e : J → X → ℝ) (u v : J → ℝ) (x : X) :
    score e (v-u) x = score e v x - score e u x := by
  simp only [score,Pi.sub_apply,sub_mul,Finset.sum_sub_distrib]

--@ 6.6412 | P | To profilar av frie vekter gjev dei same vala nett når kovariansforma er null langs skilnaden mellom profilane.
theorem equal (hm : ∀ i, 0 < μ i) (hp : ∀ i, 0 < p i) (one : ∑ i, p i = 1)
    (e : J → X → ℝ) (u v : J → ℝ) :
    prob μ (score e u) 1 = prob μ (score e v) 1 ↔ ¬ 0 < form p e (v-u) := by
  rw [quadratic,varies hp one,not_not,identifiable hm zero_lt_one]
  simp only [difference,sub_eq_iff_eq_add',add_comm]

theorem iff_definite (hm : ∀ i, 0 < μ i) (hp : ∀ i, 0 < p i) (one : ∑ i, p i = 1)
    (e : J → X → ℝ) : visible μ e ↔ definite p e := by
  constructor
  · intro detect a ne
    let u : J → ℝ := fun i => |a i| + 1
    let v := a + u
    have hu : ∀ i, 0 < u i := fun i => by dsimp [u]; positivity
    have hv (i : J) : 0 < v i := by
      simp only [v,u,Pi.add_apply]
      linarith [neg_le_abs (a i)]
    by_contra bad
    have sub : v-u = a := add_sub_cancel_right a u
    rw [← sub] at bad
    have eq := detect u v hu hv ((equal hm hp one e u v).2 bad)
    exact ne (by rw [← sub,eq,sub_self])
  · intro good u v _ _ same
    by_contra n
    exact (equal hm hp one e u v).1 same (good _ (sub_ne_zero.mpr (Ne.symm n)))

end Identifiability
end Formlaere
