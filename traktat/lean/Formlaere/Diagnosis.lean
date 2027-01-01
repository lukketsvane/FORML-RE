import Std

/-!
An ideal, noiseless diagnosis model for independently correctable conditions.
A trial leaves some conditions uncorrected. It succeeds precisely when none
of those conditions is faulty. The file proves only consequences of that rule.
It makes no claim that real interventions satisfy it.
-/

set_option autoImplicit false
namespace Formlaere
namespace Diagnosis

variable {U F T : Type}

/-- A fault set lies within the remaining candidates and hits every failed trial. -/
def Admissible (C : U → Prop) (E : F → U → Prop) (D : U → Prop) : Prop :=
  (∀ k, D k → C k) ∧ (∀ f, ∃ k, E f k ∧ D k)

/-- A successful trial excludes every condition it left uncorrected. -/
def Candidate (S : T → U → Prop) (k : U) : Prop :=
  ∀ t, ¬ S t k

/-- A failed trial's clause after exclusions from successful trials. -/
def Residual (S : T → U → Prop) (Q : F → U → Prop) (f : F) (k : U) : Prop :=
  Q f k ∧ Candidate S k

/-- The direct interpretation of all successful and failed trials. -/
def Compatible (S : T → U → Prop) (Q : F → U → Prop) (D : U → Prop) : Prop :=
  (∀ t k, S t k → ¬ D k) ∧ (∀ f, ∃ k, Q f k ∧ D k)

--@ 7.11233 | M | Prøvesvara svarar nøyaktig til kandidatane og krava frå kvar mislukka prøve.
theorem compatible_iff (S : T → U → Prop) (Q : F → U → Prop)
    (D : U → Prop) :
    Compatible S Q D ↔ Admissible (Candidate S) (Residual S Q) D := by
  constructor
  · intro h
    constructor
    · intro k hd t hs
      exact h.1 t k hs hd
    · intro f
      obtain ⟨k, hq, hd⟩ := h.2 f
      exact ⟨k, ⟨hq, fun t hs => h.1 t k hs hd⟩, hd⟩
  · intro h
    constructor
    · intro t k hs hd
      exact h.1 k hd t hs
    · intro f
      obtain ⟨k, he, hd⟩ := h.2 f
      exact ⟨k, he.1, hd⟩

/-- Consistency needs at least one surviving candidate in each failed trial. -/
--@ 7.11234 | M | Ei sams sviktmengd finst akkurat når kvar mislukka prøve har minst éin kandidat att.
theorem feasible_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) :
    (∃ D, Admissible C E D) ↔ (∀ f, ∃ k, E f k) := by
  constructor
  · rintro ⟨D, h⟩ f
    obtain ⟨k, he, _⟩ := h.2 f
    exact ⟨k, he⟩
  · intro h
    exact ⟨C, fun _ hc => hc, fun f => by
      obtain ⟨k, he⟩ := h f
      exact ⟨k, he, within f k he⟩⟩

--@ 7.11234 | M | Prøvesvara kan kome frå modellen akkurat når alle restkrava er ikkje-tomme.
theorem transcript_feasible_iff (S : T → U → Prop) (Q : F → U → Prop) :
    (∃ D, Compatible S Q D) ↔ (∀ f, ∃ k, Q f k ∧ Candidate S k) := by
  constructor
  · rintro ⟨D, h⟩
    exact (feasible_iff (Candidate S) (Residual S Q)
      (fun _ _ he => he.2)).1 ⟨D, (compatible_iff S Q D).1 h⟩
  · intro h
    obtain ⟨D, hd⟩ := (feasible_iff (Candidate S) (Residual S Q)
      (fun _ _ he => he.2)).2 h
    exact ⟨D, (compatible_iff S Q D).2 hd⟩

/-- In a consistent transcript every surviving candidate is possible. -/
--@ 7.11235 | M | Ved foreinlege svar kan akkurat dei attverande kandidatane ha svikta.
theorem possible_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (nonempty : ∀ f, ∃ k, E f k)
    (i : U) :
    (∃ D, Admissible C E D ∧ D i) ↔ C i := by
  constructor
  · rintro ⟨D, h, hi⟩
    exact h.1 i hi
  · intro hi
    refine ⟨C, ?_, hi⟩
    exact ⟨fun _ hc => hc, fun f => by
      obtain ⟨k, he⟩ := nonempty f
      exact ⟨k, he, within f k he⟩⟩

/-- If each failed trial has an alternative, omitting i is a compatible choice. -/
theorem omit_candidate (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (i : U)
    (alternatives : ∀ f, ∃ k, E f k ∧ k ≠ i) :
    Admissible C E (fun k => C k ∧ k ≠ i) := by
  constructor
  · intro k hk
    exact hk.1
  · intro f
    obtain ⟨k, he, hne⟩ := alternatives f
    exact ⟨k, he, within f k he, hne⟩

/-- A condition is forced exactly when a residual failure clause is its singleton. -/
--@ 7.11235 | M | Eit vilkår må ha svikta akkurat når det står åleine i eit restkrav.
theorem forced_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (nonempty : ∀ f, ∃ k, E f k)
    (i : U) :
    (∀ D, Admissible C E D → D i) ↔
      (∃ f, ∀ k, E f k ↔ k = i) := by
  classical
  constructor
  · intro forced
    apply Classical.byContradiction
    intro noSingleton
    have alternatives : ∀ f, ∃ k, E f k ∧ k ≠ i := by
      intro f
      apply Classical.byContradiction
      intro noAlternative
      have onlyI : ∀ k, E f k → k = i := by
        intro k he
        apply Classical.byContradiction
        intro hne
        exact noAlternative ⟨k, he, hne⟩
      obtain ⟨k, he⟩ := nonempty f
      have hei : E f i := (onlyI k he) ▸ he
      apply noSingleton
      refine ⟨f, fun j => ⟨onlyI j, ?_⟩⟩
      intro hji
      exact hji ▸ hei
    have hi := forced (fun k => C k ∧ k ≠ i)
      (omit_candidate C E within i alternatives)
    exact hi.2 rfl
  · rintro ⟨f, single⟩ D h
    obtain ⟨k, he, hd⟩ := h.2 f
    exact (single k).1 he ▸ hd

/-- Including an initially failed baseline ensures that compatible D is nonempty. -/
theorem fault_nonempty (C : U → Prop) (E : F → U → Prop)
    (D : U → Prop) (h : Admissible C E D) (initial : F) :
    ∃ k, D k := by
  obtain ⟨k, _, hd⟩ := h.2 initial
  exact ⟨k, hd⟩

/-- A failure wholly excluded by successful trials refutes the ideal model. -/
--@ 7.11234 | M | Ei mislukka prøve der alle vilkåra er utelukka av vellykka prøver, fell utanfor modellen.
theorem covered_failure_refutes (S : T → U → Prop) (Q : F → U → Prop)
    (f : F) (covered : ∀ k, Q f k → ∃ t, S t k) :
    ¬ ∃ D, Compatible S Q D := by
  rintro ⟨D, h⟩
  obtain ⟨k, hq, hd⟩ := h.2 f
  obtain ⟨t, hs⟩ := covered k hq
  exact h.1 t k hs hd

/-- Movement means no faulty condition was left uncorrected. -/
def Moves (Q D : U → Prop) : Prop :=
  ∀ k, Q k → ¬ D k

/-- Continued failure means at least one faulty condition was left uncorrected. -/
def Fails (Q D : U → Prop) : Prop :=
  ∃ k, Q k ∧ D k

/-- A new trial can fail exactly when it leaves some candidate uncorrected. -/
--@ 7.11237 | M | Ei ny prøve kan mislukkast akkurat når ho lèt minst éin kandidat stå urørt.
theorem failure_possible_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (nonempty : ∀ f, ∃ k, E f k)
    (Q : U → Prop) :
    (∃ D, Admissible C E D ∧ Fails Q D) ↔ (∃ k, Q k ∧ C k) := by
  constructor
  · rintro ⟨D, hd, k, hq, hk⟩
    exact ⟨k, hq, hd.1 k hk⟩
  · rintro ⟨k, hq, hc⟩
    refine ⟨C, ?_, k, hq, hc⟩
    exact ⟨fun _ h => h, fun f => by
      obtain ⟨j, he⟩ := nonempty f
      exact ⟨j, he, within f j he⟩⟩

/-- A new trial can move exactly when every old failed trial has a candidate
outside the conditions the new trial leaves uncorrected. -/
--@ 7.11237 | M | Ei ny prøve kan gje rørsle akkurat når ho rettar minst éin kandidat frå kvart gammalt restkrav.
theorem movement_possible_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (Q : U → Prop) :
    (∃ D, Admissible C E D ∧ Moves Q D) ↔
      (∀ f, ∃ k, E f k ∧ ¬ Q k) := by
  constructor
  · rintro ⟨D, hd, moves⟩ f
    obtain ⟨k, he, hk⟩ := hd.2 f
    exact ⟨k, he, fun hq => moves k hq hk⟩
  · intro h
    refine ⟨fun k => C k ∧ ¬ Q k, ?_, ?_⟩
    · constructor
      · intro k hk
        exact hk.1
      · intro f
        obtain ⟨k, he, hnq⟩ := h f
        exact ⟨k, he, within f k he, hnq⟩
    · intro k hq hk
      exact hk.2 hq

/-- Both answers remain possible exactly under the two explicit conditions. -/
--@ 7.11237 | M | Ei ny prøve skil sams forklaringar akkurat når både rørsle og vidare svikt står opne.
theorem informative_iff (C : U → Prop) (E : F → U → Prop)
    (within : ∀ f k, E f k → C k) (nonempty : ∀ f, ∃ k, E f k)
    (Q : U → Prop) :
    ((∃ D, Admissible C E D ∧ Fails Q D) ∧
      (∃ D, Admissible C E D ∧ Moves Q D)) ↔
      ((∃ k, Q k ∧ C k) ∧ (∀ f, ∃ k, E f k ∧ ¬ Q k)) := by
  constructor
  · intro h
    exact ⟨(failure_possible_iff C E within nonempty Q).1 h.1,
      (movement_possible_iff C E within Q).1 h.2⟩
  · intro h
    exact ⟨(failure_possible_iff C E within nonempty Q).2 h.1,
      (movement_possible_iff C E within Q).2 h.2⟩

end Diagnosis
end Formlaere
