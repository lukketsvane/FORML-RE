import Mathlib.Data.Finset.Max
import Mathlib.Data.Finset.Union
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Eit forsøk har to innstillingar. Sendaren får berre sjå den første.
Mottakaren ser meldinga og den andre innstillinga. Han har to svar.
Me kan prøve berre nokre kombinasjonar, valde i kva rekkjefølgje som helst.
Der det ikkje står noko forsøk, er svaret i «out» fritt og vert aldri brukt. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

structure Trials (R S : Type) where
  sites : R → Finset S
  out : R → S → Bool

variable {R S U : Type} (t : Trials R S)
def Fits (f : R → S → Bool) := ∀ r, ∀ x ∈ t.sites r, f r x = t.out r x
def Conflict (r s : R) :=
  ∃ x ∈ t.sites r, x ∈ t.sites s ∧ t.out r x ≠ t.out s x

--@ 5.15221 5.15222 | P | Ein fast kode kan gje dei svara me såg nett når to innstillingar som gav ulike svar i same stilling, sender ulike meldingar. Me treng ingen føresetnad om svara i dei uprøvde rutene.
theorem code (tag : R → U) :
    (∃ get : U → S → Bool, Fits t (fun r => get (tag r))) ↔
      ∀ a b, Conflict t a b → tag a ≠ tag b := by
  constructor
  · rintro ⟨get,h⟩ a b ⟨x,ax,bx,ne⟩ e
    exact ne ((h a x ax).symm.trans ((congrArg (fun u => get u x) e).trans (h b x bx)))
  · intro h
    let present (u : U) (x : S) := ∃ a : R, tag a = u ∧ x ∈ t.sites a ∧ t.out a x = true
    refine ⟨fun u x => decide (present u x),?_⟩
    intro r x hx
    change decide (present (tag r) x) = _
    cases e : t.out r x with
    | true => exact decide_eq_true (show present (tag r) x from ⟨r,rfl,hx,e⟩)
    | false =>
      apply decide_eq_false
      rintro ⟨a,ha,ax,atx⟩
      exact h a r ⟨x,ax,hx,by rw [atx,e]; decide⟩ ha

--@ 5.15227 | P | Dersom den som sender, sjølv ser stillinga, er to meldingar alltid nok i desse forsøka.
theorem sees : ∃ send : R → S → Bool, ∃ get : Bool → S → Bool,
    Fits t (fun r x => get (send r x) x) :=
  ⟨t.out,fun b _ => b,fun _ _ _ => rfl⟩

variable [Fintype R]
def cost := ∑ r, (t.sites r).card
variable [Fintype S]
def Forces (n : ℕ) := ∀ f, Fits t f → n ≤ (univ.image f).card

--@ 5.15222 5.15223 | P | Å tvinge fram minst n meldingar er det same som å krevje minst n ulike fullstendige svarrekkjer i kvar utfylling av dei opne rutene.
theorem forces_iff (n : ℕ) :
    Forces t n ↔ ∀ (T : Type) [DecidableEq T] (tag : R → T) (get : T → S → Bool),
    Fits t (fun r => get (tag r)) → n ≤ (univ.image tag).card := by
  constructor
  · intro h T _ tag get p
    have q := h _ p
    have e : (univ.image fun r => get (tag r)) = (univ.image tag).image get := by
      rw [image_image]
      rfl
    rw [e] at q
    exact q.trans card_image_le
  · intro h f p
    exact h _ f id p

theorem smallest : ∃ f, Fits t f ∧ ∀ g, Fits t g →
    (univ.image f).card ≤ (univ.image g).card := by
  let a := univ.filter (Fits t)
  have ex : a.Nonempty := ⟨t.out,mem_filter.mpr ⟨mem_univ _,fun _ _ _ => rfl⟩⟩
  obtain ⟨f,h,m⟩ := a.exists_min_image (fun f => (univ.image f).card) ex
  exact ⟨f,(mem_filter.mp h).2,fun g p => m g (mem_filter.mpr ⟨mem_univ _,p⟩)⟩

variable (f : R → S → Bool)
def asked (a : S → Bool) :=
  (univ.filter (fun r => f r = a)).biUnion t.sites
def cells (a : S → Bool) :=
  univ.filter (fun b : S → Bool => ∀ x ∈ asked t f a, b x = a x)

theorem charges : ∑ a ∈ univ.image f, (asked t f a).card ≤ cost t := by
  refine (sum_le_sum (fun a _ => card_biUnion_le)).trans ?_
  exact (sum_fiberwise_of_maps_to (g := f) (s := univ) (t := univ.image f)
    (fun r _ => mem_image_of_mem _ (mem_univ r)) (fun r => (t.sites r).card)).le

--@ 5.15223 | P | Vel ei utfylling med færrast ulike svarrekkjer. Kvar gruppe av like rekkjer krev visse svar. Ingen fullstendig rekkje møter krava til to grupper, for då kunne dei ha gått saman.
theorem separate (p : Fits t f)
    (minim : ∀ g, Fits t g → (univ.image f).card ≤ (univ.image g).card) :
    (↑(univ.image f) : Set (S → Bool)).PairwiseDisjoint (cells t f) := by
  intro a ha b hb ne
  apply disjoint_left.mpr
  intro y ya yb
  have hits (c : S → Bool) (hc : y ∈ cells t f c) (r : R) (e : f r = c)
      (x : S) (hx : x ∈ t.sites r) : y x = t.out r x := by
    have h := (mem_filter.mp hc).2 x
      (mem_biUnion.mpr ⟨r,mem_filter.mpr ⟨mem_univ _,e⟩,hx⟩)
    exact h.trans (e ▸ p r x hx : c x = t.out r x)
  let g (r : R) := if f r = a ∨ f r = b then y else f r
  have q : Fits t g := by
    intro r x hx
    unfold g
    split
    · next e => exact e.elim (fun h => hits a ya r h x hx) (fun h => hits b yb r h x hx)
    · exact p r x hx
  let Z := univ.image f
  have small : univ.image g ⊆ insert y ((Z.erase a).erase b) := by
    refine image_subset_iff.mpr ?_
    intro r hr
    unfold g
    split
    · exact mem_insert_self _ _
    · next h =>
      exact mem_insert_of_mem (mem_erase.mpr ⟨fun e => h (Or.inr e),
        mem_erase.mpr ⟨fun e => h (Or.inl e),mem_image_of_mem f hr⟩⟩)
  have m := (minim g q).trans ((card_le_card small).trans (card_insert_le _ _))
  have bb : b ∈ Z.erase a := mem_erase.mpr ⟨Ne.symm ne,hb⟩
  have pos := card_pos.mpr (show (Z.erase a).Nonempty from ⟨b,bb⟩)
  change Z.card ≤ _ at m
  rw [card_erase_of_mem bb,card_erase_of_mem (show a ∈ Z from ha)] at m
  rw [card_erase_of_mem (show a ∈ Z from ha)] at pos
  omega

end Channel
end Formlaere
