import Formlaere.Choice
import Formlaere.Knowledge

/-! Eit endeleg nett av overføringar. Frå kvar agent må det vere
mogleg å nå eit positivt eige omsyn. Me tek ikkje eksistens eller
eintydigheit av ei vurdering med som føresetnad. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace CareNet
open Access

variable {I : Type} [Fintype I]

structure Model (I : Type) [Fintype I] where
  stop : I → ℝ
  give : I → I → ℝ
  hs : ∀ i, 0 ≤ stop i
  hg : ∀ i j, 0 ≤ give i j
  mass : ∀ i, stop i + ∑ j, give i j = 1
  reach : ∀ i, ∃ k, Path (fun i j => 0 < give i j) i k ∧ 0 < stop k

variable (m : Model I)

def send (z : I → ℝ) (i : I) := ∑ j, m.give i j * z j

def Solves (own z : I → ℝ) := ∀ i, z i = m.stop i * own i + send m z i

theorem row (i : I) : ∑ j, m.give i j = 1 - m.stop i := by
  linarith [m.mass i]

theorem constant (a : ℝ) (i : I) : send m (fun _ => a) i = (1-m.stop i)*a := by
  rw [send,← Finset.sum_mul,row]

theorem monotone {z z' : I → ℝ} (h : ∀ i, z i ≤ z' i) (i : I) :
    send m z i ≤ send m z' i :=
  Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_left (h j) (m.hg i j)

theorem subtract (z z' : I → ℝ) (i : I) :
    send m (fun j => z j - z' j) i = send m z i - send m z' i := by
  simp only [send,mul_sub,Finset.sum_sub_distrib]

--@ 6.73111 6.741 6.742 | P | I eit endeleg nett der alle når eit eige omsyn, kan ein funksjon som ingen stad er større enn det han får att gjennom overføring, ikkje ha positivt maksimum.
theorem maximum {z : I → ℝ} (upper : ∀ i, z i ≤ send m z i) (x : I) : z x ≤ 0 := by
  by_contra neg
  have h := not_le.mp neg
  obtain ⟨i,_,top⟩ := Finset.exists_max_image (Finset.univ : Finset I) z
    ⟨x,Finset.mem_univ _⟩
  have max : ∀ j, z j ≤ z i := fun j => top j (Finset.mem_univ _)
  have pos : 0 < z i := lt_of_lt_of_le h (max x)
  have ceiling (a : I) : (1-m.stop a)*z i ≤ z i := by
    nlinarith [mul_nonneg (m.hs a) pos.le]
  have spread : ∀ a b, z a = z i → 0 < m.give a b → z b = z i := by
    intro a b eq step
    by_contra ne
    have low := lt_of_le_of_ne (max b) ne
    have k : send m z a < send m (fun _ => z i) a := by
      exact Finset.sum_lt_sum
        (fun j _ => mul_le_mul_of_nonneg_left (max j) (m.hg a j))
        ⟨b,Finset.mem_univ _,mul_lt_mul_of_pos_left low step⟩
    rw [constant] at k
    linarith [ceiling a,upper a]
  obtain ⟨k,path,leave⟩ := m.reach i
  have eq : z k = z i := invariant (fun j => z j = z i) rfl spread path
  have back := monotone m max k
  rw [constant] at back
  nlinarith [upper k,mul_pos leave pos]

--@ 6.73111 6.742 | P | Ei høgare vurdering av kvart eige omsyn kan ikkje gje ei lågare samla vurdering nokon stad når vektene er uendra.
theorem compare {a b x y : I → ℝ} (h : ∀ i, a i ≤ b i)
    (fx : Solves m a x) (fy : Solves m b y) (i : I) : x i ≤ y i := by
  apply sub_nonpos.mp
  apply maximum m (z := fun j => x j-y j) _ i
  intro j
  rw [subtract]
  change x j - y j ≤ send m x j - send m y j
  linarith only [fx j,fy j,mul_le_mul_of_nonneg_left (h j) (m.hs j)]

--@ 6.73 6.73111 6.742 | P | Under vegvilkåret har likninga høgst éi løysing. Full gjensidig overføring utan eige omsyn oppfyller ikkje vegvilkåret.
theorem unique {a x y : I → ℝ} (fx : Solves m a x) (fy : Solves m a y) :
    x = y := by
  funext i
  exact le_antisymm (compare m (fun _ => le_rfl) fx fy i)
    (compare m (fun _ => le_rfl) fy fx i)

theorem constant_solves (a : ℝ) : Solves m (fun _ => a) (fun _ => a) := by
  intro i
  rw [constant]
  ring

--@ 6.73111 6.741 6.742 | P | Alle samla vurderingar ligg mellom dei same grensene som dei eigne vurderingane.
theorem between {a x : I → ℝ} {l u : ℝ} (fx : Solves m a x)
    (lo : ∀ i, l ≤ a i) (hi : ∀ i, a i ≤ u) (i : I) : l ≤ x i ∧ x i ≤ u :=
  ⟨compare m lo (constant_solves m l) fx i,compare m hi fx (constant_solves m u) i⟩

end CareNet
end Formlaere
