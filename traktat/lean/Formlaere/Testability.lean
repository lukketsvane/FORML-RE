import Formlaere.Probe
import Formlaere.Transfer
import Formlaere.Outcome

/-!
Kva kan fellast av ei einskild ny prøve?

Lokalt får den nye kroppen velje etter kva to verdiar som helst.
I den sams modellen må dei kome frå ei vurdering som møter alle
dei gamle krava. Grunnvekter, styrke og gjennomføring står fast
under begge hypotesane. Me samanliknar utfallssannsyn.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Experiment
open Choice Outcome Cycle

structure Device where
  μ : Bool → ℝ
  pos : ∀ i, 0 < μ i
  β : ℝ
  nonneg : 0 ≤ β
  a : ℝ
  b : ℝ
  a_mem : a ∈ Set.Icc (0 : ℝ) 1
  b_mem : b ∈ Set.Icc (0 : ℝ) 1

variable {V : Type} {R : Net V} {x y : V}
variable (T : Device)

def scores (d : ℝ) (i : Bool) : ℝ := if i then d else 0
def output (d : ℝ) : ℝ := realise T.a T.b (prob T.μ (scores d) T.β false)

--@ 6.6142 6.63 7.311 | P | Kvar toverdivurdering gjev det same utfallet som den der første verdi er null og andre verdi er skilnaden.
theorem normalize (φ : Bool → ℝ) :
    realise T.a T.b (prob T.μ φ T.β false) = output T (φ true - φ false) := by
  have e : prob T.μ (scores (φ true - φ false)) T.β = prob T.μ φ T.β := by
    apply Choice.shift T.μ T.β (-φ false)
    intro i
    cases i <;> simp [scores,sub_eq_add_neg]
  rw [output,e]

theorem constant (h : ¬ (0 < T.β ∧ T.a ≠ T.b)) (u v : ℝ) : output T u = output T v := by
  by_cases b : 0 < T.β
  · have eq : T.a = T.b := Classical.byContradiction fun ne => h ⟨b,ne⟩
    rw [output,output,eq,realise,realise]
    ring
  · rw [output,output,le_antisymm (not_lt.mp b) T.nonneg,zero_strength,zero_strength]

--@ 6.631 7.311 | P | På ein fast tovegskropp skil utfallssannsynet alle ulike skilnader i vurdering nett når valet har positiv styrke og gjennomføringa skil dei to vala.
theorem separates : Function.Injective (output T) ↔ 0 < T.β ∧ T.a ≠ T.b := by
  constructor
  · intro inj
    by_contra h
    exact zero_ne_one (inj (constant T h 0 1))
  · rintro ⟨hb,hab⟩ u v eq
    have e := (informative T.a T.b).2 hab eq
    have same : prob T.μ (scores u) T.β = prob T.μ (scores v) T.β := by
      have l := sum_prob T.pos (scores u) T.β
      have r := sum_prob T.pos (scores v) T.β
      rw [Fintype.sum_bool] at l r
      funext i
      cases i
      · exact e
      · linarith
    simpa [scores] using same_gaps T.pos hb same false true

def Refutable (R : Net V) (x y : V) :=
  ∃ d : ℝ, ¬ ∃ f, Fits R f ∧ output T (f y - f x) = output T d

def Distinguishes (R : Net V) (x y : V) :=
  ∃ f g, Fits R f ∧ Fits R g ∧ output T (f y - f x) ≠ output T (g y - g x)

--@ 6.617 6.631 7.253 7.311 7.321 7.3211 7.3212 | P | Eit lokalt mogleg utfallssannsyn kan stengje ute kvar sams vurdering nett når endane alt heng saman, valet har positiv styrke og gjennomføringa skil vala.
theorem test_shared (sym : BothWays R) (ok : Test R) :
    Refutable T R x y ↔ Joined R x y ∧ 0 < T.β ∧ T.a ≠ T.b := by
  constructor
  · rintro ⟨d,h⟩
    constructor
    · by_contra n
      obtain ⟨f,fit,e⟩ := free sym ok n d
      exact h ⟨f,fit,congrArg (output T) e⟩
    · by_contra n
      obtain ⟨f,fit⟩ := (iff_cycles sym).2 ok
      exact h ⟨f,fit,constant T n _ _⟩
  · rintro ⟨j,h⟩
    refine ⟨Cycle.dist R x y + 1,?_⟩
    rintro ⟨f,fit,e⟩
    linarith [upper j fit,(separates T).2 h e]

--@ 6.617 7.253 7.3 7.32 7.3202 7.321 7.3211 7.3212 | P | To attverande vurderingar kan skiljast nett når kroppen skil verdiane og dei gamle krava lèt meir enn éin skilnad stå open. Det siste gjeld òg når ingen veg bind endane saman.
theorem test_rivals (sym : BothWays R) (ok : Test R) :
    Distinguishes T R x y ↔ (0 < T.β ∧ T.a ≠ T.b) ∧
      (¬ Joined R x y ∨ -Cycle.dist R y x < Cycle.dist R x y) := by
  constructor
  · rintro ⟨f,g,hf,hg,ne⟩
    constructor
    · by_contra n
      exact ne (constant T n _ _)
    · by_cases j : Joined R x y
      · right
        by_contra! h
        apply ne
        apply congrArg (output T)
        have k := symmetric sym j
        linarith [upper j hf,upper j hg,upper k hf,upper k hg]
      · exact Or.inl j
  · rintro ⟨okT,h⟩
    have inj := (separates T).2 okT
    by_cases j : Joined R x y
    · have lt := h.resolve_left (not_not.mpr j)
      obtain ⟨f,hf,ef⟩ := sharp sym ok j
      obtain ⟨g,hg,eg⟩ := sharp sym ok (symmetric sym j)
      exact ⟨f,g,hf,hg,fun eq => by linarith [inj eq]⟩
    · obtain ⟨f,hf,ef⟩ := free sym ok j 0
      obtain ⟨g,hg,eg⟩ := free sym ok j 1
      exact ⟨f,g,hf,hg,fun eq => by linarith [inj eq]⟩

end Experiment
end Formlaere
