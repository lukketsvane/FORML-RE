import Formlaere.Choice

/-! Eit endeleg utfallsrom med strengt positive sannsyn. Grensa
i 5.11041 gjeld prediksjon i modellen, også når tapet vert målt
på ein heilt annan skala. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Information
open Real
variable {X : Type} [Fintype X]

def KL (q p : X → ℝ) := ∑ x, q x * log (q x / p x)

--@ 5.1104 5.11041 | P | For positive, normerte sannsyn i eit endeleg rom kan Kullback–Leibler-avviket aldri vere negativt.
theorem nonnegative {q p : X → ℝ} (hq : ∀ i, 0 < q i) (hp : ∀ i, 0 < p i)
    (oneq : ∑ i, q i = 1) (onep : ∑ i, p i = 1) : 0 ≤ KL q p := by
  have zero : ∑ i, (q i - p i) = 0 := by
    rw [Finset.sum_sub_distrib,oneq,onep,sub_self]
  rw [← zero,KL]
  apply Finset.sum_le_sum
  intro i _
  have bound := mul_le_mul_of_nonneg_left (log_le_sub_one_of_pos (div_pos (hp i) (hq i))) (hq i).le
  rw [mul_sub,mul_div_cancel₀ _ (hq i).ne',mul_one,log_div (hp i).ne' (hq i).ne'] at bound
  rw [log_div (hq i).ne' (hp i).ne']
  linarith

--@ 5.1104 5.11041 | P | Når den estimerte fordelinga er den rette, er prediksjonsfeilen null.
theorem agrees {p : X → ℝ} (hp : ∀ i, 0 < p i) : KL p p = 0 := by
  apply Finset.sum_eq_zero
  intro i _
  rw [div_self (hp i).ne',log_one,mul_zero]

--@ 5.11041 | P | Variasjonell fri energi er overraskinga pluss KL-avviket til den vilkårsbundne fordelinga. Her er p den vilkårsbundne fordelinga og z sannsynet for observasjonen.
theorem split_free {q p : X → ℝ} {z : ℝ} (hq : ∀ i, 0 < q i) (hp : ∀ i, 0 < p i)
    (oneq : ∑ i, q i = 1) (hz : 0 < z) :
    KL q (fun i => z*p i) = KL q p - log z := by
  have e : (∑ i, q i * log z) = log z := by rw [← Finset.sum_mul,oneq,one_mul]
  calc
    _ = ∑ i, (q i * log (q i / p i) - q i * log z) := by
      apply Finset.sum_congr rfl
      intro i _
      rw [log_div (hq i).ne' (mul_pos hz (hp i)).ne', log_mul hz.ne' (hp i).ne',
        log_div (hq i).ne' (hp i).ne']
      ring
    _ = _ := by rw [Finset.sum_sub_distrib,e,KL]

--@ 5.11041 | P | Overraskinga er høgst den variasjonelle frie energien. Likskap er mogleg.
theorem surprise {q p : X → ℝ} {z : ℝ} (hq : ∀ i, 0 < q i) (hp : ∀ i, 0 < p i)
    (oneq : ∑ i, q i = 1) (onep : ∑ i, p i = 1) (hz : 0 < z) :
    -log z ≤ KL q (fun i => z*p i) := by
  rw [split_free hq hp oneq hz]
  linarith [nonnegative hq hp oneq onep]

--@ 5.11041 6.713 | D | Same nøyaktige føreseiing med vilkårleg stor venta skade. Avvika vert rekna med ulike funksjonar av utfallet.
theorem loss (a : ℝ) :
    ∃ p : Bool → ℝ, (∀ i, 0 < p i) ∧ (∑ i, p i) = 1 ∧ KL p p = 0 ∧
      ∑ i, p i*a = a := by
  refine ⟨fun _ => 1/2,fun _ => by norm_num,by norm_num [Fintype.sum_bool],
    agrees (fun _ => by norm_num),?_⟩
  rw [Fintype.sum_bool]
  ring

/-- Kvar av dei to områda vert koda ved eit endeleg mål.
'I' og 'E' står for dei to målte verdiane, 'B' for verdien på grensa. -/
def Blanket (joint a b z : ℝ) := joint * z = a*b

--@ 5.115 | M | Gjeve positiv masse for grensetilstanden er den einskilde faktoriseringa av vilkårsbundne sannsyn ekvivalent med produktforma. Statistisk faktorisering gjev i seg sjølv inga tidsretning.
theorem conditional {joint a b z : ℝ} (hz : 0 < z) :
    Blanket joint a b z ↔ joint/z = (a/z)*(b/z) := by
  unfold Blanket
  field_simp
  simpa only [mul_assoc] using (mul_left_inj' hz.ne' (a := joint*z) (b := a*b)).symm

--@ 5.115 5.1152 | M | Byter ein om indre og ytre, er alle slike likskapar uendra.
theorem symmetric (j a b z : ℝ) : Blanket j a b z ↔ Blanket j b a z := by
  rw [Blanket,Blanket,mul_comm a b]

end Information
end Formlaere
