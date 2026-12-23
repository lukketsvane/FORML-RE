import Formlaere.Tuning
import Formlaere.Twice
import Formlaere.Fifth

/-! Frå det som er best på sannsynslina, til det ein faktisk kan stille inn.
Reknar me med same grunnvekter og same styrke ved begge endar, er det
framleis mogleg å nå grensa. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Experiment
open Risk Real Filter Topology

variable {l u p : ℝ} {n : ℕ}

def excursion (p : ℝ) := log ((1-p)/p)
def strength (l u p : ℝ) := 2 * excursion p / (u-l)
def placement (l u p : ℝ) := -strength l u p * (l+u)/2

theorem strength_pos (lt : l < u) (hp : 0 < p) (low : p < 1/2) :
    0 < strength l u p := by
  have large : 1 < (1-p)/p := (lt_div_iff₀ hp).mpr (by linarith)
  exact div_pos (mul_pos (by norm_num) (log_pos large)) (sub_pos.mpr lt)

theorem odds_pair (T : Device) (hp : 0 < p) (low : p < 1/2) :
    (chance T l = p ∧ chance T u = 1-p) ↔
      bias T + T.β*l = -excursion p ∧ bias T + T.β*u = excursion p := by
  have q : 0 < 1-p := by linarith
  have rev : -excursion p = log (p/(1-p)) := by
    rw [excursion, ← log_inv, inv_div]
  rw [rev]
  constructor
  · rintro ⟨hl,hu⟩
    rw [← line T l,← line T u,hl,hu,sub_sub_cancel]
    exact ⟨rfl,rfl⟩
  · rintro ⟨hl,hu⟩
    rw [odds_map,odds_map,hl,hu]
    exact ⟨Care.logistic_odds hp q (by ring),Care.logistic_odds q hp (by ring)⟩

--@ 6.613 7.3216 7.3217 7.3218 | P | Kvar symmetrisk plassering strengt innanfor endane og med ulike merke krev éin styrke og eitt forhold mellom grunnvektene. Desse to vilkåra er òg nok.
theorem symmetric (T : Device) (lt : l < u) (hp : 0 < p) (low : p < 1/2) :
    (chance T l = p ∧ chance T u = 1-p) ↔
      T.β = strength l u p ∧ bias T = placement l u p := by
  rw [odds_pair T hp low]
  have e : strength l u p * (u-l) = 2*excursion p := div_mul_cancel₀ _ (sub_pos.mpr lt).ne'
  unfold placement
  constructor
  · rintro ⟨hl,hu⟩
    have k : T.β = strength l u p := by
      apply mul_right_cancel₀ (sub_pos.mpr lt).ne'
      linarith
    rw [k] at hl hu
    exact ⟨k,by linarith⟩
  · rintro ⟨a,b⟩
    rw [a,b]
    constructor <;> linarith

theorem fixed_mark (hn : 0 < n) :
    Optimal n p (1-p) → p = mark n := by
  intro o
  have x := asymptotic.1 n hn
  have k := unique hn
  exact congrArg Prod.fst (k.unique (y₁ := (p,1-p)) (y₂ := (mark n,1-mark n)) o x)

--@ 7.3217 7.3218 | P | Når kvar stilling vert gjennomført som vald, er den beste innstillinga mellom alle apparat bestemt av dei same to tala som løysinga mellom alle par på sannsynslina.
theorem adjustment (T : Device) (lt : l < u) (a : T.a = 1) (b : T.b = 0)
    (hn : 0 < n) :
    Optimal n (output T l) (output T u) ↔
      T.β = strength l u (mark n) ∧ bias T = placement l u (mark n) := by
  have clear (d : ℝ) : output T d = chance T d := by
    simp [output,Outcome.realise,a,b,chance]
  obtain ⟨hp,low,_⟩ := mark_balanced hn
  rw [clear,clear,← symmetric T lt hp low]
  constructor
  · intro o
    obtain ⟨bal,hu⟩ := (characterize hn).mp o
    have e := fixed_mark hn (optimum hn bal)
    exact ⟨e,by rw [hu,e]⟩
  · rintro ⟨h,k⟩
    rw [h,k]
    exact asymptotic.1 n hn

def instrument (lt : l < u) (hn : 0 < n) : Device where
  μ := fun i => if i then 1 else exp (placement l u (mark n))
  pos := fun i => by split <;> positivity
  β := strength l u (mark n)
  nonneg := (strength_pos lt (mark_balanced hn).1 (mark_balanced hn).2.1).le
  a := 1
  b := 0
  a_mem := ⟨by norm_num,le_rfl⟩
  b_mem := ⟨le_rfl,by norm_num⟩

--@ 7.3217 7.3218 | P | Eit og same apparat kan stillast inn slik at det gjev begge dei beste merka ved dei to gamle grensene, for kvart positivt tal på forsøk.
theorem realise_optimum (lt : l < u) (hn : 0 < n) :
    Optimal n (output (instrument lt hn) l) (output (instrument lt hn) u) := by
  apply (adjustment _ lt rfl rfl hn).mpr
  exact ⟨rfl,by simp [instrument,bias]⟩

--@ 7.3215 7.32181 | P | Med eitt forsøk er den beste styrken og det beste forholdet mellom grunnvektene dei same som ved størst mogleg margin under ei fast feilgrense.
theorem single (l u : ℝ) :
    strength l u (mark 1) = scale l u ∧ placement l u (mark 1) = offset l u := by
  have first_mark := fixed_mark (n := 1) (p := 1/3) (by decide)
    (by norm_num; exact Risk.first.1)
  have e : strength l u (mark 1) = scale l u := by
    rw [← first_mark]
    norm_num [strength,excursion,scale]
  rw [placement,e]
  exact ⟨rfl,rfl⟩

--@ 7.32183 | P | Når talet på forsøk veks utan grense, nærmar den beste styrken seg det doble av den beste styrken for eitt forsøk.
theorem doubling (l u : ℝ) :
    Tendsto (fun n => strength l u (mark n)) atTop (𝓝 (2*strength l u (mark 1))) := by
  have h := asymptotic.2.2.div asymptotic.2.1 (by norm_num : (1:ℝ)/5 ≠ 0)
  have k := ((h.log (by norm_num)).const_mul 2).div_const (u-l)
  rw [(single l u).1]
  have e : 2 * log ((4/5)/(1/5)) / (u-l) = 2*scale l u := by
    rw [show ((4:ℝ)/5)/(1/5) = 2^2 by norm_num,log_pow,scale]
    push_cast
    ring
  rw [e] at k
  exact k

end Experiment
end Formlaere
