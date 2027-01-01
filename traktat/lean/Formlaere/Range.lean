import Formlaere.Testability
import Formlaere.Bound

/-! Frå alle moglege skilnader til alle moglege sannsyn på det
nye apparatet. Me kan velje namnet på utfallet slik at a er størst. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Experiment
open Choice Outcome Cycle Real

variable {V : Type} {R : Net V} {x y : V}
variable (T : Device)

def chance (d : ℝ) := prob T.μ (scores d) T.β false
def bias := log (T.μ false / T.μ true)
def Active := 0 < T.β ∧ T.b < T.a

def flip : Device where
  μ := T.μ
  pos := T.pos
  β := T.β
  nonneg := T.nonneg
  a := 1-T.a
  b := 1-T.b
  a_mem := ⟨sub_nonneg.mpr T.a_mem.2,sub_le_self _ T.a_mem.1⟩
  b_mem := ⟨sub_nonneg.mpr T.b_mem.2,sub_le_self _ T.b_mem.1⟩

--@ 6.618 6.64313 | P | Vel me det motsette utfallet, skiftar a og b rekkjefølgje og sannsynet s vert 1 − s. Alle absolutte skilnader vert dei same.
theorem complement (d e : ℝ) :
    output (flip T) d = 1 - output T d ∧
    |output (flip T) d - output (flip T) e| = |output T d - output T e| ∧
    ((flip T).b < (flip T).a ↔ T.a < T.b) := by
  have swap (u : ℝ) : output (flip T) u = 1 - output T u := by
    simp only [output,realise,flip]
    ring
  rw [swap,swap,sub_sub_sub_cancel_left,abs_sub_comm]
  simp [flip]

theorem chance_mem (d : ℝ) : 0 < chance T d ∧ chance T d < 1 := by
  refine ⟨prob_pos T.pos _ _ _,?_⟩
  have h := sum_prob T.pos (scores d) T.β
  rw [Fintype.sum_bool] at h
  unfold chance
  linarith [prob_pos T.pos (scores d) T.β true]

--@ 6.613 6.64313 | P | På den nye kroppen er logaritmen til oddsforholdet ein rett line med stigning lik styrken. Skjeringa er logaritmen til forholdet mellom grunnvektene.
theorem line (d : ℝ) :
    log (chance T d / (1 - chance T d)) = bias T + T.β*d := by
  have h := sum_prob T.pos (scores d) T.β
  rw [Fintype.sum_bool] at h
  have e : 1 - chance T d = prob T.μ (scores d) T.β true := by unfold chance; linarith
  rw [e,chance,log_odds T.pos]
  simp [scores,bias]

theorem odds_map (d : ℝ) : chance T d = Care.logistic (bias T + T.β*d) := by
  have h := chance_mem T d
  rw [← line T d]
  exact (Care.logistic_odds h.1 (sub_pos.mpr h.2) (by ring)).symm

theorem monotone (h : Active T) : StrictMono (output T) := by
  intro u v e
  have lt : chance T u < chance T v := by
    rw [odds_map,odds_map,Care.logistic,Care.logistic,div_lt_div_iff₀ (by positivity) (by positivity)]
    have step := exp_lt_exp.mpr (add_lt_add_left (mul_lt_mul_of_pos_left e h.1) (bias T))
    linarith
  exact sub_pos.mp (by
    change 0 < realise T.a T.b (chance T v) - realise T.a T.b (chance T u)
    rw [contrast]
    exact mul_pos (sub_pos.mpr h.2) (sub_pos.mpr lt))

theorem inside (h : Active T) (d : ℝ) : T.b < output T d ∧ output T d < T.a := by
  have a := sub_pos.mpr h.2
  obtain ⟨l,r⟩ := chance_mem T d
  change T.b < realise T.a T.b (chance T d) ∧ realise T.a T.b (chance T d) < T.a
  unfold realise
  exact ⟨by linarith [mul_pos a l],by linarith [mul_pos a (sub_pos.mpr r)]⟩

theorem onto_chance (hb : 0 < T.β) {p : ℝ} (pos : 0 < p) (lt : p < 1) :
    ∃ d, chance T d = p := by
  refine ⟨(log (p/(1-p))-bias T)/T.β,?_⟩
  rw [odds_map,mul_div_cancel₀ _ hb.ne',add_sub_cancel]
  exact Care.logistic_odds pos (sub_pos.mpr lt) (by ring)

--@ 6.6181 6.64311 6.64313 | P | Alle lokalt moglege utfallssannsyn utgjer nett det opne intervallet frå b til a ved positiv styrke og b mindre enn a.
theorem open_range (h : Active T) {s : ℝ} :
    (∃ d, output T d = s) ↔ T.b < s ∧ s < T.a := by
  constructor
  · rintro ⟨d,rfl⟩
    exact inside T h d
  · rintro ⟨lo,hi⟩
    have e := sub_pos.mpr h.2
    obtain ⟨d,hd⟩ := onto_chance T h.1 (div_pos (sub_pos.mpr lo) e)
      (by rw [div_lt_iff₀ e]; linarith)
    refine ⟨d,?_⟩
    change realise T.a T.b (chance T d) = s
    rw [hd,realise]
    field_simp
    ring

def SharedAt (R : Net V) (x y : V) (s : ℝ) :=
  ∃ f, Fits R f ∧ output T (f y - f x) = s

--@ 6.64312 6.64313 | P | Er endane bundne saman, fyller dei sams vurderingane heile det lukka intervallet mellom dei to endesvara. Kvar verdi er mogleg.
theorem closed_range (h : Active T) (sym : BothWays R) (ok : Test R) (j : Joined R x y)
    {s : ℝ} : SharedAt T R x y s ↔
      output T (-Cycle.dist R y x) ≤ s ∧ s ≤ output T (Cycle.dist R x y) := by
  constructor
  · rintro ⟨f,fit,rfl⟩
    obtain ⟨lo,hi⟩ := (interval sym ok j).1 ⟨f,fit,rfl⟩
    exact ⟨(monotone T h).monotone lo,(monotone T h).monotone hi⟩
  · rintro ⟨lo,hi⟩
    obtain ⟨d,rfl⟩ := (open_range T h).2
      ⟨lt_of_lt_of_le (inside T h _).1 lo,lt_of_le_of_lt hi (inside T h _).2⟩
    have gap := (interval sym ok j).2 ⟨(monotone T h).le_iff_le.mp lo,(monotone T h).le_iff_le.mp hi⟩
    obtain ⟨f,fit,e⟩ := gap
    exact ⟨f,fit,congrArg (output T) e⟩

--@ 6.64311 | P | Utan gamal veg er alle lokalt moglege utfallssannsyn òg moglege under ei sams vurdering.
theorem full_range (h : Active T) (sym : BothWays R) (ok : Test R) (j : ¬ Joined R x y)
    {s : ℝ} : SharedAt T R x y s ↔ T.b < s ∧ s < T.a := by
  rw [← open_range T h]
  constructor
  · rintro ⟨f,fit,e⟩
    exact ⟨_,e⟩
  · rintro ⟨d,rfl⟩
    obtain ⟨f,fit,e⟩ := free sym ok j d
    exact ⟨f,fit,congrArg (output T) e⟩

end Experiment
end Formlaere
