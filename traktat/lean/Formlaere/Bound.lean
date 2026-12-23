import Formlaere.Outcome

/-! Eit skifte av innverknad. Tre skilje verkar etter kvarandre.
Kor ulikt endar vektene? Kor ulikt vel dei to? Kor ulikt vert vala
sette ut i livet? Den siste fila med taldømet prøver alle tre samstundes. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Care
open Real Outcome
variable {I : Type} [Fintype I]

def delta (p q : I → ℝ) := (∑ i, |p i - q i|)/2
def value (p g : I → ℝ) := ∑ i, p i * g i

--@ 6.7401 6.7402 6.7403 | P | To like store massar på same skala skil seg i middel med høgst spennet gonger halvparten av summen av dei absolutte vektskilnadene.
theorem spread {p q g : I → ℝ} {a b : ℝ} (equal : ∑ i, p i = ∑ i, q i)
    (lo : ∀ i, a ≤ g i) (hi : ∀ i, g i ≤ b) :
    |value p g - value q g| ≤ (b-a) * delta p q := by
  let c := (a+b)/2
  have zero : ∑ i, (p i - q i)*c = 0 := by
    rw [← Finset.sum_mul,Finset.sum_sub_distrib,equal,sub_self,zero_mul]
  have centered : value p g - value q g = ∑ i, (p i - q i)*(g i-c) := by
    simp_rw [mul_sub]
    rw [Finset.sum_sub_distrib,zero,sub_zero,value,value,← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [centered]
  calc
    _ ≤ ∑ i, |(p i - q i)*(g i-c)| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, |p i - q i| * ((b-a)/2) := by
        apply Finset.sum_le_sum
        intro i _
        rw [abs_mul]
        apply mul_le_mul_of_nonneg_left _ (abs_nonneg _)
        unfold c
        rw [abs_le]
        constructor <;> linarith [lo i,hi i]
    _ = _ := by rw [← Finset.sum_mul,delta]; ring

def logistic (z : ℝ) := exp z / (1 + exp z)

theorem tanh_form (t : ℝ) : tanh t = (exp (2*t)-1)/(exp (2*t)+1) := by
  rw [tanh_eq_sinh_div_cosh,sinh_eq,cosh_eq,div_div_div_cancel_right₀ (by norm_num : (2:ℝ) ≠ 0)]
  have pos := (exp_pos (-t)).ne'
  rw [show 2*t = t - -t by ring,exp_sub,div_sub_one pos,div_add_one pos,
    div_div_div_cancel_right₀ pos]

theorem tanh_mono : Monotone tanh := by
  intro x y le
  have h : exp (2*x) ≤ exp (2*y) := exp_le_exp.mpr (by linarith)
  rw [tanh_form,tanh_form]
  apply (div_le_div_iff₀ (by positivity) (by positivity)).2
  linarith

theorem tanh_quarter (x y : ℝ) :
    tanh ((x-y)/4) = (exp (x/2) - exp (y/2))/(exp (x/2) + exp (y/2)) := by
  rw [tanh_form,show 2*((x-y)/4) = x/2 - y/2 by ring,exp_sub,
    div_sub_one (exp_pos _).ne',div_add_one (exp_pos _).ne',
    div_div_div_cancel_right₀ (exp_pos _).ne']

theorem centered_pair {u v : ℝ} (hu : 0 < u) (hv : 0 < v) (h : v ≤ u) :
    u^2/(1+u^2) - v^2/(1+v^2) ≤ (u-v)/(u+v) := by
  rw [div_sub_div _ _ (by positivity : 1+u^2 ≠ 0) (by positivity : 1+v^2 ≠ 0)]
  apply (div_le_div_iff₀ (by positivity) (by positivity)).2
  linarith only [mul_nonneg (sub_nonneg.mpr h) (sq_nonneg (u*v-1))]

--@ 6.7403 | P | Ved fast skilnad i log-odds er avstanden mellom to valsannsyn størst når log-oddsa er motsette.
theorem logistic_bound (x y : ℝ) :
    |logistic x - logistic y| ≤ tanh (|x-y|/4) := by
  have ordered (s t : ℝ) (h : t ≤ s) :
      |logistic s - logistic t| ≤ tanh (|s-t|/4) := by
    have mono : logistic t ≤ logistic s := by
      unfold logistic
      apply (div_le_div_iff₀ (by positivity) (by positivity)).2
      linarith [exp_le_exp.mpr h]
    rw [abs_of_nonneg (sub_nonneg.mpr mono),abs_of_nonneg (sub_nonneg.mpr h),tanh_quarter]
    have square (z : ℝ) : exp z = exp (z/2)^2 := by
      rw [pow_two, ← exp_add,add_halves]
    unfold logistic
    rw [square s,square t]
    exact centered_pair (exp_pos _) (exp_pos _) (exp_le_exp.mpr (by linarith))
  rcases le_total y x with h|h
  · exact ordered x y h
  · rw [abs_sub_comm,abs_sub_comm x y]
    exact ordered y x h

--@ 6.7403 | P | Like store motsette log-odds når grensa nøyaktig.
theorem centered_equal (x : ℝ) :
    logistic x - logistic (-x) = tanh (x/2) := by
  rw [logistic,logistic,exp_neg,tanh_form,mul_div_cancel₀ _ (by norm_num : (2:ℝ) ≠ 0)]
  have h := exp_pos x
  field_simp
  ring

--@ 6.7403 | P | Endeleg utfallsgrense når endringa i log-odds er kjend.
theorem channel_bound {x y d : ℝ} (a b : ℝ) (h : |x-y| ≤ d) :
    |realise a b (logistic x) - realise a b (logistic y)| ≤ |a-b| * tanh (d/4) := by
  rw [attenuate]
  exact mul_le_mul_of_nonneg_left ((logistic_bound x y).trans
    (tanh_mono (div_le_div_of_nonneg_right h (by norm_num)))) (abs_nonneg _)

--@ 6.74 6.7401 6.7402 6.7403 6.7405 | P | Hovudgrensa for to val. Kvar vekt som står fast, også forholdet mellom grunnvektene, inngår i same ledd c.
theorem influence {p q g : I → ℝ} {l u β w : ℝ} (a b c : ℝ)
    (bp : 0 ≤ β) (wp : 0 ≤ w) (onep : ∑ i, p i = 1) (oneq : ∑ i, q i = 1)
    (lo : ∀ i, l ≤ g i) (hi : ∀ i, g i ≤ u) :
    |realise a b (logistic (c + β*w*value p g)) -
      realise a b (logistic (c + β*w*value q g))| ≤
       |a-b| * tanh (β*w*(u-l)*delta p q/4) := by
  apply channel_bound
  rw [add_sub_add_left_eq_sub,← mul_sub,abs_mul,abs_of_nonneg (mul_nonneg bp wp),mul_assoc (β*w) (u-l)]
  exact mul_le_mul_of_nonneg_left (spread (onep.trans oneq.symm) lo hi) (mul_nonneg bp wp)

--@ 6.613 6.7403 | P | For to val er logistikkfunksjonen av log-oddsa det første valsannsynet.
theorem logistic_odds {p q : ℝ} (hp : 0 < p) (hq : 0 < q) (h : p+q = 1) :
    logistic (log (p/q)) = p := by
  rw [logistic,exp_log (div_pos hp hq)]
  apply (div_eq_iff (by positivity : 1+p/q ≠ 0)).2
  field_simp
  nlinarith

--@ 6.7403 | P | Same grense skriven direkte for to normaliserte par valsannsyn. Innverknaden som vert flytt, er den einaste endringa i log-oddsa.
theorem actual_choices {p q g : I → ℝ} {l u β w x z x' z' : ℝ} (a b : ℝ)
    (bp : 0 ≤ β) (wp : 0 ≤ w) (onep : ∑ i, p i = 1) (oneq : ∑ i, q i = 1)
    (lo : ∀ i, l ≤ g i) (hi : ∀ i, g i ≤ u)
    (px : 0 < x) (pz : 0 < z) (px' : 0 < x') (pz' : 0 < z')
    (sum : x+z = 1) (sum' : x'+z' = 1)
    (change : log (x/z) - log (x'/z') = β*w*(value p g - value q g)) :
    |(a*x+b*z) - (a*x'+b*z')| ≤ |a-b| * tanh (β*w*(u-l)*delta p q/4) := by
  have t := influence a b (log (x/z) - β*w*value p g) bp wp onep oneq lo hi
  rw [sub_add_cancel,show log (x/z) - β*w*value p g + β*w*value q g = log (x'/z') by
    linarith,logistic_odds px pz sum,logistic_odds px' pz' sum',
    realise,realise,show 1-x = z by linarith,show 1-x' = z' by linarith] at t
  exact t

end Care
end Formlaere
