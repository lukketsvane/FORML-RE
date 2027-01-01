import Formlaere.Transfer

/-! Eit steg i den reversible utforskinga. Når eit forslag har vekt
null, har heile straumen i den retninga vekt null. Sameleis når det
manglar retursteg. Resten av massen vert verande i utgangspunktet. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Dynamics
open Choice Real
variable {X : Type}

def accept (p : X → ℝ) (q : X → X → ℝ) (x y : X) :=
  min 1 (p y*q y x/(p x*q x y))
def moved (p : X → ℝ) (q : X → X → ℝ) (x y : X) :=
  q x y * accept p q x y

--@ 5.703 6.62 | P | Utan forslag attende er den reversible aksepten null.
theorem no_return {q : X → X → ℝ} (p : X → ℝ) {x y : X}
    (h : q y x = 0) : accept p q x y = 0 := by
  simp [accept,h]

theorem min_flow {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    a * min 1 (b/a) = min a b := by
  rcases ha.eq_or_lt with e|h
  · rw [← e,zero_mul,min_eq_left hb]
  rw [mul_min_of_nonneg _ _ ha,mul_one,mul_div_cancel₀ _ h.ne']

variable {p : X → ℝ} {q : X → X → ℝ}

--@ 5.701 5.7031 6.62 | P | Akseptert straum er den minste av dei to framlagde straumane i kvar retning.
theorem flux (hp : ∀ x, 0 ≤ p x) (hq : ∀ x y, 0 ≤ q x y) (x y : X) :
    p x * moved p q x y = min (p x*q x y) (p y*q y x) := by
  rw [moved,accept,← mul_assoc]
  exact min_flow (mul_nonneg (hp x) (hq x y)) (mul_nonneg (hp y) (hq y x))

theorem moved_range (hp : ∀ x, 0 ≤ p x) (hq : ∀ x y, 0 ≤ q x y) (x y : X) :
    0 ≤ moved p q x y ∧ moved p q x y ≤ q x y := by
  constructor
  · exact mul_nonneg (hq x y) (le_min zero_le_one
      (div_nonneg (mul_nonneg (hp y) (hq y x)) (mul_nonneg (hp x) (hq x y))))
  · calc
      _ ≤ q x y * 1 := mul_le_mul_of_nonneg_left (min_le_left _ _) (hq x y)
      _ = _ := mul_one _

variable [Fintype X]

--@ 5.701 5.7031 6.62 | P | Set ein inn den normaliserte fordelinga, vert aksepten nøyaktig den i boka med faktoren r frå forslag og grunnvekter.
theorem gibbs_accept [Nonempty X] {μ : X → ℝ}
    (hm : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ) (q : X → X → ℝ) (x y : X) :
    accept (prob μ φ β) q x y =
      min 1 (μ y*q y x/(μ x*q x y)*exp (-β*(φ y - φ x))) := by
  rw [accept,mul_div_mul_comm,odds hm,mul_div_mul_comm (μ y),mul_right_comm,
      show β*(φ x-φ y) = -β*(φ y-φ x) by ring]

variable [DecidableEq X]

def hold (a : X → X → ℝ) (x y : X) :=
  a x y + if x = y then 1 - ∑ z, a x z else 0

--@ 5.701 6.62 | P | Etter at restmassen er lagd på diagonalen, summerer kvar rad til éin.
theorem hold_sum (a : X → X → ℝ) (x : X) : ∑ y, hold a x y = 1 := by
  simp [hold,Finset.sum_add_distrib]

--@ 5.701 6.62 | P | Når forslagsmassane er ikkje-negative og summerer til høgst éin, har steget berre ikkje-negative sannsyn.
theorem transition_nonnegative (hp : ∀ x, 0 ≤ p x) (hq : ∀ x y, 0 ≤ q x y)
    (stochastic : ∀ x, ∑ y, q x y ≤ 1) (x y : X) :
    0 ≤ hold (moved p q) x y := by
  apply add_nonneg (moved_range hp hq x y).1
  split
  · exact sub_nonneg.mpr (le_trans
      (Finset.sum_le_sum (fun z _ => (moved_range hp hq x z).2)) (stochastic x))
  · exact le_rfl

--@ 6.62 | P | Detaljert balanse på alle par, også der eit forslag har sannsyn null.
theorem balance (hp : ∀ x, 0 ≤ p x) (hq : ∀ x y, 0 ≤ q x y) (x y : X) :
    p x * hold (moved p q) x y = p y * hold (moved p q) y x := by
  by_cases e : x = y
  · subst y; rfl
  · simp only [hold, e, Ne.symm e, if_false, add_zero, flux hp hq]
    exact min_comm _ _

omit [DecidableEq X] in
--@ 6.62 | P | Detaljert balanse og normerte rader gjev ei stasjonær fordeling, også når nettet ikkje heng saman.
theorem invariant {a : X → X → ℝ}
    (h : ∀ x y, p x * a x y = p y * a y x) (total : ∀ x, ∑ y, a x y = 1) (y : X) :
    ∑ x, p x * a x y = p y := by
  calc
    _ = ∑ x, p y * a y x := Finset.sum_congr rfl fun x _ => h x y
    _ = _ := by rw [← Finset.mul_sum,total,mul_one]

--@ 6.62 | P | Fordelinga i 6.6 er stasjonær for steget i kjernelikninga med reversibel utforsking. Det gjeld også når nettet ikkje heng saman.
theorem gibbs_stationary [Nonempty X] {μ : X → ℝ}
    (hm : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ) (hq : ∀ x y, 0 ≤ q x y) (y : X) :
    ∑ x, prob μ φ β x * hold (moved (prob μ φ β) q) x y = prob μ φ β y :=
  invariant (balance (fun i => (prob_pos hm φ β i).le) hq) (hold_sum _) y

omit [DecidableEq X] in
--@ 5.72 6.622 6.6221 | P | Med ein barriere på minst h og symmetrisk forhold r = 1 er sannsynet for å gå ut i eitt steg høgst exp(−βh).
theorem exit_prob (proposal cost : X → ℝ) {β h : ℝ} (hb : 0 ≤ β)
    (hp : ∀ i, 0 ≤ proposal i) (sum : ∑ i, proposal i ≤ 1) (barrier : ∀ i, h ≤ cost i) :
    (∑ i, proposal i * min 1 (exp (-β*cost i))) ≤ exp (-β*h) := by
  calc
    _ ≤ ∑ i, proposal i * exp (-β*h) := by
      apply Finset.sum_le_sum
      intro i _
      exact mul_le_mul_of_nonneg_left ((min_le_right _ _).trans
        (exp_le_exp.mpr (mul_le_mul_of_nonpos_left (barrier i) (neg_nonpos.mpr hb)))) (hp i)
    _ ≤ _ := by
      rw [← Finset.sum_mul]
      exact mul_le_of_le_one_left (exp_pos _).le sum

--@ 6.622 6.6221 | P | Ved positiv, fast utgangssjanse og geometrisk ventetid er den inverse sjansen minst exp(βh). Sjansar lik null høyrer ikkje til den endelege brøken.
theorem dwell {rate β h : ℝ} (pos : 0 < rate) (le : rate ≤ exp (-β*h)) :
    exp (β*h) ≤ 1/rate := by
  rw [neg_mul,exp_neg] at le
  rw [one_div]
  exact (le_inv_comm₀ (exp_pos _) pos).2 le

end Dynamics
end Formlaere
