import Formlaere.Bell
import Formlaere.Coordinates

/-! Eit sett av tilstrekkelege vilkår for 3.1212. Med ei fast matrise
for krumminga kan me gjere eit lokalt koordinatskifte. Langt frå
minimumet brukar me ei eiga nedre grense for auken i vurderinga. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open MeasureTheory Real Filter Matrix Topology
open Bell Coordinates
variable {I : Type} [Fintype I] [DecidableEq I]

def quad (H : Matrix I I ℝ) (u : I → ℝ) : ℝ := u ⬝ᵥ (H *ᵥ u)

structure Peak (I : Type) [Fintype I] [DecidableEq I] where
  x : I → ℝ
  μ : (I → ℝ) → ℝ
  Φ : (I → ℝ) → ℝ
  H : Matrix I I ℝ
  B : Matrix I I ℝ
  cap : ℝ
  c : ℝ
  pos : 0 < μ x
  nonneg : ∀ y, 0 ≤ μ y
  bounded : ∀ y, μ y ≤ cap
  base : Continuous μ
  smooth : Continuous Φ
  fit : Bᵀ * H * B = 1
  rate : 0 < c
  floor : ∀ u, c * quad H u ≤ Φ (x+u) - Φ x
  expansion : ∀ u, Tendsto (fun t : ℝ => (Φ (x+t • u)-Φ x) / t^2)
      (𝓝[>] 0) (𝓝 (quad H u / 2))

omit [DecidableEq I] in
theorem scaled_quad (H : Matrix I I ℝ) (t : ℝ) (u : I → ℝ) :
    quad H (t • u) = t^2 * quad H u := by
  simp only [quad,Matrix.mulVec_smul,dotProduct_smul,smul_dotProduct,
    smul_eq_mul,pow_two,mul_assoc]

def stepSize (β : ℝ) := (√β)⁻¹
theorem small : Tendsto stepSize atTop (𝓝[>] 0) := by
  have sq : Tendsto (fun β : ℝ => √β) atTop atTop := by
    simp only [Real.sqrt_eq_rpow]
    exact tendsto_rpow_atTop (by norm_num)
  exact tendsto_inv_atTop_nhdsGT_zero.comp sq

theorem hs {β : ℝ} (p : 0 < β) : 0 < stepSize β := inv_pos.mpr (Real.sqrt_pos.mpr p)
theorem scale_eq {β : ℝ} (p : 0 < β) : stepSize β ^ 2 = β⁻¹ := by
  rw [stepSize,inv_pow,Real.sq_sqrt p.le]

variable (q : Peak I)

def weight (β : ℝ) (y : I → ℝ) := q.μ y * exp (-β * (q.Φ y - q.Φ q.x))
def localWeight (β : ℝ) (z : I → ℝ) := weight q β (step q.x q.B (stepSize β) z)

theorem weight_cont (β : ℝ) : Continuous (weight q β) :=
  q.base.mul (continuous_const.mul (q.smooth.sub continuous_const)).rexp

theorem local_cont (β : ℝ) : Continuous (localWeight q β) :=
  (weight_cont q β).comp (step_cont q.x q.B (stepSize β))

--@ 3.1212 | M | Etter skalering med den omvende kvadratrota av styrken går auken i vurdering gonga med styrken mot halvparten av summen av kvadrata i dei nye koordinatane.
theorem tangent (z : I → ℝ) :
    Tendsto (fun β => β * (q.Φ (step q.x q.B (stepSize β) z) - q.Φ q.x))
      atTop (𝓝 (square z / 2)) := by
  have t := (q.expansion (q.B *ᵥ z)).comp small
  rw [quad,congruence q.fit] at t
  refine t.congr' ?_
  filter_upwards [eventually_gt_atTop (0:ℝ)] with β hb
  simp only [Function.comp_apply,step,scale_eq hb,div_inv_eq_mul,mul_comm]

--@ 3.1212 | M | Den skalerte vekta går punktvis mot ei sams konstant gonger den kvadratiske tettleiken utan normering.
theorem limit (z : I → ℝ) :
    Tendsto (fun β => localWeight q β z) atTop (𝓝 (q.μ q.x * shape (1/2) z)) := by
  have s : Tendsto stepSize atTop (𝓝 0) := small.mono_right nhdsWithin_le_nhds
  have e : Tendsto (fun β => step q.x q.B (stepSize β) z) atTop (𝓝 q.x) := by
    simpa only [step,zero_smul,add_zero] using
      (s.smul_const (q.B *ᵥ z)).const_add q.x
  have h := (q.base.continuousAt.tendsto.comp e).mul (tangent q z).neg.rexp
  rw [show -(square z / 2) = -(1/2) * square z by ring] at h
  simpa only [localWeight,weight,shape,Function.comp_apply,neg_mul] using h

--@ 3.1212 | M | Den globale nedre grensa for vurderinga gjev ei felles øvre grense for vekta også langt frå minimumet. Ho gjeld ved kvar positiv styrke.
theorem envelope {β : ℝ} (hb : 0 < β) (z : I → ℝ) :
    0 ≤ localWeight q β z ∧ localWeight q β z ≤ q.cap * shape q.c z := by
  have h := mul_le_mul_of_nonneg_left (q.floor (stepSize β • (q.B *ᵥ z))) hb.le
  rw [scaled_quad,scale_eq hb,quad,congruence q.fit] at h
  have k : β * (q.c * (β⁻¹ * square z)) = q.c * square z := by field_simp
  change β * (q.c * (β⁻¹ * square z)) ≤ _ at h
  rw [k] at h
  unfold localWeight weight shape step
  refine ⟨mul_nonneg (q.nonneg _) (exp_pos _).le,?_⟩
  apply mul_le_mul (q.bounded _) _ (exp_pos _).le (q.pos.le.trans (q.bounded _))
  apply Real.exp_le_exp.mpr
  rw [neg_mul,neg_mul]
  exact neg_le_neg h

end Laplace
end Formlaere
