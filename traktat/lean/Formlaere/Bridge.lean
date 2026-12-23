import Formlaere.Cycle
import Formlaere.Opening

/-! Det same differansekravet, lese i to retningar. Den første bruken
gjeld ei fysisk løysing. Kva som vert målt, er forskyvinga ved kvar kant. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Cycle

variable {V : Type} {R : Net V}
def paired (R : Net V) : Net V := fun x y d r => R x y d r ∨ R y x (-d) r

theorem paired_both (R : Net V) : BothWays (paired R) := by
  intro x y d r h
  rcases h with h | h
  · exact Or.inr (by rwa [neg_neg])
  · exact Or.inl h

theorem fits_paired (R : Net V) (f : V → ℝ) : Fits (paired R) f ↔ Fits R f := by
  constructor
  · intro h x y d r e
    exact h (.inl e)
  · intro h x y d r e
    rcases e with e | e
    · exact h e
    · rw [show f y - f x - d = -(f x - f y - -d) by ring, abs_neg]
      exact h e

--@ 6.6162 | P | Kvar tosidig feilgrense kan lesast begge vegar. Ein lukka prøve må difor ta med omvendt leseretning, også der kroppen vart prøvd berre éin veg.
theorem check_paired (R : Net V) : (∃ f, Fits R f) ↔ Test (paired R) := by
  rw [← iff_cycles (paired_both R)]
  exact exists_congr fun f => (fits_paired R f).symm

/-- Tre punkt er nok. Merket står i ro, og kantane kan flyttast.
Alle storleikar på kantane av nettet er endringar i avstand. -/
inductive Point where | mark | left | right
open Point

inductive Gap (a l w r : ℝ) : Point → Point → ℝ → ℝ → Prop
  | left_kept : Gap a l w r mark left 0 l
  | width_kept : Gap a l w r left right 0 w
  | right_moved : Gap a l w r mark right a r

--@ 5.21011 5.21012 5.21013 5.210131 6.6161 | P | Krava til opninga gjev ein lukka veg med sprik a, og med dei tre toleransane til saman.
theorem opening_loop (a l w r : ℝ) :
    Walk (paired (Gap a l w r)) mark mark (-a) (l+w+r) := by
  have oneWay : paired (Gap a l w r) mark left 0 l := .inl .left_kept
  have width : paired (Gap a l w r) left right 0 w := .inl .width_kept
  have back : paired (Gap a l w r) right mark (-a) r :=
    paired_both _ (show paired (Gap a l w r) mark right a r from .inl .right_moved)
  simpa only [zero_add] using Walk.add (Walk.add (one oneWay) width) back

theorem identify_opening (a l w r : ℝ) :
    (∃ f, Fits (Gap a l w r) f) ↔ ∃ u v, Opening.fits a l w r u v := by
  constructor
  · rintro ⟨f,h⟩
    refine ⟨f left - f mark, f right - f mark, ?_, ?_, ?_⟩
    · simpa only [sub_zero] using h Gap.left_kept
    · rw [sub_sub_sub_cancel_right]
      simpa only [sub_zero] using h Gap.width_kept
    · rw [abs_sub_comm]
      exact h Gap.right_moved
  · rintro ⟨u,v,hu,hw,hv⟩
    let f : Point → ℝ := fun p => match p with
      | mark => 0
      | left => u
      | right => v
    refine ⟨f, ?_⟩
    intro x y d s h
    cases h with
    | left_kept => simpa [f] using hu
    | width_kept => simpa [f] using hw
    | right_moved => simpa [f,abs_sub_comm a v] using hv

--@ 5.21012 5.210131 5.210132 6.6161 6.6162 | P | Den fysiske oppgåva og alle dei lukka prøvene for dei tre avstandane har nøyaktig dei same løysingsvilkåra.
theorem opening_iff (a l w r : ℝ) :
    (∃ u v, Opening.fits a l w r u v) ↔ Test (paired (Gap a l w r)) :=
  (identify_opening a l w r).symm.trans (check_paired _)

--@ 5.21012 5.210131 5.210132 6.6161 | P | For opninga er den eine runden ei fullstendig prøve. Det gjeld alle ikkje-negative toleransar, også når ein eller fleire er null.
theorem one_loop_enough {a l w r : ℝ} (ha : 0 ≤ a) (hl : 0 ≤ l)
    (hw : 0 ≤ w) (hr : 0 ≤ r) :
    Test (paired (Gap a l w r)) ↔ a ≤ l+w+r := by
  constructor
  · intro h
    simpa [abs_of_nonneg ha] using h (opening_loop a l w r)
  · intro h
    obtain ⟨u,v,_,_,_,fit⟩ := (Opening.tolerances ha hl hw hr).2 h
    exact (opening_iff _ _ _ _).1 ⟨u,v,fit⟩
end Cycle
end Formlaere
