import Formlaere.Bound
import Mathlib.Tactic.LinearCombination

/-! Eit taldøme som møter øvre grense i heile kjeda frå den eine
agenten til den andre og frå valet til den realiserte forma. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Care
open Real Outcome

--@ 6.73 6.7311 6.7404 | P | Etter alle omvegane mellom to som gjev kvarandre delen c, er vekta hjå den andre c/(1+c). Begge vurderingane er eintydige for 0 ≤ c < 1.
theorem two {x y c a b : ℝ} (hc : 0 ≤ c) (lt : c < 1) :
    (x = (1-c)*a+c*y ∧ y = (1-c)*b+c*x) ↔
    (x = (a+c*b)/(1+c) ∧ y = (b+c*a)/(1+c)) := by
  have pos : 0 < 1+c := by linarith
  constructor
  · rintro ⟨h,k⟩
    have nonzero : 1-c ≠ 0 := by linarith
    constructor
    · rw [eq_div_iff pos.ne']
      apply mul_left_cancel₀ nonzero
      linear_combination h + c*k
    · rw [eq_div_iff pos.ne']
      apply mul_left_cancel₀ nonzero
      linear_combination k + c*h
  · rintro ⟨rfl,rfl⟩
    constructor <;> field_simp <;> ring

--@ 6.732 | P | Ved full gjensidig overføring er alt og berre det dei to er samde om, ei løysing.
theorem circular (a b x y : ℝ) :
    (x = (1-(1:ℝ))*a+1*y ∧ y = (1-(1:ℝ))*b+1*x) ↔ x = y := by
  simp [eq_comm]

--@ 6.732 6.741 | P | I det symmetriske tilfellet går dei to vurderingane til det same aritmetiske middelet, sjølv om likninga ved full overføring let alle sams verdiar stå opne.
theorem two_limit (a b : ℝ) :
    Filter.Tendsto (fun c : ℝ => (a+c*b)/(1+c))
      (nhds 1) (nhds ((a+b)/2)) := by
  have k : ContinuousAt (fun c : ℝ => (a+c*b)/(1+c)) 1 := by
    apply ContinuousAt.div
    · fun_prop
    · fun_prop
    · norm_num
  have h := k.tendsto
  norm_num at h
  exact h

def p (i : Bool) : ℝ := if i then 1/4 else 3/4
def q (i : Bool) : ℝ := if i then 3/4 else 1/4
def g (i : Bool) : ℝ := if i then -2 else 2

--@ 6.7404 | P | Ein tredel i kvar omgang gjev tre firedelar heime og ein firedel hjå den andre. Ved eigne skilnader 2 og −2 vert dei endelege skilnadene 1 og −1.
theorem exact_shares :
    (∀ i, p i = (1-(1:ℝ)/3)*(if i then 0 else 1) + (1/3)*q i ∧
          q i = (1-(1:ℝ)/3)*(if i then 1 else 0) + (1/3)*p i) ∧
    (∑ i, p i) = 1 ∧ (∑ i, q i) = 1 ∧ delta p q = 1/2 ∧
    value p g = 1 ∧ value q g = -1 := by
  constructor
  · intro i
    cases i <;> norm_num [p,q]
  · norm_num [Fintype.sum_bool,p,q,g,delta,value]

--@ 6.7404 6.7405 | P | Forholda er to mot éin og éin mot to. Sannsyna er to tredelar og éin tredel.
theorem exact_probabilities :
    exp (log 2 * value p g) = 2 ∧ exp (log 2 * value q g) = 1/2 ∧
    logistic (log 2 * value p g) = 2/3 ∧ logistic (log 2 * value q g) = 1/3 := by
  obtain ⟨_,_,_,_,h,k⟩ := exact_shares
  norm_num [h,k,logistic,exp_neg,exp_log (by norm_num : (0:ℝ) < 2)]

--@ 6.7403 6.7404 | P | Ved gjennomføring med 3/4 og 1/4 er utfalla 7/12 og 5/12. Både venstre og høgre side av grensa er nøyaktig 1/6.
theorem attained :
    let a : ℝ := 3/4
    let b : ℝ := 1/4
    let s := realise a b (logistic (log 2 * value p g))
    let t := realise a b (logistic (log 2 * value q g))
    s = 7/12 ∧ t = 5/12 ∧ |s-t| = 1/6 ∧
      |s-t| = |a-b| * tanh (log 2 * 1 * 4 * delta p q / 4) := by
  obtain ⟨_,_,u,v⟩ := exact_probabilities
  obtain ⟨_,_,_,d,_,_⟩ := exact_shares
  dsimp only
  rw [u,v,d,tanh_form,show 2*(log 2 * 1 * 4 * (1/2) / 4) = log 2 by ring,
      exp_log (by norm_num : (0:ℝ) < 2)]
  norm_num [realise,abs_div]

end Care
end Formlaere
