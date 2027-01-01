import Formlaere.Fifth

/-! Eit ekstra forsøk har ulik verknad etter partal og oddetal.
Når ein jamn deling var mogleg, kan neste forsøk bryte likskapen. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Finset
variable {n m : ℕ} {r : ℝ}

def poly (n : ℕ) (r : ℝ) :=
  ∑ k ∈ range (n+1), (n.choose k : ℝ) * r^(max k (n-k))
def ratio (n : ℕ) := mark n / (1-mark n)

--@ 6.64318 6.643181 6.643182 | P | For kvart positivt tal på forsøk er oddsa for den nedre innstillinga positive og mindre enn éin, og polynomet for den beste prøva er lik éin der.
theorem calibrated (hn : 0 < n) :
    0 < ratio n ∧ ratio n < 1 ∧ poly n (ratio n) = 1 := by
  obtain ⟨p,h,eq⟩ := mark_balanced hn
  have q : 0 < 1-mark n := by linarith
  refine ⟨div_pos p q,(div_lt_iff₀ q).mpr (by linarith),?_⟩
  have e := (relative p h n).symm.trans eq
  apply mul_left_cancel₀ (pow_pos q n).ne'
  rwa [mul_one]

theorem grow (hn : 0 < n) : StrictMonoOn (poly n) (Set.Ici 0) := by
  intro x hx y _ xy
  apply Finset.sum_lt_sum_of_nonempty (nonempty_range_iff.mpr (by omega))
  intro i hi
  have le : i ≤ n := Nat.le_of_lt_succ (mem_range.mp hi)
  have hc : 0 < (n.choose i : ℝ) := by exact_mod_cast Nat.choose_pos le
  exact mul_lt_mul_of_pos_left (pow_lt_pow_left₀ xy hx (by omega)) hc

theorem order (hn : 0 < n) (hm : 0 < m) :
    ratio n < ratio m ↔ mark n < mark m := by
  have a : 0 < 1-mark n := by linarith [(mark_balanced hn).2.1]
  have b : 0 < 1-mark m := by linarith [(mark_balanced hm).2.1]
  rw [ratio,ratio,div_lt_div_iff₀ a b]
  constructor <;> intro k <;> linarith

theorem pascal (n : ℕ) (f : ℕ → ℝ) :
    (∑ k ∈ range (n+1+1), ((n+1).choose k : ℝ) * f k) =
      ∑ k ∈ range (n+1), (n.choose k : ℝ) * (f k + f (k+1)) := by
  rw [sum_range_succ']
  simp_rw [Nat.choose_succ_succ',Nat.cast_add,add_mul,mul_add]
  rw [sum_add_distrib,sum_add_distrib]
  have e : (∑ k ∈ range (n+1), (n.choose (k+1):ℝ)*f (k+1)) +
      (n.choose 0:ℝ)*f 0 = ∑ k ∈ range (n+1), (n.choose k:ℝ) * f k := by
    conv_lhs =>
      lhs
      rw [sum_range_succ]
    conv_rhs => rw [sum_range_succ']
    simp
  simp at e ⊢
  linarith

theorem away {k : ℕ} (different : k ≠ n-k) (hk : k ≤ n) (r : ℝ) :
    r^(max k (n+1-k)) + r^(max (k+1) (n+1-(k+1))) =
      (1+r)*r^(max k (n-k)) := by
  rcases lt_or_gt_of_ne different with h|h
  · rw [show max k (n+1-k) = n-k+1 by omega,
      show max (k+1) (n+1-(k+1)) = n-k by omega,max_eq_right h.le,pow_succ]
    ring
  · rw [show max k (n+1-k) = k by omega,
      show max (k+1) (n+1-(k+1)) = k+1 by omega,max_eq_left h.le,pow_succ]
    ring

--@ 6.643182 | P | Etter eit oddetal kan ein observasjon til ikkje minske den midtre feilsjansen ved faste spegelvende merke. Den relative feilen vert gonga med éin pluss oddsa.
theorem odd_step (m : ℕ) (r : ℝ) :
    poly (2*m+1+1) r = (1+r)*poly (2*m+1) r := by
  unfold poly
  rw [pascal (2*m+1),Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro k hk
  have le : k ≤ 2*m+1 := Nat.le_of_lt_succ (mem_range.mp hk)
  rw [away (n := 2*m+1) (by omega) le]
  ring

--@ 6.643182 | P | Etter eit partal er det nøyaktig leddet med like mange av kvart utfall som bryt regelen for oddetala.
theorem even_step (m : ℕ) (r : ℝ) :
    poly (2*m+1) r = (1+r)*poly (2*m) r - (1-r)*(2*m).choose m*r^m := by
  unfold poly
  rw [pascal (2*m),Finset.mul_sum]
  have e : (1-r)*(2*m).choose m*r^m =
      ∑ k ∈ range (2*m+1), if k=m then (1-r)*(2*m).choose m*r^m else (0:ℝ) := by
    rw [sum_ite_eq',if_pos (show m ∈ range (2*m+1) by rw [mem_range]; omega)]
  rw [e,← sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro k hk
  have le : k ≤ 2*m := Nat.le_of_lt_succ (mem_range.mp hk)
  by_cases eq : k=m
  · subst k
    rw [if_pos rfl,show max m (2*m+1-m) = m+1 by omega,
        show max (m+1) (2*m+1-(m+1)) = m+1 by omega,
        show max m (2*m-m) = m by omega,pow_succ]
    ring
  · rw [if_neg eq,away (n := 2*m) (by omega) le]
    ring

--@ 6.643182 | P | Når talet på observasjonar går frå eit oddetal til neste partal, flyttar det beste nedre merket seg alltid mot null.
theorem outward (m : ℕ) : mark (2*m+1+1) < mark (2*m+1) := by
  obtain ⟨a,_,s⟩ := calibrated (show 0 < 2*m+1 by omega)
  obtain ⟨b,_,t⟩ := calibrated (show 0 < 2*m+1+1 by omega)
  apply (order (by omega) (by omega)).1
  apply (grow (show 0 < 2*m+1+1 by omega)).lt_iff_lt (Set.mem_Ici.mpr b.le) (Set.mem_Ici.mpr a.le) |>.mp
  rw [t,odd_step,s]
  linarith

end Risk
end Formlaere
