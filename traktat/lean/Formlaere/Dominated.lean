import Formlaere.Moments
import Formlaere.Peak
import Mathlib.MeasureTheory.Integral.DominatedConvergence

/-! Frå punktvis tilnærming av vekter til konvergens av dei
normerte momenta. Me har ei integrerbar grense fram til andre orden. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open Bell Coordinates MeasureTheory Real Filter Matrix Topology
variable {I : Type} [Fintype I] [DecidableEq I] (q : Peak I)
variable {f : (I → ℝ) → ℝ} {a : ℝ}

def majorant (f : (I → ℝ) → ℝ) (z : I → ℝ) := q.cap * ‖f z * shape q.c z‖

theorem finite (known : Data f a) : Integrable (majorant q f) :=
  (unnormalized known q.rate).norm.const_mul q.cap

theorem under (f : (I → ℝ) → ℝ) {β : ℝ} (hb : 0 < β) (z : I → ℝ) :
    ‖f z * localWeight q β z‖ ≤ majorant q f z := by
  obtain ⟨nn,le⟩ := envelope q hb z
  have pos : 0 < shape q.c z := exp_pos _
  rw [majorant,norm_mul,norm_mul,Real.norm_of_nonneg nn,Real.norm_of_nonneg pos.le,
      mul_left_comm q.cap]
  exact mul_le_mul_of_nonneg_left le (norm_nonneg _)

--@ 3.1213 | M | For kvart positivt val av styrke har både vekta og dei vekta momenta som vert nytta i grensa, endelege integral.
theorem finite_moment (known : Data f a) (ct : Continuous f) {β : ℝ} (hb : 0 < β) :
    Integrable (fun z => f z * localWeight q β z) :=
  (finite q known).mono' (ct.mul (local_cont q β)).aestronglyMeasurable
    (Filter.Eventually.of_forall (under q f hb))

def constant := q.μ q.x * size I (1/2)

theorem nonzero : 0 < constant q := mul_pos q.pos (size_pos I (by norm_num))

--@ 3.1213 | M | Eit kvadratisk overslag på heile rommet lèt oss flytte grensa inn i integralet for kvart av dei tre momenta. Ho er rekna utan å føresetje at variansane konvergerer.
theorem raw_limit (known : Data f a) (ct : Continuous f) :
    Tendsto (fun β => ∫ z, f z * localWeight q β z) atTop (𝓝 (constant q * a)) := by
  let l := fun z => q.μ q.x * (f z * shape (1/2) z)
  have e : (∫ z, l z) = constant q * a := by
    unfold l constant
    rw [integral_const_mul,gaussian known,mul_assoc]
  rw [← e]
  refine tendsto_integral_filter_of_dominated_convergence (majorant q f) ?_ ?_
    (finite q known) ?_
  · exact Eventually.of_forall (fun β => (ct.mul (local_cont q β)).aestronglyMeasurable)
  · filter_upwards [eventually_gt_atTop (0:ℝ)] with β hb
    exact Eventually.of_forall (under q f hb)
  · filter_upwards with z
    have d := (limit q z).const_mul (f z)
    rw [mul_left_comm (f z) (q.μ q.x)] at d
    exact d

def localMean (β : ℝ) (f : (I → ℝ) → ℝ) :=
  (∫ z, f z * localWeight q β z) / ∫ z, localWeight q β z

theorem normalizer :
    Tendsto (fun β => ∫ z, localWeight q β z) atTop (𝓝 (constant q)) := by
  simpa only [one_mul,mul_one] using raw_limit q (Bell.unit I) continuous_const

--@ 3.1213 | M | Normering fjernar både grunnvekta i minimumet og normeringsfaktoren for den kvadratiske forma. Nemnaren har ei strengt positiv grense i dei nye koordinatane.
theorem normalized (known : Data f a) (ct : Continuous f) :
    Tendsto (fun β => localMean q β f) atTop (𝓝 a) := by
  have h := (raw_limit q known ct).div (normalizer q) (nonzero q).ne'
  rwa [mul_div_cancel_left₀ _ (nonzero q).ne'] at h

end Laplace
end Formlaere
