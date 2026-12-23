import Formlaere.Span

/-! Det største samanhengande stykket me kan sikre med eitt prøvesteg,
når utslaget ved steget er høgst éin. Me optimerer over kvart reelt
steg og alle storleikar som står prøva. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Gauge

def reach (r : ℝ) (n : ℕ) := r + 2*n*(r-n)
def lengthAt (r : ℝ) (n : ℕ) := 1 + 2*(r-n)
def nearHalf (r : ℝ) (n : ℕ) := 2*n - 1 ≤ r ∧ r ≤ 2*n + 1

variable {h T r : ℝ} {n k : ℕ}

theorem certificate (hh : 0 ≤ h) (p : 0 ≤ r) (s : Safe h T r) :
    ∃ k : ℕ, T ≤ reach r k ∧ (T = reach r k → k = 0 ∨ h = lengthAt r k) := by
  rcases le_total h 1 with q|q
  · exact ⟨0,by simpa [reach] using (short hh q p).mp s,fun _ => Or.inl rfl⟩
  obtain ⟨k,j,g⟩ := break_exists h r
  have t := necessary q p g s
  refine ⟨k,?_⟩
  by_cases z : k = 0
  · subst k
    exact ⟨by simpa [reach,span] using t,fun _ => Or.inl rfl⟩
  have l := j.resolve_left z
  have b : h ≤ lengthAt r k := by unfold lengthAt; linarith
  have e : span (lengthAt r k) r k = reach r k := by unfold span lengthAt reach; ring
  have a : (0:ℝ) < k := by exact_mod_cast Nat.pos_of_ne_zero z
  have u := mul_le_mul_of_nonneg_left (sub_le_sub_right b 1) a.le
  refine ⟨t.trans ?_,?_⟩
  · rw [← e]
    exact add_le_add_left u r
  · intro eq
    right
    refine le_antisymm b (le_of_not_gt ?_)
    intro less
    have d := mul_lt_mul_of_pos_left (sub_lt_sub_right less 1) a
    have no : span h r k < span (lengthAt r k) r k := add_lt_add_left d r
    rw [e,← eq] at no
    exact not_le_of_gt no t

theorem closest (r : ℝ) (p : 0 ≤ r) : nearHalf r ⌊(r+1)/2⌋₊ := by
  have a := Nat.floor_le (by linarith : 0 ≤ (r+1)/2)
  have b := Nat.lt_floor_add_one ((r+1)/2)
  constructor <;> linarith

theorem compare (c : nearHalf r n) (k : ℕ) : reach r k ≤ reach r n := by
  unfold reach
  obtain ⟨a,b⟩ := c
  rcases lt_trichotomy k n with h|h|h
  · have l : (k:ℝ)+1 ≤ n := by exact_mod_cast h
    have d : 0 ≤ ((n:ℝ)-k)*(r-n-k) :=
      mul_nonneg (by linarith) (by linarith)
    nlinarith
  · rw [h]
  · have l : (n:ℝ)+1 ≤ k := by exact_mod_cast h
    have d : 0 ≤ ((k:ℝ)-n)*(k+n-r) :=
      mul_nonneg (by linarith) (by linarith)
    nlinarith

theorem choose (r : ℝ) (n : ℕ) : Safe (lengthAt r n) (reach r n) r := by
  apply enough (n := n)
  · right
    unfold lengthAt
    linarith
  · unfold span lengthAt reach
    exact le_of_eq (by ring)

--@ 5.1516 5.1517 | P | For kvar ikkje-negativ grense r kan me velje n som næraste heiltal til halve grensa. Steget 1 + 2(r − n) sikrar stykket r + 2n(r − n). Ingen annan steglengd sikrar eit lengre stykke.
theorem best (p : 0 ≤ r) (c : nearHalf r n) :
    0 < lengthAt r n ∧ Safe (lengthAt r n) (reach r n) r ∧
    ∀ h T, 0 ≤ h → Safe h T r → T ≤ reach r n := by
  refine ⟨?_,choose r n,?_⟩
  · unfold lengthAt
    by_cases z : n = 0
    · simp [z]; linarith
    have t : (1:ℝ) ≤ n := by exact_mod_cast Nat.pos_of_ne_zero z
    linarith [c.1]
  · intro h T hh s
    obtain ⟨k,b,_⟩ := certificate hh p s
    exact b.trans (compare c k)

--@ 5.1516 | P | Ved grensa fem er sytten den lengste sikre flyttinga for noko steg. Berre steglengdene fem og sju når så langt.
theorem seventeen (hh : 0 ≤ h) :
    Safe h 17 5 ↔ h = 5 ∨ h = 7 := by
  constructor
  · intro s
    obtain ⟨k,b,u⟩ := certificate hh (by norm_num) s
    have e : (17:ℝ) = reach 5 k := le_antisymm b
      ((compare (show nearHalf 5 2 by norm_num [nearHalf]) k).trans (by norm_num [reach]))
    have a : k = 2 ∨ k = 3 := by
      unfold reach at e
      have l : 1 < (k:ℝ) := by nlinarith [sq_nonneg ((k:ℝ)-1)]
      have q : (k:ℝ) < 4 := by nlinarith [sq_nonneg ((k:ℝ)-4)]
      have lo : 1 < k := by exact_mod_cast l
      have hi : k < 4 := by exact_mod_cast q
      omega
    have g := (u e).resolve_left (by omega)
    rcases a with rfl|rfl <;> norm_num [lengthAt] at g <;> simp [g]
  · rintro (rfl|rfl)
    · have a := choose 5 3
      norm_num [lengthAt,reach] at a
      exact a
    · have a := choose 5 2
      norm_num [lengthAt,reach] at a
      exact a

--@ 5.1516 | P | Ved steglengd seks og same grense fem sluttar det sikra stykket nøyaktig ved femten.
theorem six (T : ℝ) : Safe 6 T 5 ↔ T ≤ 15 := by
  have q := range_iff (h := 6) (n := 2) (T := T) (r := 5)
    (by norm_num) (by norm_num) (by norm_num [Linked]) (by norm_num [Gap])
  norm_num [span] at q
  exact q

--@ 5.1516 | P | Ved grensa fem er sytten ei øvre grense for alle reelle, ikkje-negative steglengder.
theorem ceiling (hh : 0 ≤ h) (s : Safe h T 5) : T ≤ 17 := by
  have m := best (n := 2) (r := 5) (by norm_num) (by norm_num [nearHalf])
  exact (m.2.2 _ _ hh s).trans (by norm_num [reach])

end Gauge
end Formlaere
