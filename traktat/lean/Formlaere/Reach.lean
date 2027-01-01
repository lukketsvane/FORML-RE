import Formlaere.Absorption

/-!
Kvar kan ei vekt ende? Me skil mellom å gå gjennom eit ledd og å
verte verande der. Ein veg av lengd null er direkte innverknad.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace CareNet
open Access

variable {I : Type} [Fintype I] [DecidableEq I] (m : Model I)
abbrev Road (i j : I) := Path (fun x y => 0 < m.give x y) i j

theorem has_part (i j : I) :
    m.stop i * indicator j i ≤ χ m i j ∧
    ∀ k, m.give i k * χ m k j ≤ χ m i j := by
  have e : χ m i j = m.stop i * indicator j i + ∑ k, m.give i k * χ m k j := hit m j i
  have hn (k : I) : 0 ≤ m.give i k * χ m k j := mul_nonneg (m.hg i k) (range m k j).1
  constructor
  · linarith [Finset.sum_nonneg (s := Finset.univ) (fun k _ => hn k)]
  · intro k
    have z := Finset.single_le_sum (s := Finset.univ) (fun a _ => hn a) (Finset.mem_univ k)
    have h : 0 ≤ m.stop i * indicator j i := mul_nonneg (m.hs i)
      (by unfold indicator;split <;> norm_num)
    linarith

theorem carry_back {i j k : I} (p : Road m i k) (h : 0 < χ m k j) : 0 < χ m i j := by
  induction p with
  | here => exact h
  | @next a b q link ih =>
    exact ih ((mul_pos link h).trans_le ((has_part m a j).2 b))

theorem absent {i j : I} (h : ¬ (Road m i j ∧ 0 < m.stop j)) :
    χ m i j = 0 := by
  have zero : ∀ n : ℕ, stopped m (indicator j) n i = 0 := by
    intro n
    induction n generalizing i with
    | zero => rfl
    | succ n ih =>
      simp only [stopped]
      have a : m.stop i * indicator j i = 0 := by
        by_cases eq : i = j
        · subst i
          have z : m.stop j = 0 := le_antisymm (not_lt.mp (fun p => h ⟨.here,p⟩)) (m.hs j)
          rw [z,zero_mul]
        · simp [indicator,eq]
      rw [a,zero_add,send]
      apply Finset.sum_eq_zero
      intro k _
      rcases (m.hg i k).eq_or_lt with he|hl
      · rw [← he,zero_mul]
      · have hb : ¬ (Road m k j ∧ 0 < m.stop j) := by
          rintro ⟨road,pos⟩
          exact h ⟨Access.append (.next .here hl) road,pos⟩
        rw [ih hb,mul_zero]
  unfold χ finish
  simp only [zero,ciSup_const]

--@ 6.73 6.731 6.7311 6.73111 | P | Det er positiv sannsynsmasse att hjå ein mottakar nett når ein positiv veg når fram til han og han held att ei positiv eiga vekt.
theorem endpoint (i j : I) :
    0 < χ m i j ↔ Road m i j ∧ 0 < m.stop j := by
  constructor
  · intro h
    exact Classical.byContradiction fun n => h.ne' (absent m n)
  · rintro ⟨road,pos⟩
    have h := (has_part m j j).1
    simp [indicator] at h
    exact carry_back m road (pos.trans_le h)

def gain (w : I → ℝ) (j : I) := ∑ i, w i * χ m i j

--@ 6.7311 | P | Eit eige omsyn med positiv vekt hjå mottakaren har positiv samla vekt nett når han held noko att og det går ein veg, eventuelt av lengd null, frå nokon med positiv innverknad.
theorem counted {w : I → ℝ} (hw : ∀ i, 0 ≤ w i) {a : ℝ} (ha : 0 ≤ a) (j : I) :
    0 < gain m w j * a ↔ 0 < a ∧ 0 < m.stop j ∧ ∃ i, 0 < w i ∧ Road m i j := by
  have nn (i : I) : 0 ≤ w i * χ m i j := mul_nonneg (hw i) (range m i j).1
  constructor
  · intro paid
    have ap : 0 < a := lt_of_le_of_ne ha (by intro h; rw [← h,mul_zero] at paid; exact lt_irrefl _ paid)
    have g : 0 < gain m w j := pos_of_mul_pos_left paid ha
    have exists_term : ∃ i, 0 < w i * χ m i j := by
      by_contra! h
      exact (not_le_of_gt g) (Finset.sum_nonpos (fun i _ => h i))
    obtain ⟨i,h⟩ := exists_term
    have a1 := pos_of_mul_pos_left h (range m i j).1
    obtain ⟨road,stop⟩ := (endpoint m i j).1 (pos_of_mul_pos_right h (hw i))
    exact ⟨ap,stop,i,a1,road⟩
  · rintro ⟨ap,stop,i,yes,road⟩
    have k := mul_pos yes ((endpoint m i j).2 ⟨road,stop⟩)
    exact mul_pos (k.trans_le (Finset.single_le_sum (fun i _ => nn i) (Finset.mem_univ i))) ap

--@ 6.7311 6.73111 | P | Når omsorga tek med heile vurderinga i neste ledd, er summen av dei endelege vektene lik summen av dei opphavlege.
theorem total (w : I → ℝ) : ∑ j, gain m w j = ∑ i, w i := by
  unfold gain
  rw [Finset.sum_comm]
  simp only [← Finset.mul_sum,rows,mul_one]

end CareNet
end Formlaere
