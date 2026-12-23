import Formlaere.Dynamics
import Formlaere.Knowledge
import Formlaere.Markov

/-! Eit likt val mellom vegar i ein endeleg graf.
Det går òg an å leggje ulike, symmetriske vekter på vegane. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Walk
open Access

variable {X : Type} [Fintype X]

structure Graph (X : Type) [Fintype X] where
  edge : X → X → ℝ
  pos : ∀ i j, 0 ≤ edge i j
  sym : ∀ i j, edge i j = edge j i
  exits : ∀ i, 0 < ∑ j, edge i j

variable (g : Graph X)
def degree (i : X) := ∑ j, g.edge i j
def go (i j : X) := g.edge i j / degree g i
def share (i : X) := degree g i / ∑ j, degree g j

--@ 5.711 | P | Forslaget er ei fordeling frå kvar form med minst éin veg ut. For vegvekter null og éin er alle opne vegar like sannsynlege.
theorem law (i : X) : (∀ j, 0 ≤ go g i j) ∧ (∑ j, go g i j) = 1 := by
  refine ⟨fun j => div_nonneg (g.pos i j) (g.exits i).le,?_⟩
  simp only [go,div_eq_mul_inv,← Finset.sum_mul]
  exact mul_inv_cancel₀ (g.exits i).ne'

--@ 5.711 | P | Graden er talet på vegar ut når vektene er null eller éin.
theorem count (i : X) (h : ∀ j, g.edge i j = 0 ∨ g.edge i j = 1) :
    degree g i = ((Finset.univ.filter (fun j => g.edge i j = 1)).card : ℝ) := by
  rw [← Finset.sum_boole]
  apply Finset.sum_congr rfl
  intro j _
  rcases h j with e|e <;> simp [e]

variable [Nonempty X]

theorem total : 0 < ∑ i, degree g i :=
  Finset.sum_pos (fun i _ => g.exits i) Finset.univ_nonempty

--@ 3.005 5.711 | P | Graden delt på summen av alle gradene er ei normalisert positiv fordeling.
theorem shares : (∀ i, 0 < share g i) ∧ (∑ i, share g i) = 1 := by
  refine ⟨fun i => div_pos (g.exits i) (total g),?_⟩
  simp only [share,div_eq_mul_inv,← Finset.sum_mul]
  exact mul_inv_cancel₀ (total g).ne'

theorem flow (i j : X) : share g i * go g i j = g.edge i j / ∑ z, degree g z := by
  have a : 0 < degree g i := g.exits i
  have b := total g
  unfold share go
  field_simp
  ring

--@ 5.711 | P | Gradfordelinga er stasjonær. Dette krev ikkje konvergens frå ein vilkårleg startfordeling.
theorem stationary (j : X) : ∑ i, share g i * go g i j = share g j := by
  have h (i j : X) : share g i * go g i j = share g j * go g j i := by
    rw [flow,flow,g.sym i j]
  calc
    _ = ∑ i, share g j * go g j i := Finset.sum_congr rfl fun i _ => h i j
    _ = _ := by rw [← Finset.mul_sum,(law g j).2,mul_one]

--@ 5.711 6.641 | P | Ein større grad gjev strengt større stasjonær vekt.
theorem ranks (i j : X) : share g i < share g j ↔ degree g i < degree g j :=
  div_lt_div_iff_of_pos_right (total g)

end Walk
namespace Markov
open Access
variable {X : Type} [Fintype X] (m : Kernel X)

theorem travel {x y : X} {f : X → ℝ} (nonneg : ∀ i, 0 ≤ f i) (good : 0 < f y)
    (path : Path (fun i j => 0 < m.q i j) x y) : ∃ n, 0 < iter m n f x := by
  induction path generalizing f with
  | here => exact ⟨0,good⟩
  | @next a b _ step ih =>
    have h : 0 < iter m 1 f a :=
      lt_of_lt_of_le (mul_pos step good) (lower_step m nonneg 0 a b)
    have nn (j : X) : 0 ≤ iter m 1 f j := Finset.sum_nonneg
      (fun i _ => mul_nonneg (m.pos j i) (nonneg i))
    obtain ⟨n,k⟩ := ih nn h
    exact ⟨n+1,by rwa [append]⟩

--@ 1.6102 1.62 5.3 5.73 | P | I ein endeleg overgangsmodell er ei form mogleg med positivt sannsyn etter eit endeleg tal steg nett når ein veg av steg med positivt sannsyn når fram til henne.
theorem accessible [DecidableEq X] (x y : X) :
    (∃ n, 0 < iter m n (mark y) x) ↔ Path (fun i j => 0 < m.q i j) x y := by
  have pos (j : X) : 0 ≤ mark y j := by unfold mark; split <;> norm_num
  constructor
  · rintro ⟨n,p⟩
    induction n generalizing x with
    | zero =>
      have e : x = y := by
        by_contra h
        simp [iter,mark,h] at p
      rw [e]
      exact .here
    | succ n ih =>
      have exists_term : ∃ i, 0 < m.q x i * iter m n (mark y) i := by
        by_contra hn
        have hno (i : X) : m.q x i * iter m n (mark y) i ≤ 0 :=
          not_lt.mp (fun h => hn ⟨i,h⟩)
        simp only [iter] at p
        exact (not_le_of_gt p) (Finset.sum_nonpos (fun i _ => hno i))
      obtain ⟨k,hk⟩ := exists_term
      have nn := increasing m (f := fun _ => 0) pos n k
      rw [constant] at nn
      have a := pos_of_mul_pos_left hk nn
      have b := pos_of_mul_pos_right hk (m.pos x k)
      exact Access.append (.next .here a) (ih k b)
  · exact travel m pos (by simp [mark])

end Markov
end Formlaere
