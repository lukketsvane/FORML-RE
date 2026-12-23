import Formlaere.Agent
import Formlaere.Knowledge
import Formlaere.Form

/-! Skil kva ein vil halde, kva ein kan halde og kva den eine valde
politikken held. 'Can' er definert på alle tilgjengelege politikkar.
'Takes' er eit anna spørsmål. -/
set_option autoImplicit false
namespace Formlaere
namespace Hold
open Agent Form

variable {K P D T : Type}

structure Trial (K P D T : Type) where
  aim : K → Prop
  available : P → Prop
  meets : P → K → D → T → Prop
  disturb : D → Prop
  times : T → Prop

variable (b : Trial K P D T)

def Can (k : K) := Single b.available b.meets k b.disturb b.times
def Possible (k : K) := b.aim k ∧ Can b k
def Takes (p : P) (k : K) :=
  Possible b k ∧ ∀ d, b.disturb d → ∀ t, b.times t → b.meets p k d t

--@ 5.231 | P | Kvar akse fell i nøyaktig eitt av tilfella. Utanfor det moglege haldet finst tre kombinasjonar av omhug og kapasitet.
theorem outside (k : K) :
    ¬ Possible b k ↔ (¬ b.aim k ∧ ¬ Can b k) ∨ (¬ b.aim k ∧ Can b k) ∨ (b.aim k ∧ ¬ Can b k) := by
  classical
  by_cases a : b.aim k <;> by_cases c : Can b k <;> simp [Possible,a,c]

--@ 5.231 | P | Alt ein vald, tilgjengeleg politikk held, ligg i den samla kapasiteten. Det individuelle kapasitetskravet fylgjer av same vitne.
theorem realised {p : P} (hp : b.available p) :
    Works b.available b.meets (Takes b p) b.disturb b.times ∧
    ∀ k, Takes b p k ↔ b.aim k ∧ ∀ d, b.disturb d → ∀ t, b.times t → b.meets p k d t := by
  refine ⟨⟨p,hp,fun _ h => h.2⟩, ?_⟩
  intro k
  exact ⟨fun h => ⟨h.1.1,h.2⟩,fun h => ⟨⟨h.1,p,hp,h.2⟩,h.2⟩⟩

--@ 5.23 | D | Same agent har eit omsyn han kan halde utan å bry seg om det, og eit anna han bryr seg om utan å kunne halde det.
theorem independence :
    ∃ b : Trial Bool Unit Unit Unit, b.aim true ∧ ¬ Can b true ∧ ¬ b.aim false ∧ Can b false :=
  ⟨⟨(· = true),fun _ => True,fun _ k _ _ => k = false,fun _ => True,fun _ => True⟩,
    rfl, by rintro ⟨p,_,h⟩; exact Bool.false_ne_true (h () trivial () trivial).symm,
    Bool.false_ne_true,(),trivial,fun _ _ _ _ => rfl⟩

--@ 5.21021 5.232 5.5212 | P | For éi avgjerd med minst éi tilgjengeleg handling er ein politikk mogleg nett når forstyrringane med same signal har ei sams handling. Ein ubrukt signalverdi legg ikkje til eit krav.
theorem criterion {O A : Type} [Nonempty A] (seen : D → O) (ok : D → A → Prop) :
    Control seen ok ↔ ∀ d, ∃ a, ∀ e, seen e = seen d → ok e a := by
  classical
  rw [common_action]
  constructor
  · intro h d
    exact h (seen d)
  · intro h o
    by_cases q : ∃ d, seen d = o
    · obtain ⟨d,rfl⟩ := q
      exact h d
    · exact ⟨Classical.choice (inferInstance : Nonempty A),fun e he => (q ⟨e,he⟩).elim⟩

--@ 5.232 5.31 5.52 5.5211 | P | Ei utviding som endrar det umoglege til eit mogleg samla hald under elles same prøve, krev minst éin ny brukande politikk.
theorem new_policy {old more : P → Prop} (needs : K → Prop)
    (earlier : ¬ Works old b.meets needs b.disturb b.times)
    (later : Works more b.meets needs b.disturb b.times) :
    ∃ p, more p ∧ ¬ old p ∧ ∀ k, needs k → ∀ d, b.disturb d → ∀ t, b.times t → b.meets p k d t := by
  obtain ⟨p,h,w⟩ := later
  exact ⟨p,h,fun was => earlier ⟨p,was,w⟩,w⟩

--@ 5.2102 5.31 | D | Eitt vellukka forsøk kan liggje utanfor det ein kan halde under alle forstyrringar, også når politikken er kjend og tilgjengeleg.
theorem once :
    ∃ test : Unit → Bool → Prop, test () false ∧ ¬ ∃ p, ∀ d, test p d := by
  refine ⟨fun _ d => d = false, rfl, ?_⟩
  rintro ⟨p,h⟩
  exact Bool.false_ne_true (h true).symm

--@ 5.113 5.2311 | P | I tidsrommet etter øvste haldshorisont og før målhorisonten er eit framleis gjeldande mål utan kapasitet.
theorem late {Γ τ t : Nat} {can : Nat → Prop} (upper : ∀ t, can t → t ≤ τ)
    (gap : τ < t) (active : t ≤ Γ) : (t ≤ Γ ∧ ¬ can t) :=
  ⟨active,fun h => Nat.not_le.mpr gap (upper t h)⟩

--@ 4.001 5.24 | M | Å leggje til eit steg i ei historie endrar aldri den lagra byrjinga. Kva handlingar som kan kome seinare, kan endre seg.
theorem past (h : List K) (z : K) : (h ++ [z]).take h.length = h := by simp

--@ 5.25 5.251 | D | Eit kjent avvik kan stå utanfor målet. To mål kan gje same svar på eit avgrensa sett prøver og ulike svar ved eit anna inngrep.
theorem goal_hidden :
    ∃ seen aim1 aim2 : Bool → Prop, seen true ∧ ¬ aim1 true ∧ aim2 true ∧
      (∀ k, k = false → (aim1 k ↔ aim2 k)) :=
  ⟨fun _ => True,(· = false),fun _ => True,trivial,Ne.symm Bool.false_ne_true,
      trivial,fun _ h => iff_of_true h trivial⟩

--@ 5.1161 5.1162 5.61 5.62 5.631 | D | To system kan ha same oppgjevne mål og same ytre tilstand i ro. Berre eitt av dei tek opp att arbeidet etter ei vald forstyrring.
theorem resting :
    ∃ goal : Bool → Bool, ∃ resume : Bool → Bool → Bool,
      goal false = goal true ∧ resume false false = resume true false ∧
      resume false true = false ∧ resume true true = true :=
  ⟨fun _ => true,fun internal disturbance => internal && disturbance,rfl,rfl,rfl,rfl⟩

end Hold
end Formlaere
