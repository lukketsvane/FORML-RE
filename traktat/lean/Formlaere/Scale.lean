import Formlaere.Choice
import Mathlib.Data.Real.Archimedean

/-! Einingar, horisontar og avveging. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Scale

--@ 7.13 | P | For positiv horisont er eit forhold høgst éin nett når tida ligg innanfor horisonten. Det er tidspunktet som vert samanlikna.
theorem horizon {δ τ : ℝ} (pos : 0 < τ) :
    (δ / τ ≤ 1 ↔ δ ≤ τ) ∧ (1 < δ / τ ↔ τ < δ) := by
  rw [div_le_iff₀ pos,lt_div_iff₀ pos,one_mul]
  exact ⟨Iff.rfl,Iff.rfl⟩

--@ 5.2311 7.13 | D | Same følgje etter åtte einingar ligg utanfor ein horisont på éi eining og innanfor ein på tolv. Ved målhorisont ni og haldshorisont fire ligg ho innanfor målet og utanfor haldet.
theorem windows :
    let delay : ℝ := 8
    delay / 1 = 8 ∧ 1 < delay / 1 ∧ delay / 12 ≤ 1 ∧ delay ≤ 9 ∧ 4 < delay := by
  norm_num

--@ 5.702 6.61 | P | Positiv sams endring av måleeining bevarer både det skalerte avviket og avgjerda om kva som fell innanfor.
theorem units {a : ℝ} (ha : 0 < a) (e ε : ℝ) :
    a * e / (a * ε) = e / ε ∧ (a*e ≤ a*ε ↔ e ≤ ε) :=
  ⟨mul_div_mul_left _ _ ha.ne',
    ⟨fun h => le_of_not_gt fun n => (not_lt_of_ge h) (mul_lt_mul_of_pos_left n ha),
      fun h => mul_le_mul_of_nonneg_left h ha.le⟩⟩

theorem same_cut :
    (∀ x : ℝ, 0 ≤ x → (x^2 ≤ 4 ↔ x ≤ 2)) ∧
    (1:ℝ)^2/4 ≠ 1/2 ∧ ((3:ℝ)/2 ≤ 2 ∧ ¬ ((3:ℝ)/2)^2 ≤ 2) := by
  refine ⟨?_,by norm_num⟩
  intro x hx
  constructor
  · intro h
    by_contra! h'
    nlinarith
  · intro h
    nlinarith

--@ 7.22 | P | Kor liten gevinsten hjå kvar av dei er, og kor stort avviket hjå den eine, finst det eit tal på dei som får gevinsten, som gjer at summen kjem ut i pluss.
theorem many {gain harm : ℝ} (g : 0 < gain) (h : 0 < harm) :
    ∃ n : ℕ, 0 < n ∧ harm / (n+1 : ℝ) < (n:ℝ)*gain/(n+1) := by
  obtain ⟨n,hg⟩ := exists_nat_gt (harm/gain)
  have e : 0 < (n:ℝ) := (div_pos h g).trans hg
  have hn : 0 < n := by exact_mod_cast e
  exact ⟨n,hn,(div_lt_div_iff_of_pos_right (by positivity : 0 < (n:ℝ)+1)).2
    ((div_lt_iff₀ g).1 hg)⟩

--@ 5.22 | D | Alle omsyn kan ha positiv vekt medan eitt av dei har over halvparten av den samla vekta. Ei jamnare fordeling kan gje akkurat den same mengda omsyn.
theorem concentrated :
    ∃ u v : Bool → ℝ, (∀ i, 0 < u i ∧ 0 < v i) ∧
      (∑ i, u i) = 1 ∧ (∑ i, v i) = 1 ∧ u false > 1/2 ∧ v false = v true := by
  refine ⟨fun i => if i then 1/8 else 7/8,fun _ => 1/2,?_,?_⟩
  · intro i
    cases i <;> norm_num
  · norm_num [Fintype.sum_bool]

end Scale
end Formlaere
