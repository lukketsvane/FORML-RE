import Formlaere.Information
import Formlaere.Response

/-!
Grensa er vald til Eₚ Φ der p er fordelinga i 6.6. Grunnfordelinga
er positiv. Konkurrenten q kan ha null i nokre posisjonar. Når q er
null, er leddet i det relative entropimålet definert til null.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Information
open Real Choice Response

variable {X : Type} [Fintype X]

theorem log_cost {q p : ℝ} (hq : 0 ≤ q) (hp : 0 < p) (e : q ≠ p) :
    q-p < q * log (q/p) := by
  rcases hq.eq_or_lt with h|h
  · rw [← h,zero_mul]
    linarith
  have ne : p/q ≠ 1 := fun k => e ((div_eq_one_iff_eq h.ne').1 k).symm
  have b := mul_lt_mul_of_pos_left (log_lt_sub_one_of_pos (div_pos hp h) ne) h
  rw [mul_sub,mul_div_cancel₀ _ h.ne',mul_one,log_div hp.ne' h.ne'] at b
  rw [log_div h.ne' hp.ne']
  linarith

--@ 5.1104 5.11041 6.6011 | P | Kvar annan normert konkurrent har positivt KL-avvik frå ei positiv fordeling. Konkurrenten kan setje sannsynet for nokre former til null.
theorem strict {q p : X → ℝ} (hq : ∀ i, 0 ≤ q i) (hp : ∀ i, 0 < p i)
    (oneq : ∑ i, q i = 1) (onep : ∑ i, p i = 1) (ne : q ≠ p) : 0 < KL q p := by
  have zero : ∑ i, (q i - p i) = 0 := by
    rw [Finset.sum_sub_distrib,oneq,onep,sub_self]
  rw [← zero,KL]
  refine Finset.sum_lt_sum ?_ ?_
  · intro i _
    by_cases h : q i = p i
    · simp [h,div_self (hp i).ne']
    exact (log_cost (hq i) (hp i) h).le
  · obtain ⟨i,h⟩ := Function.ne_iff.mp ne
    exact ⟨i,Finset.mem_univ _,log_cost (hq i) (hp i) h⟩

variable [Nonempty X] {μ q : X → ℝ}

--@ 6.6 6.6011 6.612 | P | Kostnaden ved ei vilkårleg fordeling er summen av avstanden til den eksponentielle fordelinga og to kjende ledd for normalisering og venta spenning.
theorem separate (hm : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ)
    (sum : ∑ i, q i = 1) :
    KL q (prob μ φ β) = KL q μ + β * mean q φ + log (Z μ φ β) := by
  have z : ∑ i, q i * log (Z μ φ β) = log (Z μ φ β) := by
    rw [← Finset.sum_mul,sum,one_mul]
  calc
    _ = ∑ i, (q i * log (q i / μ i) + β * (q i * φ i) + q i * log (Z μ φ β)) := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : q i = 0
      · simp [h]
      rw [log_div h (prob_pos hm φ β i).ne',log_div h (hm i).ne',prob,
        log_div (raw_pos hm φ β i).ne' (Z_pos hm φ β).ne',raw,
        log_mul (hm i).ne' (exp_pos _).ne',log_exp]
      ring
    _ = _ := by rw [Finset.sum_add_distrib,Finset.sum_add_distrib,← Finset.mul_sum,z,mean,KL]

--@ 6.6011 | P | Eksakt skilnad i relativ entropi. Ved same venta spenning er meirkostnaden nett KL-avviket frå fordelinga i 6.6.
theorem price (hm : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ)
    (sum : ∑ i, q i = 1) :
    let p := prob μ φ β
    KL q μ - KL p μ = KL q p + β * (mean p φ - mean q φ) := by
  have z := separate hm φ β (sum_prob hm φ β)
  rw [agrees (prob_pos hm φ β)] at z
  dsimp only
  rw [separate hm φ β sum]
  linarith

--@ 6.6011 | P | Den valde fordelinga er den einaste som minimerer KL-avstanden til grunnfordelinga når venta spenning ikkje får overstige hennar eiga og β er ikkje-negativ.
theorem least (hm : ∀ i, 0 < μ i) {φ : X → ℝ} {β : ℝ} (hb : 0 ≤ β)
    (hq : ∀ i, 0 ≤ q i) (sum : ∑ i, q i = 1)
    (bound : mean q φ ≤ mean (prob μ φ β) φ) (ne : q ≠ prob μ φ β) :
    KL (prob μ φ β) μ < KL q μ := by
  have z := price hm φ β sum
  have pos := strict hq (prob_pos hm φ β) sum (sum_prob hm φ β) ne
  exact sub_pos.mp (z.symm ▸ add_pos_of_pos_of_nonneg pos (mul_nonneg hb (sub_nonneg.mpr bound)))

end Information
end Formlaere
