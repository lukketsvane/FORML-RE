import Formlaere.Dynamics

/-! Frå produkt av lokale godkjenningar til ei sams vurdering.
Eit produkt av akseptar er generelt ein annan overgang enn ein samla
aksept, sjølv når begge har den same stasjonære fordelinga. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Joint
open Real Choice Dynamics
variable {I X : Type} [Fintype I]

def pass (cost : I → ℝ) := ∏ i, min 1 (exp (cost i))

theorem reverse_factor (x : ℝ) :
    min 1 (exp (-x)) = exp (-x) * min 1 (exp x) := by
  rw [mul_min_of_nonneg _ _ (exp_pos _).le,mul_one,← exp_add,neg_add_cancel,exp_zero,min_comm]

theorem product (h : I → ℝ) : pass (fun i => -h i) = exp (-(∑ i, h i)) * pass h := by
  simp only [pass,reverse_factor,Finset.prod_mul_distrib,← Real.exp_sum,Finset.sum_neg_distrib]

--@ 3.01 3.1 | P | Logaritmen av eit produkt av positive faktorar er summen av logaritmane.
theorem add_logs {f : I → ℝ} (p : ∀ i, 0 < f i) :
    -log (∏ i, f i) = ∑ i, -log (f i) := by
  rw [Real.log_prod Finset.univ f (fun i _ => (p i).ne'), Finset.sum_neg_distrib]

--@ 6.601 6.6201 | P | Delane av den positive samla styrken summerer seg til éin.
theorem weights {b : I → ℝ} (pos : 0 < ∑ i, b i) :
    ∑ i, b i/(∑ j, b j) = 1 := by
  simp only [div_eq_mul_inv, ← Finset.sum_mul]
  exact mul_inv_cancel₀ pos.ne'

--@ 6.6201 | P | Samla styrke gonger vurderinga med normerte innverknader er summen av styrke gonger vurdering for kvar agent.
theorem pooled {b : I → ℝ} (pos : 0 < ∑ i, b i) (f : I → ℝ) :
    (∑ i, b i) * (∑ i, b i/(∑ j, b j) * f i) = ∑ i, b i * f i := by
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  rw [← mul_assoc, mul_div_cancel₀ _ pos.ne']

def extra (φ : I → X → ℝ) (b : I → ℝ) (x y : X) :=
  pass (fun i => -(b i * (φ i y - φ i x)))

def total (φ : I → X → ℝ) (b : I → ℝ) (x : X) := ∑ i, b i * φ i x

--@ 6.6201 | P | Produktet av sjølvstendige godkjenningar bevarer detaljert balanse med grunnvekta gonger den samla eksponentialvekta. Fyrste overgang tek hand om asymmetriske forslag.
theorem detailed {μ : X → ℝ} {q : X → X → ℝ}
    (hm : ∀ x, 0 ≤ μ x) (hq : ∀ x y, 0 ≤ q x y)
    (b : I → ℝ) (φ : I → X → ℝ) (x y : X) :
    μ x * exp (-total φ b x) * (moved μ q x y * extra φ b x y) =
    μ y * exp (-total φ b y) * (moved μ q y x * extra φ b y x) := by
  let d := fun i => b i * (φ i y - φ i x)
  have fwd : extra φ b x y = exp (total φ b x - total φ b y) * pass d := by
    have e : -(∑ i, d i) = total φ b x - total φ b y := by
      simp only [d,total,mul_sub,Finset.sum_sub_distrib,neg_sub]
    rw [← e]
    exact product d
  have back : extra φ b y x = pass d := by
    unfold extra
    congr 1
    funext i
    dsimp [d]
    ring
  have balance : μ x * moved μ q x y = μ y * moved μ q y x := by
    rw [flux hm hq,flux hm hq,min_comm]
  have e : exp (-total φ b x) * exp (total φ b x - total φ b y) = exp (-total φ b y) := by
    rw [← exp_add]
    congr 1
    ring
  rw [fwd,back,← e]
  have eq := congrArg (fun z => z * exp (-total φ b x) * exp (total φ b x - total φ b y) * pass d) balance
  dsimp only at eq
  linarith only [eq]

theorem not_same_transition :
    ∃ d : Bool → ℝ, pass d < min 1 (exp (∑ i, d i)) := by
  refine ⟨fun i => if i then 1 else -1,?_⟩
  have a : exp (-1) < 1 := exp_lt_one_iff.mpr (by norm_num)
  have c : 1 < exp 1 := one_lt_exp_iff.mpr (by norm_num)
  simp [pass,Fintype.prod_bool,Fintype.sum_bool,min_eq_left c.le,min_eq_right a.le]

omit [Fintype I] in
--@ 7.151 | P | Må alle seie ja, stansar eitt nei steget, kva dei andre enn svarar. Er eitt ja nok, og er det minst éin annan, finst det svar hjå dei andre som fører steget fram same kva den eine svarar.
theorem one_no [DecidableEq I] (i : I) :
    (∀ yes : I → Prop, ¬ yes i → ¬ ∀ j, yes j) ∧
    ((∃ j, j ≠ i) → ∃ others : I → Prop, ∀ mine : Prop, ∃ j, Function.update others i mine j) := by
  refine ⟨fun yes no all => no (all i), fun ⟨j,h⟩ => ⟨fun _ => True,fun mine => ⟨j,?_⟩⟩⟩
  rw [Function.update_of_ne h]
  trivial

end Joint
end Formlaere
