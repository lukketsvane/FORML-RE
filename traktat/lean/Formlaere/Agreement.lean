import Formlaere.Groups
import Formlaere.Bound
import Formlaere.Sensitivity

/-!
Ingen felles fart er føresett for eigenvektene. Det held at den faste
fordelinga av resten fører frå kvar til kvar. Eit vegestimat verkar
allereie før me tek grensa. Det kan vere mykje for stort.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Agreement
open Access CareNet Groups Filter Topology
variable {I : Type} [Fintype I]

structure Routes (I : Type) [Fintype I] where
  P : I → I → ℝ
  pos : ∀ i j, 0 ≤ P i j
  rows : ∀ i, ∑ j, P i j = 1
  reach : ∀ i j, Path (fun i j => 0 < P i j) i j

variable (b : Routes I)
def Fixed (m : Model I) := ∀ i j, m.give i j = (1-m.stop i) * b.P i j

theorem edge {M d : ℝ} {z : I → ℝ} (top : ∀ i, z i ≤ M)
    (gap : ∀ i, z i - act b.P z i ≤ d) (i j : I) :
    b.P i j * (M-z j) ≤ M-z i+d := by
  have sm : ∑ k, b.P i k * (M-z k) = M - act b.P z i := by
    simp_rw [mul_sub]
    rw [Finset.sum_sub_distrib,← Finset.sum_mul,b.rows,one_mul]
    rfl
  calc
    _ ≤ ∑ k, b.P i k * (M-z k) := Finset.single_le_sum
      (fun k _ => mul_nonneg (b.pos i k) (sub_nonneg.mpr (top k))) (Finset.mem_univ _)
    _ = _ := sm
    _ ≤ _ := by linarith [gap i]

theorem along {u v : I} (path : Path (fun i j => 0 < b.P i j) u v) :
    ∃ c : ℝ, 0 ≤ c ∧ ∀ (z : I → ℝ) (d : ℝ), (∀ i, z i ≤ z u) →
      (∀ i, z i - act b.P z i ≤ d) → z u - z v ≤ c*d := by
  induction path with
  | here => exact ⟨0,le_rfl,fun _ _ _ _ => by simp⟩
  | @next x y _ step ih =>
    obtain ⟨c,hc,h⟩ := ih
    refine ⟨(c+1)/b.P x y,by positivity,?_⟩
    intro z d top gap
    rw [div_mul_eq_mul_div, le_div_iff₀ step]
    linarith [edge b top gap x y,h z d top gap]

--@ 6.741 | P | For kvar fast samanhengande fordeling finst ein endeleg konstant. Spennet mellom verdiane er høgst konstanten gonger det største positive avviket frå den interne middellikninga.
theorem oscillation : ∃ C : ℝ, 0 ≤ C ∧ ∀ (z : I → ℝ) (d : ℝ), 0 ≤ d →
    (∀ i, z i - act b.P z i ≤ d) → ∀ u v, |z u-z v| ≤ C*d := by
  classical
  choose c nonneg path using fun u v => along b (b.reach u v)
  let C := ∑ u, ∑ v, c u v
  have rows (u : I) : 0 ≤ ∑ v, c u v := Finset.sum_nonneg fun _ _ => nonneg u _
  refine ⟨C,Finset.sum_nonneg fun i _ => rows i,?_⟩
  intro z d hd gap u v
  obtain ⟨a,_,maximal⟩ := Finset.exists_max_image Finset.univ z ⟨u,Finset.mem_univ _⟩
  have top (i : I) := maximal i (Finset.mem_univ i)
  have bound (j : I) : z a - z j ≤ C*d := by
    have le : c a j ≤ C := le_trans
      (Finset.single_le_sum (f := c a) (fun k _ => nonneg a k) (Finset.mem_univ j))
      (Finset.single_le_sum (f := fun i => ∑ k, c i k) (fun i _ => rows i) (Finset.mem_univ a))
    exact (path a j z d top gap).trans (mul_le_mul_of_nonneg_right le hd)
  rw [abs_le]
  constructor <;> linarith [bound u,bound v,top u,top v]

theorem decompose (m : Model I) (fixed : Fixed b m) (z : I → ℝ) (i : I) :
    send m z i = (1-m.stop i) * act b.P z i := by
  simp only [send,act,fixed i,Finset.mul_sum,mul_assoc]

--@ 6.731 6.741 | P | Når alle eigne vurderingar ligg i eit gjeve intervall, avvik kvar vurdering frå middelverdien hjå dei andre med høgst eigenvekta gonger lengda av intervallet.
theorem one_step {m : Model I} (fixed : Fixed b m) {a z : I → ℝ} {l h : ℝ}
    (eq : Solves m a z) (lo : ∀ i, l ≤ a i) (hi : ∀ i, a i ≤ h) (i : I) :
    |z i - act b.P z i| ≤ m.stop i * (h-l) := by
  have range := between m eq lo hi
  have lower : l ≤ act b.P z i := by
    have k : (∑ j, b.P i j * l) ≤ act b.P z i :=
      Finset.sum_le_sum (fun j _ => mul_le_mul_of_nonneg_left (range j).1 (b.pos i j))
    rwa [← Finset.sum_mul,b.rows,one_mul] at k
  have upper : act b.P z i ≤ h := by
    have k : act b.P z i ≤ ∑ j, b.P i j * h :=
      Finset.sum_le_sum (fun j _ => mul_le_mul_of_nonneg_left (range j).2 (b.pos i j))
    rwa [← Finset.sum_mul,b.rows,one_mul] at k
  have form := eq i
  rw [decompose b m fixed] at form
  rw [show z i - act b.P z i = m.stop i * (a i-act b.P z i) by linarith,
      abs_mul,abs_of_nonneg (m.hs i)]
  apply mul_le_mul_of_nonneg_left _ (m.hs i)
  rw [abs_le]
  constructor <;> linarith [lo i,hi i]

--@ 6.741 | P | Same konstant verkar for alle eigenvekter og for alle avgrensa vurderingar. Ingen fast proporsjon mellom eigenvektene er nødvendig.
theorem finite_bound : ∃ C : ℝ, 0 ≤ C ∧ ∀ (m : Model I), Fixed b m →
    ∀ (a z : I → ℝ) (l h d : ℝ), (∀ i, l ≤ a i) → (∀ i, a i ≤ h) →
    (∀ i, m.stop i ≤ d) → Solves m a z → ∀ u v, |z u-z v| ≤ C * (d*(h-l)) := by
  obtain ⟨C,hC,H⟩ := oscillation b
  refine ⟨C,hC,?_⟩
  intro m fixed a z l h d lo hi small eq u v
  have pos := (sub_nonneg.mpr ((lo u).trans (hi u)))
  apply H z _ (mul_nonneg ((m.hs u).trans (small u)) pos) _ u v
  intro i
  exact (le_abs_self _).trans ((one_step b fixed eq lo hi i).trans
    (mul_le_mul_of_nonneg_right (small i) pos))

variable {N : Type} {L : Filter N} {m : N → Model I}

--@ 6.741 | P | Går kvar eigenvekt mot null, går skilnaden mellom vurderingane mot null. Sjølve vurderingane treng inga føresett grense.
theorem meet (fixed : ∀ n, Fixed b (m n))
    (small : ∀ i, Tendsto (fun n => (m n).stop i) L (𝓝 0))
    {a : I → ℝ} {z : N → I → ℝ} (eq : ∀ n, Solves (m n) a (z n)) (u v : I) :
    Tendsto (fun n => z n u - z n v) L (𝓝 0) := by
  classical
  obtain ⟨C,hC,h⟩ := finite_bound b
  obtain ⟨k,_,lo⟩ := Finset.exists_min_image Finset.univ a ⟨u,Finset.mem_univ _⟩
  obtain ⟨j,_,hi⟩ := Finset.exists_max_image Finset.univ a ⟨u,Finset.mem_univ _⟩
  let d (n : N) := ∑ i, (m n).stop i
  have upper (n : N) (i : I) : (m n).stop i ≤ d n :=
    Finset.single_le_sum (fun t _ => (m n).hs t) (Finset.mem_univ i)
  have dt : Tendsto d L (𝓝 0) := by
    simpa [d] using tendsto_finset_sum Finset.univ (fun i _ => small i)
  have ht : Tendsto (fun n => C * (d n * (a j-a k))) L (𝓝 0) := by
    simpa using (dt.mul_const (a j-a k)).const_mul C
  apply squeeze_zero_norm _ ht
  intro n
  rw [Real.norm_eq_abs]
  exact h _ (fixed n) a _ _ _ (d n) (fun i => lo i (Finset.mem_univ _))
    (fun i => hi i (Finset.mem_univ _)) (upper n) (eq n) u v

--@ 6.7402 6.741 | P | Går alle eigenvektene i ein krins med faste vegar mot null, nærmar fordelingane av endeleg vekt frå to startar seg kvarandre. Halve summen av dei absolutte skilnadene går mot null.
theorem shares [DecidableEq I] (fixed : ∀ n, Fixed b (m n))
    (small : ∀ i, Tendsto (fun n => (m n).stop i) L (𝓝 0)) (u v : I) :
    Tendsto (fun n => Care.delta (χ (m n) u) (χ (m n) v)) L (𝓝 0) := by
  have h (j : I) : Tendsto (fun n => |χ (m n) u j - χ (m n) v j|) L (𝓝 0) := by
    simpa using (meet b fixed small (fun n => hit (m n) j) u v).abs
  simpa [Care.delta] using (tendsto_finset_sum Finset.univ (fun j _ => h j)).div_const (2:ℝ)

--@ 6.7403 6.741 | P | Går alle eigenvektene i ein krins med faste vegar mot null, går skilnaden mellom utfalla for to alternativ mot null, sjølv om dei andre bidraga skiftar. Styrken og den flytta vekta er her faste.
theorem binary [DecidableEq I] (fixed : ∀ n, Fixed b (m n))
    (small : ∀ i, Tendsto (fun n => (m n).stop i) L (𝓝 0))
    (u v : I) (a c β w : ℝ) (g : I → ℝ) (other : N → ℝ) :
    Tendsto (fun n =>
      Outcome.realise a c (Care.logistic (other n + β*w*Care.value (χ (m n) u) g)) -
      Outcome.realise a c (Care.logistic (other n + β*w*Care.value (χ (m n) v) g)))
      L (𝓝 0) := by
  let x (n : N) := other n + β*w*Care.value (χ (m n) u) g
  let y (n : N) := other n + β*w*Care.value (χ (m n) v) g
  have diff : Tendsto (fun n => (x n-y n)) L (𝓝 0) := by
    simp only [x,y,add_sub_add_left_eq_sub,← mul_sub]
    simpa [Care.value] using (meet b fixed small (fun n => mixture (m n) g) u v).const_mul (β*w)
  have f : Continuous (fun t : ℝ => |a-c| * Real.tanh (|t|/4)) := by
    simp_rw [Care.tanh_form]
    fun_prop (disch := intros; positivity)
  have lim : Tendsto (fun n => |a-c| * Real.tanh (|x n-y n| /4)) L (𝓝 0) := by
    have k := (f.tendsto 0).comp diff
    simpa [Function.comp_def,Real.tanh_zero] using k
  apply squeeze_zero_norm _ lim
  intro n
  rw [Real.norm_eq_abs]
  exact Care.channel_bound a c le_rfl

--@ 6.741 | P | Går alle eigenvektene i ein krins med faste vegar mot null, går skilnaden mellom valsannsyna mot null for kvar form i ei endeleg mengd når ei fast vekt vert flytta frå ein i krinsen til ein annan. Styrken er fast.
theorem all_choices {X : Type} [Fintype X] [Nonempty X]
    (fixed : ∀ n, Agreement.Fixed b (m n))
    (small : ∀ i, Tendsto (fun n => (m n).stop i) L (𝓝 0))
    {a : X → I → ℝ} {z : N → X → I → ℝ}
    (eq : ∀ n x, Solves (m n) (a x) (z n x)) (u v : I) (β w : ℝ)
    (other μ : N → X → ℝ) (pos : ∀ n i, 0 < μ n i) (x : X) :
    Tendsto (fun n =>
      Choice.prob (μ n) (fun y => other n y + w * z n y u) β x -
      Choice.prob (μ n) (fun y => other n y + w * z n y v) β x) L (𝓝 0) := by
  apply Sensitivity.transfer (β := fun _ => β) (φ := fun n y => other n y + w * z n y u)
    (ψ := fun n y => other n y + w * z n y v) pos _ x
  intro y
  simp only [add_sub_add_left_eq_sub,← mul_sub]
  simpa only [mul_zero] using
    ((meet b fixed small (fun n => eq n y) u v).const_mul w).const_mul β

end Agreement
end Formlaere
