import Mathlib.Analysis.Calculus.Gradient.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-!
Eit kvadrat er gjeve ved to vinkelrette vektorar av same positive lengd
ut frå eit hjørne. Diagonalen har vektor u+v. I det motsette hjørnet har
alle tre vektorane motsett forteikn. Indreproduktet er gjeve på førehand.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Geometry
open Real
open scoped RealInnerProductSpace
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def angle (u v : E) := arccos (⟪u,v⟫ / (‖u‖ * ‖v‖))

theorem diagonal {u v : E} (hn : u ≠ 0) (he : ‖u‖ = ‖v‖) (h : ⟪u,v⟫ = 0) :
    angle u v = π / 2 ∧ angle u (u+v) = π / 4 ∧ angle (u+v) v = π / 4 := by
  have n : 0 < ‖u‖ := norm_pos_iff.mpr hn
  have a : ‖u+v‖ = √2 * ‖u‖ := by
    have d : ‖u+v‖^2 = 2 * ‖u‖^2 := by rw [norm_add_sq_real,h,← he]; ring
    rw [← sqrt_sq (norm_nonneg (u+v)),d,sqrt_mul (by norm_num : (0:ℝ) ≤ 2),sqrt_sq n.le]
  have c : ‖u‖^2 / (‖u‖ * (√2 * ‖u‖)) = cos (π/4) := by
    have r : 0 < √2 := by positivity
    rw [cos_pi_div_four]
    field_simp
    nlinarith [sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]
  have q : arccos (cos (π/4)) = π/4 := arccos_cos (by positivity) (by linarith [pi_pos])
  unfold angle
  rw [h,zero_div,arccos_zero,inner_add_right,h,real_inner_self_eq_norm_sq,
    inner_add_left,h,real_inner_self_eq_norm_sq,← he,zero_add,add_zero,a,mul_comm (√2 * ‖u‖) ‖u‖,c,q]
  exact ⟨rfl,rfl,rfl⟩

--@ 1.0211 1.2221 1.2222 1.2224 | P | For kvart kvadrat med positiv sidelengd halverer same diagonal dei rette vinklane i begge endane. Ingen bestemt sidelengd eller orientering er vald.
theorem both_corners {u v : E} (hn : u ≠ 0) (he : ‖u‖ = ‖v‖) (h : ⟪u,v⟫ = 0) :
    angle u v = π/2 ∧ angle u (u+v) = π/4 ∧ angle (u+v) v = π/4 ∧
    angle (-u) (-v) = π/2 ∧ angle (-u) (-(u+v)) = π/4 ∧ angle (-(u+v)) (-v) = π/4 := by
  obtain ⟨r,p,q⟩ := diagonal hn he h
  simp only [angle,inner_neg_neg,norm_neg] at *
  exact ⟨r,p,q,r,p,q⟩

--@ 3.101 | P | Mellom alle einingsretningar minimerer den normerte negative gradienten den lineære endringa. Med annan metrikk kan retninga vere ei anna.
theorem steepest [CompleteSpace E] {f : E → ℝ} {g x : E} (h : HasGradientAt f g x)
    (hg : g ≠ 0) :
    let down := ‖g‖⁻¹ • (-g)
    ‖down‖ = 1 ∧ fderiv ℝ f x down = -‖g‖ ∧
    ∀ v : E, ‖v‖ = 1 → fderiv ℝ f x down ≤ fderiv ℝ f x v := by
  have n : 0 < ‖g‖ := norm_pos_iff.mpr hg
  have dr (v : E) : fderiv ℝ f x v = ⟪g,v⟫ := by rw [h.hasFDerivAt.fderiv]; rfl
  have e : fderiv ℝ f x (‖g‖⁻¹ • (-g)) = -‖g‖ := by
    rw [dr,real_inner_smul_right,inner_neg_right,real_inner_self_eq_norm_sq]
    field_simp
    ring
  refine ⟨?_,e,?_⟩
  · rw [norm_smul,norm_neg,Real.norm_eq_abs,abs_of_pos (inv_pos.mpr n),inv_mul_cancel₀ n.ne']
  · intro v hv
    have t : |⟪g,v⟫| ≤ ‖g‖ * ‖v‖ := by
      rw [← Real.norm_eq_abs]
      exact norm_inner_le_norm (𝕜 := ℝ) g v
    rw [hv,mul_one] at t
    rw [e,dr v]
    exact (abs_le.mp t).1

end Geometry
end Formlaere
