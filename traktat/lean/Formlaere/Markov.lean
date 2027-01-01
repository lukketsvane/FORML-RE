import Formlaere.Dynamics
import Formlaere.Knowledge

/-! Eit heilt forløp i eit fast endeleg rom. Det er nok med eitt
punkt som alle kan nå og som kan verte ståande. Argumentet er gitt
for kvart seinare mål, så det kan brukast på ein indikator òg. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Markov
open Access Filter Topology
variable {X : Type} [Fintype X]

structure Kernel (X : Type) [Fintype X] where
  q : X → X → ℝ
  pos : ∀ i j, 0 ≤ q i j
  rows : ∀ i, ∑ j, q i j = 1

variable (m : Kernel X)

def iter : ℕ → (X → ℝ) → X → ℝ
  | 0,f => f
  | n+1,f => fun i => ∑ j, m.q i j * iter n f j

def mean (p f : X → ℝ) := ∑ i, p i * f i

def Invariant (p : X → ℝ) := ∀ j, ∑ i, p i * m.q i j = p j

theorem expectation {p : X → ℝ} (inv : Invariant m p)
    (n : ℕ) (f : X → ℝ) : mean p (iter m n f) = mean p f := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [← ih]
    simp only [mean,iter,Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    simp_rw [← mul_assoc,← Finset.sum_mul,inv i]

theorem append (n k : ℕ) (f : X → ℝ) :
    iter m (n+k) f = iter m n (iter m k f) := by
  induction n with
  | zero => rw [zero_add]; rfl
  | succ n ih =>
    rw [Nat.succ_add,iter,iter,ih]

theorem increasing {f g : X → ℝ} (h : ∀ i, f i ≤ g i) (n : ℕ) (i : X) :
    iter m n f i ≤ iter m n g i := by
  induction n generalizing i with
  | zero => exact h i
  | succ n ih =>
    exact Finset.sum_le_sum (fun j _ => mul_le_mul_of_nonneg_left (ih j) (m.pos i j))

theorem affine (f : X → ℝ) (a b : ℝ) (n : ℕ) (i : X) :
    iter m n (fun j => a + b*f j) i = a + b * iter m n f i := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    simp only [iter,ih,mul_add,Finset.sum_add_distrib,← Finset.sum_mul,m.rows,one_mul]
    rw [Finset.mul_sum]
    apply congrArg (a + ·)
    apply Finset.sum_congr rfl
    intro j _
    ring

theorem constant (a : ℝ) (n : ℕ) (i : X) :
    iter m n (fun _ => a) i = a := by
  simpa only [zero_mul,add_zero] using affine m (fun _ => 0) a 0 n i

theorem window {l u : ℝ} {f : X → ℝ} (h : ∀ i, l ≤ f i ∧ f i ≤ u)
    (n : ℕ) (i : X) : l ≤ iter m n f i ∧ iter m n f i ≤ u := by
  have a := increasing m (f := fun _ => l) (g := f) (fun j => (h j).1) n i
  have b := increasing m (f := f) (g := fun _ => u) (fun j => (h j).2) n i
  rw [constant] at a b
  exact ⟨a,b⟩

variable [DecidableEq X]

def mark (o i : X) : ℝ := if i = o then 1 else 0

def Hub (o : X) := 0 < m.q o o ∧
  ∀ i, Path (fun x y => 0 < m.q y x) o i

omit [DecidableEq X] in
theorem lower_step {f : X → ℝ} (nonneg : ∀ j, 0 ≤ f j) (n : ℕ) (i j : X) :
    m.q i j * iter m n f j ≤ iter m (n+1) f i := by
  have h (k : X) : 0 ≤ iter m n f k := by
    have e := increasing m (f := fun _ => 0) nonneg n k
    rwa [constant] at e
  exact Finset.single_le_sum (fun k _ => mul_nonneg (m.pos i k) (h k)) (Finset.mem_univ _)

theorem eventually_positive {o : X} (hub : Hub m o) (i : X) :
    ∃ n : ℕ, ∀ k ≥ n, 0 < iter m k (mark o) i := by
  have pos (j : X) : 0 ≤ mark o j := by unfold mark; split <;> norm_num
  have self (n : ℕ) : 0 < iter m n (mark o) o := by
    induction n with
    | zero => simp [iter,mark]
    | succ n ih => exact lt_of_lt_of_le (mul_pos hub.1 ih) (lower_step m pos n o o)
  have path := hub.2 i
  induction path with
  | here => exact ⟨0,fun k _ => self k⟩
  | @next a b _ step ih =>
    obtain ⟨n,h⟩ := ih
    refine ⟨n+1,?_⟩
    rintro (_|k) le
    · omega
    · exact lt_of_lt_of_le (mul_pos step (h k (Nat.le_of_succ_le_succ le)))
        (lower_step m pos k b a)

--@ 6.623 | P | I eit endeleg nett som kan nå eitt punkt med positiv sløyfe, finst ei sams steglengd der alle har positiv sjanse for å vere i dette punktet.
theorem minorise {o : X} (hub : Hub m o) :
    ∃ n : ℕ, ∃ d : ℝ, 0 < d ∧ d ≤ 1 ∧ ∀ i, d ≤ iter m n (mark o) i := by
  choose time h using eventually_positive m hub
  let n := Finset.univ.sup time
  obtain ⟨i,_,mi⟩ := Finset.exists_min_image (Finset.univ : Finset X)
    (iter m n (mark o)) ⟨o,Finset.mem_univ _⟩
  have hi : time i ≤ n := Finset.le_sup (f := time) (Finset.mem_univ i)
  have range (j : X) : 0 ≤ mark o j ∧ mark o j ≤ 1 := by unfold mark; split <;> norm_num
  exact ⟨n,_,h i n hi,(window m range n i).2,fun j => mi j (Finset.mem_univ _)⟩

--@ 6.623 | P | Når alle kan nå det same punktet med sannsyn minst d, vert eit intervall som rommar alle venta verdiar, smalare med faktoren 1−d eller meir.
theorem shrink {o : X} {d l u : ℝ} {n : ℕ} {f : X → ℝ}
    (minor : ∀ i, d ≤ iter m n (mark o) i) (h : ∀ i, l ≤ f i ∧ f i ≤ u) (i : X) :
    l+(f o-l)*d ≤ iter m n f i ∧ iter m n f i ≤ u+(f o-u)*d := by
  have lo (j : X) : l + (f o-l)*mark o j ≤ f j := by
    by_cases eq : j = o
    · rw [eq]; simp [mark]
    · simpa [mark,eq] using (h j).1
  have hi (j : X) : f j ≤ u + (f o-u)*mark o j := by
    by_cases eq : j = o
    · rw [eq]; simp [mark]
    · simpa [mark,eq] using (h j).2
  have a := increasing m lo n i
  have b := increasing m hi n i
  rw [affine] at a b
  exact ⟨le_trans (add_le_add_left (mul_le_mul_of_nonneg_left (minor i) (sub_nonneg.mpr (h o).1)) _) a,
    le_trans b (add_le_add_left (mul_le_mul_of_nonpos_left (minor i) (sub_nonpos.mpr (h o).2)) _)⟩

end Markov
end Formlaere
