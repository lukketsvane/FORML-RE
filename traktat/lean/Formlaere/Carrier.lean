import Formlaere.Freedom
import Formlaere.Agent

/-! Eit sett av tilgjengelege vegar er ikkje ei avlesing av kva
veg som vart nytta. Sambandet gjeld ei og same samling av lovlege
politikkar, forstyrringar, tider og krav. -/
set_option autoImplicit false
namespace Formlaere
namespace Upkeep
open Set
variable {I P K D T : Type}

/-- Ein politikk er tilgjengeleg om dei vegane som er kravde for å
gjennomføre han under alle forstyrringane, er opne. -/
def holds (use : P → Set I) (ok : P → Prop) (meetGoal : P → K → D → T → Prop)
    (needs : K → Prop) (disturb : D → Prop) (times : T → Prop) (s : Set I) :=
  Agent.Works (fun p => ok p ∧ use p ⊆ s) meetGoal needs disturb times

--@ 5.1151 5.11521 5.21 | P | Held me dei same prøvene, tidsromma og politikkane faste, er det å klare seg med eit sett av vegar nett det at det rommar vegane for minst éin vellukka politikk.
theorem translate (use : P → Set I) (ok : P → Prop) (meetGoal : P → K → D → T → Prop)
    (needs : K → Prop) (disturb : D → Prop) (times : T → Prop) :
    holds use ok meetGoal needs disturb times =
      possible use (fun p => ok p ∧ ∀ k, needs k → ∀ d, disturb d → ∀ t, times t → meetGoal p k d t) := by
  ext s
  constructor
  · rintro ⟨p,⟨allowed,sub⟩,good⟩
    exact ⟨p,⟨allowed,good⟩,sub⟩
  · rintro ⟨p,⟨allowed,good⟩,sub⟩
    exact ⟨p,⟨allowed,sub⟩,good⟩

--@ 5.11521 5.11523 5.21 | P | Evna til å halde alle dei same krava kan berre vekse når fleire vegar vert tilgjengelege og alle dei gamle politikkane framleis er tillatne.
theorem holds_more (use : P → Set I) (ok : P → Prop) (meetGoal : P → K → D → T → Prop)
    (needs : K → Prop) (disturb : D → Prop) (times : T → Prop) :
    Monotone (holds use ok meetGoal needs disturb times) := by
  rw [translate]
  exact availability _ _

--@ 5.11521 5.11523 5.21 | P | Kvar svarrekkje som respekterer utviding, kan gjevast av ei samling politikkar med bestemte krav til opne vegar.
theorem implements (f : Set I → Prop) :
    Monotone f ↔ ∃ (P : Type) (use : P → Set I) (good : P → Prop), f = possible use good := by
  constructor
  · intro h
    refine ⟨Set I,id,f,?_⟩
    ext s
    constructor
    · exact fun a => ⟨s,a,Subset.rfl⟩
    · rintro ⟨t,a,y⟩
      exact h y a
  · rintro ⟨P,use,good,rfl⟩
    exact availability _ _

--@ 5.11521 5.11523 5.21 | P | Ved endeleg mange vegar er det nok med ein politikk for kvar gruppe som er akkurat nok.
theorem implements_min [Finite I] {f : Set I → Prop} (hf : Monotone f) :
    f = possible id (exactSet f) := by
  ext s
  exact sufficient hf

inductive Source
| inner | outer
deriving DecidableEq

open Source

def other : Source → Source
  | inner => outer
  | outer => inner

/-- Målinga skil berre mellom held og held ikkje. -/
noncomputable def act (pref : Source) (s : Set Source) : Option Source := by
  classical
  exact if pref ∈ s then some pref else if other pref ∈ s then some (other pref) else none

theorem right (i : Source) (s : Set Source) :
    (act i s ≠ none ↔ s.Nonempty) ∧ (∀ j, act i s = some j → j ∈ s) := by
  classical
  unfold act
  split
  next h => exact ⟨iff_of_true (by simp) ⟨_,h⟩, fun j e => (Option.some.inj e) ▸ h⟩
  next h =>
    split
    next k => exact ⟨iff_of_true (by simp) ⟨_,k⟩, fun j e => (Option.some.inj e) ▸ k⟩
    next k =>
      have e : ¬ s.Nonempty := by
        rintro ⟨j,hj⟩
        cases i <;> cases j <;> first | exact h hj | exact k hj
      exact ⟨iff_of_false (by simp) e,by simp⟩

--@ 5.001 5.1151 5.1152 5.11522 | D | To ordningar held hinna under nøyaktig dei same bortfalla. Når begge vegane er opne, gjer den eine alt arbeidet innanfrå og den andre alt utanfrå.
theorem all_outcomes :
    (∀ s, act inner s ≠ none ↔ act outer s ≠ none) ∧
    (∀ i s j, act i s = some j → j ∈ s) ∧
    act inner univ = some inner ∧ act outer univ = some outer := by
  refine ⟨fun s => (right inner s).1.trans (right outer s).1.symm,
          fun i s => (right i s).2,?_,?_⟩ <;> simp [act]

--@ 5.11522 | D | Ingen regel som berre får heile tabellen over kva bortfall hinna toler, kan avgjere kvar arbeidet skjer i desse to ordningane.
theorem cannot_recover :
    ¬ ∃ decode : (Set Source → Prop) → Source,
      ∀ i, decode (fun s => act i s ≠ none) = i := by
  rintro ⟨decode,pick⟩
  have eq : (fun s => act inner s ≠ none) = (fun s => act outer s ≠ none) :=
    funext fun s => propext (all_outcomes.1 s)
  have impossible := (pick inner).symm.trans ((congrArg decode eq).trans (pick outer))
  cases impossible

end Upkeep
end Formlaere
