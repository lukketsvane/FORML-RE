import Formlaere.Transfer
import Formlaere.Dynamics

/-! Eit endeleg val med positive grunnvekter. For kvar endeleg styrke
har kvar form positivt sannsyn. Det er i grensa massen forsvinn. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Selection
open Choice Real Filter Topology
variable {X I : Type}

def survivors (μ φ : X → ℝ) (low : ℝ) (x : X) :=
  if φ x = low then μ x else 0

--@ 3.101 6.611 | P | Etter at den lågaste vurderinga er trekt frå, går kvar unormalisert vekt mot den opphavlege grunnvekta for eit minimum, og mot null elles.
theorem raw_limit (μ φ : X → ℝ) (low : ℝ) (x : X) (h : low ≤ φ x) :
    Tendsto (fun β : ℝ => raw μ (fun y => φ y-low) β x) atTop
      (𝓝 (survivors μ φ low x)) := by
  rcases h.eq_or_lt with he|hl
  · simp [raw,survivors,he]
  · have t : Tendsto (fun β : ℝ => exp (-β*(φ x-low))) atTop (𝓝 0) :=
      tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.atBot_mul_const (sub_pos.mpr hl))
    simpa [raw,survivors,hl.ne'] using t.const_mul (μ x)

variable [Fintype X] [Nonempty X]

omit [Nonempty X] in
--@ 5.72 6.611 6.72 | P | I grensa ved uendeleg styrke vert massen fordelt etter grunnvektene mellom alle og berre dei globale minima.
theorem cold {μ φ : X → ℝ} (hm : ∀ i, 0 < μ i) (a : X)
    (low : ∀ i, φ a ≤ φ i) (x : X) :
    Tendsto (fun β : ℝ => prob μ φ β x) atTop
      (𝓝 (survivors μ φ (φ a) x / ∑ i, survivors μ φ (φ a) i)) := by
  have pos : 0 < ∑ i, survivors μ φ (φ a) i := by
    refine Finset.sum_pos' ?_ ⟨a,Finset.mem_univ _,?_⟩
    · intro i _
      unfold survivors
      split
      · exact (hm i).le
      · exact le_rfl
    · simp [survivors,hm a]
  have z : Tendsto (fun β : ℝ => Z μ (fun y => φ y-φ a) β) atTop
      (𝓝 (∑ i, survivors μ φ (φ a) i)) :=
    tendsto_finset_sum Finset.univ (fun i _ => raw_limit μ φ (φ a) i (low i))
  have age := (raw_limit μ φ (φ a) x (low x)).div z pos.ne'
  have eq (β : ℝ) : prob μ (fun y => φ y-φ a) β = prob μ φ β :=
    shift μ β (-φ a) (fun _ => sub_eq_add_neg _ _)
  change Tendsto (fun β => prob μ (fun y => φ y-φ a) β x) atTop _ at age
  simpa only [eq] using age

--@ 3.101 | P | Ved lik grunnvekt og positiv styrke er den lågaste av to ulike vurderingar strengt meir sannsynleg.
theorem preferred {μ φ : X → ℝ} {β : ℝ} (hm : ∀ i, 0 < μ i) (hb : 0 < β)
    {x y : X} (m : μ x = μ y) (lt : φ x < φ y) :
    prob μ φ β y < prob μ φ β x := by
  apply (one_lt_div (prob_pos hm φ β y)).mp
  rw [odds hm,m,div_self (hm y).ne',one_mul]
  exact one_lt_exp_iff.mpr (mul_pos hb (sub_pos.mpr lt))

omit [Nonempty X] in
--@ 2.1 2.11 | P | Skiftar ei normert fordeling, må noko minke. Med motsett rekkjefølgje må noko òg auke.
theorem decrease {p q : X → ℝ} (eq : ∑ i, p i = ∑ i, q i) (ne : p ≠ q) :
    ∃ i, q i < p i := by
  classical
  by_contra no
  have le (i : X) : p i ≤ q i := le_of_not_gt fun h => no ⟨i,h⟩
  apply ne
  funext i
  exact (le i).eq_or_lt.elim id fun strict =>
    (ne_of_lt (Finset.sum_lt_sum (fun j _ => le j) ⟨i,Finset.mem_univ _,strict⟩) eq).elim

omit [Fintype X] [Nonempty X] in
--@ 2.122 6.72 | P | Eit minimum av ein sum med ikkje-negative vekter kan ikkje betrast på eit positivt vekta estimat utan at eit anna vert verre.
theorem pareto [Fintype I] (w : I → ℝ) (g : I → X → ℝ) (nw : ∀ i, 0 ≤ w i)
    (x y : X) (best : ∀ z, ∑ i, w i * g i x ≤ ∑ i, w i * g i z)
    (none_worse : ∀ i, g i y ≤ g i x) (k : I) (improved : g k y < g k x) :
    w k = 0 := by
  rcases (nw k).eq_or_lt with e|lt
  · exact e.symm
  have h : ∑ i, w i * g i y < ∑ i, w i * g i x :=
    Finset.sum_lt_sum (fun i _ => mul_le_mul_of_nonneg_left (none_worse i) (nw i))
      ⟨k,Finset.mem_univ _,mul_lt_mul_of_pos_left improved lt⟩
  exact (not_lt.mpr (best y) h).elim

--@ 6.622 6.6221 | P | Ei fast utgangssjanse gjev ei geometrisk hale. Summen av sannsyna for å bli verande over kvart tidspunkt er venta opphaldstid målt til og med utgangssteget.
theorem survival {r β h : ℝ} (pos : 0 < r) (le : r ≤ 1) (barrier : r ≤ exp (-β*h)) :
    HasSum (fun n : ℕ => (1-r)^n) (1/r) ∧ exp (β*h) ≤ 1/r := by
  refine ⟨?_,Dynamics.dwell pos barrier⟩
  simpa [one_div] using hasSum_geometric_of_lt_one (sub_nonneg.mpr le)
    (show 1-r < 1 by linarith)

theorem saved {blind steps : ℝ} (hb : 0 < blind) (hs : 0 < steps) :
    (0 < log (blind/steps)/log 10 ↔ steps < blind) ∧
    (log (blind/steps)/log 10 = 0 ↔ steps = blind) := by
  have l : 0 < log 10 := log_pos (by norm_num)
  have p := div_pos hb hs
  rw [div_pos_iff_of_pos_right l,log_pos_iff p.le,one_lt_div hs]
  refine ⟨Iff.rfl,?_⟩
  constructor
  · intro h
    have lz : log (blind/steps) = 0 := (div_eq_zero_iff.mp h).resolve_right l.ne'
    have r := congrArg Real.exp lz
    rw [exp_log p,exp_zero] at r
    exact ((div_eq_one_iff_eq hs.ne').mp r).symm
  · rintro rfl
    simp [hs.ne']

end Selection
end Formlaere
