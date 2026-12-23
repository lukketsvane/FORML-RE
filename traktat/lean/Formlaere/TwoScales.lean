import Formlaere.Attainment

/-! Eigne omsyn og innverknad. Ein skilnad kan nærme seg null
og gje nøyaktig to mot éin i kvar prøve likevel. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace TwoScales
open Real Filter Topology Care

def give (t : ℝ) := (2-t)/(2+t)

--@ 6.741 6.7411 | P | I familien i 6.7411 er delen som går til den andre, mellom null og éin. Når t er éin får me att delinga i 6.7404.
theorem valid {t : ℝ} (pos : 0 < t) (ht : t ≤ 2) :
    0 ≤ give t ∧ give t < 1 ∧ give 1 = 1/3 := by
  unfold give
  exact ⟨div_nonneg (by linarith) (by linarith),
    (div_lt_iff₀ (by linarith : 0 < 2+t)).mpr (by linarith),by norm_num⟩

--@ 6.7411 | P | Når dei to eigne skilnadene er 2 og −2 og dei gjev kvarandre den oppgjevne delen, står nøyaktig t og −t att etter all overføring.
theorem effective {t : ℝ} (pos : 0 < t) (ht : t ≤ 2) (x y : ℝ) :
    (x = (1-give t)*2+give t*y ∧ y = (1-give t)*(-2)+give t*x) ↔
      x = t ∧ y = -t := by
  have v := valid pos ht
  rw [two v.1 v.2.1]
  have h : 0 < 1+give t := by linarith [v.1]
  have e : (2 + give t * (-2))/(1+give t) = t := by
    rw [div_eq_iff h.ne']
    unfold give
    field_simp
    ring
  have e' : (-2 + give t * 2)/(1+give t) = -t := by
    rw [div_eq_iff h.ne']
    unfold give
    field_simp
    ring
  rw [e,e']

--@ 6.7411 | D | For kvar positiv t vert begge oddsforholda og valsannsyna ståande urørte når styrken er log 2 delt på t.
theorem persistent {t : ℝ} (pos : 0 < t) :
    0 < log 2 / t ∧
    exp (log 2 / t * t) = 2 ∧ exp (log 2 / t * (-t)) = 1/2 ∧
    logistic (log 2 / t * t) = 2/3 ∧ logistic (log 2 / t * (-t)) = 1/3 := by
  constructor
  · exact div_pos (log_pos (by norm_num)) pos
  · norm_num [mul_neg,div_mul_cancel₀ _ pos.ne',logistic,exp_neg,exp_log (by norm_num : (0:ℝ) < 2)]

--@ 6.7411 | P | Når t nærmar seg null, minkar både det kvar held att, og skilnaden mellom dei, mot null.
theorem vanish :
    Tendsto (fun t => 1-give t) (𝓝 0) (𝓝 0) ∧ Tendsto (fun t : ℝ => t-(-t)) (𝓝 0) (𝓝 0) := by
  have h : ContinuousAt (fun t => 1-give t) 0 := by
    unfold give
    fun_prop (disch := norm_num)
  have k : ContinuousAt (fun t : ℝ => t - (-t)) 0 := by fun_prop
  constructor
  · simpa [give] using h.tendsto
  · simpa using k.tendsto

--@ 6.7412 | P | Om den eine held att a og den andre b, går resten til den andre. For eigne vurderingar 0 og 1 er dette heile løysinga.
theorem uneven {a b : ℝ} (pa : 0 < a) (ha : a ≤ 1) (pb : 0 < b) (x y : ℝ) :
    (x = (1-a)*y ∧ y = b+(1-b)*x) ↔
      x = (1-a)*b/(a+b-a*b) ∧ y = b/(a+b-a*b) := by
  have nn : a+b-a*b ≠ 0 := by nlinarith
  constructor
  · rintro ⟨rfl,w⟩
    have e : y = b/(a+b-a*b) := by
      rw [eq_div_iff nn]
      linarith
    simp [e,mul_div_assoc]
  · rintro ⟨rfl,rfl⟩
    constructor <;> field_simp
    ring

def left (t : ℝ) := (1-2*t)/(3-2*t)
def right (t : ℝ) := 1/(3-2*t)

--@ 6.7412 | P | Fordoblar me vekta hjå den eine, kjem det an på kven det er. Formlane gjeld for kvar positiv t opp til ein halv.
theorem alternate {t : ℝ} (pos : 0 < t) (small : 2*t ≤ 1) (x y : ℝ) :
    ((x=(1-2*t)*y ∧ y=t+(1-t)*x) ↔ x=left t ∧ y=right t) ∧
    ((x=(1-t)*y ∧ y=2*t+(1-2*t)*x) ↔ x=1-right t ∧ y=1-left t) := by
  have n : 3-2*t ≠ 0 := by linarith
  have d : 2*t+t-2*t*t ≠ 0 := by
    rw [show 2*t+t-2*t*t = t*(3-2*t) by ring]
    exact mul_ne_zero pos.ne' n
  have u : t+2*t-t*(2*t) ≠ 0 := by
    rw [show t+2*t-t*(2*t) = t*(3-2*t) by ring]
    exact mul_ne_zero pos.ne' n
  constructor
  · rw [uneven (show 0 < 2*t by linarith) small pos]
    apply and_congr <;> apply iff_of_eq <;> congr 1 <;> simp only [left,right] <;> field_simp <;> ring
  · rw [uneven pos (by linarith) (show 0 < 2*t by linarith)]
    apply and_congr <;> apply iff_of_eq <;> congr 1 <;> simp only [left,right] <;> field_simp <;> ring

--@ 6.7412 | D | Dei to vegane gjev sams verdi 1/3 langs den eine og 2/3 langs den andre.
theorem limits :
    Tendsto left (𝓝 0) (𝓝 (1/3)) ∧ Tendsto right (𝓝 0) (𝓝 (1/3)) ∧
    Tendsto (fun t => 1-right t) (𝓝 0) (𝓝 (2/3)) ∧
    Tendsto (fun t => 1-left t) (𝓝 0) (𝓝 (2/3)) := by
  have l : ContinuousAt left 0 := by unfold left; fun_prop (disch := norm_num)
  have r : ContinuousAt right 0 := by unfold right; fun_prop (disch := norm_num)
  refine ⟨?_,?_,?_,?_⟩
  · simpa [left] using l.tendsto
  · simpa [right] using r.tendsto
  · have h := r.tendsto.const_sub 1
    norm_num [right] at h ⊢
    exact h
  · have h := l.tendsto.const_sub 1
    norm_num [left] at h ⊢
    exact h

def size (n : ℕ) := ((1:ℝ)/3)^(n+1)
def first (n : ℕ) := if n%2=0 then 2*size n else size n
def second (n : ℕ) := if n%2=0 then size n else 2*size n
def x (n : ℕ) := if n%2=0 then left (size n) else 1-right (size n)
def y (n : ℕ) := if n%2=0 then right (size n) else 1-left (size n)

theorem tends : Tendsto size atTop (𝓝 0) := by
  have t := tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/3) (by norm_num : (1:ℝ)/3 < 1)
  unfold size
  simpa only [pow_succ,zero_mul] using t.mul_const (1/3)

theorem positive (n : ℕ) : 0 < size n ∧ 2*size n ≤ 1 := by
  have h : ((1:ℝ)/3)^n ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  unfold size
  exact ⟨by positivity,by rw [pow_succ]; linarith⟩

--@ 6.7412 | D | Me kan skifte om kven som held dobbelt så mykje att, og likevel la begge eigenvektene minke strengt ved kvart steg og gå mot null.
theorem decreasing :
    (∀ n, 0 < first n ∧ first n ≤ 1 ∧ 0 < second n ∧ second n ≤ 1 ∧
       first (n+1) < first n ∧ second (n+1) < second n) ∧
    Tendsto first atTop (𝓝 0) ∧ Tendsto second atTop (𝓝 0) := by
  have both (n : ℕ) :
      size n ≤ first n ∧ first n ≤ 2*size n ∧ size n ≤ second n ∧ second n ≤ 2*size n := by
    unfold first second
    have h := (positive n).1
    split <;> exact ⟨by linarith,by linarith,by linarith,by linarith⟩
  have z : Tendsto (fun n => 2 * size n) atTop (𝓝 0) := by simpa using tends.const_mul 2
  refine ⟨?_,tendsto_of_tendsto_of_tendsto_of_le_of_le tends z (fun n => (both n).1)
    (fun n => (both n).2.1),tendsto_of_tendsto_of_tendsto_of_le_of_le tends z
    (fun n => (both n).2.2.1) (fun n => (both n).2.2.2)⟩
  intro n
  have e : size (n+1) = size n / 3 := by unfold size; rw [pow_succ]; ring
  obtain ⟨a,b,c,d⟩ := both n
  obtain ⟨_,b',_,d'⟩ := both (n+1)
  obtain ⟨l,h⟩ := positive n
  constructor
  · linarith
  · exact ⟨by linarith,by linarith,by linarith,by linarith,by linarith⟩

--@ 6.7412 | D | Ved kvart steg er tala det eintydige svaret på dei to likningane. Differansen mellom tala går mot null.
theorem same_direction :
    (∀ n, x n = (1-first n)*y n ∧ y n = second n+(1-second n)*x n) ∧
    Tendsto (fun n => x n - y n) atTop (𝓝 0) := by
  constructor
  · intro n
    have h := alternate (positive n).1 (positive n).2 (x n) (y n)
    by_cases e : n%2 = 0
    · simpa only [first,second,if_pos e] using h.1.mpr (by simp [x,y,e])
    · simpa only [first,second,if_neg e] using h.2.mpr (by simp [x,y,e])
  · have eq : (fun n => x n - y n) = fun n => left (size n) - right (size n) := by
      funext n
      unfold x y
      split <;> ring
    rw [eq]
    simpa [Function.comp_def] using (limits.1.comp tends).sub (limits.2.1.comp tends)

--@ 6.7412 | D | Ingen av dei to vurderingane har ei grense. På annankvart steg går dei mot ein tredel og på dei andre mot to tredelar.
theorem no_limit : ¬ (∃ r, Tendsto x atTop (𝓝 r)) ∧ ¬ (∃ r, Tendsto y atTop (𝓝 r)) := by
  have ev : Tendsto (fun n : ℕ => 2*n) atTop atTop :=
    tendsto_atTop_mono (f := id) (fun n => by dsimp; omega) tendsto_id
  have od : Tendsto (fun n : ℕ => 2*n+1) atTop atTop :=
    tendsto_atTop_mono (f := id) (fun n => by dsimp; omega) tendsto_id
  have l : Tendsto (fun n => x (2*n)) atTop (𝓝 (1/3)) := by
    simpa [Function.comp_def,x] using limits.1.comp (tends.comp ev)
  have r : Tendsto (fun n => x (2*n+1)) atTop (𝓝 (2/3)) := by
    have odd (n : ℕ) : (2*n+1)%2 ≠ 0 := by omega
    simpa only [Function.comp_def,x,if_neg (odd _)] using limits.2.2.1.comp (tends.comp od)
  have absent : ¬ ∃ s, Tendsto x atTop (𝓝 s) := by
    rintro ⟨s,h⟩
    have a := tendsto_nhds_unique l (h.comp ev)
    have b := tendsto_nhds_unique r (h.comp od)
    linarith
  refine ⟨absent,?_⟩
  rintro ⟨s,h⟩
  exact absent ⟨s,by simpa using same_direction.2.add h⟩

end TwoScales
end Formlaere
