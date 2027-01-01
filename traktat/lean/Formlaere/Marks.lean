import Formlaere.Cost
import Formlaere.Splitting
import Formlaere.Threshold

/-! Eit tal for den første tabellen og eit anna når retninga på
svaret er kjend. Desse grensene er for forsøk utan forsøksfeil. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

variable {R S : Type} [Fintype R] [Fintype S]
def Needs (n m : ℕ) :=
  (∀ (A B : Type) [Fintype A] [Fintype B] (t : Trials A B), Forces t n → m ≤ cost t) ∧
  (∃ (A B : Type) (_ : Fintype A) (_ : Fintype B) (t : Trials A B),
    Forces t n ∧ cost t = m)

def NeedsOrdered (n m : ℕ) :=
  (∀ (A B : Type) [Fintype A] [Fintype B] [LinearOrder B] (t : Trials A B),
    Within t downward n → m ≤ cost t) ∧
  (∃ (A B : Type) (_ : Fintype A) (_ : Fintype B) (_ : LinearOrder B)
    (t : Trials A B), Within t downward n ∧ cost t = m)

--@ 5.15224 5.15226 5.15227 | P | For n lik to i k-te potens pluss l, der l er høgst to i k-te, er n gonger k pluss to gonger l det minste talet på forsøk som kan krevje minst n meldingar. Me kan òg prøve fleire enn n merke.
theorem least_unrestricted (k l : ℕ) (h : l ≤ 2^k) :
    Needs (2^k+l) ((2^k+l)*k + 2*l) := by
  constructor
  · intro A B _ _ t p
    have u := lower t p (k+1)
    rw [pow_succ] at u
    nlinarith
  · obtain ⟨a,p,q⟩ := exhibit k l h
    exact ⟨Rows a,Option (Fin k),inferInstance,inferInstance,splitRows a,p,q⟩

--@ 5.15225 5.15226 5.15227 | P | Med den gjevne retninga på svaret er to forsøk per mellomrom mellom grannmerke både nødvendig i alt og tilstrekkeleg når me vel forsøka rett.
theorem least_ordered (n : ℕ) : NeedsOrdered (n+1) (2*n) := by
  constructor
  · intro A B _ _ _ t h
    have bound := lower_ordered t h
    omega
  · exact ⟨Fin (n+1),Fin n,inferInstance,inferInstance,inferInstance,near n,
      near_forces n,near_cost n⟩

--@ 5.15223 5.15224 5.15225 5.15226 | P | For tre, åtte og seksten meldingar er dei to nøyaktige minste tala på forsøk høvesvis fem og fire, tjuefire og fjorten, sekstifire og tretti.
theorem examples :
    (Needs 3 5 ∧ NeedsOrdered 3 4) ∧ (Needs 8 24 ∧ NeedsOrdered 8 14) ∧
    (Needs 16 64 ∧ NeedsOrdered 16 30) :=
  ⟨⟨least_unrestricted 1 1 (by decide),least_ordered 2⟩,
   ⟨least_unrestricted 3 0 (by decide),least_ordered 7⟩,
   ⟨least_unrestricted 4 0 (by decide),least_ordered 15⟩⟩

def five : Trials (Fin 3) (Fin 2) where
  sites i := if i = 0 then {0} else univ
  out := threshold 2

--@ 5.15222 5.15223 5.15224 | D | I dei fire forsøka kan fyrste og tredje merket sende same melding. Opninga må då svare ulikt på henne ved dei to breiddene. Same merke på hjulet gjev same melding ved båe breiddene.
theorem four_cells : cost (near 2) = 4 ∧
    ∃ send : Fin 3 → Bool, ∃ get : Bool → Fin 2 → Bool,
      send 0 = send 2 ∧ Fits (near 2) (fun r => get (send r)) := by
  refine ⟨near_cost 2,fun r => decide (r = 1),
    (fun m x => if m then decide (x = 0) else decide (x = 1)),rfl,?_⟩
  unfold Fits
  decide

--@ 5.15222 5.15223 5.15224 | P | Det femte forsøket gjev ei motseiing for kvart par som ein måtte prøve å gje éi felles melding. Dei fire fyrste rutene er uendra.
theorem five_cells : cost five = 5 ∧ (∀ r, (near 2).sites r ⊆ five.sites r) ∧
    (near 2).out = five.out ∧ Forces five 3 := by
  refine ⟨by decide,by decide,rfl,?_⟩
  have c : ∀ i j, i ≠ j → Conflict five i j := by unfold Conflict; decide
  intro f p
  have u := (code five f).mp ⟨id,p⟩
  have inj : Function.Injective f := by
    intro i j e
    exact Classical.byContradiction fun h => u i j (c i j h) e
  rw [card_image_of_injective _ inj,card_univ,Fintype.card_fin]

end Channel
end Formlaere
