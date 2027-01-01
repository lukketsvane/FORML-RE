import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.GCongr

/-! Eit forsøk har ei ikkje-tom, endeleg mengd val, ei positiv
grunnvekt til kvart val og ei reell vurdering. `β` kan vere null. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Choice
open Real
open scoped BigOperators
variable {X : Type} [Fintype X]

def raw (μ φ : X → ℝ) (β : ℝ) (x : X) := μ x * exp (-β * φ x)
def Z (μ φ : X → ℝ) (β : ℝ) := ∑ x, raw μ φ β x
def prob (μ φ : X → ℝ) (β : ℝ) (x : X) := raw μ φ β x / Z μ φ β

variable {μ φ ψ : X → ℝ} {β : ℝ}

omit [Fintype X] in
--@ 3.01 6.6 | P | Kvar positiv grunnvekt gjev strengt positiv unormalisert vekt ved endeleg vurdering.
theorem raw_pos (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) (x : X) :
    0 < raw μ φ β x := mul_pos (hm x) (exp_pos _)

variable [Nonempty X]

theorem Z_pos (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) :
    0 < Z μ φ β := by
  exact Finset.sum_pos (fun x _ => raw_pos hm φ β x) Finset.univ_nonempty

--@ 6.6 | P | Ingen av dei tillatne alternativa med positiv grunnvekt fell bort ved endeleg styrke.
theorem prob_pos (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) (x : X) :
    0 < prob μ φ β x :=
  div_pos (raw_pos hm φ β x) (Z_pos hm φ β)

--@ 6.6 | P | Sannsyna summerer seg til éin.
theorem sum_prob (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) :
    ∑ x, prob μ φ β x = 1 := by
  simp only [prob, div_eq_mul_inv, ← Finset.sum_mul]
  rw [← div_eq_mul_inv]
  exact div_self (Z_pos hm φ β).ne'

omit [Nonempty X] in
--@ 5.71 6.611 6.612 | P | Null styrke gjev dei normerte grunnvektene.
theorem zero_strength (μ φ : X → ℝ) (x : X) :
    prob μ φ 0 x = μ x / ∑ y, μ y := by
  simp [prob, raw, Z]

--@ 2.13 3.101 6.613 | P | Forholdet mellom to valsannsyn er uavhengig av normaliseringa, med den gjevne eksponentialvektinga.
theorem odds (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) (x y : X) :
    prob μ φ β x / prob μ φ β y = μ x / μ y * exp (β * (φ y - φ x)) := by
  have z := (Z_pos hm φ β).ne'
  rw [prob, prob, div_div_div_cancel_right₀ z, raw, raw,
    mul_div_mul_comm, ← exp_sub]
  congr 2
  ring

--@ 6.6133 | P | Likninga for logaritmen av forholdet mellom to valsannsyn.
theorem log_odds (hm : ∀ x, 0 < μ x) (φ : X → ℝ) (β : ℝ) (x y : X) :
    log (prob μ φ β x / prob μ φ β y) =
      log (μ x / μ y) - β * (φ x - φ y) := by
  rw [odds hm, log_mul (div_pos (hm x) (hm y)).ne' (exp_pos _).ne', log_exp]
  ring

--@ 6.6 | P | Skiljet mellom null og éin i vurderinga gjev faktoren exp β ved lik grunnvekt.
theorem binary (hm : ∀ x, 0 < μ x) (β : ℝ) {x y : X}
    (m : μ x = μ y) (a : φ x = 0) (b : φ y = 1) :
    prob μ φ β x / prob μ φ β y = exp β := by
  rw [odds hm, m, div_self (hm y).ne', a,b]
  simp

end Choice
end Formlaere
