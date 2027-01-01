import Formlaere.ExactVariance

/-! Det meste av sannsynet samlar seg om minimumet. Me viser først
at middelverdien til vurderinga går mot null, med ein eksplisitt
eksponentialrest. Sidan bruker me identiteten for det avgrensa avviket. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open MeasureTheory Real Filter Topology Set
variable {β t r : ℝ}

theorem cnn (x : ℝ) : 0 ≤ cost x := sq_nonneg _
theorem bpos (x : ℝ) : 0 < base x := by unfold base; positivity
theorem bz : w 0 = base := by funext x; simp [w]

def bump (t x : ℝ) := max 0 (t - cost x) / t * base x
def floorMass (t : ℝ) := ∫ x, bump t x

theorem bump_ct (ht : 0 < t) : Continuous (bump t) :=
  (((continuous_const.max (continuous_const.sub cc)).div continuous_const
    (fun _ => ht.ne')).mul cb)
theorem bump_nonneg (ht : 0 < t) (x : ℝ) : 0 ≤ bump t x :=
  mul_nonneg (div_nonneg (le_max_left _ _) ht.le) (bpos x).le
theorem bump_le (ht : 0 < t) (x : ℝ) : bump t x ≤ base x :=
  mul_le_of_le_one_left (bpos x).le ((div_le_iff₀ ht).mpr
    (max_le (by linarith) (by linarith [cnn x])))

theorem bump_finite (ht : 0 < t) : Integrable (bump t) := by
  have int := (moments (le_refl (0:ℝ))).1
  rw [bz] at int
  refine int.mono' (bump_ct ht).aestronglyMeasurable ?_
  filter_upwards with x
  rw [Real.norm_of_nonneg (bump_nonneg ht x)]
  exact bump_le ht x

theorem floor_pos (ht : 0 < t) : 0 < floorMass t := by
  apply integral_pos_of_integrable_nonneg_nonzero (x := 0)
    (bump_ct ht) (bump_finite ht) (bump_nonneg ht)
  rw [bump,unique.1,sub_zero,max_eq_right ht.le,div_self ht.ne',one_mul]
  exact (bpos 0).ne'

theorem lowerZ (hb : 0 ≤ β) (ht : 0 < t) :
    exp (-β*t) * floorMass t ≤ Z β := by
  rw [Z,floorMass,← integral_const_mul]
  refine integral_mono ((bump_finite ht).const_mul _) (moments hb).1 ?_
  intro x
  change exp (-β*t) * bump t x ≤ w β x
  by_cases a : cost x ≤ t
  · rw [mul_comm (exp (-β*t)),w]
    exact mul_le_mul (bump_le ht x)
      (Real.exp_le_exp.mpr (mul_le_mul_of_nonpos_left a (neg_nonpos.mpr hb)))
      (exp_pos _).le (bpos x).le
  · rw [bump,max_eq_left (sub_nonpos.mpr (le_of_not_ge a)),zero_div,zero_mul,mul_zero]
    exact (positive _ _).le

theorem numerator (hb : 0 ≤ β) (ht : 0 < t) :
    (∫ x, cost x*w β x) ≤ 2*t * Z β + exp (-β*t)^2 * Z 0 := by
  unfold Z
  rw [← integral_const_mul,← integral_const_mul,← integral_add
    ((moments hb).1.const_mul _) ((moments (le_refl (0:ℝ))).1.const_mul _)]
  apply integral_mono (finite_cost hb).1
    (((moments hb).1.const_mul _).add ((moments (le_refl (0:ℝ))).1.const_mul _))
  intro x
  change cost x*w β x ≤ 2*t*w β x + exp (-β*t)^2*w 0 x
  rcases le_total (cost x) (2*t) with small|large
  · exact le_add_of_le_of_nonneg (mul_le_mul_of_nonneg_right small (positive _ _).le)
      (mul_nonneg (sq_nonneg _) (positive _ _).le)
  · apply le_add_of_nonneg_of_le (mul_nonneg (by positivity) (positive _ _).le)
    apply le_trans (mul_le_of_le_one_left (positive _ _).le (uc x))
    rw [bz,mul_comm _ (base x),w,pow_two,← Real.exp_add]
    apply mul_le_mul_of_nonneg_left _ (bpos x).le
    apply Real.exp_le_exp.mpr
    linarith [mul_le_mul_of_nonpos_left large (neg_nonpos.mpr hb)]

def expected (β : ℝ) := (∫ x, cost x*w β x) / Z β

theorem estimate (hb : 0 ≤ β) (ht : 0 < t) :
    expected β ≤ 2*t + exp (-β*t) * (Z 0 / floorMass t) := by
  have diff := lowerZ hb ht
  have a := zpos (β := 0) le_rfl
  have d := floor_pos ht
  apply (div_le_iff₀ (zpos hb)).mpr
  rw [add_mul]
  apply le_trans (numerator hb ht)
  apply add_le_add le_rfl
  calc
    _ = exp (-β*t) * (Z 0 / floorMass t) * (exp (-β*t) * floorMass t) := by
      field_simp
      ring
    _ ≤ _ := mul_le_mul_of_nonneg_left diff (by positivity)

theorem expected_zero : Tendsto expected atTop (𝓝 0) := by
  apply tendsto_order.mpr
  constructor
  · intro l hl
    filter_upwards [eventually_ge_atTop (0:ℝ)] with β hb
    exact hl.trans_le (div_nonneg (integral_nonneg (fun x =>
      mul_nonneg (cnn x) (positive _ _).le)) (zpos hb).le)
  · intro ε he
    have ht : 0 < ε/4 := by linarith
    have v := (tendsto_id : Tendsto (fun b : ℝ => b) atTop atTop).atTop_mul_const ht
    have k := (Real.tendsto_exp_neg_atTop_nhds_zero.comp v).mul_const (Z 0 / floorMass (ε/4))
    simp only [Function.comp_def,id_eq,zero_mul,← neg_mul] at k
    filter_upwards [eventually_ge_atTop (0:ℝ),k.eventually (gt_mem_nhds
        (show 0 < ε/2 by linarith))] with β hb h
    exact lt_of_le_of_lt (estimate hb ht) (by linarith)

end Reciprocal
end Formlaere
