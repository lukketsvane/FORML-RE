import Formlaere.Response
import Mathlib.Analysis.Calculus.Deriv.MeanValue

/-! Frå lokalt forteikn til alle endelege endringar. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Response
open Choice Real
variable {X : Type} [Fintype X] [Nonempty X] {μ : X → ℝ}

--@ 6.645 6.712 | P | Same rekkjefølgje er nok for alle aukar i fri vekt. Avvika kan ha ulik skala og det kan vere band.
theorem ordered (hm : ∀ x, 0 < μ x) (f g : X → ℝ)
    (order : ∀ i j, 0 ≤ (f i-f j)*(g i-g j)) :
    Antitone (expectation μ f g) := by
  apply antitone_of_deriv_nonpos
  · exact fun t => (response hm f g t).differentiableAt
  · intro t
    rw [(response hm f g t).deriv]
    exact neg_nonpos.mpr (ordered_cov (fun i => (prob_pos hm f t i).le)
      (sum_prob hm f t) f g order)

--@ 6.643 | P | Veks middelestimatet ved auke av den tilhøyrande frie vekta, kan ikkje begge målingane vere modellverdiane med dei andre ledda faste.
theorem contradiction {t u x y : ℝ} (hm : ∀ i, 0 < μ i) (f : X → ℝ)
    (h : t ≤ u) (inc : x < y) :
    ¬ (expectation μ f f t = x ∧ expectation μ f f u = y) := by
  rintro ⟨rfl,rfl⟩
  exact (not_lt.mpr (ordered hm f f (fun _ _ => mul_self_nonneg _) h)) inc

theorem risk_ordered (hm : ∀ i, 0 < μ i) (f e : X → ℝ) (ε : ℝ)
    (order : ∀ i j, 0 ≤ (f i-f j)*(e i-e j)) :
    Antitone (expectation μ f (risk e ε)) := by
  apply ordered hm
  intro i j
  unfold risk
  split_ifs with a b b
  · simp
  · have h : 0 < e i - e j := by linarith
    have k : 0 ≤ f i - f j := nonneg_of_mul_nonneg_left (order i j) h
    simpa using k
  · have h : 0 < e j - e i := by linarith
    have k : 0 ≤ f j - f i := nonneg_of_mul_nonneg_left (order j i) h
    linarith
  · simp

--@ 6.6451 | P | Flyttar me vekt frå m til k, er den nye retninga skilnaden k−m, skalert med styrke og innverknad. Dei andre ledda må stå fast.
theorem moving (hm : ∀ x, 0 < μ x) (k m g : X → ℝ) (β w t : ℝ) :
    HasDerivAt (fun s => expectation μ (fun x => k x-m x) g (β*w*s))
      (-β*w * cov (prob μ (fun x => k x-m x) (β*w*t)) g (fun x => k x-m x)) t := by
  have h := (response hm (fun x => k x-m x) g (β*w*t)).comp t
    ((hasDerivAt_id' t).const_mul (β*w))
  convert h using 1
  ring

theorem care_difference (hm : ∀ x, 0 < μ x) (other own : X → ℝ)
    {β w : ℝ} (hb : 0 ≤ β) (hw : 0 ≤ w) :
    Antitone (fun s => expectation μ (fun x => other x-own x)
       (fun x => other x-own x) (β*w*s)) := by
  intro a b le
  exact ordered hm _ _ (fun _ _ => mul_self_nonneg _)
    (mul_le_mul_of_nonneg_left le (mul_nonneg hb hw))

--@ 6.643 6.6451 | D | To alternativ med normert vekt. Meir vekt på det første avviket kan auke det første avviket i middel.
theorem transfer_counterexample :
    ∃ p k m : Bool → ℝ, (∀ x, 0 < p x) ∧ (∀ x, 0 ≤ k x ∧ 0 ≤ m x) ∧
      mean (prob p (fun x => (1/4)*k x+(3/4)*m x) (log 2)) k = 4/129 ∧
      mean (prob p (fun x => (1/2)*k x+(1/2)*m x) (log 2)) k = 4/65 ∧ (4/129 : ℝ) < 4/65 := by
  let k := fun b : Bool => if b then (4:ℝ) else 0
  let m := fun b : Bool => if b then (8:ℝ) else 0
  have two : exp (log 2) = 2 := exp_log (by norm_num)
  have ex7 : exp (-(log 2 * 7)) = 1/128 := by
    rw [exp_neg,mul_comm,show (7:ℝ) = (7:ℕ) by norm_num,exp_nat_mul,two]
    norm_num
  have ex6 : exp (-(log 2 * 6)) = 1/64 := by
    rw [exp_neg,mul_comm,show (6:ℝ) = (6:ℕ) by norm_num,exp_nat_mul,two]
    norm_num
  refine ⟨fun _ => 1,k,m,fun _ => zero_lt_one,?_,?_,?_,by norm_num⟩
  · intro b; cases b <;> norm_num [k,m]
  · norm_num [mean,prob,Z,raw,k,m,Fintype.sum_bool,ex7]
  · norm_num [mean,prob,Z,raw,k,m,Fintype.sum_bool,ex6]

end Response
end Formlaere
