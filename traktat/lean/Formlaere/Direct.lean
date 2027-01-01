import Formlaere.Choice

/-! Eit steg frå kvar som rår over valet, til kvart vurdert mål.
Her kan bileta av det same målet vere ulike for ulike gjevarar.
Me reknar alle summane over endelege, elles vilkårlege mengder. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Direct
open Finset

structure Setting (I K : Type) [Fintype I] [Fintype K] where
  w : I → ℝ
  own : I → K → ℝ
  pos : ∀ i, 0 ≤ w i
  norm : ∑ i, w i = 1
  share : ∀ i k, 0 ≤ own i k
  rule : ∀ i, (∑ k, own i k) = 1

structure Plan (I K : Type) [Fintype I] [Fintype K] where
  γ : I → ℝ
  c : I → I → K → ℝ
  pos : ∀ a b k, 0 ≤ c a b k
  diag : ∀ a k, c a a k = 0
  limit : ∀ a, γ a ≤ 1
  norm : ∀ a, (∑ b, ∑ k, c a b k) = γ a

variable {I K : Type} [Fintype I] [Fintype K]
variable (s : Setting I K) (p : Plan I K)

theorem gamma (a : I) : 0 ≤ p.γ a := by
  rw [← p.norm]
  exact sum_nonneg fun b _ => sum_nonneg fun k _ => p.pos _ _ _

def part (a : I) := s.w a * (1 - p.γ a)
def given (a b : I) (k : K) := s.w a * p.c a b k
def weight (b : I) (k : K) := part s p b * s.own b k + ∑ a, given s p a b k
def passed := ∑ a, s.w a * p.γ a

variable [DecidableEq I]

def share (a b : I) (k : K) :=
  (if a = b then (1 - p.γ a) * s.own a k else 0) + p.c a b k

def judge (u : I → I → K → ℝ) (a : I) :=
  (1-p.γ a) * ∑ k, s.own a k * u a a k + ∑ b, ∑ k, p.c a b k * u a b k

--@ 6.7 6.7021 | P | Kvar agent fordeler éi eining på eigne og andre sine mål. Dei einskilde omsorgsvektene kan vere ulike også innanfor same mottakar.
theorem row (a : I) :
    (∀ b k, 0 ≤ share s p a b k) ∧ (∑ b, ∑ k, share s p a b k) = 1 := by
  constructor
  · intro b k
    unfold share
    refine add_nonneg ?_ (p.pos _ _ _)
    split
    · exact mul_nonneg (sub_nonneg.mpr (p.limit _)) (s.share _ _)
    · exact le_rfl
  · simp only [share,sum_add_distrib,← ite_sum_zero,← mul_sum,s.rule,p.norm]
    simp

--@ 6.701 | P | Likninga for vurderinga til ein agent kan skrivast som ein sum over alle mottakarar og alle omsyna deira. Biletet av eit avvik kan avhenge av kven som vurderer det.
theorem scoring (u : I → I → K → ℝ) (a : I) :
    judge s p u a = ∑ b, ∑ k, share s p a b k * u a b k := by
  simp only [judge,share,add_mul,ite_mul,zero_mul,sum_add_distrib]
  congr 1
  rw [sum_comm]
  simp [mul_sum,mul_assoc]

--@ 6.7021 6.703 | P | Den samla vekta på eitt mål er summen av dei delane kvar agent legg på målet, vekta med innverknaden til agenten. Det eigne bidraget kjem berre frå mottakaren.
theorem column (b : I) (k : K) :
    weight s p b k = ∑ a, s.w a * share s p a b k := by
  simp [weight,share,part,given,mul_add,mul_ite,sum_add_distrib,mul_assoc]

omit [DecidableEq I] in
theorem part_nonneg (a : I) : 0 ≤ part s p a :=
  mul_nonneg (s.pos _) (sub_nonneg.mpr (p.limit _))

omit [DecidableEq I] in
theorem given_nonneg (a b : I) (k : K) : 0 ≤ given s p a b k :=
  mul_nonneg (s.pos _) (p.pos _ _ _)

omit [DecidableEq I] in
theorem spends (a : I) : (∑ b, ∑ k, given s p a b k) = s.w a * p.γ a := by
  simp only [given,← mul_sum,p.norm]

omit [DecidableEq I] in
--@ 6.702 6.7021 | P | Den vekta som vert halden att hjå kvar agent, pluss all vekta han sender til andre, er nett den innverknaden han rådde over.
theorem account (a : I) : part s p a + (∑ b, ∑ k, given s p a b k) = s.w a := by
  rw [spends,part]
  ring

omit [DecidableEq I] in
theorem retained : ∑ a, part s p a = 1 - passed s p := by
  simp only [part,mul_sub,mul_one,sum_sub_distrib,s.norm,passed]

omit [DecidableEq I] in
--@ 6.702 6.7021 | P | Den samla vekta på alle mål er éin. Dette krev inga semje om kor stort eit einaste avvik er.
theorem conserved :
    (∀ b k, 0 ≤ weight s p b k) ∧ (∑ b, ∑ k, weight s p b k) = 1 := by
  classical
  constructor
  · exact fun b k => add_nonneg (mul_nonneg (part_nonneg _ _ _) (s.share _ _))
      (sum_nonneg fun _ _ => given_nonneg _ _ _ _ _)
  · simp only [column]
    calc
      _ = ∑ a, ∑ b, ∑ k, s.w a * share s p a b k := by
        conv_lhs => enter [2,b]; rw [sum_comm]
        rw [sum_comm]
      _ = 1 := by simp only [← mul_sum,(row s p _).2,mul_one,s.norm]

omit [DecidableEq I] in
--@ 6.7021 6.7042 6.70421 | P | Når bileta av kvart mål er sams, går bidraga frå gjevarane opp i éin koeffisient per mål. Denne føresetnaden trengst fyrst når sjølve vurderinga skal reknast ut frå dei samla vektene.
theorem common (u : I → K → ℝ) :
    (∑ a, s.w a * judge s p (fun _ => u) a) = ∑ b, ∑ k, weight s p b k * u b k := by
  classical
  simp only [scoring,column,sum_mul,mul_sum,← mul_assoc]
  rw [sum_comm]
  exact Finset.sum_congr rfl fun b _ => sum_comm

omit [DecidableEq I] in
--@ 6.7 6.7021 6.703 | P | Utan eigen innverknad får eit mål positiv vekt nett når minst éin annan med positiv innverknad legg positiv vekt på akkurat dette målet.
theorem voice {b : I} (z : s.w b = 0) (k : K) :
    0 < weight s p b k ↔ ∃ a : I, a ≠ b ∧ 0 < s.w a ∧ 0 < p.c a b k := by
  classical
  rw [weight,part,z,zero_mul,zero_mul,zero_add]
  constructor
  · intro l
    by_contra! h
    have q : ∑ a, given s p a b k ≤ 0 := by
      apply sum_nonpos
      intro a _
      by_cases e : a = b
      · simp [given,e,z]
      rcases (s.pos a).eq_or_lt with u|u
      · rw [given,← u,zero_mul]
      · exact mul_nonpos_of_nonneg_of_nonpos u.le (h a e u)
    exact not_le_of_gt l q
  · rintro ⟨a,_,wa,ca⟩
    exact (mul_pos wa ca).trans_le (single_le_sum (f := fun i => given s p i b k)
      (fun i _ => given_nonneg _ _ _ _ _) (mem_univ a))

omit [DecidableEq I] in
--@ 6.7042 6.70421 | P | Med sams bilete og same samla vekt på kvart mål gjev to omsorgsfordelingar same valsannsyn i kvar meny med dei same grunnvektene og den same styrken.
theorem same_choices {X : Type} [Fintype X] (q : Plan I K)
    (h : weight s p = weight s q) (μ : X → ℝ) (u : X → I → K → ℝ) (β : ℝ) :
    Choice.prob μ (fun x => ∑ a, s.w a * judge s p (fun _ => u x) a) β =
      Choice.prob μ (fun x => ∑ a, s.w a * judge s q (fun _ => u x) a) β := by
  have eq (x : X) := common s p (u x)
  have f : (fun x => ∑ a, s.w a * judge s p (fun _ => u x) a) =
      fun x => ∑ a, s.w a * judge s q (fun _ => u x) a := by
    funext x
    rw [eq,common s q,h]
  rw [f]

omit [DecidableEq I] in
--@ 6.60121 | P | Utan omsorgsvekter summerer bidraga til eit omsyn seg til summen av produkta av innverknad og eiga vekt på omsynet. Til saman får omsyna éi eining.
theorem basic (h : ∀ i, p.γ i = 0) :
    (∀ k, (∑ i, weight s p i k) = ∑ i, s.w i * s.own i k) ∧
    (∑ k, ∑ i, s.w i * s.own i k) = 1 := by
  have z (a b : I) (k : K) : given s p a b k = 0 := by
    refine le_antisymm ?_ (given_nonneg _ _ _ _ _)
    have l := single_le_sum (f := given s p a b)
      (fun j _ => given_nonneg _ _ _ _ _) (mem_univ k)
    have u := single_le_sum (f := fun i => ∑ j, given s p a i j)
      (fun i _ => sum_nonneg fun j _ => given_nonneg _ _ _ _ _) (mem_univ b)
    rw [spends,h,mul_zero] at u
    exact l.trans u
  constructor
  · intro k
    simp [weight,part,h,z]
  · rw [sum_comm]
    simp only [← mul_sum,s.rule,mul_one,s.norm]

end Direct
end Formlaere
