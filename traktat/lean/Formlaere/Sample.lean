import Formlaere.Range

/-!
Eit sannsyn og eit observert tal på treff må haldast frå kvarandre.
Eit svar kan avhenge av alt som er observert før det. Først i siste
dømet er dei einskilde forsøka like og uavhengige.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Sample
open Experiment

abbrev Forecast := List Bool → ℝ
def Positive (p : Forecast) := ∀ h, 0 < p h ∧ p h < 1

/-- h har det sist observerte utfallet fremst. xs er resten i tidsorden. -/
def weight (p : Forecast) (h : List Bool) : List Bool → ℝ
  | [] => 1
  | x :: xs => (if x then p h else 1-p h) * weight p (x::h) xs

theorem positive {p : Forecast} (h : Positive p) (past xs : List Bool) :
    0 < weight p past xs := by
  induction xs generalizing past with
  | nil => simp [weight]
  | cons x xs ih =>
    rw [weight]
    apply mul_pos _ (ih _)
    split
    · exact (h past).1
    · exact sub_pos.mpr (h past).2

--@ 7.3214 | P | Ein avgjerdsregel som aldri forkastar det første av to slike framlegg på ei mogleg rekkje, kan heller ikkje skilje det andre frå det første med visse.
theorem no_certainty {p q : Forecast} (hp : Positive p) (hq : Positive q)
    (reject : List Bool → Prop)
    (no_wrong : ∀ xs, 0 < weight p [] xs → ¬ reject xs) :
    ∀ xs, 0 < weight q [] xs ∧ ¬ reject xs :=
  fun xs => ⟨positive hq _ _,no_wrong xs (positive hp _ _)⟩

--@ 7.311 7.3213 | P | Dei innstilte tovegsprøvene med b mindre enn a har alltid begge utfall med positivt sannsyn, også når skilnaden skiftar med forhistoria.
theorem observation (T : Device) (h : Active T) (gap : List Bool → ℝ) :
    Positive (fun xs => output T (gap xs)) :=
  fun _ => ⟨lt_of_le_of_lt T.b_mem.1 (inside T h _).1,
    lt_of_lt_of_le (inside T h _).2 T.a_mem.2⟩

def same (p : ℝ) : Forecast := fun _ => p

theorem repeated (p : ℝ) (h : List Bool) (n : ℕ) :
    weight (same p) h (List.replicate n true) = p^n := by
  induction n generalizing h with
  | zero => simp [weight]
  | succ n ih =>
    rw [List.replicate_succ,weight,ih]
    simp [same,pow_succ,mul_comm]

--@ 7.3216 | D | For sannsyn 7/12 og 5/12 har n treff av n eit sannsyn som er (7/5) i n-te potens gongar så stort i den eine modellen. Begge kan gje alle treffa.
theorem repeated_ratio (n : ℕ) :
    0 < weight (same (5/12)) [] (List.replicate n true) ∧
    weight (same (7/12)) [] (List.replicate n true) /
      weight (same (5/12)) [] (List.replicate n true) = (7/5)^n := by
  rw [repeated,repeated,← div_pow]
  exact ⟨by positivity,by norm_num⟩

end Sample
end Formlaere
