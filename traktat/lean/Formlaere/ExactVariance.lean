import Formlaere.Reciprocal

/-! Eit heilt spekter av tilstandar som ser like ut etter omforminga u.
Ulikt bidrag til variansen vert bytt om. Me provar integralidentiteten
ved ein stamfunksjon som har same grense i begge endar. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open MeasureTheory Real Filter Topology Set

def primitive (g : ℝ → ℝ) (t : ℝ) := ∫ y in (0:ℝ)..t, g y

theorem derivative {g : ℝ → ℝ} (h : Continuous g) (t : ℝ) :
    HasDerivAt (primitive g) (g t) t :=
  intervalIntegral.integral_hasDerivAt_right (h.intervalIntegrable _ _)
    (h.stronglyMeasurableAtFilter _ _) h.continuousAt

theorem balance {g k : ℝ → ℝ} (h : Continuous g)
    (e : ∀ x, k x = base x * g (u x))
    (p : Integrable k) (s : Integrable (fun x => x^2 * k x)) :
    (∫ x, x^2 * k x) = ∫ x, k x := by
  let f := fun x => primitive g (u x)
  have d (x : ℝ) : HasDerivAt f (k x - x^2 * k x) x := by
    have r := (derivative h (u x)).comp x (slope x)
    change HasDerivAt (primitive g ∘ u) _ _
    rw [e,show base x * g (u x) - x^2 * (base x * g (u x)) =
         g (u x) * ((1-x^2)*base x) by ring]
    exact r
  have ct := (derivative h 0).continuousAt.tendsto
  have k := integral_of_hasDerivAt_of_tendsto d (p.sub s)
    (ct.comp far.2) (ct.comp far.1)
  rw [integral_sub p s,sub_self] at k
  exact (sub_eq_zero.mp k).symm

variable {β : ℝ}

theorem even (β x : ℝ) : w β (-x) = w β x := by
  simp [w,cost,base,u,neg_div]

theorem center (β : ℝ) : mean β = 0 := by
  have e := integral_neg_eq_self (fun x : ℝ => x*w β x) volume
  simp only [even,neg_mul,integral_neg] at e
  have zero : (∫ x, x*w β x) = 0 := by linarith
  rw [mean,zero,zero_div]

theorem invariant (hb : 0 ≤ β) : mean β = 0 ∧ variance β = 1 := by
  have g : Continuous (fun t : ℝ => exp (-β * t^2)) :=
    (continuous_const.mul (continuous_id.pow 2)).rexp
  have moment := balance g (k := w β) (fun _ => rfl) (moments hb).1 (moments hb).2.2
  refine ⟨center _,?_⟩
  simp only [variance,center,sub_zero,moment]
  exact div_self (zpos hb).ne'

theorem finite_cost (hb : 0 ≤ β) : Integrable (fun x => cost x*w β x) ∧
    Integrable (fun x => x^2*(cost x*w β x)) := by
  constructor
  · apply (moments hb).1.mono' (cc.mul (cw β)).aestronglyMeasurable
    filter_upwards with x
    rw [Real.norm_of_nonneg (mul_nonneg (show 0 ≤ cost x from sq_nonneg _) (positive β x).le)]
    exact mul_le_of_le_one_left (positive β x).le (uc x)
  · apply (moments hb).2.2.mono'
      ((continuous_id.pow 2).mul (cc.mul (cw β))).aestronglyMeasurable
    filter_upwards with x
    simp only [id_eq]
    rw [Real.norm_of_nonneg (mul_nonneg (sq_nonneg x)
      (mul_nonneg (show 0 ≤ cost x from sq_nonneg _) (positive β x).le))]
    exact mul_le_mul_of_nonneg_left (mul_le_of_le_one_left (positive β x).le (uc x))
      (sq_nonneg x)

theorem compressed (hb : 0 ≤ β) :
    (∫ x, (x^2/(1+x^2)) * w β x) = 2 * ∫ x, cost x * w β x := by
  have g : Continuous (fun t : ℝ => t^2 * exp (-β * t^2)) := by fun_prop
  obtain ⟨a,b⟩ := finite_cost hb
  have moment := balance g (k := fun x => cost x * w β x)
    (fun x => by unfold cost w cost; ring) a b
  have e (x : ℝ) : (x^2/(1+x^2)) * w β x = cost x * w β x + x^2 * (cost x * w β x) := by
    have p := (denom x).ne'
    rw [cost,u]
    field_simp
    ring
  simp_rw [e]
  rw [integral_add a b,moment,two_mul]

end Reciprocal
end Formlaere
