import Formlaere.Range
import Formlaere.Bands

/-! Eitt formgjevingsval. Del utslagsrommet mellom nedre avvising,
skilje innanfor den sams modellen og øvre avvising. Styrken og
forholdet mellom grunnvektene kan veljast. Gjennomføringa står fast. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Experiment
open Reading Outcome Real

variable (T : Device)

def margin (l u : ℝ) := narrow T.b (output T l) (output T u) T.a
def scale (l u : ℝ) := 2 * log 2 / (u-l)
def offset (l u : ℝ) := - scale l u * (l+u)/2

--@ 6.64315 | P | Det minste av dei tre romma er høgst ein tredel av spennet i gjennomføringa. Dette gjeld ved alle val av styrke og grunnvekter.
theorem ceiling (l u : ℝ) : margin T l u ≤ (T.a - T.b)/3 :=
  (thirds _ _ _ _).1

--@ 6.64315 | P | Heile tredelen krev valsannsyn 1/3 og 2/3 ved endane. Det gjeld same kor mykje skilnaden vert dempa i gjennomføringa, så lenge ho skil vala.
theorem target (h : Active T) (l u : ℝ) : margin T l u = (T.a-T.b)/3 ↔
    chance T l = 1/3 ∧ chance T u = 2/3 := by
  rw [margin,(thirds _ _ _ _).2]
  have first : (2*T.b+T.a)/3 = realise T.a T.b (1/3) := by unfold realise; ring
  have last : (T.b+2*T.a)/3 = realise T.a T.b (2/3) := by unfold realise; ring
  rw [first,last]
  have inj := (informative T.a T.b).mpr (ne_of_gt h.2)
  exact and_congr inj.eq_iff inj.eq_iff

theorem log_target (l u : ℝ) :
    (chance T l = 1/3 ∧ chance T u = 2/3) ↔
    (bias T + T.β*l = -log 2 ∧ bias T + T.β*u = log 2) := by
  constructor
  · rintro ⟨hl,hu⟩
    rw [← line T l,← line T u,hl,hu]
    norm_num
    rw [one_div,log_inv]
  · rintro ⟨hl,hu⟩
    rw [odds_map,odds_map,hl,hu]
    norm_num [Care.logistic,exp_neg,exp_log (by norm_num : (0:ℝ) < 2)]

--@ 6.64315 6.64316 | P | Eit ekte intervall har éin og berre éin beste styrke og eitt beste forhold mellom grunnvektene. Berre ein sams faktor i vektene står fri.
theorem best (h : Active T) {l u : ℝ} (lt : l < u) :
    margin T l u = (T.a-T.b)/3 ↔ T.β = scale l u ∧ bias T = offset l u := by
  rw [target T h,log_target]
  have e : scale l u * (u-l) = 2*log 2 := div_mul_cancel₀ _ (sub_pos.mpr lt).ne'
  unfold offset
  constructor
  · rintro ⟨hl,hu⟩
    have k : T.β = scale l u := by
      apply mul_right_cancel₀ (sub_pos.mpr lt).ne'
      linarith
    rw [k] at hl hu
    exact ⟨k,by linarith⟩
  · rintro ⟨a,b⟩
    rw [a,b]
    constructor <;> linarith

variable {l u : ℝ}

theorem scale_pos (lt : l < u) : 0 < scale l u :=
  div_pos (mul_pos (by norm_num) (log_pos (by norm_num))) (sub_pos.mpr lt)

def tune (lt : l < u) : Device where
  μ := fun i => if i then 1 else exp (offset l u)
  pos := fun i => by split <;> positivity
  β := scale l u
  nonneg := (scale_pos lt).le
  a := T.a
  b := T.b
  a_mem := T.a_mem
  b_mem := T.b_mem

--@ 6.64316 | P | Ei uttrykkeleg innstilling møter den øvre grensa for kvart ekte intervall. Ho endrar berre grunnvektene og styrken.
theorem reaches (h : T.b < T.a) (lt : l < u) :
    Active (tune T lt) ∧ margin (tune T lt) l u = (T.a-T.b)/3 := by
  have act : Active (tune T lt) := ⟨scale_pos lt,h⟩
  refine ⟨act,(best _ act lt).mpr ⟨rfl,?_⟩⟩
  simp [bias,tune]

--@ 6.64316 6.7404 | P | Med 3/4 og 1/4 gjev dei to valsannsyna 1/3 og 2/3 akkurat 5/12 og 7/12. Kvar av dei tre skilnadene er lik 1/6.
theorem quarters :
    scale (-1) 1 = log 2 ∧ offset (-1) 1 = 0 ∧
    realise (3/4) (1/4) (1/3) = 5/12 ∧ realise (3/4) (1/4) (2/3) = 7/12 ∧
    narrow (1/4) (5/12) (7/12) (3/4) = 1/6 := by
  norm_num [scale,offset,realise,narrow]

end Experiment
end Formlaere
