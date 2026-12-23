import Formlaere.Transfer
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv

/-! Eit fritt vektledd. Alle andre vekter og vurderingar er samla i
ei fast positiv grunnvekt. f er estimatet som får vekt, g er det som
vert målt. g kan sjølv vere ein fast risiko gjeven valet. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Response
open Choice Real
variable {X : Type} [Fintype X]

def mean (p g : X → ℝ) := ∑ x, p x * g x
def cov (p g f : X → ℝ) :=
  mean p (fun x => g x * f x) - mean p g * mean p f
def variance (p g : X → ℝ) := cov p g g
def risk (e : X → ℝ) (ε : ℝ) (x : X) : ℝ := if ε < e x then 1 else 0

def expectation (μ f g : X → ℝ) (t : ℝ) := mean (prob μ f t) g

variable {μ : X → ℝ}

omit [Fintype X] in
theorem raw_deriv (μ f : X → ℝ) (t : ℝ) (x : X) :
    HasDerivAt (fun z => raw μ f z x) (-raw μ f t x * f x) t := by
  have h := ((((hasDerivAt_id' t).neg).mul_const (f x)).exp).const_mul (μ x)
  convert h using 1
  unfold raw
  ring

theorem norm_deriv (μ f : X → ℝ) (t : ℝ) :
    HasDerivAt (Z μ f) (-∑ x, raw μ f t x * f x) t := by
  have h := HasDerivAt.sum (u := Finset.univ)
    (A := fun x z => raw μ f z x) (A' := fun x => -raw μ f t x * f x)
    (fun x _ => raw_deriv μ f t x)
  simpa only [Z,neg_mul,Finset.sum_neg_distrib] using h

variable [Nonempty X]

theorem norm_relation (hm : ∀ x, 0 < μ x) (f : X → ℝ) (t : ℝ) :
    mean (prob μ f t) f * Z μ f t = ∑ x, raw μ f t x * f x := by
  rw [mean, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  rw [prob,mul_right_comm,div_mul_cancel₀ _ (Z_pos hm f t).ne']

--@ 6.6101 6.643 | P | Den deriverte av eitt valsannsyn ved endring av berre éi fri vekt er sannsynet gonger skilnaden mellom middelestimatet og estimatet ved valet.
theorem probability (hm : ∀ x, 0 < μ x) (f : X → ℝ) (t : ℝ) (x : X) :
    HasDerivAt (fun z => prob μ f z x)
      (-prob μ f t x * (f x - mean (prob μ f t) f)) t := by
  have zz := (Z_pos hm f t).ne'
  have h := (raw_deriv μ f t x).div (norm_deriv μ f t) zz
  rw [← norm_relation hm f t] at h
  convert h using 1
  rw [prob]
  field_simp
  ring

--@ 6.643 6.644 6.645 6.71 | P | Den deriverte av kvart fast utfallsmål i middel er den negative kovariansen med estimatet.
theorem response (hm : ∀ x, 0 < μ x) (f g : X → ℝ) (t : ℝ) :
    HasDerivAt (expectation μ f g) (-cov (prob μ f t) g f) t := by
  have h := HasDerivAt.sum (u := Finset.univ)
    (A := fun x z => prob μ f z x * g x)
    (A' := fun x => -prob μ f t x * (f x - mean (prob μ f t) f) * g x)
    (fun x _ => (probability hm f t x).mul_const (g x))
  convert h using 1
  rw [cov, neg_sub]
  unfold mean
  rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro i _
  ring

theorem failure (hm : ∀ x, 0 < μ x) (f e : X → ℝ) (ε t : ℝ) :
    HasDerivAt (expectation μ f (risk e ε)) (-cov (prob μ f t) (risk e ε) f) t :=
  response hm f _ t

omit [Nonempty X] in
theorem cov_expand (p f g : X → ℝ) (one : ∑ x, p x = 1) :
    (∑ i, ∑ j, p i * p j * ((f i - f j) * (g i - g j))) = 2 * cov p g f := by
  have row (i : X) :
      ∑ j, p i * p j * ((f i - f j) * (g i - g j)) =
        p i * f i * g i - p i * g i * mean p f - p i * f i * mean p g +
          p i * mean p (fun j => g j * f j) := by
    calc
      _ = ∑ j, (p i*f i*g i*p j - p i*g i*(p j*f j) - p i*f i*(p j*g j) +
              p i*(p j*(g j*f j))) := by
          apply Finset.sum_congr rfl
          intro j _
          ring
      _ = _ := by
          simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
            one, mul_one, mean]
  simp_rw [row]
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_sub_distrib,
      ← Finset.sum_mul, ← Finset.sum_mul, ← Finset.sum_mul, one, one_mul]
  have swap : (∑ x, p x * f x * g x) = mean p (fun x => g x * f x) := by
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [swap]
  unfold cov mean
  ring

omit [Nonempty X] in
--@ 6.645 6.712 | P | Når dei to måla ordnar kvart par i sams retning, er kovariansen ikkje-negativ. Likskapar er tillatne.
theorem ordered_cov {p : X → ℝ} (pos : ∀ x, 0 ≤ p x) (one : ∑ x, p x = 1)
    (f g : X → ℝ) (order : ∀ i j, 0 ≤ (f i-f j)*(g i-g j)) : 0 ≤ cov p g f := by
  have h : 0 ≤ ∑ i, ∑ j, p i * p j * ((f i - f j) * (g i - g j)) :=
    Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ =>
      mul_nonneg (mul_nonneg (pos i) (pos j)) (order i j)
  rw [cov_expand p f g one] at h
  linarith

--@ 6.643 | P | Varians er ikkje-negativ for den normerte valfordelinga.
theorem var_nonneg (hm : ∀ x, 0 < μ x) (f : X → ℝ) (t : ℝ) :
    0 ≤ variance (prob μ f t) f :=
  ordered_cov (fun i => (prob_pos hm f t i).le) (sum_prob hm f t)
    f f (fun _ _ => mul_self_nonneg _)

--@ 6.643 | P | Aukar me ei fri vekt, er den deriverte av det tilhøyrande middelestimatet minus variansen og aldri positiv.
theorem own (hm : ∀ x, 0 < μ x) (f : X → ℝ) (t : ℝ) :
    HasDerivAt (expectation μ f f) (-variance (prob μ f t) f) t ∧
      -variance (prob μ f t) f ≤ 0 :=
  ⟨response hm f f t,neg_nonpos.mpr (var_nonneg hm f t)⟩

end Response
end Formlaere
