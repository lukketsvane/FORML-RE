import Formlaere.Laplace

/-! Eit kvadrat på heile rommet. Her er ikkje overslaget asymptotisk.
Det er likskap ved kvar positiv styrke. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open Bell Coordinates MeasureTheory Real Filter Matrix Topology
variable {I : Type} [Fintype I] [DecidableEq I] (q : Peak I) {β : ℝ}

def Flat := ∀ y, q.μ y = q.μ q.x
def Quadratic := ∀ u, q.Φ (q.x+u) - q.Φ q.x = quad q.H u / 2

theorem exact_weight (flat : Flat q) (squareCost : Quadratic q) (hb : 0 < β) (z : I → ℝ) :
    localWeight q β z = q.μ q.x * shape (1/2) z := by
  rw [localWeight,weight,flat,step,squareCost,scaled_quad,scale_eq hb,
    quad,congruence q.fit,shape,square]
  congr 2
  field_simp
  ring

theorem exact_moment (flat : Flat q) (squareCost : Quadratic q) (hb : 0 < β)
    {f : (I → ℝ) → ℝ} {a : ℝ} (known : Data f a) :
    (∫ z, f z * localWeight q β z) = constant q * a := by
  simp only [exact_weight q flat squareCost hb]
  simp_rw [mul_left_comm (f _) (q.μ q.x)]
  rw [integral_const_mul,gaussian known,constant,mul_assoc]

theorem exact_mean (flat : Flat q) (squareCost : Quadratic q) (hb : 0 < β)
    {f : (I → ℝ) → ℝ} {a : ℝ} (known : Data f a) :
    localMean q β f = a := by
  have n := exact_moment q flat squareCost hb (Bell.unit I)
  simp only [one_mul,mul_one] at n
  rw [localMean,n,exact_moment q flat squareCost hb known,mul_div_cancel_left₀ _
    (nonzero q).ne']

--@ 3.1213 | M | For ei eksakt kvadratisk vurdering på heile rommet og konstant grunnvekt er kvart element i kovariansmatrisa lik det tilsvarande elementet i den inverse krummingsmatrisa delt på styrken.
theorem exact_covariance (flat : Flat q) (squareCost : Quadratic q) (hb : 0 < β) (i j : I) :
    covariance q β i j = q.H⁻¹ i j / β := by
  apply (eq_div_iff hb.ne').mpr
  rw [mul_comm,scaled q hb]
  unfold actual
  rw [
    exact_mean q flat squareCost hb (transformed q.B i j),
    exact_mean q flat squareCost hb (projected q.B i),
    exact_mean q flat squareCost hb (projected q.B j),
    zero_mul,sub_zero,Coordinates.inverse q.fit]

omit [DecidableEq I] in
theorem quad_ct (H : Matrix I I ℝ) : Continuous (quad H) := by
  unfold quad Matrix.mulVec dotProduct
  fun_prop

def plain (x : I → ℝ) (H B : Matrix I I ℝ) (e : Bᵀ * H * B = 1) : Peak I where
  x := x
  μ := fun _ => 1
  Φ := fun y => quad H (y - x)/2
  H := H
  B := B
  cap := 1
  c := 1/2
  pos := zero_lt_one
  nonneg := fun _ => zero_le_one
  bounded := fun _ => le_rfl
  base := continuous_const
  smooth := ((quad_ct H).comp (continuous_id.sub continuous_const)).div_const _
  fit := e
  rate := by norm_num
  floor := fun u => by simp [quad]; linarith
  expansion := fun u => by
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with t ht
    have p : 0 < t := ht
    simp only [add_sub_cancel_left,sub_self,scaled_quad,show quad H 0 = 0 by simp [quad],
      zero_div,sub_zero]
    field_simp
    ring

--@ 3.1213 | M | Det kvadratiske dømet oppfyller alle vilkåra i den generelle grensesetninga og gjev den oppførte kovariansen i dei opphavlege koordinatane.
theorem example_law (x : I → ℝ) (H B : Matrix I I ℝ) (e : Bᵀ * H * B = 1)
    (hb : 0 < β) (i j : I) : covariance (plain x H B e) β i j = H⁻¹ i j / β := by
  apply exact_covariance (plain x H B e) (fun _ => rfl) _ hb
  intro u
  simp [plain,quad]

--@ 6.632 | D | Doblar me ei vekt og halverer krumminga til bidraget, står heile tettleiken ved lag i det eine kvadratiske bidraget. Heller ikkje ei full avlesing av spreiinga skil tilfella.
theorem hidden_weight (β w h : ℝ) :
    Spread.density 2 (β*(2*w)*(h/2)/2) = Spread.density 2 (β*w*h/2) := by
  rw [show β*(2*w)*(h/2)/2 = β*w*h/2 by ring]

end Laplace
end Formlaere
