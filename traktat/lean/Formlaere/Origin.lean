import Formlaere.Dominated

/-! Skift attende til dei opphavlege koordinatane før variansen vert
lesen av. Normeringa og det at alle relevante integral finst, er med. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open Bell Coordinates MeasureTheory Real Filter Matrix Topology
variable {I : Type} [Fintype I] [DecidableEq I] (q : Peak I)
variable {β : ℝ} {f : (I → ℝ) → ℝ}

theorem finite_original (hp : 0 < β) (ct : Continuous f)
    (h : Integrable (fun z => f (step q.x q.B (stepSize β) z))) :
    Integrable f := by
  let g := fun z => f (q.x + stepSize β • z)
  have gc : Continuous g := ct.comp (continuous_const.add (continuous_const.smul continuous_id))
  have v := (Matrix.toLin' q.B).continuous_of_finiteDimensional
  have int : Integrable g (Measure.map (Matrix.toLin' q.B) volume) :=
    (integrable_map_measure gc.aestronglyMeasurable v.aemeasurable).mpr h
  have nz : 0 < |q.B.det⁻¹| := abs_pos.mpr (inv_ne_zero (Coordinates.det q.fit))
  rw [Real.map_matrix_volume_pi_eq_smul_volume_pi (Coordinates.det q.fit),
      integrable_smul_measure (ENNReal.ofReal_pos.mpr nz).ne' ENNReal.ofReal_ne_top] at int
  have tr := (integrable_comp_smul_iff volume (fun z => f (q.x+z)) (hs hp).ne').mp int
  have r := tr.comp_add_left (-q.x)
  simpa only [add_neg_cancel_left] using r

--@ 3.1213 | M | For kvar positiv styrke er det opphavlege normeringsintegralet endeleg og strengt positivt. Grunnvekta kan variere og kan vere null utanfor eit område rundt minimumet.
theorem law_exists (hp : 0 < β) :
    Integrable (weight q β) ∧ 0 < ∫ y, weight q β y := by
  have k := finite_moment q (Bell.unit I) continuous_const hp
  simp only [one_mul] at k
  have int := finite_original q hp (weight_cont q β) k
  refine ⟨int,integral_pos_of_integrable_nonneg_nonzero (x := q.x)
    (weight_cont q β) int (fun y => mul_nonneg (q.nonneg _) (exp_pos _).le) ?_⟩
  exact (mul_pos q.pos (Real.exp_pos _)).ne'

def average (β : ℝ) (f : (I → ℝ) → ℝ) :=
  (∫ y, f y * weight q β y) / ∫ y, weight q β y

theorem normalized_change (hp : 0 < β) (ct : Continuous f) :
    average q β f = localMean q β (fun z => f (step q.x q.B (stepSize β) z)) := by
  have det := Coordinates.det q.fit
  have jac := (Coordinates.positive det (hs hp)).ne'
  unfold average localMean localWeight
  rw [Coordinates.change q.x det (stepSize β) (ct.mul (weight_cont q β)),
      Coordinates.change q.x det (stepSize β) (weight_cont q β),mul_div_mul_left _ _ jac]

theorem constantFactor {c : ℝ} (f : (I → ℝ) → ℝ) :
    localMean q β (fun y => c * f y) = c * localMean q β f := by
  simp only [localMean,mul_assoc,integral_const_mul,mul_div_assoc]

def dev (i : I) (y : I → ℝ) := y i - q.x i
def actual (i : I) (z : I → ℝ) := (q.B *ᵥ z) i

theorem dc (i : I) : Continuous (dev q i) := (continuous_apply i).sub continuous_const
theorem ac (i : I) : Continuous (actual q i) :=
  (continuous_apply i).comp (Matrix.toLin' q.B).continuous_of_finiteDimensional

theorem centered (i : I) (z : I → ℝ) :
    dev q i (step q.x q.B (stepSize β) z) = stepSize β * actual q i z := by
  simp [dev,step,actual]

theorem means (hp : 0 < β) (i : I) :
    average q β (dev q i) = stepSize β * localMean q β (actual q i) := by
  rw [normalized_change q hp (dc q i)]
  simp only [centered]
  exact constantFactor q (actual q i)

theorem second (hp : 0 < β) (i j : I) :
    average q β (fun y => dev q i y * dev q j y) =
      β⁻¹ * localMean q β (fun z => actual q i z * actual q j z) := by
  rw [normalized_change q hp ((dc q i).mul (dc q j))]
  simp only [centered]
  have e (x y : ℝ) : stepSize β * x * (stepSize β * y) = β⁻¹ * (x*y) := by
    rw [← scale_eq hp]
    ring
  simp only [e]
  exact constantFactor q (fun z => actual q i z * actual q j z)

--@ 3.1213 | M | Også dei to fyrste absolutte momenta i dei opphavlege aksane, målte frå minimumet, er endelege ved kvar positiv styrke.
theorem finite_moments (hp : 0 < β) (i j : I) :
    Integrable (fun y => dev q i y * weight q β y) ∧
    Integrable (fun y => dev q i y * dev q j y * weight q β y) := by
  constructor
  · apply finite_original q hp ((dc q i).mul (weight_cont q β))
    have h := (finite_moment q (projected q.B i) (ac q i) hp).const_mul (stepSize β)
    simpa only [centered,actual,localWeight,mul_assoc] using h
  · apply finite_original q hp (((dc q i).mul (dc q j)).mul (weight_cont q β))
    have h := (finite_moment q (transformed q.B i j) ((ac q i).mul (ac q j)) hp).const_mul
      (stepSize β * stepSize β)
    simp only [centered,actual,localWeight]
    convert h using 1
    funext z
    unfold localWeight
    ring

end Laplace
end Formlaere
