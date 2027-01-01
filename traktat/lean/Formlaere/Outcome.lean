import Formlaere.Choice

/-! Det som er valt og det som vert til. Ei tovegsprøve treng både
ein stabil overgang og informasjon nok til at overgangen kan snuast. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Outcome

def realise (a b p : ℝ) := a*p + b*(1-p)

--@ 6.618 | P | Ved seks sjudelar og éin sjudel i det tredje valet er utfallssannsynet (6a+b)/7.
theorem third (a b : ℝ) : realise a b (6/7) = (6*a+b)/7 := by
  unfold realise
  ring

--@ 6.6181 | P | Overgangen frå valsannsyn til utfallssannsyn gonger kvar skilnad med a−b.
theorem contrast (a b p q : ℝ) :
    realise a b p - realise a b q = (a-b)*(p-q) := by
  unfold realise
  ring

--@ 6.6181 | P | Når a og b er kjende og ulike, får me att sannsynet for valet frå sannsynet for utfallet.
theorem inverse {a b : ℝ} (h : a ≠ b) (p : ℝ) :
    (realise a b p - b)/(a-b) = p := by
  rw [div_eq_iff (sub_ne_zero.mpr h)]
  unfold realise
  ring

--@ 6.6181 6.643 6.64302 | P | Ein overgang med kjende a og b skil alle ulike valsannsyn nett når a og b er ulike.
theorem informative (a b : ℝ) :
    Function.Injective (realise a b) ↔ a ≠ b := by
  constructor
  · intro inj h
    apply (zero_ne_one : (0 : ℝ) ≠ 1)
    apply inj
    simp [realise,h]
  · intro ne p q eq
    calc
      p = (realise a b p - b)/(a-b) := (inverse ne _).symm
      _ = q := by rw [eq, inverse ne]

--@ 6.6181 6.7403 | P | Utfallsskilnaden er absoluttverdien av a−b gonger valsskilnaden.
theorem attenuate (a b p q : ℝ) :
    |realise a b p - realise a b q| = |a-b| * |p-q| := by
  rw [contrast,abs_mul]

--@ 6.6181 | P | Med ein rapportert verdi s og kjende ulike a og b er feilen etter tilbakeslutning nøyaktig målefeilen delt på |a−b|.
theorem uncertainty {a b : ℝ} (h : a ≠ b) (p s : ℝ) :
    |(s-b)/(a-b) - p| = |s-realise a b p|/|a-b| := by
  rw [← abs_div]
  congr 1
  field_simp [sub_ne_zero.mpr h]
  unfold realise
  ring

--@ 6.132 6.6181 | D | Same utfall kan kome av motsette val. Også to ukjende, kvar for seg informative overgangar kan gøyme motsette val.
theorem cannot_infer :
    (∀ p : ℝ, realise 0 0 p = 0) ∧ (realise 1 0 1 = realise 0 1 0) ∧
    realise (3/4) (1/4) (3/4) = realise (7/8) (1/2) (1/3) := by
  norm_num [realise]

/-- Først registrerer me om den ein spør etter, fanst. -/
inductive State where | inside | outside | absent
open State

def deviation (τ : ℝ) : State → Option ℝ
  | inside => some 0
  | outside => some τ
  | absent => none

def atRisk (a b : ℝ) : Option ℝ :=
  if 0 < a+b then some (b/(a+b)) else none

--@ 7.2013 | M | Er den som skulle nå målet, borte, finst det ikkje noko tal for avviket, heller ikkje null. Avviket manglar nett då.
theorem none_is_not_zero (t : ℝ) :
    deviation t absent ≠ some 0 ∧
      (∀ s, deviation t s = none ↔ s = absent) := by
  refine ⟨by simp [deviation],?_⟩
  intro s
  cases s <;> simp [deviation]

theorem empty : atRisk 0 0 = none ∧ atRisk 1 0 = some 0 := by
  norm_num [atRisk]

--@ 7.2014 | D | Delen svikt mellom dei som er att, kan gå frå ein halv til ein tredel medan delen det gjekk godt med, minkar frå ein halv til ein firedel. Resten er borte.
theorem fewer_successes :
    atRisk (1/2) (1/2) = some (1/2) ∧ atRisk (1/4) (1/8) = some (1/3) ∧
    (1/3 : ℝ) < 1/2 ∧ (1/4 : ℝ) < 1/2 ∧ (1/4+1/8+5/8 : ℝ) = 1 := by
  norm_num [atRisk]

theorem conditional {a b a' b' : ℝ} (p : 0 < a+b) (q : 0 < a'+b') :
    b'/(a'+b') < b/(a+b) ↔ b'*a < b*a' := by
  rw [div_lt_div_iff₀ q p]
  constructor <;> intro h <;> nlinarith

theorem unknown :
    (none : Option (Option ℝ)) ≠ some none ∧ (some none : Option (Option ℝ)) ≠ some (some 0) := by
  simp

end Outcome
end Formlaere
