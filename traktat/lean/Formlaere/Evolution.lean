import Formlaere.Choice

/-! Frå val til utfall. Den siste identiteten bind tre rekkjer av tal
saman. Ho avgjer ikkje om eitt ledd kan målast uavhengig av dei andre. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Evolution
open Choice Real
variable {X Y Z : Type} [Fintype X] [Fintype Y] [Fintype Z]

def applyStep (p : X → ℝ) (L : X → Y → ℝ) (y : Y) := ∑ x, p x * L x y
def combine (T : X → Y → ℝ) (J : X → Y → Z → ℝ) (x : X) (z : Z) :=
  ∑ y, T x y * J x y z

--@ 5.7031 6.621 | P | Kvar rad i gjennomføringa summerer til éin når val og vilkårlege utfall gjer det.
theorem normalise {p : X → ℝ} {M : X → Y → ℝ}
    (one : ∑ x, p x = 1) (rows : ∀ x, ∑ y, M x y = 1) : ∑ y, applyStep p M y = 1 := by
  unfold applyStep
  rw [Finset.sum_comm]
  simp only [← Finset.mul_sum,rows,mul_one]
  exact one

omit [Fintype Y] in
theorem nonnegative {p : X → ℝ} {M : X → Y → ℝ} (pos : ∀ x, 0 ≤ p x)
    (rows : ∀ x y, 0 ≤ M x y) (y : Y) : 0 ≤ applyStep p M y :=
  Finset.sum_nonneg fun x _ => mul_nonneg (pos x) (rows x y)

omit [Fintype X] in
--@ 5.7032 | P | Dersom kvart val gjev nett det valde, er fordelinga av utfall lik fordelinga av val.
theorem faithful [DecidableEq Y] (T : X → Y → ℝ) :
    combine T (fun _ y z => if y = z then 1 else 0) = T := by
  funext x z
  simp [combine]

omit [Fintype Z] in
--@ 5.7031 6.621 | P | Summerer me først over alle vegane til kvart utfall, får me same sannsyn som ved å føre kvart val gjennom sin eigen overgang.
theorem three_stages (p : X → ℝ) (T : X → Y → ℝ) (J : X → Y → Z → ℝ) (z : Z) :
    applyStep p (combine T J) z = ∑ y, ∑ x, p x * T x y * J x y z := by
  unfold applyStep combine
  conv_rhs => rw [Finset.sum_comm]
  simp only [Finset.mul_sum,mul_assoc]

omit [Fintype X] in
--@ 5.7031 5.7032 | P | L er ein overgang med radmasse éin når både T og J er det.
theorem transition {T : X → Y → ℝ} {J : X → Y → Z → ℝ}
    (t : ∀ x, ∑ y, T x y = 1) (j : ∀ x y, ∑ z, J x y z = 1) (x : X) :
    ∑ z, combine T J x z = 1 :=
  normalise (t x) (j x)

theorem sketch_history :
    ∃ p : Bool → ℝ, ∃ T : Bool → Bool → ℝ, ∃ J : Bool → Bool → Bool → ℝ,
      (∀ i, 0 ≤ p i) ∧ (∑ i, p i) = 1 ∧
      (∀ i j, 0 ≤ T i j) ∧ (∀ i, ∑ j, T i j = 1) ∧
      (∀ i j k, 0 ≤ J i j k) ∧ (∀ i j, ∑ k, J i j k = 1) ∧
      applyStep p T = p ∧ applyStep p (combine T J) ≠ p := by
  refine ⟨fun _ => 1/2,fun i j => if i = j then 1 else 0,fun _ _ k => if k then 1 else 0,
    fun _ => by norm_num, by norm_num [Fintype.sum_bool],?_,?_,?_,?_,?_,?_⟩
  · intro i j
    cases i <;> cases j <;> norm_num
  · intro i
    cases i <;> norm_num [Fintype.sum_bool]
  · intro i j k
    cases k <;> norm_num
  · intro i j
    norm_num [Fintype.sum_bool]
  · funext i
    cases i <;> norm_num [Fintype.sum_bool,applyStep]
  · intro he
    have e := congrFun he false
    norm_num [applyStep,combine,Fintype.sum_bool] at e

omit [Fintype Z] in
--@ 5.7311 | P | Like inngangar, val og gjennomføringar gjev like sannsyn. Ulike faktiske sannsyn ved like ledd er uforeinlege med denne framstillinga.
theorem fourth {p : X → ℝ} {T : X → Y → ℝ} {J : X → Y → Z → ℝ}
    {a b : Z → ℝ} (hne : a ≠ b) :
    ¬ (a = applyStep p (combine T J) ∧ b = applyStep p (combine T J)) :=
  fun h => hne (h.1.trans h.2.symm)

end Evolution
end Formlaere
