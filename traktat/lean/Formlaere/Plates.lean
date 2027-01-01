import Formlaere.Partition
import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.Union
import Mathlib.Data.Fintype.EquivFin
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
Kvar plate er oppgjeven ved ei mengd av n stengde hol mellom N hol.
Ingen rangering eller gjentaking av hol får vere del av meldinga.
Avsendaren ser plata. Mottakaren ser berre meldinga og får eitt forsøk.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Plates
open Message Agent Finset
variable {N n k r : ℕ}

def Plate (N n : ℕ) := {s : Finset (Fin N) // s.card = n}
def fits (p : Plate N n) (i : Fin N) := i ∉ p.val

--@ 6.1284 6.1285 | P | Kvar avtale med høgst n meldingar kan stengjast ute av ei plate med n stengde hol. Mottakaren kan også bruke same hol ved fleire meldingar.
theorem lower (hn : n ≤ N) (hk : k ≤ n) : ¬ Repertoire (@fits N n) (Fin k) := by
  intro possible
  obtain ⟨pick,h⟩ := cover.mp possible
  let s := univ.image pick
  have sm : s.card ≤ n := by
    calc
      s.card ≤ (univ : Finset (Fin k)).card := card_image_le
      _ = k := by simp
      _ ≤ n := hk
  obtain ⟨t,st,_,ht⟩ := exists_subsuperset_card_eq (subset_univ s) sm (by simpa using hn)
  obtain ⟨i,hi⟩ := h ⟨t,ht⟩
  exact hi (st (mem_image.mpr ⟨i,mem_univ _,rfl⟩))

--@ 6.1284 6.1285 | P | Kva n + 1 ulike hol me enn avtalar, er eitt av dei ope i kvar plate. Me kan gje eit valt hol fyrsteplassen kvar gong det er ope.
theorem prefer (hn : n < N) (x : Fin N) :
    ∃ f : Plate N n → Fin (n+1), Control f fits ∧
      ∃ label, ∀ p : Plate N n, fits p x → f p = label := by
  obtain ⟨s,hx,_,hs⟩ := exists_subsuperset_card_eq
    (subset_univ ({x} : Finset (Fin N))) (show ({x} : Finset (Fin N)).card ≤ n+1 by simp)
    (by simpa using hn)
  let a : ↥s := ⟨x,singleton_subset_iff.mp hx⟩
  let code : ↥s ≃ Fin (n+1) := Fintype.equivFinOfCardEq (by rw [Fintype.card_coe,hs])
  have free (p : Plate N n) : ∃ i : ↥s, fits p i.val := by
    have size : p.val.card < s.card := by rw [p.property,hs]; exact Nat.lt_succ_self _
    obtain ⟨i,hi,openAt⟩ := exists_mem_not_mem_of_card_lt_card size
    exact ⟨⟨i,hi⟩,openAt⟩
  classical
  let best (p : Plate N n) := if fits p x then a else (free p).choose
  refine ⟨fun p => code (best p),⟨fun j => (code.symm j).val,?_⟩,code a,?_⟩
  · intro p
    change fits p (code.symm (code (best p))).val
    rw [code.symm_apply_apply]
    unfold best
    split
    · assumption
    · exact (free p).choose_spec
  · intro p h
    simp [best,h]

--@ 6.1284 6.1285 | P | Nøyaktig n + 1 ulike meldingar er nødvendige og tilstrekkelege når det finst minst eitt ope hol.
theorem exact_size (hn : n < N) :
    Repertoire (@fits N n) (Fin k) ↔ n < k := by
  constructor
  · intro c
    exact Nat.lt_of_not_ge (fun le => lower hn.le le c)
  · intro h
    obtain ⟨f,⟨act,w⟩,_⟩ := prefer hn (⟨0,by omega⟩ : Fin N)
    let encode (i : Fin (n+1)) : Fin k := ⟨i.val,by omega⟩
    let pick (i : Fin k) := if hi : i.val < n+1 then act ⟨i.val,hi⟩ else act 0
    refine ⟨fun p => encode (f p),pick,?_⟩
    intro p
    simpa [pick,encode,(f p).isLt] using w p

--@ 6.1285 | P | Ei samling på r plater kan til saman stengje høgst r gongar n hol. Er det fleire, kan ei og same melding nyttast for alle dei valde platene i ein avtale som framleis er minst mogleg.
theorem stack (hn : n < N) (many : r*n < N) (plates : Fin r → Plate N n) :
    ∃ f : Plate N n → Fin (n+1), Control f fits ∧ ∃ label, ∀ i, f (plates i) = label := by
  let holes (i : Fin r) := (plates i).val
  have size := card_biUnion_le_card_mul univ holes n (fun i _ => (plates i).property.le)
  have bound : (univ.biUnion holes).card < (univ : Finset (Fin N)).card := by
    simpa using lt_of_le_of_lt (by simpa using size : (univ.biUnion holes).card ≤ r*n) many
  obtain ⟨x,_,openAt⟩ := exists_mem_not_mem_of_card_lt_card bound
  obtain ⟨f,c,label,first⟩ := prefer hn x
  exact ⟨f,c,label,fun i => first _ (fun h => openAt (mem_biUnion.mpr ⟨i,mem_univ _,h⟩))⟩

--@ 6.1284 6.1285 | P | For kvart par av plater med 2n + 1 hol, der n er stengde i kvar, kan me velje ein avtale med berre n + 1 meldingar der paret får same melding. Ingen avtale med færre duger.
theorem every_pair (n : ℕ) (p q : Plate (2*n+1) n) :
    (∃ f : Plate (2*n+1) n → Fin (n+1), Control f fits ∧ f p = f q) ∧
    ∀ k ≤ n, ¬ Repertoire (@fits (2*n+1) n) (Fin k) := by
  have hn : n < 2*n+1 := by omega
  let plates (i : Fin 2) := if i=0 then p else q
  obtain ⟨f,c,label,eq⟩ := stack hn (Nat.lt_succ_self (2*n)) plates
  refine ⟨⟨f,c,?_⟩,fun _ hk => lower hn.le hk⟩
  have a : f p = label := by simpa [plates] using eq 0
  have b : f q = label := by simpa [plates] using eq 1
  exact a.trans b.symm

--@ 6.1285 6.1286 | P | Når minst eitt hol er stengt, finst inga tilstrekkeleg inndeling i meldingar som vert grovare enn eller lik alle dei andre.
theorem no_least (n : ℕ) (pos : 0 < n) :
    ¬ ∃ (V : Type) (g : Plate (2*n+1) n → V), Least fits g := by
  rintro ⟨V,g,l⟩
  have hn : n < 2*n+1 := by omega
  obtain ⟨s,_,_,hs⟩ := exists_subsuperset_card_eq
    (subset_univ (∅ : Finset (Fin (2*n+1)))) (show (∅ : Finset (Fin (2*n+1))).card ≤ n by simp)
    (by simpa using hn.le)
  let p : Plate (2*n+1) n := ⟨s,hs⟩
  obtain ⟨act,w⟩ := l.1
  apply lower hn.le (show 1 ≤ n from pos)
  refine ⟨fun _ => 0,fun _ => act (g p),?_⟩
  intro q
  obtain ⟨f,c,e⟩ := (every_pair n p q).1
  rw [l.2 f c p q e]
  exact w q

end Plates
end Formlaere
