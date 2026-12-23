import Formlaere.Arc

/-! Eit oppgjeve par av innstillingar. Kvar har sannsyn ein halv.
Summen av dei to vilkårsbundne feilsannsyna er to gongar risikoen.
Me tillèt òg at regelen trekkjer lodd mellom dei to svara. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc

variable {X Y : Type} [Fintype X] [Fintype Y]

/-- r x er sannsynet for å seie at x kjem frå q. -/
def loss (p q r : X → ℝ) := ∑ x, (p x * r x + q x * (1-r x))
def common (p q : X → ℝ) := ∑ x, min (p x) (q x)
def decideFor (p q : X → ℝ) (x : X) := if p x ≤ q x then (1:ℝ) else 0

--@ 7.3217 7.32171 7.32172 | P | For to like sannsynlege framlegg er det nok å velje det som gjev rekkja høgast sannsyn. Sjølv loddtrekking ut frå den observerte rekkja kan ikkje minske feilen vidare.
theorem best (p q : X → ℝ) :
    (∀ x, Prob (decideFor p q x)) ∧ loss p q (decideFor p q) = common p q ∧
    ∀ r : X → ℝ, (∀ x, Prob (r x)) → common p q ≤ loss p q r := by
  refine ⟨?_,?_,?_⟩
  · intro x
    unfold decideFor
    split <;> norm_num [Prob]
  · apply Finset.sum_congr rfl
    intro x _
    unfold decideFor
    split
    · rename_i h; simp [min_eq_left h]
    · rename_i h; simp [min_eq_right (not_le.mp h).le]
  · intro r hr
    apply Finset.sum_le_sum
    intro x _
    rcases le_total (p x) (q x) with h|h
    · rw [min_eq_left h]
      linarith [mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr (hr x).2)]
    · rw [min_eq_right h]
      linarith [mul_nonneg (sub_nonneg.mpr h) (hr x).1]

def applyK (k : X → Y → ℝ) (p : X → ℝ) (y : Y) := ∑ x, p x * k x y

structure Channel (k : X → Y → ℝ) : Prop where
  pos : ∀ x y, 0 ≤ k x y
  one : ∀ x, ∑ y, k x y = 1

variable {k : X → Y → ℝ}

theorem pointwise (h : Channel k) (p q : X → ℝ) (y : Y) :
    applyK k (fun x => min (p x) (q x)) y ≤ applyK k p y :=
  Finset.sum_le_sum fun x _ => mul_le_mul_of_nonneg_right (min_le_left _ _) (h.pos x y)

theorem one_strict (h : Channel k) {p q : X → ℝ} {y : Y} (seen : ∀ x, 0 < k x y)
    (diff : ∃ x, p x > q x) :
    applyK k (fun x => min (p x) (q x)) y < applyK k p y := by
  apply Finset.sum_lt_sum (fun x _ => mul_le_mul_of_nonneg_right (min_le_left _ _) (h.pos x y))
  obtain ⟨x,hx⟩ := diff
  exact ⟨x,Finset.mem_univ _,mul_lt_mul_of_pos_right ((min_le_right _ _).trans_lt hx) (seen x)⟩

theorem total (h : Channel k) (p q : X → ℝ) :
    common p q = ∑ y, applyK k (fun x => min (p x) (q x)) y := by
  simp only [common,applyK]
  rw [Finset.sum_comm]
  simp_rw [← Finset.mul_sum,h.one,mul_one]

--@ 5.1181 6.63 6.714 7.3217 | P | Ei sams, stokastisk omsetjing av to fordelingar kan aldri minske den lågaste feilsjansen ved valet mellom dei.
theorem garbling (h : Channel k) (p q : X → ℝ) :
    common p q ≤ common (applyK k p) (applyK k q) := by
  rw [total h p q]
  apply Finset.sum_le_sum
  intro y _
  exact le_min (pointwise h p q y) (by simpa only [min_comm] using pointwise h q p y)

--@ 6.63 7.3217 | P | Dersom kvar av to fordelingar er størst ein stad og ei melding kan kome frå alle tilstandane, aukar den minste feilsjansen strengt.
theorem strictly (h : Channel k) {p q : X → ℝ}
    (d₁ : ∃ x, p x > q x) (d₂ : ∃ x, q x > p x) (atom : ∃ y, ∀ x, 0 < k x y) :
    common p q < common (applyK k p) (applyK k q) := by
  rw [total h p q]
  apply Finset.sum_lt_sum
  · intro y _
    exact le_min (pointwise h p q y) (by simpa only [min_comm] using pointwise h q p y)
  · obtain ⟨y,hy⟩ := atom
    exact ⟨y,Finset.mem_univ _,lt_min (one_strict h hy d₁)
      (by simpa only [min_comm] using one_strict h hy d₂)⟩

def twice (n : ℕ) (p q : ℝ) := common (joint n p) (joint n q)
variable {s t : ℝ} {n : ℕ}

--@ 7.3217 | P | Den oppgjevne likskapen ved kvadratrøter er ei øvre grense for summen av dei to feilsannsyna ved beste avgjerd.
theorem comparison (hs : Prob s) (ht : Prob t) (n : ℕ) :
    twice n s t ≤ overlap n s t := error_bound hs ht n

theorem heads (s : ℝ) (n : ℕ) : joint n s (fun _ => true) = s^n := by
  simp [joint, law]
theorem tails (s : ℝ) (n : ℕ) : joint n s (fun _ => false) = (1-s)^n := by
  simp [joint,law]

theorem normed (hs : Prob s) (n : ℕ) (xs : Fin n → Bool) : joint n s xs ≤ 1 :=
  (Finset.single_le_sum (f := joint n s) (fun i _ => (probability hs n).1 i)
    (Finset.mem_univ xs)).trans (probability hs n).2.le

--@ 7.3217 | P | Mot eit låst utfall er det berre ei rekkje som kan gje feil. Summen av feilsannsyna er n-te potens av sannsynet for dette utfallet.
theorem anchored (hs : Prob s) (n : ℕ) :
    twice n 0 s = (1-s)^n ∧ twice n s 1 = s^n := by
  classical
  constructor
  · unfold twice common
    rw [Finset.sum_eq_single (fun _ : Fin n => false)]
    · rw [tails,tails]
      simp only [sub_zero,one_pow]
      exact min_eq_right (by rw [← tails]; exact normed hs _ _)
    · intro xs _ ne
      have ex : ∃ i, xs i = true := by
        by_contra! h
        exact ne (funext fun i => by simpa using h i)
      obtain ⟨i,hi⟩ := ex
      have zero : joint n 0 xs = 0 := Finset.prod_eq_zero (Finset.mem_univ i)
        (by simp [law,hi])
      rw [zero,min_eq_left ((probability hs n).1 _)]
    · simp
  · unfold twice common
    rw [Finset.sum_eq_single (fun _ : Fin n => true)]
    · rw [heads,heads,one_pow]
      exact min_eq_left (by rw [← heads]; exact normed hs _ _)
    · intro xs _ ne
      have ex : ∃ i, xs i = false := by
        by_contra! h
        exact ne (funext fun i => by simpa using h i)
      obtain ⟨i,hi⟩ := ex
      have zero : joint n 1 xs = 0 := Finset.prod_eq_zero (Finset.mem_univ i)
        (by simp [law,hi])
      rw [zero,min_eq_right ((probability hs n).1 _)]
    · simp

theorem diagonal (hs : Prob s) (n : ℕ) : twice n s s = 1 := by
  simpa [twice,common] using (probability hs n).2

end Risk
end Formlaere
