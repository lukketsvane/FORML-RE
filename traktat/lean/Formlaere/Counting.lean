import Formlaere.Four

/-! Talet på treff er nok i desse uavhengige forsøka. Når dei to
sannsyna er spegelvende om ein halv, er det den mest talrike av
dei to typane som avgjer. Med like mange kan me svare kva me vil. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc Finset

def places (n : ℕ) : (Fin n → Bool) ≃ Finset (Fin n) where
  toFun xs := univ.filter (fun i => xs i = true)
  invFun A i := decide (i ∈ A)
  left_inv xs := by funext i; simp
  right_inv A := by ext i; simp

def word (n k : ℕ) (p : ℝ) := p^k*(1-p)^(n-k)

theorem by_number (n : ℕ) (s : ℝ) (xs : Fin n → Bool) :
    joint n s xs = word n (places n xs).card s := by
  let A := univ.filter (fun i => xs i = true)
  have e : (univ.filter fun i => ¬ xs i = true) = Aᶜ := by
    ext i
    simp [A]
  simp only [joint,law,prod_ite,prod_const,e,card_compl,Fintype.card_fin]
  rfl

theorem collect (n : ℕ) (g : ℕ → ℝ) :
    (∑ xs : Fin n → Bool, g (places n xs).card) =
      ∑ k ∈ range (n+1), (n.choose k : ℝ) * g k := by
  rw [Fintype.sum_equiv (places n) _ (fun A => g A.card) (fun _ => rfl)]
  simpa only [powerset_univ,card_univ,Fintype.card_fin,nsmul_eq_mul] using
    sum_powerset_apply_card (x := (univ : Finset (Fin n))) g

--@ 7.3217 7.32171 7.32172 7.3218 7.32181 | P | For n uavhengige forsøk har alle rekkjer med k treff same sannsyn. Det gjev ein sum med berre n + 1 ledd for den doble feilsjansen.
theorem formula (n : ℕ) (s t : ℝ) :
    twice n s t = ∑ k ∈ range (n+1),
      (n.choose k : ℝ) * min (word n k s) (word n k t) := by
  simp only [twice,common,by_number]
  exact collect n (fun k => min (word n k s) (word n k t))

theorem symm_word {p : ℝ} (pos : 0 < 1-p) {n k : ℕ} (h : k ≤ n) :
    word n k p = (1-p)^n * (p/(1-p))^k ∧
    word n k (1-p) = (1-p)^n * (p/(1-p))^(n-k) := by
  have sp : (1-p)^n = (1-p)^k*(1-p)^(n-k) := by rw [← pow_add,Nat.add_sub_of_le h]
  rw [sp,div_pow,div_pow]
  simp only [word,sub_sub_cancel]
  constructor <;> field_simp <;> ring

--@ 7.3218 7.32181 7.32182 7.32183 | P | Delar me på feilen for dei låste ytterstillingane og brukar odds p delt på 1 − p, er kvart ledd ein binomialkoeffisient gonger ein potens av oddsa.
theorem relative {p : ℝ} (pos : 0 < p) (low : p < 1/2) (n : ℕ) :
    twice n p (1-p) = (1-p)^n *
      ∑ k ∈ range (n+1), (n.choose k : ℝ) * (p/(1-p))^(max k (n-k)) := by
  have q : 0 < 1-p := by linarith
  have s : p/(1-p) < 1 := by rw [div_lt_iff₀ q]; linarith
  rw [formula,Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro k hk
  have h := symm_word q (Nat.le_of_lt_succ (mem_range.mp hk))
  rw [h.1,h.2]
  have dec : Antitone (fun i : ℕ => (p/(1-p))^i) :=
    (pow_right_strictAnti₀ (div_pos pos q) s).antitone
  rcases le_total k (n-k) with le|le
  · rw [max_eq_right le,min_eq_right (mul_le_mul_of_nonneg_left (dec le) (pow_nonneg q.le _))]
    ring
  · rw [max_eq_left le,min_eq_left (mul_le_mul_of_nonneg_left (dec le) (pow_nonneg q.le _))]
    ring

--@ 7.3218 7.32182 7.32183 | P | Det midtre leddet av den relative summen aleine gjev ei nedre grense som held for alle n, både partal og oddetal.
theorem middle_bound {p : ℝ} (pos : 0 < p) (low : p < 1/2) (n : ℕ) :
    (n.choose (n/2) : ℝ) * (p/(1-p))^(n-n/2) ≤ twice n p (1-p) / (1-p)^n := by
  have q : 0 < 1-p := by linarith
  rw [relative pos low, mul_div_cancel_left₀ _ (pow_pos q n).ne']
  have h := Finset.single_le_sum (s := Finset.range (n+1))
    (f := fun k => (n.choose k : ℝ) * (p/(1-p))^(max k (n-k)))
    (fun k _ => by positivity) (show n/2 ∈ Finset.range (n+1) by rw [mem_range]; omega)
  simpa only [max_eq_right (show n/2 ≤ n-n/2 by omega)] using h

theorem count_bound (n : ℕ) :
    (2:ℝ)^n ≤ (n+1:ℝ) * n.choose (n/2) := by
  have h : (2:ℕ)^n ≤ (n+1)*n.choose (n/2) := by
    rw [← Nat.sum_range_choose]
    simpa using Finset.sum_le_sum (s := Finset.range (n+1))
      (fun i _ => Nat.choose_le_middle i n)
  exact_mod_cast h

end Risk
end Formlaere
