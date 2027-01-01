import Formlaere.Maximum

/-! Det som står att etter n steg, og kvar vekta til sist endar.
Me reknar grenseverdien av dei endelege vandringane.
Ingen matriseinvers eller konvergens vert føresett. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace CareNet
open Filter Topology
variable {I : Type} [Fintype I] (m : Model I)

def stopped (pay : I → ℝ) : ℕ → I → ℝ
  | 0 => fun _ => 0
  | n+1 => fun i => m.stop i * pay i + send m (stopped pay n) i

def finish (pay : I → ℝ) (i : I) := ⨆ n, stopped m pay n i

theorem grows {a : I → ℝ} (pos : ∀ i, 0 ≤ a i) (i : I) :
    Monotone (fun n => stopped m a n i) := by
  apply monotone_nat_of_le_succ
  intro n
  induction n generalizing i with
  | zero =>
    simp only [stopped,send,mul_zero,Finset.sum_const_zero,add_zero]
    exact mul_nonneg (m.hs i) (pos i)
  | succ n ih =>
    change m.stop i*a i + send m (stopped m a n) i ≤
      m.stop i*a i + send m (stopped m a (n+1)) i
    exact add_le_add_left (monotone m ih i) _

theorem bounded {a : I → ℝ} (small : ∀ i, a i ≤ 1) (n : ℕ) (i : I) :
    stopped m a n i ≤ 1 := by
  induction n generalizing i with
  | zero => exact zero_le_one
  | succ n ih =>
    have h := monotone m ih i
    rw [constant] at h
    change m.stop i*a i + send m (stopped m a n) i ≤ 1
    linarith [mul_le_mul_of_nonneg_left (small i) (m.hs i)]

theorem converges {a : I → ℝ} (pos : ∀ i, 0 ≤ a i) (small : ∀ i, a i ≤ 1) (i : I) :
    Tendsto (fun n => stopped m a n i) atTop (𝓝 (finish m a i)) := by
  apply tendsto_atTop_ciSup (grows m pos i)
  exact ⟨1,by rintro _ ⟨n,rfl⟩; exact bounded m small n i⟩

--@ 6.73111 | P | Grensa av dei endelege vandringane løyser omsorgslikninga for kvar sluttverdi mellom null og éin.
theorem limit_solves {a : I → ℝ} (pos : ∀ i, 0 ≤ a i) (small : ∀ i, a i ≤ 1) :
    Solves m a (finish m a) := by
  intro i
  have t : Tendsto (fun n => send m (stopped m a n) i) atTop (𝓝 (send m (finish m a) i)) :=
    tendsto_finset_sum Finset.univ fun j _ =>
      (converges m pos small j).const_mul (m.give i j)
  have ss : Tendsto (fun n => stopped m a (n+1) i) atTop (𝓝 (finish m a i)) :=
    (converges m pos small i).comp (tendsto_add_atTop_nat 1)
  exact tendsto_nhds_unique ss (t.const_add (m.stop i*a i))

--@ 6.73 6.73111 | P | Veg til ei positiv eigenvekt frå kvar agent er nok i ein endeleg krins. Sannsynet for at vandringa er slutt etter høgst n omgangar går mot éin.
theorem absorption (i : I) :
    Tendsto (fun n => stopped m (fun _ => 1) n i) atTop (𝓝 1) := by
  have positive : ∀ _ : I, (0:ℝ) ≤ 1 := fun _ => zero_le_one
  have small : ∀ _ : I, (1:ℝ) ≤ 1 := fun _ => le_rfl
  have eq := unique m (limit_solves m positive small) (constant_solves m 1)
  have h := converges m positive small i
  rw [eq] at h
  exact h

variable [DecidableEq I]

def indicator (j i : I) : ℝ := if i = j then 1 else 0
def χ (i j : I) := finish m (indicator j) i

theorem hit (j : I) : Solves m (indicator j) (fun i => χ m i j) :=
  limit_solves m (fun i => by unfold indicator; split <;> norm_num)
    (fun i => by unfold indicator; split <;> norm_num)

--@ 6.73111 6.7402 | P | Kvart ledd i χ er eit sannsyn mellom null og éin for at vekta endar hjå ein bestemt agent.
theorem range (i j : I) : 0 ≤ χ m i j ∧ χ m i j ≤ 1 :=
  between m (hit m j) (fun _ => by unfold indicator; split <;> norm_num)
    (fun _ => by unfold indicator; split <;> norm_num) i

--@ 6.73111 6.7401 | P | Med endelege reelle eigenvurderingar gjev vekting etter χ ei løysing. Også vurderingar med forteikn er med.
theorem mixture (a : I → ℝ) :
    Solves m a (fun i => ∑ j, χ m i j * a j) := by
  intro i
  change (∑ j, χ m i j * a j) = _
  calc
    _ = ∑ j, (m.stop i * indicator j i * a j +
          ∑ k, m.give i k * (χ m k j * a j)) := by
      apply Finset.sum_congr rfl
      intro j _
      have e : χ m i j = m.stop i * indicator j i + ∑ k, m.give i k * χ m k j := hit m j i
      rw [e,add_mul,Finset.sum_mul]
      simp only [mul_assoc]
    _ = _ := by
      rw [Finset.sum_add_distrib]
      have one : ∑ j, m.stop i * indicator j i * a j = m.stop i * a i := by
        simp [indicator]
      rw [one,Finset.sum_comm]
      simp only [send,Finset.mul_sum]

--@ 6.73111 6.7402 | P | Fordelingane over endepunkt er normaliserte, også når ein agent sjølv held null att i fyrste omgang.
theorem rows (i : I) : ∑ j, χ m i j = 1 := by
  have eq := unique m (mixture m (fun _ => 1)) (constant_solves m 1)
  simpa only [mul_one] using congrFun eq i

--@ 6.73111 6.7401 6.742 | P | Eksistens, eintydigheit og den oppgjevne formelen i eitt. Ingen rest av vandringa må leggjast til.
theorem representation (a z : I → ℝ) :
    Solves m a z ↔ ∀ i, z i = ∑ j, χ m i j * a j := by
  constructor
  · intro h i
    exact congrFun (unique m h (mixture m a)) i
  · intro h
    rw [show z = fun i => ∑ j, χ m i j * a j from funext h]
    exact mixture m a

end CareNet
end Formlaere
