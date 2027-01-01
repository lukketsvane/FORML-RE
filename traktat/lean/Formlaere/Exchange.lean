import Formlaere.Tails
import Mathlib.MeasureTheory.Function.Jacobian

/-! Eit variabelskifte byter om sannsyn og bidrag til variansen.
Det gjeld for kvart målbart utval før me lèt styrken vekse. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open MeasureTheory Real Filter Topology Set

theorem exchange (β : ℝ) {s : Set ℝ} (ms : MeasurableSet s) (nz : 0 ∉ s) :
    contribution s β = portion ((fun x : ℝ => x⁻¹) '' s) β := by
  have der (x : ℝ) (hx : x ∈ s) :
      HasDerivWithinAt (fun y : ℝ => y⁻¹) (-(x^2)⁻¹) s x :=
    (hasDerivAt_inv (show x ≠ 0 by rintro rfl; exact nz hx)).hasDerivWithinAt
  have tr := integral_image_eq_integral_abs_deriv_smul (f' := fun x => -(x^2)⁻¹)
    ms der inv_injective.injOn (w β)
  rw [contribution,portion,tr]
  congr 1
  apply setIntegral_congr_fun ms
  intro x hx
  have ne : x ≠ 0 := by rintro rfl; exact nz hx
  simp only [abs_neg,abs_inv,abs_of_nonneg (sq_nonneg x),smul_eq_mul]
  rw [← (paired ne β).2.2,div_eq_inv_mul]

theorem two_marks (β : ℝ) {r : ℝ} (hr : 0 < r) :
    contribution (inside r)ᶜ β = portion (inside r⁻¹) β := by
  have nz : 0 ∉ (inside r)ᶜ := by simp [inside,hr.le]
  rw [exchange β (measurable r).compl nz,portion,portion]
  congr 1
  apply setIntegral_congr_set
  have hz : ∀ᵐ x : ℝ, x ≠ 0 := by rw [ae_iff]; simp
  refine EventuallyEq.trans ?_ (Ioo_ae_eq_Icc (a := -r⁻¹) (b := r⁻¹) (μ := volume)
    |>.trans (show Icc (-r⁻¹) r⁻¹ =ᶠ[ae volume] inside r⁻¹ from
      Eventually.of_forall (fun x => propext abs_le.symm)))
  filter_upwards [hz] with x hx
  apply propext
  change x ∈ (fun t : ℝ => t⁻¹) '' (inside r)ᶜ ↔ x ∈ Ioo (-r⁻¹) r⁻¹
  rw [mem_Ioo,← abs_lt]
  constructor
  · rintro ⟨y,hy,rfl⟩
    have gt : r < |y| := lt_of_not_ge hy
    rw [abs_inv,inv_lt_inv₀ (hr.trans gt) hr]
    exact gt
  · intro l
    refine ⟨x⁻¹,?_,inv_inv x⟩
    change ¬ |x⁻¹| ≤ r
    rw [abs_inv,not_le,lt_inv_comm₀ hr (abs_pos.mpr hx)]
    exact l

end Reciprocal
end Formlaere
