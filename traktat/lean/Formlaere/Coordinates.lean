import Mathlib.MeasureTheory.Measure.Lebesgue.Basic
import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
import Mathlib.MeasureTheory.Integral.Pi
import Mathlib.MeasureTheory.Group.Integral
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Tactic.Ring

/-! Eit omskifte av koordinatar i integrala. Determinanten kjem med
i begge integrala og fell bort først ved normering. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Coordinates
open Matrix Real MeasureTheory
variable {I : Type} [Fintype I] [DecidableEq I]
variable {B H : Matrix I I ℝ}

theorem det (e : Bᵀ * H * B = 1) : B.det ≠ 0 := by
  intro bad
  have t := congrArg Matrix.det e
  simp only [det_mul,bad,mul_zero,det_one] at t
  exact zero_ne_one t

--@ 3.1212 | M | Gjer omskiftet B den kvadratiske forma til identiteten, er B gonger den transponerte nett den inverse av krummingsmatrisa.
theorem inverse (e : Bᵀ * H * B = 1) : H⁻¹ = B * Bᵀ := by
  have a : B * (Bᵀ * H) = 1 := Matrix.mul_eq_one_comm.mp e
  exact Matrix.inv_eq_left_inv (by rw [Matrix.mul_assoc,a])

theorem congruence (e : Bᵀ * H * B = 1) (z : I → ℝ) :
    (B *ᵥ z) ⬝ᵥ (H *ᵥ (B *ᵥ z)) = ∑ i, (z i)^2 := by
  have k := congrArg (fun M => z ⬝ᵥ (M *ᵥ z)) e
  dsimp only at k
  rw [← Matrix.mulVec_mulVec,← Matrix.mulVec_mulVec,
    Matrix.dotProduct_mulVec,Matrix.vecMul_transpose,Matrix.one_mulVec] at k
  rw [k,dotProduct,show (∑ i, z i ^ 2) = ∑ i, z i * z i by simp only [pow_two]]

theorem linear_change (invert : B.det ≠ 0) {f : (I → ℝ) → ℝ} (hf : Continuous f) :
    (∫ z, f (B *ᵥ z)) = |B.det⁻¹| * ∫ z, f z := by
  have v := (Matrix.toLin' B).continuous_of_finiteDimensional
  have k := integral_map (μ := volume) v.aemeasurable hf.aestronglyMeasurable
  rw [Real.map_matrix_volume_pi_eq_smul_volume_pi invert, integral_smul_measure,
      ENNReal.toReal_ofReal (abs_nonneg _),smul_eq_mul] at k
  exact k.symm

def step (x : I → ℝ) (B : Matrix I I ℝ) (t : ℝ) (z : I → ℝ) :=
  x + t • (B *ᵥ z)

theorem step_cont (x : I → ℝ) (B : Matrix I I ℝ) (t : ℝ) :
    Continuous (step x B t) := by
  exact continuous_const.add (continuous_const.smul (Matrix.toLin' B).continuous_of_finiteDimensional)

def jacobian (B : Matrix I I ℝ) (t : ℝ) :=
  |B.det⁻¹| * |(t ^ Module.finrank ℝ (I → ℝ))⁻¹|

theorem positive (invert : B.det ≠ 0) {t : ℝ} (hp : 0 < t) :
    0 < jacobian B t := by
  unfold jacobian
  exact mul_pos (abs_pos.mpr (inv_ne_zero invert))
    (abs_pos.mpr (inv_ne_zero (pow_ne_zero _ hp.ne')))

--@ 3.1212 | M | Ved flytting av origo, eit inverterbart lineært omskifte og felles skalering er faktoren for Lebesgue-integralet bestemt. Han er lik for alle dei kontinuerlege funksjonane i brøken.
theorem change (x : I → ℝ) (invert : B.det ≠ 0) (t : ℝ)
    {f : (I → ℝ) → ℝ} (hf : Continuous f) :
    (∫ z, f (step x B t z)) = jacobian B t * ∫ z, f z := by
  have lin := linear_change invert (f := fun z => f (x+t • z))
    (hf.comp (continuous_const.add (continuous_const.smul continuous_id)))
  unfold step
  rw [lin, Measure.integral_comp_smul volume (fun z => f (x+z)) t,
      smul_eq_mul,integral_add_left_eq_self,jacobian,mul_assoc]

end Coordinates
end Formlaere
