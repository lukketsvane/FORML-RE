import Formlaere.Origin

/-! Eit variansoverslag for alle endelege dimensjonar.
Kovariansen vert rekna med dei faktiske midla og den normerte
tettleiken over heile formrommet. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open Bell Coordinates MeasureTheory Real Filter Matrix Topology
variable {I : Type} [Fintype I] [DecidableEq I] (q : Peak I)
variable {β : ℝ}

def covariance (β : ℝ) (i j : I) :=
  average q β (fun y => (dev q i y - average q β (dev q i)) *
    (dev q j y - average q β (dev q j)))

theorem subtract (hp : 0 < β) (i j : I) :
    covariance q β i j =
      average q β (fun y => dev q i y * dev q j y) -
        average q β (dev q i) * average q β (dev q j) := by
  let a := average q β (dev q i)
  let b := average q β (dev q j)
  let w := weight q β
  have iv := (finite_moments q hp i j).1
  have jv := (finite_moments q hp j i).1
  have ij := (finite_moments q hp i j).2
  have u := law_exists q hp
  have e (y : I → ℝ) : (dev q i y - a) * (dev q j y - b) * w y =
      dev q i y * dev q j y * w y - b * (dev q i y * w y) -
      a * (dev q j y * w y) + a*b * w y := by ring
  change (∫ y, (dev q i y-a)*(dev q j y-b)*w y)/(∫ y, w y) = _
  simp only [e]
  have s : Integrable (fun y => dev q i y * dev q j y * w y - b * (dev q i y * w y)) :=
    ij.sub (iv.const_mul b)
  have t : Integrable (fun y => dev q i y * dev q j y * w y - b * (dev q i y * w y) -
      a * (dev q j y * w y)) := s.sub (jv.const_mul a)
  unfold w at *
  rw [integral_add t (u.1.const_mul (a*b)),
      integral_sub s (jv.const_mul a),
      integral_sub ij (iv.const_mul b),integral_const_mul,integral_const_mul,
      integral_const_mul]
  have z := u.2.ne'
  unfold a b average
  field_simp
  ring

--@ 3.1213 | M | Etter sentrering om det faktiske middelet, og med endelege moment, er kovariansen i dei nye koordinatane den gamle gonga med styrken.
theorem scaled (hp : 0 < β) (i j : I) :
    β * covariance q β i j =
      localMean q β (fun z => actual q i z * actual q j z) -
        localMean q β (actual q i) * localMean q β (actual q j) := by
  rw [subtract q hp,second q hp,means q hp,means q hp]
  have e (a b : ℝ) : (stepSize β * a)*(stepSize β * b) = β⁻¹*(a*b) := by
    rw [← scale_eq hp]
    ring
  rw [e,← mul_sub, mul_inv_cancel_left₀ hp.ne']

--@ 3.1213 | M | Under dei presise vilkåra i Peak går styrken gonga med kvar kovarians mot det tilsvarande elementet i den inverse krummingsmatrisa, i kvar endeleg dimensjon.
theorem limiting_covariance (i j : I) :
    Tendsto (fun β => β * covariance q β i j) atTop (𝓝 (q.H⁻¹ i j)) := by
  have h := (normalized q (transformed q.B i j) ((ac q i).mul (ac q j))).sub
    ((normalized q (projected q.B i) (ac q i)).mul (normalized q (projected q.B j) (ac q j)))
  rw [zero_mul,sub_zero] at h
  rw [Coordinates.inverse q.fit]
  refine h.congr' ?_
  filter_upwards [eventually_gt_atTop (0:ℝ)] with β hp
  exact (scaled q hp i j).symm

--@ 3.1214 | M | For ei kurve med uavhengig krumming k på ein akse går β gonger variansen mot 1/k. Krumminga på dei andre aksane kan ha frie kryssledd.
theorem one_axis (i : I) {k : ℝ} (kk : q.H i i = k) (pos : 0 < k)
    (sep : ∀ j, j ≠ i → q.H i j = 0) :
    Tendsto (fun β => β * covariance q β i i) atTop (𝓝 (1/k)) := by
  have inv : q.H * q.H⁻¹ = 1 := by
    rw [Coordinates.inverse q.fit]
    have h : q.B * (q.Bᵀ * q.H) = 1 := Matrix.mul_eq_one_comm.mp q.fit
    exact Matrix.mul_eq_one_comm.mpr (by rw [Matrix.mul_assoc,h])
  have r := congrArg (fun M => M i i) inv
  simp only [Matrix.mul_apply,Matrix.one_apply_eq] at r
  rw [Finset.sum_eq_single_of_mem i (Finset.mem_univ _)
    (fun j _ h => by rw [sep j h,zero_mul]),kk] at r
  have e : q.H⁻¹ i i = 1/k := (eq_div_iff pos.ne').mpr (by rwa [mul_comm])
  rw [← e]
  exact limiting_covariance q i i

end Laplace
end Formlaere
