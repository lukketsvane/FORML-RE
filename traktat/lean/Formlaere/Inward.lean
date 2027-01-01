import Formlaere.Parity

/-! Frå partal til oddetal flyttar dei to beste merka seg mot kvarandre.
Grensa for bidraget frå jamne rekkjer kjem frå to geometriske summar. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Finset
variable {n m : ℕ} {r : ℝ}

theorem split_sum (m : ℕ) (r : ℝ) :
    (∑ k ∈ range (2*m+1), r^(max k (2*m-k))) =
      r^m * (r * (∑ i ∈ range m, r^i) + ∑ i ∈ range (m+1), r^i) := by
  rw [show 2*m+1=m+(m+1) by omega, sum_range_add, mul_add, ← mul_assoc,
    ← pow_succ,← sum_range_reflect (fun j => r^j) m, mul_sum, mul_sum]
  congr 1
  · apply sum_congr rfl
    intro k hk
    have le := mem_range.mp hk
    rw [← pow_add]
    congr 1
    omega
  · apply sum_congr rfl
    intro k hk
    have le := mem_range.mp hk
    rw [← pow_add]
    congr 1
    omega

theorem finite_geom (hr : 0 < r) (m : ℕ) :
    (∑ i ∈ range m, r^i) * (1-r) ≤ 1 := by
  linarith [geom_sum_mul r m, pow_nonneg hr.le m]

--@ 6.643182 | P | Med odds r står rekkjene med like mange av kvart utfall for minst delen (1 − r)/(1 + r) av heile summen.
theorem tie_bound (m : ℕ) (hr : 0 < r) (lt : r < 1) :
    poly (2*m) r * (1-r) ≤ (1+r)*((2*m).choose m)*r^m := by
  have cmp : poly (2*m) r ≤ ((2*m).choose m : ℝ) *
      ∑ k ∈ range (2*m+1), r^(max k (2*m-k)) := by
    rw [poly,Finset.mul_sum]
    apply sum_le_sum
    intro k _
    apply mul_le_mul_of_nonneg_right _ (pow_nonneg hr.le _)
    have h := Nat.choose_le_middle k (2*m)
    rw [show 2*m/2=m by omega] at h
    exact_mod_cast h
  refine le_trans (mul_le_mul_of_nonneg_right cmp (sub_nonneg.mpr lt.le)) ?_
  rw [split_sum, ← mul_assoc,mul_assoc,
    show (1+r)*((2*m).choose m:ℝ)*r^m = ((2*m).choose m:ℝ)*r^m*(1+r) by ring]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  linarith [finite_geom hr (m+1),mul_le_mul_of_nonneg_left (finite_geom hr m) hr.le]

theorem center_step (m : ℕ) :
    (m+1) * (2*(m+1)).choose (m+1) = 2*(2*m+1) * (2*m).choose m := by
  have h := Nat.choose_symm (show m ≤ 2*m+1 by omega)
  rw [show 2*m+1-m = m+1 by omega] at h
  rw [show 2*(m+1) = 2*m+1+1 by omega, Nat.choose_succ_succ', ← h,
    Nat.mul_add,Nat.mul_comm (m+1), ← Nat.succ_mul_choose_eq,Nat.succ_eq_add_one]
  ring

theorem center_large (hm : 5 ≤ m) : 3^m < (2*m).choose m := by
  induction m,hm using Nat.le_induction with
  | base => decide
  | succ m hm ih =>
    apply Nat.lt_of_mul_lt_mul_left (a := m+1)
    rw [center_step,pow_succ]
    have cmp : (m+1)*3 ≤ 2*(2*m+1) := by omega
    calc
      _ = (m+1)*3*3^m := by ring
      _ < (m+1)*3*(2*m).choose m := Nat.mul_lt_mul_of_pos_left ih (by omega)
      _ ≤ _ := Nat.mul_le_mul_right _ cmp

theorem short_ratio (hm : 5 ≤ m) : ratio (2*m) < 1/3 := by
  have pos : 0 < 2*m := by omega
  obtain ⟨a,_,s⟩ := calibrated pos
  apply (grow pos).lt_iff_lt (Set.mem_Ici.mpr a.le) (Set.mem_Ici.mpr (by norm_num : (0:ℝ) ≤ 1/3)) |>.mp
  rw [s]
  have low : (3:ℝ)^m < (2*m).choose m := by exact_mod_cast center_large hm
  have k := Finset.single_le_sum (s := Finset.range (2*m+1))
    (f := fun k => ((2*m).choose k : ℝ) * ((1:ℝ)/3)^(max k (2*m-k)))
    (fun k _ => by positivity) (show m ∈ Finset.range (2*m+1) by rw [mem_range]; omega)
  dsimp only at k
  rw [show max m (2*m-m) = m by omega] at k
  refine lt_of_lt_of_le ?_ k
  rw [one_div, inv_pow, ← div_eq_mul_inv,lt_div_iff₀ (by positivity), one_mul]
  exact low

theorem place_between (hm : 0 < m) (hr : 0 < r)
    (test : 1 < poly (2*m) r ∧ poly (2*m+1) r < 1) :
    mark (2*m) < mark (2*m+1) := by
  have hn : 0 < 2*m := by omega
  have hk : 0 < 2*m+1 := by omega
  obtain ⟨a,_,s⟩ := calibrated hn
  obtain ⟨b,_,t⟩ := calibrated hk
  apply (order hn hk).mp
  apply lt_trans (b := r)
  · apply (grow hn).lt_iff_lt (Set.mem_Ici.mpr a.le) (Set.mem_Ici.mpr hr.le) |>.mp
    rw [s]
    exact test.1
  · apply (grow hk).lt_iff_lt (Set.mem_Ici.mpr hr.le) (Set.mem_Ici.mpr b.le) |>.mp
    rw [t]
    exact test.2

--@ 6.643182 | P | Frå kvart positivt partal til neste oddetal flyttar det nedre merket seg alltid oppover.
theorem inward (hm : 0 < m) : mark (2*m) < mark (2*m+1) := by
  by_cases large : 5 ≤ m
  · have hn : 0 < 2*m := by omega
    have hk : 0 < 2*m+1 := by omega
    obtain ⟨a,lt,s⟩ := calibrated hn
    obtain ⟨b,_,t⟩ := calibrated hk
    have bound := tie_bound m a lt
    rw [s,one_mul] at bound
    have lt3 := short_ratio large
    apply (order hn hk).mp
    apply (grow hk).lt_iff_lt (Set.mem_Ici.mpr a.le) (Set.mem_Ici.mpr b.le) |>.mp
    rw [t,even_step,s]
    apply lt_of_mul_lt_mul_left _ (by linarith : 0 ≤ 1 + ratio (2*m))
    linarith [mul_le_mul_of_nonneg_left bound (sub_nonneg.mpr lt.le)]
  · have hm4 : m ≤ 4 := by omega
    rcases (show m=1 ∨ m=2 ∨ m=3 ∨ m=4 by omega) with rfl|rfl|rfl|rfl
    · apply place_between (by decide) (by norm_num : (0:ℝ) < 3/8)
      norm_num [poly,sum_range_succ,Nat.choose]
    · apply place_between (by decide) (by norm_num : (0:ℝ) < 17/50)
      norm_num [poly,sum_range_succ,Nat.choose]
    · apply place_between (by decide) (by norm_num : (0:ℝ) < 13/40)
      norm_num [poly,sum_range_succ,Nat.choose]
    · apply place_between (by decide) (by norm_num : (0:ℝ) < 5/16)
      norm_num [poly,sum_range_succ,Nat.choose]

end Risk
end Formlaere
