import Mathlib.Analysis.SpecialFunctions.ImproperIntegrals
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.MeasureTheory.Group.Integral
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FunProp

/-! Eit landskap med eitt minimumpunkt og fast varians. Grepet er at
x og 1/x gjev same verdi av u. Den deriverte av u er skilnaden
mellom grunnvekta og bidraget til det andre momentet. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open MeasureTheory Real Filter Topology Set

def u (x : ℝ) := x/(1+x^2)
def base (x : ℝ) := 1/(1+x^2)^2
def cost (x : ℝ) := (u x)^2
def w (β x : ℝ) := base x * exp (-β * cost x)
def Z (β : ℝ) := ∫ x, w β x
def mean (β : ℝ) := (∫ x, x * w β x) / Z β
def variance (β : ℝ) := (∫ x, (x - mean β)^2 * w β x) / Z β

theorem denom (x : ℝ) : 0 < 1+x^2 := by positivity

theorem cu : Continuous u := continuous_id.div (continuous_const.add
    (continuous_id.pow 2)) (fun x => (denom x).ne')
theorem cc : Continuous cost := cu.pow 2
theorem cb : Continuous base := by
  exact continuous_const.div ((continuous_const.add (continuous_id.pow 2)).pow 2)
    (fun x => pow_ne_zero 2 (denom x).ne')
theorem cw (β : ℝ) : Continuous (w β) :=
  cb.mul (continuous_const.mul cc).rexp
theorem positive (β x : ℝ) : 0 < w β x := by unfold w base; positivity

theorem uc (x : ℝ) : cost x ≤ 1 := by
  rw [cost,u,div_pow,div_le_iff₀ (by positivity)]
  nlinarith [sq_nonneg (x^2),sq_nonneg x]

theorem unique :
    cost 0 = 0 ∧ (∀ x, x ≠ 0 → 0 < cost x) ∧
    Tendsto (fun x => cost x / x^2) (𝓝[≠] (0:ℝ)) (𝓝 1) := by
  refine ⟨by norm_num [cost,u],fun x h => sq_pos_of_ne_zero (div_ne_zero h (denom x).ne'),?_⟩
  · have c := cb.continuousAt (x := 0)
    have t : Tendsto base (𝓝[≠] 0) (𝓝 1) := by
      simpa only [base,zero_pow (by decide : 2 ≠ 0),add_zero,one_pow,div_one]
        using c.tendsto.mono_left (nhdsWithin_le_nhds (s := {0}ᶜ))
    refine t.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with x hx
    have h : x ≠ 0 := hx
    unfold cost u base
    field_simp

theorem slope (x : ℝ) : HasDerivAt u ((1-x^2)*base x) x := by
  have t := (hasDerivAt_id' x).div (((hasDerivAt_id' x).pow 2).const_add 1)
    (denom x).ne'
  convert t using 1
  unfold base
  ring

theorem paired {x : ℝ} (hx : x ≠ 0) (β : ℝ) :
    u x⁻¹ = u x ∧ cost x⁻¹ = cost x ∧ w β x⁻¹ / x^2 = x^2 * w β x := by
  have den := (denom x).ne'
  have alt := (denom x⁻¹).ne'
  have e : u x⁻¹ = u x := by
    unfold u
    field_simp
    ring
  have c : cost x⁻¹ = cost x := by rw [cost,cost,e]
  refine ⟨e,c,?_⟩
  rw [w,w,c,base,base]
  field_simp
  ring

theorem far : Tendsto u atTop (𝓝 0) ∧ Tendsto u atBot (𝓝 0) := by
  have e : Tendsto u atTop (𝓝 0) := by
    have t := (cu.continuousAt (x := 0)).tendsto.comp
      (tendsto_inv_atTop_zero (𝕜 := ℝ))
    rw [show u 0 = 0 by norm_num [u]] at t
    refine t.congr' ?_
    filter_upwards [eventually_gt_atTop (0:ℝ)] with x hx
    exact (paired hx.ne' 0).1
  refine ⟨e,?_⟩
  have t := (e.comp tendsto_neg_atBot_atTop).neg
  simpa [Function.comp_def,u,neg_div] using t

theorem upper (x : ℝ) : (1+x^2) * base x = (1+x^2)⁻¹ := by
  have p := (denom x).ne'
  rw [base]
  field_simp
  ring

theorem moments {β : ℝ} (hb : 0 ≤ β) :
    Integrable (w β) ∧ Integrable (fun x => x*w β x) ∧
      Integrable (fun x => x^2*w β x) := by
  have big : Integrable (fun x : ℝ => (1+x^2)*w β x) := by
    refine integrable_inv_one_add_sq.mono' ((continuous_const.add
      (continuous_id.pow 2)).mul (cw β)).aestronglyMeasurable ?_
    filter_upwards with x
    rw [Real.norm_of_nonneg (mul_nonneg (denom x).le (positive β x).le),w,← mul_assoc,upper]
    exact mul_le_of_le_one_right (by positivity) (Real.exp_le_one_iff.mpr
      (mul_nonpos_of_nonpos_of_nonneg (neg_nonpos.mpr hb) (sq_nonneg _)))
  refine ⟨big.mono' (cw β).aestronglyMeasurable ?_,
    big.mono' (continuous_id.mul (cw β)).aestronglyMeasurable ?_,
    big.mono' ((continuous_id.pow 2).mul (cw β)).aestronglyMeasurable ?_⟩
  · filter_upwards with x
    rw [Real.norm_of_nonneg (positive β x).le]
    exact le_mul_of_one_le_left (positive β x).le (by linarith [sq_nonneg x])
  · filter_upwards with x
    rw [Real.norm_eq_abs,abs_mul,abs_of_pos (positive β x)]
    apply mul_le_mul_of_nonneg_right _ (positive β x).le
    nlinarith [sq_abs x,sq_nonneg (|x|-1)]
  · filter_upwards with x
    rw [Real.norm_of_nonneg (mul_nonneg (sq_nonneg x) (positive β x).le)]
    exact mul_le_mul_of_nonneg_right (by linarith) (positive β x).le

theorem zpos {β : ℝ} (hb : 0 ≤ β) : 0 < Z β :=
  integral_pos_of_integrable_nonneg_nonzero (x := 0) (cw β) (moments hb).1
    (fun x => (positive β x).le) (positive β 0).ne'

end Reciprocal
end Formlaere
