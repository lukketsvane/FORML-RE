import Formlaere.Choice

/-!
Ein følgje av alternativ kan ha to ulike vurderingar sjølv når dei
til sist gjev omtrent same sannsyn. Det er skilnaden i log-odds som
skal bli liten. Grunnvektene får skifte frå forsøk til forsøk.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Sensitivity
open Real Choice Filter Topology
variable {X N : Type} [Fintype X] [Nonempty X]

theorem bound {μ : X → ℝ} (pos : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ) (x : X) :
    prob μ φ β x ≤ 1 := by
  calc
    _ ≤ ∑ y, prob μ φ β y := Finset.single_le_sum (fun y _ => (prob_pos pos φ β y).le)
      (Finset.mem_univ _)
    _ = _ := sum_prob pos φ β

theorem twist {μ : X → ℝ} (pos : ∀ i, 0 < μ i) (φ ψ : X → ℝ) (β : ℝ) (x y : X) :
    prob μ φ β x * prob μ ψ β y - prob μ φ β y * prob μ ψ β x =
    (exp (β*(φ y - ψ y)-β*(φ x - ψ x))-1) * (prob μ φ β y * prob μ ψ β x) := by
  have e : prob μ φ β x * prob μ ψ β y / (prob μ φ β y * prob μ ψ β x) =
      exp (β*(φ y - ψ y)-β*(φ x - ψ x)) := by
    rw [mul_div_mul_comm,odds pos,odds pos,mul_mul_mul_comm,
        div_mul_div_cancel₀ (pos y).ne',div_self (pos x).ne',one_mul,← exp_add]
    congr 1
    ring
  have h := (div_eq_iff (mul_pos (prob_pos pos φ β y) (prob_pos pos ψ β x)).ne').mp e
  rw [h,sub_mul,one_mul]

--@ 6.74 6.741 | P | For ei endeleg mengd alternativ er det nok at styrken gonger endringa i vurderinga går mot null i kvar posisjon. Sjølve grunnvektene treng inga grense.
theorem transfer {L : Filter N} {μ φ ψ : N → X → ℝ} {β : N → ℝ}
    (pos : ∀ n i, 0 < μ n i)
    (close : ∀ x, Tendsto (fun n => β n * (φ n x - ψ n x)) L (𝓝 0)) (x : X) :
    Tendsto (fun n => prob (μ n) (φ n) (β n) x - prob (μ n) (ψ n) (β n) x)
      L (𝓝 0) := by
  let p n := prob (μ n) (φ n) (β n)
  let q n := prob (μ n) (ψ n) (β n)
  have pair (y : X) : Tendsto (fun n => p n x * q n y - p n y * q n x) L (𝓝 0) := by
    have lim : Tendsto (fun n =>
        |exp (β n * (φ n y-ψ n y)-β n * (φ n x-ψ n x))-1|) L (𝓝 0) := by
      simpa using (((close y).sub (close x)).rexp.sub_const (1:ℝ)).abs
    apply squeeze_zero_norm _ lim
    intro n
    have h : p n y * q n x ≤ 1 :=
      mul_le_one₀ (bound (pos n) _ _ y) (prob_pos (pos n) _ _ x).le (bound (pos n) _ _ x)
    have h' : 0 ≤ p n y * q n x :=
      mul_nonneg (prob_pos (pos n) _ _ y).le (prob_pos (pos n) _ _ x).le
    rw [Real.norm_eq_abs]
    dsimp only [p,q]
    rw [twist (pos n),abs_mul,abs_of_nonneg h']
    exact mul_le_of_le_one_right (abs_nonneg _) h
  have s (n : N) : (∑ y, (p n x * q n y - p n y * q n x)) = p n x - q n x := by
    rw [Finset.sum_sub_distrib,← Finset.mul_sum,← Finset.sum_mul]
    simp only [p,q,sum_prob (pos n),one_mul,mul_one]
  simpa only [s,Finset.sum_const_zero] using
    (tendsto_finset_sum Finset.univ (fun y _ => pair y))

end Sensitivity
end Formlaere
