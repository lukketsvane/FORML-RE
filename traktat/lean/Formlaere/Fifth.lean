import Formlaere.Counting

/-! Det nedre merket nærmar seg ein femdel. Provet brukar alle rekkjene
for ei øvre grense for feilen og berre dei jamnaste for ei nedre.
Ingen normaltilnærming er nytta. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc Real Filter Topology
variable {n : ℕ} {p : ℝ}

--@ 7.32183 | P | I den beste prøva kan det nedre merket aldri liggje under ein femdel. Her er ei øvre grense ved kvadratrøter nok.
theorem lower (hn : 0 < n) (bal : Balanced n p) : 1/5 ≤ p := by
  obtain ⟨hp,_,hq⟩ := mem bal
  have cmp := comparison hp hq n
  rw [bal.2.2,iid hp hq,sub_sub_cancel,
      show √p * √(1-p) + √(1-p) * √p = 2*√p*√(1-p) by ring] at cmp
  have le : 1-p ≤ 2*√p*√(1-p) := by
    by_contra! h
    exact (not_lt_of_ge cmp) (pow_lt_pow_left₀ h (by positivity) hn.ne')
  have sq := pow_le_pow_left₀ hq.1 le 2
  rw [mul_pow,mul_pow,sq_sqrt hp.1,sq_sqrt hq.1] at sq
  have pos : 0 < 1-p := by linarith [bal.2.1]
  by_contra! h
  nlinarith [mul_pos (show 0 < 1-5*p by linarith) pos]

--@ 7.32183 | P | Med r lik oddsa for det nedre merket er r gonger (4r) i n-te potens høgst (n + 1) i andre potens. Kravet kjem frå det midtre leddet av binomialsummen.
theorem power_bound (bal : Balanced n p) :
    (4*(p/(1-p)))^n * (p/(1-p)) ≤ (n+1:ℝ)^2 := by
  have q : 0 < 1-p := by linarith [bal.2.1]
  let r := p/(1-p)
  have rpos : 0 < r := div_pos bal.1 q
  have lt : r < 1 := (div_lt_iff₀ q).mpr (by linarith [bal.2.1])
  have mid := middle_bound bal.1 bal.2.1 n
  rw [bal.2.2,div_self (pow_pos q n).ne'] at mid
  have bound : (2:ℝ)^n * r^(n-n/2) ≤ (n+1:ℝ) := calc
    _ ≤ ((n+1:ℝ) * n.choose (n/2))*r^(n-n/2) :=
      mul_le_mul_of_nonneg_right (count_bound n) (by positivity)
    _ = _ := mul_assoc _ _ _
    _ ≤ _ := mul_le_of_le_one_right (by positivity) mid
  have small : r^(n+1) ≤ r^(2*(n-n/2)) :=
    (pow_right_strictAnti₀ rpos lt).antitone (by omega)
  calc
    _ = 4^n * r^(n+1) := by rw [mul_pow,pow_succ,mul_assoc]
    _ ≤ 4^n * r^(2*(n-n/2)) := mul_le_mul_of_nonneg_left small (by positivity)
    _ = ((2:ℝ)^n * r^(n-n/2))^2 := by
      rw [mul_pow,← pow_mul, mul_comm 2 (n-n/2),pow_mul,
        mul_comm n 2,pow_mul,show (2:ℝ)^2 = 4 by norm_num]
    _ ≤ _ := pow_le_pow_left₀ (by positivity) bound _

theorem dies {a : ℝ} (pos : 0 ≤ a) (lt : a < 1) :
    Tendsto (fun n : ℕ => (n+1:ℝ)^2 * a^n) atTop (𝓝 0) := by
  have h₀ := tendsto_pow_atTop_nhds_zero_of_lt_one pos lt
  have h₁ := tendsto_pow_const_mul_const_pow_of_lt_one 1 pos lt
  have h₂ := tendsto_pow_const_mul_const_pow_of_lt_one 2 pos lt
  have h := (h₂.add (h₁.const_mul 2)).add h₀
  simp only [mul_zero,add_zero] at h
  exact h.congr' (Eventually.of_forall fun i => by dsimp; ring)

--@ 7.32183 | P | Korleis merket enn flyttar seg frå steg til steg, ligg det til sist under kvart tal som er større enn ein femdel.
theorem eventually_low {x : ℝ} (hx : 1/5 < x) :
    ∀ᶠ n : ℕ in atTop, ∀ p : ℝ, Balanced n p → p < x := by
  by_cases h : 1/2 ≤ x
  · exact Eventually.of_forall fun _ _ hp => hp.2.1.trans_le h
  have pos : 0 < 1-x := by linarith
  let r := x/(1-x)
  have big : 1/4 < r := (lt_div_iff₀ pos).mpr (by linarith)
  have ratio : 0 < r := by linarith
  have factor : 0 < 4*r := by positivity
  have goes := dies (a := 1/(4*r)) (by positivity) ((div_lt_iff₀ factor).mpr (by linarith))
  filter_upwards [goes.eventually (gt_mem_nhds ratio)] with k small
  intro t ht
  by_contra! failed
  have q : 0 < 1-t := by linarith [ht.2.1]
  have tp := ht.1
  have larger : r ≤ t/(1-t) := (div_le_div_iff₀ pos q).mpr (by linarith)
  have bound : r * (4*r)^k ≤ (k+1:ℝ)^2 := by
    rw [mul_comm]
    refine le_trans ?_ (power_bound ht)
    exact mul_le_mul (pow_le_pow_left₀ factor.le
      (mul_le_mul_of_nonneg_left larger (by norm_num)) k) larger ratio.le (by positivity)
  have too : r ≤ (k+1:ℝ)^2 * (1/(4*r))^k := by
    rw [div_pow,one_pow,mul_one_div]
    exact (le_div_iff₀ (pow_pos factor _)).mpr bound
  exact (not_lt_of_ge too) small

def mark (n : ℕ) := if hn : 0 < n then (crossing hn).choose else 0
theorem mark_balanced (hn : 0 < n) : Balanced n (mark n) := by
  rw [mark,dif_pos hn]
  exact (crossing hn).choose_spec

--@ 7.3218 7.32183 | P | Dei eintydig beste merka går mot ein femdel og fire femdelar når talet på uavhengige forsøk veks utan grense.
theorem asymptotic :
    (∀ n, 0 < n → Optimal n (mark n) (1-mark n)) ∧
    Tendsto mark atTop (𝓝 (1/5)) ∧
    Tendsto (fun n => 1-mark n) atTop (𝓝 (4/5)) := by
  have h : Tendsto mark atTop (𝓝 (1/5)) := by
    apply tendsto_order.mpr
    constructor
    · intro a ha
      filter_upwards [eventually_gt_atTop 0] with k hk
      exact ha.trans_le (lower hk (mark_balanced hk))
    · intro b hb
      filter_upwards [eventually_gt_atTop 0,eventually_low hb] with k hk upper
      exact upper _ (mark_balanced hk)
  refine ⟨fun _ hn => optimum hn (mark_balanced hn),h,?_⟩
  have v := h.const_sub 1
  norm_num at v ⊢
  exact v

end Risk
end Formlaere
