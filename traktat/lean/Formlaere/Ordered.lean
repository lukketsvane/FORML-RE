import Formlaere.Channels

/-! Eit uavhengig vilkår på korleis mottakaren svarar som funksjon av
stillinga. Eitt forsøk med eitt merke kan alltid forklarast av ei av dei
to konstante rekkjene. Andre meldingar treng minst to forsøk kvar. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical
variable {R S : Type} [Fintype R] [Fintype S]
variable (t : Trials R S) (law : (S → Bool) → Prop)

def Within (n : ℕ) :=
  (∃ f, Fits t f ∧ ∀ r, law (f r)) ∧
  ∀ f, Fits t f → (∀ r, law (f r)) → n ≤ (univ.image f).card

def constant (b : Bool) (_ : S) := b
def fixed (x : S → Bool) := ∃ b, x = constant b
def priceOf (x : S → Bool) : ℕ := if fixed x then 1 else 2

theorem pay (Z : Finset (S → Bool)) :
    2 * Z.card ≤ (∑ a ∈ Z, priceOf a) + 2 := by
  let D := Z.filter fixed
  have bound : D ⊆ univ.image constant := by
    intro x h
    obtain ⟨b,e⟩ := (mem_filter.mp h).2
    exact mem_image.mpr ⟨b,mem_univ _,e.symm⟩
  have q := (card_le_card bound).trans card_image_le
  rw [card_univ,Fintype.card_bool] at q
  have a : ∑ x ∈ Z, (priceOf x + (if fixed x then 1 else 0)) = Z.card*2 := by
    apply sum_const_nat
    intro x _
    by_cases h : fixed x <;> simp [priceOf,h]
  rw [sum_add_distrib,← sum_filter fixed (fun _ => 1),
    sum_const_nat (m := 1) (fun _ _ => rfl),mul_one] at a
  change _ + D.card = _ at a
  omega

omit [Fintype R] [Fintype S] in
theorem choose_fit (f : R → S → Bool) (fit : Fits t f) (legal : ∀ r, law (f r))
    (ok : ∀ b, law (constant b)) :
    ∃ g, Fits t g ∧ (∀ r, law (g r)) ∧ ∀ r, (t.sites r).Nonempty →
      priceOf (g r) ≤ (t.sites r).card := by
  let bit (r : R) := decide (∃ i ∈ t.sites r, t.out r i = true)
  let g (r : R) := if (t.sites r).card ≤ 1 then constant (bit r) else f r
  refine ⟨g,?_,?_,?_⟩
  · intro r x hx
    by_cases h : (t.sites r).card ≤ 1
    · have c := card_le_one.mp h
      rw [show g r = constant (bit r) from if_pos h]
      change bit r = _
      cases e : t.out r x with
      | true => exact decide_eq_true ⟨x,hx,e⟩
      | false =>
        apply decide_eq_false
        rintro ⟨y,hy,q⟩
        rw [c y hy x hx,e] at q
        contradiction
    · rw [show g r = f r from if_neg h]
      exact fit r x hx
  · intro r
    unfold g
    split
    · exact ok _
    · exact legal r
  · intro r hr
    by_cases h : (t.sites r).card ≤ 1
    · have e : fixed (g r) := ⟨bit r,if_pos h⟩
      rw [priceOf,if_pos e]
      exact card_pos.mpr hr
    · unfold priceOf
      split <;> omega

--@ 5.15224 5.15225 5.15226 | P | Så lenge ei opning som alltid står, og ei som alltid vidar seg ut, er tillatne svar på ei melding, treng me minst to forsøk for kvar melding ut over den første. Tala må høve med minst éin lovleg regel.
theorem second_lower {n : ℕ} (p : Within t law n) (ok : ∀ b, law (constant b)) :
    2*n ≤ cost t + 2 := by
  obtain ⟨⟨f,fit,legal⟩,m⟩ := p
  obtain ⟨g,q,v,c⟩ := choose_fit t law f fit legal ok
  let D := univ.filter (fun r => (t.sites r).Nonempty)
  by_cases h : D.Nonempty
  · obtain ⟨a,ha⟩ := h
    let fill (r : R) := if r ∈ D then g r else g a
    have e : Fits t fill := by
      intro r x hx
      rw [show fill r = g r from if_pos (mem_filter.mpr ⟨mem_univ _,⟨x,hx⟩⟩)]
      exact q r x hx
    have val : ∀ r, law (fill r) := by
      intro r
      unfold fill
      split <;> exact v _
    have sub : univ.image fill ⊆ D.image g := by
      refine image_subset_iff.mpr ?_
      intro r _
      by_cases k : r ∈ D
      · exact mem_image.mpr ⟨r,k,(if_pos k).symm⟩
      · exact mem_image.mpr ⟨a,ha,(if_neg k).symm⟩
    have count := (m fill e val).trans (card_le_card sub)
    have z : ∑ a ∈ D.image g, priceOf a ≤ cost t := by
      refine (sum_image_le_of_nonneg (fun _ _ => Nat.zero_le _)).trans ?_
      refine (sum_le_sum (fun r hr => c r (mem_filter.mp hr).2)).trans ?_
      exact sum_le_sum_of_subset_of_nonneg (subset_univ D) (fun _ _ _ => Nat.zero_le _)
    exact (Nat.mul_le_mul_left 2 count).trans ((pay _).trans (Nat.add_le_add_right z 2))
  · have fit0 : Fits t (fun _ => constant false) := by
      intro r x hx
      exact False.elim (h ⟨r,mem_filter.mpr ⟨mem_univ _,⟨x,hx⟩⟩⟩)
    have u := m _ fit0 (fun _ => ok false)
    have sub : (univ.image (fun _ : R => (constant false : S → Bool))) ⊆ {constant false} :=
      image_subset_iff.mpr (fun _ _ => mem_singleton_self _)
    have e := u.trans (card_le_card sub)
    rw [card_singleton] at e
    omega

def downward [LE S] (f : S → Bool) :=
  ∀ i j : S, i ≤ j → f j = true → f i = true

theorem lower_ordered [LE S] {n : ℕ} (h : Within t downward n) : 2*n ≤ cost t + 2 :=
  second_lower t _ h (fun _ _ _ _ q => q)

end Channel
end Formlaere
