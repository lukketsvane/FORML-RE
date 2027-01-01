import Formlaere.Concentration

/-! Eit tal for den delen av massen som ligg utanfor eit fast intervall,
og eit anna for bidraget derifrå til variansen. Dei går kvar sin veg. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open MeasureTheory Real Filter Topology Set
variable {β r : ℝ}

def short (x : ℝ) := x^2/(1+x^2)
def inside (r : ℝ) := {x : ℝ | |x| ≤ r}
def portion (s : Set ℝ) (β : ℝ) := (∫ x in s, w β x) / Z β
def contribution (s : Set ℝ) (β : ℝ) := (∫ x in s, x^2*w β x) / Z β

theorem measurable (r : ℝ) : MeasurableSet (inside r) :=
  (isClosed_le continuous_abs continuous_const).measurableSet

theorem short_nn (x : ℝ) : 0 ≤ short x := div_nonneg (sq_nonneg _) (denom x).le

theorem good (hb : 0 ≤ β) : Integrable (fun x => short x * w β x) := by
  refine (moments hb).1.mono' (((continuous_id.pow 2).div
    (continuous_const.add (continuous_id.pow 2)) (fun x => (denom x).ne')).mul
      (cw β)).aestronglyMeasurable ?_
  filter_upwards with x
  change ‖short x * w β x‖ ≤ w β x
  rw [Real.norm_of_nonneg (mul_nonneg (short_nn _) (positive _ _).le)]
  exact mul_le_of_le_one_left (positive _ _).le
    ((div_le_iff₀ (denom x)).mpr (by linarith))

theorem dominated {s : Set ℝ} (ms : MeasurableSet s) (g : ℝ → ℝ)
    (nn : ∀ x, 0 ≤ g x)
    (int : ∀ β, 0 ≤ β → Integrable (fun x => g x * w β x))
    {c : ℝ} (cp : 0 ≤ c) (cmp : ∀ x ∈ s, g x ≤ c*short x) :
    Tendsto (fun β => (∫ x in s, g x*w β x)/Z β) atTop (𝓝 0) := by
  have t := (expected_zero.const_mul 2).const_mul c
  simp only [mul_zero] at t
  refine tendsto_const_nhds.squeeze' t ?_ ?_
  · filter_upwards [eventually_ge_atTop (0:ℝ)] with β hb
    exact div_nonneg (integral_nonneg (fun x => mul_nonneg (nn x) (positive β x).le)) (zpos hb).le
  · filter_upwards [eventually_ge_atTop (0:ℝ)] with β hb
    have d := (good hb).const_mul c
    have sub := setIntegral_mono_on (int β hb).integrableOn d.integrableOn ms
      (fun x hx => by
        change g x * w β x ≤ c*(short x*w β x)
        rw [← mul_assoc]
        exact mul_le_mul_of_nonneg_right (cmp x hx) (positive β x).le)
    have whole := setIntegral_le_integral (s := s) d
      (ae_of_all _ (fun x => mul_nonneg cp (mul_nonneg (short_nn x) (positive β x).le)))
    have e := sub.trans whole
    rw [integral_const_mul] at e
    unfold short at e
    rw [compressed hb] at e
    unfold expected
    rw [← mul_div_assoc,← mul_div_assoc]
    exact div_le_div_of_nonneg_right e (zpos hb).le

theorem rare (hr : 0 < r) :
    Tendsto (portion (inside r)ᶜ) atTop (𝓝 0) := by
  have h (x : ℝ) (e : x ∈ (inside r)ᶜ) : (1:ℝ) ≤ ((1+r^2)/r^2)*short x := by
    have gt : r < |x| := lt_of_not_ge e
    have cmp : r^2 ≤ x^2 := by nlinarith [sq_abs x,abs_nonneg x]
    rw [short,div_mul_div_comm,le_div_iff₀ (by positivity)]
    linarith
  have d := dominated (measurable r).compl (fun _ => 1) (fun _ => zero_le_one)
    (fun _ hb => by simpa using (moments hb).1)
    (by positivity : 0 ≤ (1+r^2)/r^2) h
  simpa only [one_mul,portion] using d

theorem little (r : ℝ) :
    Tendsto (contribution (inside r)) atTop (𝓝 0) := by
  apply dominated (measurable r) (fun x => x^2) sq_nonneg
    (fun _ hb => (moments hb).2.2) (denom r).le
  intro x hx
  have le : |x| ≤ r := hx
  have cmp : x^2 ≤ r^2 := by nlinarith [sq_abs x,abs_nonneg x]
  rw [short,← mul_div_assoc,le_div_iff₀ (denom x)]
  nlinarith [mul_le_mul_of_nonneg_left cmp (sq_nonneg x)]

theorem opposite (hr : 0 < r) :
    Tendsto (portion (inside r)) atTop (𝓝 1) ∧
    Tendsto (contribution (inside r)ᶜ) atTop (𝓝 1) := by
  constructor
  · have t := (rare hr).const_sub 1
    rw [sub_zero] at t
    refine t.congr' ?_
    filter_upwards [eventually_ge_atTop (0:ℝ)] with β hb
    have a := integral_add_compl (measurable r) (moments hb).1
    rw [portion,portion,sub_eq_iff_eq_add,← add_div,a]
    exact (div_self (zpos hb).ne').symm
  · have t := (little r).const_sub 1
    rw [sub_zero] at t
    refine t.congr' ?_
    filter_upwards [eventually_ge_atTop (0:ℝ)] with β hb
    have a := integral_add_compl (measurable r) (moments hb).2.2
    have v := (invariant hb).2
    simp only [variance,center,sub_zero] at v
    rw [contribution,contribution,sub_eq_iff_eq_add,add_comm,← add_div,a]
    exact v.symm

end Reciprocal
end Formlaere
