import Formlaere.Inward

/-! Eit ekstra forsøk på det gamle apparatet. Skil mellom feilen ved den
gamle innstillinga og feilen når talet på forsøk er kjent på førehand. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk

variable {p : ℝ} {n m : ℕ}

def kept (n k : ℕ) := worst k (mark n) (1-mark n) / 2

theorem pair_formula (hn : 0 < n) (k : ℕ) :
    twice k (mark n) (1-mark n) = (1-mark n)^k * poly k (ratio n) :=
  relative (mark_balanced hn).1 (mark_balanced hn).2.1 k

theorem outer_reduced (hn : 0 < n) :
    (1-mark n)^(n+1) < (1-mark n)^n := by
  obtain ⟨p,h,_⟩ := mark_balanced hn
  rw [pow_succ]
  have pos : 0 < 1-mark n := by linarith
  exact mul_lt_of_lt_one_right (pow_pos pos n) (by linarith)

theorem better (hn : 0 < n) (h : mark n ≠ mark (n+1)) :
    kept (n+1) (n+1) < kept n (n+1) := by
  obtain ⟨a,b,c⟩ := mem (mark_balanced hn)
  exact div_lt_div_of_pos_right (strict_best (by omega) (mark_balanced (n := n+1) (by omega))
    a b.le c (fun e => h e.1)) (by norm_num)

--@ 6.643181 6.643182 | P | Etter eit oddetal forsøk gjev eitt til nøyaktig den same feilen mellom dei to frie innstillingane når merka står i ro.
theorem unchanged (m : ℕ) :
    twice (2*m+1+1) (mark (2*m+1)) (1-mark (2*m+1)) =
      (1-mark (2*m+1))^(2*m+1) := by
  have hn : 0 < 2*m+1 := by omega
  have q : 0 < 1-mark (2*m+1) := by linarith [(mark_balanced hn).2.1]
  rw [pair_formula hn,odd_step,(calibrated hn).2.2,mul_one,pow_succ,mul_assoc]
  have h : (1-mark (2*m+1))*(1+ratio (2*m+1)) = 1 := by
    rw [ratio,mul_add,mul_one,mul_div_cancel₀ _ q.ne']
    ring
  rw [h,mul_one]

--@ 6.643181 6.643182 | P | Etter kvart oddetal er den største av dei tre feilsjansane uendra med eitt forsøk til. Kan me flytte merka før me tek til, minkar han strengt.
theorem extra_odd (m : ℕ) :
    let k := 2*m+1
    kept k (k+1) = kept k k ∧ kept (k+1) (k+1) < kept k k := by
  have hn : 0 < 2*m+1 := by omega
  obtain ⟨a,_,b⟩ := mem (mark_balanced hn)
  have old : kept (2*m+1) (2*m+1+1) = kept (2*m+1) (2*m+1) := by
    rw [kept,kept,value (mark_balanced hn),worst,(anchored a _).1,(anchored b _).2,
      unchanged,max_eq_left (outer_reduced hn).le,max_eq_right (outer_reduced hn).le]
  exact ⟨old,lt_of_lt_of_eq (better hn (outward m).ne') old⟩

--@ 6.643182 | P | Etter eit positivt partal minkar den verste feilsjansen alt ved eitt forsøk til. Me vinn endå meir ved å flytte merka.
theorem extra_even (hm : 0 < m) :
    let k := 2*m
    kept (k+1) (k+1) < kept k (k+1) ∧ kept k (k+1) < kept k k := by
  have hn : 0 < 2*m := by omega
  have ht : 0 < 2*m+1 := by omega
  obtain ⟨a,_,b⟩ := mem (mark_balanced hn)
  have small := grow ht (Set.mem_Ici.mpr (calibrated hn).1.le)
    (Set.mem_Ici.mpr (calibrated ht).1.le) ((order hn ht).mpr (inward hm))
  rw [(calibrated ht).2.2] at small
  have middle : twice (2*m+1) (mark (2*m)) (1-mark (2*m)) ≤
      (1-mark (2*m))^(2*m+1) := by
    rw [pair_formula hn]
    exact mul_le_of_le_one_right (pow_nonneg b.1 _) small.le
  refine ⟨better hn (inward hm).ne,?_⟩
  dsimp only
  rw [kept,kept,value (mark_balanced hn),worst,(anchored a _).1,(anchored b _).2,
    max_eq_right middle,max_self]
  exact div_lt_div_of_pos_right (outer_reduced hn) (by norm_num)

end Risk
end Formlaere
