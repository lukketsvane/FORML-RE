import Formlaere.Opening
import Formlaere.Hold

/-! Eit mål for opninga som heilskap avgjer om svaret må vite
kvar feilen oppstod. Me tillèt éi retting etter ei forstyrring.
Sjølve grunnstillinga er (0,3). -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Signal
open Opening Agent

abbrev Place := ℝ × ℝ
def moved (d : Bool) : Place := if d then (1,3) else (0,2)
def reading (d : Bool) := width (moved d).1 (moved d).2
def act (d : Bool) (a : Place) : Place := ((moved d).1+a.1,(moved d).2+a.2)
def Wide (d : Bool) (a : Place) := width (act d a).1 (act d a).2 = 3
def Centred (d : Bool) (a : Place) := centre (act d a).1 (act d a).2 = 3/2

--@ 5.21021 6.1231 6.1232 | P | Same innsnevring frå kvar si side gjev den same meldinga om breidd. Eitt svar på meldinga held breidda i begge tilfelle.
theorem restore_width :
    reading false = reading true ∧ Control reading Wide := by
  constructor
  · norm_num [reading,width,moved]
  · refine ⟨fun w => (0,3-w),?_⟩
    intro d
    cases d <;> norm_num [Wide,act,moved,width,reading]

--@ 5.21021 6.121 6.123 6.1231 6.1232 6.131 | P | Ingen forskyving vald etter breidda åleine kan få midtpunktet attende i begge tilfelle. Politikken får éin sjanse og same informasjon krev same handling.
theorem cannot_restore_centre : ¬ Control reading Centred := by
  intro h
  apply need_signal h _ restore_width.1
  intro a r s
  norm_num [Centred,centre,act,moved] at r s
  linarith

--@ 5.21021 5.5212 6.1231 6.1232 | P | To oppgåver på den same kroppen skil seg i kva for opplysning som er nødvendig. For å få att både breidd og midtpunkt treng politikken eit skilje mellom dei to forstyrringane.
theorem must_distinguish {O : Type} (observe : Bool → O) :
    Control observe (fun d a => Wide d a ∧ Centred d a) ↔ observe false ≠ observe true := by
  classical
  constructor
  · intro h
    apply need_signal h
    intro a r s
    have r' := r.2
    have s' := s.2
    norm_num [Centred,centre,act,moved] at r' s'
    linarith
  · intro h
    refine ⟨fun o => if o = observe false then (0,1) else (-1,0),?_⟩
    intro d
    cases d <;> norm_num [Ne.symm h,Wide,Centred,width,centre,act,moved]

--@ 6.121 6.1231 6.1232 | D | Me kan ha eitt mål og éin politikk som rettar opninga, der meldinga må seie frå kva side avviket kom. Ei felles oppgåve tvingar ikkje fram tap av adresse.
theorem right_information :
    Control (fun d => d) (fun d a => Wide d a ∧ Centred d a) ∧
    ¬ Control reading (fun d a => Wide d a ∧ Centred d a) :=
  ⟨(must_distinguish _).2 Bool.false_ne_true,
    fun k => (must_distinguish _).1 k restore_width.1⟩

--@ 6.125 6.1311 | D | Eit distribuert svar med to lokale signal kan halde eit felles mål som ingen av dei to lokale svara åleine held for alle forstyrringar.
theorem different_scales :
    (∀ d, Wide d (0,3-(moved d).2) ∧ Centred d (0,3-(moved d).2)) = False ∧
    (∀ d, Wide d (-(moved d).1,0) ∧ Centred d (-(moved d).1,0)) = False ∧
    (∀ d, Wide d (-(moved d).1,3-(moved d).2) ∧
          Centred d (-(moved d).1,3-(moved d).2)) := by
  simp only [eq_iff_iff,iff_false]
  refine ⟨fun h => ?_,fun h => ?_,fun d => ?_⟩
  · have c := (h true).1
    norm_num [Wide,width,act,moved] at c
  · have c := (h false).1
    norm_num [Wide,width,act,moved] at c
  · cases d <;> norm_num [Wide,Centred,width,centre,act,moved]

end Signal
end Formlaere
