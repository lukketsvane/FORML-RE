import Formlaere.Response
import Mathlib.Analysis.Calculus.Deriv.MeanValue

/-! Eit bilete f kan gje same tal til fleire ulike former.
Kva som skjer i middel for dei formene, er svarkurva h. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Response
open Choice Real
variable {X : Type} [Fintype X]

def fibre (f : X → ℝ) (u : ℝ) : Finset X := Finset.univ.filter (fun x => f x = u)

def Curve (p f g : X → ℝ) (h : ℝ → ℝ) :=
  ∀ u, ∑ i ∈ fibre f u, p i * g i = (∑ i ∈ fibre f u, p i) * h u

def curveOf (p f g : X → ℝ) (u : ℝ) :=
  (∑ i ∈ fibre f u, p i * g i)/(∑ i ∈ fibre f u, p i)

variable {μ f g : X → ℝ} {h : ℝ → ℝ}

--@ 6.714 | P | For kvar verdi som vert teken med positiv masse, svarar definisjonen med likskap av summar til det vanlege vilkårsbundne middelet.
theorem formula (hm : ∀ i, 0 < μ i) (f g : X → ℝ) : Curve μ f g (curveOf μ f g) := by
  intro u
  by_cases ne : (fibre f u).Nonempty
  · have nz := Finset.sum_pos (s := fibre f u) (f := μ) (fun i _ => hm i) ne
    unfold curveOf
    rw [mul_div_cancel₀ _ nz.ne']
  · simp [Finset.not_nonempty_iff_eq_empty.mp ne]

--@ 6.714 | P | Den same svarkurva gjeld etter kvar fri endring i vekta som berre skil mellom verdiar av biletet.
theorem fixed_curve (curve : Curve μ f g h) (t : ℝ) :
    Curve (prob μ f t) f g h := by
  intro u
  let k := exp (-t*u) / Z μ f t
  have eq (i : X) (hi : i ∈ fibre f u) : prob μ f t i = μ i * k := by
    simp only [prob,raw,(Finset.mem_filter.mp hi).2,k,mul_div_assoc]
  have first : ∑ i ∈ fibre f u, prob μ f t i * g i =
      (∑ i ∈ fibre f u, μ i * g i) * k := by
    rw [Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro i hi
    rw [eq i hi,mul_right_comm]
  have second : ∑ i ∈ fibre f u, prob μ f t i = (∑ i ∈ fibre f u, μ i) * k := by
    rw [Finset.sum_mul]
    exact Finset.sum_congr rfl eq
  rw [first,second,curve u]
  ring

--@ 6.711 6.714 | P | Det venta utfallet kan reknast ut ved å bruke det vilkårsbundne middelet i staden for kvart einskilt utfall.
theorem by_groups {p : X → ℝ} (curve : Curve p f g h) : mean p g = mean p (h ∘ f) := by
  let levels := Finset.univ.image f
  have maps : ∀ i ∈ (Finset.univ : Finset X), f i ∈ levels :=
    fun i hi => Finset.mem_image_of_mem f hi
  unfold mean
  rw [← Finset.sum_fiberwise_of_maps_to maps, ← Finset.sum_fiberwise_of_maps_to maps
    (fun x => p x * (h ∘ f) x)]
  apply Finset.sum_congr rfl
  intro u _
  change (∑ i ∈ fibre f u, p i*g i) = ∑ i ∈ fibre f u, p i*(h ∘ f) i
  rw [curve u, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i hi
  rw [Function.comp_apply,(Finset.mem_filter.mp hi).2]

theorem grouped_expectation (curve : Curve μ f g h) :
    expectation μ f g = expectation μ f (h ∘ f) := by
  funext t
  exact by_groups (fixed_curve curve t)

variable [Nonempty X]

--@ 6.711 6.714 | P | Når svarkurva ingen stad fell på dei målte verdiane, kan auka fri vekt ikkje auke det faktiske avviket i middel.
theorem rising (hm : ∀ i, 0 < μ i) (curve : Curve μ f g h)
    (sgn : ∀ i j, 0 ≤ (f i-f j)*(h (f i)-h (f j))) :
    Antitone (expectation μ f g) := by
  rw [grouped_expectation curve]
  apply antitone_of_deriv_nonpos
  · exact fun t => (response hm _ _ t).differentiableAt
  · intro t
    rw [(response hm _ _ t).deriv]
    exact neg_nonpos.mpr (ordered_cov (fun i => (prob_pos hm _ t i).le)
      (sum_prob hm _ t) f (h ∘ f) sgn)

--@ 6.7122 6.714 | P | Når svarkurva ingen stad stig, kan auka fri vekt ikkje minske det faktiske avviket i middel.
theorem falling (hm : ∀ i, 0 < μ i) (curve : Curve μ f g h)
    (sgn : ∀ i j, (f i-f j)*(h (f i)-h (f j)) ≤ 0) :
    Monotone (expectation μ f g) := by
  rw [grouped_expectation curve]
  apply monotone_of_deriv_nonneg
  · exact fun t => (response hm _ _ t).differentiableAt
  · intro t
    rw [(response hm _ _ t).deriv]
    let p := prob μ f t
    have le : (∑ i, ∑ j, p i * p j * ((f i-f j)*((h ∘ f) i-(h ∘ f) j))) ≤ 0 :=
      Finset.sum_nonpos fun i _ => Finset.sum_nonpos fun j _ =>
        mul_nonpos_of_nonneg_of_nonpos
          (mul_nonneg (prob_pos hm f t i).le (prob_pos hm f t j).le) (sgn i j)
    rw [cov_expand p f (h ∘ f) (sum_prob hm f t)] at le
    unfold p at le
    linarith

end Response
end Formlaere
