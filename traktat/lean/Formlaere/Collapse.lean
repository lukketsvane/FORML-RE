import Formlaere.Groups
import Formlaere.Compact

/-! Frå faste ratar til ei likning på gruppene. Ei indre gruppe kan
mangle eigne endelege omsyn dersom ho kan nå slike i andre grupper. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Groups
open Access Filter Topology
variable {I H : Type} [Fintype I] [Fintype H] [DecidableEq H] (b : Fast I H)

def out (U : I → I → ℝ) (h k : H) :=
  average b h (fun i => ∑ j, if b.group j = k then U i j else 0)

def denom (s : I → ℝ) (U : I → I → ℝ) (h : H) := average b h (rate s U)

def localValue (s a : I → ℝ) (h : H) :=
  average b h (fun i => s i * a i) / average b h s

structure Rates (b : Fast I H) where
  s : I → ℝ
  U : I → I → ℝ
  spos : ∀ i, 0 ≤ s i
  upos : ∀ i j, 0 ≤ U i j
  positive : ∀ h, 0 < denom b s U h
  access : ∀ h, ∃ k, Path (fun g j => 0 < out b U g j) h k ∧ 0 < average b k s

variable (r : Rates b)

theorem split_weight (U : I → I → ℝ) (h : H) (f : H → ℝ) :
    average b h (act U (fun i => f (b.group i))) =
      ∑ k, out b U h k * f k := by
  simp only [out,average,act,Finset.sum_mul]
  conv_rhs => rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro i _
  simp only [Finset.mul_sum,Finset.sum_mul,mul_assoc]
  conv_rhs => rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro j _
  simp

theorem denom_formula (s : I → ℝ) (U : I → I → ℝ) (h : H) :
    denom b s U h = average b h s + ∑ k, out b U h k := by
  have eq := split_weight b U h (fun _ => 1)
  simp only [act,mul_one] at eq
  rw [← eq]
  simp only [denom,average,rate,act,mul_one,mul_add,Finset.sum_add_distrib]

def collapsed (r : Rates b) : CareNet.Model H where
  stop h := average b h r.s / denom b r.s r.U h
  give h k := out b r.U h k / denom b r.s r.U h
  hs h := div_nonneg
    (Finset.sum_nonneg fun i _ => mul_nonneg (b.pi_pos h i) (r.spos i)) (r.positive h).le
  hg h k := div_nonneg
    (Finset.sum_nonneg fun i _ => mul_nonneg (b.pi_pos h i) (Finset.sum_nonneg
      fun j _ => by split; exact r.upos i j; exact le_rfl)) (r.positive h).le
  mass h := by
    simp only [div_eq_mul_inv,← Finset.sum_mul,← add_mul]
    rw [← denom_formula,mul_inv_cancel₀ (r.positive h).ne']
  reach h := by
    obtain ⟨k,p,hk⟩ := r.access h
    exact ⟨k, more_steps (fun i _ edge => div_pos edge (r.positive i)) p,
      div_pos hk (r.positive k)⟩

omit [Fintype H] [DecidableEq H] in
theorem factor (f : H → ℝ) (v : I → ℝ) (h : H) :
    average b h (fun i => v i * f (b.group i)) = average b h v * f h := by
  rw [average,average,Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  by_cases p : b.π h i = 0
  · simp [p]
  rw [b.support h i p,mul_assoc]

omit [Fintype H] in
theorem local_weight (a : I → ℝ) (h : H) :
    average b h r.s * localValue b r.s a h = average b h (fun i => r.s i * a i) := by
  by_cases e : average b h r.s = 0
  · rw [e,zero_mul,average]
    symm
    apply Finset.sum_eq_zero
    intro i hi
    have le : b.π h i * r.s i ≤ average b h r.s :=
      Finset.single_le_sum (f := fun j => b.π h j * r.s j)
        (fun j _ => mul_nonneg (b.pi_pos h j) (r.spos j)) hi
    have k := le_antisymm (le.trans e.le) (mul_nonneg (b.pi_pos h i) (r.spos i))
    rw [← mul_assoc,k,zero_mul]
  rw [localValue,mul_div_cancel₀ _ e]

--@ 6.741 6.742 | P | Kvar delgrense er konstant i kvar gruppe. Verdiane løyser den same omsorgslikninga på det mindre nettet, med interne stasjonære vekter og dei oppgjevne ratane.
theorem projected {N : Type} {L : Filter N} [L.NeBot] {a z : I → ℝ} {F : N → I → ℝ}
    {t : N → ℝ} (pos : ∀ n, 0 < t n) (zero : Tendsto t L (𝓝 0))
    (conv : Tendsto F L (𝓝 z)) (eq : ∀ n, Step b r.s r.U a (t n) (F n)) :
    ∃ f : H → ℝ, z = (fun i => f (b.group i)) ∧
      CareNet.Solves (collapsed b r) (localValue b r.s a) f := by
  have ham := limit_internal b zero conv eq
  let f := fun h => z (b.rep h)
  have zeq : z = (fun i => f (b.group i)) := by
    funext i
    exact consensus b ham i (b.rep (b.group i)) (b.repr _).symm
  refine ⟨f,zeq,?_⟩
  intro h
  have k := limit_average b pos conv eq h
  have hact : act b.P z = z := funext (fun i => (ham i).symm)
  rw [hact,zeq, factor, split_weight] at k
  change denom b r.s r.U h * f h = _ at k
  change f h = (average b h r.s / denom b r.s r.U h) * localValue b r.s a h +
      ∑ j, out b r.U h j / denom b r.s r.U h * f j
  have nz := (r.positive h).ne'
  apply mul_left_cancel₀ nz
  rw [k,mul_add,← mul_assoc,mul_div_cancel₀ _ nz,local_weight,Finset.mul_sum]
  simp_rw [← mul_assoc,mul_div_cancel₀ _ nz]

--@ 6.741 6.742 | P | Heile den avgrensa familien går mot den eintydige gruppeløysinga. Verken ei eksisterande grense eller semje innanfor gruppene er føresett.
theorem convergence {N : Type} {L : Filter N} {a : I → ℝ} {t : N → ℝ} {F : N → I → ℝ}
    (pos : ∀ n, 0 < t n) (zero : Tendsto t L (𝓝 0))
    (eq : ∀ n, Step b r.s r.U a (t n) (F n)) {l u : ℝ} (bound : ∀ n i, l ≤ F n i ∧ F n i ≤ u) :
    ∃ f : H → ℝ, CareNet.Solves (collapsed b r) (localValue b r.s a) f ∧
      Tendsto F L (𝓝 (fun i => f (b.group i))) := by
  have solution := CareNet.mixture (collapsed b r) (localValue b r.s a)
  refine ⟨_,solution,?_⟩
  apply Limits.determined bound
  intro K inst le z conv
  obtain ⟨f,h,e⟩ := projected b r pos (zero.mono_left le) conv eq
  rw [h,CareNet.unique _ e solution]

end Groups
end Formlaere
